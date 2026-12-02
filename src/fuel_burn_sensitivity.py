# Quang: Fuel burn rate sensitivity

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from run_scenario import run_scenario, BASE

out = Path(__file__).resolve().parent.parent / "results" / "fuel_burn"
out.mkdir(parents=True, exist_ok=True)

multipliers = [0.8, 0.9, 1.0, 1.1, 1.2]


def make_row(res, changed, m):
    ok = res["status"] == "optimal"
    row = {"changed_type": changed,
           "burn_mult": m,
           "status": res["status"],
           "cost": res["cost"],
           "baseline_cost": res["baseline_cost"],
           "saving_vs_current": -res["cost_vs_current"] if ok else None,
           "co2_kg": res["co2_kg"],
           "baseline_co2_kg": res["baseline_co2_kg"]}
    for k in BASE["K"]:
        row["trips_" + k] = (sum(n for (r, kk), n in res["assignment"].items() if kk == k)
                             if ok else None)
    return row

rows = []

# Part 1: burn rate of all types changed together
for m in multipliers:
    res = run_scenario(co2_cut=0, fuel_burn_mult=m)
    rows.append(make_row(res, "all", m))

# Part 2: burn rate of one type changed, the others at base value
for k in BASE["K"]:
    for m in multipliers:
        res = run_scenario(co2_cut=0, fuel_burn_mult={k: m})
        rows.append(make_row(res, k, m))

full = pd.DataFrame(rows)
full.to_csv(out / "fuel_burn_full.csv", index=False)

# Chart: saving vs actual schedule, one line per case
for changed, grp in full.groupby("changed_type", sort=False):
    label = "All types" if changed == "all" else changed
    plt.plot((grp.burn_mult - 1) * 100, grp.saving_vs_current * 100,
             marker="o", label=label)

plt.xlabel("Change in fuel burn rate vs base (%)")
plt.ylabel("Cost saving vs actual Nov 26 schedule (%)")
plt.legend(title="Burn rate changed for")
plt.savefig(out / "fuel_burn_saving.png", dpi=200)
plt.close()

pd.options.display.float_format = "{:,.3f}".format
pd.options.display.width = 200
print(full)