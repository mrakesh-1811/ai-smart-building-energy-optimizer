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
