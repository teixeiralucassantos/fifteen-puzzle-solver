"""A sliding-tile ("fifteen puzzle") solver - built from scratch -
finds a shortest-or-near-shortest sequence of blank-tile slides from
a scrambled board to the solved arrangement, using A* search guided
by the sum of each tile's Manhattan distance from where it belongs.

## Why Manhattan distance is a safe (admissible) heuristic here

Every move slides exactly one tile into the adjacent blank space,
moving that one tile exactly one row or column closer to - or
farther from - its goal position. So the true number of moves left
can never be smaller than the sum, over every tile, of how many
rows-plus-columns away it currently sits from its goal cell: each
move can reduce that total sum by at most 1. A* with a heuristic
that never overestimates the true remaining cost (an "admissible"
heuristic) is guaranteed to find an optimal solution, which is
exactly the property Manhattan distance has here.

## Why not every scrambled arrangement is solvable

Sliding tiles around only ever produces permutations reachable from
the solved state by an *even* number of "inversions" relative to the
blank's own row - physically picking up two tiles and swapping them
changes that parity, but no sequence of legal slides ever can. For a
board with an even width (4, as in the classic 15-puzzle), a
configuration is solvable exactly when `inversions + blank_row_from_bottom`
is *odd* (the goal state itself has 0 inversions and its blank sits
on row 1 from the bottom, an odd sum, confirming the rule);
checking this up front avoids ever launching a search for something
structurally unreachable, which would otherwise search forever.

## Why A* explores by `g + h`, not depth-first or purely greedy

Always expanding the state with the lowest `g + h` (moves taken so
far, plus the heuristic's guess at moves remaining) is what makes
A* provably find a shortest path once a solution is found, rather
than just *some* path (depth-first) or a fast-looking path that
might not be shortest (pure greedy best-first, which ignores `g`
entirely).
"""

from __future__ import annotations

import heapq

__all__ = ["goal_state", "manhattan_distance", "is_solvable", "solve"]


def goal_state(size):
    """Returns the solved board for an `size`x`size` puzzle, as a
    flat tuple with `0` representing the blank."""
    return tuple(range(1, size * size)) + (0,)


def _goal_positions(size):
    goal = goal_state(size)
    return {value: divmod(index, size) for index, value in enumerate(goal)}


def manhattan_distance(state, size):
    """Returns the sum, over every non-blank tile, of how many rows
    plus columns it sits from its goal position."""
    goal_positions = _goal_positions(size)
    total = 0
    for index, value in enumerate(state):
        if value == 0:
            continue
        row, col = divmod(index, size)
        goal_row, goal_col = goal_positions[value]
        total += abs(row - goal_row) + abs(col - goal_col)
    return total


def _count_inversions(state):
    values = [v for v in state if v != 0]
    inversions = 0
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            if values[i] > values[j]:
                inversions += 1
    return inversions


def is_solvable(state, size):
    """Returns whether `state` can reach the goal via legal slides."""
    inversions = _count_inversions(state)
    blank_row_from_top = state.index(0) // size

    if size % 2 == 1:
        return inversions % 2 == 0

    blank_row_from_bottom = size - blank_row_from_top
    return (inversions + blank_row_from_bottom) % 2 == 1


def _neighbors(state, size):
    blank = state.index(0)
    row, col = divmod(blank, size)
    moves = []
    if row > 0:
        moves.append(blank - size)
    if row < size - 1:
        moves.append(blank + size)
    if col > 0:
        moves.append(blank - 1)
    if col < size - 1:
        moves.append(blank + 1)

    for target in moves:
        new_state = list(state)
        new_state[blank], new_state[target] = new_state[target], new_state[blank]
        yield tuple(new_state)


def solve(start, size, max_expansions=200_000):
    """Returns a list of states from `start` to the solved board
    (inclusive of both ends), or `None` if `start` is unsolvable or
    the search gives up after `max_expansions` node expansions."""
    goal = goal_state(size)
    if start == goal:
        return [start]
    if not is_solvable(start, size):
        return None

    counter = 0
    open_set = [(manhattan_distance(start, size), 0, counter, start)]
    came_from = {}
    g_scores = {start: 0}
    expansions = 0

    while open_set:
        _, g, _, current = heapq.heappop(open_set)

        if current == goal:
            path = [current]
            while path[-1] in came_from:
                path.append(came_from[path[-1]])
            path.reverse()
            return path

        if g > g_scores.get(current, float("inf")):
            continue

        expansions += 1
        if expansions > max_expansions:
            return None

        for neighbor in _neighbors(current, size):
            tentative_g = g + 1
            if tentative_g < g_scores.get(neighbor, float("inf")):
                g_scores[neighbor] = tentative_g
                came_from[neighbor] = current
                counter += 1
                f = tentative_g + manhattan_distance(neighbor, size)
                heapq.heappush(open_set, (f, tentative_g, counter, neighbor))

    return None
