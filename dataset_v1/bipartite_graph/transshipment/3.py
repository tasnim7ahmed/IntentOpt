import gurobipy as gp
from gurobipy import GRB

def solve_transshipment():
    # Variant 3
    m = gp.Model("transshipment")

    num_sources = 4
    num_destinations = 3
    num_transship = 2
    supplies = [51, 24, 40, 89]
    demands = [22, 137, 45]
    edges = [('S1', 'R1', 35, 51), ('S1', 'R2', 29, 97), ('S2', 'R1', 35, 99), ('S2', 'R2', 18, 75), ('S3', 'R1', 10, 96), ('S3', 'R2', 34, 92), ('S4', 'R1', 5, 69), ('S4', 'R2', 41, 93), ('R1', 'D1', 19, 82), ('R1', 'D2', 24, 96), ('R1', 'D3', 34, 58), ('R2', 'D1', 18, 78), ('R2', 'D2', 27, 75), ('R2', 'D3', 8, 68), ('S1', 'D2', 30, 48), ('S2', 'D1', 25, 30)]  # (u, v, cost_ms, capacity)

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
