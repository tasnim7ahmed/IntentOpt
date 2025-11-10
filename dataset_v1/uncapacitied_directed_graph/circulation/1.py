import gurobipy as gp
from gurobipy import GRB

def solve_min_cost_circulation():
    """Min-Cost Circulation - Variant 1
    Strongly connected network with 5 nodes
    """
    m = gp.Model("min_cost_circulation")

    edges = [(1, 5, 1, 36), (1, 3, 6, 21), (1, 2, 9, 28), (1, 4, 12, 46), (2, 5, 5, 27), (2, 1, 5, 28), (2, 3, 8, 57), (3, 4, 7, 34), (3, 5, 10, 32), (4, 2, 11, 49), (4, 3, 5, 42), (4, 1, 2, 25), (5, 4, 6, 18), (5, 1, 6, 20), (5, 2, 2, 22)]  # (u,v,cost,capacity)
    num_nodes = 5

    # vars: 0 ≤ x_uv ≤ capacity
    x = {}
    for u, v, c, cap in edges:
        x[u, v] = m.addVar(lb=0.0, ub=cap, name=f"x_{u}_{v}")

    # objective
    m.setObjective(gp.quicksum(c * x[u, v] for u, v, c, cap in edges), GRB.MINIMIZE)

    # circulation constraints: inflow == outflow at each node
    for node in range(1, num_nodes + 1):
        inflow = gp.quicksum(x[i, j] for i, j, c, cap in edges if j == node)
        outflow = gp.quicksum(x[i, j] for i, j, c, cap in edges if i == node)
        m.addConstr(inflow == outflow, f"bal_{node}")

    # avoid trivial zero flow (force a small positive flow on a cheapest edge)
    k = min(range(len(edges)), key=lambda idx: edges[idx][2])  # index of min-cost edge
    u0, v0, c0, cap0 = edges[k]
    m.addConstr(x[u0, v0] >= min(1.0, cap0), "nontrivial")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Minimum circulation cost: {m.ObjVal:.4f}")
        print("\nActive arcs:")
        cnt = 0
        for u, v, c, cap in edges:
            val = x[u, v].X
            if val > 1e-6:
                print(f"  {u}->{v} : flow={val:.3f} / cap={cap} (cost={c})")
                cnt += 1
        if cnt == 0:
            print("  (no positive flows)")
    elif m.status == GRB.INFEASIBLE:
        print("Model infeasible. Computing IIS…")
        m.computeIIS()
        for c in m.getConstrs():
            if c.IISConstr:
                print("  IIS:", c.ConstrName)

    return m

if __name__ == "__main__":
    solve_min_cost_circulation()
