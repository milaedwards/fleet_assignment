# Japora: Utilization buffer sensitivity

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from run_scenario import run_scenario

out = Path(__file__).resolve().parent.parent / "results" / "utilization_buffer"
out.mkdir(parents=True, exist_ok=True)

buffers = [0.88, 0.99, 1.04, 1.10, 1.16, 1.21, 1.32]  # -20% to +20%, base is 1.10

pd.options.display.float_format = "{:,.4f}".format

# Cost, CO2, and assignments across utilization buffer values
rows = []
assignments = []

for buf in buffers:
    res = run_scenario(util_buffer=buf)
    rows.append({
        "util_buffer": buf,
        "status": res["status"],
        "cost": res["cost"],
        "co2_kg": res["co2_kg"],
    })
    asgn = res.get("assignment") if "assignment" in res else res.get("assignments")
    if isinstance(asgn, dict):
        tmp = pd.DataFrame(list(asgn.items()), columns=["route", "aircraft"])
        tmp["util_buffer"] = buf
        assignments.append(tmp)
    elif isinstance(asgn, pd.DataFrame):
        tmp = asgn.copy()
        tmp["util_buffer"] = buf
        assignments.append(tmp)

summary = pd.DataFrame(rows)
summary.to_csv(out / "utilization_buffer_summary.csv", index=False)

if assignments:
    pd.concat(assignments, ignore_index=True).to_csv(
        out / "utilization_buffer_assignments.csv", index=False
    )

print(summary.to_string(index=False))

feas = summary.dropna(subset=["cost"])
plt.figure(figsize=(8, 5))
plt.plot(feas.util_buffer, feas.cost / 1e6, marker="o")
plt.xlabel("util_buffer")
plt.ylabel("Operating Cost ($ Millions)")
plt.title("Operating Cost vs. util_buffer")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(out / "cost_vs_utilization_buffer.png", dpi=200)
plt.close()
