#!/usr/bin/env python3
"""Redraw road signs as SVG (static/img/signs/*.svg).

Shapes and simple symbols are drawn here. Detailed figures are traced from the original
pictures in ../work/signs-original/, so the symbol stays the same.
Checked against Schedule 'A' of Regulation 208/2011 (Federal Negarit Gazeta No. 89, pages 6152-6166). Needs numpy, Pillow, fontTools.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT.parent / 'work' / 'signs-original'
OUT = ROOT / 'static' / 'img' / 'signs'
RED, BLUE, BLACK, YELLOW = '#e0222b', '#0a74c2', '#16181b', '#ffd60a'
MIRROR = 'transform="matrix(-1 0 0 1 240 0)"'

# ── helpers ──────────────────────────────────────────────────────────────────
def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def poly(pts, fill=BLACK, extra=''): return f'<polygon points="{" ".join(f(x) + "," + f(y) for x, y in pts)}" fill="{fill}" {extra}/>'
def path(d, fill=BLACK, extra=''): return f'<path d="{d}" fill="{fill}" {extra}/>'
def line(d, w, color=BLACK, extra=''): return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" {extra}/>'
def flip(s): return f'<g {MIRROR}>{s}</g>'

def arrow(x0, y0, x1, y1, w, head, length, color=BLACK):
    """Straight arrow from (x0, y0) to its tip (x1, y1)."""
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    bx, by = x1 - ux * length, y1 - uy * length; h = w / 2
    return poly([(x0 + nx * h, y0 + ny * h), (bx + nx * h, by + ny * h), (bx + nx * head, by + ny * head), (x1, y1),
                 (bx - nx * head, by - ny * head), (bx - nx * h, by - ny * h), (x0 - nx * h, y0 - ny * h)], color)

_fonts = {}
def text(s, x, y, size, font='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', color=BLACK, extra=''):
    """Centered text turned into a path, so no font is needed to show it."""
    ft = _fonts.setdefault(font, TTFont(font)); gs, cmap = ft.getGlyphSet(), ft.getBestCmap(); k = size / ft['head'].unitsPerEm
    names = [cmap[ord(c)] for c in s]; pen = SVGPathPen(gs, ntos=f); cx = x - sum(gs[n].width for n in names) * k / 2
    for n in names: gs[n].draw(TransformPen(pen, (k, 0, 0, -k, cx, y))); cx += gs[n].width * k
    return path(pen.getCommands(), color, extra)

def trace(name, mask, box, frame, keep=None, lines=True, sigma=.55, eps=.35, up=8):
    """Trace the pixels picked by `mask` into a smooth path. The sign's own frame in the picture is
    mapped on to `box`, which also undoes any squashing."""
    im = Image.open(SRC / f'{name}.webp').convert('RGB'); a = np.asarray(im).astype(float) / 255
    fy, fx = np.where(frame(a)); X0, X1, Y0, Y1 = fx.min(), fx.max() + 1, fy.min(), fy.max() + 1
    m = mask(a)
    if keep: m = m * keep_box(m.shape, keep, X0, X1, Y0, Y1, box)
    h, w = m.shape
    g = Image.fromarray((m * 255).astype('uint8')).resize((w * up, h * up), Image.BICUBIC).filter(ImageFilter.GaussianBlur(sigma * up))
    v = np.pad(np.asarray(g).astype(float) / 255, 1)
    sx, sy = (box[2] - box[0]) / (X1 - X0), (box[3] - box[1]) / (Y1 - Y0)
    d = ''
    for loop in contours(v, .5):
        pts = [(((x - .5) / up - X0) * sx + box[0], ((y - .5) / up - Y0) * sy + box[1]) for x, y in loop]
        area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) / 2
        if area < 9 or not all(inside(p, box) for p in pts): continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if not lines and max(ys) - min(ys) < 10 and max(xs) - min(xs) > 15: continue    # ground lines are redrawn straight
        pts = simplify(pts, eps); n = len(pts)
        if n < 3: continue
        mid = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
        d += f'M{f(mid[-1][0])} {f(mid[-1][1])}' + ''.join(f'Q{f(pts[i][0])} {f(pts[i][1])} {f(mid[i][0])} {f(mid[i][1])}' for i in range(n)) + 'Z'
    return d

def inside(p, box):
    """Skip anything outside the sign, such as the black corners of some pictures."""
    if box == CIRC: return math.dist(p, (120, 120)) < 100
    if box == TRI: return p[1] < 192 and abs(p[0] - 120) < (p[1] - 26) * .62
    return True

def keep_box(shape, keep, X0, X1, Y0, Y1, box):
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    x = (xx + .5 - X0) * (box[2] - box[0]) / (X1 - X0) + box[0]; y = (yy + .5 - Y0) * (box[3] - box[1]) / (Y1 - Y0) + box[1]
    return (x > keep[0]) & (y > keep[1]) & (x < keep[2]) & (y < keep[3])

def contours(v, t):
    """Marching squares: closed outlines where v crosses t."""
    b = v > t; nxt = {}
    c = b[:-1, :-1] * 8 + b[:-1, 1:] * 4 + b[1:, 1:] * 2 + b[1:, :-1] * 1
    table = {1: 'LB', 2: 'BR', 3: 'LR', 4: 'RT', 5: 'LTRB', 6: 'BT', 7: 'LT', 8: 'TL', 9: 'TB', 10: 'TRBL', 11: 'TR', 12: 'RL', 13: 'RB', 14: 'BL'}
    for y, x in zip(*np.where((c > 0) & (c < 15))):
        y, x = int(y), int(x); s = table[int(c[y, x])]
        key = {'T': ('h', y, x), 'B': ('h', y + 1, x), 'L': ('v', y, x), 'R': ('v', y, x + 1)}
        for i in range(0, len(s), 2): nxt[key[s[i]]] = key[s[i + 1]]
    def pt(k):
        o, y, x = k
        if o == 'h': p, q = v[y, x], v[y, x + 1]; return x + (t - p) / (q - p), y
        p, q = v[y, x], v[y + 1, x]; return x, y + (t - p) / (q - p)
    out = []
    while nxt:
        s = next(iter(nxt)); k = s; loop = []
        while k in nxt: loop.append(pt(k)); k = nxt.pop(k)
        out.append(loop)
    return out

def simplify(pts, eps):
    def rdp(a):
        keep = [0, len(a) - 1]; st = [(0, len(a) - 1)]
        while st:
            i, j = st.pop()
            if j - i < 2: continue
            (x0, y0), (x1, y1) = a[i], a[j]; L = math.hypot(x1 - x0, y1 - y0) or 1e-9
            q = [abs((x1 - x0) * (y0 - p[1]) - (x0 - p[0]) * (y1 - y0)) / L for p in a[i + 1:j]]
            k = max(range(len(q)), key=q.__getitem__)
            if q[k] > eps: k += i + 1; keep.append(k); st += [(i, k), (k, j)]
        return [a[i] for i in sorted(set(keep))]
    far = max(range(len(pts)), key=lambda i: math.dist(pts[0], pts[i]))
    r = rdp(pts[:far + 1])[:-1] + rdp(pts[far:] + pts[:1])[:-1]
    out = []                                   # extra points on long edges keep straight lines straight
    for p, q in zip(r, r[1:] + r[:1]):
        out.append(p)
        if math.dist(p, q) > 5:
            k = 1.6 / math.dist(p, q); out += [(p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k), (q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k)]
    return out

dark = lambda a: np.clip((.62 - a.max(2)) / .35, 0, 1)
red = lambda a: (a[..., 0] > .6) & (a[..., 1] < .4) & (a[..., 2] < .45)
yellow = lambda a: ((a[..., 0] > .7) & (a[..., 1] > .65) & (a[..., 2] < .5)).astype(float)

# ── frames ───────────────────────────────────────────────────────────────────
TRI, CIRC = (4, 6, 236, 208), (3, 3, 237, 237)
signs = {}
def put(name, w, h, body):
    signs[name] = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'
def warn(n, body):
    put(f'warning-{n:02d}', 240, 212, f'<path d="M120 15 227 199H13Z" fill="#fff" stroke="{RED}" stroke-width="18" stroke-linejoin="round"/>' + body)
def ban(n, body, slash=''):
    bar = {'/': line('M46 194 194 46', 20, RED), '\\': line('M46 46 194 194', 20, RED), '': ''}[slash]
    put(f'prohibitory-{n:02d}', 240, 240, f'<circle cx="120" cy="120" r="105" fill="#fff"/>{body}{bar}<circle cx="120" cy="120" r="105" fill="none" stroke="{RED}" stroke-width="24"/>')
def must(n, body):
    put(f'mandatory-{n:02d}', 240, 240, f'<circle cx="120" cy="120" r="117" fill="{BLUE}"/><circle cx="120" cy="120" r="112" fill="none" stroke="#fff" stroke-width="2.5"/>' + body)
def info(name, body, w=160, h=240, panel=(26, 58, 108, 108)):
    x = f'<rect x="{panel[0]}" y="{panel[1]}" width="{panel[2]}" height="{panel[3]}" rx="4" fill="#fff"/>' if panel else ''
    put(name, w, h, f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="12" fill="{BLUE}"/><rect x="7" y="7" width="{w - 14}" height="{h - 14}" rx="8" fill="none" stroke="#fff" stroke-width="2.5"/>{x}{body}')
def wtrace(n, **k): return path(trace(f'warning-{n:02d}', dark, TRI, red, **k), extra='fill-rule="evenodd"')
def btrace(n, **k): return path(trace(f'prohibitory-{n:02d}', dark, CIRC, red, **k), extra='fill-rule="evenodd"')

# ── warning ──────────────────────────────────────────────────────────────────
half = poly([(92, 98), (106, 98), (112, 110), (112, 162), (106, 174), (92, 174), (97, 162), (97, 110)])
warn(1, half + flip(half))
warn(3, poly([(120, 78), (137, 92), (137, 118), (164, 118), (164, 133), (137, 133), (137, 174), (120, 158), (103, 174), (103, 133), (76, 133), (76, 118), (103, 118), (103, 92)]))
side = poly([(127, 84), (144, 98), (144, 174), (110, 174), (110, 140), (72, 140), (72, 124), (110, 124), (110, 98)])
warn(4, side); warn(5, flip(side))
warn(6, path('M88 100H152V115H127V176H113V115H88Z'))
warn(7, path('M56 162V149H68C84 134 94 134 108 149H128C142 134 152 134 168 149H184V162Z'))
bend = line('M148 177V152C148 123 136 105 118 94', 24) + poly([(125.8, 84.7), (113.2, 105.1), (105, 86)])
warn(8, bend); warn(9, flip(bend))
zig = poly([(146, 179), (126, 179), (126, 146), (94, 146), (94, 108), (82, 108), (104, 78), (126, 108), (114, 108), (114, 126), (146, 126)])
zig = f'<g transform="translate(6 4)">{zig}</g>'
warn(10, zig); warn(11, flip(zig))
step = [(128, 92), (144, 92), (144, 113), (157, 133), (157, 176), (141, 176), (141, 138), (128, 118)]
narrow = poly([(84, 92), (100, 92), (100, 176), (84, 176)]) + poly(step)
narrow = f'<g transform="translate(12 18) scale(.9)">{narrow}</g>'
warn(12, narrow); warn(13, flip(narrow))
s2 = poly([(x + 3, y) for x, y in step]); warn(29, s2 + flip(s2))
warn(14, ''.join(poly([(x, 178), (x, 130), (x + 4.5, 121), (x + 9, 130), (x + 9, 178)]) for x in (78, 93, 108, 123, 138, 153)) + path('M71 136H169V143H71ZM71 160H169V167H71Z'))
warn(15, wtrace(15))
warn(16, poly([(192, 178), (80, 131), (52, 178)]) + text('10%', 130, 130, 33, extra='transform="rotate(23 130 130)"'))
def post(x, w, tl, tr, ys):
    s = poly([(x, tl), (x + w, tr), (x + w, 174), (x, 174)], '#fff') + ''.join(poly([(x, a), (x + w, a + 15), (x + w, a + 36), (x, a + 21)], RED) for a in ys)
    return s + poly([(x, tl), (x + w, tr), (x + w, 174), (x, 174)], 'none', f'stroke="{BLACK}" stroke-width="3.5"')
posts = post(14, 26, 44, 44, (52, 88, 124)) + poly([(27, 7), (49, 38), (5, 38)], '#fff', f'stroke="{RED}" stroke-width="5" stroke-linejoin="round"') + post(52, 26, 64, 77, (86, 124)) + post(89, 24, 84, 96, (118,))
put('warning-17', 240, 177, posts + flip(posts))
def bars(arms, cx=120):
    full = lambda e, l: [(-l, 0), (-l + e * .9, -e), (l - e * .9, -e), (l, 0), (l - e * .9, e), (-l + e * .9, e)]
    part = lambda e, l: [(0, -e), (l - e * .9, -e), (l, 0), (l - e * .9, e), (0, e)]
    return ''.join(poly((full if whole else part)(e, l), c, f'transform="translate({cx} {y}) rotate({r})"') for e, l, c in ((16, 112, RED), (8.5, 102, '#fff')) for y, r, whole in arms)
def chevron(y, a=math.radians(27)):
    c, n = math.cos(a), math.sin(a); s = ''
    for e, l, col in ((16, 112, RED), (8.5, 102, '#fff')):
        q = l - e * .9
        s += line(f'M{f(120 - q * c)} {f(y + q * n)}L120 {y}L{f(120 + q * c)} {f(y + q * n)}', 2 * e, col)
        for k in (1, -1): s += poly([(120 + k * ((q - 1) * c + e * n), y + (q - 1) * n - e * c), (120 + k * l * c, y + l * n), (120 + k * ((q - 1) * c - e * n), y + (q - 1) * n + e * c)], col)
    return s
rail = lambda r: f'<g transform="translate(120 74) rotate({r})">' + poly([(-112, -15), (112, -15), (112, 15), (-112, 15)], RED) + '</g>'
edge = lambda r: f'<g transform="translate(120 74) rotate({r})">' + poly([(-112, -23), (112, -23), (112, 23), (-112, 23)], '#fff', f'stroke="{BLACK}" stroke-width="4"') + '</g>'
put('warning-18', 240, 148, edge(28) + edge(-28) + ''.join(f'<g transform="translate(120 74) rotate({r})">' + poly([(-114, -21), (114, -21), (114, 21), (-114, 21)], '#fff') + '</g>' for r in (28, -28)) + rail(28) + rail(-28))
put('warning-19', 240, 188, bars([(70, 27, 1), (70, -27, 1)]) + chevron(112))
warn(20, f'<g transform="translate(22 4) scale(.82)">{wtrace(20, lines=False, sigma=.45)}</g>' + ''.join(poly([(x + 9, 150), (x + 18, 150), (x + 9, 182), (x, 182)]) for x in range(50, 176, 18)))
warn(21, wtrace(21, lines=False, sigma=.45) + line('M42 180H196M62 147H88M152 147H180', 4))
warn(22, arrow(99, 84, 99, 174, 16, 19, 28) + arrow(141, 174, 141, 84, 16, 19, 28))
warn(23, path('M109 66C109 55 131 55 131 66L123.5 147H116.5Z') + '<circle cx="120" cy="165" r="8" fill="#16181b"/>')
put('warning-25', 240, 62, f'<rect x="1.5" y="1.5" width="237" height="59" rx="3" fill="{BLACK}"/>' + ''.join(poly([(x, 31), (x + 28, 5), (x + 50, 5), (x + 22, 31), (x + 50, 57), (x + 28, 57)], '#fff') for x in (12, 89, 166)))
warn(26, flip(line('M146 90V174', 6) + line('M126 175H166', 6) + path('M146 88V120L88 138C80 140 75 130 82 125Z') + line('M127 96 131 126M107 110 112 132', 5, '#fff')))
def ring(cx, cy, r, w):
    s = ''
    for a in (90, 210, 330):                      # counter-clockwise, as traffic keeps to the right
        p = lambda q, rr: (cx + rr * math.cos(math.radians(q)), cy - rr * math.sin(math.radians(q)))
        (x0, y0), (x1, y1) = p(a - 58, r), p(a + 8, r)
        s += line(f'M{f(x0)} {f(y0)}A{r} {r} 0 0 0 {f(x1)} {f(y1)}', w) + poly([p(a + 6, r - w * 1.05), p(a + 6, r + w * 1.05), p(a + 42, r)])
    return s
warn(27, ring(120, 134, 34, 14))
rear = path('M66 176V152C66 146 68 143 71 142L76 124H104L109 142C112 143 114 146 114 152V176H104V170H76V176Z') + poly([(80, 128), (100, 128), (104, 142), (76, 142)], '#fff') + path('M71 150H81V157H71ZM99 150H109V157H99Z', '#fff')
warn(30, rear + line('M46 178H194', 4) + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" transform="rotate(-25 {x} {y})" fill="{BLACK}"/>' for x, y, a, b in ((124, 168, 4, 3), (134, 157, 4.5, 3.5), (131, 171, 3, 2.5), (145, 165, 4, 3), (146, 148, 5, 3.5), (157, 156, 4.5, 3.5), (158, 170, 4, 3), (169, 163, 4, 3))) + line('M121 158 129 149M136 145 143 138M160 145 166 140', 2.5))
warn(32, wtrace(32, sigma=.4)); warn(33, wtrace(33)); warn(35, wtrace(35))
iso = path('M108 88H132V104C132 118 108 118 108 104Z')
warn(39, iso + line('M88 104C88 128 104 130 104 154', 11) + poly([(89, 151), (119, 151), (104, 177)]) + line('M134 177C134 152 152 150 152 126', 11) + poly([(137, 128), (167, 128), (152, 102)]))
warn(40, path('M108 178V162C108 148 132 148 132 162V178Z') + line('M106 88C106 112 88 114 88 138', 11) + poly([(73, 136), (103, 136), (88, 162)]) + line('M152 162C152 138 134 136 134 112', 11) + poly([(119, 114), (149, 114), (134, 88)]))
ahead = arrow(120, 112, 120, 66, 12, 17, 24)
warn(41, ahead + f'<circle cx="120" cy="147" r="29" fill="{BLACK}"/>')
warn(42, ahead + poly([(88, 124), (152, 124), (120, 176)], '#fff', f'stroke="{BLACK}" stroke-width="10" stroke-linejoin="round"'))
warn(51, path('M46 174H196V179H46Z') + poly([(140, 88), (194, 176), (112, 176), (122, 160), (119, 148), (129, 136), (126, 122), (136, 110)])
     + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" transform="rotate({r} {x} {y})" fill="{BLACK}"/>' for x, y, a, b, r in ((127, 101, 4, 5, 20), (117, 116, 5, 6, -20), (114, 134, 4.5, 5.5, 30), (102, 126, 4, 4.5, 0), (107, 149, 5, 6, 10), (92, 148, 5, 4.5, 0), (96, 165, 6, 5, 15), (80, 167, 4.5, 4, 0))))
def waves(x0, n, step, ys, w=4): return ''.join(line(f'M{x0} {y}' + f'q{step / 4} -6 {step / 2} 0t{step / 2} 0' * n, w) for y in ys)
pier = poly([(46, 179), (64, 144), (86, 144), (86, 179)])
warn(52, pier + flip(pier) + line('M78 138 146 98', 15) + waves(90, 3, 20, (156, 166, 176)))
car = path('M-31 8V-3L-16 -5 -8 -17H12L21 -5 31 -2V8Z') + poly([(-10, -5), (-5, -13), (1, -13), (1, -5)], '#fff') + poly([(5, -13), (10, -13), (16, -5), (5, -5)], '#fff') + ''.join(f'<circle cx="{x}" cy="9" r="7" fill="{BLACK}" stroke="#fff" stroke-width="2"/>' for x in (-17, 17))
warn(53, poly([(44, 179), (80, 122), (108, 122), (108, 179)]) + f'<g transform="translate(135 119) rotate(34)">{car}</g>' + waves(113, 3, 22, (156,)) + waves(113, 4, 20, (167, 178)))
warn(55, path('M56 134C60 127 70 126 84 126H105L124 88C128 82 136 84 135 90L131 126 153 128 164 113H172L168 134 172 155H164L153 140 131 142 135 178C136 184 128 186 124 180L105 142H84C70 142 60 141 56 134Z', extra='transform="translate(20 23) scale(.85)"'))
warn(56, path('M102 153V140A18 18 0 0 1 138 140V153Z') + line('M90 153V140A30 30 0 0 1 150 140V153', 13, extra='stroke-dasharray="8.6 3.4"') + line('M70 156H170M104 157 95 180M136 157 145 180', 3.5))
warn(57, arrow(156, 118, 76, 118, 12, 17, 26) + arrow(84, 158, 164, 158, 12, 17, 26))
warn(58, arrow(97, 88, 97, 176, 15, 18, 27) + arrow(143, 176, 143, 88, 15, 18, 27) + line('M120 66V180', 8, extra='stroke-dasharray="17 8"'))
skid = 'c0 16 -26 12 -24 24 2 10 18 8 12 22'
warn(60, path('M101 80H139C142 80 143 81 144 84L151 107V131H139V125H101V131H89V107L96 84C97 81 98 80 101 80Z') + line(f'M99 134{skid}M148 134{skid}', 5, extra='stroke-linecap="round"'))

warn(28, path('M112 88H128V104H156V176H137V122H103V176H84V104H112Z'))

# ── prohibitory ──────────────────────────────────────────────────────────────
turn = line('M84 184V96Q84 80 100 80H152', 26) + poly([(144, 49), (144, 111), (189, 80)])
ban(3, turn, '\\'); ban(4, flip(turn), '\\')
ban(11, text('6t', 120, 128, 92) + text('TONS', 120, 168, 32))
back = line('M156 180V104A35 35 0 0 0 86 104V140', 24) + poly([(58, 138), (114, 138), (86, 180)])
ban(12, back, '\\'); ban(13, flip(back), '\\')
for n in (15, 16, 33): ban(n, btrace(n))
ban(7, btrace(7), '\\')
put('prohibitory-22', 240, 240, f'<circle cx="120" cy="120" r="115" fill="#fff" stroke="{RED}" stroke-width="4"/>' + line('M42 42 198 198', 26))
ban(24, f'<circle cx="120" cy="120" r="105" fill="{BLUE}"/>', '\\')
ban(32, path('M74 72Q74 52 96 52H144Q166 52 166 72V172H74Z') + ''.join(f'<rect x="{x}" y="165" width="17" height="26" rx="6" fill="{BLACK}"/>' for x in (79, 144)), '\\')
ban(18, text('8000 Kg', 120, 108, 37) + '<g fill="#16181b"><rect x="82" y="142" width="76" height="8"/><circle cx="120" cy="146" r="12"/><rect x="66" y="120" width="19" height="52" rx="7"/><rect x="155" y="120" width="19" height="52" rx="7"/></g>')
ban(19, text('3 M', 120, 133, 36) + arrow(32, 120, 86, 120, 14, 17, 24) + arrow(208, 120, 154, 120, 14, 17, 24))
ban(26, arrow(92, 62, 92, 178, 20, 25, 38) + arrow(148, 178, 148, 62, 20, 25, 38, RED))
ETH = next(p for p in ('/usr/share/fonts/truetype/noto/NotoSansEthiopic-Bold.ttf', str(ROOT / 'static/fonts/NotoSansEthiopic-Bold.woff2')) if Path(p).exists())
ban(27, text('ጉምሩክ', 120, 98, 42, ETH) + f'<rect x="42" y="110" width="156" height="20" fill="{BLACK}"/>' + text('CUSTOMS', 120, 159, 28))
ban(31, path(trace('prohibitory-31', lambda a: np.maximum(yellow(a), dark(a) * (np.arange(a.shape[0])[:, None] < a.shape[0] * .44)), CIRC, red), YELLOW) + btrace(31))
ban(38, text('35', 120, 156, 104), '\\')

# ── mandatory ────────────────────────────────────────────────────────────────
# truck's road (p. 6163): the back of a box truck; the thin door lines keep it readable when small
must(4, path('M72 66Q72 54 84 54H156Q168 54 168 66V166H72Z', '#fff') + ''.join(f'<rect x="{x}" y="160" width="19" height="28" rx="6" fill="#fff"/>' for x in (79, 142))
     + line('M83 66H157V143H83ZM120 66V143', 3.5, BLUE) + line('M112 98V112M128 98V112', 4, BLUE) + line('M80 154H94M146 154H160', 5, BLUE))
must(11, arrow(212, 120, 24, 120, 32, 50, 62, '#fff')); must(12, arrow(28, 120, 216, 120, 32, 50, 62, '#fff'))

must(8, arrow(62, 62, 184, 184, 32, 50, 62, '#fff')); must(9, arrow(178, 62, 56, 184, 32, 50, 62, '#fff'))

# ── priority ─────────────────────────────────────────────────────────────────
octa = [(120 + 109 * math.cos(math.radians(22.5 + 45 * i)), 120 + 109 * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]
hand = trace('priority-01', lambda a: np.clip((a[..., 1] - .3) / .5, 0, 1), CIRC, red)
put('priority-01', 240, 240, poly(octa, '#fff', f'stroke="{RED}" stroke-width="22" stroke-linejoin="round"') + path(hand, '#fff', f'fill-rule="evenodd" stroke="{BLACK}" stroke-width="5" stroke-linejoin="round"'))
dia = lambda r: [(120, 120 - r), (120 + r, 120), (120, 120 + r), (120 - r, 120)]
prio = poly(dia(110), '#fff', f'stroke="{BLACK}" stroke-width="7" stroke-linejoin="round"') + poly(dia(66), YELLOW, f'stroke="{BLACK}" stroke-width="7" stroke-linejoin="round"')
put('priority-02', 240, 240, prio); put('priority-03', 240, 240, prio + line('M67 173 173 67', 30))

# ── information and direction ────────────────────────────────────────────────
info('informative-01', path('M50 76Q58 68 70 68H98V90H86V96H72V90H62Q54 90 50 84Z') + path('M73 94H85L88 150Q88 158 79 158T70 150Z'))
info('informative-02', path('M66 72C44 82 42 126 62 148C68 154 76 153 80 148L86 140C89 136 88 131 84 128L76 122C72 119 68 120 65 124C58 114 59 102 67 95C70 99 75 100 79 97L87 90C91 86 91 82 88 78L82 71C78 67 72 68 66 72Z') + line('M80 149C92 160 100 144 122 154', 4))
info('informative-04', path(trace('informative-04', lambda a: dark(a) * (a.max(2) < .6), (35, 64, 125, 162), lambda a: a.max(2) < .4), extra='fill-rule="evenodd"'), panel=(26, 40, 108, 144))
W = '#fff'
info('informative-05', path('M33 96H40V118H120V106H127V146H120V134H40V146H33Z') + '<circle cx="50" cy="109" r="7" fill="#16181b"/>' + path('M61 115V108Q61 101 68 101H108Q117 101 117 115Z'))
info('informative-06', path('M111 48 164 148H192V162H30V148H58ZM111 100 86 148H136Z', W, 'fill-rule="evenodd"'), 222, 222, None)
tree = lambda x, y, k: f'<g transform="translate({x} {y}) scale({k})">' + path('M0 -78 14 -54H7L20 -34H11L26 -10H5V0H-5V-10H-26L-11 -34H-20L-7 -54H-14Z') + '</g>'
info('informative-08', tree(97, 156, 1.12) + path('M36 124H72V131H36ZM44 131H50L46 156H40ZM58 131H64L68 156H62Z') + line('M32 157H128', 4))
info('informative-09', tree(54, 154, 1.02) + path('M96 80 128 112H121V154H71V112H64Z', '#fff', f'stroke="{BLACK}" stroke-width="5" stroke-linejoin="round"') + path('M89 154V128H103V154Z') + line('M32 156H128', 4))
info('informative-10', path('M38 138V112C38 90 54 80 80 80S122 90 122 112V138Z') + path('M50 100H68V114H50ZM92 100H110V114H92Z', W) + f'<circle cx="80" cy="138" r="12" fill="{BLACK}" stroke="#fff" stroke-width="4"/><circle cx="80" cy="138" r="4" fill="#fff"/>' + line('M42 138V152M118 138V152M32 154H128', 4))
info('informative-11', path('M44 96H100V118C100 134 90 142 72 142S44 134 44 118Z') + line('M100 103H107C119 103 119 125 99 125', 6) + path('M34 147H112C108 155 100 156 73 156S38 155 34 147Z') + line('M60 88C54 81 66 77 60 69M73 88C67 81 79 77 73 69M86 88C80 81 92 77 86 69', 3.5, extra='stroke-linecap="round"'))
fork = path('M-9 -44H-5V-26H-2V-44H2V-26H5V-44H9V-24Q9 -15 4 -13V44Q0 49 -4 44V-13Q-9 -15 -9 -24Z')
spoon = path('M0 -46C11 -46 12 -20 4 -14V44Q0 49 -4 44V-14C-12 -20 -11 -46 0 -46Z')
info('informative-12', f'<g transform="translate(80 113) rotate(40)">{fork}</g><g transform="translate(80 113) rotate(-40)">{spoon}</g>')
info('direction-05', arrow(84, 166, 84, 72, 11, 15, 22) + arrow(56, 128, 186, 128, 11, 15, 22) + text('ደብረ ዘይት', 120, 56, 30, ETH) + text('ጅማ', 158, 164, 30, ETH), 240, 200, (20, 20, 200, 160))

# ── official signs that the notes did not have ───────────────────────────────
# Pavement begins (p. 6157): gravel nearest the driver, asphalt with a center line beyond it
stones = ''.join(f'<rect x="{102 + 6 * c}" y="{140 + 6 * r}" width="4" height="4" fill="#fff"/>' for r in range(6) for c in range(6) if (r * 5 + c * 3 + r * c) % 4)
warn(61, f'<rect x="98" y="88" width="44" height="90" fill="{BLACK}"/><rect x="116.5" y="96" width="7" height="13" fill="#fff"/><rect x="116.5" y="118" width="7" height="13" fill="#fff"/>' + stones)
# Pedestrian crossing ahead (p. 6165)
walker = wtrace(20, lines=False, sigma=.45)
info('informative-15', poly([(80, 34), (142, 142), (18, 142)], '#fff', 'stroke="#fff" stroke-width="6" stroke-linejoin="round"')
     + f'<g transform="translate(4 14) scale(.64)">{walker}</g>' + ''.join(poly([(x + 5, 126), (x + 11, 126), (x + 6, 139), (x, 139)]) for x in range(38, 116, 12)), panel=None)
# One-way street (p. 6165)
info('informative-16', arrow(80, 212, 80, 30, 30, 42, 56, '#fff'), panel=None)
# Countdown markers to a railway crossing (p. 6166)
marker = lambda x, ys: f'<rect x="{x}" y="6" width="72" height="128" rx="3" fill="#fff" stroke="{BLUE}" stroke-width="4"/>' + ''.join(poly([(x + 5, y), (x + 67, y + 26), (x + 67, y + 39), (x + 5, y + 13)], RED) for y in ys)
put('informative-17', 240, 140, marker(4, (16, 51, 86)) + marker(84, (33, 68)) + marker(164, (51,)))

if __name__ == '__main__':
    for n, s in signs.items(): (OUT / f'{n}.svg').write_text(s)
    print(len(signs), 'signs,', sum(map(len, signs.values())) // 1024, 'KB')
