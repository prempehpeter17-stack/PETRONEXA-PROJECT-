from math import log, pi
from fastapi import HTTPException

MODULES = [
 {"key":"drilling","name":"Drilling Engineering","description":"Hydrostatic pressure and equivalent circulating density","status":"available"},
 {"key":"reservoir","name":"Reservoir Engineering","description":"Pseudo-steady-state radial oil flow using Darcy's law","status":"available"},
 {"key":"production","name":"Production Engineering","description":"Liquid productivity index","status":"available"},
 {"key":"cementing","name":"Cementing Engineering","description":"Annular cement volume and sack estimate","status":"available"},
 {"key":"petrophysics","name":"Petrophysics","description":"Density porosity and Archie water saturation","status":"available"},
 {"key":"calculators","name":"Engineering Calculators","description":"Mud hydrostatic gradient and pressure conversions","status":"available"},
]

def calculate(module: str, x: dict) -> dict:
    try:
        if module == "drilling":
            mw=float(x["mud_weight_ppg"]); tvd=float(x["tvd_ft"]); loss=float(x.get("annular_pressure_loss_psi",0))
            if min(mw,tvd,loss) < 0 or tvd == 0: raise ValueError("Mud weight and TVD must be positive; pressure loss cannot be negative.")
            hp=0.052*mw*tvd; ecd=mw+loss/(0.052*tvd)
            return {"hydrostatic_pressure_psi":round(hp,3),"equivalent_circulating_density_ppg":round(ecd,3),"hydrostatic_gradient_psi_per_ft":round(0.052*mw,4),"equation":"HP = 0.052 × MW × TVD; ECD = MW + annular pressure loss / (0.052 × TVD)","assumptions":"Oilfield units: ppg, ft and psi. Static hydrostatic pressure excludes dynamic effects."}
        if module == "reservoir":
            k=float(x["permeability_md"]); h=float(x["net_pay_ft"]); pr=float(x["reservoir_pressure_psi"]); pwf=float(x["flowing_pressure_psi"]); mu=float(x["viscosity_cp"]); bo=float(x["formation_volume_factor"]); re=float(x["drainage_radius_ft"]); rw=float(x["wellbore_radius_ft"]); s=float(x.get("skin",0))
            if min(k,h,mu,bo,re,rw) <= 0 or re <= rw or pr <= pwf: raise ValueError("Permeability, pay, viscosity, FVF and radii must be positive; drainage radius must exceed wellbore radius and reservoir pressure must exceed flowing pressure.")
            denom=log(re/rw)-0.75+s
            if denom <= 0: raise ValueError("The radial-flow denominator must be positive; check radii and skin.")
            q=0.00708*k*h*(pr-pwf)/(mu*bo*denom)
            return {"oil_rate_stb_day":round(q,3),"radial_flow_denominator":round(denom,5),"equation":"q = 0.00708 k h (Pr − Pwf) / [μ Bo (ln(re/rw) − 0.75 + s)]","assumptions":"Pseudo-steady-state radial oil flow; field units; single-phase flow; homogeneous formation approximation."}
        if module == "production":
            q=float(x["liquid_rate_bpd"]); pr=float(x["reservoir_pressure_psi"]); pwf=float(x["flowing_pressure_psi"])
            if q < 0 or pr <= pwf: raise ValueError("Rate cannot be negative and reservoir pressure must exceed flowing pressure.")
            return {"productivity_index_stb_day_psi":round(q/(pr-pwf),5),"drawdown_psi":round(pr-pwf,3),"equation":"J = q / (Pr − Pwf)","assumptions":"Single operating point; liquid rate in STB/day and pressures in psi."}
        if module == "cementing":
            hole=float(x["hole_diameter_in"]); casing=float(x["casing_outer_diameter_in"]); length=float(x["interval_length_ft"]); excess=float(x.get("excess_percent",0)); yield_ft3=float(x["slurry_yield_ft3_per_sack"])
            if min(hole,casing,length,yield_ft3) <= 0 or hole <= casing or excess < 0: raise ValueError("Diameters, interval length and slurry yield must be positive; hole diameter must exceed casing OD; excess cannot be negative.")
            annular= (hole**2-casing**2)*length/1029.4
            design=annular*(1+excess/100); sacks=design*5.61458/yield_ft3
            return {"theoretical_annular_volume_bbl":round(annular,3),"design_slurry_volume_bbl":round(design,3),"estimated_sacks":round(sacks,1),"equation":"V = (Dh² − Dc²) × L / 1029.4; sacks = (V × excess factor × 5.61458) / slurry yield","assumptions":"Concentric annulus, diameters in inches, length in feet, volume in barrels. Does not account for washouts or irregular hole geometry."}
        if module == "petrophysics":
            rb=float(x["bulk_density_gcc"]); rma=float(x["matrix_density_gcc"]); rf=float(x["fluid_density_gcc"])
            if rma <= rf or not (rf <= rb <= rma): raise ValueError("For this simple density-porosity model, matrix density must exceed fluid density and bulk density must lie between them.")
            phi=(rma-rb)/(rma-rf); out={"density_porosity_fraction":round(phi,5),"density_porosity_percent":round(phi*100,2),"equation":"φD = (ρma − ρb) / (ρma − ρf)","assumptions":"Clean formation density-porosity estimate; matrix and fluid densities must be selected for the formation and logging conditions."}
            if all(k in x and x[k] is not None for k in ("deep_resistivity_ohm_m","water_resistivity_ohm_m")):
                rt=float(x["deep_resistivity_ohm_m"]); rw=float(x["water_resistivity_ohm_m"]); a=float(x.get("archie_a",1)); m=float(x.get("archie_m",2)); n=float(x.get("archie_n",2))
                if rt <= 0 or rw <= 0 or phi <= 0 or min(a,m,n) <= 0: raise ValueError("Resistivities, porosity and Archie parameters must be positive to calculate water saturation.")
                sw=(a*rw/(phi**m*rt))**(1/n)
                out["archie_water_saturation_fraction"]=round(sw,5); out["archie_water_saturation_percent"]=round(sw*100,2)
                out["archie_equation"]="Sw = (a Rw / (φᵐ Rt))^(1/n)"
                out["archie_note"]="Unclipped Archie estimate; values above 100% indicate inconsistent inputs or model assumptions."
            return out
        if module == "calculators":
            mw=float(x["mud_weight_ppg"]); psi=float(x["pressure_psi"])
            if mw < 0: raise ValueError("Mud weight cannot be negative.")
            return {"hydrostatic_gradient_psi_per_ft":round(0.052*mw,4),"pressure_kpa":round(psi*6.894757,3),"pressure_bar":round(psi*0.0689476,4),"equation":"Gradient = 0.052 × MW; 1 psi = 6.894757 kPa = 0.0689476 bar","assumptions":"Oilfield mud weight in ppg and pressure in psi."}
    except KeyError as e:
        raise HTTPException(status_code=422, detail=f"Missing required input: {e.args[0]}")
    except (ValueError, TypeError, ZeroDivisionError) as e:
        raise HTTPException(status_code=422, detail=str(e))
    raise HTTPException(status_code=404, detail="Unknown engineering module")
