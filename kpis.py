import numpy as np

def temp_rmse(setpoints, temps):
    err = np.array(setpoints) - np.array(temps)
    return float(np.sqrt(np.mean(err**2)))

def energy_proxy(jacket_history):
    # proportional to heater setpoint over time (kW-hr proxy)
    # Convert per-second 'u' to kWh proxy
    return float(sum(jacket_history) / 3600.0)

def time_to_conversion(times, convs, target=0.95):
    for t, c in zip(times, convs):
        if c >= target:
            return float(t)
    return None
