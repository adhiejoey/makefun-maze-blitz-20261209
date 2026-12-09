# 64-Maze Blitz: Fastest Python Solver Wins

[![Competition](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/adhiejoey/makefun-maze-blitz-20261209/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![Reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/adhiejoey/makefun-maze-blitz-20261209/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the make.fun bounty **64-Maze Blitz: Fastest Python Solver Wins**
(`u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142`, $2 prize,
top 3 paid: 1st $1.00 / 2nd $0.60 / 3rd $0.40; deadline 15 Dec 2026 08:00 WIB).

## The solver

`main.py` (Python 3.13, standard library only) reads a batch of up to 64
grid mazes from `/input/<id>.in` and writes one line per maze to
`/output/<id>.out`: the minimum number of 4-directional steps from `S` to
`E`, or `-1` if unreachable. When `/input` holds no `.in` file (the public
sample check), it reads stdin and writes stdout instead.

## How it is fast

The whole grid is a single Python int — a **bitset BFS**. One level is a
handful of big-int shifts and ANDs executed in C, so a level costs
microseconds no matter how wide the maze is. Cells are laid out row-major
with a one-cell wall padding on every side (stride `C + 2`), so a horizontal
shift can never wrap into the neighbouring row: the padding bits are always
`0` in the open mask. The open mask itself is built in one C-speed pass
(`bytes.translate` + a single `int(..., 2)` parse of the whole grid).

Bitset BFS has one weak spot: very long winding corridors, where the number
of levels is huge but the open cells are few. A level budget
(`open_cells // 16`, minimum 48) guards it — when the budget runs out the
solver falls back to a plain **flat padded-grid BFS** that visits each open
cell once. Both searches are plain breadth-first searches, so the first time
`E` is reached the distance is minimal. Correctness first, speed second.

## Measured speed (this VM, wall time including ~27 ms Python startup)

- Public practice test (40 mazes, ~212,000 cells): **43.5 ms median**.
- Self-made stress test: 64 mazes of 120x120 (921,600 cells — 3.7x the
  hidden-test cap of 250,000 cells), mixed open / serpentine corridor /
  no-path: **0.160 s total, 2.50 ms per maze**, all 64 answers verified
  against an independent deque BFS.
- Public examples: `ex1-brief` (8, -1), `ex2-edges` (all 15), `p1-practice`
  (all 40) — byte-identical to the kit references.

## Run it

```sh
# sample check (stdin/stdout)
python3 main.py < sample.txt
# grading mode (file in / file out)
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
