import numpy as np
import pandas as pd
import plotly.graph_objects as go

BUILDINGS = {
    "Commercial Office": [
        ("Reception and Lobby", 40),
        ("Administration", 60),
        ("Open Workspace", 100),
        ("Engineering Office", 80),
        ("Conference Rooms", 50)
    ],
    "Residential Apartment": [
        ("Lobby and Common Area", 30),
        ("Residential Units", 50),
        ("Residential Units", 50),
        ("Residential Units", 50),
        ("Residential Units", 50)
    ],
    "Educational Building": [
        ("Administration", 40),
        ("Classrooms", 100),
        ("Computer Laboratories", 80),
        ("Library", 60),
        ("Seminar Hall", 120)
    ],
    "Hospital": [
        ("Reception and OPD", 100),
        ("Diagnostic Centre", 60),
        ("Patient Wards", 80),
        ("Medical Staff Area", 50),
        ("Specialized Care", 60)
    ]
}


def occupancy_data(building_type, peak):

    rows = []

    for floor, (usage, capacity) in enumerate(
        BUILDINGS[building_type], start=1
    ):
        for hour in range(24):

            if building_type == "Residential Apartment":
                activity = 0.85 if hour < 8 or hour >= 18 else 0.35

            elif building_type == "Hospital":
                activity = 0.8 if 8 <= hour < 20 else 0.55

            elif building_type == "Educational Building":
                activity = 0.9 if 8 <= hour < 17 else 0.05

            else:
                activity = 0.9 if 9 <= hour < 18 else 0.08

            variation = (
                0.75 + 0.25 *
                np.sin((hour + floor * 2) * np.pi / 12)
            )

            demand = capacity * activity * variation

            daylight = max(
                0, np.sin((hour - 6) * np.pi / 12)
            )

            rows.append({
                "hour": hour,
                "floor": f"F{floor}",
                "usage": usage,
                "capacity": capacity,
                "demand": demand,
                "daylight": daylight
            })

    df = pd.DataFrame(rows)

    max_total = df.groupby("hour")["demand"].sum().max()

    scale = min(1, peak / max_total) if max_total else 0

    df["occupants"] = (
        df["demand"] * scale
    ).round().astype(int)

    df["utilization"] = (
        df["occupants"] / df["capacity"] * 100
    )

    # Illustrative lighting assumptions:
    # 0.08 kW per occupant at full lighting demand.
    df["lighting_kw"] = (
        df["occupants"] * 0.08 *
        (1 - 0.7 * df["daylight"])
    ).round(2)

    return df


def cuboid(fig, x, y, z, w, d, h,
           color, label="", opacity=1):

    fig.add_trace(go.Mesh3d(
        x=[x, x+w, x+w, x,
           x, x+w, x+w, x],

        y=[y, y, y+d, y+d,
           y, y, y+d, y+d],

        z=[z, z, z, z,
           z+h, z+h, z+h, z+h],

        i=[0, 0, 4, 4, 0, 0,
           1, 1, 2, 2, 3, 3],

        j=[1, 2, 5, 6, 1, 5,
           2, 6, 3, 7, 0, 4],

        k=[2, 3, 6, 7, 5, 4,
           6, 5, 7, 6, 4, 7],

        color=color,
        opacity=opacity,
        hovertext=label,
        hoverinfo="text" if label else "skip",
        flatshading=True,
        showlegend=False
    ))


def architectural_building(data, hour):

    fig = go.Figure()

    selected = data[data["hour"] == hour]

    # Foundation
    cuboid(fig, -1, -1, -0.4,
           14, 10, 0.4, "#64748b")

    for i, (_, row) in enumerate(selected.iterrows()):

        z = i * 3.4

        utilization = row["utilization"]

        if utilization >= 80:
            color = "#ef4444"
        elif utilization >= 40:
            color = "#eab308"
        else:
            color = "#22c55e"

        info = (
            f"{row['floor']} - {row['usage']}"
            f"<br>Occupants: {row['occupants']}"
            f"<br>Capacity: {row['capacity']}"
            f"<br>Utilization: {utilization:.1f}%"
            f"<br>Lighting: {row['lighting_kw']:.2f} kW"
        )

        # Main concrete structure
        cuboid(fig, 0, 0, z,
               12, 8, 3.1, "#cbd5e1", info)

        # Floor slab
        cuboid(fig, -0.15, -0.15, z+3.1,
               12.3, 8.3, 0.3, "#94a3b8")

        # Front windows
        for x in [0.6, 2.9, 5.2, 7.5, 9.8]:

            cuboid(fig, x, -0.08, z+0.6,
                   1.6, 0.1, 2.0,
                   color, info)

        # Side windows
        for y in [0.7, 3.0, 5.3]:

            cuboid(fig, 12, y, z+0.6,
                   0.1, 1.5, 2.0,
                   color, info)

        # Structural columns
        for x in [0, 4, 8, 11.7]:

            cuboid(fig, x, -0.12, z,
                   0.3, 0.25, 3.1,
                   "#475569")

    # Main entrance
    cuboid(fig, 4.8, -0.2, 0,
           2.4, 0.25, 2.7, "#164e63")

    # Entrance steps
    cuboid(fig, 4.3, -0.9, -0.15,
           3.4, 0.9, 0.15, "#94a3b8")

    # Rooftop
    cuboid(fig, -0.2, -0.2, 17,
           12.4, 8.4, 0.3, "#64748b")

    # Rooftop equipment
    cuboid(fig, 8, 4, 17.3,
           2.5, 2, 1.2, "#94a3b8",
           "Illustrative rooftop HVAC equipment")

    # Decorative solar panels
    for x in [1, 3.2, 5.4]:

        cuboid(fig, x, 1, 17.5,
               1.8, 3, 0.15, "#1e40af",
               "Illustrative rooftop solar panel")

    fig.update_layout(
        template="plotly_dark",
        height=650,
        margin=dict(l=0, r=0, t=20, b=0),

        scene=dict(
            aspectmode="data",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            camera=dict(
                eye=dict(x=1.8, y=-2.2, z=1.3)
            )
        )
    )

    return fig
