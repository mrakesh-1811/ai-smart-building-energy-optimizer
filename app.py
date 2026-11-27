import streamlit as st
import pandas as pd
import joblib
from train import ROOT, FEATURES, recommend
st.title('Smart Building Energy Optimizer')
st.warning('Simulation only. Not validated for real HVAC control.')
model=joblib.load(ROOT/'model.joblib')
row=dict(outdoor_temp=st.slider('Outdoor temperature (°C)',20,40,35),occupancy=st.slider('Occupants',0,100,70),setpoint=st.slider('Cooling setpoint (°C)',22.,26.,23.,.5),hour=st.slider('Hour',0,23,14))
p=float(model.predict(pd.DataFrame([row])[FEATURES])[0]); s,v=recommend(model,row)
st.metric('Predicted hourly energy (kWh)',f'{p:.2f}'); st.metric('Suggested simulated setpoint (°C)',f'{s:.1f}'); st.metric('Predicted savings (kWh)',f'{p-v:.2f}')
st.caption('Candidate setpoints are limited to 22–26°C; actual comfort and humidity constraints require validation.')
