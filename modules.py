from fastapi import APIRouter
router = APIRouter()
MODULES = [
 {"key":"drilling","name":"Drilling Engineering","status":"foundation"},
 {"key":"reservoir","name":"Reservoir Engineering","status":"foundation"},
 {"key":"production","name":"Production Engineering","status":"foundation"},
 {"key":"cementing","name":"Cementing Engineering","status":"foundation"},
 {"key":"petrophysics","name":"Petrophysics","status":"foundation"},
 {"key":"calculators","name":"Engineering Calculators","status":"foundation"},
]
@router.get("/")
def list_modules(): return {"modules": MODULES}
