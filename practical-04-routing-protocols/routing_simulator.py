TOPOLOGY = {
    "R1": {"R2": 10, "R3": 25},
    "R2": {"R1": 10, "R3": 5},
    "R3": {"R1": 25, "R2": 5},
}


def run_ripv2(graph):
    nodes = sorted(graph.keys())
    tables = {n: {d: (0 if d == n else 16, n if d == n else None) for d in nodes} for n in nodes}
    for n in nodes:
        for nb in graph[n]:
            tables[n][nb] = (1, nb)

    for _ in range(len(nodes)):
        changed = False
        for u in nodes:
            for nb in graph[u]:
                for d in nodes:
                    cand = min(16, tables[nb][d][0] + 1)
                    if cand < tables[u][d][0]:
                        tables[u][d] = (cand, nb)
                        changed = True
        if not changed:
            break
    return tables


def run_ospf_dijkstra(graph, src):
    dist = {n: float("inf") for n in graph}
    prev = {n: None for n in graph}
    dist[src] = 0
    unvisited = set(graph.keys())

    while unvisited:
        curr = min(unvisited, key=lambda x: dist[x])
        unvisited.remove(curr)
        for nb, cost in graph[curr].items():
            alt = dist[curr] + cost
            if alt < dist[nb]:
                dist[nb] = alt
                prev[nb] = curr

    routes = {}
    for dst in sorted(graph.keys()):
        path = []
        node = dst
        while node is not None:
            path.append(node)
            node = prev[node]
        path.reverse()
        next_hop = "DIRECT" if dst == src else path[1]
        routes[dst] = {"cost": dist[dst], "next_hop": next_hop, "path": " -> ".join(path)}
    return routes


def main():
    print("=== RIPv2 DISTANCE VECTOR ROUTING TABLE (FROM R1) ===")
    rip_tables = run_ripv2(TOPOLOGY)
    for dst, (hops, nh) in sorted(rip_tables["R1"].items()):
        nh_label = "DIRECT" if dst == "R1" else nh
        print(f"  Dest: {dst} | Next Hop: {nh_label:<6} | Metric (Hops): {hops}")

    print("\n=== OSPFv2 LINK STATE ROUTING TABLE (FROM R1) ===")
    ospf_routes = run_ospf_dijkstra(TOPOLOGY, "R1")
    for dst, info in ospf_routes.items():
        print(f"  Dest: {dst} | Next Hop: {info['next_hop']:<6} | Cost: {info['cost']:<3} | Path: {info['path']}")


if __name__ == "__main__":
    main()
