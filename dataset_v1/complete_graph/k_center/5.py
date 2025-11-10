# k-Median (minimize total distance)
import gurobipy as gp
from gurobipy import GRB

def solve_k_center():
    # Same signature/name for compatibility with your pipeline
    n = 7
    k = 3
    D = [[0.0, 971.0432534135645, 309.37679292409763, 1342.8049001995785, 674.9348116670232, 1040.4941133903642, 788.2347366108652], [971.0432534135645, 0.0, 1255.5512733456965, 982.0030549850648, 348.12641382118653, 1338.825231312885, 712.5370165822966], [309.37679292409763, 1255.5512733456965, 0.0, 1461.6172549610928, 978.4298646300613, 979.5886891956236, 927.8469701410896], [1342.8049001995785, 982.0030549850648, 1461.6172549610928, 0.0, 1161.5928718789557, 799.1601841933818, 554.6575520084442], [674.9348116670232, 348.12641382118653, 978.4298646300613, 1161.5928718789557, 0.0, 1301.4395875337434, 730.9343335758692], [1040.4941133903642, 1338.825231312885, 979.5886891956236, 799.1601841933818, 1301.4395875337434, 0.0, 627.912414274475], [788.2347366108652, 712.5370165822966, 927.8469701410896, 554.6575520084442, 730.9343335758692, 627.912414274475, 0.0]]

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
