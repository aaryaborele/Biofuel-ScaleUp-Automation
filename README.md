# Biofuel-ScaleUp-Automation

**Objective:** Automate biodiesel batch production (pretreatment → transesterification → washing) with a simulated plant: 
- PID temperature control for reactor jacket
- Catalyst & methanol dosing logic with safety interlocks
- Yield model vs. FFA, temperature, and residence time
- Parameter search to optimize yield and cycle time

**Why it matters:** Reliable, automated control shortens batch time, lowers energy use, and increases conversion—crucial for WCO variability at scale.

## Features
- **Dynamic reactor model:** Energy balance with jacket heat transfer and agitation.
- **PID control:** Tunable gains with anti-windup.
- **Dosing policies:** Safe methanol/catalyst dosing based on FFA.
- **Optimization:** Grid-search over {catalyst wt%, temp setpoint, hold time}.
- **KPIs:** conversion %, time-to-spec, temp RMSE, energy kWh (proxy), off-spec alarms.

## Quickstart
```bash
pip install -r requirements.txt
python scripts/run_batch.py --seed 7 --ffa 6.0 --volume_l 120
python scripts/optimize_yield.py --ffa 6.0
```

Artifacts:
- `artifacts/batch_summary.json` (conversion % / KPIs)
- `artifacts/temp_profile.png` (temperature + setpoint)
- `artifacts/opt_results.csv` (grid search surface)
- `artifacts/pareto.png` (yield vs. batch time)
```
