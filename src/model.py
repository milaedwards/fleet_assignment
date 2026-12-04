# creates decision variables, objective function, and constraints

import gurobipy as gp
from gurobipy import GRB

# Relative optimality gap: stop once the solution is proven within 0.001% of optimal (about $40/day).
# Gurobi's default (0.01%, about $400/day) is loose enough to make sensitivity results look non-monotonic.
MIP_GAP = 1e-5


def solve(p, alpha, buffer=1.1):
    R, K = p["R"], p["K"]
    m = gp.Model("fleet_assignment")
    m.Params.OutputFlag = 0
    m.Params.DualReductions = 0
    m.Params.Seed = 0
    m.Params.MIPGap = MIP_GAP

    # Decision variable: x[r,k] = number of round trips on route r by aircraft type k
    x = m.addVars(R, K, vtype=GRB.INTEGER, lb=0, name="x")

    # Objective Function
    m.setObjective(gp.quicksum(p["c"][r, k] * x[r, k] for r in R for k in K), GRB.MINIMIZE)

    # Every flight must be assigned an aircraft
    for r in R:
        m.addConstr(gp.quicksum(x[r, k] for k in K) == p["n"][r])

    # CO2 emissions limit: optimized aircraft assignments must produce less CO2 than current assignments
    # (alpha=None removes the limit, used only as a benchmark)
    if alpha is not None:
        m.addConstr(gp.quicksum(p["E"][r, k] * x[r, k] for r in R for k in K)
                    <= (1 - alpha) * p["E_base"], name="co2")

    # The aircraft assigned to each route must have enough seats to accommodate demand
    for r in R:
        m.addConstr(gp.quicksum(p["S"][k] * x[r, k] for k in K) >= p["D"][r])

    # Aircraft range: cannot assign aircraft to a flight that is larger than its max range
    for r in R:
        for k in K:
            if p["d"][r] > p["Range"][k]:
                m.addConstr(x[r, k] == 0)

    # Total flying hours of an aircraft cannot be larger than total hours available
    for k in K:
        m.addConstr(gp.quicksum(p["T"][r, k] * x[r, k] for r in R) <= buffer * p["N"][k] * p["U"][k], name=f"hours[{k}]")

    m.optimize()
    return m, x