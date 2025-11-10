# k-Median (minimize total distance)
import gurobipy as gp
from gurobipy import GRB

def solve_k_center():
    # Same signature/name for compatibility with your pipeline
    n = 9
    k = 3
    D = [[0.0, 1372.152323905768, 1369.706902954059, 385.2025441245164, 342.2177669262658, 689.8296891262364, 543.2973403211173, 946.1606628897653, 1164.129288352458], [1372.152323905768, 0.0, 1268.0981823187035, 1658.1329862227576, 1713.8602626818792, 687.9832846806672, 937.8454030382619, 1987.839530746886, 650.8648093114268], [1369.706902954059, 1268.0981823187035, 0.0, 1752.0576474534164, 1575.3564675970958, 1189.6419629451543, 910.8616799492665, 1243.13032301525, 621.400032185387], [385.2025441245164, 1658.1329862227576, 1752.0576474534164, 0.0, 313.84391024839084, 973.9496906924916, 917.6954832622856, 1138.8121003923343, 1533.5514337641239], [342.2177669262658, 1713.8602626818792, 1575.3564675970958, 313.84391024839084, 0.0, 1031.9476730920032, 851.0963517722303, 827.6357894629739, 1466.2612318410386], [689.8296891262364, 687.9832846806672, 1189.6419629451543, 973.9496906924916, 1031.9476730920032, 0.0, 392.77092560422545, 1436.6366972898888, 700.5041041992545], [543.2973403211173, 937.8454030382619, 910.8616799492665, 917.6954832622856, 851.0963517722303, 392.77092560422545, 0.0, 1069.6840655071944, 621.0547479892574], [946.1606628897653, 1987.839530746886, 1243.13032301525, 1138.8121003923343, 827.6357894629739, 1436.6366972898888, 1069.6840655071944, 0.0, 1482.4105369296321], [1164.129288352458, 650.8648093114268, 621.400032185387, 1533.5514337641239, 1466.2612318410386, 700.5041041992545, 621.0547479892574, 1482.4105369296321, 0.0]]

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
