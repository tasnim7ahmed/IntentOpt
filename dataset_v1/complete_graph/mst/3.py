# MST via LP over the spanning-tree polytope (explicit subset cuts)
import itertools
try:
    import gurobipy as gp
    from gurobipy import GRB
except Exception:
    gp = None

def solve_mst_lp():
    n = 6
    edges = [(1, 2, 539.4905003797564), (1, 3, 1804.6744858838117), (1, 4, 1424.8452547557577), (1, 5, 1211.2344942247971), (1, 6, 598.4454862391394), (2, 3, 1334.815343034384), (2, 4, 885.5382543967256), (2, 5, 810.4276648782419), (2, 6, 506.30919407018473), (3, 4, 760.8429535718918), (3, 5, 625.5213825282074), (3, 6, 1773.3880004105138), (4, 5, 742.2432215924912), (4, 6, 1174.2423088954), (5, 6, 1304.369579528747)]  # (u,v,w) with 1-based nodes

    if gp is None:
        print("Gurobi unavailable; falling back to Kruskal via networkx.")
        import networkx as nx
        G = nx.Graph()
        for u,v,w in edges:
            G.add_edge(u, v, weight=w)
        T = nx.minimum_spanning_tree(G, algorithm="kruskal")
        total = sum(d["weight"] for _,_,d in T.edges(data=True))
        print("MST total weight:", total)
        print("Edges:", sorted((min(u,v), max(u,v)) for u,v in T.edges()))
        return

    m = gp.Model("mst_lp")
    E = list(range(len(edges)))
    x = m.addVars(E, lb=0.0, ub=1.0, name="x")   # continuous

    m.setObjective(gp.quicksum(edges[e][2] * x[e] for e in E), GRB.MINIMIZE)
    m.addConstr(gp.quicksum(x[e] for e in E) == n - 1, "tree_size")

    nodes = list(range(1, n+1))
    for r in range(2, n):
        for S in itertools.combinations(nodes, r):
            Sset = set(S)
            in_edges = [e for e,(u,v,w) in enumerate(edges) if (u in Sset and v in Sset)]
            if not in_edges:
                continue
            m.addConstr(gp.quicksum(x[e] for e in in_edges) <= len(Sset) - 1, 
                        f"cut_{r}_{hash(tuple(sorted(Sset)))%10**8}")

    m.optimize()
    if m.status == GRB.OPTIMAL:
        chosen = [edges[e] for e in E if x[e].X > 1e-6]
        print("MST total weight:", m.ObjVal)
        print("Edges:", sorted((min(u,v), max(u,v)) for u,v,_w in chosen))
    else:
        print("No optimal solution (status:", m.status, ")")

if __name__ == "__main__":
    solve_mst_lp()
