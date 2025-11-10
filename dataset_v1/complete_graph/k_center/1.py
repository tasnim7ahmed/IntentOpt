# k-Median (minimize total distance)
import gurobipy as gp
from gurobipy import GRB

def solve_k_center():
    # Same signature/name for compatibility with your pipeline
    n = 10
    k = 4
    D = [[0.0, 1387.8919266282949, 489.24942514018346, 1458.1145359675968, 2193.8824034118147, 897.0356737610829, 1274.0996821285216, 397.7247792129628, 1013.8012625756588, 1780.023876244361], [1387.8919266282949, 0.0, 1022.5091686630492, 1553.4844704727498, 1264.0015822774906, 556.6228525671579, 431.3722290551398, 1332.0604340644609, 1143.5055749754786, 768.760690982571], [489.24942514018346, 1022.5091686630492, 0.0, 1072.9664486832755, 1705.0293252610056, 675.32658765963, 816.647414739066, 310.16124838541646, 577.5413405116554, 1301.2893605958668], [1458.1145359675968, 1553.4844704727498, 1072.9664486832755, 0.0, 1271.6611183802074, 1568.2668777985461, 1126.282380222651, 1065.1558571401652, 511.0352238349134, 1194.3387291719214], [2193.8824034118147, 1264.0015822774906, 1705.0293252610056, 1271.6611183802074, 0.0, 1696.8208508855612, 1010.7512057870621, 1913.1191808144101, 1307.841351234927, 499.50875868196744], [897.0356737610829, 556.6228525671579, 675.32658765963, 1568.2668777985461, 1696.8208508855612, 0.0, 692.275234281857, 963.3202997964903, 1068.8011976041194, 1203.9950166009824], [1274.0996821285216, 431.3722290551398, 816.647414739066, 1126.282380222651, 1010.7512057870621, 692.275234281857, 0.0, 1100.096813921393, 752.4553142878319, 532.1700855929428], [397.7247792129628, 1332.0604340644609, 310.16124838541646, 1065.1558571401652, 1913.1191808144101, 963.3202997964903, 1100.096813921393, 0.0, 652.5289265618804, 1550.9074762860614], [1013.8012625756588, 1143.5055749754786, 577.5413405116554, 511.0352238349134, 1307.841351234927, 1068.8011976041194, 752.4553142878319, 652.5289265618804, 0.0, 1033.3034404278349], [1780.023876244361, 768.760690982571, 1301.2893605958668, 1194.3387291719214, 499.50875868196744, 1203.9950166009824, 532.1700855929428, 1550.9074762860614, 1033.3034404278349, 0.0]]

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
