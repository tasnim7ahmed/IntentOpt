import gurobipy as gp
from gurobipy import GRB

def solve_max_flow():
    """Maximum Flow - Variant 3
    Nodes: 5 | Source: 1 | Sink: 5
    """
    m = gp.Model("max_flow")

    edges = [(1, 4, 40), (2, 4, 19), (3, 4, 47), (3, 1, 18), (4, 5, 20), (4, 1, 33), (5, 4, 44), (5, 2, 28), (5, 1, 41)]  # (u,v,cap)
    source = 1
    sink = 5
    num_nodes = 5

    # vars
    x = {}
    for i, j, cap in edges:
        x[i, j] = m.addVar(lb=0.0, ub=cap, name=f"x_{i}_{j}")

    # total flow variable
    F = m.addVar(lb=0.0, name="F")

    # objective
    m.setObjective(F, GRB.MAXIMIZE)

    # flow balance
    for v in range(1, num_nodes + 1):
        inflow = gp.quicksum(x[i, j] for (i, j, cap) in edges if j == v)
        outflow = gp.quicksum(x[i, j] for (i, j, cap) in edges if i == v)
        if v == source:
            m.addConstr(outflow - inflow == F, f"src_{v}")
        elif v == sink:
            m.addConstr(inflow - outflow == F, f"dst_{v}")
        else:
            m.addConstr(inflow == outflow, f"bal_{v}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Maximum flow: {F.X:.2f}")
        print("\nActive edges:")
        for i, j, cap in edges:
            if x[i, j].X > 1e-6:
                print(f"  {i}->{j}: {x[i,j].X:.2f} / {cap}")
    elif m.status == GRB.INFEASIBLE:
        print("Model infeasible. Computing IIS…")
        m.computeIIS()
        for c in m.getConstrs():
            if c.IISConstr:
                print("  IIS:", c.ConstrName)

    return m

if __name__ == "__main__":
    solve_max_flow()
