"""Local test suite for the 64-Maze Blitz solver (main.py).

Run: python3 test_main.py
Covers: public sample (stdin mode), kit examples end-to-end (file mode),
hand-made edge mazes, differential tests vs a naive reference BFS, and
timing at max scale (250k cells = grader cap; 64x120x120 = brief cap).
"""
import os
import random
import subprocess
import sys
import time
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
MAIN = os.path.join(HERE, 'main.py')
KIT = os.path.join(HERE, '..', 'kit',
                   'u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142-kit')

PASS = 0


def check(name, cond):
    global PASS
    assert cond, 'FAIL: %s' % name
    PASS += 1
    print('ok - %s' % name)


def run_stdin(data):
    r = subprocess.run([sys.executable, MAIN], input=data,
                       capture_output=True, timeout=30)
    assert r.returncode == 0, 'exit %d: %s' % (r.returncode, r.stderr[:500])
    return r.stdout.decode()


def run_files(in_path, tag):
    """Run main.py in file mode with a fake /input + /output tree."""
    root = os.path.join(HERE, '..', 'tmp-run-' + tag)
    inp = os.path.join(root, 'input')
    outp = os.path.join(root, 'output')
    os.makedirs(inp, exist_ok=True)
    os.makedirs(outp, exist_ok=True)
    import shutil
    shutil.copy(in_path, os.path.join(inp, os.path.basename(in_path)))
    # main.py hard-codes /input and /output; run it with a chroot-free
    # trick: bind via a tiny runner that monkeypatches os.listdir/open.
    # Simpler: temporarily symlink is not possible for /input (no root),
    # so run main.py through a wrapper that rewrites the paths.
    code = open(MAIN).read()
    code = code.replace("'/input'", "'%s'" % inp).replace(
        "'/output'", "'%s'" % outp)
    wrapper = os.path.join(root, 'main_wrapped.py')
    open(wrapper, 'w').write(code)
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, wrapper], capture_output=True,
                       timeout=30)
    dt = time.perf_counter() - t0
    assert r.returncode == 0, 'exit %d: %s' % (r.returncode, r.stderr[:500])
    out_file = os.path.join(outp, os.path.basename(in_path)[:-3] + '.out')
    got = open(out_file).read()
    return got, dt


def naive_bfs(grid):
    """Independent reference: BFS over (row, col) pairs with a deque."""
    R = len(grid)
    C = len(grid[0])
    s = e = None
    for r in range(R):
        for c in range(C):
            if grid[r][c] == 'S':
                s = (r, c)
            elif grid[r][c] == 'E':
                e = (r, c)
    dq = deque([(s[0], s[1], 0)])
    seen = {s}
    while dq:
        r, c, d = dq.popleft()
        if (r, c) == e:
            return d
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen \
                    and grid[nr][nc] != '#':
                seen.add((nr, nc))
                dq.append((nr, nc, d + 1))
    return -1


def batch_text(mazes):
    parts = [str(len(mazes))]
    for g in mazes:
        parts.append('%d %d' % (len(g), len(g[0])))
        parts.extend(g)
    return '\n'.join(parts) + '\n'


def test_sample_stdin():
    sample = ('2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n')
    got = run_stdin(sample.encode())
    lines = [l for l in got.splitlines() if l.strip()]
    check('sample stdin -> 8, -1', lines == ['8', '-1'])


def test_kit_examples():
    for case in ('ex1-brief', 'ex2-edges', 'p1-practice'):
        in_path = os.path.join(KIT, 'examples', 'input', case + '.in')
        ref = open(os.path.join(KIT, 'examples', 'reference',
                                case + '.out')).read()
        got, dt = run_files(in_path, case)
        check('kit %s matches reference' % case, got == ref)
        print('    %s wall %.3fs (incl. python start)' % (case, dt))


def test_edges():
    mazes = [
        (['SE', '..'], 1),          # adjacent
        (['S#', '#E'], -1),         # diagonal only
        (['S.', '.E'], 2),
        (['S.', '#E'], 2),
        (['E.', 'S.'], 1),          # E above S
        (['S' + '.' * 118 + 'E',
          '#' * 120], 119),         # 2x120 corridor
        (['S#', '.#', '.#', '.#', '.#', '.#', 'E#'], 6),  # 120x2 style
        (['S#E', '###', '...'], -1),  # E boxed in by walls
        (['###', '#S#', '###', '...', '..E'], -1),  # S boxed in
        (['S..', '###', '..E'], -1),  # wall row blocks
        (['S..', '...', '..E'], 4),
        # wrap-around trap: E only reachable by wrapping left edge to right
        (['E#.', '###', '.#S'], -1),
        # row-run trap: stepping left off row 1 must NOT land on row 0
        (['.E', 'S#'], 2),
        (['S' + '#' * 118 + 'E'] + ['#' * 120] * 119, -1),  # 120x120 wall
    ]
    text = batch_text([g for g, _ in mazes])
    got = run_stdin(text.encode()).splitlines()
    for i, (_, want) in enumerate(mazes):
        check('edge %d == %d' % (i, want), int(got[i]) == want)
    # cross-check every edge maze against the naive reference too
    for i, (g, _) in enumerate(mazes):
        check('edge %d naive agrees' % i, naive_bfs(g) == int(got[i]))


def test_random_differential():
    rng = random.Random(20261209)
    kinds = 0
    for trial in range(300):
        R = rng.randint(2, 40)
        C = rng.randint(2, 40)
        density = rng.choice([0.0, 0.1, 0.25, 0.4, 0.55])
        cells = [['.' if rng.random() > density else '#'
                  for _ in range(C)] for _ in range(R)]
        sr, sc = rng.randrange(R), rng.randrange(C)
        er, ec = rng.randrange(R), rng.randrange(C)
        while (er, ec) == (sr, sc):
            er, ec = rng.randrange(R), rng.randrange(C)
        cells[sr][sc] = 'S'
        cells[er][ec] = 'E'
        grid = [''.join(row) for row in cells]
        want = naive_bfs(grid)
        got = run_stdin(batch_text([grid]).encode()).splitlines()
        assert int(got[0]) == want, (
            'trial %d: got %s want %d\n%s' % (trial, got[0], want,
                                              '\n'.join(grid)))
        kinds += 1
    check('random differential 300 mazes vs naive BFS', kinds == 300)


def test_batch_differential():
    rng = random.Random(777)
    mazes = []
    for _ in range(64):
        R = rng.randint(2, 30)
        C = rng.randint(2, 30)
        cells = [['.' if rng.random() > 0.3 else '#'
                  for _ in range(C)] for _ in range(R)]
        sr, sc = rng.randrange(R), rng.randrange(C)
        er, ec = rng.randrange(R), rng.randrange(C)
        while (er, ec) == (sr, sc):
            er, ec = rng.randrange(R), rng.randrange(C)
        cells[sr][sc] = 'S'
        cells[er][ec] = 'E'
        mazes.append([''.join(row) for row in cells])
    got = run_stdin(batch_text(mazes).encode()).splitlines()
    ok = all(int(got[i]) == naive_bfs(mazes[i]) for i in range(64))
    check('batch of 64 random mazes vs naive BFS', ok)


def gen_maze(rng, R, C, density, kind):
    cells = [['.' if rng.random() > density else '#'
              for _ in range(C)] for _ in range(R)]
    if kind == 'serpentine':
        for r in range(R):
            for c in range(C):
                cells[r][c] = '#' if (r % 2 == 0 and c < C - 1) else '.'
        for r in range(0, R, 2):
            cells[r][C - 1] = '.'
    sr, sc = 0, 0
    er, ec = R - 1, C - 1
    cells[sr][sc] = 'S'
    cells[er][ec] = 'E'
    return [''.join(row) for row in cells]


def test_timing():
    rng = random.Random(4242)
    # 250,000 cells: the grader's per-test cap (e.g. 17 mazes of 120x120).
    mazes = [gen_maze(rng, 120, 120, 0.15, 'open') for _ in range(17)]
    cells = sum(len(g) * len(g[0]) for g in mazes)
    text = batch_text(mazes)
    t0 = time.perf_counter()
    got = run_stdin(text.encode()).splitlines()
    dt = time.perf_counter() - t0
    check('timing 250k cells: %d mazes, %d cells, %.3fs < 0.75s'
          % (len(mazes), cells, dt), dt < 0.75 and len(got) == 17)
    print('    250k-cell wall time: %.3fs' % dt)
    # 64 x 120 x 120 = 921,600 cells: the brief's absolute cap (beyond the
    # grader's 250k cap, reported for information).
    mazes = [gen_maze(rng, 120, 120, 0.10, 'open') for _ in range(64)]
    text = batch_text(mazes)
    t0 = time.perf_counter()
    got = run_stdin(text.encode()).splitlines()
    dt = time.perf_counter() - t0
    print('    921,600-cell wall time: %.3fs (info only; grader caps at '
          '250k cells)' % dt)
    check('timing 921k cells completes with 64 answers', len(got) == 64)
    # worst case for BFS: serpentine corridors, long single paths
    mazes = [gen_maze(rng, 117, 117, 0.0, 'serpentine') for _ in range(18)]
    text = batch_text(mazes)
    t0 = time.perf_counter()
    got = run_stdin(text.encode()).splitlines()
    dt = time.perf_counter() - t0
    print('    serpentine 18x117x117 wall time: %.3fs' % dt)
    check('serpentine batch completes < 0.75s', dt < 0.75)


if __name__ == '__main__':
    test_sample_stdin()
    test_kit_examples()
    test_edges()
    test_random_differential()
    test_batch_differential()
    test_timing()
    print('ALL %d CHECKS PASSED' % PASS)
