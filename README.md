
<div align="center">

# ⚡ AI Smart Building Energy Optimizer | V2.0

**AI × Architecture × Sustainable Infrastructure**

*Machine learning energy forecasting and a simulation-based building digital twin.*

![Python](https://img.shields.io/badge/Python-111827?style=for-the-badge&logo=python&logoColor=22D3EE)
![Streamlit](https://img.shields.io/badge/Streamlit-111827?style=for-the-badge&logo=streamlit&logoColor=22D3EE)
![Scikit-learn](https://img.shields.io/badge/Scikit--learn-111827?style=for-the-badge&logo=scikitlearn&logoColor=A78BFA)
![Plotly](https://img.shields.io/badge/Plotly-111827?style=for-the-badge&logo=plotly&logoColor=22D3EE)
![Tests](https://img.shields.io/badge/Local_tests-7_passed-0891B2?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-2.0-7C3AED?style=for-the-badge)

[![Live Demo](https://img.shields.io/badge/Launch_Live_Demo-0891B2?style=for-the-badge&logo=streamlit&logoColor=white)](https://ai-smart-building-energy-optimizer.streamlit.app/)
[![Source](https://img.shields.io/badge/Source_Code-111827?style=for-the-badge&logo=github&logoColor=22D3EE)](https://github.com/mrakesh-1811/ai-smart-building-energy-optimizer)
[![CI](https://img.shields.io/badge/Workflow-View_runs-7C3AED?style=for-the-badge)](https://github.com/mrakesh-1811/ai-smart-building-energy-optimizer/actions)

</div>

## Overview

An AI engineering portfolio project exploring how machine learning can support energy-aware building design and HVAC scenario analysis. V2 compares three regression models, simulates 24-hour electricity demand and evaluates candidate cooling setpoints. An interactive dashboard presents an illustrative five-floor building, occupancy patterns, cost and carbon estimates.

> Research prototype: no live sensors, physical HVAC control or validated BIM geometry. Results are predictions from synthetic data, not measured savings.

## Dashboard

![V2 dashboard and 3D building](reports/dashboard-v2.png)

![V2 occupancy heatmap and model comparison](reports/analytics-v2.png)

Screenshots from the locally running V2 application.

## Features

- Interactive Plotly 3D five-floor building and simulated hourly occupancy heatmap.
- Adjustable outdoor temperature, peak occupancy, current HVAC setpoint, electricity tariff and carbon factor.
- Chronological model comparison and validation-based model selection.
- Hourly baseline versus optimized energy predictions and candidate setpoint search.
- User-provided CSV adapter with numeric validation; no measured dataset bundled.
- Downloadable scenario CSV and PDF reports.
- Pytest regression tests and GitHub Actions workflow configuration.

## System architecture

```mermaid
flowchart TD
    A[Synthetic hourly CSV] --> C[Validate and prepare data]
    B[User CSV upload] --> C
    C --> D[Chronological 60 / 20 / 20 split]
    D --> E[Train three regression models]
    E --> F[Select lowest validation MAE]
    F --> G[Refit on first 80 percent]
    G --> H[Evaluate on final 20 percent]
    G --> I[24-hour scenario engine]
    J[User scenario inputs] --> I
    I --> K[Streamlit and Plotly dashboard]
    H --> K
    I --> L[CSV and PDF reports]
```

```mermaid
flowchart LR
    A[Hourly temperature and occupancy] --> B[Baseline prediction]
    A --> C[Candidate setpoints up to 27 C]
    C --> D[Minimum predicted demand per hour]
    B --> E[Energy difference]
    D --> E
    E --> F[Cost estimate]
    E --> G[Carbon estimate]
```

## Model evaluation

8,760 synthetic hourly records; chronological 60/20/20 split, with 1,752 held-out test records. Models are selected by validation MAE, then refitted on the first 80% of records.

| Model | Validation MAE | Test MAE | Test RMSE | Test R² |
|---|---:|---:|---:|---:|
| Linear Regression | 1.9661 | 1.5696 | 2.1485 | 0.9809 |
| Random Forest | 1.7238 | 1.3564 | 1.6953 | 0.9881 |
| **Gradient Boosting** | **1.5063** | **1.3230** | **1.6632** | **0.9886** |

MAE and RMSE are in kWh per hourly record. Gradient Boosting was selected by validation MAE. High synthetic-data accuracy does not demonstrate real-building generalization.

## Example 24-hour simulation

| Metric | Result |
|---|---:|
| Baseline demand | 1,291.02 kWh |
| Optimized demand | 1,087.29 kWh |
| Predicted energy reduction | 203.73 kWh (15.78%) |
| Estimated cost savings | INR 1,629.86 |
| Estimated avoided emissions | 142.61 kg CO2e |

Default scenario: 35°C outdoor temperature input, 70 peak occupants, 23°C current setpoint, INR 8/kWh tariff and 0.7 kg CO2e/kWh emission factor. The simulation varies temperature and occupancy over the day. Tariff and emission factors are illustrative, not official values. Candidate setpoints are evaluated in 0.5°C increments up to 27°C; the search does not enforce thermal comfort or equipment constraints.

## Run locally

```bash
git clone https://github.com/mrakesh-1811/ai-smart-building-energy-optimizer.git
cd ai-smart-building-energy-optimizer
python -m pip install -r requirements.txt
python -m pytest -q tests/
python -m streamlit run app.py
```

Open http://localhost:8501. The V2 application trains models from the bundled CSV or an uploaded dataset; running the legacy `train.py` is not required. Python 3.13 was used in the local Windows test run.

## Dataset adapter

Upload at least 100 chronological hourly rows via the sidebar. Required numeric columns:

| Column | Meaning |
|---|---|
| `outdoor_temp` | Outdoor temperature (°C) |
| `occupancy` | Occupants (people) |
| `setpoint` | HVAC setpoint (°C) |
| `hour` | Hour of day (0–23) |
| `energy_kwh` | Hourly whole-building energy (kWh) |

Optional `timestamp` column for sorting. Use consistent units and chronological records. Potential research source: [Building Data Genome 2](https://github.com/buds-lab/building-data-genome-project-2); weather, occupancy and setpoint measurements may need separate sources. Do not fabricate missing measurements. Real-data validation is pending.

## Reports and reproducibility

| Resource | Description |
|---|---|
| [V2 model comparison](reports/v2_model_comparison.csv) | Validation and test metrics |
| [V2 scenario CSV](reports/v2_scenario.csv) | Hourly simulated results |
| [V2 sample PDF](reports/v2_sample.pdf) | Example simulation report |
| [V2 test log](reports/v2_tests.txt) | Original four V2 tests |
| [V2 guide](V2_GUIDE.md) | Installation and data adapter |
| [V1 technical report](reports/TECHNICAL_REPORT.md) | Original model methodology |
| [V1 metrics](reports/metrics.json) | Original model evaluation |
| [V1 prediction plot](reports/predictions.png) | Legacy prediction visualization |
| [V1 feature importance](reports/importance.png) | Legacy model interpretation |

Combined V1/V2 local test run: **7 passed in 6.31 seconds**. Remote workflow status can be checked in the Actions tab.

## Repository structure

```text
app.py                    # V2 Streamlit application
twin_v2.py                # Model training, simulation, 3D and PDF engine
train.py                  # Legacy V1 training
requirements.txt          # Deployment dependencies
requirements-v2.txt       # V2 dependencies
tests/                    # V1 and V2 tests
reports/                  # Data, metrics, reports and screenshots
.github/workflows/        # CI workflows
V2_GUIDE.md               # Upgrade and data guide
```

## Limitations and roadmap

- Synthetic data and illustrative floor occupancy allocations are not actual building telemetry.
- Observational predictions and candidate searches cannot establish causal energy savings.
- No thermal comfort, humidity, ventilation or HVAC equipment constraints are enforced; do not connect to real HVAC controls.
- Future work: measured building data, time-series validation, comfort-aware optimization, BIM integration and sensor-connected digital twins.

## Author

**M Rakesh** — B.Tech CSE (AI & ML), SRM IST. Exploring AI engineering, architecture and intelligent building systems.

[GitHub profile](https://github.com/mrakesh-1811)
