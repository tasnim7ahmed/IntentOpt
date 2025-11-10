import gurobipy as gp
from gurobipy import GRB

def solve_single_commodity_min_cost():
    """Single-Commodity Min-Cost Flow - Variant 1
    Send 28 units from node 1 to node 5 (capacitated, directed)
    """

    m = gp.Model("single_commodity_min_cost")

    num_nodes = 5
    source = 1
    sink = 5
    demand = 28
    edges = [{'from': 1, 'to': 4, 'capacity': 49, 'cost': 4}, {'from': 2, 'to': 3, 'capacity': 47, 'cost': 3}, {'from': 2, 'to': 5, 'capacity': 25, 'cost': 6}, {'from': 3, 'to': 5, 'capacity': 33, 'cost': 3}, {'from': 3, 'to': 1, 'capacity': 15, 'cost': 1}, {'from': 4, 'to': 2, 'capacity': 10, 'cost': 3}, {'from': 4, 'to': 3, 'capacity': 35, 'cost': 8}, {'from': 5, 'to': 3, 'capacity': 22, 'cost': 9}, {'from': 5, 'to': 1, 'capacity': 35, 'cost': 9}]  # list of dicts with from, to, capacity, cost

    # Vars: flow on each directed edge
    x = {}
    for e in edges:
        i, j = e['from'], e['to']
        x[i, j] = m.addVar(lb=0, ub=e['capacity'], name=f"x_{i}_{j}")

    # Objective
    m.setObjective(gp.quicksum(e['cost'] * x[e['from'], e['to']] for e in edges), GRB.MINIMIZE)

    # Flow balance
    for v in range(1, num_nodes+1):
        inflow = gp.quicksum(x[i, j] for (i, j) in x if j == v)
        outflow = gp.quicksum(x[i, j] for (i, j) in x if i == v)
        if v == source:
            m.addConstr(outflow - inflow == demand, f"src_{v}")
        elif v == sink:
            m.addConstr(inflow - outflow == demand, f"dst_{v}")
        else:
            m.addConstr(inflow == outflow, f"bal_{v}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Min total cost: {m.ObjVal:.2f}")
        print("Edge flows:")
        for (i, j) in x:
            if x[i, j].X > 1e-6:
                print(f"  ({i}→{j}): {x[i, j].X:.2f}")
    elif m.status == GRB.INFEASIBLE:
        print("Infeasible. Computing IIS…")
        m.computeIIS()
        for c in m.getConstrs():
            if c.IISConstr:
                print("  IIS:", c.ConstrName)
    return m

if __name__ == "__main__":
    solve_single_commodity_min_cost()
