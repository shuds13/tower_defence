"""Tidying up hand-placed paths, for the map maker's Smooth and Mirror buttons."""
import math
from .base import smooth_path
from .custom import AREA

SAMPLES = 201  # points along each path while comparing them
STEP = 5  # distance between points while smoothing
POINT_SPACING = 60  # roughly how far apart the finished path's points are
MIRROR_LIMIT = 70  # furthest apart (on average) two sides can be and still be matched


def spread(points, n):
    """n points evenly spaced along the line through points"""
    along = [0]
    for a, b in zip(points, points[1:]):
        along.append(along[-1] + math.dist(a, b))
    out = []
    j = 0
    for i in range(n):
        target = along[-1] * i / (n - 1)
        while j < len(points) - 2 and along[j + 1] < target:
            j += 1
        t = (target - along[j]) / ((along[j + 1] - along[j]) or 1)
        (x1, y1), (x2, y2) = points[j], points[j + 1]
        out.append((x1 + (x2 - x1) * t, y1 + (y2 - y1) * t))
    return out


def spread_steps(points):
    """Points every STEP or so along the line through points (an odd number, so there is a middle one)"""
    length = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
    return [tuple(points[0])] + spread(points, 2 * max(1, round(length / STEP / 2)) + 1)[1:-1] + [tuple(points[-1])]


def to_points(curve):
    """A few points that the same curve goes through: one at each bend, then evenly spaced between them"""
    curve = spread_steps(curve)
    n = len(curve)
    reach = 3  # how many points each side to look when measuring a bend
    turn = [0] * n
    for i in range(reach, n - reach):
        (x1, y1), (x2, y2), (x3, y3) = curve[i - reach], curve[i], curve[i + reach]
        turn[i] = abs(math.remainder(math.atan2(y3 - y2, x3 - x2) - math.atan2(y2 - y1, x2 - x1), math.tau))
    gap = POINT_SPACING // 2 // STEP  # closest together bends can be
    bends = [0, n - 1]
    for i in sorted(range(n), key=lambda i: (-round(turn[i], 3), abs(i - n // 2))):
        if turn[i] > 0.2 and all(abs(i - j) >= gap for j in bends):
            bends.append(i)
    bends.sort()
    chosen = [0]
    for i, j in zip(bends, bends[1:]):
        parts = max(1, round((j - i) * STEP / POINT_SPACING))
        chosen += [round(i + (j - i) * k / parts) for k in range(1, parts + 1)]
    points = [(round(min(max(x, 0), AREA[0]), 1), round(min(max(y, 0), AREA[1]), 1)) for x, y in (curve[i] for i in chosen)]
    return [curve[0]] + points[1:-1] + [curve[-1]]


def smooth_out(points):
    """Iron out wobbles in a curvy path, keeping its ends where they are"""
    if len(points) < 3:
        return points
    curve = spread_steps(smooth_path(points))
    for _ in range(50):
        for amount in (0.5, -0.4):  # the second partly undoes the first's flattening of bends
            curve = [curve[0]] + [tuple(b[k] + amount * ((a[k] + c[k]) / 2 - b[k]) for k in (0, 1))
                                  for a, b, c in zip(curve, curve[1:], curve[2:])] + [curve[-1]]
    return to_points(curve)


def to_edge(p):
    """p moved to the nearest edge of the map"""
    x, y = p
    return min([(0, y), (AREA[0], y), (x, 0), (x, AREA[1])], key=lambda q: math.dist(p, q))


def mirror(paths, curvy):
    """Make the left and right sides match, by averaging them. A path is matched with its own mirror image
    or another path's, whichever is closer. Returns the new paths, and how many were too different to match."""
    flip = lambda line: [(AREA[0] - x, y) for x, y in line]
    lines = [spread(smooth_path(path) if curvy else path, SAMPLES) if len(path) > 1 else None for path in paths]
    pairs = []
    for i, a in enumerate(lines):
        for j, b in enumerate(lines[i:], i):
            if a and b and (curvy or len(paths[i]) == len(paths[j])):
                for step in ((-1,) if i == j else (1, -1)):  # -1: the mirror image runs the other way
                    gap = sum(math.dist(p, q) for p, q in zip(a, flip(b)[::step])) / SAMPLES
                    pairs.append((gap, i, j, step))
    new = [list(path) for path in paths]
    left = {i for i, line in enumerate(lines) if line}
    for gap, i, j, step in sorted(pairs):
        if gap > MIRROR_LIMIT or not {i, j} <= left:
            continue
        left -= {i, j}
        # Straight paths keep their corners, so average those; curves are averaged all the way along
        a, b = (lines[i], lines[j]) if curvy else (paths[i], paths[j])
        line = [((x1 + x2) / 2, (y1 + y2) / 2) for (x1, y1), (x2, y2) in zip(a, flip(b)[::step])]
        line[0], line[-1] = [tuple(round(c, 1) for c in to_edge(p)) for p in (line[0], line[-1])]
        new[i] = to_points(line) if curvy else line
        if i != j:
            new[j] = flip(new[i])[::step]
    return new, len(left)
