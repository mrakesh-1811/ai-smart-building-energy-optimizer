import streamlit as st
import pandas as pd
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
from twin_v2 import train_models,simulate,building,pdf_report
st.set_page_config(page_title='Smart Building AI V2',layout='wide')
st.markdown('<style>.stApp{background:#080e1c;color:#e2e8f0} [data-testid="stMetric"]{background:#111c30;border:1px solid #164e63;border-radius:12px;padding:14px} h1,h2{color:#22d3ee!important}</style>',unsafe_allow_html=True)
st.title('⚡ SMART BUILDING AI | V2'); st.caption('Digital twin prototype • scenario analytics • no live sensors')
@st.cache_resource
def fit(df): return train_models(df)
upload=st.sidebar.file_uploader('Hourly building CSV',type='csv'); source='User-provided CSV (provenance unverified)' if upload else 'Synthetic V1 dataset'
try:
    df=pd.read_csv(upload if upload else Path(__file__).parent/'reports/synthetic_data.csv'); model,metrics,winner=fit(df)
except Exception as e:
    st.error(f'Dataset error: {e}'); st.stop()
st.sidebar.caption('Required: outdoor_temp (°C), occupancy (people), setpoint (°C), hour (0–23), energy_kwh. Chronological hourly rows; optional timestamp.')
temp=st.sidebar.slider('Outdoor temperature (°C)',20,42,35); occ=st.sidebar.slider('Peak occupancy',0,100,70); sp=st.sidebar.slider('Current setpoint (°C)',22.,27.,23.,.5); rate=st.sidebar.number_input('Tariff (INR/kWh)',min_value=0.,value=8.); factor=st.sidebar.number_input('Carbon factor (kg CO2e/kWh)',min_value=0.,value=.7); st.sidebar.caption('Tariff and carbon factor are illustrative defaults; replace with local values.')
d=simulate(model,temp,occ,sp,rate,factor); base=d.baseline_kwh.sum(); opt=d.optimized_kwh.sum(); st.caption(f'{source} | Selected by validation MAE: {winner}')
for col,(label,value) in zip(st.columns(4),[('Baseline kWh',base),('Optimized kWh',opt),('Cost saved INR',d.cost_saved.sum()),('Carbon avoided kg',d.carbon_saved_kg.sum())]): col.metric(label,f'{value:.2f}')
a,b=st.columns(2); a.plotly_chart(building(occ),use_container_width=True); b.plotly_chart(px.line(d,x='hour',y=['baseline_kwh','optimized_kwh'],template='plotly_dark'),use_container_width=True)
st.subheader('Simulated floor occupancy'); heat=pd.DataFrame([d.occupancy*w for w in [.15,.25,.3,.2,.1]],index=['F1','F2','F3','F4','F5']); st.plotly_chart(go.Figure(go.Heatmap(z=heat.to_numpy(),x=d.hour.tolist(),y=heat.index.tolist(),colorscale='Viridis',colorbar=dict(title='People'))),use_container_width=True)
st.subheader('Model comparison'); st.dataframe(metrics); st.dataframe(d); st.warning('Predicted savings are not verified physical savings. Setpoint changes require comfort and HVAC safety checks; uploaded observational data cannot establish causal effects.')
st.download_button('Download CSV',d.to_csv(index=False),'scenario.csv'); st.download_button('Download PDF',pdf_report(d,source,winner),'scenario.pdf',mime='application/pdf')
