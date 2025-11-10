import os, json, argparse
import numpy as np
import pandas as pd
from src.reactor import Reactor
from src.pid import PID
from src.policy import dosing_policy
from src.kpis import time_to_conversion

os.makedirs("artifacts", exist_ok=True)

def simulate_once(ffa, sp, hold_min, seed=0):
    np.random.seed(seed)
    cat, meoh = dosing_policy(ffa)
    r = Reactor()
    pid = PID( kp=4.0, ki=0.12, kd=0.0, umin=25.0, umax=95.0 )
    dt=2.0
    # warmup
    while r.t < 15*60:
        u = pid.step(sp, r.T, dt)
        r.step(dt, T_jacket=u, catalyst_wt=cat)
    # hold
    while r.t < (15+hold_min)*60:
        u = pid.step(sp, r.T, dt)
        r.step(dt, T_jacket=u, catalyst_wt=cat)
    return r.conv, r.t

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ffa", type=float, default=6.0)
    args = ap.parse_args()

    rows = []
    for sp in np.linspace(55, 68, 6):
        for hold in [25, 35, 45, 60]:
            conv, t = simulate_once(args.ffa, sp, hold, seed=1)
            rows.append({"sp_C": float(sp), "hold_min": float(hold), "final_conv": float(conv), "batch_time_min": round(t/60.0,2)})
    df = pd.DataFrame(rows)
    df.to_csv("artifacts/opt_results.csv", index=False)
    # Pareto (best conv for each time) is just sorting/filter here; plotting optional

    # Simple Pareto extraction
    df = df.sort_values(["batch_time_min","final_conv"], ascending=[True,False])
    pareto = []
    best = -1
    for _, r in df.iterrows():
        if r["final_conv"] > best:
            pareto.append(r)
            best = r["final_conv"]
    pdf = pd.DataFrame(pareto)
    pdf.to_csv("artifacts/pareto.csv", index=False)

    # Plot
    import matplotlib.pyplot as plt
    plt.figure(figsize=(6,4))
    plt.scatter(df["batch_time_min"], df["final_conv"], s=25, label="grid")
    plt.plot(pdf["batch_time_min"], pdf["final_conv"], linewidth=2, label="pareto")
    plt.xlabel("Batch Time (min)")
    plt.ylabel("Final Conversion")
    plt.legend(); plt.tight_layout()
    plt.savefig("artifacts/pareto.png", dpi=160)
    print("Saved opt results to artifacts/.")

if __name__ == "__main__":
    main()
