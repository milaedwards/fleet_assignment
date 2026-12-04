# runs baseline check and the alpha sweep

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from variables import load_params
from model import solve

p = load_params()
R, K = p["R"], p["K"]
print(f"Current: cost = ${p['cost_base']:,.0f}, CO2 = {p['E_base']:,.0f} kg")

rows = []
hours_alpha0 = {}

for alpha in [0, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03]:
    m, x = solve(p, alpha)

    if m.SolCount == 0:
        print(f"\nalpha = {alpha:.1%}: infeasible")
        continue

    emissions = sum(p["E"][r, k] * x[r, k].X for r in R for k in K)
    print(f"\nalpha = {alpha:.1%}: cost = ${m.ObjVal:,.0f} " 
          f"({m.ObjVal / p['cost_base'] - 1:+.1%} vs current), "
          f"CO2 {1 - emissions / p['E_base']:.2%} below current, "
          f"gap {m.MIPGap:.3%}")

    for k in K:
        trips = round(sum(x[r, k].X for r in R))
        hours = sum(p["T"][r, k] * x[r, k].X for r in R)
        cap = 1.1 * p["N"][k] * p["U"][k]
        print(f"   {k:9s}: {trips:3d} trips, {hours:6.1f} of {cap:6.1f} hours")
        if alpha == 0:
            hours_alpha0[k] = hours

    # Route-level assignments: print only the ones that changed, save all of them
    print("   Changes vs current (route, type: current -> optimized):")
    for r in R:
        for k in K:
            new, old = round(x[r, k].X), p["x0"][r, k]
            rows.append({"alpha": alpha, "route": r, "type": k,
                        "current": old, "optimized": new})
            if new != old:
                print(f"      {r} {k}: {old} -> {new}")

out = Path(__file__).resolve().parent.parent / "results" / "assignments.csv"
pd.DataFrame(rows).to_csv(out, index=False)
print(f"\nSaved {out}")

# Report Figure 1: block hours by aircraft type, actual vs optimized (alpha = 0), with available hours
fig_dir = Path(__file__).resolve().parent.parent / "results" / "base_case"
fig_dir.mkdir(parents=True, exist_ok=True)
actual = [sum(p["T"][r, k] * p["x0"][r, k] for r in R) for k in K]
optimized = [hours_alpha0[k] for k in K]
cap = [1.1 * p["N"][k] * p["U"][k] for k in K]

fig, ax = plt.subplots(figsize=(6.5, 3.2))
pos = range(len(K))
w = 0.36
ax.bar([i - w / 2 for i in pos], actual, w, color="#9AA5B1", label="Actual schedule (Nov 26)")
ax.bar([i + w / 2 for i in pos], optimized, w, color="#2E5E8C", label="Optimized (α = 0)")
for i in pos:
    ax.hlines(cap[i], i - 0.45, i + 0.45, colors="black", linestyles="--", lw=1)
    if optimized[i] >= cap[i] - 0.5:
        ax.text(i + w / 2, optimized[i] + 8, "at cap", ha="center", fontsize=8, color="#2E5E8C")
ax.plot([], [], "k--", lw=1, label="Available hours (cap)")
ax.set_xticks(list(pos), K)
ax.set_ylabel("Block hours flown")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=8.5, loc="upper right")
plt.tight_layout()
plt.savefig(fig_dir / "hours_by_type.png", dpi=220)
plt.close()
print(f"Saved {fig_dir / 'hours_by_type.png'}")
