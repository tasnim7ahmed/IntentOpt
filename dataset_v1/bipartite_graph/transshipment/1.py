import gurobipy as gp
from gurobipy import GRB

def solve_transshipment():
    # Variant 1
    m = gp.Model("transshipment")

    num_sources = 4
    num_destinations = 2
    num_transship = 2
    supplies = [45, 49, 22, 42]
    demands = [92, 66]
    edges = [('S1', 'R1', 26, 53), ('S1', 'R2', 5, 83), ('S2', 'R1', 28, 93), ('S2', 'R2', 16, 59), ('S3', 'R1', 46, 56), ('S3', 'R2', 3, 94), ('S4', 'R1', 17, 73), ('S4', 'R2', 34, 97), ('R1', 'D1', 16, 98), ('R1', 'D2', 19, 56), ('R2', 'D1', 33, 85), ('R2', 'D2', 35, 78), ('S2', 'D2', 51, 35)]  # (u, v, cost_ms, capacity)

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
