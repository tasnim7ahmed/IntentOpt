import gurobipy as gp
from gurobipy import GRB

DUMMY_COST = 10000

def solve_assignment():
    # Variant 1
    m = gp.Model("assignment")
    nC = 4
    nS = 3
    base_costs = [[19, 16, 10], [55, 43, 36], [74, 80, 53], [33, 41, 61]]  # rectangular [nC][nS]

    N = max(nC, nS)
    # Build square cost matrix with dummy rows/cols (big-M penalty)
    costs_sq = [[DUMMY_COST for _ in range(N)] for _ in range(N)]
    for i in range(nC):
        for j in range(nS):
            costs_sq[i][j] = base_costs[i][j]

    # x[i,j] = 1 if client i assigned to server j (including dummy indices)
    x = {}
    for i in range(N):
        for j in range(N):
            x[i, j] = m.addVar(vtype=GRB.BINARY, name=f"x_{i+1}_{j+1}")

    # exactly one per row/column (classic assignment)
    m.setObjective(gp.quicksum(costs_sq[i][j] * x[i, j] for i in range(N) for j in range(N)), GRB.MINIMIZE)
    for i in range(N):
        m.addConstr(gp.quicksum(x[i, j] for j in range(N)) == 1, f"row_{i+1}")
    for j in range(N):
        m.addConstr(gp.quicksum(x[i, j] for i in range(N)) == 1, f"col_{j+1}")

    m.optimize()
    if m.status == GRB.OPTIMAL:
        print(f"Total latency: {m.ObjVal:.2f} ms")
        for i in range(nC):  # only print real clients
            for j in range(nS):  # only print real servers
                if x[i, j].X > 0.5:
                    print(f"Client {i+1} -> Server {j+1} ({base_costs[i][j]} ms)")
    return m

if __name__ == "__main__":
    solve_assignment()
