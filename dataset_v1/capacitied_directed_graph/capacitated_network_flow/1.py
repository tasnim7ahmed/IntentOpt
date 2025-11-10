import gurobipy as gp
from gurobipy import GRB

def solve_capacitated_network_flow():
    """Route required traffic from origin to destination with per-link capacities and costs."""
    m = gp.Model("capacitated_network_flow")

    num_nodes = 4
    source = 1
    sink = 4
    demand = 122
    edges = [(1, 3, 77, 4), (1, 2, 80, 2), (1, 4, 75, 2), (2, 1, 33, 9), (2, 3, 46, 10), (2, 4, 69, 2), (3, 2, 32, 12), (3, 4, 49, 5), (4, 3, 46, 4), (4, 2, 34, 14), (4, 1, 26, 9)]  # (u, v, capacity, cost)

    x = {}
    for u, v, cap, cost in edges:
        x[u, v] = m.addVar(lb=0.0, ub=cap, name=f"x_{u}_{v}")

    m.setObjective(gp.quicksum(cost * x[u, v] for u, v, cap, cost in edges), GRB.MINIMIZE)

    for node in range(1, num_nodes + 1):
        inflow  = gp.quicksum(x[u, v] for u, v, cap, c in edges if v == node)
        outflow = gp.quicksum(x[u, v] for u, v, cap, c in edges if u == node)
        if node == source:
            m.addConstr(outflow - inflow == demand, f"src_{node}")
        elif node == sink:
            m.addConstr(inflow - outflow == demand, f"snk_{node}")
        else:
            m.addConstr(inflow == outflow, f"bal_{node}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Minimum total cost: {m.ObjVal:.3f}")
        for (u, v) in x:
            if x[u, v].X > 1e-6:
                print(f"edge {u}→{v}: flow={x[u, v].X:.2f}")
    elif m.status == GRB.INFEASIBLE:
        print("Infeasible: capacity insufficient for required demand.")

if __name__ == "__main__":
    solve_capacitated_network_flow()
