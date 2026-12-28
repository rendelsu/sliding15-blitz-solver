# Sliding 15-Puzzle Blitz Solver

[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/c/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rendelsu/sliding15-blitz-solver/rank.svg)](https://make.fun/c/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/rendelsu/sliding15-blitz-solver/reward.svg)](https://make.fun/c/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

Exact fastest solver for the make.fun Sliding 15-Puzzle Blitz bounty.
`main.py` reads the boards from `/input/<id>.in` and writes the fewest
number of single-tile slides for each board to `/output/<id>.out`.

Method: A* search guided by the maximum of three additive disjoint
pattern-database heuristics. Each division partitions the fifteen
tiles into three groups of five; `table.txt` holds the eight distinct
group tables (deflated, base64), each storing the fewest moves of the
group's own tiles needed to bring them home as a residual over the
group's Manhattan distance sum. The heuristic is admissible, so the
depth at which the solved board is reached is proven optimal.
