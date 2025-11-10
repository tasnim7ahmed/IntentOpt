# MST via LP over the spanning-tree polytope (explicit subset cuts)
import itertools
try:
    import gurobipy as gp
    from gurobipy import GRB
except Exception:
    gp = None

def solve_mst_lp():
    n = 7
    edges = [(1, 2, 1572.5298089384505), (1, 3, 665.0187967268294), (1, 4, 1205.37338613394), (1, 5, 328.4402533186211), (1, 6, 1139.4955024044632), (1, 7, 977.998977504578), (2, 3, 1384.0881474819441), (2, 4, 930.3338110592348), (2, 5, 1764.6464235081203), (2, 6, 530.0943312279429), (2, 7, 1167.0715487921038), (3, 4, 667.5065542749375), (3, 5, 993.243676043296), (3, 6, 856.3293758829018), (3, 7, 1351.6996707848973), (4, 5, 1513.6036469300673), (4, 6, 473.0549650939096), (4, 7, 1469.9078202390788), (5, 6, 1388.566527034265), (5, 7, 938.000533048889), (6, 7, 1081.8946344261071)]  # (u,v,w) with 1-based nodes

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
