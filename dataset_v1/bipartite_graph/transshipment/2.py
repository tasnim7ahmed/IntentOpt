import gurobipy as gp
from gurobipy import GRB

def solve_transshipment():
    # Variant 2
    m = gp.Model("transshipment")

    num_sources = 3
    num_destinations = 2
    num_transship = 3
    supplies = [80, 28, 58]
    demands = [37, 129]
    edges = [('S1', 'R1', 36, 90), ('S1', 'R2', 47, 65), ('S1', 'R3', 36, 99), ('S2', 'R1', 4, 70), ('S2', 'R2', 48, 55), ('S2', 'R3', 4, 78), ('S3', 'R1', 43, 84), ('S3', 'R2', 47, 61), ('S3', 'R3', 38, 58), ('R1', 'D1', 30, 80), ('R1', 'D2', 26, 54), ('R2', 'D1', 17, 78), ('R2', 'D2', 10, 56), ('R3', 'D1', 39, 83), ('R3', 'D2', 33, 97), ('S1', 'D1', 32, 44)]  # (u, v, cost_ms, capacity)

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
