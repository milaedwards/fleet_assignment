# Quang: fuel burn rate sensitivity
# How does the optimal assignment change if aircraft burn more or less fuel than assumed,
# either all types at once or one type at a time?

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from run_scenario import run_scenario, BASE

out = Path(__file__).resolve().parent.parent / "results" / "fuel_burn"
out.mkdir(parents=True, exist_ok=True)

multipliers = [0.8, 0.9, 1.0, 1.1, 1.2]     # 1.0 = base fuel burn


def make_row(res, changed, m):
    row = {"changed_type": changed,
           "burn_mult": m,
           "status": res["status"],
           "cost": res["cost"],
           "baseline_cost": res["baseline_cost"],
           "saving_vs_current": -res["cost_vs_current"] if res["status"] == "optimal" else None,
           "co2_kg": res["co2_kg"],
           "baseline_co2_kg": res["baseline_co2_kg"]}
    for k in BASE["K"]:
        row["trips_" + k] = (sum(n for (r, kk), n in res["assignment"].items() if kk == k)
                             if res["assignment"] else None)
    return row


# Burn rate changed for all aircraft types at once, then for one type at a time
rows = []
for m in multipliers:
    rows.append(make_row(run_scenario(co2_cut=0, fuel_burn_mult=m), "all", m))
for k in BASE["K"]:
    for m in multipliers:
        rows.append(make_row(run_scenario(co2_cut=0, fuel_burn_mult={k: m}), k, m))

full = pd.DataFrame(rows)
full.to_csv(out / "fuel_burn_full.csv", index=False)
print(full.to_string(float_format="{:,.3f}".format))

# Chart: cost saving vs the actual Nov 26 schedule
feas = full[full.status == "optimal"]
plt.figure()
for changed, grp in feas.groupby("changed_type", sort=False):
    label = "All types" if changed == "all" else changed
    plt.plot((grp.burn_mult - 1) * 100, grp.saving_vs_current * 100, marker="o", label=label)
plt.xlabel("Change in fuel burn rate vs base (%)")
plt.ylabel("Cost saving vs actual Nov 26 schedule (%)")
plt.legend(title="Burn rate changed for")
plt.tight_layout()
plt.savefig(out / "fuel_burn_saving.png", dpi=200)
