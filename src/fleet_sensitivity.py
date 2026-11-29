# Bryndis: Fleet count sensitivity

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from run_scenario import run_scenario, BASE

out = Path(__file__).resolve().parent.parent / "results" / "fleet"
out.mkdir(parents=True, exist_ok=True)

changes = [-3, -2, -1, 0, 1, 2, 3]

pd.options.display.float_format = "{:,.4f}".format

# Fleet count sensitivity
rows = []
for k in BASE["K"]:
    for change in changes:
        count = BASE["N"][k] + change

        if count < 0:
            continue

        res = run_scenario(fleet={k: count}, co2_cut=-1)
        rows.append({"aircraft": k, "fleet_change": change,
                     "fleet_count": count, "status": res["status"],
                     "cost": res["cost"], "co2_kg": res["co2_kg"]})

fleet = pd.DataFrame(rows)
fleet.to_csv(out / "fleet_count.csv", index=False)

# Cost vs fleet count
for k, grp in fleet.groupby("aircraft"):
    plt.plot(grp.fleet_change, grp.cost, marker="o", label=k)

plt.xlabel("Change in fleet count")
plt.ylabel("Daily operating cost ($)")
plt.legend(title="Aircraft type")
plt.savefig(out / "fleet_cost.png", dpi=200)
plt.close()

# CO2 vs fleet count
for k, grp in fleet.groupby("aircraft"):
    plt.plot(grp.fleet_change, grp.co2_kg, marker="o", label=k)

plt.xlabel("Change in fleet count")
plt.ylabel("Daily CO2 emissions (kg)")
plt.legend(title="Aircraft type")
plt.savefig(out / "fleet_co2.png", dpi=200)
plt.close()

print(fleet)