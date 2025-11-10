import gurobipy as gp
from gurobipy import GRB

def solve_transshipment():
    # Variant 5
    m = gp.Model("transshipment")

    num_sources = 4
    num_destinations = 2
    num_transship = 3
    supplies = [26, 73, 27, 46]
    demands = [116, 56]
    edges = [('S1', 'R1', 38, 83), ('S1', 'R2', 44, 74), ('S1', 'R3', 24, 85), ('S2', 'R1', 18, 60), ('S2', 'R2', 21, 66), ('S2', 'R3', 17, 98), ('S3', 'R1', 13, 97), ('S3', 'R2', 14, 99), ('S3', 'R3', 8, 95), ('S4', 'R1', 21, 99), ('S4', 'R2', 4, 61), ('S4', 'R3', 6, 84), ('R1', 'D1', 14, 77), ('R1', 'D2', 22, 94), ('R2', 'D1', 18, 81), ('R2', 'D2', 50, 82), ('R3', 'D1', 45, 69), ('R3', 'D2', 21, 81), ('S1', 'D1', 8, 34), ('S1', 'D2', 40, 60), ('S2', 'D2', 21, 50)]  # (u, v, cost_ms, capacity)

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
