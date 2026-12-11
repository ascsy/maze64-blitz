#!/usr/bin/env python3
"""64-Maze Blitz solver (make.fun).

Reads a batch of grid mazes from /input/<id>.in (the only file in
/input) and writes one shortest-path length per maze to
/output/<id>.out. Also accepts explicit paths (main.py <in> <out>)
and, when /input does not exist, reads stdin and writes stdout, so
the public sample check still works locally.

Algorithm: breadth-first search from 'S', layer by layer, over a
flat grid padded with walls, so no bounds check is ever needed.
Walls and visited cells share one bytearray (`blocked`): a cell is
entered only when its byte is 0, and it is marked 1 the moment it
is queued, so each open cell is queued at most once and each
neighbour test is a single byte load. The search stops the moment
'E' is first queued, which is its shortest distance. Unreachable
mazes cost exactly one scan of their reachable component.
Standard library only, no network.
"""
import os
import sys

# byte -> 1 for '#', 0 for everything else ('.', 'S', 'E').
_WALL = bytes(1 if i == 35 else 0 for i in range(256))


def solve_one(rows, r, c, w, blocked, queue):
    """Shortest steps from S to E in one maze.

    rows: the maze's R row byte-strings; w = c + 2 (padded width).
    blocked/queue are scratch buffers reused across mazes.
    Returns the distance, or -1.
    """
    # Locate S and E and build the padded wall map in one pass,
    # writing straight into the reused `blocked` buffer (no
    # intermediate copy of the grid): (r + 2) rows of w cells,
    # border all walls.
    start = -1
    goal = -1
    ones = b"\x01" * w
    blocked[0:w] = ones
    off = w
    for i in range(r):
        row = rows[i]
        j = row.find(83)  # 'S'
        if j >= 0:
            start = (i + 1) * w + j + 1
        j = row.find(69)  # 'E'
        if j >= 0:
            goal = (i + 1) * w + j + 1
        blocked[off] = 1
        blocked[off + 1:off + 1 + c] = row.translate(_WALL)
        blocked[off + 1 + c] = 1
        off += w
    blocked[off:off + w] = ones
    # Any bytes past (r + 2) * w keep old values; they are never indexed.
    blocked[start] = 1
    queue.clear()
    queue.append(start)
    head = 0
    dist = 0
    wall_local = blocked  # alias: blocked doubles as the wall map
    while head < len(queue):
        dist += 1
        end = len(queue)
        while head < end:
            cell = queue[head]
            head += 1
            nb = cell - w
            if not wall_local[nb]:
                if nb == goal:
                    return dist
                wall_local[nb] = 1
                queue.append(nb)
            nb = cell + w
            if not wall_local[nb]:
                if nb == goal:
                    return dist
                wall_local[nb] = 1
                queue.append(nb)
            nb = cell - 1
            if not wall_local[nb]:
                if nb == goal:
                    return dist
                wall_local[nb] = 1
                queue.append(nb)
            nb = cell + 1
            if not wall_local[nb]:
                if nb == goal:
                    return dist
                wall_local[nb] = 1
                queue.append(nb)
    return -1


def solve(data):
    """Solve a whole batch; data is the raw input bytes."""
    toks = data.split()
    if not toks:
        return b""
    t = int(toks[0])
    idx = 1
    out = []
    # Scratch buffers sized for the largest maze the rules allow
    # (120x120 padded = 122x122); grown if a maze ever exceeds them.
    blocked = bytearray(122 * 122)
    queue = []
    for _ in range(t):
        r = int(toks[idx])
        c = int(toks[idx + 1])
        idx += 2
        rows = toks[idx:idx + r]
        idx += r
        w = c + 2
        need = (r + 2) * w
        if need > len(blocked):
            blocked = bytearray(need)
        out.append(str(solve_one(rows, r, c, w, blocked, queue)))
    return ("\n".join(out) + "\n").encode()


def main():
    if len(sys.argv) >= 3:
        with open(sys.argv[1], "rb") as f:
            data = f.read()
        result = solve(data)
        with open(sys.argv[2], "wb") as f:
            f.write(result)
        return
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    names = sorted(n for n in names if n.endswith(".in"))
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open("/output/" + out_name, "wb") as f:
            f.write(solve(data))
        return
    # No /input: fall back to stdin/stdout (local sample check).
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
