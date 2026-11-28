import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from io import BytesIO
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
import plotly.graph_objects as go
FEATURES=['outdoor_temp','occupancy','setpoint','hour']; TARGET='energy_kwh'
def validate(df):
    d=df.copy()
    if 'timestamp' in d: d=d.sort_values('timestamp')
    d=d[FEATURES+[TARGET]].apply(pd.to_numeric,errors='raise')
    if len(d)<100 or not np.isfinite(d.to_numpy()).all(): raise ValueError('Need at least 100 finite hourly rows')
    if (d[['occupancy',TARGET]]<0).any().any() or not d.hour.between(0,23).all(): raise ValueError('Invalid occupancy, energy or hour')
    return d

def train_models(df):
    d=validate(df); a,b,c=np.split(np.arange(len(d)),[int(.6*len(d)),int(.8*len(d))]); x=d[FEATURES]; y=d[TARGET]
    models={'Linear regression':LinearRegression(),'Random forest':RandomForestRegressor(n_estimators=60,min_samples_leaf=5,random_state=42,n_jobs=2),'Gradient boosting':GradientBoostingRegressor(random_state=42)}
    rows=[]
    for name,m in models.items():
        m.fit(x.iloc[a],y.iloc[a]); p=m.predict(x.iloc[b]); rows.append({'model':name,'validation_mae':mean_absolute_error(y.iloc[b],p)})
    winner=min(rows,key=lambda r:r['validation_mae'])['model']
    for r in rows:
        m=models[r['model']]; m.fit(x.iloc[np.r_[a,b]],y.iloc[np.r_[a,b]]); p=m.predict(x.iloc[c]); r.update(test_mae=mean_absolute_error(y.iloc[c],p),test_rmse=mean_squared_error(y.iloc[c],p)**.5,test_r2=r2_score(y.iloc[c],p))
    return models[winner],pd.DataFrame(rows),winner

def simulate(model,temp,occupancy,setpoint,rate,factor):
    h=np.arange(24); occ=np.where((h>=8)&(h<19),occupancy,occupancy*.1); temps=temp+3*np.sin(2*np.pi*(h-8)/24)
    x=pd.DataFrame(dict(outdoor_temp=temps,occupancy=occ,setpoint=setpoint,hour=h)); base=np.maximum(model.predict(x),0); options=np.arange(setpoint,27.01,.5); preds=np.array([np.maximum(model.predict(x.assign(setpoint=s)),0) for s in options]); idx=preds.argmin(axis=0); opt=preds[idx,h]; return pd.DataFrame(dict(hour=h,occupancy=occ,baseline_kwh=base,optimized_kwh=opt,recommended_setpoint=options[idx],cost_saved=(base-opt)*rate,carbon_saved_kg=(base-opt)*factor))

def building(occupancy):
    fig=go.Figure(); weights=np.array([.15,.25,.3,.2,.1]);
    for i,w in enumerate(weights):
        z=i*3; v=occupancy*w; fig.add_trace(go.Mesh3d(x=[0,10,10,0,0,10,10,0],y=[0,0,7,7,0,0,7,7],z=[z]*4+[z+2.5]*4,i=[0,0,4,4,0,0,1,1,2,2,3,3],j=[1,2,5,6,1,5,2,6,3,7,0,4],k=[2,3,6,7,5,4,6,5,7,6,4,7],color=['#22d3ee','#818cf8','#f59e0b','#38bdf8','#2dd4bf'][i],opacity=.75,name=f'Floor {i+1}',hovertext=f'Floor {i+1}: {v:.1f} simulated occupants',hoverinfo='text',showlegend=True))
    fig.update_layout(template='plotly_dark',scene=dict(aspectmode='data'),margin=dict(l=0,r=0,t=0,b=0)); return fig

def pdf_report(df,source,winner):
    b=BytesIO(); s=getSampleStyleSheet(); items=[Paragraph('Smart Building Energy | V2',s['Title']),Paragraph('24-hour simulation report',s['Heading2']),Paragraph('Model: '+winner,s['Normal']),Paragraph('Source: '+source,s['Normal']),Spacer(1,12)]
    for label,col in [('Baseline energy (kWh)','baseline_kwh'),('Optimized energy (kWh)','optimized_kwh'),('Estimated cost savings (INR)','cost_saved'),('Estimated avoided carbon (kg CO2e)','carbon_saved_kg')]: items.append(Paragraph(f'{label}: {df[col].sum():.2f}',s['Normal']))
    items.extend([Spacer(1,12),Paragraph('Scenario estimates only. No physical sensor connection, comfort validation or causal evidence of savings.',s['Normal'])]); SimpleDocTemplate(b).build(items); return b.getvalue()
