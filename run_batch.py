import os, json, argparse
import numpy as np
import matplotlib.pyplot as plt
from src.reactor import Reactor
from src.pid import PID
from src.policy import dosing_policy
from src.kpis import temp_rmse, energy_proxy, time_to_conversion

os.makedirs("artifacts", exist_ok=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffa", type=float, default=6.0)
    ap.add_argument("--volume_l", type=float, default=120.0)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--sp", type=float, default=62.0, help="Temp setpoint C")
    ap.add_argument("--hold_min", type=float, default=45.0)
    args = ap.parse_args()
    np.random.seed(args.seed)

    cat_wt, meoh = dosing_policy(args.ffa)
    r = Reactor(volume_l=args.volume_l)
    pid = PID( kp=4.0, ki=0.12, kd=0.0, umin=25.0, umax=95.0 )

    t_hist, T_hist, sp_hist, u_hist, X_hist = [], [], [], [], []
    dt = 2.0  # seconds
    heatup_min = 15.0

    # heat-up phase
    target = args.sp
    while (len(t_hist)==0 or (t_hist[-1] < heatup_min*60)):
        u = pid.step(target, r.T, dt)
        Tj = u    # Jacket temperature acts like manipulated variable
        T, X = r.step(dt, T_jacket=Tj, catalyst_wt=cat_wt)
        t_hist.append(r.t); T_hist.append(T); sp_hist.append(target); u_hist.append(u); X_hist.append(X)

    # hold phase
    hold_target = args.sp
    while (r.t < (heatup_min + args.hold_min)*60):
        u = pid.step(hold_target, r.T, dt)
        Tj = u
        T, X = r.step(dt, T_jacket=Tj, catalyst_wt=cat_wt)
        t_hist.append(r.t); T_hist.append(T); sp_hist.append(hold_target); u_hist.append(u); X_hist.append(X)

    # KPIs
    rmse = temp_rmse(sp_hist, T_hist)
    energy = energy_proxy(u_hist)
    t95 = time_to_conversion(t_hist, X_hist, target=0.95)

    summary = {
        "ffa_percent": args.ffa,
        "volume_l": args.volume_l,
        "catalyst_wt_percent": cat_wt,
        "meoh_ratio": meoh,
        "temp_setpoint_C": args.sp,
        "hold_min": args.hold_min,
        "conversion_final": round(float(X_hist[-1]),3),
        "time_to_95pct_s": None if t95 is None else round(float(t95),1),
        "temp_rmse_C": round(rmse,2),
        "energy_proxy_kWh": round(energy,3)
    }
    with open("artifacts/batch_summary.json","w") as f:
        json.dump(summary, f, indent=2)
    print("Summary:", summary)

    # Plot profile
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(9,5))
    ax1 = plt.gca()
    ax1.plot(np.array(t_hist)/60.0, T_hist, label="Reactor T (C)")
    ax1.plot(np.array(t_hist)/60.0, sp_hist, linestyle="--", label="Setpoint (C)")
    ax1.set_xlabel("Time (min)"); ax1.set_ylabel("Temperature (C)")
    ax2 = ax1.twinx()
    ax2.plot(np.array(t_hist)/60.0, X_hist, label="Conversion", alpha=0.6)
    ax2.set_ylabel("Conversion (0-1)")
    ax1.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig("artifacts/temp_profile.png", dpi=160)

if __name__ == "__main__":
    main()
