"""Hand-placed pixels for the hoodie turtle. Rows are the left half; the right half is mirrored."""
import math

PAL = dict(
    K='#17181c', H='#34363d', h='#50535e', i='#202127', B='#3b4446',
    G='#9aa84f', g='#76863c', D='#4c6b45', S='#5a7638', s='#3c5228', L='#86a04a',
    C='#ecd5a6', c='#c2a67a', W='#fffaf0', E='#17181c', w='#ffffff', x='#1f2a18')

SIT = """
.................KKK
...............KKhhh
.............KKhhHHH
............KhhHHiii
...........KhHHiiBBB
..........KhHHiBBBBB
.........KhHHiBBBCCC
........KhHHiBBBCBCB
........KhHiBBBCBCBB
.......KhHHiBBBCCCCC
.......KhHiBBBBBBBBB
......KhHHiBBCCCCCCC
......KhHiiCCCCCCCCC
......KhHiCCCCcccccc
.....KhHiiCccggggggg
.....KhHiiggKKgggggg
.....KhHiiGKWEEKGGGG
.....KhHiiGKWEwEKGGG
.....KhHiiGGWEEEGGGG
.....KhHHiDGGEEGGGGG
.....KHhHiGDGGGGGGDG
......KhHiDGCCCCCCCC
......KHhHiCCCCCKCCC
....KKKHhHHicCCCCKKK
...KLLLKHhHHiccCCCCC
..KLSSSKKHhHHiiccccc
..KLSSKKHHHhHHHHiigg
.KLSSKKHHHHHhhHCHHHi
.KLSKKHhHHHHHHHCHHHH
.KKKKHhHHHHKHHHCHHHH
KLSSKHhHHHKKHHHcHHHH
KLSSKHhHHHHKHHHHHHHH
KSSsKHHhhHHKKhhhhhhh
KSssKKHHHHHhKHHHHHHH
.KssKKKHHHhKHHHHHHHH
.KsKCKKKKKKHHHHHHHHH
..KCCKHHHKHHHHHHHHHH
..KcCKKKKKKKKhhhhhhh
...KcKGGGGGGKKKhKhKh
...KKGGDGGGGGGKKKKKK
....KGDGGCCGCCgKHHHH
....KGGGCCCcCCCKHHHH
....KgGGCCcccCCKKKKK
....KKggCcccccCK....
.....KKKKKKKKKK.....
""".split()

HEAD_ROWS = 26          # rows that bob when the turtle breathes
EYES = (15, 20)         # rows replaced by the blink


def mirror(rows):
    n = max(map(len, rows))
    assert all(len(r) == n for r in rows), [(i, len(r)) for i, r in enumerate(rows) if len(r) != n]
    return [r + r[::-1] for r in rows]


def fix_light(rows):
    """Both eyes catch the light on the same side."""
    out = []
    for r in rows:
        if 'w' in r:
            j = r.rindex('w')
            r = r[:j] + 'E' + r[j+1:]
            r = r[:j-1] + 'w' + r[j:]
        out.append(r)
    return out


def sit():
    return fix_light(mirror(SIT))


CLOSED = ["GGGGGGGGGG", "GGGGGGGGGG", "GKGGGGKGGG", "GGKKKKGGGG", "DGGGGGGGGG"]


def closed_eyes(at=10, width=40):
    return mirror(['.' * at + r for r in CLOSED])


W, HT = 46, 41


def shell():
    """Turtle tucked into its shell, asleep."""
    g = [['.'] * W for _ in range(HT)]
    cx, cy = (W - 1) / 2, 20
    def e(x, y, rx, ry, oy): return ((x - cx) / rx) ** 2 + ((y - oy) / ry) ** 2
    for y in range(HT):
        for x in range(W):
            d = e(x, y, 22.9, 20.4, cy)
            if d > 1: continue
            o = e(x, y, 19, 15, 23)
            r = e(x, y, 16.2, 12.6, 23)
            if e(x, y, 21.8, 19.3, cy) > 1: c = 'K'
            elif r <= 1: c = 'i'
            elif e(x, y, 16.9, 13.3, 23) <= 1: c = 'K'
            elif o <= 1:
                a = math.degrees(math.atan2(y - 23, x - cx)) % 30
                c = 'c' if (y > 30 or a < 3.2) else 'C'
            elif e(x, y, 19.8, 15.8, 23) <= 1: c = 'K'
            else:
                c = 'L' if e(x + 1.6, y + 2, 21.8, 19.3, cy) > 1 and y < 16 else ('s' if y > 27 else 'S')
            g[y][x] = c
    # seams between the plates
    def seam(x0, y0, x1, y1):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for k in range(n + 1):
            x, y = round(x0 + (x1 - x0) * k / n), round(y0 + (y1 - y0) * k / n)
            for xx in (x, W - 1 - x):
                if g[y][xx] in 'SsL': g[y][xx] = 'x'
    seam(17, 0, 15, 4); seam(15, 4, 17, 9); seam(15, 4, 8, 8); seam(8, 8, 5, 6); seam(8, 8, 9, 14)
    seam(0, 20, 5, 22); seam(3, 30, 8, 30); seam(13, 36, 14, 40)
    # hood, cap and face, set inside the opening
    face = sit()[5:25]
    x0, y0 = 3, 12
    def inside(x, y): return e(x, y, 16.2, 12.6, 23) <= 1
    for j, r in enumerate(face):
        for k, c in enumerate(r):
            x, y = x0 + k, y0 + j
            if c != '.' and 6 <= k < 34 and y < HT and inside(x, y): g[y][x] = c
    for j, r in enumerate(closed_eyes()):
        for k, c in enumerate(r):
            if c != '.': g[y0 + 10 + j][x0 + k] = c
    paw = [".KKKKK.", "KGGGGGK", "KGCCGCC", "KgCCcCC"]
    for j, r in enumerate(paw):
        for k, c in enumerate(r):
            if c != '.':
                y = 31 + j
                for xx in (14 + k, W - 1 - 14 - k):
                    if e(xx, y, 19, 15, 23) <= 1: g[y][xx] = c
    return [''.join(r) for r in g]


SHELL_EYES = (3, 22)    # where the open-eye overlay goes on the shell


def open_eyes():
    return [('.' * 10 + r[10:-10] + '.' * 10) for r in sit()[15:20]]


def avatar():
    n, bg = 34, '#5fb3bd'
    rows = sit()[:33]
    out = [[bg] * n for _ in range(n)]
    for j, r in enumerate(rows):
        for k, c in enumerate(r):
            x, y = k - 3, j + 4
            if c != '.' and 0 <= x < n and y < n: out[y][x] = PAL[c]
    return out
