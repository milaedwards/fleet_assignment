# Nora

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from run_scenario import run_scenario

out = Path(__file__).resolve().parent.parent / "results" / "nonfuel_cost"
out.mkdir(parents=True, exist_ok=True)

multipliers = [0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3]

# Non-fuel cost sensitivity
rows = []

for mult in multipliers:
    res = run_scenario(nonfuel_mult=mult, co2_cut=0)
    rows.append({
        "nonfuel_mult": mult,
        "status": res["status"],
        "cost": res["cost"],
        "co2_kg": res["co2_kg"],
        **(res["hours_used"] or {})
    })

df = pd.DataFrame(rows)
df.round(4).to_csv(out / "nonfuel_cost.csv", index=False)

# Cost vs non-fuel cost multiplier
plt.plot(df.nonfuel_mult, df.cost, marker="o")
plt.xlabel("Non-fuel cost multiplier")
plt.ylabel("Daily operating cost ($)")
plt.tight_layout()
plt.savefig(out / "nonfuel_cost.png", dpi=200)
plt.close()

# CO2 vs non-fuel cost multiplier
baseline_co2 = df.loc[
    df.nonfuel_mult == 1.0, "co2_kg"
].iloc[0]

co2_change = (df.co2_kg / baseline_co2 - 1) * 100

plt.plot(df.nonfuel_mult, co2_change, marker="o")
plt.axhline(0, linestyle="--", color="gray")
plt.ylim(-0.05, 0.05)
plt.xlabel("Non-fuel cost multiplier")
plt.ylabel("CO2 emissions change (%)")
plt.tight_layout()
plt.savefig(out / "nonfuel_co2.png", dpi=200)
plt.close()