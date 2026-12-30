from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.models.calculation import Calculation
from app.schemas.auth import RegisterRequest, LoginRequest, UserResponse, TokenResponse
from app.api.deps import current_user
from app.services.engineering import MODULES, calculate

router = APIRouter()

@router.post("/auth/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    exists = db.scalar(select(User).where(or_(User.email == payload.email, User.username == payload.username)))
    if exists: raise HTTPException(status_code=409, detail="Email or username is already registered")
    user = User(full_name=payload.full_name, email=payload.email.lower(), username=payload.username,
                password_hash=hash_password(payload.password), account_type=payload.account_type,
                organisation=payload.organisation)
    db.add(user); db.commit(); db.refresh(user)
    return user

@router.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.username == payload.username))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return {"access_token": create_access_token(str(user.id)), "user": user}

@router.get("/auth/me", response_model=UserResponse)
def me(user: User = Depends(current_user)): return user

@router.get("/modules")
def modules(): return {"modules": MODULES}

class CalculationRequest(BaseModel):
    title: str = Field(default="Engineering calculation", max_length=160)
    inputs: dict

@router.post("/engineering/{module}/calculate")
def run_calculation(module: str, payload: CalculationRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    result = calculate(module, payload.inputs)
    record = Calculation(user_id=user.id, module=module, title=payload.title, inputs=payload.inputs, results=result)
    db.add(record); db.commit(); db.refresh(record)
    return {"id": record.id, "module": module, "title": record.title, "inputs": record.inputs, "results": record.results, "created_at": record.created_at.isoformat()}

@router.get("/calculations")
def history(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = db.scalars(select(Calculation).where(Calculation.user_id == user.id).order_by(Calculation.created_at.desc()).limit(100)).all()
    return {"calculations": [{"id":r.id,"module":r.module,"title":r.title,"created_at":r.created_at.isoformat(),"results":r.results} for r in rows]}

@router.get("/calculations/{calculation_id}/export/{kind}")
def export_calculation(calculation_id: int, kind: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    row = db.get(Calculation, calculation_id)
    if not row or row.user_id != user.id: raise HTTPException(status_code=404, detail="Calculation not found")
    from io import BytesIO
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from openpyxl import Workbook
    from pptx import Presentation
    from pptx.util import Inches, Pt
    safe = ''.join(c for c in row.title if c.isalnum() or c in ('-','_')).strip() or 'calculation'
    if kind == "xlsx":
        wb=Workbook(); ws=wb.active; ws.title="Calculation"
        ws.append(["PetroNexa calculation", row.title]); ws.append(["Module",row.module]); ws.append(["Input", "Value"])
        for k,v in row.inputs.items(): ws.append([k,str(v)])
        ws.append(["Result", "Value"])
        for k,v in row.results.items(): ws.append([k,str(v)])
        stream=BytesIO(); wb.save(stream); data=stream.getvalue(); media="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"; ext="xlsx"
    elif kind == "pdf":
        stream=BytesIO(); c=canvas.Canvas(stream,pagesize=A4); width,height=A4; y=height-55
        c.setFont("Helvetica-Bold",18); c.drawString(48,y,"PetroNexa Engineering Report"); y-=32
        c.setFont("Helvetica-Bold",12); c.drawString(48,y,row.title[:90]); y-=24
        c.setFont("Helvetica",10); c.drawString(48,y,f"Module: {row.module} | Run ID: {row.id}"); y-=30
        for section,items in (("Inputs",row.inputs),("Results",row.results)):
            c.setFont("Helvetica-Bold",12); c.drawString(48,y,section); y-=18; c.setFont("Helvetica",9)
            for k,v in items.items():
                line=f"{k}: {v}"
                c.drawString(55,y,line[:115]); y-=14
                if y<60: c.showPage(); y=height-55; c.setFont("Helvetica",9)
            y-=12
        c.save(); data=stream.getvalue(); media="application/pdf"; ext="pdf"
    elif kind == "pptx":
        prs=Presentation(); slide=prs.slides.add_slide(prs.slide_layouts[5]); slide.shapes.title.text=row.title[:80]
        box=slide.shapes.add_textbox(Inches(.7), Inches(1.4), Inches(8.5), Inches(5.2)); tf=box.text_frame
        p=tf.paragraphs[0]; p.text=f"PetroNexa | {row.module.title()} | Run #{row.id}"; p.font.size=Pt(18)
        for label,items in (("Inputs",row.inputs),("Results",row.results)):
            p=tf.add_paragraph(); p.text=label; p.font.bold=True; p.font.size=Pt(15)
            for k,v in items.items():
                p=tf.add_paragraph(); p.text=f"{k}: {v}"; p.font.size=Pt(11)
        stream=BytesIO(); prs.save(stream); data=stream.getvalue(); media="application/vnd.openxmlformats-officedocument.presentationml.presentation"; ext="pptx"
    else: raise HTTPException(status_code=400, detail="Export type must be pdf, xlsx or pptx")
    return Response(content=data, media_type=media, headers={"Content-Disposition":f'attachment; filename="petronexa-{safe}-{row.id}.{ext}"'})
