"""64-Maze Blitz: fastest exact shortest-path solver (Python 3.13, stdlib only).

Reads a batch of 2D grid mazes and writes one line per maze: the minimum
number of 4-directional steps from 'S' to 'E', or -1 if unreachable.

Grading mode (files): reads the single /input/<id>.in file and writes
/output/<id>.out (or the directories MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR
name, which is how the kit's process driver hands them over). Sample mode: when no /input file exists, reads stdin and
writes stdout (the listing's free-sample check pipes stdin/stdout).

Method: breadth-first search, layer by layer, over a flat grid padded with
walls, so neighbour lookups need no bounds checks. Visited cells are marked
by writing '#' into the working copy of the grid, so no separate visited or
distance array is needed; the layer counter is the distance. The goal is
detected when it is popped from its layer (not when first discovered), so
the goal test runs once per popped cell instead of once per neighbour.
Input is parsed with one C-level bytes.split() over the whole file.
"""

import os
import sys

WALL = 35  # ord('#')
START = 83  # ord('S')
EXIT = 69  # ord('E')


def bfs(grid, start, goal, stride):
    """Shortest 4-directional path length from start to goal, or -1.

    grid is a bytearray of the maze padded with one wall cell on every side
    (stride = columns + 2). Cells already visited hold WALL.
    The goal is detected when it is popped from the current layer, not when
    it is first discovered: that drops four goal comparisons per expanded
    cell to one per popped cell (the popped cell's layer is dist - 1, since
    dist was already raised for the layer being expanded).
    """
    w = WALL
    g = grid
    g[start] = w
    cur = [start]
    dist = 0
    while cur:
        dist += 1
        nxt = []
        append = nxt.append
        for p in cur:
            if p == goal:
                return dist - 1
            q = p - 1
            if g[q] != w:
                g[q] = w
                append(q)
            q = p + 1
            if g[q] != w:
                g[q] = w
                append(q)
            q = p - stride
            if g[q] != w:
                g[q] = w
                append(q)
            q = p + stride
            if g[q] != w:
                g[q] = w
                append(q)
        cur = nxt
    return -1


def solve(data):
    """Solve every maze in one input batch; return the list of answers."""
    toks = data.split()
    t = int(toks[0])
    idx = 1
    answers = []
    for _ in range(t):
        rows_n = int(toks[idx])
        cols = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + rows_n]
        idx += rows_n
        stride = cols + 2
        wall_row = b'#' * stride
        grid = bytearray(
            b''.join([wall_row]
                     + [b'#' + row + b'#' for row in rows]
                     + [wall_row]))
        start = grid.find(START)
        goal = grid.find(EXIT)
        answers.append(bfs(grid, start, goal, stride))
    return answers


def main():
    # The grader mounts the case at /input and /output (docker driver, and
    # the server); the process driver instead hands the same directories
    # over as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR env vars, so honour
    # them, with /input and /output as the fallback.
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    in_path = None
    out_path = None
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        names = []
    for name in names:
        if name.endswith('.in'):
            in_path = os.path.join(in_dir, name)
            out_path = os.path.join(out_dir, name[:-3] + '.out')
            break
    if in_path is not None:
        with open(in_path, 'rb') as f:
            data = f.read()
        answers = solve(data)
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        with open(out_path, 'wb') as f:
            f.write('\n'.join(map(str, answers)).encode('ascii') + b'\n')
    else:
        data = sys.stdin.buffer.read()
        answers = solve(data)
        sys.stdout.buffer.write(
            '\n'.join(map(str, answers)).encode('ascii') + b'\n')


if __name__ == '__main__':
    main()
