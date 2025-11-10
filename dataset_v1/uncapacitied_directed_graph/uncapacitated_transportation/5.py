import gurobipy as gp
from gurobipy import GRB

def solve_uncapacitated_transportation():
    """Uncapacitated Transportation - Variant 5
    3 sources → 4 destinations
    """
    m = gp.Model("uncapacitated_transportation")
    num_sources = 3
    num_destinations = 4
    supplies = [67, 60, 255]
    demands = [50, 42, 237, 53]
    costs = [[13, 13, 2, 11], [14, 13, 22, 11], [14, 13, 26, 3]]

    x = {}
    for i in range(1, num_sources+1):
        for j in range(1, num_destinations+1):
            x[i, j] = m.addVar(lb=0, name=f"x_{i}_{j}")

    m.setObjective(gp.quicksum(costs[i-1][j-1]*x[i,j]
                   for i in range(1,num_sources+1)
                   for j in range(1,num_destinations+1)), GRB.MINIMIZE)

    for i in range(1, num_sources+1):
        m.addConstr(gp.quicksum(x[i,j] for j in range(1,num_destinations+1)) == supplies[i-1], f"supply_{i}")
    for j in range(1, num_destinations+1):
        m.addConstr(gp.quicksum(x[i,j] for i in range(1,num_sources+1)) == demands[j-1], f"demand_{j}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Min total cost: {m.ObjVal:.2f}")
        for i in range(1, num_sources+1):
            for j in range(1, num_destinations+1):
                if x[i,j].X > 1e-6:
                    print(f"S{i} -> D{j} : {x[i,j].X:.2f} (cost {costs[i-1][j-1]})")
    return m

if __name__ == "__main__":
    solve_uncapacitated_transportation()
