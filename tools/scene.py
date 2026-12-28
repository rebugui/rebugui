"""Draws the README banner (day and night) and the avatar. Run: python3 tools/scene.py  (needs numpy, pillow)"""
import os, random, sys
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import turtle as T

W, H, DESK = 240, 84, 58
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
rgb = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5))


class Layer:
    def __init__(s, glow=False):
        s.p = np.zeros((H, W, 3), int); s.m = np.zeros((H, W), bool); s.e = np.zeros((H, W), bool); s.glow = glow

    def r(s, x, y, w, h, c, glow=None):
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        if x1 > x0 and y1 > y0:
            s.p[y0:y1, x0:x1] = rgb(c); s.m[y0:y1, x0:x1] = True
            s.e[y0:y1, x0:x1] = s.glow if glow is None else glow
        return s

    def disc(s, cx, cy, rad, c, ry=None, glow=None):
        ry = ry or rad
        for y in range(H):
            for x in range(W):
                if ((x - cx) / rad) ** 2 + ((y - cy) / ry) ** 2 <= 1: s.r(x, y, 1, 1, c, glow)
        return s

    def art(s, x, y, rows, pal, glow=None):
        for j, row in enumerate(rows):
            for k, c in enumerate(row):
                if c in pal: s.r(x + k, y + j, 1, 1, pal[c], glow)
        return s

    def shade(s, x, y, w, h, f=.8):
        for yy in range(y, min(y + h, H)):
            for xx in range(max(x, 0), min(x + w, W)):
                if s.m[yy, xx]: s.p[yy, xx] = (s.p[yy, xx] * np.array([f, f * .97, f * .97])).astype(int)
        return s


BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16


def night_light():
    """Light level per pixel, dithered into a few flat steps."""
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W]
    out = np.ones((H, W, 3)) * np.array([.36, .36, .62])
    pools = [((219, 55), (44, 27), np.array([.80, .48, .06])),       # lamp
             ((219, 68), (32, 12), np.array([.42, .20, .0])),
             ((183, 50), (27, 20), np.array([.02, .36, .36])),       # aquarium
             ((130, 63), (46, 15), np.array([.14, .22, .34])),       # monitor on the desk
             ((36, 66), (40, 14), np.array([.10, .12, .20]))]        # moon on the desk
    for (cx, cy), (rx, ry), col in pools:
        v = np.clip(1 - np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2), 0, 1)
        out += (np.floor(v * 5 + d) / 5)[..., None] * col
    return out


LIGHT = night_light()
MOONLIT = np.array([.36, .34, .22])       # keeps the sleeping turtle readable


def paths(l, night, boost=0):
    p = l.p.astype(float)
    if night:
        lit = np.clip(p * (LIGHT + boost), 0, 255)
        p = np.where(l.e[..., None], p, lit)
        q = np.clip(np.round(p / 6) * 6, 0, 255).astype(int)
        p = np.where(l.e[..., None], p.astype(int), q)
    p = p.astype(int)
    key = np.where(l.m, (p[..., 0] << 16) + (p[..., 1] << 8) + p[..., 2], -1)
    groups, done = {}, ~l.m
    done = done.copy()
    for y in range(H):
        for x in range(W):
            if done[y, x]: continue
            k = key[y, x]; w = 1
            while x + w < W and not done[y, x + w] and key[y, x + w] == k: w += 1
            h = 1
            while y + h < H and (key[y + h, x:x + w] == k).all() and not done[y + h, x:x + w].any(): h += 1
            done[y:y + h, x:x + w] = True
            groups.setdefault(k, []).append(f'M{x} {y}h{w}v{h}h-{w}z')
    return ''.join(f'<path fill="#{k:06x}" d="{"".join(v)}"/>' for k, v in groups.items())


FONT = {'0': ['###', '#.#', '#.#', '#.#', '###'], '1': ['.#.', '##.', '.#.', '.#.', '###'], '2': ['###', '..#', '###', '#..', '###'],
        '3': ['###', '..#', '###', '..#', '###'], '4': ['#.#', '#.#', '###', '..#', '..#'], '5': ['###', '#..', '###', '..#', '###'],
        '7': ['###', '..#', '..#', '..#', '..#'], ':': ['.', '#', '.', '#', '.'], 'z': ['####', '..#.', '.#..', '####'], 'Z': ['#####', '...#.', '..#..', '.#...', '#####']}


def text(l, x, y, t, c, glow=True):
    for ch in t:
        l.art(x, y, FONT[ch], {'#': c}, glow); x += len(FONT[ch][0]) + 1


def window(l, night):
    X, Y, w, h = 8, 4, 86, 47
    l.r(X - 3, Y - 3, w + 6, h + 6, '#fdf3df').r(X - 3, Y + h + 1, w + 6, 2, '#d9c3a0')
    if night:
        for y, hh, c in [(0, 9, '#12173f'), (9, 8, '#1a2152'), (17, 7, '#252d67'), (24, 5, '#36397a')]: l.r(X, Y + y, w, hh, c, True)
        l.disc(23, 14, 5.6, '#fff0c4', glow=True).r(20, 11, 2, 2, '#ecd9a0', True).r(24, 15, 3, 2, '#ecd9a0', True).r(25, 10, 1, 1, '#ecd9a0', True)
        sea = ['#1c2f66', '#18285a', '#14214c']
    else:
        for y, hh, c in [(0, 9, '#6fc3ea'), (9, 8, '#8dd1ee'), (17, 7, '#aee0f0'), (24, 5, '#d2eff0')]: l.r(X, Y + y, w, hh, c, True)
        l.disc(24, 13, 5.4, '#fff2bd', glow=True)
        sea = ['#4fb8cf', '#3fa6c4', '#3496b8']
    hy = Y + 27
    l.r(X, hy, w, 6, sea[0], True).r(X, hy + 6, w, 5, sea[1], True).r(X, hy + 11, w, 9, sea[2], True)
    # far islet with a palm
    isl, trunk, leaf = ('#2b3a5c', '#26304e', '#22405a') if night else ('#8fb878', '#8a6844', '#3f8f63')
    l.r(38, hy - 1, 17, 1, isl, True).r(41, hy - 2, 11, 1, isl, True).r(44, hy - 3, 5, 1, isl, True)
    for i, (x, y) in enumerate([(46, -4), (46, -5), (47, -6), (47, -7), (47, -8), (48, -9)]): l.r(x, hy + y, 1, 1, trunk, True)
    for x, y, ww in [(44, -11, 4), (49, -11, 4), (43, -10, 3), (47, -10, 3), (51, -10, 3), (43, -9, 1), (53, -9, 1), (46, -12, 5)]: l.r(x, hy + y, ww, 1, leaf, True)
    # beach
    s1, s2, foam = ('#4d466e', '#403a62', '#6f79b4') if night else ('#f6dca0', '#e8c585', '#eefaf6')
    for x in range(X, X + w):
        t = Y + 41 + (1 if (x // 7) % 3 == 1 else 0) - (1 if x > 62 else 0)
        l.r(x, t - 1, 1, 1, foam, True).r(x, t, 1, Y + h - t, s1, True)
    for x, y in [(13, 48), (22, 49), (33, 47), (45, 49), (90, 47), (52, 47)]: l.r(x, y, 2, 1, s2, True)
    if not night: l.art(28, 46, ['.#.', '###'], {'#': '#f0806a'}, True)
    # window bars
    l.r(56, Y, 3, h, '#fdf3df').r(58, Y, 1, h, '#d9c3a0')
    # curtains
    for x0, ww in [(0, 11), (89, 11)]:
        for x in range(x0, x0 + ww): l.r(x, 0, 1, DESK - 3, ['#e98f6e', '#df7f60', '#f0a283', '#d8735a'][x % 4])
        l.r(x0, 0, ww, 2, '#b85a48').r(x0, DESK - 4, ww, 1, '#c7664f')


def monitor(l):
    x, y = 112, 14
    l.r(x + 23, y + 38, 10, 6, '#cfc3ac').r(x + 23, y + 38, 3, 6, '#b5a88f')
    l.r(x + 13, y + 43, 30, 3, '#e6dcc6').r(x + 13, y + 45, 30, 1, '#b5a88f')
    l.r(x, y, 56, 39, '#efe6d2').r(x, y + 37, 56, 2, '#c4b69c').r(x + 55, y, 1, 39, '#c4b69c')
    l.r(x + 3, y + 3, 50, 31, '#1d2b2a', True)
    l.r(x + 3, y + 3, 50, 4, '#2b3f3b', True)
    for i, c in enumerate(['#f0806a', '#f3c961', '#8fcf7a']): l.r(x + 5 + i * 3, y + 4, 2, 2, c, True)
    l.r(x + 18, y + 5, 14, 1, '#6f8f83', True)
    l.r(x + 48, y + 35, 2, 1, '#6fdc8c', True).r(x + 5, y + 35, 8, 1, '#c4b69c')


CODE = [[(0, 5, 'p'), (6, 9, 'b')], [(0, 4, 'p'), (5, 8, 'y'), (14, 5, 't')], [(3, 7, 'b'), (11, 11, 'g')],
        [(3, 3, 'p'), (7, 10, 'y')], [(6, 9, 'b'), (16, 7, 'y'), (24, 6, 'o')],
        [(6, 5, 'p'), (12, 12, 'g')], [(3, 8, 't')], [(0, 6, 'y'), (7, 9, 'b')], [(0, 3, 'p'), (4, 10, 'g')]]
CC = dict(p='#f29bc0', b='#8fc7f2', y='#f6d27a', t='#b9cfc2', g='#97dc92', o='#f5a06c')


def shelf(l):
    y = 26
    l.r(178, y, 62, 2, '#c08552').r(178, y + 2, 62, 1, '#96602f').r(184, y + 3, 2, 3, '#96602f').r(232, y + 3, 2, 3, '#96602f')
    for x, w, h, c, b in [(181, 4, 14, '#cf5b4c', '#f0a283'), (185, 3, 12, '#3f7fa8', '#9fd0e6'), (188, 4, 15, '#e3b14b', '#8a5a22'), (192, 3, 13, '#5a7638', '#b5c86e')]:
        l.r(x, y - h, w, h, c).r(x + w - 1, y - h, 1, h, c).r(x, y - h + 2, w, 1, b).shade(x + w - 1, y - h, 1, h, .8)
    # captured flag on a stand
    l.r(199, y - 1, 7, 1, '#7a5230').r(202, y - 17, 1, 16, '#8a6844')
    l.r(203, y - 16, 10, 7, '#ea6a55').r(203, y - 10, 10, 1, '#c64f40').r(212, y - 16, 1, 7, '#c64f40')
    l.art(205, y - 15, ['.####.', '#.##.#', '######'], {'#': '#fff2d6'})
    # potted plant
    l.r(218, y - 6, 9, 2, '#e08a62').r(219, y - 4, 7, 4, '#c96f4b')
    for x, yy in [(222, -8), (222, -9), (221, -10), (220, -11), (219, -11), (223, -10), (224, -11), (225, -11), (222, -12), (222, -13), (218, -9), (219, -8), (220, -7), (226, -9), (225, -8), (224, -7), (221, -14), (223, -14), (217, -10), (227, -10)]:
        l.r(x, y + yy, 1, 1, '#4f9a5a' if (x + yy) % 2 else '#76bb68')
    l.r(222, y - 8, 1, 2, '#3b7d4b')


def aquarium(l):
    x, y, w, h = 172, 40, 28, 21
    l.r(x, y, w, h, '#2f3a42').r(x + 1, y + 1, w - 2, h - 2, '#bfeef0', True)
    l.r(x + 1, y + 4, w - 2, h - 5, '#62c9d6', True).r(x + 1, y + 10, w - 2, h - 11, '#48b2c6', True)
    l.r(x + 1, y + 4, w - 2, 1, '#e4fbf8', True)
    l.r(x + 1, y + h - 4, w - 2, 3, '#f2d79c', True)
    for a, b in [(3, 18), (9, 19), (15, 17), (22, 18)]: l.r(x + a, y + b, 2, 1, '#d9b06c', True)
    for px, n in [(4, 8), (6, 5), (23, 9)]:
        for i in range(n): l.r(x + px + (i // 2) % 2, y + h - 5 - i, 1, 1, '#3f9a5c', True)
    l.r(x + 17, y + h - 6, 5, 2, '#8b8fa8', True).r(x + 18, y + h - 7, 3, 1, '#a3a7bd', True)
    l.r(x - 1, y - 2, w + 2, 2, '#46545e').r(x - 1, y + h, w + 2, 2, '#46545e').r(x + 8, y - 1, 12, 1, '#dffcf4', True)


FISH = ['#..##..', '##ooow.', '.ooooKo', '##ooow.', '#..##..']


def lamp(l, night):
    for i, (x, y) in enumerate([(228, 39), (229, 40), (230, 41), (231, 42), (232, 43), (233, 44), (233, 45), (232, 46), (231, 48), (230, 50), (229, 52), (228, 54), (227, 56), (226, 58)]):
        l.r(x, y, 2, 2, '#4f6d8a')
    l.r(232, 43, 3, 3, '#7da0bd').r(219, 60, 14, 2, '#4f6d8a').r(219, 60, 14, 1, '#7da0bd')
    for i, (a, ww) in enumerate([(224, 6), (221, 9), (218, 12), (216, 13), (214, 14)]): l.r(a, 36 + i, ww, 1, '#7da0bd' if i < 2 else '#658aa8')
    l.r(215, 41, 12, 1, '#fff0b0' if night else '#fdf3df', True)


def desk(l, night):
    rnd = random.Random(7)
    l.r(0, DESK, W, H - DESK, '#d8a56c').r(0, DESK, W, 1, '#b9814c').r(0, H - 4, W, 1, '#f0c48c').r(0, H - 3, W, 3, '#a96d3f')
    for _ in range(30):
        l.r(rnd.randrange(0, W), rnd.randrange(DESK + 3, H - 5), rnd.randrange(5, 17), 1, '#cb965d')
    if not night:                                   # sun through the window
        for y in range(DESK + 1, H - 4):
            o = int((y - DESK) * .9)
            for a, b in [(14 + o, 57 + o), (61 + o, 92 + o)]:
                for x in range(a, b):
                    l.p[y, x] = np.minimum(l.p[y, x] * 1.12 + 6, 255).astype(int)


def props(l):
    # mug with a leaf-green shell mark
    l.shade(7, 69, 14, 2).r(6, 59, 10, 11, '#fbf4e6').r(14, 59, 2, 11, '#d9cdb8').r(6, 59, 10, 1, '#7a5230').r(16, 61, 3, 1, '#e8dcc6').r(18, 62, 1, 4, '#d9cdb8').r(16, 66, 3, 1, '#d9cdb8')
    l.art(8, 63, ['.###.', '#.#.#', '#####'], {'#': '#5a7638'})
    # keyboard and mouse
    l.shade(112, 73, 50, 2).r(114, 65, 45, 8, '#efe6d2').r(114, 72, 45, 1, '#c4b69c')
    for j in range(3):
        for i in range(14): l.r(116 + i * 3, 66 + j * 2, 2, 1, '#ea6a55' if (i, j) in ((0, 0), (13, 1)) else '#a8a08e')
    l.r(125, 70, 18, 1, '#a8a08e')
    l.shade(164, 72, 9, 2).r(164, 66, 7, 7, '#efe6d2').r(167, 66, 1, 3, '#a8a08e').r(164, 72, 7, 1, '#c4b69c')
    # notebook with a tiny bug sketch
    l.shade(180, 77, 33, 2).r(180, 67, 15, 10, '#fffaf0').r(196, 67, 15, 10, '#fffaf0').r(195, 67, 1, 10, '#d9cdb8').r(180, 77, 31, 1, '#d9cdb8')
    for i, w in enumerate([11, 9, 11, 6]): l.r(182, 69 + i * 2, w, 1, '#a9b3c4')
    l.art(200, 69, ['#.#.#', '.###.', '#####', '.###.', '#.#.#'], {'#': '#cf5b4c'})
    for i in range(10): l.r(206 + i, 78 - i // 2, 2, 1, '#e3b14b' if i else '#34363d')


def wall(l, night):
    l.r(0, 0, W, DESK, '#f3e3c3')
    for x in range(108, W, 12): l.r(x, 0, 1, DESK, '#ead6b1')
    l.r(0, DESK - 2, W, 2, '#dcc398')
    # sticky notes and clock
    l.r(103, 3, 8, 8, '#f7d572').r(105, 5, 4, 1, '#b8923a').r(105, 7, 3, 1, '#b8923a').r(106, 2, 2, 2, '#cf5b4c')
    l.r(144, 2, 24, 10, '#2f3a42').r(145, 3, 22, 8, '#1b2226', True)
    text(l, 147, 5, '02:37' if night else '14:05', '#ff8f6b')
    l.r(116, 2, 17, 10, '#8a6844').r(117, 3, 15, 8, '#bfe3dc').r(117, 8, 15, 3, '#4fa6b8').art(121, 5, ['..###..', '.#####.', '#######', '.#...#.'], {'#': '#5a7638'}).r(128, 6, 2, 2, '#9aa84f')


BUG = ['#.....#', '.#rrr#.', '#rrKrr#', '.rwKrr.', '#rrKrr#', '.#KKK#.', '#.....#']
BUGP = {'#': '#f3c0b0', 'r': '#ff6f5b', 'K': '#5a1f26', 'w': '#ffd9cf'}


def build(night):
    g = []
    add = lambda cls, l, boost=0: g.append(f'<g class="{cls}">{paths(l, night, boost)}</g>' if cls else paths(l, night, boost))
    b = Layer(); wall(b, night); window(b, night); desk(b, night); shelf(b); monitor(b)
    b.shade(121, 60, 38, 2); b.shade(174, 63, 30, 2); b.shade(217, 62, 18, 2)
    aquarium(b); lamp(b, night); props(b)
    if night: b.shade(34, 74, 52, 3, .6)
    else: b.shade(38, 75, 46, 3, .72)
    add('', b)

    # out at sea
    for i, pts in enumerate([[(14, 35), (30, 39), (66, 34), (80, 38)], [(20, 33), (42, 36), (72, 40), (62, 37)]]):
        l = Layer(True)
        for x, y in pts: l.r(x, y, 4, 1, '#8ea4e6' if night else '#d8f5f4')
        add(f'wv wv{i}', l)
    if night:
        for i, pts in enumerate([[(34, 7), (70, 9), (50, 18)], [(42, 12), (80, 6), (15, 24)], [(64, 15), (30, 19), (76, 17)]]):
            l = Layer(True)
            for x, y in pts: l.r(x, y, 1, 1, '#fff7dc')
            add(f'tw tw{i}', l)
        l = Layer(True)
        for y, w in [(32, 8), (34, 5), (36, 7), (38, 3), (40, 5)]: l.r(23 - w // 2, y, w, 1, '#f5e3b4')
        add('gl', l)
    else:
        l = Layer(True).r(66, 9, 11, 2, '#ffffff').r(69, 7, 6, 2, '#ffffff').r(64, 11, 16, 1, '#e4f4f8'); add('cl', l)
        l = Layer(True).r(70, 30, 8, 2, '#cf5b4c').r(71, 32, 6, 1, '#a94438').r(74, 22, 1, 8, '#8a6844').art(70, 25, ['...#', '..##', '.###', '####'], {'#': '#fffaf0'})
        add('bo', l)

    # code types itself in
    for i, ln in enumerate(CODE):
        l = Layer(True).r(117, 23 + i * 2, 2, 1, '#4d6a61')
        for x, w, c in ln: l.r(121 + x, 23 + i * 2, w, 1, CC[c])
        add(f'c{i}', l)
    l = Layer(True).r(115, 31, 50, 1, '#6e2a33').r(127, 31, 9, 1, CC['b']).r(137, 31, 7, 1, CC['y']).r(145, 31, 6, 1, CC['o']).r(117, 31, 2, 1, '#ff6f5b'); add('hit', l)
    l = Layer(True).r(136, 39, 2, 1, '#e9fff2'); g.append(f'<g class="late"><g class="cur">{paths(l, night)}</g></g>')
    # the bug, two leg poses, strolling along the bottom of the editor
    alt = [r.replace('#', '.') if k in (0, 6) else ('.' + r[1:-1] + '.' if k in (2, 4) else '#' + r[1:-1] + '#') for k, r in enumerate(BUG)]
    a = Layer(True).art(152, 41, BUG, BUGP); c = Layer(True).art(152, 41, alt, BUGP)
    g.append(f'<g class="late"><g class="walk"><g class="la">{paths(a, night)}</g><g class="lb">{paths(c, night)}</g></g></g>')

    # aquarium life
    for i, (x, y, col, dk) in enumerate([(179, 46, '#ff9a4d', '#e0702f'), (187, 51, '#f7d572', '#dba33d')]):
        l = Layer(True).art(x, y, FISH, {'#': dk, 'o': col, 'w': col, 'K': '#17181c'})
        add(f'fi fi{i}', l)
    for i, x in enumerate((190, 181)): add(f'bu bu{i}', Layer(True).r(x, 54, 1, 1, '#effffc').r(x + 1, 51, 1, 1, '#effffc'))
    # steam
    for i, x in enumerate((9, 13)):
        l = Layer()
        for k in range(8): l.r(x + (1 if k // 2 % 2 else 0), 50 + k, 1, 1, '#fffaf0')
        add(f'st st{i}', l)

    P = T.PAL
    if night:
        x, y = 37, 36
        add('', Layer().art(x, y, T.shell(), P), MOONLIT)
        ox, oy = T.SHELL_EYES
        add('pk', Layer().art(x + ox, y + oy, T.open_eyes(), P), MOONLIT)
        for i, (zx, zy, f) in enumerate([(76, 34, 'z'), (82, 26, 'Z')]):
            l = Layer(True); text(l, zx, zy, f, '#d5dcff'); add(f'z z{i}', l)
    else:
        x, y = 41, 32
        rows = T.sit(); n = T.HEAD_ROWS
        add('', Layer().art(x, y + n - 2, rows[n - 2:], P))
        head = paths(Layer().art(x, y, [r if j < 23 else '.' * 7 + r[7:-7] + '.' * 7 for j, r in enumerate(rows[:n])], P), night)
        eyes = paths(Layer().art(x, y + T.EYES[0], T.closed_eyes(), P), night)
        g.append(f'<g class="br">{head}<g class="bl">{eyes}</g></g>')
        # a sea breeze visitor on the cap
        fly = [['##.##', '#####', '.#.#.'], ['.#.#.', '.###.', '.#.#.']]
        fr = [paths(Layer(True).art(80, 28, f, {'#': '#ffd35c'}), night) for f in fly]
        g.append(f'<g class="bf"><g class="fa">{fr[0]}</g><g class="fb">{fr[1]}</g></g>')

    n = len(CODE); css = ''.join(f'.c{i}{{animation:on 1ms linear {.3 + i * .22:.2f}s both}}' for i in range(n))
    t = .3 + n * .22
    css += f'''.hit{{animation:on 1ms linear {t+.4:.2f}s both}}.late{{animation:on 1ms linear {t+.4:.2f}s both}}
.la,.fa{{animation:a .5s steps(1) infinite}}.lb,.fb{{animation:b .5s steps(1) infinite}}
.fa,.fb{{animation-duration:.36s}}
.walk{{animation:walk 14s steps(56) infinite}}
.cur{{animation:a 1.1s steps(1) infinite}}
.br{{animation:br 3.6s steps(1) infinite}}.bl{{animation:bl 5.4s steps(1) infinite}}.pk{{animation:pk 9s steps(1) infinite}}
.fi0{{animation:f0 11s steps(22) infinite alternate}}.fi1{{animation:f1 9s steps(16) infinite alternate}}
.bu{{animation:bu 4s steps(8) infinite}}.bu1{{animation-delay:-2.3s}}
.st{{animation:st 3.4s steps(6) infinite}}.st1{{animation-delay:-1.7s}}
.z{{animation:z 4.8s steps(1) infinite}}.z1{{animation-delay:-3.8s}}
.wv{{animation:wv 5s steps(3) infinite alternate}}.wv1{{animation-duration:7s;animation-delay:-3s}}.gl{{animation:gl 4s steps(2) infinite alternate}}
.tw{{animation:a 5s steps(1) infinite}}.tw1{{animation-duration:7s;animation-delay:-2s}}.tw2{{animation-duration:6s;animation-delay:-4s}}
.cl{{animation:cl 50s steps(20) infinite alternate}}.bo{{animation:bo 40s steps(16) infinite alternate}}
.bf{{animation:bf 16s steps(1) infinite}}'''
    kf = '''@keyframes on{from{opacity:0}to{opacity:1}}@keyframes a{0%{opacity:1}50%,100%{opacity:0}}@keyframes b{0%{opacity:0}50%,100%{opacity:1}}
@keyframes walk{0%{transform:translateX(0)}50%{transform:translateX(-26px)}100%{transform:translateX(0)}}
@keyframes br{0%{transform:none}50%,100%{transform:translateY(1px)}}@keyframes bl{0%{opacity:0}94%{opacity:1}97%,100%{opacity:0}}@keyframes pk{0%{opacity:0}62%{opacity:1}72%{opacity:0}74%{opacity:1}82%,100%{opacity:0}}
@keyframes f0{from{transform:translateX(-5px)}to{transform:translateX(12px)}}@keyframes f1{from{transform:translateX(4px)}to{transform:translateX(-12px)}}
@keyframes bu{from{opacity:1;transform:none}to{opacity:.3;transform:translateY(-8px)}}
@keyframes st{0%{opacity:0;transform:translateY(2px)}40%{opacity:.8}100%{opacity:0;transform:translateY(-4px)}}@keyframes z{0%{opacity:0}20%{opacity:1}80%,100%{opacity:0}}
@keyframes wv{from{transform:translateX(-2px)}to{transform:translateX(2px)}}@keyframes gl{from{transform:translateX(-1px)}to{transform:translateX(1px)}}
@keyframes cl{from{transform:translateX(6px)}to{transform:translateX(-16px)}}@keyframes bo{from{transform:translateX(10px)}to{transform:translateX(-10px)}}
@keyframes bf{'''
    way = [(24, 2), (20, -1), (16, 1), (12, -3), (8, -2), (4, -6), (1, -4), (-2, -7), (-6, -5), (-10, -8), (-13, -6), (-10, -9), (-5, -7), (0, -9), (6, -6), (11, -8), (15, -4), (19, -5), (22, -1), (24, 0)]
    kf += ''.join(f'{i * 100 / len(way):.0f}%{{transform:translate({a}px,{b}px)}}' for i, (a, b) in enumerate(way)) + f'100%{{transform:translate(24px,2px)}}}}'
    label = ('Pixel art of a desk by the sea at night. A turtle naps inside its shell while a bug walks across the monitor.' if night else
             'Pixel art of a desk by the sea in the daytime. A turtle in a black hoodie and cap sits beside a monitor with a bug on it.')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" shape-rendering="crispEdges" role="img" aria-label="{label}">'
           f'<style>.lb,.fb,.bl,.pk{{opacity:0}}@media (prefers-reduced-motion:no-preference){{{css}}}{kf}</style>'
           f'<clipPath id="r"><rect width="{W}" height="{H}" rx="2.4"/></clipPath><g clip-path="url(#r)">{"".join(g)}</g></svg>')
    return svg.replace('\n', '')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, night in (('day', False), ('night', True)):
        with open(f'{OUT}/banner-{name}.svg', 'w') as f: f.write(build(night))
    av = T.avatar(); im = Image.new('RGB', (len(av[0]), len(av)))
    for y, r in enumerate(av):
        for x, c in enumerate(r): im.putpixel((x, y), rgb(c))
    im.resize((im.width * 20, im.height * 20), 0).save(f'{OUT}/avatar.png', optimize=True)
