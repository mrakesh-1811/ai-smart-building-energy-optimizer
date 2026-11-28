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




 
# ==================================================
# INTERIOR FURNITURE
# ==================================================

def desk(fig, x, y, z):

    # Table surface
    cuboid(fig, x, y, z + 0.8,
           1.4, 0.8, 0.12, "#a78b6b")

    # Table legs
    for dx in [0.05, 1.25]:
        for dy in [0.05, 0.65]:
            cuboid(fig, x + dx, y + dy, z,
                   0.1, 0.1, 0.8, "#64748b")

    # Computer monitor
    cuboid(fig, x + 0.4, y + 0.55, z + 0.92,
           0.65, 0.12, 0.45, "#172554")

    # Chair
    cuboid(fig, x + 0.4, y - 0.65, z + 0.4,
           0.55, 0.55, 0.15, "#475569")

    cuboid(fig, x + 0.4, y - 0.65, z + 0.55,
           0.55, 0.12, 0.6, "#334155")


def bed(fig, x, y, z, hospital=False):

    # Bed frame
    cuboid(fig, x, y, z,
           1.4, 2.2, 0.4, "#94a3b8")

    # Mattress
    cuboid(fig, x, y, z + 0.4,
           1.4, 2.2, 0.22, "#f1f5f9")

    # Blanket
    cuboid(fig, x + 0.05, y + 0.05, z + 0.62,
           1.3, 1.5, 0.08,
           "#67e8f9" if hospital else "#818cf8")

    # Pillow
    cuboid(fig, x + 0.25, y + 1.65, z + 0.62,
           0.9, 0.4, 0.12, "#ffffff")


def sofa(fig, x, y, z):

    cuboid(fig, x, y, z,
           2.2, 0.9, 0.45, "#64748b")

    cuboid(fig, x, y + 0.7, z + 0.45,
           2.2, 0.2, 0.65, "#475569")

    for dx in [0, 2.0]:
        cuboid(fig, x + dx, y, z + 0.45,
               0.2, 0.9, 0.3, "#475569")


def meeting_table(fig, x, y, z):

    cuboid(fig, x, y, z + 0.8,
           3.5, 1.4, 0.15, "#a78b6b")

    for dx in [0.2, 3.1]:
        cuboid(fig, x + dx, y + 0.2, z,
               0.2, 1.0, 0.8, "#64748b")

    for dx in [0.2, 1.4, 2.6]:

        cuboid(fig, x + dx, y - 0.7, z + 0.4,
               0.6, 0.6, 0.2, "#334155")

        cuboid(fig, x + dx, y + 1.6, z + 0.4,
               0.6, 0.6, 0.2, "#334155")


def person(fig, x, y, z, color, label):

    # Body
    cuboid(fig, x, y, z + 0.55,
           0.3, 0.22, 0.65, color, label)

    # Head
    cuboid(fig, x + 0.04, y, z + 1.2,
           0.22, 0.22, 0.25, "#e8b894", label)

    # Legs
    for dx in [0, 0.18]:
        cuboid(fig, x + dx, y, z,
               0.12, 0.2, 0.55, "#334155")


# ==================================================
# TRANSPARENT ARCHITECTURAL DIGITAL TWIN
# ==================================================

def architectural_building(data, hour):

    fig = go.Figure()

    selected = data[
        data["hour"] == hour
    ].reset_index(drop=True)

    # Building foundation
    cuboid(fig, -1, -1, -0.4,
           14, 10, 0.4, "#64748b")

    for i, row in selected.iterrows():

        z = i * 3.4

        utilization = row["utilization"]
        occupants = int(row["occupants"])
        capacity = int(row["capacity"])
        usage = row["usage"]

        # Dynamic occupancy status
        if utilization >= 80:

            color = "#ef4444"
            status = "HIGH OCCUPANCY"

        elif utilization >= 40:

            color = "#eab308"
            status = "MODERATE OCCUPANCY"

        else:

            color = "#22c55e"
            status = "LOW OCCUPANCY"

        info = (
            f"<b>{row['floor']} - {usage}</b>"
            f"<br>Status: {status}"
            f"<br>Occupants: {occupants}"
            f"<br>Capacity: {capacity}"
            f"<br>Utilization: {utilization:.1f}%"
            f"<br>Lighting: "
            f"{row['lighting_kw']:.2f} kW"
        )

        # ==========================================
        # COLOUR-CODED FLOOR SLAB
        # ==========================================

        cuboid(fig, 0, 0, z,
               12, 8, 0.22,
               color, info, 0.85)

        floor_z = z + 0.22

        # ==========================================
        # STRUCTURAL COLUMNS
        # ==========================================

        for x in [0, 5.85, 11.7]:
            for y in [0, 7.7]:

                cuboid(
                    fig, x, y, floor_z,
                    0.3, 0.3, 3.18,
                    "#94a3b8"
                )

        # ==========================================
        # TRANSPARENT GLASS WALLS
        # ==========================================

        glass = "#67e8f9"

        # Front wall
        cuboid(fig, 0, 0, floor_z,
               12, 0.05, 3.18,
               glass, "", 0.06)

        # Rear wall
        cuboid(fig, 0, 7.95, floor_z,
               12, 0.05, 3.18,
               glass, "", 0.10)

        # Left wall
        cuboid(fig, 0, 0, floor_z,
               0.05, 8, 3.18,
               glass, "", 0.08)

        # Right wall
        cuboid(fig, 11.95, 0, floor_z,
               0.05, 8, 3.18,
               glass, "", 0.08)

        # ==========================================
        # INTERIOR FURNITURE
        # ==========================================

        usage_lower = usage.lower()

        if any(word in usage_lower for word in [
            "residential", "patient", "specialized"
        ]):

            for x in [1, 4, 7, 10]:

                bed(
                    fig, x, 4, floor_z,
                    hospital=(
                        "residential" not in usage_lower
                    )
                )

            if "residential" in usage_lower:
                sofa(fig, 1, 1, floor_z)

        elif any(word in usage_lower for word in [
            "reception", "lobby", "common area"
        ]):

            sofa(fig, 1, 5, floor_z)
            sofa(fig, 5, 5, floor_z)
            sofa(fig, 9, 5, floor_z)

            cuboid(fig, 4, 2, floor_z,
                   4, 1.2, 1.1,
                   "#a78b6b")

        elif any(word in usage_lower for word in [
            "conference", "meeting", "seminar"
        ]):

            meeting_table(fig, 1, 3, floor_z)
            meeting_table(fig, 7, 3, floor_z)

        else:

            # Office, classroom, library
            # or laboratory workstations

            for x in [1, 4, 7, 10]:
                for y in [2, 5]:

                    desk(fig, x, y, floor_z)

        # ==========================================
        # REPRESENTATIVE OCCUPANT FIGURES
        # ==========================================

        # Up to eight representative figures.
        # The exact count is shown in the label.

        visible_people = min(
            8,
            int(np.ceil(utilization / 100 * 8))
        )

        for p in range(visible_people):

            px = 1.3 + (p % 4) * 2.8
            py = 0.8 + (p // 4) * 2.8

            person(
                fig, px, py, floor_z,
                color, info
            )

        # ==========================================
        # FLOATING FLOOR INFORMATION
        # ==========================================import numpy as np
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

        fig.add_trace(go.Scatter3d(

            x=[13.0],
            y=[0],
            z=[z + 1.6],

            mode="markers+text",

            text=[
                f"{row['floor']} | {usage}"
                f"<br>{occupants}/{capacity} people"
                f"<br>{utilization:.1f}% | {status}"
            ],

            textposition="middle right",

            textfont=dict(
                color=color,
                size=12
            ),

            marker=dict(
                size=5,
                color=color
            ),

            hovertext=[info],
            hoverinfo="text",
            showlegend=False

        ))

    # ==============================================
    # TRANSPARENT ROOFTOP
    # ==============================================

    cuboid(fig, 0, 0, 17,
           12, 8, 0.2,
           "#94a3b8", "", 0.18)

    # ==============================================
    # OCCUPANCY LEGEND
    # ==============================================

    for label, color in [

        ("Low: below 40%", "#22c55e"),
        ("Moderate: 40% to below 80%", "#eab308"),
        ("High: 80% and above", "#ef4444")

    ]:

        fig.add_trace(go.Scatter3d(

            x=[None],
            y=[None],
            z=[None],

            mode="markers",

            marker=dict(
                size=8,
                color=color
            ),

            name=label,
            showlegend=True

        ))

    # ==============================================
    # CAMERA AND DISPLAY SETTINGS
    # ==============================================

    fig.update_layout(

        template="plotly_dark",

        title=dict(
            text=(
                "TRANSPARENT ARCHITECTURAL DIGITAL TWIN"
                f"<br><sup>Occupancy simulation | "
                f"{hour:02d}:00</sup>"
            ),
            font=dict(
                size=19,
                color="#22d3ee"
            )
        ),

        height=780,

        paper_bgcolor="#080e1c",

        margin=dict(
            l=0, r=0, t=75, b=40
        ),

        legend=dict(
            orientation="h",
            x=0,
            y=-0.03
        ),

        scene=dict(

            bgcolor="#080e1c",

            aspectmode="data",

            xaxis=dict(
                visible=False,
                range=[-1, 20]
            ),

            yaxis=dict(
                visible=False
            ),

            zaxis=dict(
                visible=False
            ),

            camera=dict(

                eye=dict(
                    x=1.9,
                    y=-2.5,
                    z=1.4
                )

            )
        )
    )

    return fig
