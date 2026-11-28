import pandas as pd
import pytest
from pathlib import Path
from twin_v2 import *
@pytest.fixture(scope='module')
def fitted(): return train_models(pd.read_csv(Path(__file__).parents[1]/'reports/synthetic_data.csv'))
def test_models(fitted): assert len(fitted[1])==3 and fitted[2] in fitted[1].model.values
def test_scenario(fitted):
 d=simulate(fitted[0],35,70,23,8,.7); assert len(d)==24 and (d.optimized_kwh<=d.baseline_kwh+1e-8).all(); assert abs(d.cost_saved.sum()-8*(d.baseline_kwh-d.optimized_kwh).sum())<1e-6
 assert d.recommended_setpoint.between(23,27).all()
def test_invalid():
 with pytest.raises(ValueError): validate(pd.DataFrame(columns=FEATURES+[TARGET]))
def test_outputs(fitted):
 d=simulate(fitted[0],35,70,23,8,.7); assert pdf_report(d,'Synthetic',fitted[2]).startswith(b'%PDF'); assert len(building(70).data)==5
