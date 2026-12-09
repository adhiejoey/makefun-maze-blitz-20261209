# 64-Maze Blitz: fastest exact shortest-path solver for 64 grid mazes.
#
# Strategy: whole-grid bitset BFS. The grid is one Python int; each level is
# a handful of big-int shifts/ands done in C, so a level costs ~microseconds
# no matter how wide the maze is. Cells are laid out row-major with a
# one-cell wall padding on every side (stride W = C + 2), so horizontal
# shifts can never wrap into a neighbouring row: the padding bits are
# always 0 in the open mask. A level budget (open_cells // 16) guards the
# one weak spot of bitset BFS - very long winding corridors, where a plain
# flat BFS that only visits open cells is cheaper; when the budget is spent
# we fall back to that flat BFS. Correctness first, speed second: both
# searches are plain breadth-first searches, so the first time E is
# reached the distance is minimal.
#
# I/O: reads the batch from /input/<id>.in (MAKEFUN_INPUT_DIR) and writes
# one line per maze to /output/<id>.out (MAKEFUN_OUTPUT_DIR). When /input
# holds no .in file (the public sample check), reads stdin and writes
# stdout instead. Standard library only.

import os
import sys

# int(..., 2) on a whole 120x122 grid needs more than the default 4300
# digit limit; the largest grid here is 14,640 digits.
sys.set_int_max_str_digits(100000)

# '#' -> b'0', anything else -> b'1': builds one row of the open bitmask.
_TR01 = bytes(48 if i == 35 else 49 for i in range(256))
# '#' -> 1 (wall/seen), anything else -> 0: builds the seen array.
_TRWALL = bytes(1 if i == 35 else 0 for i in range(256))


def _classic(rows, r_count, c_count, start, target):
    """Flat padded-grid BFS. Visits each open cell once."""
    width = c_count + 2
    wall = b'#' * width
    grid = wall + b''.join(b'#' + row + b'#' for row in rows) + wall
    seen = bytearray(grid.translate(_TRWALL))
    seen[start] = 1
    queue = [start]
    dist = 0
    while queue:
        dist += 1
        nxt = []
        append = nxt.append
        for u in queue:
            if u == target:
                return dist - 1
            v = u - 1
            if not seen[v]:
                seen[v] = 1
                append(v)
            v = u + 1
            if not seen[v]:
                seen[v] = 1
                append(v)
            v = u - width
            if not seen[v]:
                seen[v] = 1
                append(v)
            v = u + width
            if not seen[v]:
                seen[v] = 1
                append(v)
        queue = nxt
    return -1


def _solve_maze(rows, r_count, c_count):
    width = c_count + 2
    # Pad every row with a wall on each side. In this padded layout the
    # flat index of cell (r, c) is r*W + c + 1 - exactly the bitset index -
    # so S and E are found here directly, with no second join and no
    # divmod.
    padded = b''.join(b'#' + row + b'#' for row in rows)
    start = padded.find(b'S')
    target = padded.find(b'E')
    # Adjacent S/E is answered without any search: a flat-index gap of 1
    # is a horizontal step, a gap of W a vertical one (a gap of 1 can
    # never span rows - the cell after a row's last cell is its wall).
    gap = target - start
    if gap == 1 or gap == -1 or gap == width or gap == -width:
        return 1
    # Open mask in one C-speed pass: reverse so bit i is cell i, translate
    # '#'->'0' and open->'1', parse as binary. The double reversal cancels
    # out, so bit r*W + c + 1 is cell (r, c), exactly as the shifts expect.
    mask = int(padded[::-1].translate(_TR01), 2)
    budget = mask.bit_count() // 16
    if budget < 48:
        budget = 48
    # Inline bitset loop (same code as _bitset, mask already built).
    frontier = 1 << start
    seen = frontier
    dist = 0
    while True:
        dist += 1
        if dist > budget:
            # Fall back: the flat grid has one extra wall row on top, so
            # the padded indices are one stride further down than the
            # bitset indices.
            return _classic(rows, r_count, c_count,
                            start + width, target + width)
        nxt = ((frontier << 1) | (frontier >> 1)
               | (frontier << width) | (frontier >> width)) & mask & ~seen
        if not nxt:
            return -1
        if (nxt >> target) & 1:
            return dist
        seen |= nxt
        frontier = nxt


def solve_all(data):
    if data[:3] == b'\xef\xbb\xbf':
        data = data[3:]
    toks = data.split()
    total = int(toks[0])
    idx = 1
    out = []
    append = out.append
    for _ in range(total):
        rows_n = int(toks[idx])
        cols_n = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + rows_n]
        idx += rows_n
        append(str(_solve_maze(rows, rows_n, cols_n)))
    return ('\n'.join(out) + '\n').encode()


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    try:
        names = sorted(n for n in os.listdir(in_dir) if n.endswith('.in'))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), 'rb') as fh:
            data = fh.read()
        result = solve_all(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + '.out'), 'wb') as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve_all(sys.stdin.buffer.read()))


if __name__ == '__main__':
    main()
