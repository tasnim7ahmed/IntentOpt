# Symmetric TSP via MTZ
import gurobipy as gp
from gurobipy import GRB

def solve_tsp():
    n = 6
    D = [[0.0, 1807.9336271002871, 320.89406351629503, 1468.469952024896, 1592.3922255524863, 870.0], [1807.9336271002871, 0.0, 1911.0115122625505, 342.8644046850008, 1027.875965279858, 1547.706690558647], [320.89406351629503, 1911.0115122625505, 0.0, 1568.428831665626, 1510.3827329521482, 1180.3291913699331], [1468.469952024896, 342.8644046850008, 1568.428831665626, 0.0, 871.346658913661, 1286.2472546132024], [1592.3922255524863, 1027.875965279858, 1510.3827329521482, 871.346658913661, 0.0, 1857.2509254271486], [870.0, 1547.706690558647, 1180.3291913699331, 1286.2472546132024, 1857.2509254271486, 0.0]]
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
