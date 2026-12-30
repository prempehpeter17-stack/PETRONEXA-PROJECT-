import pytest
from app.services.engineering import calculate

def test_drilling_hydrostatic_pressure():
    r=calculate("drilling", {"mud_weight_ppg":10,"tvd_ft":10000,"annular_pressure_loss_psi":0})
    assert r["hydrostatic_pressure_psi"] == 5200
    assert r["equivalent_circulating_density_ppg"] == 10

def test_production_productivity_index():
    r=calculate("production", {"liquid_rate_bpd":500,"reservoir_pressure_psi":3000,"flowing_pressure_psi":2000})
    assert r["productivity_index_stb_day_psi"] == 0.5

def test_invalid_cement_geometry():
    from fastapi import HTTPException
    with pytest.raises(HTTPException):
        calculate("cementing", {"hole_diameter_in":8,"casing_outer_diameter_in":9,"interval_length_ft":1000,"slurry_yield_ft3_per_sack":1.2})

def test_density_porosity():
    r=calculate("petrophysics", {"bulk_density_gcc":2.35,"matrix_density_gcc":2.65,"fluid_density_gcc":1.0})
    assert r["density_porosity_percent"] == 18.18

def test_reservoir_rate_positive():
    r=calculate("reservoir", {"permeability_md":100,"net_pay_ft":30,"reservoir_pressure_psi":3000,"flowing_pressure_psi":2000,"viscosity_cp":2,"formation_volume_factor":1.2,"drainage_radius_ft":1000,"wellbore_radius_ft":0.35,"skin":0})
    assert r["oil_rate_stb_day"] > 0


def test_calculator_conversions():
    r=calculate("calculators", {"mud_weight_ppg":10,"pressure_psi":100})
    assert r["hydrostatic_gradient_psi_per_ft"] == 0.52
    assert r["pressure_kpa"] == 689.476

def test_archie_saturation_is_reported_when_inputs_supplied():
    r=calculate("petrophysics", {"bulk_density_gcc":2.35,"matrix_density_gcc":2.65,"fluid_density_gcc":1.0,"deep_resistivity_ohm_m":20,"water_resistivity_ohm_m":0.1})
    assert "archie_water_saturation_percent" in r
