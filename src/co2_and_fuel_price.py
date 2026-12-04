# Mila: CO2 tradeoff curve and fuel price sensitivity

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from run_scenario import run_scenario, BASE
from model import solve

out = Path(__file__).resolve().parent.parent / "results" / "co2_and_fuel_price"
out.mkdir(parents=True, exist_ok=True)

cuts = [i * 0.0025 for i in range(11)]          # 0% to 2.5% in 0.25% steps
prices = [2.00, 2.25, BASE["P_f"], 2.75, 3.00]   # $/gal, base is the P-5.2 price from the data

pd.options.display.float_format = "{:,.4f}".format

# Cost vs CO2 cut, at low, base, and high fuel price
rows = []
for price in [2.00, BASE["P_f"], 3.00]:
    for cut in cuts:
        res = run_scenario(co2_cut=cut, fuel_price=price)
        rows.append({"fuel_price": price, "co2_cut": cut, "status": res["status"],
                     "cost": res["cost"], "baseline_cost": res["baseline_cost"]})
curve = pd.DataFrame(rows)
curve.to_csv(out / "co2_tradeoff.csv", index=False)

for i, (price, grp) in enumerate(curve.dropna().groupby("fuel_price")):
    color = f"C{i}"
    plt.plot(grp.co2_cut * 100, grp.cost / 1e6, marker="o", color=color, label=f"${price:.2f}/gal")
    # Actual Nov 26 schedule at the same fuel price (dashed, same color)
    plt.axhline(grp.baseline_cost.iloc[0] / 1e6, color=color, ls="--", lw=1)
plt.plot([], [], "k--", lw=1, label="Actual schedule")
plt.xlabel("CO2 reduction vs current schedule (%)")
plt.ylabel("Daily operating cost ($M)")
plt.legend(title="Fuel price", loc="upper left")
plt.savefig(out / "co2_tradeoff.png", dpi=200)
plt.close()

# Fuel price sensitivity, CO2 capped at the current schedule
rows = []
for price in prices:
    res = run_scenario(fuel_price=price, co2_cut=0)
    rows.append({"fuel_price": price, "cost": res["cost"], "baseline_cost": res["baseline_cost"],
                 "savings": res["baseline_cost"] - res["cost"],
                 "co2_kg": res["co2_kg"], "co2_cut_achieved": res["co2_cut_achieved"]})
fuel = pd.DataFrame(rows)
fuel.to_csv(out / "fuel_price.csv", index=False)

plt.plot(fuel.fuel_price, fuel.cost / 1e6, marker="o", label="Optimized schedule")
plt.plot(fuel.fuel_price, fuel.baseline_cost / 1e6, marker="o", ls="--", label="Actual schedule")
plt.xlabel("Fuel price ($/gal)")
plt.ylabel("Daily operating cost ($M)")
plt.legend()
plt.savefig(out / "fuel_price.png", dpi=200)
plt.close()

# Numbers quoted in the report: no-CO2-limit benchmark and shadow prices at alpha = 0
m, _ = solve(BASE, None)
no_cap_cost = m.ObjVal
m, _ = solve(BASE, 0)
lp = m.relax()
lp.Params.OutputFlag = 0
lp.optimize()
numbers = {"no_co2_limit_cost": no_cap_cost,
           "co2_shadow_price_per_kg": -lp.getConstrByName("co2").Pi}
for k in BASE["K"]:
    numbers[f"hour_shadow_price_{k}"] = -lp.getConstrByName(f"hours[{k}]").Pi
pd.Series(numbers).to_csv(out / "report_numbers.csv", header=["value"])

print(curve.dropna())
print(fuel)
print(pd.Series(numbers))
