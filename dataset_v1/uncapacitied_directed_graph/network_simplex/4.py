import gurobipy as gp
from gurobipy import GRB

def solve_network_simplex():
    """General Network Flow (Network Simplex) - Variant 4
    Nodes: 4 (supplies/demands/transit)
    """
    m = gp.Model("network_simplex")

    num_nodes = 4
    supplies = {3: 180, 1: 51, 2: -41, 4: -190}  # + for supply, - for demand
    edges = [(1, 4, 1, 3, 85), (1, 3, 20, 0, 47), (1, 2, 13, 0, 54), (2, 4, 12, 0, 105), (2, 1, 3, 0, 48), (3, 1, 1, 4, 117), (3, 2, 4, 0, 50), (3, 4, 7, 0, 79), (4, 3, 20, 0, 77)]  # (u,v,cost,lower,upper)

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
