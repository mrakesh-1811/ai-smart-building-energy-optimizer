
import streamlit as st
import pandas as pd
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go

from twin_v2 import (
    train_models,
    simulate,
    pdf_report
)

from architecture_v21 import (
    BUILDINGS,
    occupancy_data,
    architectural_building
)

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Smart Building AI V2.1",
    page_icon="🏙️",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #080e1c;
    color: #e2e8f0;
}

[data-testid="stMetric"] {
    background: #111c30;
    border: 1px solid #164e63;
    border-radius: 12px;
    padding: 14px;
}

h1, h2 {
    color: #22d3ee !important;
}

h3 {
    color: #a5b4fc !important;
}

[data-testid="stSidebar"] {
    background: #0d1526;
}
</style>
""", unsafe_allow_html=True)

# ==================================================
# PROJECT HEADER
# ==================================================

st.title("⚡ SMART BUILDING AI | V2.1")

st.caption(
    "Architectural Intelligence • Digital Twin • "
    "Machine Learning • Sustainable Buildings"
)

st.info(
    "Explore how building occupancy, architectural "
    "spaces and machine learning can support "
    "intelligent energy management. "
    "This application uses simulated scenarios, "
    "not live building sensors."
)

# ==================================================
# MACHINE LEARNING MODEL
# ==================================================

@st.cache_resource
def fit(df):
    return train_models(df)


st.sidebar.header("⚙️ Energy Simulation Controls")

upload = st.sidebar.file_uploader(
    "Hourly Building CSV",
    type="csv"
)

source = (
    "User-provided CSV (provenance unverified)"
    if upload else
    "Synthetic V1 dataset"
)

try:

    df = pd.read_csv(
        upload if upload else
        Path(__file__).parent /
        "reports/synthetic_data.csv"
    )

    model, metrics, winner = fit(df)

except Exception as e:

    st.error(f"Dataset error: {e}")
    st.stop()


st.sidebar.caption(
    "Required columns: outdoor_temp, occupancy, "
    "setpoint, hour and energy_kwh. "
    "Use chronological hourly rows. "
    "Timestamp is optional."
)

# ==================================================
# ENERGY INPUT CONTROLS
# ==================================================

temp = st.sidebar.slider(
    "Outdoor Temperature (°C)",
    20, 42, 35,
    help="Estimated outdoor temperature."
)

occ = st.sidebar.slider(
    "Peak Occupancy",
    0, 100, 70,
    help="Peak number of occupants in the ML scenario."
)

sp = st.sidebar.slider(
    "Current AC Setpoint (°C)",
    22.0, 27.0, 23.0, 0.5,
    help="Current cooling temperature setting."
)

rate = st.sidebar.number_input(
    "Electricity Tariff (INR/kWh)",
    min_value=0.0,
    value=8.0
)

factor = st.sidebar.number_input(
    "Carbon Factor (kg CO2e/kWh)",
    min_value=0.0,
    value=0.7
)

st.sidebar.caption(
    "Tariff and carbon factor are illustrative "
    "defaults. Replace them with local values."
)

# ==================================================
# ARCHITECTURAL CONTROLS
# ==================================================

st.sidebar.divider()

st.sidebar.header("🏢 Architectural Controls")

building_type = st.sidebar.selectbox(
    "Building Occupancy Type",
    list(BUILDINGS.keys()),
    help="Select the functional use of the building."
)

capacity = sum(
    item[1] for item in BUILDINGS[building_type]
)

architecture_peak = st.sidebar.slider(
    "Architectural Peak Occupants",
    0,
    capacity,
    min(200, capacity),
    help=(
        "Occupancy target for the architectural "
        "simulation. Independent of the ML model."
    )
)

hour = st.sidebar.slider(
    "Simulation Hour",
    0, 23, 10,
    format="%d:00"
)

st.sidebar.caption(
    "Change the hour to explore occupancy "
    "and lighting demand."
)

# ==================================================
# ENERGY SIMULATION
# ==================================================

d = simulate(
    model,
    temp,
    occ,
    sp,
    rate,
    factor
)

base = d.baseline_kwh.sum()
opt = d.optimized_kwh.sum()

savings_percent = (
    (base - opt) / base * 100
    if base > 0 else 0
)

st.header("⚡ Energy Performance Overview")

st.caption(
    f"Dataset: {source} | "
    f"Selected ML Model: {winner}"
)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Baseline Energy",
    f"{base:.2f} kWh"
)

c2.metric(
    "Optimized Energy",
    f"{opt:.2f} kWh"
)

c3.metric(
    "Predicted Savings",
    f"{savings_percent:.2f}%"
)

c4.metric(
    "Estimated Cost Saved",
    f"₹{d.cost_saved.sum():,.2f}"
)

c5.metric(
    "Carbon Avoided",
    f"{d.carbon_saved_kg.sum():.2f} kg"
)

st.caption(
    "All energy, cost and carbon values are "
    "24-hour scenario estimates."
)

st.divider()

# ==================================================
# ARCHITECTURAL DIGITAL TWIN
# ==================================================

st.header("🏙️ Architectural Digital Twin")

st.write(
    "An interactive five-storey architectural model "
    "showing functional spaces, occupancy capacity "
    "and estimated utilization."
)

architecture = occupancy_data(
    building_type,
    architecture_peak
)

current = architecture[
    architecture["hour"] == hour
]

total_people = current["occupants"].sum()

total_capacity = current["capacity"].sum()

occupancy_rate = (
    total_people / total_capacity * 100
    if total_capacity > 0 else 0
)

lighting_demand = current["lighting_kw"].sum()
current = current.copy()

current["Occupancy Status"] = current[
    "utilization"
].apply(
    lambda value:
    "🔴 High" if value >= 80 else
    "🟡 Moderate" if value >= 40 else
    "🟢 Low"
)

st.subheader("Live Simulated Occupancy Status")

low = (current["utilization"] < 40).sum()

moderate = (
    (current["utilization"] >= 40) &
    (current["utilization"] < 80)
).sum()

high = (current["utilization"] >= 80).sum()

a, b, c = st.columns(3)

a.metric("🟢 Low Occupancy Floors", int(low))
b.metric("🟡 Moderate Occupancy Floors", int(moderate))
c.metric("🔴 High Occupancy Floors", int(high))

st.dataframe(
    current[[
        "floor",
        "usage",
        "occupants",
        "capacity",
        "Occupancy Status"
    ]],
    hide_index=True,
    use_container_width=True
)
# ==================================================
# OCCUPANCY TYPE INFORMATION
# ==================================================

building_descriptions = {

    "Commercial Office":
        "Business activities, employees, visitors, "
        "administration and meeting spaces.",

    "Residential Apartment":
        "Residential living spaces, occupants "
        "and shared common areas.",

    "Educational Building":
        "Students, faculty, classrooms, laboratories "
        "and academic facilities.",

    "Hospital":
        "Patients, medical staff, visitors, "
        "diagnostic and healthcare facilities."
}

st.subheader(f"Building Type: {building_type}")

st.write(
    building_descriptions.get(building_type, "")
)

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Simulation Time",
    f"{hour:02d}:00"
)

c2.metric(
    "Estimated Occupants",
    f"{total_people}"
)

c3.metric(
    "Occupancy Utilization",
    f"{occupancy_rate:.1f}%"
)

c4.metric(
    "Lighting Demand",
    f"{lighting_demand:.2f} kW"
)

# ==================================================
# 3D ARCHITECTURAL BUILDING
# ==================================================


# ==================================================
# PROFESSIONAL 3D ARCHITECTURAL DASHBOARD
# ==================================================

from html import escape

st.markdown("""
<style>
.floor-card {
    background: linear-gradient(135deg,
        #111c30, #0d1526);
    border: 1px solid #263449;
    border-radius: 12px;
    padding: 12px 16px;
    margin-bottom: 10px;
}
.floor-number {
    color: #22d3ee;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}
.floor-name {
    color: #f1f5f9;
    font-size: 16px;
    font-weight: 600;
}
.floor-details {
    color: #94a3b8;
    font-size: 12px;
}
.floor-progress {
    background: #263449;
    height: 6px;
    border-radius: 10px;
    overflow: hidden;
    margin: 8px 0;
}
</style>
""", unsafe_allow_html=True)

left, right = st.columns([1.8, 1], gap="large")

with left:

    st.markdown("### 🏢 Interactive 3D Building")

    fig = architectural_building(
        architecture, hour
    )

    fig.update_layout(
        height=760,
        title=None,
        margin=dict(l=0, r=0, t=10, b=30),
        uirevision="building-camera"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displaylogo": False,
            "scrollZoom": True
        }
    )

    st.caption(
        "Rotate • Zoom • Inspect individual floors"
    )

with right:

    st.markdown("### Floor Intelligence")

    st.caption(
        f"{building_type} | {hour:02d}:00"
    )

    for _, row in current.iloc[::-1].iterrows():

        utilization = float(row["utilization"])
        occupants = int(row["occupants"])
        capacity = int(row["capacity"])
        lighting = float(row["lighting_kw"])

        floor = escape(str(row["floor"]))
        usage = escape(str(row["usage"]))

        if utilization >= 80:
            color = "#ef4444"
            status = "HIGH OCCUPANCY"

        elif utilization >= 40:
            color = "#facc15"
            status = "MODERATE OCCUPANCY"

        else:
            color = "#22c55e"
            status = "LOW OCCUPANCY"

        progress = max(0, min(100, utilization))

        st.markdown(f"""
<div class="floor-card"
style="border-left:3px solid {color};">

<div class="floor-number">{floor}</div>

<div class="floor-name">{usage}</div>

<div style="display:flex;
justify-content:space-between;
align-items:center;">

<span class="floor-details">
{occupants} / {capacity} people
</span>

<span style="color:{color};
font-size:22px;font-weight:700;">
{utilization:.1f}%
</span>

</div>

<div class="floor-progress">
<div style="width:{progress}%;
height:100%;background:{color};">
</div>
</div>

<div style="color:{color};
font-size:11px;font-weight:700;">
● {status}
</div>

<div class="floor-details">
Lighting demand:
<span style="color:#38bdf8;">
{lighting:.2f} kW
</span>
</div>

</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style="display:flex;
justify-content:center;
flex-wrap:wrap;
gap:25px;
background:#111c30;
padding:15px;
border-radius:10px;
border:1px solid #263449;">

<span style="color:#22c55e;">
● LOW — Below 40%
</span>

<span style="color:#facc15;">
● MODERATE — 40% to below 80%
</span>

<span style="color:#ef4444;">
● HIGH — 80% and above
</span>

</div>
""", unsafe_allow_html=True)

st.caption(
    "Floor colours represent simulated occupancy "
    "utilization. Furniture and human figures "
    "are illustrative architectural representations."
)


# ==================================================
# FLOOR OCCUPANCY DETAILS
# ==================================================

st.subheader("👥 Floor Occupancy Details")

floor_table = current[[
    "floor",
    "usage",
    "capacity",
    "occupants",
    "utilization",
    "lighting_kw"
]].copy()

floor_table.columns = [
    "Floor",
    "Occupancy Type",
    "Capacity",
    "Current Occupants",
    "Utilization (%)",
    "Lighting Demand (kW)"
]

st.dataframe(
    floor_table.round(2),
    use_container_width=True,
    hide_index=True
)

# ==================================================
# FLOOR UTILIZATION GRAPH
# ==================================================

st.subheader("📊 Floor Utilization Analysis")

utilization_chart = px.bar(
    current,
    x="floor",
    y="utilization",
    color="utilization",
    color_continuous_scale=[
        [0, "#22c55e"],
        [0.4, "#eab308"],
        [0.8, "#ef4444"],
        [1, "#ef4444"]
    ],
    range_color=[0, 100],
    hover_data=[
        "usage",
        "capacity",
        "occupants"
    ],
    labels={
        "floor": "Building Floor",
        "utilization": "Occupancy (%)"
    },
    template="plotly_dark"
)

utilization_chart.update_yaxes(
    range=[0, 100]
)

st.plotly_chart(
    utilization_chart,
    use_container_width=True
)

st.divider()

# ==================================================
# OCCUPANCY AND LIGHTING HEATMAPS
# ==================================================

st.header("🌡️ Building Activity Analytics")

left, right = st.columns(2)

with left:

    st.subheader("Hourly Occupancy Heatmap")

    heat = architecture.pivot(
        index="floor",
        columns="hour",
        values="occupants"
    )

    occupancy_fig = go.Figure(
        go.Heatmap(
            z=heat.values,
            x=heat.columns,
            y=heat.index,
            colorscale="Viridis",
            zmin=0,
            zmax=max(
                item[1]
                for item in BUILDINGS[building_type]
            ),
            colorbar=dict(title="People"),
            hovertemplate=(
                "Floor: %{y}<br>"
                "Hour: %{x}:00<br>"
                "Occupants: %{z}"
                "<extra></extra>"
            )
        )
    )

    occupancy_fig.update_layout(
        template="plotly_dark",
        xaxis_title="Hour of Day",
        yaxis_title="Building Floor",
        height=400
    )

    st.plotly_chart(
        occupancy_fig,
        use_container_width=True
    )

    st.caption(
        "Darker colours indicate fewer occupants. "
        "Brighter colours indicate more occupants. "
        "Similar colours indicate similar values."
    )

with right:

    st.subheader("Hourly Lighting Demand")

    lighting = architecture.pivot(
        index="floor",
        columns="hour",
        values="lighting_kw"
    )

    lighting_fig = go.Figure(
        go.Heatmap(
            z=lighting.values,
            x=lighting.columns,
            y=lighting.index,
            colorscale="YlOrRd",
            zmin=0,
            zmax=max(
                item[1]
                for item in BUILDINGS[building_type]
            ) * 0.08,
            colorbar=dict(title="kW"),
            hovertemplate=(
                "Floor: %{y}<br>"
                "Hour: %{x}:00<br>"
                "Lighting: %{z:.2f} kW"
                "<extra></extra>"
            )
        )
    )

    lighting_fig.update_layout(
        template="plotly_dark",
        xaxis_title="Hour of Day",
        yaxis_title="Building Floor",
        height=400
    )

    st.plotly_chart(
        lighting_fig,
        use_container_width=True
    )

    st.caption(
        "Yellow indicates lower lighting demand. "
        "Orange and red indicate higher demand. "
        "Values are estimated power in kW, not lux."
    )

# ==================================================
# DAYLIGHT AND OCCUPANCY PATTERNS
# ==================================================

st.subheader("☀️ Daily Building Activity")

hourly = architecture.groupby(
    "hour",
    as_index=False
).agg(
    occupants=("occupants", "sum"),
    lighting_kw=("lighting_kw", "sum"),
    daylight=("daylight", "mean")
)

left, right = st.columns(2)

with left:

    activity_fig = px.area(
        hourly,
        x="hour",
        y="occupants",
        template="plotly_dark",
        title="Hourly Building Occupancy",
        color_discrete_sequence=["#22d3ee"],
        labels={
            "hour": "Hour",
            "occupants": "People"
        }
    )

    st.plotly_chart(
        activity_fig,
        use_container_width=True
    )

with right:

    light_fig = px.line(
        hourly,
        x="hour",
        y="lighting_kw",
        markers=True,
        template="plotly_dark",
        title="Estimated Lighting Power",
        color_discrete_sequence=["#f59e0b"],
        labels={
            "hour": "Hour",
            "lighting_kw": "Power (kW)"
        }
    )

    st.plotly_chart(
        light_fig,
        use_container_width=True
    )

st.info(
    "The lighting simulation assumes that "
    "artificial lighting demand increases with "
    "occupancy and decreases with daylight. "
    "It does not account for measured illuminance, "
    "weather, window orientation or fixture design."
)

st.divider()

# ==================================================
# MACHINE LEARNING ENERGY ANALYTICS
# ==================================================

st.header("🧠 AI Energy Prediction & Optimization")

st.warning(
    "The architectural occupancy and lighting "
    "simulations are independent of the existing "
    "ML energy prediction model. Changing the "
    "architectural building type does not retrain "
    "or change the ML energy predictions."
)

energy_fig = px.line(
    d,
    x="hour",
    y=[
        "baseline_kwh",
        "optimized_kwh"
    ],
    template="plotly_dark",
    color_discrete_sequence=[
        "#ef4444",
        "#22c55e"
    ],
    labels={
        "hour": "Hour of Day",
        "value": "Energy (kWh)",
        "variable": "Scenario"
    }
)

energy_fig.update_layout(
    title="Baseline vs Optimized Energy Consumption"
)

st.plotly_chart(
    energy_fig,
    use_container_width=True
)

st.caption(
    "Red represents baseline predicted consumption. "
    "Green represents the optimized scenario."
)

# ==================================================
# MODEL COMPARISON
# ==================================================

st.subheader("🤖 Machine Learning Model Comparison")

st.write(
    "Regression models are compared using "
    "validation MAE. Test metrics are reported "
    "on held-out chronological data."
)

st.dataframe(
    metrics,
    use_container_width=True,
    hide_index=True
)

with st.expander("View Detailed Energy Simulation Data"):

    st.dataframe(
        d,
        use_container_width=True,
        hide_index=True
    )

st.warning(
    "Predicted savings are not verified physical "
    "savings. Setpoint changes require comfort "
    "and HVAC safety checks. Observational data "
    "cannot establish causal effects."
)

# ==================================================
# DOWNLOAD REPORTS
# ==================================================

st.divider()

st.header("📥 Download Simulation Reports")

c1, c2, c3 = st.columns(3)

with c1:

    st.download_button(
        "Download Energy CSV",
        d.to_csv(index=False),
        "energy_scenario_v21.csv",
        mime="text/csv",
        use_container_width=True
    )

with c2:

    st.download_button(
        "Download Energy PDF",
        pdf_report(d, source, winner),
        "energy_report_v21.pdf",
        mime="application/pdf",
        use_container_width=True
    )

with c3:

    st.download_button(
        "Download Architecture CSV",
        architecture.to_csv(index=False),
        "architecture_v21.csv",
        mime="text/csv",
        use_container_width=True
    )

# ==================================================
# PROJECT GUIDE AND FAQ
# ==================================================

st.divider()

st.header("📖 Understand This Project")

st.caption(
    "Explore the purpose, methodology and "
    "limitations of Smart Building AI V2.1."
)

with st.expander("🏙️ What is the purpose of this project?"):

    st.write("""
    This project explores the intersection of
    Artificial Intelligence, Machine Learning,
    Architecture and Sustainable Building Design.

    It predicts energy consumption and provides
    an architectural simulation of occupancy
    and lighting demand.
    """)

with st.expander("🏢 Why is a 3D building displayed?"):

    st.write("""
    The 3D building provides a spatial representation
    of simulated building activity.

    Instead of viewing only numerical graphs,
    users can explore a five-floor structure
    and inspect floor-level occupancy.

    The building includes columns, slabs, windows,
    an entrance and illustrative rooftop equipment.
    """)

with st.expander("👥 What is building occupancy type?"):

    st.markdown("""
    Occupancy type describes how a building
    or individual space is used.

    - **Commercial:** Employees and visitors.
    - **Residential:** Residents and common spaces.
    - **Educational:** Students and faculty.
    - **Hospital:** Patients and healthcare staff.

    Each category has an illustrative capacity
    and daily activity schedule.
    """)

with st.expander("🎨 What do the building colours mean?"):

    st.markdown("""
    Window colours represent occupancy utilization.

    - 🟢 Green: Below 40%.
    - 🟡 Yellow: 40% to below 80%.
    - 🔴 Red: 80% and above.

    They do not represent actual lighting intensity,
    structural safety or energy efficiency.
    """)

    st.latex(
        r"Utilization = "
        r"\frac{Occupants}{Capacity}\times100"
    )

with st.expander("🌡️ Why are some heatmap colours similar?"):

    st.write("""
    A heatmap assigns colours to numerical values.

    Similar occupancy values naturally produce
    similar colours. This does not necessarily
    indicate an error.

    The updated simulation uses building-specific
    activity schedules and floor-level variation
    instead of fixed floor occupancy percentages.
    """)

with st.expander("💡 How does the lighting simulation work?"):

    st.write("""
    Lighting demand is estimated from occupancy
    and a simplified daylight availability model.

    The simulation assumes 0.08 kW per occupant
    at full lighting demand, with daylight reducing
    artificial lighting requirements.

    This is an illustrative assumption,
    not measured lighting performance.
    """)

    st.latex(
        r"P_{lighting}=N\times0.08"
        r"\times(1-0.7D)"
    )

    st.caption(
        "N = occupants, D = daylight availability "
        "index between 0 and 1."
    )

with st.expander("🧠 How does machine learning work?"):

    st.markdown("""
    The application compares three regression models:

    - Linear Regression
    - Random Forest
    - Gradient Boosting

    The model with the lowest validation MAE
    is selected for energy prediction.

    Inputs include outdoor temperature,
    occupancy, cooling setpoint and hour.
    """)

with st.expander("⚡ What is energy optimization?"):

    st.write("""
    The application compares predicted energy
    consumption under baseline and alternative
    cooling setpoints.

    It selects the lowest predicted energy
    consumption among the evaluated setpoints.

    These results require physical validation
    and occupant comfort assessment.
    """)

    st.latex(
        r"Savings(\%)="
        r"\frac{E_{baseline}-E_{optimized}}"
        r"{E_{baseline}}\times100"
    )

with st.expander("📊 What do R², MAE and RMSE mean?"):

    st.markdown("""
    - **R²:** Proportion of target variation
      explained by the model relative to a
      constant-mean baseline.
    - **MAE:** Mean absolute prediction error.
    - **RMSE:** Prediction error metric that
      penalizes larger errors more heavily.

    Higher R² and lower MAE and RMSE generally
    indicate better predictive performance
    on comparable test data.
    """)

with st.expander("☀️ Do the solar panels generate energy?"):

    st.write("""
    The rooftop solar panels are currently
    illustrative architectural elements.

    Solar power generation, battery storage
    and renewable energy optimization are
    possible future developments.
    """)

with st.expander("⚠️ Current Project Limitations"):

    st.markdown("""
    - Default ML dataset is synthetic.
    - No real-time physical sensor integration.
    - Occupancy schedules are simulated.
    - Lighting demand uses simplified assumptions.
    - Architecture and ML simulations are independent.
    - No structural engineering validation.
    - No measured daylight or lighting intensity.
    - Solar panels are illustrative only.
    - Energy savings require real-world validation.
    - HVAC changes require comfort and safety checks.
    """)

with st.expander("🚀 Future Development"):

    st.markdown("""
    - Real-time IoT sensor integration.
    - BIM and IFC building model integration.
    - Room-level occupancy prediction.
    - Architectural floor plan generation.
    - Solar energy prediction.
    - Real-world lighting analysis.
    - Floor-level HVAC energy prediction.
    - Integrated architectural and ML simulations.
    - Sustainable building optimization.
    """)

# ==================================================
# PROJECT FOOTER
# ==================================================

st.divider()

st.markdown("### 👨‍💻 About the Developer")

st.markdown("""
**M Rakesh**

B.Tech Computer Science and Engineering — AI & ML

SRM Institute of Science and Technology

Exploring Artificial Intelligence, Machine Learning,
Architecture and Sustainable Intelligent Systems.
""")

st.markdown(
    "[GitHub Profile]"
    "(https://github.com/mrakesh-1811)"
    " | "
    "[Project Source Code]"
    "(https://github.com/mrakesh-1811/"
    "ai-smart-building-energy-optimizer)"
)

st.caption(
    "Smart Building AI V2.1 | "
    "Architectural Intelligence & Occupancy Simulation"
)
