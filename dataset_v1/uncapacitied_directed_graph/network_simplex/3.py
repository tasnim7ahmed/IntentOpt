import gurobipy as gp
from gurobipy import GRB

def solve_network_simplex():
    """General Network Flow (Network Simplex) - Variant 3
    Nodes: 4 (supplies/demands/transit)
    """
    m = gp.Model("network_simplex")

    num_nodes = 4
    supplies = {4: 131, 1: 39, 3: -119, 2: -51}  # + for supply, - for demand
    edges = [(1, 4, 12, 0, 53), (2, 3, 6, 0, 53), (2, 4, 13, 0, 100), (2, 1, 6, 4, 89), (3, 2, 4, 2, 62), (3, 1, 17, 0, 86), (4, 3, 20, 0, 111), (4, 2, 18, 0, 94)]  # (u,v,cost,lower,upper)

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
