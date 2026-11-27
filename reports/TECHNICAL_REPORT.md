# Technical report — Smart building energy optimization

## Objective
Predict hourly energy from outdoor temperature, occupant count, cooling setpoint and hour; compare candidate setpoints from 22 to 26°C at 0.5°C increments.

## Methodology
8,760 synthetic hourly observations with deterministic random seed 42. Energy is simulated as 12 + 0.22 × occupants + 2.8 × max(outdoor temperature − setpoint, 0) + Gaussian noise (standard deviation 1.5). Train on first 7,008 hours; evaluate on final 1,752. Random forest: 100 trees, minimum leaf size 5. Baseline: training target mean.

## Results
MAE 1.349 kWh; RMSE 1.692 kWh; R² 0.98818; baseline MAE 14.724 kWh. Three automated tests passed, covering data validity, reproducibility and candidate bounds.

## Scenario
At 35°C outdoors, 70 occupants, hour 14, initial setpoint 23°C: predicted 61.047 kWh. Candidate 26°C predicts 53.589 kWh, a 12.217% modeled reduction.

## Limitations and next steps
This is a synthetic proof of concept. The model learns the simulated relationship and is not validated against real buildings. Comfort, humidity, ventilation, HVAC dynamics and causal savings require separate validation. Next: use real metered data, add weather and building attributes, compare seasonal holdouts and include comfort constraints. The dashboard has not been browser-tested.
