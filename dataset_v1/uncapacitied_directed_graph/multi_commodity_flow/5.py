import gurobipy as gp
from gurobipy import GRB

def solve_multi_commodity_flow():
    """Multi-Commodity Flow Problem - Variant 5
    Route 5 different traffic types through 6 nodes
    Network has 16 edges with shared capacity constraints
    """

    m = gp.Model("multi_commodity_flow")

    # Problem data
    num_nodes = 6
    commodities = [{'id': 1, 'name': 'Database Sync', 'description': 'replication traffic', 'source': 3, 'destination': 6, 'demand': 47, 'unit': 'Mbps'}, {'id': 2, 'name': 'Gaming Traffic', 'description': 'real-time game data', 'source': 2, 'destination': 3, 'demand': 13, 'unit': 'Mbps'}, {'id': 3, 'name': 'Backup Traffic', 'description': 'backup data streams', 'source': 1, 'destination': 2, 'demand': 76, 'unit': 'Mbps'}, {'id': 4, 'name': 'Web Traffic', 'description': 'HTTP/HTTPS requests', 'source': 4, 'destination': 2, 'demand': 19, 'unit': 'Mbps'}, {'id': 5, 'name': 'File Transfer', 'description': 'bulk data transfers', 'source': 4, 'destination': 5, 'demand': 48, 'unit': 'Mbps'}]
    edges = [{'from': 1, 'to': 6, 'capacity': 146, 'cost': 2}, {'from': 1, 'to': 5, 'capacity': 83, 'cost': 5}, {'from': 1, 'to': 2, 'capacity': 115, 'cost': 4}, {'from': 2, 'to': 6, 'capacity': 34, 'cost': 5}, {'from': 2, 'to': 4, 'capacity': 192, 'cost': 9}, {'from': 3, 'to': 5, 'capacity': 146, 'cost': 1}, {'from': 3, 'to': 4, 'capacity': 95, 'cost': 2}, {'from': 3, 'to': 6, 'capacity': 188, 'cost': 6}, {'from': 4, 'to': 5, 'capacity': 70, 'cost': 9}, {'from': 4, 'to': 1, 'capacity': 44, 'cost': 7}, {'from': 5, 'to': 4, 'capacity': 78, 'cost': 7}, {'from': 5, 'to': 6, 'capacity': 56, 'cost': 4}, {'from': 5, 'to': 3, 'capacity': 86, 'cost': 8}, {'from': 6, 'to': 2, 'capacity': 41, 'cost': 10}, {'from': 6, 'to': 4, 'capacity': 168, 'cost': 1}, {'from': 6, 'to': 1, 'capacity': 45, 'cost': 10}]

    # Convert edges to dictionary for easier access
    edge_dict = {}
    for e in edges:
        edge_dict[(e['from'], e['to'])] = {
            'capacity': e['capacity'],
            'cost': e['cost']
        }

    # Decision variables: flow of commodity k on edge (i,j)
    x = {}
    for k, comm in enumerate(commodities):
        for e in edges:
            x[comm['id'], e['from'], e['to']] = m.addVar(
                lb=0,
                name=f"x_{comm['id']}_{e['from']}_{e['to']}"
            )

    # Objective: minimize total routing cost across all commodities
    obj = gp.quicksum(
        edge_dict[(e['from'], e['to'])]['cost'] * x[comm['id'], e['from'], e['to']]
        for comm in commodities
        for e in edges
    )
    m.setObjective(obj, GRB.MINIMIZE)

    # Flow conservation constraints for each commodity
    for comm in commodities:
        k = comm['id']
        source = comm['source']
        dest = comm['destination']
        demand = comm['demand']

        for node in range(1, num_nodes + 1):
            inflow = gp.quicksum(
                x[k, e['from'], e['to']] for e in edges if e['to'] == node
            )
            outflow = gp.quicksum(
                x[k, e['from'], e['to']] for e in edges if e['from'] == node
            )

            if node == source:
                m.addConstr(outflow - inflow == demand, f"flow_k{k}_source_{node}")
            elif node == dest:
                m.addConstr(inflow - outflow == demand, f"flow_k{k}_dest_{node}")
            else:
                m.addConstr(inflow == outflow, f"flow_k{k}_transit_{node}")

    # Shared capacity constraints
    for e in edges:
        total_flow = gp.quicksum(
            x[comm['id'], e['from'], e['to']] for comm in commodities
        )
        m.addConstr(
            total_flow <= e['capacity'],
            f"capacity_{e['from']}_{e['to']}"
        )

    # Solve
    m.optimize()

    if m.status == GRB.OPTIMAL:
        print(f"Minimum total cost: {m.ObjVal:.2f}")

        print("\nRouting solution by traffic type:")
        print("="*60)

        for comm in commodities:
            k = comm['id']
            print(f"\n{comm['name']} (Commodity {k}):")
            print(f"  Source: Node {comm['source']}, Destination: Node {comm['destination']}")
            print(f"  Demand: {comm['demand']} {comm['unit']}")
            print("  Routes used:")

            total_routed = 0
            for e in edges:
                flow = x[k, e['from'], e['to']].X
                if flow > 1e-3:
                    print(f"    Edge {e['from']} → {e['to']}: {flow:.2f} units")
                    total_routed += flow

            print(f"  Total routed: {total_routed:.2f} {comm['unit']}")

        print("\nEdge capacity utilization:")
        print("="*60)

        congested_edges = []
        for e in edges:
            total_flow = sum(x[comm['id'], e['from'], e['to']].X for comm in commodities)
            if total_flow > 1e-3:
                utilization = (total_flow / e['capacity']) * 100
                if utilization > 80:
                    congested_edges.append((e['from'], e['to'], utilization))
                if utilization > 90 or len([c for c in commodities if x[c['id'], e['from'], e['to']].X > 0]) > 2:
                    print(f"  Edge {e['from']} → {e['to']}: {total_flow:.2f}/{e['capacity']} ({utilization:.1f}% utilized)")

        if congested_edges:
            print("\nCongested edges (>80% utilization):")
            for u, v, util in congested_edges:
                print(f"  Edge {u} → {v}: {util:.1f}%")

        print("\nSummary Statistics:")
        print("="*60)
        print(f"  Total commodities routed: {len(commodities)}")
        print(f"  Total demand satisfied: {sum(c['demand'] for c in commodities)} units")
        print(f"  Average cost per unit: {m.ObjVal / sum(c['demand'] for c in commodities):.2f}")

    elif m.status == GRB.INFEASIBLE:
        print("Problem is infeasible! Network capacity insufficient for all commodities.")
        print("\nTrying to identify bottlenecks...")
        m.computeIIS()
        print("Infeasible constraints:")
        for c in m.getConstrs():
            if c.IISConstr:
                print(f"  {c.constrName}")

    return m

if __name__ == "__main__":
    solve_multi_commodity_flow()
