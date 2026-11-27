from train import generate, recommend, FEATURES
from sklearn.ensemble import RandomForestRegressor

def test_data():
    d=generate(200); assert len(d)==200 and d.energy_kwh.min()>=0 and not d.isna().any().any()
def test_reproducibility():
    assert generate(100).equals(generate(100))
def test_recommendation():
    d=generate(500); m=RandomForestRegressor(n_estimators=5,random_state=42).fit(d[FEATURES],d.energy_kwh); s,p=recommend(m,dict(outdoor_temp=35,occupancy=70,setpoint=23,hour=14)); assert 22<=s<=26 and p>=0
