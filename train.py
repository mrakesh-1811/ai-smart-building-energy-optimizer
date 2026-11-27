import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json
ROOT=Path(__file__).resolve().parent
FEATURES=['outdoor_temp','occupancy','setpoint','hour']
def generate(n=8760):
    rng=np.random.default_rng(42); t=np.arange(n); hour=t%24
    temp=30+5*np.sin(2*np.pi*(hour-8)/24)+3*np.sin(2*np.pi*t/8760)+rng.normal(0,1,n)
    occ=np.where((hour>=8)&(hour<19),rng.integers(20,101,n),rng.integers(0,15,n)); sp=rng.uniform(22,26,n)
    y=12+0.22*occ+2.8*np.maximum(temp-sp,0)+rng.normal(0,1.5,n)
    return pd.DataFrame(dict(outdoor_temp=temp,occupancy=occ,setpoint=sp,hour=hour,energy_kwh=y.clip(0)))
def recommend(model,row):
    candidates=pd.DataFrame([dict(row,setpoint=s) for s in np.arange(22,26.1,.5)])[FEATURES]
    pred=model.predict(candidates); i=int(np.argmin(pred)); return float(candidates.iloc[i].setpoint),float(pred[i])
def main():
    out=ROOT/'reports'; out.mkdir(exist_ok=True); df=generate(); split=int(.8*len(df)); train,test=df.iloc[:split],df.iloc[split:]; model=RandomForestRegressor(n_estimators=100,min_samples_leaf=5,random_state=42,n_jobs=2).fit(train[FEATURES],train.energy_kwh); p=model.predict(test[FEATURES]); y=test.energy_kwh
    metrics=dict(rows=len(df),test_rows=len(test),mae=float(mean_absolute_error(y,p)),rmse=float(mean_squared_error(y,p)**.5),r2=float(r2_score(y,p)),baseline_mae=float(mean_absolute_error(y,np.repeat(train.energy_kwh.mean(),len(y)))))
    row=dict(outdoor_temp=35,occupancy=70,setpoint=23,hour=14); current=float(model.predict(pd.DataFrame([row])[FEATURES])[0]); s,v=recommend(model,row); metrics.update(example_current_kwh=current,example_recommended_setpoint=s,example_predicted_kwh=v,example_saving_percent=100*(current-v)/current)
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2)); df.to_csv(out/'synthetic_data.csv',index=False); pd.DataFrame({'actual':y,'predicted':p}).to_csv(out/'predictions.csv',index=False); joblib.dump(model,ROOT/'model.joblib',compress=3)
    plt.figure(figsize=(9,4)); plt.plot(y.to_numpy()[:168],label='Simulated actual'); plt.plot(p[:168],label='Predicted'); plt.xlabel('Test hour'); plt.ylabel('Energy (kWh)'); plt.legend(); plt.tight_layout(); plt.savefig(out/'predictions.png',dpi=150); plt.close()
    plt.figure(figsize=(7,4)); plt.barh(FEATURES,model.feature_importances_); plt.xlabel('Random forest impurity importance'); plt.tight_layout(); plt.savefig(out/'importance.png',dpi=150); plt.close(); print(json.dumps(metrics,indent=2))
if __name__=='__main__': main()
