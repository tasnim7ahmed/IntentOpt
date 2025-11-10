import gurobipy as gp
from gurobipy import GRB

def solve_shortest_path_uncap():
    """Shortest Path (Uncapacitated) - Variant 4
    Nodes: 4; Source: 1; Destination: 4
    """
    m = gp.Model("shortest_path_uncap")
    num_nodes = 4
    source = 1
    destination = 4
    edges = [(2, 4, 8), (1, 2, 11), (2, 1, 22), (3, 4, 6), (4, 1, 16), (3, 1, 22), (4, 3, 12), (4, 2, 19), (2, 3, 22), (3, 2, 11), (1, 3, 12)]  # (u,v,cost)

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
