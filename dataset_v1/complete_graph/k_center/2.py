# k-Median (minimize total distance)
import gurobipy as gp
from gurobipy import GRB

def solve_k_center():
    # Same signature/name for compatibility with your pipeline
    n = 9
    k = 4
    D = [[0.0, 757.3803535872844, 1240.3773619346655, 1019.8455765457827, 1385.8665159386744, 1113.8101274454277, 319.04388412881383, 745.5394020439161, 911.8031585819386], [757.3803535872844, 0.0, 570.8773948931591, 1471.2477697519205, 774.8296586992524, 633.5440000505096, 954.4862492461586, 846.2174661397625, 958.0501030739467], [1240.3773619346655, 570.8773948931591, 0.0, 2041.875853229084, 985.0248727824085, 333.2161460673837, 1339.0, 957.6225770103794, 1505.9100238726085], [1019.8455765457827, 1471.2477697519205, 2041.875853229084, 0.0, 1652.5268530344674, 2029.5743396091705, 1248.8178410000396, 1765.362852220472, 692.4637174610667], [1385.8665159386744, 774.8296586992524, 985.0248727824085, 1652.5268530344674, 0.0, 1247.727935088415, 1656.6378602458656, 1619.7558457989896, 963.159903650479], [1113.8101274454277, 633.5440000505096, 333.2161460673837, 2029.5743396091705, 1247.727935088415, 0.0, 1137.2642612867073, 665.2593479238003, 1584.583857042599], [319.04388412881383, 954.4862492461586, 1339.0, 1248.8178410000396, 1656.6378602458656, 1137.2642612867073, 0.0, 596.657355607052, 1228.231248584728], [745.5394020439161, 846.2174661397625, 957.6225770103794, 1765.362852220472, 1619.7558457989896, 665.2593479238003, 596.657355607052, 0.0, 1547.7700087545306], [911.8031585819386, 958.0501030739467, 1505.9100238726085, 692.4637174610667, 963.159903650479, 1584.583857042599, 1228.231248584728, 1547.7700087545306, 0.0]]

    m = gp.Model("k_median_total_distance")

    # y[j] = 1 if center j is opened
    y = m.addVars(n, vtype=GRB.BINARY, name="y")

    # x[i,j] = 1 if client i is assigned to center j
    x = m.addVars(n, n, vtype=GRB.BINARY, name="x")

    # Objective: minimize total assignment distance
    m.setObjective(gp.quicksum(D[i][j] * x[i, j] for i in range(n) for j in range(n)),
                   GRB.MINIMIZE)

    # Open exactly k centers
    m.addConstr(gp.quicksum(y[j] for j in range(n)) == k, "k_centers")

    # Each client assigned to exactly one center
    for i in range(n):
        m.addConstr(gp.quicksum(x[i, j] for j in range(n)) == 1, f"assign_{i}")

    # Linking: can only assign to an open center
    for i in range(n):
        for j in range(n):
            m.addConstr(x[i, j] <= y[j], f"open_link_{i}_{j}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        total = m.ObjVal
        centers = [j + 1 for j in range(n) if y[j].X > 0.5]
        print(f"Total distance: {total:.3f}")
        print(f"Open centers (1-based): {centers}")
        print("\nAssignments:")
        for i in range(n):
            for j in range(n):
                if x[i, j].X > 0.5:
                    print(f"  client {i+1} -> center {j+1} (d={D[i][j]:.2f})")
    else:
        print("No optimal solution (status:", m.status, ")")

if __name__ == "__main__":
    solve_k_center()
