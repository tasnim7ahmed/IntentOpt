import gurobipy as gp
from gurobipy import GRB

def solve_shortest_path_uncap():
    """Shortest Path (Uncapacitated) - Variant 5
    Nodes: 5; Source: 1; Destination: 5
    """
    m = gp.Model("shortest_path_uncap")
    num_nodes = 5
    source = 1
    destination = 5
    edges = [(1, 3, 11), (2, 4, 21), (3, 4, 16), (3, 1, 23), (4, 3, 1), (5, 4, 23), (5, 1, 9), (1, 4, 11), (4, 2, 10), (2, 3, 8), (4, 5, 18), (5, 3, 13), (3, 2, 18), (4, 1, 10), (3, 5, 3), (5, 2, 12)]  # (u,v,cost)

    x = {}
    for u, v, c in edges:
        x[u, v] = m.addVar(vtype=GRB.BINARY, name=f"x_{u}_{v}")

    m.setObjective(gp.quicksum(c * x[u, v] for u, v, c in edges), GRB.MINIMIZE)

    for v in range(1, num_nodes+1):
        inflow = gp.quicksum(x[u, w] for u, w, c in edges if w == v)
        outflow = gp.quicksum(x[u, w] for u, w, c in edges if u == v)
        if v == source:
            m.addConstr(outflow - inflow == 1, f"src_{v}")
        elif v == destination:
            m.addConstr(inflow - outflow == 1, f"dst_{v}")
        else:
            m.addConstr(inflow == outflow, f"bal_{v}")

    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Shortest path cost: {m.ObjVal:.2f}")
        chosen = [(u,v,c) for (u,v,c) in edges if x[u,v].X > 0.5]

        # Reconstruct s->t path
        nxt = {}
        for u, v, c in chosen:
            nxt[u] = v
        path = []
        cur = source
        seen = set()
        while True:
            path.append(cur)
            if cur == destination or cur in seen or cur not in nxt:
                break
            seen.add(cur)
            cur = nxt[cur]
        print("Path:", " -> ".join(map(str, path)))
        for u, v, c in chosen:
            print(f"  {u} -> {v} : {c}")
    return m

if __name__ == "__main__":
    solve_shortest_path_uncap()
