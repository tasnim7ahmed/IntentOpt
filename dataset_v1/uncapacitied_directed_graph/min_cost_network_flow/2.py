import gurobipy as gp
from gurobipy import GRB

def solve_min_cost_network_flow():
    """Minimum Cost Network Flow - Variant 2
    Network with 5 nodes, 2 sources, 2 sinks
    """
    m = gp.Model("min_cost_network_flow")

    num_nodes = 5
    sources = [4, 3]
    sinks = [5, 1]
    supplies = {4: 164, 3: 82}
    demands = {5: 151, 1: 95}
    edges = [(2, 5, 1, 89), (3, 1, 5, 43), (3, 5, 4, 94), (3, 2, 4, 60), (4, 2, 14, 75), (4, 3, 4, 65), (4, 1, 3, 90), (5, 3, 5, 51), (5, 4, 13, 60)]  # (u,v,cost,capacity)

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
