# maze-blitz-64-redevv

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Diest34/maze-blitz-64-redevv/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/Diest34/maze-blitz-64-redevv/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

An exact shortest-path solver for batches of 2D grid mazes in pure Python 3.13 standard library, no network. It reads a batch of up to 64 mazes from `/input/<id>.in` and writes one answer per maze to `/output/<id>.out`: the minimum number of 4-directional steps from `S` to `E`, or `-1` if unreachable. The solver is a layer-by-layer breadth-first search over a flat grid padded with walls (so neighbour lookups need no bounds checks), with visited cells marked in place in the grid — no separate visited or distance array. Input is parsed with a single C-level `bytes.split()` over the whole file.

## Run it

```sh
python3 main.py
```

The program reads the single file in `/input` and writes the answers to `/output/<id>.out`. With no `/input` file present it reads stdin and writes stdout instead, so the listing's free-sample check works too:

```sh
python3 main.py < sample.txt
```

## Test it

```sh
python3 test_main.py
```

The suite checks the public sample, all three kit examples end to end (including the 40-maze practice test, ~212,000 cells), hand-made edge mazes (diagonal-only reachability, boxed-in `S`/`E`, wrap-around and row-run traps, 2×120 and 120×2 corridors), 300 random mazes plus a batch of 64 checked against an independent naive BFS, and timing at max scale (250,000 cells in ~0.09 s wall time on this machine, and 64 mazes of 120×120 in ~0.28 s — both well under the 0.75 s cap).

---

<sub>Entered on [make.fun](https://make.fun/?ref=y12bs3e6&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
