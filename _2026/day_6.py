"""
Unlike most other solution modules in this repo, this one is particularly noisy with helper functions and test functions.
This repo while serving primarily as the solution to Day 6 2026 doubled as a reference for my studying and learning some cool graph stuffs.
"""

import copy
import math
from collections import defaultdict, deque
from itertools import chain

from hypothesis import given
from hypothesis import strategies as st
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


@st.composite
def grids(draw):
    n = draw(st.integers(min_value=1, max_value=15))
    ids = draw(st.permutations(range(1, n * n + 1)))
    return make_grid(n, ids)


def make_grid(n: int, ids: list[int]) -> tuple[dict[int, set[int]], int | None]:
    graph: defaultdict[int, set[int]] = defaultdict(set)
    for r in range(n):
        for c in range(n):
            me = ids[r * n + c]
            graph[me]
            if c + 1 < n:
                right = ids[r * n + c + 1]
                graph[me].add(right)
                graph[right].add(me)
            if r + 1 < n:  # wire to the neighbour below
                down = ids[(r + 1) * n + c]
                graph[me].add(down)
                graph[down].add(me)
    middle = ids[(n // 2) * n + n // 2] if n % 2 == 1 else None
    return dict(graph), middle


def find_2x(dA: int, dB: int, n: int) -> int:
    return dA - dB + (n - 1)


def find_2y(dA: int, dB: int, n: int) -> int:
    return dA + dB - (n - 1)


def coords(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    """in this version the coordinates are picked from the list of nodes"""
    n = math.isqrt(len(graph))
    if n == 1:
        (only,) = graph
        return {only: (0, 0)}

    # this choices the first corner from the grid
    A = next(k for k in graph if len(graph[k]) == 2)
    dist_A = bfs(A, graph)

    # this choices another corner that is exactly on the same edge as the first corner and has a distance
    # that is a complete corner to corner walk along a single side of the square
    B = next(k for k in dist_A if dist_A[k] == (n - 1) and len(graph[k]) == 2)
    dist_B = bfs(B, graph)

    pos = {}
    for node in graph:
        dA, dB = dist_A[node], dist_B[node]
        y2 = find_2y(dA, dB, n)
        x2 = find_2x(dA, dB, n)
        if y2 % 2 or x2 % 2:
            raise ValueError(f"light {node} doesn't sit on a grid point")
        pos[node] = (x2 // 2, y2 // 2)

    return pos


@given(grids())
def test_coords(grid):
    graph, _ = grid
    side = math.isqrt(len(graph))
    positions = coords(graph)
    assert all(
        x in range(0, side) and y in range(0, side) for (x, y) in positions.values()
    )

    assert len(set(positions.values())) == len(graph)

    def pos_diff_is_one(pos_1: tuple[int, int], pos_2: tuple[int, int]):
        return (abs(pos_1[0] - pos_2[0]) + abs(pos_1[1] - pos_2[1])) == 1

    assert all(
        pos_diff_is_one(positions[s], positions[e]) for s in graph for e in graph[s]
    )


def find_coord_of_goal_when_orientation_is_right(
    goal: int, graph: dict[int, set[int]], anchor_check: dict[int, tuple[int, int]]
):
    orientations = [
        lambda x, y: (x, y),  # does nothing
        lambda x, y: (-y, x),  # rotate 90° anticlockwise
        lambda x, y: (-x, -y),  # rotate 180°
        lambda x, y: (y, -x),  # rotate 90° clockwise
        lambda x, y: (-x, y),  # mirrors the first one to the left
        lambda x, y: (x, -y),  # mirrors the first one to the bottom
        lambda x, y: (y, x),  # mirrors the first one diagonally forward
        lambda x, y: (-y, -x),  # mirrors the first one diagonally backward
    ]

    pos = coords(graph)
    for orientation in orientations:
        turned = {node: orientation(*p) for node, p in pos.items()}
        ref, (fx, fy) = next(iter(anchor_check.items()))
        tx, ty = turned[ref]
        dx, dy = fx - tx, fy - ty

        if all(
            (turned[a][0] + dx, turned[a][1] + dy) == target
            for a, target in anchor_check.items()
        ):
            gx, gy = turned[goal]
            return (gx + dx, gy + dy)

    return None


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

    get_middle_node(copy.deepcopy(graph))

    position_of_2026_in_correct_grid_orientation = (
        find_coord_of_goal_when_orientation_is_right(
            2026, graph, {1: (47, 30), 2: (29, 59), 3: (56, 35)}
        )
    )
    ic(position_of_2026_in_correct_grid_orientation)
