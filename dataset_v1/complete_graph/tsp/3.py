# Symmetric TSP via MTZ
import gurobipy as gp
from gurobipy import GRB

def solve_tsp():
    n = 6
    D = [[0.0, 519.507459041735, 1027.0589077555387, 559.3728631244101, 1448.1450203622564, 1629.0785739183975], [519.507459041735, 0.0, 1314.370571794728, 1059.3969982966726, 1408.7512200527103, 1796.3499102346402], [1027.0589077555387, 1314.370571794728, 0.0, 1166.4801755709352, 879.355445766955, 658.7116212729209], [559.3728631244101, 1059.3969982966726, 1166.4801755709352, 0.0, 1837.0721270543518, 1824.9594516043364], [1448.1450203622564, 1408.7512200527103, 879.355445766955, 1837.0721270543518, 0.0, 690.0557948456052], [1629.0785739183975, 1796.3499102346402, 658.7116212729209, 1824.9594516043364, 690.0557948456052, 0.0]]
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
