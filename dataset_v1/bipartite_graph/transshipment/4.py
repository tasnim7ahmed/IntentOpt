import gurobipy as gp
from gurobipy import GRB

def solve_transshipment():
    # Variant 4
    m = gp.Model("transshipment")

    num_sources = 2
    num_destinations = 3
    num_transship = 3
    supplies = [101, 25]
    demands = [23, 29, 74]
    edges = [('S1', 'R1', 7, 56), ('S1', 'R2', 41, 63), ('S1', 'R3', 47, 76), ('S2', 'R1', 12, 85), ('S2', 'R2', 50, 62), ('S2', 'R3', 26, 100), ('R1', 'D1', 12, 50), ('R1', 'D2', 6, 92), ('R1', 'D3', 4, 55), ('R2', 'D1', 41, 85), ('R2', 'D2', 23, 75), ('R2', 'D3', 37, 62), ('R3', 'D1', 14, 90), ('R3', 'D2', 30, 63), ('R3', 'D3', 34, 97), ('S1', 'D2', 44, 49)]  # (u, v, cost_ms, capacity)

    # Flow variables on edges
    x = {}
    for u, v, c, cap in edges:
        x[u, v] = m.addVar(lb=0, ub=cap, name=f"x_{u}_{v}")

    m.setObjective(gp.quicksum(c * x[u, v] for u, v, c, cap in edges), GRB.MINIMIZE)

    # Sources: outflow <= supply
    for i in range(1, num_sources+1):
        outflow = gp.quicksum(x[u, v] for u, v, c, cap in edges if u == f"S{i}")
        m.addConstr(outflow <= supplies[i-1], f"supply_S{i}")

    # Destinations: inflow >= demand
    for j in range(1, num_destinations+1):
        inflow = gp.quicksum(x[u, v] for u, v, c, cap in edges if v == f"D{j}")
        m.addConstr(inflow >= demands[j-1], f"demand_D{j}")

    # Routers: flow conservation
    for t in range(1, num_transship+1):
        inflow = gp.quicksum(x[u, v] for u, v, c, cap in edges if v == f"R{t}")
        outflow = gp.quicksum(x[u, v] for u, v, c, cap in edges if u == f"R{t}")
        m.addConstr(inflow == outflow, f"router_R{t}")

    m.optimize()
    if m.status == GRB.OPTIMAL:
        print(f"Min total latency: {m.ObjVal:.2f} ms")
        for u, v, c, cap in edges:
            if x[u, v].X > 1e-6:
                print(f"{u} -> {v} : {x[u, v].X:.2f} / {cap} ({c} ms)")
    return m

if __name__ == "__main__":
    solve_transshipment()
