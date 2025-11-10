# Symmetric TSP via MTZ
import gurobipy as gp
from gurobipy import GRB

def solve_tsp():
    n = 5
    D = [[0.0, 1005.9885685235196, 1387.962895757664, 702.807228192767, 733.6736331639567], [1005.9885685235196, 0.0, 1010.3910134200521, 628.4114893921021, 1111.2605455067683], [1387.962895757664, 1010.3910134200521, 0.0, 700.3377756482939, 848.2605731731259], [702.807228192767, 628.4114893921021, 700.3377756482939, 0.0, 485.7087604727755], [733.6736331639567, 1111.2605455067683, 848.2605731731259, 485.7087604727755, 0.0]]
    V = list(range(n))
    A = [(i,j) for i in V for j in V if i!=j]

    m = gp.Model("tsp_mtz")
    x = m.addVars(A, vtype=GRB.BINARY, name="x")
    u = m.addVars(n, lb=1.0, ub=n, name="u")

    for i in V:
        m.addConstr(gp.quicksum(x[i,j] for j in V if j!=i) == 1, f"out_{i}")
        m.addConstr(gp.quicksum(x[j,i] for j in V if j!=i) == 1, f"in_{i}")

    m.addConstr(u[0] == 1)
    for i in V[1:]:
        for j in V[1:]:
            if i==j: continue
            m.addConstr(u[i] - u[j] + n*x[i,j] <= n-1, f"mtz_{i}_{j}")

    m.setObjective(gp.quicksum(D[i][j]*x[i,j] for i,j in A), GRB.MINIMIZE)
    m.optimize()

    if m.status == GRB.OPTIMAL:
        succ = {}
        for i,j in A:
            if x[i,j].X > 0.5: succ[i]=j
        tour, cur = [0], 0
        for _ in range(n-1):
            cur = succ[cur]
            tour.append(cur)
        print("Tour length:", m.ObjVal)
        print("Tour (1-based):", [t+1 for t in tour])
    else:
        print("No optimal solution (status:", m.status, ")")

if __name__ == "__main__":
    solve_tsp()
