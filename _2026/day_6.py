"""
Unlike most other solution modules in this repo, this one is particularly noisy with helper functions and test functions.
This repo while serving primarily as the solution to Day 6 2026 doubled as a reference for my studying and learning some cool graph stuffs.
"""
import math
from collections import defaultdict, deque
from itertools import chain

from icecream import ic


def parse_input(connections: list[str]):
    graph: defaultdict[int, set[int]] = defaultdict(set)
    for line in connections:
        node, _, edges = line.partition("-")
        graph[
            int(node)
        ]  # this ensures that the node is initialize with an empty set for it's neighbors
        for n in edges.split(","):
            n = n.strip()
            if not n:
                continue

            node, n = int(node), int(n)  # type: ignore

            graph[node].add(n)  # type: ignore
            graph[n].add(node)  # type: ignore

    return dict(graph)


def get_middle_node(graph: dict[int, set[int]]) -> int:
    while len(graph) > 1:
        boundary = [k for k, v in graph.items() if len(v) in (2, 3)]
        if not boundary:
            raise ValueError("Not a square graph")

        for k in boundary:
            for n in graph:
                graph[n].discard(k)

        for k in boundary:
            del graph[k]

    if len(graph) == 1:
        (center,) = graph
        ic(center)
        return center
    else:
        print("No middle: the grid has an even side length")
        return -1


def bfs(start: int, graph: dict[int, set[int]]) -> dict[int, int]:
    dist = {start: 0}
    stack = deque([start])

    while stack:
        node = stack.popleft()
        for n in graph[node]:
            if n not in dist:
                dist[n] = dist[node] + 1
                stack.append(n)

    return dist


def coords(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    n = math.isqrt(len(graph))
    A = next(k for k in graph if len(graph[k]) == 2)
    dist_A = bfs(A, graph)

    B = next(k for k in dist_A if dist_A[k] == (n - 1) and len(graph[k]) == 2)
    dist_B = bfs(B, graph)

    pos = {}
    for node in graph:
        dA, dB = dist_A[node], dist_B[node]
        y2 = dA + dB - (n - 1)
        x2 = dA - dB + (n - 1)
        if y2 % 2 or x2 % 2:
            raise ValueError(f"light {node} doesn't sit on a grid point")
        pos[node] = (x2 // 2, y2 // 2)
    return pos


def is_symmetrical(x: int, y: int, graph: dict[int, set[int]]) -> bool:
    return x in graph[y] and y in graph[x]


def has_self_loop(x: int, graph: dict[int, set[int]]) -> bool:
    return x in graph[x]


def all_nodes_are_keys(nodes: list[int], graph: dict[int, set[int]]) -> bool:
    return all(n in graph for n in nodes)


def build_degree_histogram(graph: dict[int, set[int]]):
    from matplotlib import pyplot as plt

    degrees = [len(v) for v in graph.values()]
    plt.hist(degrees)

    plt.title("Graph Degree")
    plt.xlabel("Degree")
    plt.ylabel("Frequency")

    plt.show()


def get_unique_edges(graph: dict[int, set[int]]) -> set[frozenset[int]]:
    return {frozenset({k, i}) for k, v in graph.items() for i in v}


if __name__ == "__main__":
    connections = [
        line.strip()
        for line in open("_2026/data/day_6_input.txt").readlines()
        if line.strip()
    ]
    graph = parse_input(connections)

    expected_checks = (True, True, True)
    # Checks
    check_0 = all_nodes_are_keys(list(chain(*graph.values())), graph)
    if not check_0:
        raise ValueError("Not all nodes are keys in the graph")
    check_1 = all(has_self_loop(x, graph) is False for x in graph)
    if not check_1:
        raise ValueError("Graph contains self looped node(s)")
    check_2 = all(is_symmetrical(x, y, graph) is True for x in graph for y in graph[x])
    if not check_2:
        raise ValueError("Graph is not symmetrical")

    total_degree = sum(len(v) for v in graph.values())
    if total_degree / 2 != len(get_unique_edges(graph)):
        raise ValueError("Total degree disgrees with the length of wires")

    get_middle_node(graph)
