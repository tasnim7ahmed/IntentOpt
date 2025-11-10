import gurobipy as gp
from gurobipy import GRB

def solve_min_cost_network_flow():
    """Minimum Cost Network Flow - Variant 3
    Network with 3 nodes, 2 sources, 1 sinks
    """
    m = gp.Model("min_cost_network_flow")

    num_nodes = 3
    sources = [2, 3]
    sinks = [1]
    supplies = {2: 91, 3: 76}
    demands = {1: 167}
    edges = [(1, 3, 12, 68), (1, 2, 9, 33), (2, 3, 13, 109), (3, 2, 2, 54), (3, 1, 11, 187)]  # (u,v,cost,capacity)

    x = {}
    for u, v, c, cap in edges:
        x[u, v] = m.addVar(lb=0, ub=cap, name=f"x_{u}_{v}")

    m.setObjective(gp.quicksum(c * x[u, v] for u, v, c, cap in edges), GRB.MINIMIZE)

    for node in range(1, num_nodes + 1):
        inflow = gp.quicksum(x[u, v] for u, v, c, cap in edges if v == node)
        outflow = gp.quicksum(x[u, v] for u, v, c, cap in edges if u == node)
        if node in sources:
            m.addConstr(outflow - inflow == supplies[node], f"src_{node}")
        elif node in sinks:
            m.addConstr(inflow - outflow == demands[node], f"sink_{node}")
        else:
            m.addConstr(inflow == outflow, f"bal_{node}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Minimum network cost: {m.ObjVal:.2f}")
        print("\nActive arcs:")
        for u, v, c, cap in edges:
            if x[u, v].X > 1e-6:
                print(f"  {u} → {v}: flow={x[u,v].X:.2f} / cap={cap}, cost={c}")
    return m

if __name__ == "__main__":
    solve_min_cost_network_flow()
