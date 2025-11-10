# k-Median (minimize total distance)
import gurobipy as gp
from gurobipy import GRB

def solve_k_center():
    # Same signature/name for compatibility with your pipeline
    n = 7
    k = 3
    D = [[0.0, 866.5263989054229, 578.6233662755074, 880.032953928431, 731.1826037317901, 1199.882077539289, 1767.659752327919], [866.5263989054229, 0.0, 791.2275273270009, 1060.0952787367746, 498.0923609131142, 402.5232912515747, 902.2821066606608], [578.6233662755074, 791.2275273270009, 0.0, 336.40005945302687, 346.4808797033395, 1193.7436910828053, 1567.0315887052182], [880.032953928431, 1060.0952787367746, 336.40005945302687, 0.0, 564.5759470611549, 1455.9550130412683, 1723.4224670695228], [731.1826037317901, 498.0923609131142, 346.4808797033395, 564.5759470611549, 0.0, 891.3994615210399, 1220.6002621661196], [1199.882077539289, 402.5232912515747, 1193.7436910828053, 1455.9550130412683, 891.3994615210399, 0.0, 680.6614430096654], [1767.659752327919, 902.2821066606608, 1567.0315887052182, 1723.4224670695228, 1220.6002621661196, 680.6614430096654, 0.0]]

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
