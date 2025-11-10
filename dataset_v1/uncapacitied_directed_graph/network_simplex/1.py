import gurobipy as gp
from gurobipy import GRB

def solve_network_simplex():
    """General Network Flow (Network Simplex) - Variant 1
    Nodes: 5 (supplies/demands/transit)
    """
    m = gp.Model("network_simplex")

    num_nodes = 5
    supplies = {4: 110, 5: 112, 2: -59, 3: -163, 1: 0}  # + for supply, - for demand
    edges = [(1, 4, 15, 0, 138), (2, 3, 1, 1, 178), (2, 1, 7, 0, 97), (2, 4, 18, 3, 49), (3, 2, 20, 0, 45), (3, 5, 19, 0, 109), (3, 1, 2, 0, 72), (4, 1, 5, 0, 105), (4, 2, 1, 0, 233), (5, 1, 8, 1, 122)]  # (u,v,cost,lower,upper)

    x = {}
    for u, v, c, lo, up in edges:
        x[u, v] = m.addVar(lb=lo, ub=up, name=f"x_{u}_{v}")

    m.setObjective(gp.quicksum(c * x[u, v] for u, v, c, lo, up in edges), GRB.MINIMIZE)

    for node in range(1, num_nodes + 1):
        inflow = gp.quicksum(x[u, w] for u, w, c, lo, up in edges if w == node)
        outflow = gp.quicksum(x[u, w] for u, w, c, lo, up in edges if u == node)
        m.addConstr(outflow - inflow == supplies.get(node, 0), f"node_{node}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Minimum network cost: {m.ObjVal:.2f}")
        act = [(u,v,x[u,v].X,c,lo,up) for u,v,c,lo,up in edges if x[u,v].X > 1e-6]
        print(f"Active edges ({len(act)} / {len(edges)}):")
        for u, v, flow, c, lo, up in act[:25]:
            print(f"  {u}→{v}: flow={flow:.2f}, cost={c}, bounds=[{lo},{up}]")
    return m

if __name__ == "__main__":
    solve_network_simplex()
