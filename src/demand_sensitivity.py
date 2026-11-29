# Bryndis: Demand multiplier and demand spike

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from run_scenario import run_scenario, BASE
from model import solve

out = Path(__file__).resolve().parent.parent / "results" / "demand"
out.mkdir(parents=True, exist_ok=True)

multipliers = [0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2]
spikes = [1.0, 1.1, 1.2, 1.3]

pd.options.display.float_format = "{:,.4f}".format

# Demand multiplier
rows = []
for mult in multipliers:
    res = run_scenario(demand_mult=mult, co2_cut=-1)
    rows.append({"demand_mult": mult, "status": res["status"],
                 "cost": res["cost"], "co2_kg": res["co2_kg"]})

demand = pd.DataFrame(rows)
demand.to_csv(out / "demand_multiplier.csv", index=False)

plt.plot(demand.demand_mult, demand.cost, marker="o")
plt.xlabel("Demand multiplier")
plt.ylabel("Daily operating cost ($)")
plt.savefig(out / "demand_cost.png", dpi=200)
plt.close()

plt.plot(demand.demand_mult, demand.co2_kg, marker="o")
plt.xlabel("Demand multiplier")
plt.ylabel("Daily CO2 emissions (kg)")
plt.savefig(out / "demand_co2.png", dpi=200)
plt.close()

# Demand spike on the busiest route
route = max(BASE["R"], key=lambda r: BASE["D"][r])

rows = []
for mult in spikes:
    p = dict(BASE)
    p["D"] = dict(BASE["D"])
    p["D"][route] = BASE["D"][route] * mult

    m, x = solve(p, -1)

    if m.SolCount == 0:
        rows.append({"route": route, "demand_spike": mult,
                     "status": "infeasible", "cost": None,
                     "co2_kg": None})
    else:
        co2 = sum(p["E"][r, k] * x[r, k].X
                  for r in p["R"] for k in p["K"])

        rows.append({"route": route, "demand_spike": mult,
                     "status": "optimal", "cost": m.ObjVal,
                     "co2_kg": co2})

spike = pd.DataFrame(rows)
spike.to_csv(out / "demand_spike.csv", index=False)

plt.plot((spike.demand_spike - 1) * 100, spike.cost, marker="o")
plt.xlabel("Demand increase (%)")
plt.ylabel("Daily operating cost ($)")
plt.title(str(route))
plt.savefig(out / "demand_spike_cost.png", dpi=200)
plt.close()

plt.plot((spike.demand_spike - 1) * 100, spike.co2_kg, marker="o")
plt.xlabel("Demand increase (%)")
plt.ylabel("Daily CO2 emissions (kg)")
plt.title(str(route))
plt.savefig(out / "demand_spike_co2.png", dpi=200)
plt.close()

print(demand)
print(spike)