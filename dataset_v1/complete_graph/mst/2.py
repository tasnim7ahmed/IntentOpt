# MST via LP over the spanning-tree polytope (explicit subset cuts)
import itertools
try:
    import gurobipy as gp
    from gurobipy import GRB
except Exception:
    gp = None

def solve_mst_lp():
    n = 9
    edges = [(1, 2, 1515.3352764322487), (1, 3, 1513.7612097025078), (1, 4, 1440.0281247253472), (1, 5, 1584.4888765781855), (1, 6, 742.3213589814051), (1, 7, 1186.7434432091884), (1, 8, 1683.763047462439), (1, 9, 621.232645632858), (2, 3, 1141.0775609046038), (2, 4, 1224.2679445284843), (2, 5, 741.9824795775168), (2, 6, 1032.3032500191016), (2, 7, 362.1670885102621), (2, 8, 1116.2316067913505), (2, 9, 1112.8184937356136), (3, 4, 2145.369432055934), (3, 5, 454.743883961071), (3, 6, 1589.2098665689186), (3, 7, 1194.8008202206759), (3, 8, 2157.133514643913), (3, 9, 895.5339189556139), (4, 5, 1874.7506500865654), (4, 6, 726.4447673429826), (4, 7, 977.840989118374), (4, 8, 334.73123547108656), (4, 9, 1556.2226704427615), (5, 6, 1440.66234767207), (5, 7, 896.9598653228583), (5, 8, 1829.3159923862252), (5, 9, 986.6027569391847), (6, 7, 671.6583953171433), (6, 8, 943.0021208883891), (6, 9, 859.2467631594546), (7, 8, 962.5351941617512), (7, 9, 882.1303758515518), (8, 9, 1694.0944483705741)]  # (u,v,w) with 1-based nodes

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
