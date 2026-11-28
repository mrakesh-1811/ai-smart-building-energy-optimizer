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
# ==================================================
# PROJECT GUIDE AND FREQUENTLY ASKED QUESTIONS
# ==================================================

st.divider()

st.header("📖 Understand This Project")

st.caption(
    "Explore the purpose, methodology and limitations "
    "of the Smart Building Digital Twin V2.0."
)

with st.expander("🏙️ What is the purpose of this project?"):
    st.write("""
    This project explores how Artificial Intelligence
    and Machine Learning can support sustainable
    building energy management.

    It predicts energy consumption and estimates
    potential savings under simulated operating
    conditions.
    """)

with st.expander("🏢 Why is a 3D building displayed?"):
    st.write("""
    The 3D building represents a virtual five-floor
    building.

    It helps users understand the spatial distribution
    of simulated occupants across different floors.

    Hover over a floor to view its estimated occupancy.

    The floor colours currently distinguish floors.
    They do not indicate energy consumption or
    temperature.
    """)

with st.expander("🌡️ How does the heatmap work?"):
    st.write("""
    The heatmap displays estimated hourly occupancy
    across the five floors.

    Brighter colours represent higher occupancy
    according to the displayed colour scale.

    Similar colours indicate similar occupancy values.

    This is an occupancy heatmap, not a lighting
    intensity or temperature heatmap.
    """)

    st.table({
        "Floor": ["F1", "F2", "F3", "F4", "F5"],
        "Occupancy Share": [
            "15%", "25%", "30%", "20%", "10%"
        ]
    })

    st.caption(
        "Fixed floor occupancy ratios are a current "
        "simulation assumption."
    )

with st.expander("🧠 How does the machine learning work?"):
    st.write("""
    The application compares regression models:

    - Linear Regression
    - Random Forest
    - Gradient Boosting

    Model selection is based on validation MAE.

    The selected model predicts building energy
    consumption under different input conditions.
    """)

with st.expander("⚡ What is energy optimization?"):
    st.write("""
    The application compares baseline and alternative
    operating scenarios to estimate potential
    reductions in building energy consumption.

    These predictions are not proof of real-world
    HVAC savings.
    """)

    st.latex(
        r"Savings\ (\%) = "
        r"\frac{E_{baseline}-E_{optimized}}"
        r"{E_{baseline}}\times100"
    )

with st.expander("📊 What do R², MAE and RMSE mean?"):
    st.markdown("""
    - **R²:** Measures how well the model explains
      variation in energy consumption.
    - **MAE:** Average absolute prediction error.
    - **RMSE:** Prediction error metric that gives
      greater weight to larger errors.

    Higher R² and lower MAE and RMSE generally
    indicate better predictive performance.
    """)

with st.expander("💡 Does this project measure lighting?"):
    st.write("""
    V2.0 does not independently measure or predict
    lighting intensity.

    Future versions may include daylight availability,
    artificial lighting demand and floor-level
    lighting optimization.
    """)

with st.expander("⚠️ Current limitations"):
    st.markdown("""
    - Default dataset uses synthetic building data.
    - No real-time physical sensor integration.
    - Fixed floor occupancy distribution.
    - Static building floor colours.
    - No independent lighting simulation.
    - Predicted savings require real-world validation.
    - HVAC recommendations require comfort and
      equipment safety assessment.
    """)

with st.expander("🚀 Future development"):
    st.markdown("""
    - Dynamic floor-level energy visualization.
    - Real-time IoT sensor integration.
    - Intelligent lighting simulation.
    - Individual floor occupancy prediction.
    - BIM integration.
    - Real-world building energy datasets.
    - Advanced HVAC optimization.
    """)

st.divider()

st.markdown("### 👨‍💻 About the Project")

st.write("""
Developed as an educational engineering project
exploring the intersection of Artificial Intelligence,
Machine Learning, Architecture and Sustainability.
""")

st.markdown(
    "[View Source Code on GitHub]"
    "(https://github.com/mrakesh-1811/"
    "ai-smart-building-energy-optimizer)"
)
