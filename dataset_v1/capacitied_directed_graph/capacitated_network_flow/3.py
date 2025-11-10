import gurobipy as gp
from gurobipy import GRB

def solve_capacitated_network_flow():
    """Route required traffic from origin to destination with per-link capacities and costs."""
    m = gp.Model("capacitated_network_flow")

    num_nodes = 4
    source = 1
    sink = 4
    demand = 151
    edges = [(1, 3, 44, 3), (1, 4, 74, 2), (1, 2, 66, 2), (2, 4, 65, 3), (2, 3, 28, 10), (2, 1, 24, 5), (3, 1, 16, 7), (3, 4, 59, 6), (4, 1, 20, 7), (4, 3, 28, 7)]  # (u, v, capacity, cost)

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
