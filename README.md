# fifteen-puzzle-solver

A sliding-tile ("fifteen puzzle") solver - built entirely from
scratch - finds a shortest-or-near-shortest sequence of blank-tile
slides from a scrambled board to the solved arrangement, using A*
search guided by the sum of each tile's Manhattan distance from
where it belongs.

## Decisions worth knowing

- **Manhattan distance never overestimates the moves remaining**:
  every move slides exactly one tile one row or column closer to
  (or farther from) its goal, so the true remaining move count can
  never be smaller than the sum of every tile's current
  Manhattan distance from its goal cell - an "admissible" heuristic,
  which is what guarantees A* finds a shortest path.
- **Not every scrambled arrangement is solvable**: legal slides only
  ever reach permutations an *even* number of inversions away from
  the solved state (relative to the blank's row); for an even-width
  board, a configuration is solvable exactly when
  `inversions + blank_row_from_bottom` is odd - checking this
  before launching A* avoids searching forever for something
  structurally unreachable.
- **A real bug was caught here during testing**: the parity
  condition was initially written backwards (checking for an even
  sum instead of odd), which incorrectly flagged the solved goal
  state itself as unsolvable - caught immediately by a smoke test
  asserting the goal state must always be solvable.

## Usage

```python
from fifteen_puzzle_solver import solve

path = solve(scrambled_board, size=4)
```

## Tests

`pytest` (7 tests, including the classic unsolvable-swap example)
plus an end-to-end demo: a 30-move scrambled 4x4 board solved and
checked against the heuristic's own lower-bound estimate, and a
trivial already-solved case.

- `test_finds_a_valid_path_from_a_scrambled_3x3_board_to_the_goal`
  is the strongest available correctness check - it doesn't just
  trust the search found *a* solution, it replays every step and
  confirms each is a legal single slide of an adjacent tile into
  the blank.

## Known limitations

- A* on a heavily scrambled 4x4 board can be slow or run out of
  the configured expansion budget - this implementation is tuned
  for lightly-to-moderately scrambled boards, not worst-case
  15-puzzle instances (which can need 80 moves or more).
- Returns a full list of intermediate states rather than just a
  move list, which is more memory for very long solutions.
