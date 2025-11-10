import gurobipy as gp
from gurobipy import GRB

def solve_capacity_allocation():
    # Problem data (embedded from generator)
    weights = [1, 3, 3, 8, 1, 6, 5, 6, 4, 5, 3, 2]              # payload sizes
    capacities = [24, 20, 22]              # per-uplink budgets

    n_items = len(weights)
    n_links = len(capacities)

    m = gp.Model("capacity_allocation")

    # x[i,b] = 1 if item i is scheduled on uplink b
    x = m.addVars(n_items, n_links, vtype=GRB.BINARY, name="x")

    # Each item at most one uplink
    for i in range(n_items):
        m.addConstr(gp.quicksum(x[i, b] for b in range(n_links)) <= 1, f"assign_{i}")

    # Uplink capacities
    for b in range(n_links):
        m.addConstr(gp.quicksum(weights[i] * x[i, b] for i in range(n_items)) <= capacities[b],
                    f"cap_{b}")

    # Maximize total scheduled size
    m.setObjective(gp.quicksum(weights[i] * x[i, b] for i in range(n_items) for b in range(n_links)),
                   GRB.MAXIMIZE)

    m.optimize()

    if m.status == GRB.OPTIMAL:
        total = m.ObjVal
        print(f"Max total scheduled size: {total:.0f}")
        for b in range(n_links):
            used = sum(weights[i] * x[i, b].X for i in range(n_items))
            chosen = [i for i in range(n_items) if x[i, b].X > 0.5]
            print(f"uplink {b+1}: used {used:.0f} / {capacities[b]} | items {[i+1 for i in chosen]}")
    elif m.status == GRB.INFEASIBLE:
        print("Model infeasible; computing IIS...")
        m.computeIIS()
        for c in m.getConstrs():
            if getattr(c, "IISConstr", False):
                print("  ", c.constrName)

    return m

if __name__ == "__main__":
    solve_capacity_allocation()
