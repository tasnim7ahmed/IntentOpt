import gurobipy as gp
from gurobipy import GRB

def solve_transportation():
    # Variant 3
    m = gp.Model("transportation")

    # Problem sizes
    num_sources = 4
    num_destinations = 3

    # Data
    supplies = [24, 41, 32, 30]      # quantities in `quantity_unit`
    demands  = [18, 93, 16]       # quantities in `quantity_unit`
    costs_per = [[15, 11, 20], [13, 12, 2], [20, 8, 5], [4, 10, 3]]        # prices per `cost_base_unit` (matrix)

    # Units
    quantity_unit   = "GB"
    cost_base_unit  = "GB"

    # Convert any quantity expressed in `quantity_unit` into `cost_base_unit`
    # using binary multiples (KB=1024B, MB=1024KB, ...).
    _to_GB = {
        "B": 1/1024/1024/1024,
        "KB": 1/1024/1024,
        "MB": 1/1024,
        "GB": 1.0,
        "TB": 1024.0,
        "PB": 1024.0*1024.0,
    }
    if quantity_unit not in _to_GB or cost_base_unit not in _to_GB:
        raise ValueError(
            "Unsupported units. Use one of: " + ", ".join(sorted(_to_GB.keys()))
        )

    # How many pricing-units are in 1 quantity_unit?
    # Example: quantity_unit="TB", cost_base_unit="GB"  -> conv = 1024
    conv = _to_GB[quantity_unit] / _to_GB[cost_base_unit]

    # Decision variables: shipped amount from i->j in `quantity_unit`
    x = {}
    for i in range(1, num_sources+1):
        for j in range(1, num_destinations+1):
            x[i, j] = m.addVar(lb=0.0, name=f"x_{i}_{j}")

    # Objective: price_per(cost_base_unit) * (flow converted to that unit)
    m.setObjective(
        gp.quicksum(costs_per[i-1][j-1] * conv * x[i, j]
                    for i in range(1, num_sources+1)
                    for j in range(1, num_destinations+1)),
        GRB.MINIMIZE
    )

    # Supply and demand (generator builds a balanced instance)
    for i in range(1, num_sources+1):
        m.addConstr(gp.quicksum(x[i, j] for j in range(1, num_destinations+1)) <= supplies[i-1],
                    f"supply_{i}")
    for j in range(1, num_destinations+1):
        m.addConstr(gp.quicksum(x[i, j] for i in range(1, num_sources+1)) >= demands[j-1],
                    f"demand_{j}")

    # Optional: quick sanity check on totals (not a constraint)
    tot_supply = sum(supplies)
    tot_demand = sum(demands)
    if abs(tot_supply - tot_demand) > 1e-9:
        print(f"[WARN] Unbalanced totals: supply={tot_supply} vs demand={tot_demand}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(
            f"Min cost: ${m.ObjVal:.4f}  "
            f"[prices per {cost_base_unit}; quantities in {quantity_unit}; "
            f"1 {quantity_unit} = {conv:.6f} {cost_base_unit}]"
        )
        for i in range(1, num_sources+1):
            for j in range(1, num_destinations+1):
                val = x[i, j].X
                if val > 1e-9:
                    arc_cost = costs_per[i-1][j-1] * conv * val
                    print(
                        f"DC{i} -> EN{j} : {val:.4f} {quantity_unit} "
                        f"@ ${costs_per[i-1][j-1]}/{cost_base_unit}  "
                        f"= ${arc_cost:.4f}"
                    )
    else:
        print("Optimization ended with status:", m.status)

    return m


if __name__ == "__main__":
    solve_transportation()
    