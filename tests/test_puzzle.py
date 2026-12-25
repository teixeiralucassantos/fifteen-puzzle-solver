import random

from fifteen_puzzle_solver import goal_state, is_solvable, manhattan_distance, solve


def _scramble(size, num_moves, rng):
    state = list(goal_state(size))
    blank = state.index(0)
    last_blank = -1
    for _ in range(num_moves):
        row, col = divmod(blank, size)
        candidates = []
        if row > 0:
            candidates.append(blank - size)
        if row < size - 1:
            candidates.append(blank + size)
        if col > 0:
            candidates.append(blank - 1)
        if col < size - 1:
            candidates.append(blank + 1)
        candidates = [c for c in candidates if c != last_blank]
        target = rng.choice(candidates)
        state[blank], state[target] = state[target], state[blank]
        last_blank, blank = blank, target
    return tuple(state)


class TestManhattanDistance:
    def test_the_goal_state_has_zero_distance(self):
        assert manhattan_distance(goal_state(3), 3) == 0

    def test_a_simple_adjacent_swap_has_distance_two(self):
        state = (2, 1, 3, 4, 5, 6, 7, 8, 0)
        assert manhattan_distance(state, 3) == 2


class TestIsSolvable:
    def test_the_goal_state_is_always_solvable(self):
        assert is_solvable(goal_state(4), 4) is True
        assert is_solvable(goal_state(3), 3) is True

    def test_swapping_the_last_two_tiles_of_a_4x4_goal_is_unsolvable(self):
        """The classic textbook example: swapping any two tiles of
        a solved board changes the inversion parity by one, which
        no sequence of legal slides can ever undo."""
        state = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 14, 0)
        assert is_solvable(state, 4) is False


class TestSolve:
    def test_returns_none_for_an_unsolvable_board(self):
        state = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 14, 0)
        assert solve(state, 4) is None

    def test_finds_a_valid_path_from_a_scrambled_3x3_board_to_the_goal(self):
        scrambled = _scramble(3, 15, random.Random(42))
        path = solve(scrambled, 3)

        assert path is not None
        assert path[0] == scrambled
        assert path[-1] == goal_state(3)

        for a, b in zip(path, path[1:]):
            diffs = [i for i in range(len(a)) if a[i] != b[i]]
            assert len(diffs) == 2
            i, j = diffs
            assert a[i] == 0 or a[j] == 0
            ri, ci = divmod(i, 3)
            rj, cj = divmod(j, 3)
            assert abs(ri - rj) + abs(ci - cj) == 1

    def test_finds_a_valid_path_for_a_lightly_scrambled_4x4_board(self):
        scrambled = _scramble(4, 20, random.Random(7))
        path = solve(scrambled, 4)
        assert path is not None
        assert path[-1] == goal_state(4)
