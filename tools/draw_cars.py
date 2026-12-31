#!/usr/bin/env python3
"""Pictures built around one cutaway engine, engine(): six inside a see-through car (car3d.py) for things that travel
through it (fuel, electricity, cooling water), and four close-ups (air cooling, oil path, dipstick, clutch).
Same steps and numbers as the text beside them. Stdlib only."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import draw_anims as D
from draw_anims import Anim, at, f, ramp, blend, on, pipe, feed, rotor, STEEL, DARK, FUEL, HIGH, INK, VOLT, AMBER, RED
import car3d as C
from car3d import P, F, curve, poly, car, nose
HOME = C.FOC, C.TX, C.TZ, C.OX, C.OY
SYS, ENGC = '#4d5194', '#a05d0c'
EX0, EN, EZT, EU = .46, .21, .90, .0056; EX1 = EX0 + 132 * EU   # the engine: front, half width, top, size of its drawing unit
U = .005                                                  # one unit of a flat drawing on a face, in metres

# ── solid parts ──
def shape(d, fill, w=2.5, x=''): return f'<path d="{d}" fill="{fill}" stroke="{DARK}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {x}/>'
def box(x0, x1, n0, n1, z0, z1, col, w=2.5, x=''):
    """A block: we see its front (x0), our side (n1) and its top."""
    return (shape(poly([(x0, n0, z0), (x0, n1, z0), (x0, n1, z1), (x0, n0, z1)]), blend(col, '#000000', .14), w, x) + shape(poly([(x0, n1, z0), (x1, n1, z0), (x1, n1, z1), (x0, n1, z1)]), col, w, x)
            + shape(poly([(x0, n0, z1), (x0, n1, z1), (x1, n1, z1), (x1, n0, z1)]), blend(col, '#ffffff', .35), w, x))
def ring3(c, r, axis, k=20):
    x, n, z = c; q = [(r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)) for i in range(k)]
    return [(x, n + a, z + b) if axis == 'x' else (x + a, n, z + b) if axis == 'n' else (x + a, n + b, z) for a, b in q]
def hull(p):
    p = sorted(set(p)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def half(q):
        h = []
        for c in q:
            while len(h) > 1 and cr(h[-2], h[-1], c) <= 0: h.pop()
            h.append(c)
        return h[:-1]
    return half(p) + half(p[::-1])
def cyl(c, r, length, axis, col, w=2.5, cap=None):
    """A round part. c = the end we see: the front end (axis x), our end (axis n) or the top (axis z)."""
    x, n, z = c; e = {'x': (x + length, n, z), 'n': (x, n - length, z), 'z': (x, n, z - length)}[axis]
    a, b = ring3(c, r, axis, 32), ring3(e, r, axis, 32); h = hull([P(*q) for q in a + b])
    return shape('M' + 'L'.join(F(q) for q in h) + 'Z', col, w) + shape(curve(a, 1), cap or blend(col, '#ffffff', .35), w)
def face(x, n, z, side='n', u=U, mid=(0, 0)):
    """Opens a group for a flat drawing on our side of a part (or on its front); 0,0 is at (x, n, z), y runs down.
    u = metres per unit; mid = the middle of the drawing, where it fits the perspective best."""
    q = lambda a, b: P(x + a * u, n, z - b * u) if side == 'n' else P(x, n + a * u, z - b * u)
    m, e = mid, 20; o, a, b = q(*m), q(m[0] + e, m[1]), q(m[0], m[1] + e); ax, ay, bx, by = (a[0] - o[0]) / e, (a[1] - o[1]) / e, (b[0] - o[0]) / e, (b[1] - o[1]) / e
    return f'<g transform="matrix({ax:.4f} {ay:.4f} {bx:.4f} {by:.4f} {o[0] - ax * m[0] - bx * m[1]:.1f} {o[1] - ay * m[0] - by * m[1]:.1f})">'
def run(*pts, r=9):
    """A pipe or wire through 3D points, with rounded corners."""
    q = [P(*p) for p in pts]; s = 'M' + F(q[0])
    for a, b, c in zip(q, q[1:], q[2:]):
        t = lambda p: (lambda m: (b[0] + (p[0] - b[0]) * m, b[1] + (p[1] - b[1]) * m))(min(.5, r / (math.dist(p, b) or 1)))
        s += f'L{F(t(a))}Q{F(b)} {F(t(c))}'
    return s + 'L' + F(q[-1])
def tag(A, n, x, y, w, target):
    """Number outside the car with a line to its part, like the labels of a handbook drawing."""
    a, b = w; T = A.dur; tx, ty = P(*target); d = math.dist((x, y), (tx, ty)); sx, sy = x + (tx - x) * 19 / d, y + (ty - y) * 19 / d
    t = f'<text y="7.500" font-family="sans-serif" font-size="22" font-weight="700" text-anchor="middle" fill="%s">{n}</text>'; tm = [0, a, a + .2, b - .2, b, T]; m = D.MAIN
    A.add(f'<path d="M{sx:.1f} {sy:.1f}L{tx:.1f} {ty:.1f}" stroke="#fff" stroke-width="5"/><path d="M{sx:.1f} {sy:.1f}L{tx:.1f} {ty:.1f}" stroke="{m}" stroke-width="2"/><circle cx="{tx:.1f}" cy="{ty:.1f}" r="4" fill="{m}" stroke="#fff" stroke-width="1.500"/><g transform="translate({x} {y})"><circle r="18" fill="#fff" stroke="{m}" stroke-width="3"/>{t % m}')
    A.move(f'<circle r="21" fill="{m}" stroke="#fff" stroke-width="3"/>{t % "#fff"}', lambda s: {'opacity': f(on(s, a, b, T))}, {'opacity': '0'}, tm); A.add('</g>')
def start(name, dur, W, col):
    D.MAIN = col; A = Anim(name, 960, 500, dur); A.add(car()); return A
def save(A, W, box_):
    """box_ = the part of the drawing to show. If the back of the car is cut off, it fades out."""
    x, y, w, h = box_; A.steps(W); body = ''.join(A.body)
    if x + w < 900: body += f'<linearGradient id="{A.name}-fade"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><rect x="{x + w - 90}" y="{y}" width="91" height="{h}" fill="url(#{A.name}-fade)"/>'
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" role="img"><style>{"".join(A.css)}</style>{body}</svg>'
    (D.OUT / f'{A.name}.svg').write_text(s + '\n'); print(A.name, len(s) // 1024, 'KB')
# ── the engine: the same one everywhere, cut open on our side ──
def V(y): return EZT - y * EU                              # height of line y of the engine drawing (0 = top of the valve cover)
def CX(i): return EX0 + (21 + 30 * i) * EU                 # middle of cylinder i (0 to 3, from the front)
COVER, IRON, PAN, INSIDE = '#3f6f9f', '#aab3bb', '#59636c', '#39424a'
def spin(A, inner, fn, period, steps=16):
    """Motion with its own short loop, for parts that turn at a steady speed all the time."""
    A.n += 1; c = f'{A.name}-{A.n}'; css = lambda t: ';'.join(f'{k}:{v}' for k, v in fn(t).items())
    A.css.append(f'.{c}{{animation:{c} {period}s linear infinite}}@keyframes {c}{{{"".join(f"{f(100 * k / steps)}%{{{css(period * k / steps)}}}" for k in range(steps + 1))}}}')
    return f'<g class="{c}" ' + ' '.join(f'{k}="{v.replace("px", "").replace("deg", "")}"' for k, v in fn(period * .1).items()) + f'>{inner}</g>'
def valve_time(i, d, period):
    """When the valve of cylinder i is widest open; d < 0 = exhaust, d > 0 = intake. Fits the firing order."""
    return period * ((0, 1.5, .5, 1)[i] + (1.25 if d > 0 else .75))
def cam_lift(c): return max(0, (44 * c - 17) / 27)            # c = cosine of the cam's angle from pointing down; 0 shut, 1 wide open
def cams(A, moving, period, mark=None):
    """Camshaft from the side: each cam grows downwards as its high side comes round and pushes its valve open.
    mark = (cylinder, d) is the one drawn in colour."""
    g = '<path d="M10 12H120" stroke="#cfd6dc" stroke-width="4"/>'; full = 2 * period
    for i in range(4):
        for d in (-7, 7):
            x, t0 = 21 + 30 * i + d, valve_time(i, d, period); co = lambda t, t0=t0: math.cos(2 * math.pi * (t - t0) / full); col = '#f0a030' if mark == (i, d) else '#e4e8eb'
            lobe = lambda t, co=co, x=x: {'transform': f'translate({x}px,12px) scale(1,{f(co(t)) if abs(co(t)) > .01 else .01})'}
            val = lambda t, co=co, x=x: {'transform': at(x, 5 * cam_lift(co(t)))}
            a, b = f'<rect x="-3.500" y="0" width="7" height="9" rx="2.500" fill="{col}"/>', f'<path d="M-3.500 18H3.500M0 18V40" stroke="{"#f0a030" if mark == (i, d) else "#f3f5f7"}" stroke-width="2.200"/><path d="M-5 42L-1 38H1L5 42Z" fill="#f3f5f7"/>'
            for inner, fn in ((b, val), (a, lobe)):
                if moving: g += spin(A, inner, fn, full, 32)
                else: g += f'<g transform="{fn(0)["transform"].replace("px", "")}">{inner}</g>'
            g += f'<rect x="{x - 3.5}" y="8.500" width="7" height="7" rx="3" fill="{col}"/>'
    return g
def engine(A, period=1.5, ph=None, still=False, room=None, jacket=None, front=True, cam=False, oil=None, wheel=None, timing=None, mark=None):
    """period: seconds per turn. ph(t): own crank angle in turns (with keyframes over the whole loop). still: stands still.
    room(i) → colour drawing for the space above piston i. jacket: drawing behind the cylinders. oil: drawing for the pan."""
    n, u = EN, EU; x0, x1 = EX0, EX1
    # flywheel with teeth, behind the engine
    fx = x1 + .02; A.add(cyl((fx, 0, V(90)), .27, .05, 'x', '#87919a') + face(fx, 0, V(90), 'x')); teeth = f'<circle r="51" fill="none" stroke="{DARK}" stroke-width="6" stroke-dasharray="{2 * math.pi * 51 / 60:.3f}"/>'
    turn = lambda t: {'transform': f'rotate({f(.01 + 360 * t / period)}deg)'}
    if wheel: A.move(teeth, *wheel)
    else: A.add(teeth if still else spin(A, teeth, turn, period, 1))
    A.add('</g>')
    # oil pan (narrower at the bottom), block, head, valve cover
    a, b, z0, z1, m = x0 + 6 * u, x1 - 6 * u, V(126), V(102), n - .02
    A.add(shape(poly([(a, -m, z1), (a, m, z1), (a + 5 * u, m - .03, z0), (a + 5 * u, -m + .03, z0)]), blend(PAN, '#000000', .2)) + shape(poly([(a, m, z1), (b, m, z1), (b - 5 * u, m - .03, z0), (a + 5 * u, m - .03, z0)]), PAN))
    A.add(box(x0, x1, -n, n, V(102), V(42), IRON) + box(x0 - .01, x1 + .01, -n - .01, n + .01, V(42), V(23), blend(IRON, '#ffffff', .25)) + box(x0 + .02, x1 - .02, -n + .05, n - .03, V(23), V(0), COVER))
    for k in range(1, 6): x = x0 + (x1 - x0) * k / 6; A.add(f'<path d="{poly([(x, -n + .08, V(0)), (x, n - .06, V(0))], 0)}" stroke="{blend(COVER, "#ffffff", .65)}" stroke-width="3" stroke-linecap="round"/>')
    # the cut: dark inside, light cut edge
    A.add(face(x0, n, V(0), u=EU, mid=(66, 60)) + f'<path d="{"M9 5H121V26H127V100H5V26H9Z" if cam else "M5 27H127V100H5Z"}" fill="{INSIDE}" stroke="#f3f5f7" stroke-width="3" stroke-linejoin="round"/>')
    if jacket: A.add(jacket())
    else: A.add(f'<path d="M5 {42}H127V78H5Z" fill="#8d979f"/>')
    if cam: A.add('<path d="M5 24H127V42H5Z" fill="#8d979f"/>' + cams(A, not still, period, mark))
    else: A.add('<path d="M5 27H127V42H5Z" fill="#8d979f"/>')
    A.add(''.join(f'<rect x="{8 + 30 * i}" y="42" width="26" height="37" fill="#fff"/>' for i in range(4)))
    # crankshaft, rods and pistons: 1 and 4 go together, 2 and 3 go together
    A.add('<path d="M0 90H132" stroke="#cfd6dc" stroke-width="7"/><path d="M0 88H132" stroke="#f3f5f7" stroke-width="1.500"/>')
    for k, pair in enumerate(((0, 3), (1, 2))):
        up = lambda s, k=k: math.cos(2 * math.pi * s + math.pi * k)
        web = ''.join(f'<path d="M{8 + 30 * i} 3V-12H{13 + 30 * i}V3ZM{29 + 30 * i} 3V-12H{34 + 30 * i}V3Z" fill="#aeb8c0"/><path d="M{6 + 30 * i} 0H{14 + 30 * i}V13H{6 + 30 * i}ZM{28 + 30 * i} 0H{36 + 30 * i}V13H{28 + 30 * i}Z" fill="#c4ccd3"/>' for i in pair)
        pis = ''.join(f'<g transform="translate({21 + 30 * i} 0)"><path d="M-4 -30H4L5 0H-5Z" fill="#dfe4e8" stroke="{DARK}" stroke-width="1"/><rect x="-7.500" y="-4" width="15" height="8" rx="3" fill="#f3f5f7" stroke="{DARK}" stroke-width="1.200"/><rect x="-12.500" y="-44" width="25" height="19" rx="1.500" fill="#77828b" stroke="{DARK}" stroke-width="1.200"/><path d="M-12 -40H12M-12 -36H12" stroke="#eef1f3" stroke-width="1.500"/></g>' for i in pair)
        gas = ''.join(f'<g transform="translate({21 + 30 * i} 0)">{room(i)}</g>' for i in pair) if room else ''
        for inner, fn in ((gas, lambda s, up=up: {'transform': at(0, 90 - 9 * up(s))}), (web, lambda s, up=up: {'transform': f'translate(0px,90px) scale(1,{f(up(s)) if abs(up(s)) > .01 else .01})'}), (pis, lambda s, up=up: {'transform': at(0, 90 - 9 * up(s))})):
            if not inner: continue
            if inner is gas: A.add(f'<clipPath id="{A.name}-gas{k}"><path d="' + ''.join(f'M{8 + 30 * i} 42h26v37h-26Z' for i in pair) + f'"/></clipPath><g clip-path="url(#{A.name}-gas{k})">')
            if ph: ts = [A.dur * q / 200 for q in range(201)]; A.move(inner, lambda t, fn=fn: fn(ph(t)), fn(.1), ts)
            elif still: v = fn(.1)['transform'].replace('px', ''); A.add(f'<g transform="{v}">{inner}</g>')
            else: A.add(spin(A, inner, lambda t, fn=fn: fn(t / period), period))
            if inner is gas: A.add('</g>')
    A.add('<path d="M8 42H34M38 42H64M68 42H94M98 42H124" stroke="#5d666e" stroke-width="2"/></g>')
    if oil: oil()
    A.add(cyl((x0 + 36 * u, .02, V(0) + .035), .045, .035, 'z', AMBER))                                 # oil filler cap
    if timing: timing()
    elif front:                                                                                       # belt over two pulleys
        for z, r in ((V(90), .085), (V(48), .06)): A.add(cyl((x0 - .05, 0, z), r, .05, 'x', '#7b858e'))
        A.add(face(x0 - .052, 0, V(90), 'x')); d = 42 * u / U
        A.add(f'<path d="M-17 1A17 17 0 0 0 17 1L12 {-d:.1f}A12 12 0 0 0 -12 {-d:.1f}Z" fill="none" stroke="#23282e" stroke-width="6"/>')
        dash = f'<path d="M-17 1A17 17 0 0 0 17 1L12 {-d:.1f}A12 12 0 0 0 -12 {-d:.1f}Z" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2" stroke-dasharray="5 8"/>'
        A.add(dash if still or ph else spin(A, dash, lambda t: {'stroke-dashoffset': f(-104 * t / period)}, period, 1)); A.add('</g>')
GAS = '<rect x="-13" y="-68" width="26" height="25"/>'                      # the space above a piston, in the piston's own place
def flash(A, i, period, col='#ff9a3c', since=None, still=None):
    """It lights up when the cylinder fires (order 1-3-4-2). since = the second from which it does."""
    full = 2 * period; q = period * (0, 1.5, .5, 1)[i]; lit = lambda t: max(0, 1 - ((t - q) % full) / (period * .5))
    g = GAS.replace('/>', f' fill="{col}"/>')
    if since is None: return spin(A, g, lambda t: {'opacity': f(lit(t))}, full, 24)
    ts = [t for t in (A.dur * z / 192 for z in range(193)) if t >= since - .1]
    return A.el(g, lambda t: {'opacity': f(lit(t) * (t >= since) * (1 - ramp(t, A.dur - .5, A.dur - .1)))}, {'opacity': '1' if i in (0, 2) else '0'}, [0] + ts)
def battery(x0=1.2, n1=.62):
    b = box(x0, x0 + .27, n1 - .2, n1, .47, .67, SYS); g = face(x0, n1, .67)
    return b + box(x0 + .03, x0 + .08, n1 - .1, n1 - .05, .67, .70, '#8b949c', 1.5) + box(x0 + .19, x0 + .24, n1 - .1, n1 - .05, .67, .705, RED, 1.5) + g + '<path d="M7 20H17M36 20H46M41 15V25" stroke="#fff" stroke-width="3.500"/></g>'
KEY = (1.74, .56, .80)
def key_switch(A, fn, still, times, col=DARK):
    A.add(cyl(KEY, .075, .05, 'n', '#dfe3e6') + face(*KEY)); A.move(f'<rect x="-10" y="-3" width="20" height="6" rx="2" fill="{col}"/><path d="M-5 -3V3" stroke="{AMBER}" stroke-width="2.500"/>', lambda t: {'transform': at(0, 0, fn(t) + .01)}, {'transform': at(0, 0, still)}, times); A.add('</g>')
def wire(A, *ds):
    for d in ds: pipe(A, d, 4, DARK)

# ── fuel ──
def tank3(A, name):
    b = (2.72, 3.32, -.42, .42); fz = .37
    A.add(f'<path d="{run((3.1, .38, .42), (3.3, .55, .62), (3.86, .80, .80))}" fill="none" stroke="{DARK}" stroke-width="13" stroke-linecap="round"/><path d="{run((3.1, .38, .42), (3.3, .55, .62), (3.86, .80, .80))}" fill="none" stroke="{STEEL}" stroke-width="8" stroke-linecap="round"/>' + cyl((3.86, .87, .80), .055, .03, 'n', DARK))
    A.add(box(*b, .19, .45, '#eef1f3') + box(b[0] + .01, b[1] - .01, b[2] + .01, b[3], .20, fz, FUEL, 0) + box(*b, .19, .45, '#ffffff', 2.8, 'fill-opacity=".12"'))
def fuel_pump(A, turns):
    c = (2.42, .42, .32); A.add(cyl(c, .10, .14, 'n', '#c3cad0')); A.add(face(*c)); rotor(A, 0, 0, 18, '#dfe3e6', turns); A.add('</g>')

def petrol_path():
    W = [(0, 2), (2, 4), (4, 6), (6, 9), (9, 12)]; A = start('petrol-path', 12, W, ENGC); T = 12; end = lambda t: 1 - ramp(t, T - .5, T - .1)
    a, b, c = run((2.74, .42, .32), (2.52, .42, .32)), run((2.32, .42, .32), (2.14, .42, .32)), run((1.84, .42, .32), (1.36, .42, .32), (1.36, .42, .74), (1.36, .05, 1.0), (.93, .05, 1.0))
    tank3(A, 'p')
    for d in (a, b): pipe(A, d, 7)
    feed(A, a, .6, 2, FUEL, 7, n=8, gap=13, r=3.2); feed(A, b, 2.6, 4, FUEL, 7, n=8, gap=13, r=3.2); fuel_pump(A, 10)
    A.add(cyl((1.86, .42, .32), .085, .27, 'x', '#fdf4dd') + face(1.88, .505, .40) + '<path d="M8 2V31M18 2V31M28 2V31M38 2V31" stroke="#c3a968" stroke-width="3"/></g>')
    def gas(i):
        q = 1.5 * (0, 1.5, .5, 1)[i]; g = lambda t: ramp(t, 9, 9.6) * end(t)
        return A.el(GAS, lambda t: {'fill': blend('#ffffff', '#ffc94d', g(t))}, {'fill': '#ffc94d'}, [0, 9, 9.6, T - .5, T - .1]) + flash(A, i, 1.5, '#ff7a2e', 9.6)
    engine(A, room=gas)
    # carburettor on top of the engine, the round air cleaner on top of it
    pipe(A, c, 7); feed(A, c, 4.8, 6.4, FUEL, 7, n=22, gap=13, r=3.2)
    A.add(cyl((.86, .02, 1.06), .085, .16, 'z', '#aeb6bd') + cyl((.86, .02, 1.18), .2, .11, 'z', '#f7efdd', cap='#7b858e') + cyl((.86, .02, 1.195), .03, .015, 'z', DARK))
    q = [P(.86 + .2 * math.cos(w), .02 + .2 * math.sin(w), z) for w in (math.radians(20 * i) for i in range(1, 12)) for z in (1.165, 1.085)]
    A.add('<path d="' + ''.join(f'M{F(u)}L{F(v)}' for u, v in zip(q[::2], q[1::2])) + '" stroke="#c9b27c" stroke-width="2.500"/>')
    for g in (150, 80, 20):        # air drawn in all round
        w = math.radians(g); p, r_ = P(.86 + .44 * math.cos(w), .02 + .44 * math.sin(w), 1.13), P(.86 + .25 * math.cos(w), .02 + .25 * math.sin(w), 1.13); k = math.degrees(math.atan2(r_[1] - p[1], r_[0] - p[0]))
        A.move(f'<g transform="rotate({k:.0f})"><path d="M-22 0H-6" stroke="#4aa3da" stroke-width="6" stroke-linecap="round"/><path d="M-9 -8L4 0L-9 8Z" fill="#4aa3da"/></g>', lambda t, p=p, r_=r_: {'transform': at(p[0] + (r_[0] - p[0]) * (t / 1.5 % 1), p[1] + (r_[1] - p[1]) * (t / 1.5 % 1)), 'opacity': f(math.sin(math.pi * (t / 1.5 % 1)))}, {'transform': at((p[0] + r_[0]) / 2, (p[1] + r_[1]) / 2), 'opacity': '1'}, [1.5 * i + z for i in range(8) for z in (.001, .375, .75, 1.125, 1.499)])
    mix = run((.86, .10, 1.04), (.86, .17, .90), (.86, .21, .76), (.86, .21, .66))
    for i, col in enumerate(('#e09a00', '#4aa3da')): A.move(f'<path d="{mix}" fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round" stroke-dasharray=".1 19.900"/>', lambda t, i=i: {'stroke-dashoffset': f(-20 * 16 * t / T - i * 10), 'opacity': f(ramp(t, 6.4, 7) * end(t))}, {'stroke-dashoffset': f(-i * 10), 'opacity': '1'}, [0, 6.4, 7, T - .5, T - .1])
    for v in ((1, 760, 452, (3.0, .42, .27)), (2, 640, 478, (2.42, .42, .24)), (3, 540, 478, (2.0, .5, .30)), (4, 52, 160, (.80, .08, .97)), (5, 34, 240, (.50, .21, .72))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    save(A, W, (0, 20, 960, 484))

def diesel_path():
    W = [(0, 2), (2, 4), (4, 6.5), (6.5, 9), (9, 12)]; A = start('diesel-path', 12, W, ENGC); T, Q = 12, 1.5; end = lambda t: 1 - ramp(t, T - .5, T - .1)
    a, b = run((2.74, .42, .32), (2.52, .42, .32)), run((2.32, .42, .32), (1.62, .42, .32), (1.62, .42, .84), (1.52, .42, .84)); c = run((1.26, .42, .84), (1.12, .42, .84), (1.12, .42, .50)); rails = [run((1.02, .40, .50), (1.02, .40, .92 + .02 * i), (1.02, .0, 1.03 + .03 * i), (CX(i), .0, 1.03 + .03 * i), (CX(i), .0, .93)) for i in range(4)]
    tank3(A, 'd')
    for p, w in ((a, 7), (b, 7)): pipe(A, p, w)
    feed(A, a, .6, 2, FUEL, 7, n=8, gap=13, r=3.2); feed(A, b, 2.6, 4, FUEL, 7, n=22, gap=13, r=3.2); fuel_pump(A, 8)
    def gas(i):       # air above the piston; the nozzle sprays a mist into it and it burns
        q = Q * (0, 1.5, .5, 1)[i]; w = lambda t: ((t - q + .25) % (2 * Q)); g = GAS.replace('/>', ' fill="#dff0fb"/>') + flash(A, i, Q, '#ff8a3a', 9)
        ts = [0, 8.9] + sorted(9 + z * .125 for z in range(24)) + [T - .1]
        return g + A.el('<path d="M0 -50L-11 -40M0 -50L-5 -39M0 -50V-38M0 -50L5 -39M0 -50L11 -40" transform="translate(0 -6)" stroke="#a85c00" stroke-width="2.200" stroke-linecap="round" stroke-dasharray="2.500 2.500"/>', lambda t: {'opacity': f((t >= 9) * end(t) * (w(t) < .45))}, {'opacity': '1' if i in (0, 2) else '0'}, ts)
    engine(A, Q, room=gas)
    # injection pump beside the engine: a plunger squeezes the diesel
    A.add(box(.96, 1.20, .32, .48, .26, .50, '#8b949c') + face(.96, .48, .50) + '<rect x="9" y="8" width="30" height="32" fill="#eef1f3"/>'); sq = lambda t: (.5 + .5 * math.cos(2 * math.pi * t / Q)) ** 2; ts = [Q * i / 12 for i in range(97)]
    A.move('<rect x="9" y="8" width="30" height="32"/>', lambda t: {'fill': blend('#eef1f3', blend(FUEL, HIGH, sq(t)), ramp(t, 6.5, 7) * end(t))}, {'fill': HIGH}, [x for x in ts if x >= 6])
    A.move(f'<rect x="9" y="0" width="30" height="9" fill="{DARK}"/><rect x="20" y="8" width="8" height="14" fill="{DARK}"/>', lambda t: {'transform': at(0, 31 - 11 * sq(t))}, {'transform': at(0, 21)}, ts); A.add(f'<rect x="9" y="8" width="30" height="32" fill="none" stroke="{DARK}" stroke-width="2.500"/></g>')
    # two filters under one head, by the firewall
    for i, x in enumerate((1.30, 1.47)):
        A.add(cyl((x, .42, .80), .072, .30, 'z', '#fdf4dd')); p, q_ = P(x, .49, .77), P(x, .49, .53)
        A.move(f'<path d="M{F(p)}L{F(q_)}" stroke="{FUEL}" stroke-width="19" stroke-linecap="butt"/>', lambda t, i=i: {'opacity': f(.75 * ramp(t, 4 + i * .8 if i else 4.8, 4.8 + i * .8 if i else 5.6) * end(t))}, {'opacity': '.75'}, [0, 4, 4.4, 4.8, 5.2, 5.6, T - .5, T - .1])
        A.add('<path d="' + ''.join(f'M{p[0] + z} {p[1]:.1f}L{q_[0] + z:.1f} {q_[1]:.1f}' for z in (-7, 0, 7)) + '" stroke="#a88c4c" stroke-width="2.500"/>')
    A.add(box(1.22, 1.55, .35, .49, .80, .86, '#7b858e'))
    pipe(A, c, 7); feed(A, c, 5.4, 6.6, FUEL, 7, n=8, gap=13, r=3.2); 
    for d in rails: pipe(A, d, 3.5, DARK)
    for d in rails: feed(A, d, 7.4, 9, HIGH, 3.5, n=30, gap=11, r=2.400)
    for i in range(4): A.add(cyl((CX(i), .0, .95), .024, .05, 'z', '#5d666e', 2))
    for v in ((1, 760, 452, (3.0, .42, .27)), (2, 640, 478, (2.42, .42, .24)), (3, 430, 60, (1.40, .42, .86)), (4, 440, 478, (1.10, .48, .34)), (5, 110, 70, (CX(0), .0, .94))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    save(A, W, (0, 20, 960, 484))

# ── electricity ──
FRONT = (0, 20, 660, 484)
def ignition():
    W = [(0, 2), (2, 4), (4, 6), (6, 9), (9, 12)]; A = start('ignition', 12, W, SYS); T, turn = 12, 2.4; end = lambda t: 1 - ramp(t, T - .5, T - .1)
    low, mid, hv = run((1.41, .55, .70), (1.41, .55, .78), (1.60, .60, .78), (1.70, .56, .78)), run((1.72, .54, .86), (1.62, .34, 1.0), (1.47, .16, 1.0), (1.47, .16, .95)), run((1.47, .16, .97), (1.47, .16, 1.12), (1.27, -.10, 1.12), (1.27, -.10, 1.02))
    fires = lambda i: [q for q in (6 + turn * k + turn / 4 * (0, 3, 1, 2)[i] for k in range(3)) if q < T - .7]
    pulse = lambda t, i, d: max([0] + [1 - (t - q) / d for q in fires(i) if q <= t < q + d])
    tm = lambda i: [0] + [q + z for q in fires(i) for z in (-.01, 0, .2, .4, .55)]
    spark = lambda i: A.el(f'<g transform="scale(.75)">{D.STAR}</g>', lambda t: {'transform': at(0, -47, 0, .5 + .6 * pulse(t, i, .55)), 'opacity': f(min(1, 3 * pulse(t, i, .55)))}, {'transform': at(0, -47), 'opacity': '1' if i == 1 else '0'}, tm(i))
    engine(A, turn / 2, room=spark); px = [CX(i) for i in range(4)]; A.add(battery()); wire(A, low, mid); feed(A, low, .5, 2, VOLT, 4, n=16, gap=11, r=2.600, dot='#8a5b00'); feed(A, mid, 2.7, 4, VOLT, 4, n=16, gap=11, r=2.600, dot='#8a5b00')
    for x in px: A.add(cyl((x, .04, .98), .02, .08, 'z', '#ffffff', 2) + cyl((x, .04, .915), .032, .015, 'z', '#8b949c', 2))
    # coil: many turns of wire make the small power large
    A.add(cyl((1.47, .16, .95), .075, .27, 'z', '#2d315f')); p, q = P(1.47, .16, .915), P(1.47, .16, .715); turns = ''.join(f'M{p[0] - 13:.1f} {p[1] + (q[1] - p[1]) * k / 5:.1f}q13 7 26 0' for k in range(6))
    A.add(f'<path d="{turns}" fill="none" stroke="#e08a3c" stroke-width="3.500"/>'); A.move(f'<path d="{turns}" fill="none" stroke="{VOLT}" stroke-width="3.500"/>', lambda t: {'opacity': f(ramp(t, 4, 5.4) * end(t))}, {'opacity': '1'}, [0, 4, 4.5, 5, 5.4, T - .5, T - .1])
    # distributor: the arm turns under the cap and gives each plug its turn
    A.add(cyl((1.27, -.10, 1.0), .08, .24, 'z', '#8d91c9', cap='#e4e6f3')); wires = [run((1.24, -.12 + .03 * i, 1.0), (1.19, -.10 + .04 * i, 1.06 + .03 * (3 - i)), (x, .04, 1.05 + .03 * (3 - i)), (x, .04, .98), r=10) for i, x in enumerate(px)]
    for d in [hv] + wires: A.add(f'<path d="{d}" fill="none" stroke="#b3261e" stroke-width="7"/><path d="{d}" fill="none" stroke="#f3d9d6" stroke-width="3"/>')
    feed(A, hv, 5.2, 6.1, VOLT, 4, n=20, gap=11, r=2.600, dot='#8a5b00')
    for i, d in enumerate(wires): A.move(f'<path d="{d}" fill="none" stroke="{VOLT}" stroke-width="6"/>', lambda t, i=i: {'opacity': f(min(1, 2 * pulse(t, i, .4)))}, {'opacity': '1' if i == 1 else '0'}, tm(i))
    key_switch(A, lambda t: 90 - 90 * (ramp(t, 2.1, 2.6) - ramp(t, T - .5, T - .1)), 0, [0, 2.1, 2.2, 2.35, 2.5, 2.6, T - .5, T - .3, T - .1])
    for v in ((1, 440, 478, (1.34, .62, .52)), (2, 535, 440, (1.74, .56, .76)), (3, 430, 50, (1.49, .14, .94)), (4, 290, 50, (1.25, -.12, 1.0)), (5, 90, 80, (px[0], .04, .95))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    save(A, W, FRONT)

def charging():
    W = [(3 * i, 3 * i + 3) for i in range(5)]; A = start('charging', 15, W, SYS); T = 15; end = lambda t: 1 - ramp(t, T - .5, T - .1)
    engine(A, .9375, room=lambda i: flash(A, i, .9375), front=False)
    # generator beside the engine; the belt runs round both pulleys at the front
    A.add(cyl((.45, .36, .80), .115, .22, 'x', '#e4e6f3')); A.move(shape(curve(ring3((.449, .36, .80), .115, 'x', 32), 1), VOLT), lambda t: {'opacity': f(on(t, *W[1], T))}, {'opacity': '0'}, [0, 3, 3.2, 5.8, 6])
    A.add(cyl((.41, 0, V(90)), .13, .04, 'x', '#7b858e') + face(.405, 0, V(90), 'x')); kx, ky, gx, gy, R, r = 0, 0, 72, -(.80 - V(90)) / U, 25, 15
    a = math.atan2(gy - ky, gx - kx); q = math.acos((R - r) / math.hypot(gx - kx, gy - ky)); X = lambda x, y, d, w: f'{f(x + d * math.cos(w))} {f(y + d * math.sin(w))}'
    belt = f'M{X(kx, ky, R + 2, a - q)}L{X(gx, gy, r + 2, a - q)}A{r + 2} {r + 2} 0 0 1 {X(gx, gy, r + 2, a + q)}L{X(kx, ky, R + 2, a + q)}A{R + 2} {R + 2} 0 1 1 {X(kx, ky, R + 2, a - q)}Z'
    for x, y, rr, m in ((kx, ky, R, 21), (gx, gy, r, 34)): A.move(f'<circle r="{rr}" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>' + ''.join(f'<path d="M0 {-rr * .35:.1f}V{-rr * .8:.1f}" transform="rotate({k * 60})" stroke="#fff" stroke-width="{rr * .16:.1f}"/>' for k in range(6)), lambda t, x=x, y=y, m=m: {'transform': at(x, y, .01 + 180 * m * t / T)}, {'transform': at(x, y)}, [0, T])
    A.add(f'<path d="{belt}" fill="none" stroke="#23282e" stroke-width="7"/>'); A.move(f'<path d="{belt}" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="2.500" stroke-dasharray="6 10"/>', lambda t: {'stroke-dashoffset': f(-16 * 120 * t / T)}, {'stroke-dashoffset': '0'}, [0, T]); A.add('</g>')
    # regulator on the firewall, then the battery that fills up
    w1, w2 = run((.60, .36, .91), (.60, .36, 1.02), (1.36, .22, 1.02), (1.36, .22, .97)), run((1.46, .25, .82), (1.52, .4, .82), (1.44, .54, .80), (1.415, .54, .70))
    wire(A, w1, w2); feed(A, w1, 3.4, 4.6, VOLT, 4, n=50, gap=11, r=2.600, dot='#8a5b00'); flow = lambda t: ramp(t, 6.8, 7) - ramp(t, 12.1, 12.4); ft = [0, 6.8, 7, 12.1, 12.4]
    A.move(f'<path d="{w2}" fill="none" stroke="{VOLT}" stroke-width="4"/>', lambda t: {'opacity': f(flow(t))}, {'opacity': '1'}, ft); D.dots(A, w2, '#8a5b00', 11, 40, flow, ft, 2.6)
    A.add(box(1.25, 1.47, .12, .26, .76, .96, '#ffffff') + face(1.25, .26, .96) + f'<path d="M3 20H11M33 20H41" stroke="{DARK}" stroke-width="4"/><circle cx="33" cy="20" r="4" fill="{DARK}"/>')
    A.move(f'<path d="M0 0H22" stroke="{SYS}" stroke-width="5" stroke-linecap="round"/><circle r="4" fill="{DARK}"/>', lambda t: {'transform': at(11, 20, .01 - 38 * (1 - ramp(t, 6.4, 6.8) + ramp(t, 12, 12.3)))}, {'transform': at(11, 20)}, [0, 6.4, 6.5, 6.6, 6.7, 6.8, 12, 12.1, 12.2, 12.3]); A.add('</g>')
    A.add(battery() + face(1.2, .62, .67) + f'<clipPath id="charging-c"><rect x="4" y="6" width="46" height="30" rx="2"/></clipPath><g clip-path="url(#charging-c)"><rect x="4" y="6" width="46" height="30" fill="#e4e6f3"/>')
    A.move('<rect x="4" y="36" width="46" height="30" fill="#49b96f"/>', lambda t: {'transform': at(0, -7 - 23 * max(0, min(1, (t - 7.2) / 4.8)) * end(t))}, {'transform': at(0, -20)}, [0, 7.2, 12, T - .5, T - .4, T - .3, T - .2, T - .1]); A.add(f'<path d="M8 20H17M36 20H46M41 15V25" stroke="{INK}" stroke-width="3.500"/></g></g>')
    bx, by = P(1.335, .62, .57); D.tick(A, 1, bx, by, 12.2, T - .1)
    for v in ((1, 60, 150, (.62, -.1, .91)), (2, 170, 60, (.56, .36, .915)), (3, 420, 50, (1.36, .2, .95)), (4, 400, 482, (1.26, .62, .50)), (5, 480, 470, (1.42, .62, .50))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    save(A, W, FRONT)

def starting():
    W = [(3 * i, 3 * i + 3) for i in range(5)]; A = start('starting', 15, W, SYS); T = 15; AN = (-75, -25, 25, 75); DX, DY = 170, 76
    ang = lambda t: AN[0] + 50 * (ramp(t, 3, 3.4) + ramp(t, 6, 6.4) + ramp(t, 9, 9.4) - ramp(t, 12, 12.3)) - 100 * ramp(t, T - .4, T - .02); at_ = [0] + [a + .1 * i for a in (3, 6, 9, 12, T - .4) for i in range(5)]
    st = lambda t: ramp(t, 9.4, 9.6) - ramp(t, 11.9, 12.1); tt = [0, 9.4, 9.6, 11.9, 12.1]; use = lambda t: max(on(t, 3, 9, T), on(t, 12, T, T)); ut = [0, 3, 3.2, 8.8, 9, 12, 12.2, T - .01]
    ph = lambda t: 2 * math.pi * (max(0, t - 9.5) * .8 if t < 12 else 2 + (t - 12) * 4 / 3)
    fly = (lambda t: {'transform': f'rotate({f(.01 + 360 * ph(t) / (2 * math.pi))}deg)'}, {'transform': 'rotate(0)'}, [0, 9.5, 12, T])
    engine(A, ph=lambda t: ph(t) / (2 * math.pi) + .1, wheel=fly, room=lambda i: flash(A, i, 1.5, since=12))
    up, down = run((1.41, .55, .70), (1.41, .55, .78), (1.60, .60, .78), (1.70, .56, .78)), run((1.22, .60, .52), (1.08, .52, .50), (1.0, .40, .54))
    A.add(cyl((.86, .36, .42), .09, .24, 'x', SYS)); eng = lambda t: ramp(t, 9.4, 9.7) - ramp(t, 12, 12.3); g0, g1 = P(1.13, .33, .43), P(1.19, .29, .44)
    A.move(f'<rect x="-7" y="-10" width="14" height="20" rx="2" fill="#c98a3a" stroke="{DARK}" stroke-width="2"/><path d="M-6 -4H6M-6 2H6" stroke="#fff" stroke-width="2"/>', lambda t: {'transform': at(g0[0] + (g1[0] - g0[0]) * eng(t), g0[1] + (g1[1] - g0[1]) * eng(t))}, {'transform': at(*g1)}, [0, 9.4, 9.5, 9.6, 9.7, 12, 12.1, 12.2, 12.3])
    A.add(battery()); wire(A, up, down)
    for d in (up, down): A.move(f'<path d="{d}" fill="none" stroke="{VOLT}" stroke-width="4"/>', lambda t: {'opacity': f(st(t))}, {'opacity': '1'}, tt); D.dots(A, d, '#8a5b00', 11, 60, st, tt, 2.6)
    s = P(.98, .45, .44); A.move(D.STAR, lambda t: {'transform': at(*s, 0, .95 + .2 * math.sin(9 * t)), 'opacity': f(st(t))}, {'transform': at(*s), 'opacity': '1'}, [0, 9.4] + [9.6 + .23 * i for i in range(11)] + [12.1])
    # what each place of the key gives: steering lock, radio and lights, starter
    sw = P(1.80, .36, .86); D.lit(A, f'<g transform="translate({sw[0]:.0f} {sw[1]:.0f})"><ellipse rx="27" ry="34" transform="rotate(12)" fill="none" stroke="{SYS}" stroke-width="6"/></g>' + D.lock(sw[0], sw[1] + 2, 1.05), 0, 3, low=0)
    A.move(box(1.62, 1.66, -.14, .12, .76, .88, SYS) + face(1.62, -.14, .88, 'x') + '<circle cx="13" cy="12" r="6" fill="#fff"/><rect x="25" y="6" width="22" height="10" fill="#bfe3f5"/></g>', lambda t: {'opacity': f(.25 + .75 * use(t))}, {'opacity': '.25'}, ut)
    for g in (.62, -.6):
        l = P(*nose(g, .61, .02)); A.move(f'<circle cx="{l[0]:.0f}" cy="{l[1]:.0f}" r="24" fill="#ffd84d" opacity=".45"/><circle cx="{l[0]:.0f}" cy="{l[1]:.0f}" r="11" fill="#ffd22e"/>', lambda t: {'opacity': f(use(t))}, {'opacity': '0'}, ut)
    key_switch(A, ang, 75, at_, SYS); k = P(*KEY)
    A.add(f'<path d="M{DX + 44} {DY + 22}L{k[0] - 13:.0f} {k[1] - 8:.0f}" stroke="#fff" stroke-width="5"/><path d="M{DX + 44} {DY + 22}L{k[0] - 13:.0f} {k[1] - 8:.0f}" stroke="{SYS}" stroke-width="2" stroke-dasharray="6 5"/><circle cx="{DX}" cy="{DY}" r="46" fill="#dfe3e6" stroke="{DARK}" stroke-width="5"/><circle cx="{DX}" cy="{DY}" r="28" fill="#fff" stroke="#8b949c" stroke-width="3"/>')
    for i, (a, w) in enumerate(zip(AN, ('LOCK', 'ACC', 'ON', 'START'))):
        q = math.radians(a); A.add(f'<path d="M{f(DX + 32 * math.sin(q))} {f(DY - 32 * math.cos(q))}L{f(DX + 42 * math.sin(q))} {f(DY - 42 * math.cos(q))}" stroke="{DARK}" stroke-width="4"/>' + D.word(*((DX - 54, DY + 6), (DX - 40, DY - 44), (DX + 40, DY - 44), (DX + 54, DY + 6))[i], w, 16, INK, 'end' if i < 2 else 'start'))
    A.move(f'<path d="M0 -29L8 -15H-8Z" fill="{RED}"/><rect x="-8" y="-17" width="16" height="35" rx="6" fill="{SYS}"/><circle r="3" fill="#fff"/>', lambda t: {'transform': at(DX, DY, ang(t) + .01)}, {'transform': at(DX, DY, 75)}, at_)
    for i, (x, y) in enumerate(((42, DY), (66, DY - 50), (258, DY - 50), (300, DY))): D.num(A, i + 1, x, y, *W[i])
    tag(A, 5, 60, 190, W[4], (.62, .2, .6)); save(A, W, (0, 0, 660, 504))

def water_cooling():
    W = [(0, 3), (3, 5), (5, 8), (8, 11.5), (11.5, 15)]; A = start('water-cooling', 15, W, ENGC); T = 15; COLD, HOT = '#5fb4e6', '#ee6a4d'
    out = lambda t: 1 - ramp(t, T - .7, T - .1); heat = lambda t: ramp(t, .4, 3.2) * out(t); opened = lambda t: ramp(t, 3.2, 4) * out(t); turn = lambda t: max(0, t - 3.6) / (T - 3.6)
    def water():
        return (A.el('<path d="M5 27H127V79H5Z"/>', lambda t: {'fill': blend(COLD, HOT, heat(t) * (1 - .25 * ramp(t, 12, 13.5)))}, {'fill': HOT}, [0, .4, 1.1, 1.8, 2.5, 3.2, 12, 13.5, T - .7, T - .4, T - .1])
                + A.el('<path d="M9 78V34H123V78M36 78V34M66 78V34M96 78V34" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-dasharray=".1 9.900"/>', lambda t: {'stroke-dashoffset': f(-10 * 30 * turn(t)), 'opacity': f(.3 + .7 * opened(t))}, {'stroke-dashoffset': '0', 'opacity': '.9'}, [0, 3.2, 3.6, 4, T - .7, T - .1]))
    engine(A, jacket=water, room=lambda i: flash(A, i, 1.5), front=False)
    # fan between the engine and the radiator
    A.add(cyl((.34, 0, .56), .03, .14, 'x', DARK) + face(.33, 0, .56, 'x')); A.move(''.join(f'<path d="M-4 -5Q-16 -32 -5 -46Q12 -40 6 -5Z" transform="rotate({k * 72})" fill="#7b858e" stroke="{DARK}" stroke-width="2"/>' for k in range(5)) + f'<circle r="8" fill="{DARK}"/>', lambda t: {'transform': at(0, 0, .01 + 360 * 12 * t / T)}, {'transform': at(0, 0)}, [0, T]); A.add('</g>')
    # hoses; hot water fills the upper one, cool water comes back in the lower one
    up, low = run((.62, .1, .94), (.62, .1, 1.04), (.30, .1, 1.04), (.20, .1, .76), r=16), run((.20, .34, .40), (.36, .40, .40), (.46, .34, .45), r=12)
    for d in (up, low): A.add(f'<path d="{d}" fill="none" stroke="{DARK}" stroke-width="21"/><path d="{d}" fill="none" stroke="{COLD}" stroke-width="15"/>')
    A.move(f'<path d="{up}" pathLength="100" stroke-dasharray="100 110" fill="none" stroke="{HOT}" stroke-width="15"/>', lambda t: {'stroke-dashoffset': f(101 * (1 - max(0, min(1, (t - 4) / 2.4)))), 'opacity': f(out(t))}, {'stroke-dashoffset': '0', 'opacity': '1'}, [0, 4, 6.4, T - .7, T - .4, T - .1])
    for d in (up, low): A.move(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-dasharray=".1 15.900"/>', lambda t: {'stroke-dashoffset': f(-16 * 20 * turn(t)), 'opacity': f(.25 + .65 * opened(t))}, {'stroke-dashoffset': '0', 'opacity': '.9'}, [0, 3.2, 3.6, 4, T - .7, T - .1])
    pc = (.45, .42, .45); A.add(cyl(pc, .10, .14, 'n', '#9fc6dd') + face(*pc)); rotor(A, 0, 0, 18, '#cfe8f8', 10); A.add('</g>')
    # thermostat on top of the engine: a flap that heat opens
    A.add(box(.58, .74, .0, .16, .90, 1.03, '#ffffff') + face(.58, .16, 1.03)); A.move('<rect x="3" y="6" width="26" height="14"/>', lambda t: {'fill': blend('#ffffff', HOT, opened(t))}, {'fill': HOT}, [0, 3.2, 3.6, 4, T - .7, T - .4, T - .1])
    A.move(f'<rect x="-3" y="-11" width="6" height="22" rx="2" fill="{ENGC}"/>', lambda t: {'transform': at(16, 13, .01 + 82 * opened(t))}, {'transform': at(16, 13, 82)}, [0, 3.2, 3.4, 3.6, 3.8, 4, T - .7, T - .5, T - .3, T - .1]); A.add('</g>')
    # radiator at the very front
    X0, n0, n1, z0, z1 = .13, -.42, .42, .34, .78; g = face(X0, n0, z1, 'x'); w, h = (n1 - n0) / U, (z1 - z0) / U
    A.add(box(X0, X0 + .07, n0, n1, z0, z1, STEEL) + g + f'<rect x="6" y="5" width="{w - 12:.0f}" height="{h - 10:.0f}" fill="#dfe5e9"/><path d="M6 11H{w - 6:.0f}M6 {h - 11:.0f}H{w - 6:.0f}" stroke="{COLD}" stroke-width="12"/>' + ''.join(f'<path d="M{16 + i * 17} 17V{h - 17:.0f}" stroke="{COLD}" stroke-width="8"/>' for i in range(9)))
    A.move(''.join(f'<path d="M{16 + i * 17} {17 + j * 9}v9.500" stroke="{blend(HOT, COLD, j / 5)}" stroke-width="8"/>' for i in range(9) for j in range(6)) + f'<path d="M6 11H{w - 6:.0f}" stroke="{HOT}" stroke-width="12"/>', lambda t: {'opacity': f(ramp(t, 6.4, 8) * out(t))}, {'opacity': '1'}, [0, 6.4, 6.8, 7.2, 7.6, 8, T - .7, T - .4, T - .1])
    A.add(''.join(f'<path d="M6 {y}H{w - 6:.0f}" stroke="#8b949c" stroke-width="1.500"/>' for y in range(20, int(h) - 16, 7)) + '</g>')
    for n, z in ((-.2, .56), (.06, .50), (.32, .44)):
        p, q = P(-.32, n, z), P(-.02, n, z); k = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); A.move(f'<g transform="rotate({k:.0f})"><path d="M-22 0H-6" stroke="#4aa3da" stroke-width="7" stroke-linecap="round"/><path d="M-9 -9L6 0L-9 9Z" fill="#4aa3da"/></g>', lambda t, p=p, q=q: {'transform': at(p[0] + (q[0] - p[0]) * (t / 1.5 % 1), p[1] + (q[1] - p[1]) * (t / 1.5 % 1)), 'opacity': f(math.sin(math.pi * (t / 1.5 % 1)))}, {'transform': at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 'opacity': '1'}, [1.5 * i + s for i in range(10) for s in (.001, .375, .75, 1.125, 1.499)])
    # temperature gauge on the dashboard
    gx, gy = P(1.66, .36, .93); A.add(f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="21" fill="#fff" stroke="{DARK}" stroke-width="4"/><g transform="translate({gx:.0f} {gy + 5:.0f})"><path d="M-14 0A14 14 0 0 1 3 -13.500" fill="none" stroke="{COLD}" stroke-width="5"/><path d="M5 -13A14 14 0 0 1 14 0" fill="none" stroke="{HOT}" stroke-width="5"/>')
    A.move(f'<path d="M0 0V-13" stroke="{DARK}" stroke-width="3.500" stroke-linecap="round"/><circle r="3.500" fill="{DARK}"/>', lambda t: {'transform': at(0, 0, -75 + 140 * heat(t) - 50 * ramp(t, 8, 12) * out(t) + .01)}, {'transform': at(0, 0, 40)}, [0, .4, 1.1, 1.8, 2.5, 3.2, 8, 10, 12, T - .7, T - .4, T - .1]); A.add('</g>')
    for v in ((1, 440, 478, (1.14, .21, .50)), (2, 330, 50, (.68, .06, 1.03)), (3, 190, 50, (.42, .1, 1.04)), (4, 60, 110, (.13, -.3, .70)), (5, 330, 490, (.45, .42, .39))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    save(A, W, (-20, 20, 680, 490))

# ── close-ups around the same engine ──
OIL, OILDOT = '#c08a12', '#ffe9a8'
def closeup(name, dur, W, col, w, h, zoom, tx, tz, ox, oy):
    """The same camera moved close to the engine, without the car. Call done() after it."""
    C.FOC, C.TX, C.TZ, C.OX, C.OY = zoom, tx, tz, ox, oy; D.MAIN = col; return Anim(name, w, h, dur)
def done(A, W): A.steps(W); A.save(); C.FOC, C.TX, C.TZ, C.OX, C.OY = HOME
def oil_in_pan(A, level, still, times, name):
    """The pan cut open, with oil up to line y = level(t) of the engine drawing."""
    A.add(face(EX0, EN - .035, V(0), u=EU, mid=(66, 114)) + f'<clipPath id="{name}-pan"><path d="M10 104H122L118 121H14Z"/></clipPath><path d="M10 104H122L118 121H14Z" fill="#f3f5f7" stroke="#f3f5f7" stroke-width="2" stroke-linejoin="round"/><g clip-path="url(#{name}-pan)">')
    if level: A.move(f'<path d="M0 0q8 -2 16.500 0t16.500 0 16.500 0 16.500 0 16.500 0 16.500 0 16.500 0 16.500 0V40H0Z" fill="{OIL}"/>', lambda t: {'transform': at(0, level(t))}, {'transform': at(0, still)}, times)
    A.add('</g></g>')

def oil_path():
    W = [(0, 2), (2, 4.5), (4.5, 6.5), (6.5, 9.5), (9.5, 12.5)]; T = 12.5; A = closeup('oil-path', T, W, ENGC, 600, 480, 4500, .72, .56, 312, 250); out = lambda t: 1 - ramp(t, T - .5, T - .1)
    N = EN + .004; X = lambda x: EX0 + x * EU
    engine(A, 1.25, room=lambda i: flash(A, i, 1.25), front=False, cam=True, oil=lambda: oil_in_pan(A, lambda t: 109, 109, [0, T], 'oil'))
    # strainer in the pan, pump and filter in front of the engine, the gallery along the block, up to the camshaft
    suck = run((X(46), EN, V(112)), (X(3), EN, V(112)), (.28, .30, V(110)), (.28, .30, V(92))); rise = run((.28, .30, V(84)), (.28, .30, V(66))); out1 = run((.28, .30, V(40)), (.28, .30, V(24)), (.40, .30, V(24)), (X(2), N, V(80)), r=12)
    gal = run((X(2), N, V(80)), (X(126), N, V(80)), r=8); up = run((X(126), N, V(80)), (X(126), N, V(16)), (X(10), N, V(16)), r=8); legs = [run((X(x), N, V(80)), (X(x), N, V(90))) for x in (36, 66, 96)]
    A.add(face(X(46), EN, V(112)) + f'<path d="M0 -4H16L20 9H-4Z" fill="#fff" stroke="{DARK}" stroke-width="2" transform="scale(1)"/><path d="M-1 1H18M3 -4V9M8 -4V9M13 -4V9" stroke="{DARK}" stroke-width="1.200"/></g>')
    for d, w in ((suck, 10), (rise, 10), (gal, 8), (up, 8), (out1, 10), *((l, 5) for l in legs)): pipe(A, d, w)
    fl = lambda d, a, b, w: feed(A, d, a, b, OIL, w, n=26, gap=14, r=3.6, dot=OILDOT)
    fl(suck, 2.2, 3.4, 10); fl(rise, 3.7, 4.5, 10); fl(out1, 5.8, 6.7, 10); fl(gal, 6.7, 7.6, 8); fl(up, 7.5, 8.9, 8)
    for i, d in enumerate(legs): feed(A, d, 7.0 + .2 * i, 7.3 + .2 * i, OIL, 5, n=26, gap=11, r=2.6, dot=OILDOT)
    pc = (.28, .37, V(90)); A.add(cyl(pc, .085, .14, 'n', '#c9a24a') + face(*pc)); rotor(A, 0, 0, 15, '#f3e2b3', 14); A.add('</g>')
    A.add(cyl((.28, .30, V(40)), .075, .15, 'z', '#fdf4dd', cap='#7b858e')); a, b = P(.28, .30, V(43)), P(.28, .30, V(65))
    A.move(f'<path d="M{F(a)}L{F(b)}" stroke="{OIL}" stroke-width="58"/>', lambda t: {'opacity': f(.55 * ramp(t, 4.6, 5.6) * out(t))}, {'opacity': '.55'}, [0, 4.6, 5.1, 5.6, T - .5, T - .3, T - .1])
    A.add('<path d="' + ''.join(f'M{a[0] + z:.1f} {a[1] + 6:.1f}V{b[1] + 4:.1f}' for z in (-22, -11, 0, 11, 22)) + '" stroke="#8a6a1c" stroke-width="4"/>')
    # a gold glow where the oil reaches the turning parts, then drops falling back
    for x, y in [(36, 90), (66, 90), (96, 90)] + [(21 + 30 * i, 12) for i in range(4)]:
        q = P(X(x), N, V(y)); A.move(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="8" fill="{OILDOT}" stroke="{OIL}" stroke-width="4"/>', lambda t: {'opacity': f(ramp(t, 8.2, 9) * out(t))}, {'opacity': '1'}, [0, 8.2, 8.6, 9, T - .5, T - .1])
    for i, (x, y0) in enumerate(((36, 20), (66, 20), (96, 20), (21, 96), (51, 96), (81, 96), (111, 96), (36, 96), (96, 96))):
        d = 1.5 if i < 3 else 1; s0 = 9 + i * .29 % 1; q0, q1 = P(X(x), N, V(y0)), P(X(x), N, V(112))
        def drop(t, q0=q0, q1=q1, d=d, s0=s0):
            k = max(0, t - s0) / d % 1; e = k * (.4 + .6 * k); return {'transform': at(q0[0] + (q1[0] - q0[0]) * e, q0[1] + (q1[1] - q0[1]) * e), 'opacity': f((t >= s0) * min(1, k * 8) * (1 - ramp(k, .93, 1)) * out(t))}
        A.move(f'<path d="M0 -10Q7 0 7 4A7 7 0 0 1 -7 4Q-7 0 0 -10Z" fill="#e0a21a" stroke="#fff" stroke-width="1.500"/>', drop, {'transform': at(q0[0] + (q1[0] - q0[0]) * (.2 + i * .13 % .7), q0[1] + (q1[1] - q0[1]) * (.2 + i * .13 % .7)), 'opacity': '1'}, [0, s0] + [s0 + d * (c + z) for c in range(4) for z in (.001, .12, .35, .6, .8, .93, .999) if s0 + d * (c + z) < T])
    for v in ((1, 440, 455, (X(84), EN, V(117))), (2, 40, 440, (.25, .37, V(94))), (3, 40, 150, (.24, .34, V(50))), (4, 560, 60, (X(124), N, V(60))), (5, 560, 400, (X(111), N, V(103)))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    done(A, W)

def dipstick():
    T = 14; W = [(0, 3.5), (3.5, 7), (7, 10.5), (10.5, 14)]; A = closeup('dipstick', T, W, ENGC, 700, 424, 3700, .83, .55, 214, 200)
    lv = lambda t: 1 - ramp(t, 3.5, 4.5) + ramp(t, 7, 8) + ramp(t, 10.5, 11.5) - ramp(t, T - .7, T - .05)       # 0 low, 1 right, 2 too high
    lt = [0] + [a + .125 * i for a in (3.5, 7, 10.5) for i in range(9)] + [T - .7 + .13 * i for i in range(6)]
    X = lambda x: EX0 + x * EU
    # level ground with a spirit level, engine standing still
    A.add(shape(poly([(.36, .34, .10), (1.36, .34, .10), (1.36, -.34, .10), (.36, -.34, .10)]), '#e9edf0', 0)); [A.add(box(x, x + .08, -.12, .12, .10, .20, DARK)) for x in (.60, 1.0)]
    engine(A, still=True, oil=lambda: oil_in_pan(A, lambda t: 117.5 - 5 * lv(t), 112.5, lt, 'dip'))
    # the stick in its tube, down into the oil
    d = run((X(104), .31, 1.02), (X(104), .27, V(60)), (X(92), EN, V(121)), r=20); t0 = run((X(104), .305, .96), (X(104), .27, V(60)), (X(98), .22, V(102)), r=20); h = P(X(104), .315, 1.07)
    A.add(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="7"/><path d="{d}" fill="none" stroke="#5d666e" stroke-width="4"/><path d="{t0}" fill="none" stroke="{DARK}" stroke-width="15" stroke-linecap="round"/><path d="{t0}" fill="none" stroke="#dfe4e8" stroke-width="9" stroke-linecap="round"/><circle cx="{h[0]:.1f}" cy="{h[1]:.1f}" r="13" fill="none" stroke="{DARK}" stroke-width="11"/><circle cx="{h[0]:.1f}" cy="{h[1]:.1f}" r="13" fill="none" stroke="{AMBER}" stroke-width="7"/>')
    A.move(f'<g transform="translate(84 398)"><rect x="-64" y="-11" width="128" height="22" rx="10" fill="#d9f2c4" stroke="{DARK}" stroke-width="3"/><path d="M-17 -11V11M17 -11V11" stroke="{DARK}" stroke-width="2.500"/><ellipse rx="12" ry="6" fill="#fff" stroke="#5a9b45" stroke-width="2"/></g><g transform="translate(6 -12)"><path d="M20 60a9 9 0 0 1 18 0V122a16 16 0 1 1 -18 0Z" fill="#fff" stroke="{DARK}" stroke-width="4"/><path d="M29 112V134" stroke="#5fb4e6" stroke-width="9" stroke-linecap="round"/><circle cx="29" cy="135" r="10" fill="#5fb4e6"/></g>', lambda t: {'opacity': f(.35 + .65 * on(t, *W[0], T))}, {'opacity': '1'}, [0, 3.3, 3.5])
    # the end of the stick, close up
    e = P(X(92), EN, V(121)); A.add(f'<path d="M{e[0] + 8:.0f} {e[1] - 26:.0f}L456 40M{e[0] + 8:.0f} {e[1] + 6:.0f}L456 366" stroke="{ENGC}" stroke-width="2.500" stroke-dasharray="7 6"/><circle cx="{e[0]:.0f}" cy="{e[1] - 12:.0f}" r="22" fill="none" stroke="{ENGC}" stroke-width="3"/><rect x="456" y="22" width="230" height="358" rx="16" fill="#fdf8ef" stroke="{ENGC}" stroke-width="4"/><path d="M553 24H589V318Q589 336 571 336Q553 336 553 318Z" fill="#dfe3e6" stroke="{DARK}" stroke-width="4"/>')
    A.add('<clipPath id="dipstick-s"><path d="M555 26H587V318Q587 334 571 334Q555 334 555 318Z"/></clipPath><g clip-path="url(#dipstick-s)">'); A.move(f'<rect x="548" y="0" width="46" height="360" fill="{OIL}"/>', lambda t: {'transform': at(0, 290 - 92 * lv(t))}, {'transform': at(0, 198)}, lt); A.add('</g>')
    A.add(f'<path d="M538 152H604M538 248H604" stroke="{D.NO}" stroke-width="6"/><path d="M614 152V248" stroke="{D.OK}" stroke-width="8"/>')
    for i, (ok, y) in enumerate(((0, 290), (1, 200), (0, 106))): A.move(f'<g transform="translate(652 {y}) scale(1.200)">{D.badge(ok)}</g>', lambda t, i=i: {'opacity': f(on(t, W[i + 1][0] + .8, W[i + 1][1], T))}, {'opacity': '1' if i == 1 else '0'}, [0, W[i + 1][0] + .8, W[i + 1][0] + 1, W[i + 1][1] - .2, W[i + 1][1]])
    big_num(A, 1, 26, 170, W[0])
    for n, y in ((2, 290), (3, 200), (4, 106)): big_num(A, n, 504, y, W[n - 1])
    done(A, W)
def big_num(A, n, x, y, w): A.add(f'<g transform="translate({x} {y}) scale(1.350)">'); D.num(A, n, 0, 0, *w); A.add('</g>')

def air_cooling():
    T = 9; W = [(0, 3), (3, 6), (6, 9)]; A = closeup('air-cooling', T, W, ENGC, 660, 480, 4200, .74, .52, 318, 262); AIRC, WARM = '#4aa3da', '#ee6a3a'
    xs = (1.14, .88, .62); r0, r1, z0, z1 = .075, .115, .42, .80; Pd = 1.5
    # crankcase with its pan, then the cylinders with their fins, from the back to the front
    A.add(cyl((1.33, 0, .30), .17, .05, 'x', '#87919a') + box(.48, 1.29, -.15, .15, .12, .42, IRON) + shape(poly([(.52, .15, .20), (1.25, .15, .20), (1.25, .15, .34), (.52, .15, .34)]), blend(IRON, '#000000', .1), 2))
    for x in (.62, .88, 1.14): A.add(cyl((x, .16, .27), .035, .02, 'n', '#8b949c', 2))
    A.add(shape(poly([(.42, -.20, .40), (1.36, -.20, .40), (1.36, -.20, .92), (.42, -.20, .92)]), '#dbe6ee', 2.5))      # far wall of the shroud
    fins = [z0 + .035 + .042 * k for k in range(9)]
    for x in xs:
        A.add(cyl((x, 0, z1), r0, z1 - z0, 'z', '#d9824f'))
        for z in fins:
            A.add(cyl((x, 0, z), r1, .014, 'z', '#a9b2ba', 1.8)); d = curve(ring3((x, 0, z), r1, 'z', 28), 1)
            A.move(f'<path d="{d}" fill="{WARM}" stroke="{DARK}" stroke-width="1.800"/>', lambda t: {'opacity': f(.35 + .6 * on(t, *W[2], T))}, {'opacity': '.6'}, [0, 6, 6.2, 8.8, T])
        A.add(cyl((x, 0, z1 + .045), r1 - .01, .045, 'z', '#8b949c') + cyl((x, 0, z1 + .10), .02, .055, 'z', '#ffffff', 2) + cyl((x, 0, z1 + .125), .012, .03, 'z', '#5d666e', 2))
    # near wall and roof of the shroud, see-through
    near, roof = poly([(.42, .20, .40), (1.36, .20, .40), (1.36, .20, .92), (.42, .20, .92)]), poly([(.42, -.20, .92), (.42, .20, .92), (1.36, .20, .92), (1.36, -.20, .92)])
    A.add(f'<path d="{near}" fill="#cfe3ef" fill-opacity=".10"/><path d="{roof}" fill="#cfe3ef" fill-opacity=".22"/>')
    A.move(f'<path d="{near}{roof}" fill="none" stroke-width="5" stroke-linejoin="round"/>', lambda t: {'stroke': blend('#6b757e', ENGC, on(t, *W[1], T))}, {'stroke': '#6b757e'}, [0, 3, 3.2, 5.8, 6])
    # air: cool from the fan, warm after the fins
    for n in (.165, -.02):
        for z in (.50, .62, .74):
            a, b, c = P(.34, n * .8, z), P(.62, n, z), P(1.10, n, z); A.move(f'<path d="M{F(a)}L{F(b)}L{F(c)}" fill="none" stroke="{AIRC}" stroke-width="8" stroke-linecap="round" stroke-dasharray=".1 21.900"/>', lambda t: {'stroke-dashoffset': f(-22 * 20 * t / T)}, {'stroke-dashoffset': '0'}, [0, T]) if n > 0 else None
            a, b = P(1.24, n, z), P(1.60, n, z); A.move(f'<path d="M{F(a)}L{F(b)}" fill="none" stroke="{WARM}" stroke-width="8" stroke-linecap="round" stroke-dasharray=".1 21.900"/>', lambda t: {'stroke-dashoffset': f(-22 * 20 * t / T)}, {'stroke-dashoffset': '0'}, [0, T])
    # the fan in its round opening at the front
    c = (.40, 0, .66); A.add(shape(poly([(.42, -.20, .40), (.42, .20, .40), (.42, .20, .92), (.42, -.20, .92)]), '#c3d3de', 3) + shape(curve(ring3((.415, 0, .66), .185, 'x', 32), 1), '#5a6771', 3) + face(*c, 'x'))
    A.move(''.join(f'<path d="M-4 -6Q-14 -24 -6 -34Q8 -33 9 -20Q8 -11 5 -5Z" transform="rotate({k * 60})" stroke="{DARK}" stroke-width="1.500"/>' for k in range(6)), lambda t: {'transform': f'rotate({f(.01 + 360 * 8 * t / T)}deg)', 'fill': blend('#d5dce2', '#f0b04a', on(t, *W[0], T))}, {'transform': 'rotate(0)', 'fill': '#d5dce2'}, [0, 2.8, 3, 8.8, T]); A.add(f'<circle r="8" fill="{DARK}"/></g>')
    # pulley and belt that turn the fan
    A.add(cyl((.44, 0, .27), .075, .04, 'x', '#7b858e'))
    for n, z in ((-.12, .74), (.0, .64), (.12, .54)):
        p, q = P(.02, n, z), P(.30, n, z); k = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); A.move(f'<g transform="rotate({k:.0f})"><path d="M-26 0H-6" stroke="{AIRC}" stroke-width="9" stroke-linecap="round"/><path d="M-10 -11L8 0L-10 11Z" fill="{AIRC}"/></g>', lambda t, p=p, q=q: {'transform': at(p[0] + (q[0] - p[0]) * (t / 1.5 % 1), p[1] + (q[1] - p[1]) * (t / 1.5 % 1)), 'opacity': f(math.sin(math.pi * (t / 1.5 % 1)))}, {'transform': at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 'opacity': '1'}, [1.5 * i + s for i in range(6) for s in (.001, .375, .75, 1.125, 1.499)])
    for v in ((1, 60, 90, (.40, -.08, .74)), (2, 190, 40, (.62, -.20, .92)), (3, 560, 440, (1.21, .08, .54))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    done(A, W)

def clutch():
    T = 10; W = [(0, 5), (5, 10)]; A = closeup('clutch', T, W, SYS, 720, 470, 3150, 1.32, .52, 352, 226); GO, FR = '#1f9d55', '#e08a3c'
    pr = lambda t: ramp(t, .3, 1) - ramp(t, 4.7, 5.5); pt = [0, .3, .45, .65, .85, 1, 4.7, 4.9, 5.1, 5.3, 5.5]; Z = V(90); ex = EX1
    def slide(inner, dist):          # dist: metres it moves back along the shaft while the pedal is down
        a, b = P(1.6, 0, Z), P(1.6 + dist, 0, Z); A.move(inner, lambda t: {'transform': at((b[0] - a[0]) * pr(t), (b[1] - a[1]) * pr(t))}, {'transform': at(0, 0)}, pt)
    # the gearbox at the back: case, gear lever, shaft going on to the wheels
    A.add(cyl((2.40, 0, Z), .045, .34, 'x', '#aab3bb') + box(1.92, 2.42, -.17, .17, .20, .62, IRON) + box(1.98, 2.36, -.13, .13, .62, .67, blend(IRON, '#000000', .12)) + cyl((2.2, 0, .98), .016, .31, 'z', DARK) + cyl((2.2, 0, 1.04), .042, .07, 'z', SYS) + face(1.92, .17, .62) + '<rect x="8" y="9" width="84" height="66" rx="5" fill="#39424a" stroke="#f3f5f7" stroke-width="3"/>')
    run_ = [(0, 0), (.6, .11), (5.2, .11), (T, 1)]; go = lambda t: next(v0 + (v1 - v0) * (t - a) / (b - a) for (a, v0), (b, v1) in zip(run_, run_[1:]) if t <= b)
    for x, y, r_, n, sg in ((32, 28, 15, 10, 1), (32, 58, 11, 14, -1), (68, 26, 11, 14, 1), (68, 56, 15, 10, -1)):
        A.add(f'<g fill="#aeb4e8" transform="translate({x} {y})">' + A.el(''.join(f'<rect x="-3" y="{-r_ - 3}" width="6" height="7" transform="rotate({k * 45})"/>' for k in range(8)) + f'<circle r="{r_}"/><circle r="4" fill="#39424a"/><circle cy="{-r_ * .6:.1f}" r="2.200" fill="#39424a"/>', lambda t, n=n, sg=sg: {'transform': f'rotate({f(.01 + sg * 45 * n * go(t))}deg)'}, {'transform': 'rotate(0)'}, [t for t, _ in run_]) + '</g>')
    A.add('</g>' + cyl((1.36, 0, Z), .032, .56, 'x', '#c4ccd3'))
    # pressure plate with its spring fingers, then the clutch disc, then the flywheel on the engine
    slide(cyl((1.50, 0, Z), .245, .06, 'x', '#6b757e') + face(1.50, 0, Z, 'x') + '<circle r="38" fill="#c4ccd3" stroke="#39424a" stroke-width="2"/><circle r="22" fill="#6b757e"/></g>' + cyl((1.62, 0, Z), .075, .06, 'x', '#8b949c'), .24)
    turns = {'transform': 'rotate(0)'}; spd = [t for t, _ in run_]
    disc = A.el(''.join(f'<path d="M0 -24V-42" transform="rotate({k * 45})" stroke="#8a4f17" stroke-width="2.500"/>' for k in range(8)) + ''.join(f'<rect x="-5" y="-19" width="10" height="6" rx="2" fill="#fff" stroke="{DARK}" stroke-width="1.500" transform="rotate({k * 90 + 20})"/>' for k in range(4)), lambda t: {'transform': f'rotate({f(.01 + 360 * 6 * go(t))}deg)'}, turns, spd)
    slide(cyl((1.45, 0, Z), .22, .035, 'x', FR) + face(1.449, 0, Z, 'x') + f'<circle r="43" fill="{FR}" stroke="{DARK}" stroke-width="2"/><circle r="24" fill="{SYS}" stroke="{DARK}" stroke-width="2"/>{disc}<circle r="7" fill="#fff" stroke="{DARK}" stroke-width="2"/></g>', .12)
    A.add(cyl((ex + .02, 0, Z), .06, 1.39 - ex - .02, 'x', '#c4ccd3'))
    engine(A, 1.25, room=lambda i: flash(A, i, 1.25), wheel=None)
    # the turning force: green dots run through the shaft line as far as it gets
    top = .99; l0, l1, l2 = P(.62, 0, top + .06), P(1.40, 0, top + .06), P(2.02, 0, top + .06)
    dash = lambda p, q: f'<path d="M{F(p)}L{F(q)}" fill="none" stroke="{GO}" stroke-width="11" stroke-dasharray="20 10"/>'
    for p, q, a, b, st in ((l0, l1, .8, 5.1, '0'), (l0, l2, 5.4, T, '1')):
        A.move(dash(p, q), lambda t, a=a, b=b: {'stroke-dashoffset': f(-30 * 16 * t / T), 'opacity': f(on(t, a, b, T, .25))}, {'stroke-dashoffset': '0', 'opacity': st}, [0, a, a + .25, b - .25, b])
    k = math.degrees(math.atan2(l2[1] - l0[1], l2[0] - l0[0]))
    A.move(f'<path d="M-4 -18L30 0L-4 18Z" fill="{GO}" transform="translate({F(l2)}) rotate({k:.0f})"/>', lambda t: {'opacity': f(on(t, 5.4, T, T, .25))}, {'opacity': '1'}, [0, 5.4, 5.65])
    A.move(f'<g transform="translate({l1[0] + 16:.0f} {l1[1] - 5:.0f}) scale(1.300)">{D.badge(0)}</g>', lambda t: {'opacity': f(on(t, .8, 5.1, T, .25))}, {'opacity': '0'}, [0, .8, 1.05, 4.85, 5.1])
    # pedal, foot and the fork that pulls the plate back
    fx, fy = P(1.66, .10, Z); px, py = 560, 330
    A.move(f'<path d="M{px - 52} {py + 44}H{px}" stroke="#8b949c" stroke-width="7" stroke-linecap="round"/>', lambda t: {'transform': at(-15 * pr(t), 0)}, {'transform': at(0, 0)}, pt)
    A.add(f'<rect x="{px - 82}" y="{py + 31}" width="46" height="26" rx="5" fill="{SYS}" stroke="{DARK}" stroke-width="3"/><path d="M{px - 82} {py + 44}H{fx + 34:.0f}V{fy + 12:.0f}" fill="none" stroke="#8b949c" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>')
    A.move(f'<path d="M{fx + 34:.0f} {fy + 14:.0f}L{fx:.0f} {fy - 4:.0f}" stroke="{DARK}" stroke-width="11" stroke-linecap="round"/>', lambda t: {'transform': at((P(1.84, 0, Z)[0] - P(1.6, 0, Z)[0]) * pr(t), (P(1.84, 0, Z)[1] - P(1.6, 0, Z)[1]) * pr(t))}, {'transform': at(0, 0)}, pt)
    A.move(f'<path d="M0 0V84" stroke="{DARK}" stroke-width="11" stroke-linecap="round"/><rect x="-10" y="76" width="19" height="36" rx="5" fill="{DARK}"/>', lambda t: {'transform': at(px, py, .01 + 20 * pr(t))}, {'transform': at(px, py, .01)}, pt); A.add(f'<circle cx="{px}" cy="{py}" r="8" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
    A.move('<g transform="scale(1.250)"><path d="M8 -22Q12 -30 24 -26L66 -2Q76 6 98 4L104 26H30Q12 22 8 -22Z" fill="#8a5a3c"/><path d="M4 -24L12 -26L34 20L104 26V32H28Q14 28 4 -24Z" fill="#33251c"/></g>', lambda t: {'transform': at(600 - 62 * pr(t), 424 + 2 * pr(t))}, {'transform': at(600, 424)}, pt)
    done(A, W)

def camshaft():
    """Left: the engine, where the belt turns the camshaft. Right: one cam and its valve, large, in step with the engine."""
    T, Q = 9, 4.5; W = [(0, 3.6), (3.6, 5.625), (5.625, 9)]; A = closeup('camshaft', T, W, ENGC, 760, 470, 3650, .80, .55, 206, 232); HOTC = '#f0a030'
    t0 = valve_time(0, 7, Q); ang = lambda t: (t - t0) / T * 360; lift = lambda t: 27 * cam_lift(math.cos(math.radians(ang(t)))); ts = [T * i / 120 for i in range(121)]
    def belt():      # small wheel on the crankshaft, wheel twice as big on the camshaft: one turn for every two
        zc, zk, R, r = V(12), V(90), .15, .075; x = EX0 - .06; A.add(cyl((x, 0, zk), r, .05, 'x', '#7b858e') + cyl((x, 0, zc), R, .05, 'x', '#7b858e') + face(x - .002, 0, zc, 'x', mid=(0, 40)))
        yk, a, b = (zc - zk) / U, R / U, r / U; q = math.asin((a - b) / yk); c, z = math.cos(q), math.sin(q); d = f'M{-a * c:.1f} {a * z:.1f}A{a:.0f} {a:.0f} 0 1 1 {a * c:.1f} {a * z:.1f}L{b * c:.1f} {yk + b * z:.1f}A{b:.0f} {b:.0f} 0 0 1 {-b * c:.1f} {yk + b * z:.1f}Z'
        for y, rr, m in ((0, a, 1), (yk, b, 2)): A.move(f'<circle r="{rr - 4:.0f}" fill="#d5dce2" stroke="{DARK}" stroke-width="2"/>' + ''.join(f'<path d="M0 {-rr * .3:.1f}V{-rr * .72:.1f}" transform="rotate({k * 72})" stroke="#7b858e" stroke-width="{rr * .2:.1f}"/>' for k in range(5)) + f'<path d="M0 {-rr * .3:.1f}V{-rr * .72:.1f}" stroke="{HOTC}" stroke-width="{rr * .22:.1f}"/><circle r="{rr * .22:.1f}" fill="{DARK}"/>', lambda t, y=y, m=m: {'transform': at(0, y, .01 + 360 * m * t / T)}, {'transform': at(0, y, .01)}, [0, T])
        A.move(f'<path d="{d}" fill="none" stroke-width="9" stroke-linejoin="round"/>', lambda t: {'stroke': blend('#23282e', '#c9701a', on(t, *W[0], T))}, {'stroke': '#23282e'}, [0, 3.4, 3.6]); n = round(2 * math.pi * a / 10); g = 2 * math.pi * a / n
        A.move(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="3.500" stroke-dasharray="{g / 2:.3f}"/>', lambda t: {'stroke-dashoffset': f(-g * n * t / T)}, {'stroke-dashoffset': '0'}, [0, T]); A.add('</g>')
    engine(A, Q, cam=True, room=lambda i: flash(A, i, Q), timing=belt, mark=(0, 7))
    # from the coloured cam in the engine to the same cam, large
    e = P(EX0 + 28 * EU, EN, V(15)); L, CXX, CY = 452, 588, 112
    A.add(f'<circle cx="{e[0]:.0f}" cy="{e[1]:.0f}" r="21" fill="none" stroke="#fff" stroke-width="6"/><path d="M{e[0] + 8:.0f} {e[1] - 19:.0f}L{L} 30M{e[0] + 8:.0f} {e[1] + 19:.0f}L{L} 440" stroke="#fff" stroke-width="5"/><circle cx="{e[0]:.0f}" cy="{e[1]:.0f}" r="21" fill="none" stroke="{ENGC}" stroke-width="3"/><path d="M{e[0] + 8:.0f} {e[1] - 19:.0f}L{L} 30M{e[0] + 8:.0f} {e[1] + 19:.0f}L{L} 440" stroke="{ENGC}" stroke-width="2.500" stroke-dasharray="7 6"/>')
    A.add(f'<rect x="{L}" y="12" width="298" height="446" rx="16" fill="#fffdf8" stroke="{ENGC}" stroke-width="4"/><clipPath id="camshaft-p"><rect x="{L + 2}" y="14" width="294" height="442" rx="14"/></clipPath><g clip-path="url(#camshaft-p)">')
    # cylinder head with the air passage, cylinder and piston
    A.add(f'<path d="M476 236H760V318H476Z" fill="{IRON}"/><path d="M476 318H504V460H476ZM672 318H700V460H672Z" fill="{IRON}"/><path d="M504 318H672V460H504Z" fill="#f1f6fa"/>')
    A.move('<path d="M504 318H672V460H504Z"/>', lambda t: {'fill': '#bfe2f6', 'opacity': f(ramp(t, 4.6, 6.4) * (1 - ramp(t, T - .6, T - .1)))}, {'fill': '#bfe2f6', 'opacity': '.6'}, [0, 4.6, 5.2, 5.8, 6.4, T - .6, T - .1])
    A.add(f'<path d="M760 266H652Q{CXX} 266 {CXX} 320" fill="none" stroke="#dff0fb" stroke-width="48"/><path d="M{CXX - 25} 318V320H{CXX + 25}V318" fill="#dff0fb"/><path d="M{CXX - 11} 222H{CXX + 11}V284H{CXX - 11}Z" fill="#8b949c"/>')
    for d in (f'M760 256H660Q{CXX - 2} 258 {CXX - 20} 316L538 350V440', f'M760 276H664Q{CXX + 26} 280 {CXX + 22} 316L638 350V440'): D.dots(A, d, '#4aa3da', 18, 34, lambda t: min(1, lift(t) / 6), ts, 8)
    crown = lambda t: 362 + 31 * (1 - math.cos(2 * math.pi * t / Q))
    A.move(f'<path d="M505 0H671V140H505Z" fill="#fff"/><path d="M506 0H670V60H506Z" fill="#77828b" stroke="{DARK}" stroke-width="3"/><path d="M507 14H669M507 26H669" stroke="#eef1f3" stroke-width="4"/>', lambda t: {'transform': at(0, crown(t))}, {'transform': at(0, crown(5.2))}, ts)
    # valve, its cap and the spring (squeezed while the valve is open)
    A.move(f'<path d="M{CXX} 150V318" stroke="{DARK}" stroke-width="9"/><path d="M{CXX - 38} 328L{CXX - 8} 306H{CXX + 8}L{CXX + 38} 328Z" fill="{DARK}"/>', lambda t: {'transform': at(0, lift(t))}, {'transform': at(0, 26)}, ts)
    k = 84; coil = 'M-30 0H30' + ''.join(f'L{-30 if q % 2 else 30} {k * q / 7:.1f}' for q in range(1, 8)) + 'H30'
    A.move(f'<path d="{coil}" fill="none" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>', lambda t: {'transform': f'translate({CXX}px,{f(156 + lift(t))}px) scale(1,{f((76 - lift(t)) / k)})', 'stroke': blend('#7b858e', '#1f9d55', on(t, *W[2], T))}, {'transform': f'translate({CXX}px,182px) scale(1,.6)', 'stroke': '#7b858e'}, sorted(ts + [5.425, 5.825]))
    A.move(f'<rect x="{CXX - 38}" y="142" width="76" height="15" rx="5" fill="#5d666e" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(0, lift(t))}, {'transform': at(0, 26)}, ts)
    # the cam itself: round, with one high side
    rr, r2, d = 30, 13, 44; q = math.acos((rr - r2) / d); sx, cx_ = math.sin(q), math.cos(q)
    cam_ = f'M{f(-rr * sx)} {f(rr * cx_)}L{f(-r2 * sx)} {f(d + r2 * cx_)}A{r2} {r2} 0 0 0 {f(r2 * sx)} {f(d + r2 * cx_)}L{f(rr * sx)} {f(rr * cx_)}A{rr} {rr} 0 1 0 {f(-rr * sx)} {f(rr * cx_)}Z'
    A.move(f'<path d="{cam_}" fill="{HOTC}" stroke="{DARK}" stroke-width="3.500" stroke-linejoin="round"/><path d="M-9 {d + 2}A{r2 - 3} {r2 - 3} 0 0 0 9 {d + 2}" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round"/><circle r="13" fill="#d5dce2" stroke="{DARK}" stroke-width="3.500"/><path d="M0 0V9" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(CXX, CY, ang(t) + 720)}, {'transform': at(CXX, CY, -16)}, [0, T])
    # which way it turns, the push down, the push back up
    A.add(f'<path d="M{CXX - 66} {CY - 12}A67 67 0 0 1 {CXX - 20} {CY - 64}" fill="none" stroke="{ENGC}" stroke-width="5" stroke-linecap="round"/><path d="M{CXX - 25} {CY - 74}L{CXX - 6} {CY - 67}L{CXX - 21} {CY - 53}Z" fill="{ENGC}"/>')
    push = lambda y, sg, col: f'<path d="M0 {-26 * sg}V{8 * sg}" stroke="{col}" stroke-width="13"/><path d="M-19 {4 * sg}H19L0 {30 * sg}Z" fill="{col}"/>'
    A.move(push(0, 1, '#d1481f'), lambda t: {'transform': at(CXX - 82, 178 + .8 * lift(t)), 'opacity': f(ramp(t, 3.9, 4.1) * (1 - ramp(t, 5.5, 5.7)))}, {'transform': at(CXX - 82, 196), 'opacity': '1'}, [0, 3.9, 4.1] + [t for t in ts if 4.1 < t < 5.5] + [5.5, 5.7])
    A.move(push(0, -1, '#1f9d55'), lambda t: {'transform': at(CXX - 82, 178 + .8 * lift(t)), 'opacity': f(ramp(t, 5.65, 5.85) * (1 - ramp(t, 7.6, 7.9)))}, {'transform': at(CXX - 82, 196), 'opacity': '0'}, [0, 5.65, 5.85] + [t for t in ts if 5.85 < t < 7.6] + [7.6, 7.9])
    A.add('</g>')
    for n, x, y, tx, ty in ((2, 712, 62, CXX + 24, CY - 8), (3, 712, 186, CXX + 34, 196)):
        A.add(f'<path d="M{x - 24} {y + (ty - y) * .2:.0f}L{tx} {ty}" stroke="{ENGC}" stroke-width="2.500"/><circle cx="{tx}" cy="{ty}" r="4.500" fill="{ENGC}" stroke="#fff" stroke-width="1.500"/>'); big_num(A, n, x, y, W[n - 1])
    tag(A, 1, 34, 60, W[0], (EX0 - .065, -.12, V(38))); done(A, W)

def turbocharger():
    T = 12; W = [(0, 3), (3, 6), (6, 8.5), (8.5, 12)]; A = closeup('turbocharger', T, W, ENGC, 660, 590, 3350, .84, .82, 300, 318); end = lambda t: 1 - ramp(t, T - .5, T - .1)
    HOT_, SM, COOL, AIRD, Z = '#c98f74', '#5b4a42', '#a9d7f2', '#2f8fd0', 1.42; FX_, BX = .44, 1.10; more = lambda t: ramp(t, 9.6, 10.4) * end(t); flat = [0, 9.6, 9.8, 10, 10.2, 10.4, T - .5, T - .3, T - .1]
    def gas(i):
        return A.el(GAS, lambda t: {'fill': blend('#eceff1', COOL, more(t))}, {'fill': COOL}, flat) + flash(A, i, 1.5)
    engine(A, 1.5, room=gas)
    # the box on top that shares the air out to the cylinders
    A.add(box(.56, 1.12, -.13, .0, .90, .98, '#cfe6f3'))
    # smoke pipes from the four cylinders, together up to the first wheel
    legs = [run((CX(i), .19, V(24)), (CX(i), .24, V(4)), (CX(i) + .07, .24, 1.0), (1.02, .24, 1.0), r=10) for i in range(4)]; up = run((1.0, .24, 1.0), (1.16, .24, 1.0), (1.16, .15, 1.16), (1.16, .10, Z - .12), r=16)
    air = run((FX_ + .07, .05, Z - .16), (FX_ + .07, .05, 1.12), (.72, -.03, 1.12), (.72, -.05, .97), r=16); out = run((BX + .1, 0, Z), (1.75, 0, Z))
    pipe(A, air, 19, DARK); feed(A, air, 8.6, 9.7, COOL, 19, n=40, gap=13, r=7.5, dot=AIRD)
    pipe(A, out, 21, DARK); feed(A, out, 4.6, 6, HOT_, 21, n=26, gap=19, r=7.5, dot=SM)
    for w, c in ((1, DARK),): 
        for d in legs + [up]: A.add(f'<path d="{d}" fill="none" stroke="{DARK}" stroke-width="20" stroke-linejoin="round"/>')
        for d in legs + [up]: A.add(f'<path d="{d}" fill="none" stroke="#eef1f3" stroke-width="14" stroke-linejoin="round"/>')
    for i, d in enumerate(legs): feed(A, d, .2, 1.8, HOT_, 14, n=30, gap=17, r=6, dot=SM)
    feed(A, up, 1.7, 3, HOT_, 14, n=30, gap=17, r=6, dot=SM)
    # turbine, shaft, compressor: two wheels on one shaft
    turn = lambda t: .01 + 360 * 10 * max(0, t - 3.3) / (T - 3.3)
    def wheel(x, shell, col, i, hi):
        A.add(cyl((x, 0, Z), .205, .13, 'x', shell)); c = curve(ring3((x - .001, 0, Z), .205, 'x', 32), 1)
        A.move(f'<path d="{c}" fill="{hi}" stroke="{DARK}" stroke-width="3"/>', lambda t: {'opacity': f(on(t, *W[i], T))}, {'opacity': '0'}, [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]])
        A.add(face(x - .002, 0, Z, 'x') + f'<g transform="scale(.87)"><circle r="37" fill="#39424a" stroke="{DARK}" stroke-width="2.500"/>')
        A.move(''.join(f'<path d="M4 -5Q22 -8 23 -26L31 -17Q27 -1 7 4Z" transform="rotate({k * 45})" fill="{col}" stroke="{DARK}" stroke-width="1"/>' for k in range(8)) + f'<path d="M0 0L-6 -10H6Z" fill="#fff"/><circle r="8" fill="#eef1f3" stroke="{DARK}" stroke-width="2"/>', lambda t: {'transform': f'rotate({f(turn(t))}deg)'}, {'transform': 'rotate(10)'}, [0, 3.3, T]); A.add('</g></g>')
    wheel(BX, '#c98f74', '#e9b79f', 1, '#f6b26b')
    A.add(cyl((FX_ + .13, 0, Z), .045, BX - FX_ - .13, 'x', '#aab3bb')); a, b = P(FX_ + .32, .03, Z + .02), P(BX - .02, .03, Z + .02)
    A.move(f'<path d="M{F(a)}L{F(b)}" stroke="#fff" stroke-width="13" stroke-dasharray="3 13" stroke-opacity=".85"/>', lambda t: {'stroke-dashoffset': f(-16 * 40 * max(0, t - 3.3) / (T - 3.3))}, {'stroke-dashoffset': '0'}, [0, 3.3, T])
    wheel(FX_, '#a9cfe5', '#8ccaf0', 2, '#f6b26b')
    # fresh air drawn in at the front
    for n, z in ((-.17, Z + .07), (.0, Z), (.16, Z - .07)):
        p, q = P(-.10, n, z), P(.30, n * .5, Z + (z - Z) * .5); k = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        A.move(f'<g transform="rotate({k:.0f})"><path d="M-28 0H-6" stroke="#4aa3da" stroke-width="9" stroke-linecap="round"/><path d="M-10 -11L8 0L-10 11Z" fill="#4aa3da"/></g>', lambda t, p=p, q=q: {'transform': at(p[0] + (q[0] - p[0]) * (t % 1), p[1] + (q[1] - p[1]) * (t % 1)), 'opacity': f(math.sin(math.pi * (t % 1)) * ramp(t, 6, 6.4) * end(t))}, {'transform': at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), 'opacity': '1'}, [0, 5.99] + [6 + i + s for i in range(6) for s in (.001, .25, .5, .75, .999)][:-1])
    for v in ((1, 600, 380, (1.0, .27, 1.0)), (2, 560, 170, (BX - .01, .13, Z - .08)), (3, 130, 50, (FX_, -.08, Z + .12)), (4, 60, 330, (FX_ + .07, .05, 1.16))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    done(A, W)

# ── power to the wheels ──
GO = '#2fb866'
def rolling(A, x, fn, times):
    """The near wheel at x again, with spokes that turn: fn(t) in degrees."""
    A.add(C.wheel(x, .87, 1) + shape(curve(ring3((x, .872, .325), .215, 'n', 28), 1), '#f4f6f8', 2) + face(x, .872, .325))
    A.move(''.join(f'<path d="M-6 -9L-9 -40H9L6 -9Z" transform="rotate({72 * k})" fill="#c9d0d6" stroke="#7d8790" stroke-width="2"/>' for k in range(5)) + '<circle r="9" fill="#fff" stroke="#7d8790" stroke-width="2"/>', lambda t: {'transform': f'rotate({f(fn(t) + .01)}deg)'}, {'transform': 'rotate(0)'}, times); A.add('</g>')
def bars(A, a, b, w, n, times):
    """Marks that slide over a shaft between two 3D points, so that it looks like it turns. times: [(second, share)]."""
    go = lambda t: next(v0 + (v1 - v0) * (t - t0) / (t1 - t0) for (t0, v0), (t1, v1) in zip(times, times[1:]) if t <= t1)
    A.move(f'<path d="M{F(P(*a))}L{F(P(*b))}" stroke="#fff" stroke-opacity=".9" stroke-width="{w}" stroke-dasharray="3 11"/>', lambda t: {'stroke-dashoffset': f(-14 * n * go(t))}, {'stroke-dashoffset': '0'}, [t for t, _ in times])
def diff(x, n, col=SYS):
    """The round gear housing in the middle of an axle."""
    return cyl((x - .02, n, .33), .15, .14, 'x', '#aab3bb') + shape(curve(ring3((x - .022, n, .33), .085, 'x', 24), 1), col, 2.5)
def gears(A, x, n, z, turns):
    """Open side of the gearbox with its gears; turns: [(second, share)]."""
    go = lambda t: next(v0 + (v1 - v0) * (t - a) / (b - a) for (a, v0), (b, v1) in zip(turns, turns[1:]) if t <= b)
    A.add(face(x, n, z) + '<rect x="5" y="5" width="70" height="50" rx="4" fill="#39424a" stroke="#f3f5f7" stroke-width="2.500"/>')
    for gx, gy, r_, m, sg in ((24, 21, 12, 8, 1), (24, 41, 8, 12, -1), (56, 18, 8, 12, 1), (56, 38, 12, 8, -1)):
        A.add(f'<g fill="#aeb4e8" transform="translate({gx} {gy})">' + A.el(''.join(f'<rect x="-2.500" y="{-r_ - 2.5}" width="5" height="6" transform="rotate({k * 45})"/>' for k in range(8)) + f'<circle r="{r_}"/><circle r="3" fill="#39424a"/>', lambda t, m=m, sg=sg: {'transform': f'rotate({f(.01 + sg * 45 * m * 2 * go(t))}deg)'}, {'transform': 'rotate(0)'}, [t for t, _ in turns]) + '</g>')
    A.add('</g>')

def power_path():
    T = 12.5; W = [(2.5 * i, 2.5 * i + 2.5) for i in range(5)]; A = start('power-path', T, W, SYS); Z = .40; from_ = lambda t0: [(0, 0), (t0, 0), (T, 1)]
    engine(A, 1.25, room=lambda i: flash(A, i, 1.25))
    # far axle shaft, clutch, gearbox, propeller shaft, differential, near axle shaft
    A.add(cyl((C.RX, -.12, .33), .038, .62, 'n', '#aab3bb') + cyl((1.96, 0, Z), .05, 1.60, 'x', '#c4ccd3'))
    bars(A, (2.02, .03, Z), (3.44, .03, Z), 15, 60, from_(6.4))
    A.add(cyl((1.33, 0, Z), .20, .05, 'x', '#e08a3c')); r1 = curve(ring3((1.329, 0, Z), .20, 'x', 28), 1); A.move(f'<path d="{r1}" fill="#ffb35c" stroke="{DARK}" stroke-width="3"/>', lambda t: {'opacity': f(on(t, *W[0], T))}, {'opacity': '0'}, [0, 2.3, 2.5, T - .01])
    A.add(cyl((1.41, 0, Z), .21, .05, 'x', '#6b757e') + box(1.50, 1.95, -.16, .16, .20, .60, IRON)); gears(A, 1.52, .16, .56, from_(3))
    A.add(diff(C.RX - .02, 0)); A.add(cyl((C.RX, .80, .33), .038, .68, 'n', '#c4ccd3')); bars(A, (C.RX, .16, .345), (C.RX, .78, .345), 12, 50, from_(9.2)); 
    # the power, part by part, along the shafts
    d = run((1.24, .05, .66), (1.98, .05, .66), (2.06, .05, .52), (3.52, .05, .52), r=6); pts = [(1.24, .05, .66), (1.98, .05, .66), (2.06, .05, .52), (3.52, .05, .52)]; L = [0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(P(*a), P(*b)))
    c1 = 100 * math.dist(P(1.24, .05, .66), P(1.46, .05, .66)) / L[-1]; c2 = 100 * L[1] / L[-1]; stops = [(0, 0), (.5, 0), (2.3, c1), (2.8, c1), (4.8, c2), (5.3, c2), (7.6, 100), (T - .5, 100), (T, 100)]
    how = lambda t: next(a + (b - a) * (t - t0) / (t1 - t0) for (t0, a), (t1, b) in zip(stops, stops[1:]) if t <= t1); out = lambda t: 1 - ramp(t, T - .5, T - .1)
    for w, col in ((15, '#fff'), (10, GO)): A.move(f'<path d="{d}" pathLength="100" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="100 110" stroke-linejoin="round"/>', lambda t: {'stroke-dashoffset': f(100.5 - how(t)), 'opacity': f(out(t) * (t > .5))}, {'stroke-dashoffset': '0', 'opacity': '1'}, [t for t, _ in stops[:-1]] + [.501, T - .1])
    for n1, n2, i in ((.05, .95, 0), (-.05, -.95, 1)):
        q0, q1 = P(C.RX, n1, .52), P(C.RX, n2, .52); a_ = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0])); ln = math.dist(q0, q1)
        A.move(f'<g transform="translate({F(q0)}) rotate({a_:.1f})"><path d="M0 0H{ln - 18:.0f}" stroke="#fff" stroke-width="15"/><path d="M{ln - 24:.0f} -19L{ln + 8:.0f} 0L{ln - 24:.0f} 19Z" fill="{GO}" stroke="#fff" stroke-width="3"/><path d="M0 0H{ln - 18:.0f}" stroke="{GO}" stroke-width="10"/></g>', lambda t: {'opacity': f(ramp(t, 8.6, 9.4) * out(t))}, {'opacity': '1'}, [0, 8.6, 9, 9.4, T - .5, T - .1])
    rolling(A, C.RX, lambda t: -360 * 3 * max(0, t - 9.4) / 3.1, [0, 9.4, T]); rolling(A, C.FX, lambda t: -360 * 3 * max(0, t - 9.4) / 3.1, [0, 9.4, T])
    A.move(f'<path d="{curve(ring3((C.RX, .88, .325), .345, "n", 32), 1)}" fill="none" stroke="{GO}" stroke-width="9"/>', lambda t: {'opacity': f(ramp(t, 9.6, 10) * out(t))}, {'opacity': '1'}, [0, 9.6, 10, T - .5, T - .1])
    for v in ((1, 330, 50, (1.35, -.04, .58)), (2, 500, 478, (1.74, .16, .24)), (3, 620, 478, (2.6, .04, .37)), (4, 700, 44, (3.58, -.06, .42)), (5, 800, 470, (C.RX, .55, .30))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    save(A, W, (0, 20, 960, 484))

def transfer_case():
    global EZT
    T = 13.5; W = [(0, 4.5), (4.5, 9), (9, 13.5)]; D.MAIN = SYS; A = Anim('transfer-case', 960, 520, T); four = lambda t: on(t, 4.5, T, T)
    # the ground: tarred road, sand, mud
    gnd = curve([(.35, .78, 0), (1.2, 1.12, 0), (3.6, 1.25, 0), (4.6, 1.05, 0), (4.95, .3, 0), (4.8, -.9, 0), (1.5, -1.2, 0), (.1, -1.1, 0), (-.15, -.2, 0)], 1)
    A.move(f'<path d="{gnd}"/>', lambda t: {'fill': blend(blend('#c3cad0', '#eccf85', ramp(t, 4.4, 4.8)), '#a37850', ramp(t, 8.9, 9.3)) if t < T - .3 else blend('#a37850', '#c3cad0', ramp(t, T - .3, T - .02))}, {'fill': '#c3cad0'}, [0, 4.4, 4.6, 4.8, 8.9, 9.1, 9.3, T - .3, T - .15, T - .02])
    A.add(car().replace('#e6e9ec', 'rgba(0,0,0,.16)')); keep = EZT; EZT = 1.04; engine(A, 1.125, room=lambda i: flash(A, i, 1.125)); EZT = keep; Z = .42
    speed = [(0, 0), (4.5, 7), (9, 14), (T, 17)]; go = lambda t: next(a + (b - a) * (t - t0) / (t1 - t0) for (t0, a), (t1, b) in zip(speed, speed[1:]) if t <= t1); share = [(t, v / 17) for t, v in speed]; ts = [t for t, _ in speed]
    # rear half
    A.add(cyl((C.RX, -.12, .33), .038, .62, 'n', '#aab3bb') + cyl((2.30, 0, Z), .05, 1.26, 'x', '#c4ccd3')); bars(A, (2.4, .03, Z), (3.44, .03, Z), 15, 100, share)
    A.add(diff(C.RX - .02, 0) + cyl((C.RX, .80, .33), .038, .68, 'n', '#c4ccd3'))
    # gearbox, transfer case, front half
    A.add(cyl((1.27, 0, .52), .21, .10, 'x', '#6b757e') + box(1.38, 1.80, -.16, .16, .30, .70, IRON)); gears(A, 1.40, .16, .66, share)
    A.add(cyl((.95, .34, .30), .042, .92, 'x', '#c4ccd3')); still2 = [(0, 0), (4.5, 0), (9, .7), (T, 1)]; bars(A, (1.0, .37, .30), (1.86, .37, .30), 13, 70, still2)
    A.add(cyl((C.FX, .80, .33), .038, 1.0, 'n', '#aab3bb') + diff(C.FX - .02, .34) + box(1.84, 2.28, -.16, .44, .20, .72, SYS)); m = P(2.06, .44, .46)
    for i, q in enumerate(('2H', '4H', '4L')): D.show(A, f'<g transform="translate({m[0]:.0f} {m[1] + 12:.0f}) skewY(-14)">' + D.word(0, 0, q, 36, '#fff') + '</g>', W[i][0] + (.1 if i else -.5), W[i][1] + (.5 if i == 2 else 0), '1' if i == 1 else '0')
    # where the power goes
    back, fore = [run((2.28, .05, .56), (3.52, .05, .56))], [run((1.84, .40, .42), (1.02, .40, .42))]
    def arrow(x, n1, n2, vis, tt):
        q0, q1 = P(x, n1, .50), P(x, n2, .50); a_ = math.degrees(math.atan2(q1[1] - q0[1], q1[0] - q0[0])); ln = math.dist(q0, q1); g = f'<g transform="translate({F(q0)}) rotate({a_:.1f})"><path d="M0 0H{ln - 18:.0f}" stroke="#fff" stroke-width="15"/><path d="M{ln - 24:.0f} -19L{ln + 8:.0f} 0L{ln - 24:.0f} 19Z" fill="{GO}" stroke="#fff" stroke-width="3"/><path d="M0 0H{ln - 18:.0f}" stroke="{GO}" stroke-width="10"/></g>'
        A.move(g, lambda t: {'opacity': f(vis(t))}, {'opacity': '1'}, tt) if vis else A.add(g)
    line = lambda d: f'<path d="{d}" fill="none" stroke="#fff" stroke-width="16"/><path d="{d}" fill="none" stroke="{GO}" stroke-width="11"/>'; f4 = [0, 4.5, 4.7]
    for d in back: A.add(line(d)); D.dots(A, d, '#fff', 15, 60, lambda t: 1, ts, 5, prog=lambda t: go(t) / 17)
    for d in fore: A.move(line(d), lambda t: {'opacity': f(four(t))}, {'opacity': '1'}, f4); D.dots(A, d, '#fff', 15, 60, four, f4 + ts, 5, prog=lambda t: go(t) / 17)
    arrow(C.RX, .05, .95, None, 0); arrow(C.RX, -.05, -.95, None, 0); arrow(C.FX, .40, .95, four, f4); arrow(C.FX, .28, -.95, four, f4)
    for x in (C.RX, C.FX): rolling(A, x, lambda t: -360 * go(t) / 2, ts)
    halo = lambda x: f'<path d="{curve(ring3((x, .88, .325), .345, "n", 32), 1)}" fill="none" stroke="{GO}" stroke-width="10"/>'
    A.add(halo(C.RX)); A.move(halo(C.FX), lambda t: {'opacity': f(four(t))}, {'opacity': '1'}, f4)
    # the lever's three places
    for i, q in enumerate(('2H', '4H', '4L')):
        x = 60 + 112 * i; A.add(f'<rect x="{x - 32}" y="34" width="100" height="46" rx="12" fill="#fff" stroke="{SYS}" stroke-width="3"/>')
        D.lit(A, f'<rect x="{x - 32}" y="34" width="100" height="46" rx="12" fill="#e2e4f4" stroke="{SYS}" stroke-width="5"/>', *W[i], low=0, still='1' if i == 1 else '0'); A.add(D.word(x + 38, 66, q, 25, INK)); D.num(A, i + 1, x - 6, 57, *W[i])
    save(A, W, (0, 16, 960, 500))

def wheel_pose(x, n, deg, near):
    """A front wheel turned to the side by deg."""
    c, s_ = math.cos(math.radians(deg)), math.sin(math.radians(deg)); o = 1 if near else -1
    pt = lambda r, u, w: (x + r * math.cos(u) * c - w * s_, n + r * math.cos(u) * s_ + w * c, .325 + r * math.sin(u)); rg = lambda r, w: [pt(r, 2 * math.pi * i / 28, w) for i in range(28)]
    w1 = 0 if near else .2; h = hull([P(*q) for q in rg(.325, w1) + rg(.325, w1 - .2)])
    g = '<path d="M' + 'L'.join(F(q) for q in h) + f'Z" fill="#59636c" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/><path d="{curve(rg(.325, w1), 1)}" fill="#7d8790" stroke="{DARK}" stroke-width="2"/><path d="{curve(rg(.225, w1), 1)}" fill="#f4f6f8" stroke="{DARK}" stroke-width="2"/>'
    for k in range(5):
        a = math.radians(90 + 72 * k); g += f'<path d="{poly([pt(.05, a - .4, w1), pt(.20, a - .13, w1), pt(.20, a + .13, w1), pt(.05, a + .4, w1)])}" fill="#c9d0d6" stroke="#7d8790" stroke-width="1.500"/>'
    return g
def flip(A, draw, deg, poses):
    """Flip-book: shows draw(angle) for the pose nearest to deg(t)."""
    step = poses[1] - poses[0]; T = A.dur; ts = [T * i / 390 for i in range(391)]; near = lambda t: min(range(len(poses)), key=lambda i: abs(poses[i] - deg(t)))
    for i, a in enumerate(poses):
        cut = [(ts[j - 1], t) for j, t in enumerate(ts) if j and (near(t) == i) != (near(ts[j - 1]) == i)]; times = [0] + sorted({z for c_ in cut for z in c_}); 
        if any(near(t) == i for t in ts): A.move(draw(a), lambda t, i=i: {'opacity': '1' if near(t) == i else '0'}, {'opacity': '1' if i == len(poses) - 1 else '0'}, times)

def power_steering():
    T = 13; W = [(0, 3), (3, 6), (6, 9.5), (9.5, 13)]; OILS = '#e9b949'; D.MAIN = SYS; A = Anim('power-steering', 960, 520, T); out = lambda t: 1 - ramp(t, T - 1.1, T - .1)
    turn = lambda t: 26 * (ramp(t, 6.2, 8.6) - ramp(t, T - 1.1, T - .1)); tt = [0] + [6.2 + .2 * i for i in range(13)] + [T - 1.1 + .1 * i for i in range(11)]; poses = [2.6 * i for i in range(11)]
    A.add(car(front=False)); flip(A, lambda a: wheel_pose(C.FX, -.86, a, False), turn, poses)
    engine(A, 1.3, room=lambda i: flash(A, i, 1.3), front=False)
    # pump beside the engine, driven by the belt; the oil container above it
    pz, pn = .74, .40; A.add(cyl((.45, pn, pz), .10, .20, 'x', '#e4e6f3')); hi = curve(ring3((.449, pn, pz), .10, 'x', 28), 1); A.move(f'<path d="{hi}" fill="#ffc46b" stroke="{DARK}" stroke-width="3"/>', lambda t: {'opacity': f(on(t, *W[1], T))}, {'opacity': '0'}, [0, 3, 3.2, 5.8, 6])
    A.add(cyl((.41, 0, V(90)), .12, .04, 'x', '#7b858e') + face(.405, 0, V(90), 'x')); gx, gy, R, r = pn / U, -(pz - V(90)) / U, 23, 14; a = math.atan2(gy, gx); q = math.acos((R - r) / math.hypot(gx, gy)); X = lambda x, y, d, w: f'{f(x + d * math.cos(w))} {f(y + d * math.sin(w))}'
    belt = f'M{X(0, 0, R + 2, a - q)}L{X(gx, gy, r + 2, a - q)}A{r + 2} {r + 2} 0 0 1 {X(gx, gy, r + 2, a + q)}L{X(0, 0, R + 2, a + q)}A{R + 2} {R + 2} 0 1 1 {X(0, 0, R + 2, a - q)}Z'
    for x, y, rr, m in ((0, 0, R, 20), (gx, gy, r, 33)): A.move(f'<circle r="{rr}" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>' + ''.join(f'<path d="M0 {-rr * .35:.1f}V{-rr * .8:.1f}" transform="rotate({k * 60})" stroke="#fff" stroke-width="{rr * .16:.1f}"/>' for k in range(6)), lambda t, x=x, y=y, m=m: {'transform': at(x, y, .01 + 180 * m * t / T)}, {'transform': at(x, y)}, [0, T])
    A.move(f'<path d="{belt}" fill="none" stroke-width="8"/>', lambda t: {'stroke': blend('#23282e', '#e08a3c', on(t, *W[0], T))}, {'stroke': '#23282e'}, [0, 2.8, 3, T]); A.move(f'<path d="{belt}" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="3" stroke-dasharray="6 10"/>', lambda t: {'stroke-dashoffset': f(-16 * 110 * t / T)}, {'stroke-dashoffset': '0'}, [0, T]); A.add('</g>')
    suck = run((.55, pn, .98), (.55, pn, pz + .10)); press = run((.52, pn + .06, pz - .08), (.52, .52, .52), (.30, .52, .40), (.30, .36, .34), r=10); back = run((.30, -.34, .36), (.30, -.34, 1.18), (.55, -.10, 1.20), (.55, .30, 1.20), (.55, .38, 1.12), r=12)
    for d in (suck, press, back): pipe(A, d, 10, DARK)
    A.add(f'<path d="{suck}" fill="none" stroke="{OILS}" stroke-width="10"/>' + cyl((.55, pn, 1.16), .10, .20, 'z', '#ffffff', cap=DARK)); l0, l1 = P(.55, pn, 1.07), P(.55, pn, .97); A.add(f'<path d="M{F(l0)}L{F(l1)}" stroke="{OILS}" stroke-width="35"/>')
    # steering gear in front: a piston in a cylinder, moved by the oil; rods to both wheels; column from the steering wheel
    col = run((1.78, .36, .82), (1.30, .30, .52), (.34, .16, .33)); A.add(f'<path d="{col}" fill="none" stroke="{DARK}" stroke-width="12" stroke-linecap="round"/><path d="{col}" fill="none" stroke="#c4ccd3" stroke-width="7" stroke-linecap="round"/>')
    rx, zz, hw = .28, .33, 64; slide = lambda t: -20 * turn(t) / 26
    A.add(box(rx, rx + .10, -hw * U - .03, hw * U + .03, zz - .085, zz + .085, STEEL) + face(rx, 0, zz, 'x') + f'<rect x="{-hw}" y="-12" width="{2 * hw}" height="24" rx="3" fill="{OILS}" stroke="{DARK}" stroke-width="2"/>')
    A.move(f'<rect x="0" y="-11" width="100" height="22" fill="{HIGH}"/>', lambda t: {'transform': f'translate({f(slide(t) + 4)}px,0px) scale({f((hw - 5 - slide(t)) / 100)},1)', 'opacity': f(ramp(t, 5.7, 6.2) * (1 - ramp(t, T - 1.1, T - .4)))}, {'transform': 'translate(-16px,0px) scale(.75,1)', 'opacity': '1'}, sorted(tt + [5.7, 5.95, T - .4]))
    A.move(f'<path d="M-160 0H160" stroke="{DARK}" stroke-width="7"/><rect x="-5" y="-11" width="10" height="22" fill="#fff" stroke="{DARK}" stroke-width="2.500"/>', lambda t: {'transform': at(slide(t), 0)}, {'transform': at(-20, 0)}, tt); A.add('</g>')
    for n in (.80, -.80):         # arms from the rod to the wheels
        d = run((rx, n, zz), (.70, n, zz)); q0, q1 = P(rx, 0, zz), P(rx, U, zz)
        A.move(f'<path d="{d}" fill="none" stroke="{DARK}" stroke-width="8" stroke-linecap="round"/><circle cx="{P(rx, n, zz)[0]:.1f}" cy="{P(rx, n, zz)[1]:.1f}" r="7" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at((q1[0] - q0[0]) * slide(t), (q1[1] - q0[1]) * slide(t))}, {'transform': at((q1[0] - q0[0]) * -20, (q1[1] - q0[1]) * -20)}, tt)
    feed(A, press, 3.3, 5.8, HIGH, 10, n=34, gap=15, r=4.5); feed(A, back, 9.6, 11.4, OILS, 10, n=34, gap=15, r=4.5, dot='#7a5a10'); D.dots(A, suck, '#7a5a10', 14, 30, lambda t: on(t, 3, T, T), [0, 3, 3.2, T], 4.5)
    flip(A, lambda a: wheel_pose(C.FX, .87, a, True), turn, poses)
    # the steering wheel, large enough to follow
    sw = (1.80, .36, .86); q0 = P(*sw); u, v = P(1.80, .56, .86), P(1.87, .36, 1.04); A.add(f'<g transform="matrix({(u[0] - q0[0]) / 40:.4f} {(u[1] - q0[1]) / 40:.4f} {-(v[0] - q0[0]) / 40:.4f} {-(v[1] - q0[1]) / 40:.4f} {F(q0)})">')
    A.move(f'<circle r="36" fill="none" stroke="{SYS}" stroke-width="9"/><path d="M-34 2H34M0 2V34" stroke="{SYS}" stroke-width="8"/><circle r="9" fill="{SYS}"/><path d="M-6 -36H6" stroke="{AMBER}" stroke-width="10"/>', lambda t: {'transform': f'rotate({f(-4.2 * turn(t) + .01)}deg)'}, {'transform': 'rotate(-109)'}, tt); A.add('</g>')
    for v in ((1, 60, 150, (.46, -.10, .90)), (2, 400, 486, (.50, pn + .08, pz - .05)), (3, 130, 482, (.28, .10, .27)), (4, 190, 54, (.42, -.24, 1.19))): tag(A, v[0], v[1], v[2], W[v[0] - 1], v[3])
    save(A, W, (0, 10, 660, 500))

def engine_brake():
    T = 15; W = [(0, 4), (4, 9.5), (9.5, 15)]; A = closeup('engine-brake', T, W, SYS, 800, 470, 3150, .92, .66, 222, 250); HOT_, SM = '#c98f74', '#5b4a42'
    slow = lambda t: ramp(t, 4.6, 8.2) * (1 - ramp(t, 9, 9.8)) + ramp(t, 10.3, 13.8) * (1 - ramp(t, T - .6, T - .02)); N = 300; dt = T / N; acc = [0]
    for i in range(N): acc.append(acc[-1] + dt * (1.6 - 1.05 * slow((i + .5) * dt)))
    tot = acc[-1]; c = round(tot / 2) * 2 / tot; ph = lambda t: c * acc[min(N, round(t / dt))]; ts = [dt * i * 2 for i in range(N // 2 + 1)]
    hold = lambda t: ramp(t, 4.3, 4.8) - ramp(t, 9, 9.5); ht = [0, 4.3, 4.4, 4.55, 4.7, 4.8, 9, 9.15, 9.3, 9.5]; cut = lambda t: ramp(t, 9.8, 10) - ramp(t, T - .5, T - .3); ct = [9.8, 9.9, 10, T - .5, T - .4, T - .3]
    def gas(i):      # white, then smoke that is kept in, then clean air; fuel burns only without the engine brake
        q = (0, 1.5, .5, 1)[i]; fire = lambda t: max(0, 1 - ((ph(t) - q) % 2) / .5) * (1 - cut(t)) * (1 - hold(t))
        return (A.el(GAS, lambda t: {'fill': blend(blend('#ffffff', '#8d8480', hold(t)), '#cfe9f8', cut(t))}, {'fill': '#ffffff'}, sorted(ht + ct)) + A.el(GAS.replace('/>', ' fill="#ff9a3c"/>'), lambda t: {'opacity': f(fire(t))}, {'opacity': '1' if i in (0, 2) else '0'}, ts)
                + A.el(f'<path d="M0 -56L-10 -46M0 -56L-4 -44M0 -56L4 -44M0 -56L10 -46" stroke="{FUEL}" stroke-width="2.400" stroke-linecap="round" stroke-dasharray="2.500 2"/>', lambda t: {'opacity': f((fire(t) > .4) * 1)}, {'opacity': '1' if i in (0, 2) else '0'}, ts))
    engine(A, ph=lambda t: ph(t), room=gas)
    # fuel pipe and the four nozzles
    rail = run((.30, -.04, 1.08), (CX(3), -.04, 1.08)); A.add(f'<path d="{rail}" fill="none" stroke="{DARK}" stroke-width="15" stroke-linecap="round"/><path d="{rail}" fill="none" stroke="#eef1f3" stroke-width="9" stroke-linecap="round"/>')
    A.move(f'<path d="{rail}" fill="none" stroke="{FUEL}" stroke-width="9" stroke-linecap="round"/>', lambda t: {'opacity': f(1 - cut(t))}, {'opacity': '1'}, [0] + ct)
    for i in range(4): A.add(cyl((CX(i), -.04, 1.06), .024, .15, 'z', SYS, 2))
    # smoke pipes and the flap that can close them
    legs = [run((CX(i), .19, V(24)), (CX(i), .24, V(4)), (CX(i) + .07, .24, 1.0), (1.05, .24, 1.0), r=10) for i in range(4)]; big = run((1.0, .24, 1.0), (1.92, .24, 1.0)); w1, w2 = run((1.0, .24, 1.0), (1.46, .24, 1.0)), run((1.46, .24, 1.0), (1.90, .24, 1.0))
    for d, w in [(l, 14) for l in legs] + [(big, 34)]: A.add(f'<path d="{d}" fill="none" stroke="{DARK}" stroke-width="{w + 6}" stroke-linejoin="round"/>')
    for d, w in [(l, 14) for l in legs] + [(big, 34)]: A.add(f'<path d="{d}" fill="none" stroke="#eef1f3" stroke-width="{w}" stroke-linejoin="round"/>')
    for d, w, side in [(l, 14, 0) for l in legs] + [(w1, 34, 0), (w2, 34, 1)]:
        A.move(f'<path d="{d}" fill="none" stroke-width="{w}" stroke-linejoin="round"/>', lambda t, side=side: {'stroke': blend(blend(HOT_, '#eef1f3' if side else '#7a5748', hold(t)), '#cfe9f8', cut(t))}, {'stroke': HOT_}, sorted(ht + ct))
    prog = lambda t: ph(t if t < 4.8 else (4.8 if t < 9 else t - 4.2)) / ph(T - 4.2)
    for d in legs + [w1]: D.dots(A, d, SM, 17, 60, lambda t: 1 - cut(t), sorted(ts + ct), 6 if d != w1 else 9, prog=prog)
    D.dots(A, w2, SM, 17, 60, lambda t: (1 - hold(t)) * (1 - cut(t)), sorted(ts + ht + ct), 9, prog=prog)
    fl = P(1.46, .24, 1.0); A.move(f'<path d="M0 -19V19" stroke="{SYS}" stroke-width="10" stroke-linecap="round"/><circle r="7" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(fl[0], fl[1], 75 - 90 * hold(t) + .01)}, {'transform': at(fl[0], fl[1], 75)}, ht)
    x_ = P(1.72, .24, 1.0); D.show(A, f'<g transform="translate({x_[0]:.0f} {x_[1]:.0f}) scale(1.250)">{D.badge(0)}</g>', 4.9, 9); x_ = P(.42, -.04, 1.08); D.show(A, f'<g transform="translate({x_[0]:.0f} {x_[1]:.0f}) scale(1.250)">{D.badge(0)}</g>', 10, T - .3)
    A.add('<g transform="translate(76 34) scale(1.180)">')
    # speed gauge
    gx, gy = 484, 82; pt = lambda a, r: f'{f(gx + r * math.sin(math.radians(a)))} {f(gy - r * math.cos(math.radians(a)))}'
    A.add(f'<circle cx="{gx}" cy="{gy}" r="64" fill="#fff" stroke="{DARK}" stroke-width="6"/>' + ''.join(f'<path d="M{pt(a, 55)}L{pt(a, 45)}" stroke="{DARK}" stroke-width="4"/>' for a in range(-120, 121, 30)) + D.word(gx, gy + 46, 'km/h', 14))
    A.move(f'<path d="M0 10V-42" stroke="{RED}" stroke-width="6" stroke-linecap="round"/><circle r="8" fill="{DARK}"/>', lambda t: {'transform': at(gx, gy, 72.01 - 110 * slow(t))}, {'transform': at(gx, gy, -30)}, [0, 4.6] + [4.6 + .45 * i for i in range(1, 9)] + [9, 9.2, 9.4, 9.6, 9.8, 10.3] + [10.3 + .44 * i for i in range(1, 9)] + [T - .6, T - .4, T - .2, T - .02])
    A.add('</g><g transform="translate(262 166) scale(.880)">')
    # lorry going downhill; the road slides past at its speed
    A.add('<clipPath id="engine-brake-c"><rect x="222" y="160" width="368" height="130" rx="10"/></clipPath><g clip-path="url(#engine-brake-c)"><rect x="222" y="160" width="368" height="130" fill="#e6f1f8"/><g transform="translate(406 252) rotate(9)">')
    A.add(f'<rect x="-230" y="0" width="460" height="80" fill="{D.ASPHALT}"/>'); K = round(c * tot * 6.5); A.move(f'<path d="M-230 17H230" stroke="{AMBER}" stroke-width="5" stroke-dasharray="20 15"/>', lambda t: {'stroke-dashoffset': f(35 * K * ph(t) / ph(T))}, {'stroke-dashoffset': '0'}, ts)
    A.add(f'<rect x="-92" y="-70" width="118" height="56" rx="4" fill="#dfe3e6" stroke="#b9c0c6" stroke-width="3"/><path d="M-62 -68V-16M-32 -68V-16M-2 -68V-16" stroke="#b9c0c6" stroke-width="3"/><path d="M32 -14V-62H62L82 -36V-14Z" fill="{D.MAIN}"/><path d="M42 -54H59L72 -36H42Z" fill="#dcebf3"/><rect x="-94" y="-18" width="176" height="8" fill="{DARK}"/>')
    for x in (-68, -36, 58): A.move('<circle r="14" fill="#23282e"/><circle r="7" fill="#dfe3e6"/><path d="M0 -7V7M-7 0H7" stroke="#7b858e" stroke-width="3"/>', lambda t, x=x: {'transform': at(x, -13, .01 + 360 * ph(t))}, {'transform': at(x, -13)}, ts)
    A.add('</g></g></g>')
    tag(A, 1, 330, 440, W[0], (CX(3), EN, V(50))); tag(A, 2, 440, 44, W[1], (1.46, .24, 1.03)); tag(A, 3, 60, 60, W[2], (CX(0), -.04, 1.02))
    done(A, W)

# ── tire air and wear: three whole tires, seen at an angle ──
def tire_air():
    T = 12; W = [(0, 4), (4, 8), (8, 12)]; D.MAIN = SYS; A = Anim('tire-air', 780, 440, T); R = 94; a_, e_ = math.radians(40), math.radians(11)
    A.add('<rect x="6" y="232" width="768" height="202" rx="14" fill="#8f9aa4"/><path d="M6 262V246Q6 232 20 232H760Q774 232 774 246V262Z" fill="#a9b3bc"/>')
    ribs = [(-1, -.68), (-.58, -.24), (-.16, .16), (.24, .58), (.68, 1)]
    def one(i, cx):
        cy = 176; hw = (.44, .37, .41)[i]; crown = (lambda t: 1 - .015 * t ** 4, lambda t: 1 - .15 * t * t, lambda t: 1 - .015 * t ** 4)[i]; floor = (-.80, -.985, -.955)[i]; wk = lambda t: on(t, *W[i], T)
        S_ = lambda x, n, z: (cx + R * (x * math.sin(a_) + n * math.cos(a_)), cy - R * (z * math.cos(e_) + math.sin(e_) * (x * math.cos(a_) - n * math.sin(a_))))
        def tr(th, t):                               # a point of the tread: th around the tire, t across it (-1 to 1)
            r = crown(t); x, z = r * math.cos(th), r * math.sin(th)
            if z < floor: z = floor + (.05 * (1 - t * t) if i == 0 else 0); x *= 1.06 if i == 0 else 1
            return S_(x, hw * t, z)
        def side(th, out):                           # the sidewall bulges, most where a soft tire is squeezed
            r = .86; x, z = r * math.cos(th), max(floor + .10, r * math.sin(th)); squeeze = max(0, -math.sin(th)) ** 6 * (.20 if i == 0 else .04); return S_(x * (1 + squeeze * .4), out * (hw + .07 + squeeze), z)
        ang = [math.radians(q) for q in range(0, 360, 6)]
        h = hull([tr(q, t) for q in ang for t in (-1, -.5, 0, .5, 1)] + [side(q, o) for q in ang for o in (1, -1)])
        A.add(f'<ellipse cx="{cx - 4}" cy="{S_(0, 0, floor)[1] + 5:.0f}" rx="{R * .98:.0f}" ry="17" fill="#000" opacity=".28"/><path d="M' + 'L'.join(F(q) for q in h) + f'Z" fill="#20252a" stroke="#14181b" stroke-width="3" stroke-linejoin="round"/>')
        def patch(q0, q1, t0, t1):
            n_ = max(1, round((q1 - q0) / .12)); pts = [tr(q0 + (q1 - q0) * k / n_, t0) for k in range(n_ + 1)] + [tr(q1 + (q0 - q1) * k / n_, t1) for k in range(n_ + 1)]
            return pts, sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(pts, pts[1:] + pts[:1]))
        bald = ((0, 4), (2,), ())[i]; seg = math.radians(15)
        blocks = lambda shift: ''.join('M' + 'L'.join(F(q) for q in pts) + 'Z' for k in range(24) for j, (t0, t1) in enumerate(ribs) if j not in bald for pts, ar in [patch(seg * (k + shift + (j % 2) * .5), seg * (k + shift + (j % 2) * .5 + .8), t0, t1)] if ar < -1)
        # three pictures of the tread one after another: it rolls
        for k in range(3):
            c = f'tire-air-r{i}{k}'; on_, off = f'{100 * k / 3:.2f}%', f'{100 * (k + 1) / 3:.2f}%'
            fr = (f'0%{{opacity:0}}' if k else '') + f'{on_}{{opacity:1}}{off}{{opacity:0}}' + ('100%{opacity:0}' if k < 2 else '')
            A.css.append(f'.{c}{{animation:{c} .6s step-end infinite}}@keyframes {c}{{{fr}}}'); A.add(f'<path class="{c}" opacity="{0 if k else 1}" d="{blocks(k / 3)}" fill="#66717b"/>')
        strip = lambda js: ''.join('M' + 'L'.join(F(q) for q in pts) + 'Z' for j in js for k in range(48) for pts, ar in [patch(seg / 2 * k, seg / 2 * (k + 1.06), *ribs[j])] if ar < -1)
        if bald: A.add(f'<path d="{strip(bald)}" fill="#a8736c"/>')      # worn smooth
        col = D.OK if i == 2 else D.NO; ts = [0, W[i][0], W[i][0] + .2] + [W[i][0] + .4 + .2 * z for z in range(17)] + [W[i][1]]
        A.move(f'<path d="{strip(bald or range(5))}" fill="{col}"/>', lambda t: {'opacity': f((.75 if bald else .42) * wk(t) * (.75 + .25 * math.cos(2 * math.pi * t / .8)))}, {'opacity': '.6' if bald else '.35'}, sorted({min(T, t) for t in ts}))
        # sidewall and rim on our side
        ring_ = lambda r, n, k=40: 'M' + 'L'.join(F(S_(r * math.cos(2 * math.pi * q / k), n, max(floor + (1 - r) * .75, r * math.sin(2 * math.pi * q / k)))) for q in range(k)) + 'Z'
        wall = 'M' + 'L'.join(F(tr(q, 1)) for q in ang) + 'Z'
        A.add(f'<path d="{wall}" fill="#2d343a" stroke="#14181b" stroke-width="2.500" stroke-linejoin="round"/><path d="{ring_(.86, hw + .05)}" fill="none" stroke="#4a545d" stroke-width="4"/><path d="{ring_(.72, hw + .04)}" fill="none" stroke="#454e57" stroke-width="2"/>')
        o, u, v = S_(0, hw + .02, 0), S_(.01, hw + .02, 0), S_(0, hw + .02, -.01); A.add(f'<g transform="matrix({u[0] - o[0]:.4f} {u[1] - o[1]:.4f} {v[0] - o[0]:.4f} {v[1] - o[1]:.4f} {F(o)})"><circle r="60" fill="#dfe4e8" stroke="#14181b" stroke-width="3"/><circle r="52" fill="#4b555e"/>')
        A.add(spin(A, ''.join(f'<path d="M-9 -8L-14 -53H14L9 -8Z" transform="rotate({72 * k})" fill="#e9edf0" stroke="#8b949c" stroke-width="1.500"/>' for k in range(5)) + '<circle r="15" fill="#f8fafb" stroke="#8b949c" stroke-width="2"/>' + ''.join(f'<circle cy="-9" r="2.200" fill="#6b757e" transform="rotate({72 * k + 36})"/>' for k in range(5)), lambda t: {'transform': f'rotate({f(-360 * t / 14.4)}deg)'}, 14.4, 1) + '</g>')
        # the print it leaves on the road: dark = pressed hard, pale = hardly touches
        x0, y0, w_, h_ = cx - 74, 318, 148, 84; A.add(f'<rect x="{x0 - 12}" y="{y0 - 10}" width="{w_ + 24}" height="{h_ + 20}" rx="12" fill="#f3f5f7"/>')
        for j, (t0, t1) in enumerate(ribs):
            press = ((1, .25, .1, .25, 1), (.05, .35, 1, .35, .05), (.8,) * 5)[i][j]; long_ = ((1, .8, .7, .8, 1), (.45, .8, 1, .8, .45), (1,) * 5)[i][j]; xa, xb = x0 + w_ * (t0 + 1) / 2, x0 + w_ * (t1 + 1) / 2; hh = h_ * long_
            A.add(''.join(f'<rect x="{xa:.1f}" y="{y0 + (h_ - hh) / 2 + hh * k / 5 + 1.5:.1f}" width="{xb - xa:.1f}" height="{hh / 5 - 3:.1f}" rx="2" fill="{blend("#d5dbe0", "#2d343a", press)}"/>' for k in range(5)))
            if press > .7: A.move(f'<rect x="{xa - 2:.1f}" y="{y0 + (h_ - hh) / 2 - 1:.1f}" width="{xb - xa + 4:.1f}" height="{hh + 2:.1f}" rx="4" fill="{col}"/>', lambda t: {'opacity': f(.8 * wk(t))}, {'opacity': '.6'}, [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]])
        # gauge and verdict
        gx, gy = cx + 82, 42; na = (-85, 85, 0)[i]; A.add(f'<circle cx="{gx}" cy="{gy}" r="34" fill="#fff" stroke="{DARK}" stroke-width="5"/><path d="M{gx - 9.8:.1f} {gy - 22.5:.1f}A24.500 24.500 0 0 1 {gx + 9.8:.1f} {gy - 22.5:.1f}" fill="none" stroke="{D.OK}" stroke-width="8"/><path d="M{gx - 24} {gy}h7M{gx + 17} {gy}h7" stroke="{DARK}" stroke-width="3"/>')
        A.move(f'<path d="M0 6V-22" stroke="{RED}" stroke-width="5" stroke-linecap="round"/><circle r="5" fill="{DARK}"/>', lambda t: {'transform': at(gx, gy, na + .01 + 2.5 * math.sin(2 * math.pi * t / .75))}, {'transform': at(gx, gy, na)}, [.1875 * z for z in range(65)])
        D.show(A, f'<g transform="translate({cx + 92} 304) scale(1.200)">{D.badge(i == 2)}</g>', W[i][0] + .5, W[i][1], '1'); big_num(A, i + 1, cx - 96, 36, W[i])
    for i, cx in enumerate((136, 390, 644)): one(i, cx)
    A.steps(W); A.save()

def carburettor():
    """Left: where it sits on the engine, and the pedal. Right: the carburettor cut open.
    0-4 cold start: the choke shuts off most of the air, the engine starts, the choke opens. 4-8 the float lets petrol in and stops it.
    8-12 the narrow place sprays petrol into the air. 12-16 the pedal opens the throttle and the engine speeds up."""
    T = 16; W = [(4 * i, 4 * i + 4) for i in range(4)]; A = closeup('carburettor', T, W, ENGC, 830, 520, 2750, .83, .66, 172, 196); BLUE_, MIX = '#3f9fdc', '#f08c1e'
    press = lambda t: ramp(t, 12.5, 13.3) - ramp(t, 15.1, 15.7); pt = [0, 12.5, 12.7, 12.9, 13.1, 13.3, 15.1, 15.25, 15.4, 15.55, 15.7]
    N = 320; dt = T / N; acc = [0]
    for k in range(N): u = (k + .5) * dt; acc.append(acc[-1] + dt * (.22 + .23 * ramp(u, 1.8, 2.4) + .75 * press(u)))
    c = round(acc[-1] / 2) * 2 / acc[-1]; ph = lambda t: c * acc[min(N, round(t / dt))]; ts = [dt * 2 * k for k in range(N // 2 + 1)]
    def fire(i):
        q = (0, 1.5, .5, 1)[i]; return A.el(GAS.replace('/>', ' fill="#ff9a3c"/>'), lambda t: {'opacity': f((t > 2) * max(0, 1 - ((ph(t) - q) % 2) / .5))}, {'opacity': '1' if i in (0, 2) else '0'}, ts)
    engine(A, ph=ph, room=fire)
    A.add(cyl((.83, .0, 1.10), .075, .20, 'z', '#c9a24a') + cyl((.83, .0, 1.23), .20, .12, 'z', '#f7efdd', cap='#7b858e'))
    # from the engine to the large view
    e = P(.83, .06, 1.02); L = 368; A.add(f'<circle cx="{e[0]:.0f}" cy="{e[1]:.0f}" r="30" fill="none" stroke="#fff" stroke-width="8"/><circle cx="{e[0]:.0f}" cy="{e[1]:.0f}" r="30" fill="none" stroke="{ENGC}" stroke-width="4"/><path d="M{e[0] + 16:.0f} {e[1] - 25:.0f}L{L} 26M{e[0] + 16:.0f} {e[1] + 25:.0f}L{L} 494" stroke="{ENGC}" stroke-width="2.500" stroke-dasharray="7 6"/>')
    A.add(f'<rect x="{L}" y="8" width="454" height="504" rx="18" fill="#fffdf8" stroke="{ENGC}" stroke-width="4"/>'); X, B = 520, '#c3a25a'
    # the casting: body, flanges with bolts, petrol bowl with its lid
    A.add(f'<path d="M448 92H592V196H616V178H776V332H616V318H592V384H448Z" fill="{B}" stroke="{DARK}" stroke-width="4" stroke-linejoin="round"/><path d="M456 98V378" stroke="#e6cf96" stroke-width="6" stroke-linecap="round"/><path d="M584 98V190M584 324V378" stroke="#9d7f3c" stroke-width="5"/>')
    A.add(f'<path d="M462 402H578V512H462Z" fill="{IRON}" stroke="{DARK}" stroke-width="4"/>' + ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="16" rx="4" fill="{col}" stroke="{DARK}" stroke-width="3.500"/>' for x, y, w, col in ((430, 80, 180, B), (430, 374, 180, B), (430, 390, 180, IRON), (608, 166, 176, B)))
          + ''.join(f'<rect x="{x - 8}" y="{y}" width="16" height="9" rx="2" fill="#5d666e" stroke="{DARK}" stroke-width="2"/>' for x, y in ((444, 72), (596, 72), (444, 366), (596, 366), (626, 158), (766, 158))))
    thr = f'M{X - 52} 80V160C{X - 52} 190 {X - 22} 196 {X - 22} 218V236C{X - 22} 262 {X - 52} 270 {X - 52} 306V512H{X + 52}V306C{X + 52} 270 {X + 22} 262 {X + 22} 236V218C{X + 22} 196 {X + 52} 190 {X + 52} 160V80Z'
    A.add(f'<path d="{thr}" fill="#e9f5fc" stroke="{DARK}" stroke-width="3.500"/><clipPath id="carb-t"><path d="{thr}"/></clipPath>')
    # the round air filter on top
    A.add(f'<rect x="410" y="34" width="220" height="44" rx="8" fill="#f7efdd" stroke="{DARK}" stroke-width="4"/>' + ''.join(f'<path d="M{x} 39V73" stroke="#c9b27c" stroke-width="5"/>' for x in range(424, 622, 14)) + f'<rect x="{X - 50}" y="40" width="100" height="42" fill="#e9f5fc"/><rect x="398" y="22" width="244" height="14" rx="6" fill="#59636c" stroke="{DARK}" stroke-width="3"/>')
    air = lambda t: .3 + .7 * ramp(t, 3, 3.9) if t < 15.5 else 1 - .7 * ramp(t, 15.5, 16)
    for x, sg in ((388, 1), (652, -1)): A.move(f'<path d="M{-14 * sg} 0H{8 * sg}" stroke="{BLUE_}" stroke-width="9"/><path d="M{4 * sg} -13L{22 * sg} 0L{4 * sg} 13Z" fill="{BLUE_}"/>', lambda t, x=x, sg=sg: {'transform': at(x + 5 * sg * math.sin(2 * math.pi * t), 56), 'opacity': f(air(t))}, {'transform': at(x, 56), 'opacity': '1'}, [.125 * k for k in range(129)])
    # petrol bowl: level, float and needle valve
    lv = lambda t: 24 * (ramp(t, 4.1, 5.1) - ramp(t, 5.5, 7.1)); lt = [0] + [4.1 + .2 * k for k in range(6)] + [5.5 + .2 * k for k in range(9)]; open_ = lambda t: ramp(t, 4.7, 5.1) - ramp(t, 6.7, 7.1); ot = [0, 4.7, 4.9, 5.1, 6.7, 6.9, 7.1]
    A.add(f'<rect x="630" y="192" width="132" height="126" rx="6" fill="#f3f6f8" stroke="{DARK}" stroke-width="3.500"/><clipPath id="carb-b"><rect x="632" y="194" width="128" height="122" rx="5"/></clipPath><g clip-path="url(#carb-b)">')
    A.move(f'<path d="M628 0q17 -5 34 0t34 0 34 0 34 0V120H628Z" fill="{FUEL}"/>', lambda t: {'transform': at(0, 244 + lv(t))}, {'transform': at(0, 244)}, lt); A.add('</g>')
    inlet = 'M822 136H716V186'; A.add(f'<path d="{inlet}" fill="none" stroke="{DARK}" stroke-width="18" stroke-linejoin="round"/><path d="{inlet}" fill="none" stroke="{FUEL}" stroke-width="11" stroke-linejoin="round"/>')
    A.move(f'<path d="M716 188V262" stroke="{FUEL}" stroke-width="9" stroke-linecap="round" stroke-dasharray="14 5"/>', lambda t: {'opacity': f(open_(t)), 'stroke-dashoffset': f(-19 * 3 * t)}, {'opacity': '0', 'stroke-dashoffset': '0'}, sorted(ot + [T])); D.dots(A, inlet, '#fff', 14, 40, open_, ot, 5, '0')
    A.move(f'<path d="M716 184L707 198V212H725V198Z" fill="#5d666e" stroke="{DARK}" stroke-width="2"/>', lambda t: {'transform': at(0, .5 * lv(t))}, {'transform': at(0, 0)}, lt)
    A.move(f'<path d="M716 212V226M676 232H720" stroke="{DARK}" stroke-width="5" stroke-linecap="round"/><rect x="642" y="222" width="66" height="34" rx="12" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': at(0, .5 * lv(t) if t < 0 else .85 * lv(t)), 'fill': blend('#ffffff', '#ffd9a0', on(t, *W[1], T))}, {'transform': at(0, 0), 'fill': '#ffffff'}, sorted(lt + [4, 4.2, 7.8, 8]))
    D.show(A, f'<g transform="translate(790 206)">{D.badge(1)}</g>', 7.1, 8)
    # the passage from the bowl to the nozzle in the narrow place
    jet = f'M634 300H604V227H{X + 6}'; A.add(f'<path d="{jet}" fill="none" stroke="{DARK}" stroke-width="15" stroke-linejoin="round"/><path d="{jet}" fill="none" stroke="{FUEL}" stroke-width="8" stroke-linejoin="round"/>'); D.dots(A, jet, '#fff', 13, 60, lambda t: .9, None, 4)
    # air, spray and mixture inside the throat
    A.add('<g clip-path="url(#carb-t)">'); run_ = lambda t: ph(t) / ph(T)
    for dx in (-40, -20, 0, 20, 40):
        side_ = abs(dx) == 40; D.dots(A, f'M{X + dx} 60V160C{X + dx} 196 {X + dx * .4:.0f} 196 {X + dx * .4:.0f} 226', BLUE_, 20, 50, (lambda t: 1) if side_ else (lambda t: max(0, (air(t) - .3) / .7)), [0, 3, 3.3, 3.6, 3.9, 15.5, 15.75, 15.99] + ts[::2], 8, prog=run_)
    for q, dx in enumerate((-42, -24, -8, 8, 24, 42)):
        edge = abs(dx) == 42; vis = (lambda t: 1) if edge else (lambda t: .25 + .75 * max(press(t), 0)); d = f'M{X + dx * .4:.0f} 236C{X + dx * .4:.0f} 268 {X + dx} 272 {X + dx} 306V512'
        D.dots(A, d, MIX if q % 2 else BLUE_, 20, 50, vis, pt + ts[::2], 9 if q % 2 else 7, prog=lambda t, q=q: run_(t) + q * .006)
    more = lambda t: .45 + .55 * max(on(t, *W[2], T), press(t), 1 - air(t))
    for q in range(9):
        g = math.radians(-52 + 13 * q); far = (52, 74, 62)[q % 3]
        def mist(t, g=g, far=far, q=q):
            k = (t / .8 + q * .37) % 1; r = 6 + far * k; return {'transform': at(X + r * math.sin(g) * (.4 + .6 * k), 230 + r * math.cos(g)), 'opacity': f(more(t) * min(1, 6 * k) * (1 - k))}
        A.move(f'<circle r="5" fill="{FUEL}" stroke="#c87800" stroke-width="1.200"/>', mist, {'transform': at(X + far * .6 * math.sin(g), 230 + far * .6 * math.cos(g)), 'opacity': '1'}, sorted({min(T, .8 * (k_ - q * .37 % 1) + .8 * z) for k_ in range(0, 22) for z in (.001, .15, .4, .7, .999) if 0 < .8 * (k_ - q * .37 % 1) + .8 * z < T} | {0, 8, 8.2, 11.8, 12}))
    A.add('</g>' + f'<path d="M{X + 14} 219L{X - 4} 227L{X + 14} 235Z" fill="{FUEL}" stroke="{DARK}" stroke-width="2.500" stroke-linejoin="round"/>')
    # the two flaps
    ch = lambda t: 8 + 76 * ramp(t, 3, 3.9) if t < 15.5 else 84 - 76 * ramp(t, 15.5, 16); th = lambda t: 14 + 70 * press(t)
    flap = f'<rect x="-49" y="-5.500" width="98" height="11" rx="4" fill="{ENGC}" stroke="{DARK}" stroke-width="2.500"/><circle r="9" fill="#fff" stroke="{DARK}" stroke-width="4"/>'
    A.move(flap, lambda t: {'transform': at(X, 128, ch(t))}, {'transform': at(X, 128, 84)}, [0, 3, 3.2, 3.4, 3.6, 3.8, 3.9, 15.5, 15.65, 15.8, 15.99])
    # pedal, foot and cable to the lever of the lower flap
    HX, HY, LEN = 96, 482, 150; ped = lambda t: -46 + 26 * press(t); arm = lambda t: 200 - 46 * press(t)
    tip = lambda t: (HX + LEN * math.cos(math.radians(ped(t))), HY + LEN * math.sin(math.radians(ped(t)))); end = lambda t: (X + 118 * math.cos(math.radians(arm(t))), 336 + 118 * math.sin(math.radians(arm(t))))
    def cable(t): (a, b), (u, v) = tip(t), end(t); return {'transform': f'translate({f(a)}px,{f(b)}px) rotate({f(math.degrees(math.atan2(v - b, u - a)))}deg) scale({f(math.dist((a, b), (u, v)) / 100)},1)'}
    A.move('<path d="M0 0H100" stroke="#fff" stroke-width="9"/><path d="M0 0H100" stroke="#59636c" stroke-width="5"/>', cable, cable(0), pt)
    A.move(f'<path d="M0 0H118" stroke="{DARK}" stroke-width="13" stroke-linecap="round"/><path d="M4 0H116" stroke="{ENGC}" stroke-width="6" stroke-linecap="round"/><circle cx="118" r="8" fill="#fff" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': at(X, 336, arm(t))}, {'transform': at(X, 336, 200)}, pt)
    A.move(flap, lambda t: {'transform': at(X, 336, th(t))}, {'transform': at(X, 336, 14)}, pt)
    A.add(f'<path d="M20 494H330" stroke="{DARK}" stroke-width="8" stroke-linecap="round"/>')
    A.move(f'<rect x="-4" y="-7" width="{LEN + 8}" height="14" rx="5" fill="{DARK}"/>' + ''.join(f'<path d="M{x} -6V6" stroke="#8b949c" stroke-width="4"/>' for x in range(40, LEN, 16)) + '<path d="M-16 -13H126Q142 -14 138 -28Q130 -46 98 -52Q66 -58 56 -96H-8Q-18 -52 -16 -13Z" fill="#8a5a3c"/><path d="M-18 -16H130Q142 -18 139 -8H-18Z" fill="#33251c"/><path d="M62 -84L80 -70M68 -70L88 -60" stroke="#e8d9c8" stroke-width="4" stroke-linecap="round"/>', lambda t: {'transform': at(HX, HY, ped(t))}, {'transform': at(HX, HY, -46)}, pt)
    # cold: a snowflake while the choke is shut; which part is at work: a ring round it
    A.move('<path d="M0 -20V20M-17 -10L17 10M-17 10L17 -10M-6 -17L0 -11L6 -17M-6 17L0 11L6 17" stroke="#3f9fdc" stroke-width="4" stroke-linecap="round" fill="none"/>', lambda t: {'transform': at(404, 176, 12 * t), 'opacity': f(1 - ramp(t, 3, 3.6))}, {'transform': at(404, 176), 'opacity': '0'}, [0, 3, 3.3, 3.6, T])
    pulse = lambda t: .6 + .4 * math.cos(2 * math.pi * t / .8)
    for i, g in enumerate((f'<ellipse cx="{X}" cy="128" rx="72" ry="40"/>', '<rect x="600" y="150" width="192" height="192" rx="20"/>', f'<ellipse cx="{X}" cy="230" rx="66" ry="42"/>', f'<ellipse cx="{X}" cy="336" rx="72" ry="42"/>')):
        a, b = W[i]; A.move(f'<g fill="none" stroke="#e2461f" stroke-width="6">{g}</g>', lambda t, a=a, b=b: {'opacity': f(on(t, a, b, T) * pulse(t))}, {'opacity': '1' if i == 2 else '0'}, sorted({0, a, b} | {a + .1 * k for k in range(41)}))
    for n, x, y, tx, ty in ((1, 414, 128, X - 50, 128), (2, 718, 372, 690, 312), (3, 414, 236, X - 24, 230), (4, 640, 396, X + 44, 344)):
        k = 24 / math.dist((x, y), (tx, ty)); A.add(f'<path d="M{x + (tx - x) * k:.0f} {y + (ty - y) * k:.0f}L{tx} {ty}" stroke="#fff" stroke-width="6"/><path d="M{x + (tx - x) * k:.0f} {y + (ty - y) * k:.0f}L{tx} {ty}" stroke="{ENGC}" stroke-width="2.500"/><circle cx="{tx}" cy="{ty}" r="4.500" fill="{ENGC}" stroke="#fff" stroke-width="1.500"/>'); big_num(A, n, x, y, W[n - 1])
    done(A, W)

def taking_in():
    """The driver's own view. 1 light, music and coffee all reach the senses; 2 only the red light is kept; 3 it means stop, and the car stops."""
    T = 12; W = [(0, 4), (4, 8), (8, 12)]; D.MAIN = M = '#2a62a3'; A = Anim('taking-in', 800, 460, T); VX, VY, FO = 400, 142, 300
    way = lambda t: 4.8 * t / 8.2 if t < 8.2 else 4.8 + .585 * (1 - (1 - min(1, (t - 8.2) / 2)) ** 2); ts = [.25 * k for k in range(42)] + [T]
    only = lambda t: 1 - .85 * (ramp(t, 4.2, 4.9) - ramp(t, T - .35, T - .02)); ot = [0, 4.2, 4.4, 4.65, 4.9, T - .35, T - .02]; new = lambda t: 1 - ramp(t, T - .35, T - .05) + (ramp(t, T - .04, T) if t > T - .04 else 0)
    def far(z, inner, x=0, times=ts, extra=None):      # something standing z metres away: it grows as we drive towards it. inner is drawn at 100 px per metre
        def fn(t):
            k = FO / max(.6, z - way(t)); r = {'transform': f'translate({f(VX + x * k)}px,{f(VY + 1.25 * k)}px) scale({f(k / 100) if k / 100 > .1 else f"{k / 100:.4f}"})'}
            if extra: r['opacity'] = f(extra(t))
            return r
        still = fn(10.5); still.update({'opacity': '1'} if extra else {}); A.move(inner, fn, still, times)
    screen = 'M44 26Q400 -6 756 26Q776 28 780 50L796 250Q400 222 4 250L20 50Q24 28 44 26Z'
    A.add(f'<clipPath id="taking-in-w"><path d="{screen}"/></clipPath><g clip-path="url(#taking-in-w)"><rect width="800" height="260" fill="#cfe6f5"/><path d="M0 142H800V260H0Z" fill="#b9d3a8"/>')
    for x, y, w, c_ in ((40, 74, 70, '#b7c4cf'), (120, 96, 54, '#c6d1da'), (560, 84, 60, '#c1ccd6'), (636, 60, 74, '#b4c1cd'), (724, 90, 60, '#c6d1da')): A.add(f'<rect x="{x}" y="{y}" width="{w}" height="{142 - y}" fill="{c_}"/>' + ''.join(f'<rect x="{x + 9 + 16 * a}" y="{y + 9 + 15 * b}" width="8" height="8" fill="#e8eff5"/>' for a in range((w - 10) // 16) for b in range((142 - y - 8) // 15)))
    A.add(f'<path d="M{VX - 6} {VY}H{VX + 6}L{VX + 640} 420H{VX - 640}Z" fill="#434c55"/><path d="M{VX - 6} {VY}L{VX - 640} 420H{VX - 610}ZM{VX + 6} {VY}L{VX + 640} 420H{VX + 610}Z" fill="#e6ebef"/>')
    gz = lambda z0, x0, x1, a, b: 'M' + 'L'.join(f'{f(100 * x * z0 / q)} {f(125 * z0 / q - 125)}' for x, q in ((x0, z0 + a), (x1, z0 + a), (x1, z0 + b), (x0, z0 + b))) + 'Z'
    for z in (3.2, 5, 6.8, 8.6): far(z, f'<path d="{gz(z, -.07, .07, 0, .8)}" fill="#fff"/>', extra=lambda t, z=z: ramp(z - way(t), .75, 1))
    Z = 11.3                                            # the crossing with its stop line
    far(Z, f'<path d="{gz(Z, -2.4, 2.4, -.55, -.35)}" fill="#fff"/>' + ''.join(f'<path d="{gz(Z, -2.3 + .66 * k, -1.93 + .66 * k, 0, 1.3)}" fill="#fff"/>' for k in range(7)))
    # a coffee house on the left, a red light on the right
    far(10.6, f'<path d="M-150 0V-240H150V0Z" fill="#f3ead9" stroke="{DARK}" stroke-width="7"/><path d="M-164 -186H164L146 -140H-146Z" fill="#c9572f"/><path d="M-100 -186V-140M-34 -186V-140M34 -186V-140M100 -186V-140" stroke="#fff" stroke-width="16"/><rect x="-120" y="-112" width="110" height="80" fill="#9cc3da"/><rect x="24" y="-118" width="70" height="118" fill="#7a5748"/><circle cy="-246" r="62" fill="#fff" stroke="{DARK}" stroke-width="7"/><path d="M-30 -256H18V-228Q18 -212 2 -212H-14Q-30 -212 -30 -228Z" fill="#7a5748"/><path d="M18 -250q18 0 18 12t-18 12" fill="none" stroke="#7a5748" stroke-width="7"/><path d="M-18 -266q-9 -10 0 -20M4 -266q-9 -10 0 -20" fill="none" stroke="#7a5748" stroke-width="6" stroke-linecap="round"/>', -4.1, sorted(set(ts + ot)), only)
    far(11.0, f'<rect x="-9" y="-190" width="18" height="190" fill="#6b757e"/><rect x="-46" y="-306" width="92" height="212" rx="24" fill="{INK}" stroke="#fff" stroke-width="7"/><circle cy="-260" r="46" fill="#ff3b30" opacity=".35"/><circle cy="-260" r="28" fill="#ff3b30"/><circle cy="-200" r="28" fill="#3a4149"/><circle cy="-140" r="28" fill="#3a4149"/>', 2.55)
    lamp = lambda t: (VX + 2.55 * FO / (11 - way(t)), VY + (1.25 - 2.05) * FO / (11 - way(t)), FO / (11 - way(t)))
    ring_t = sorted(set([t for t in ts if t >= 4.2] + [0, 4.2, 4.5, T - .3, T - .05]))
    A.move(f'<ellipse rx="92" ry="138" fill="none" stroke="#fff" stroke-width="26"/><ellipse rx="92" ry="138" fill="none" stroke="#e2461f" stroke-width="15"/>', lambda t: {'transform': f'translate({f(lamp(t)[0])}px,{f(lamp(t)[1] + .1 * lamp(t)[2])}px) scale({f(max(.35, lamp(t)[2] / 100))})', 'opacity': f(ramp(t, 4.2, 4.5) * (1 - ramp(t, T - .3, T - .05)))}, {'transform': f'translate({f(lamp(10.5)[0])}px,{f(lamp(10.5)[1])}px) scale({f(lamp(10.5)[2] / 100)})', 'opacity': '1'}, ring_t)
    A.add('</g>')
    A.add(f'<path d="{screen}" fill="none" stroke="#2d343a" stroke-width="12"/><path d="M344 12H456Q462 12 460 22L454 44Q452 50 444 50H356Q348 50 346 44L340 22Q338 12 344 12Z" fill="#39424a" stroke="#20262b" stroke-width="3"/><path d="M350 18H450L445 43H355Z" fill="#a9c6d8"/>')
    # dashboard: speed, radio, what it means
    A.add('<path d="M0 252Q400 222 800 252V460H0Z" fill="#434c55"/><path d="M0 252Q400 222 800 252V270Q400 240 0 270Z" fill="#59636c"/><path d="M96 330Q190 236 284 330V400H96Z" fill="#2d343a"/>')
    gx, gy = 190, 338; sp = lambda t: 1 if t < 8.2 else max(0, 1 - (t - 8.2) / 2) if t < T - .3 else ramp(t, T - .3, T - .02); st = [0] + [8.2 + .2 * k for k in range(11)] + [T - .3, T - .15, T - .02]
    A.add(f'<circle cx="{gx}" cy="{gy}" r="50" fill="#fff" stroke="#8b949c" stroke-width="4"/>' + ''.join(f'<path d="M0 -44V-35" transform="translate({gx} {gy}) rotate({q})" stroke="{DARK}" stroke-width="4"/>' for q in range(-120, 121, 30))); A.move(f'<path d="M0 8V-34" stroke="#e2461f" stroke-width="6" stroke-linecap="round"/><circle r="7" fill="{DARK}"/>', lambda t: {'transform': at(gx, gy, -120 + 150 * sp(t))}, {'transform': at(gx, gy, -120)}, st)
    A.add(f'<rect x="352" y="366" width="156" height="66" rx="10" fill="#20262b" stroke="#6b757e" stroke-width="3"/><circle cx="380" cy="399" r="15" fill="#8b949c"/><circle cx="480" cy="399" r="15" fill="#8b949c"/><rect x="404" y="382" width="52" height="20" rx="3" fill="#9fd3ef"/><path d="M408 416H452" stroke="#6b757e" stroke-width="5"/>')
    note = '<path d="M-8 12V-14L12 -20V6" fill="none" stroke="#ffd34d" stroke-width="5"/><ellipse cx="-14" cy="13" rx="8" ry="6" fill="#ffd34d"/><ellipse cx="6" cy="7" rx="8" ry="6" fill="#ffd34d"/>'
    A.add(f'<path d="M190 460m-128 0a128 128 0 1 1 256 0" fill="none" stroke="#14181b" stroke-width="25"/><path d="M190 460m-128 0a128 128 0 1 1 256 0" fill="none" stroke="#5d6872" stroke-width="6"/><path d="M150 460Q152 420 190 418T230 460Z" fill="#20262b"/><path d="M66 452H150M230 452H314" stroke="#14181b" stroke-width="20"/>')
    # the senses, and what reaches them
    eye = '<path d="M-23 0Q0 -23 23 0Q0 23 -23 0Z" fill="#fff" stroke="#1b2026" stroke-width="4"/><circle r="9" fill="#2a62a3"/><circle r="4" fill="#1b2026"/>'
    ear = '<path d="M-9 20Q-2 26 4 18Q6 10 12 4Q20 -14 6 -22Q-12 -28 -15 -8M-6 -6Q-4 -16 4 -13Q10 -8 2 0Q-4 4 0 10" fill="none" stroke="#1b2026" stroke-width="4.500" stroke-linecap="round"/>'
    nose = '<path d="M2 -24Q-2 -4 -14 8Q-18 18 -6 18Q0 24 8 18Q18 18 14 6" fill="none" stroke="#1b2026" stroke-width="4.500" stroke-linecap="round" stroke-linejoin="round"/>'
    P_ = {'nose': (366, 304), 'ear': (430, 304), 'eye': (494, 304)}
    for k_, g in (('nose', nose), ('ear', ear), ('eye', eye)):
        x, y = P_[k_]; g = f'<circle r="29" fill="#fff" stroke="{M}" stroke-width="4"/>{g}'
        if k_ == 'eye': A.add(f'<g transform="translate({x} {y})">{g}</g>')
        else: A.move(f'<g transform="translate({x} {y})">{g}</g>', lambda t: {'opacity': f(only(t))}, {'opacity': '.2'}, ot)
    for path, col, w_ in (('M262 136Q286 236 344 288', '#a5673f', 0), ('M430 364V334', '#ffd34d', 0)):
        D.dots(A, path, col, 17, 40, lambda t: max(0, (only(t) - .15) / .85), ot, 9, '0')
    for q in range(3):
        A.move(note, lambda t, q=q: (lambda k: {'transform': at(338 + 5 * math.sin(6 * k + q), 396 - 62 * k, 0, .55 + .5 * k), 'opacity': f(max(0, (only(t) - .15) / .85) * min(1, 5 * k) * (1 - k))})((t / 2 + q / 3) % 1), {'transform': at(330, 360), 'opacity': '0'}, sorted({min(T, 2 * (c_ - q / 3) + 2 * z) for c_ in range(8) for z in (.001, .2, .5, .8, .999) if 0 <= 2 * (c_ - q / 3) + 2 * z} | set(ot)))
    D.dots(A, 'M494 122Q524 204 504 276', '#ff3b30', 17, 40, lambda t: 1 - ramp(t, T - .3, T - .1), [0, T - .3, T - .1], 10, '1')
    # what it means: red light = stop
    A.add(f'<rect x="548" y="286" width="236" height="140" rx="18" fill="#2d343a" stroke="#6b757e" stroke-width="3"/>')
    hand = '<path d="M-26 8V-20a6 6 0 0 1 12 0V-34a6 6 0 0 1 12 0V-38a6 6 0 0 1 12 0V-32a6 6 0 0 1 12 0V6L30 -4a6 6 0 0 1 9 8L22 30Q16 40 2 40H-6Q-26 40 -26 18Z" fill="#fff"/>'
    A.move(f'<rect x="548" y="286" width="236" height="140" rx="18" fill="#fff" stroke="{M}" stroke-width="6"/><rect x="574" y="302" width="50" height="108" rx="14" fill="{INK}"/><circle cx="599" cy="324" r="16" fill="#ff3b30"/><circle cx="599" cy="356" r="14" fill="#3a4149"/><circle cx="599" cy="387" r="14" fill="#3a4149"/><path d="M642 348H668M642 364H668" stroke="{DARK}" stroke-width="7" stroke-linecap="round"/><path d="M709 306H743L767 330V382L743 406H709L685 382V330Z" fill="#e0222b" stroke="{DARK}" stroke-width="4"/><g transform="translate(724 357)">{hand}</g>', lambda t: {'opacity': f(ramp(t, 8.1, 8.5) * (1 - ramp(t, T - .3, T - .05)))}, {'opacity': '1'}, [0, 8.1, 8.3, 8.5, T - .3, T - .05])
    big_num(A, 1, 330, 268, W[0]); big_num(A, 3, 548, 288, W[2])
    k0 = len(A.body); D.num(A, 2, 0, 0, *W[1]); b = ''.join(A.body[k0:]); del A.body[k0:]
    A.move(f'<g transform="scale(1.350)">{b}</g>', lambda t: {'transform': at(lamp(t)[0] - 1.15 * lamp(t)[2] - 24, lamp(t)[1] - .5 * lamp(t)[2])}, {'transform': at(lamp(10.5)[0] - 100, lamp(10.5)[1] - 30)}, ts)
    A.steps(W); A.save()

def radiator_cap():
    """Left: a whole radiator with its cap and the spare bottle. Right: the cap cut open. Hot: pressure lifts the big valve and water
    goes to the bottle. Cool: the small valve drops open and the water is drawn back."""
    T = 12; W = [(0, 6), (6, 12)]; D.MAIN = ENGC; A = Anim('radiator-cap', 830, 480, T); COLD, HOT = '#5fb4e6', '#ee5a3c'
    hot = lambda t: ramp(t, .1, 1.6) * (1 - ramp(t, 6, 7.4)); ht = [0, .1, .6, 1.1, 1.6, 6, 6.5, 7, 7.4]; col = lambda t: blend(COLD, HOT, hot(t))
    big = lambda t: ramp(t, 1.8, 2.3) - ramp(t, 5.3, 5.8); bt = [0, 1.8, 1.95, 2.1, 2.3, 5.3, 5.45, 5.6, 5.8]; small = lambda t: ramp(t, 7.6, 8.1) - ramp(t, 11.2, 11.7); st = [0, 7.6, 7.75, 7.9, 8.1, 11.2, 11.35, 11.5, 11.7]; full = lambda t: ramp(t, 2.2, 5.4) - ramp(t, 8, 11.4); ft = [0] + [2.2 + .4 * k for k in range(9)] + [8 + .425 * k for k in range(9)]
    water = lambda g, still=HOT: A.move(g, lambda t: {'fill': col(t)}, {'fill': still}, ht)
    # ── the radiator, seen a little from the right ──
    x0, y0, w, h, d = 22, 142, 234, 276, 26
    A.add(f'<path d="M-6 188H24" stroke="{DARK}" stroke-width="40"/><path d="M-6 188H24" stroke="#5d666e" stroke-width="30"/><path d="M-6 180H24" stroke="#8b949c" stroke-width="5"/><rect x="12" y="166" width="10" height="44" rx="3" fill="#c4ccd3" stroke="{DARK}" stroke-width="2.500"/><path d="M{x0 + w + 10} 386H290V500" fill="none" stroke="{DARK}" stroke-width="38" stroke-linejoin="round"/><path d="M{x0 + w + 10} 386H290V500" fill="none" stroke="#5d666e" stroke-width="28" stroke-linejoin="round"/>')
    A.add(f'<path d="M{x0 + w} {y0}L{x0 + w + d} {y0 - 16}V{y0 + h - 16}L{x0 + w} {y0 + h}Z" fill="#6b757e" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/><path d="M{x0} {y0}L{x0 + d} {y0 - 16}H{x0 + w + d}L{x0 + w} {y0}Z" fill="#8d979f" stroke="{DARK}" stroke-width="3" stroke-linejoin="round"/>')
    A.add(f'<rect x="{x0 + 14}" y="{y0 + 52}" width="{w - 28}" height="{h - 104}" fill="#2d343a"/>'); n = 11; pitch = (w - 40) / (n - 1)
    fin = ''.join('M' + 'L'.join(f'{x0 + 20 + pitch * k + (5 if q % 2 else pitch - 5):.1f} {y0 + 54 + 7.25 * q:.1f}' for q in range(24)) for k in range(n - 1))
    A.add(f'<path d="{fin}" fill="none" stroke="#dfe5ea" stroke-width="2.200"/>'); water(''.join(f'<rect x="{x0 + 16 + pitch * k:.1f}" y="{y0 + 50}" width="8" height="{h - 100}"/>' for k in range(n)))
    A.add(''.join(f'<rect x="{x0 + dx}" y="{y0 + 44}" width="14" height="{h - 88}" fill="#aab3bb" stroke="{DARK}" stroke-width="3"/>' for dx in (0, w - 14)))
    for yy in (y0, y0 + h - 54): A.add(f'<rect x="{x0 - 5}" y="{yy}" width="{w + 10}" height="54" rx="10" fill="#7b858e" stroke="{DARK}" stroke-width="4"/><path d="M{x0 + 6} {yy + 12}H{x0 + w - 6}" stroke="#c4ccd3" stroke-width="5" stroke-linecap="round"/>' + ''.join(f'<path d="M{x0 + 22 + 27 * k} {yy + 22}V{yy + 46}" stroke="#5d666e" stroke-width="5" stroke-linecap="round"/>' for k in range(8)))
    # filler neck and cap on the radiator; the thin hose to the bottle
    hose = 'M206 118H318V432H346'; A.add(f'<path d="{hose}" fill="none" stroke="{DARK}" stroke-width="16" stroke-linejoin="round"/><path d="{hose}" fill="none" stroke="#eef1f3" stroke-width="9" stroke-linejoin="round"/>'); A.move(f'<path d="{hose}" fill="none" stroke-width="9" stroke-linejoin="round"/>', lambda t: {'stroke': col(t)}, {'stroke': HOT}, ht)
    def both(p, back):      # white dots: out to the bottle while the big valve is open, back while the small one is
        D.dots(A, p, '#fff', 14, 40, big, bt, 5, '1'); D.dots(A, back, '#fff', 14, 40, small, st, 5, '0')
    both(hose, 'M346 432H318V118H206')
    A.add(f'<rect x="150" y="104" width="56" height="42" fill="#aab3bb" stroke="{DARK}" stroke-width="4"/><path d="M138 84H218V108Q218 114 212 114H144Q138 114 138 108Z" fill="#c4ccd3" stroke="{DARK}" stroke-width="4"/><path d="M124 88H138V104H124ZM218 88H232V104H218Z" fill="#c4ccd3" stroke="{DARK}" stroke-width="4"/><rect x="156" y="72" width="44" height="14" rx="5" fill="#e4e9ed" stroke="{DARK}" stroke-width="4"/>')
    # the bottle
    A.add(f'<path d="M340 306H396Q404 306 404 314V442Q404 452 394 452H342Q332 452 332 442V314Q332 306 340 306Z" fill="#f6f9fb" stroke="{DARK}" stroke-width="4"/><rect x="350" y="290" width="36" height="16" rx="4" fill="{DARK}"/><clipPath id="rad-b"><rect x="334" y="308" width="68" height="142" rx="8"/></clipPath><g clip-path="url(#rad-b)">')
    A.move('<path d="M330 0q10 -4 20 0t20 0 20 0 20 0V160H330Z"/>', lambda t: {'transform': at(0, 408 - 56 * full(t)), 'fill': blend(COLD, HOT, .55 * hot(t))}, {'transform': at(0, 370), 'fill': blend(COLD, HOT, .5)}, sorted(ft + ht)); A.add(f'</g><path d="M388 350H402M388 408H402" stroke="{DARK}" stroke-width="4"/>')
    # ── the cap, cut open ──
    A.add(f'<ellipse cx="178" cy="106" rx="68" ry="50" fill="none" stroke="#fff" stroke-width="8"/><ellipse cx="178" cy="106" rx="68" ry="50" fill="none" stroke="{ENGC}" stroke-width="4"/><path d="M196 58L440 22M240 126L440 464" stroke="#fff" stroke-width="6"/><path d="M196 58L440 22M240 126L440 464" stroke="{ENGC}" stroke-width="2.500" stroke-dasharray="7 6"/>')
    A.add(f'<rect x="440" y="8" width="382" height="464" rx="18" fill="#fffdf8" stroke="{ENGC}" stroke-width="4"/><clipPath id="rad-p"><rect x="442" y="10" width="378" height="460" rx="16"/></clipPath><g clip-path="url(#rad-p)">'); CXX = 610; IR = '#aab3bb'
    A.add(f'<path d="M430 352H{CXX - 74}V160H{CXX - 58}V480H430Z" fill="{IR}"/><path d="M830 352H{CXX + 74}V160H{CXX + 58}V480H830Z" fill="{IR}"/><path d="M{CXX - 58} 160H{CXX + 58}V368H830V480H430V368H{CXX - 58}Z" fill="#f3f6f8"/><path d="M430 352H{CXX - 74}V160M830 352H{CXX + 74}V240M{CXX + 74} 204V160" fill="none" stroke="{DARK}" stroke-width="4"/>')
    water(f'<path d="M430 368H{CXX - 58}V276H{CXX + 58}V368H830V480H430Z"/>'); A.move(f'<rect x="{CXX - 58}" y="172" width="116" height="106"/>', lambda t: {'fill': col(t), 'opacity': f(.85)}, {'fill': HOT, 'opacity': '.85'}, ht)
    A.add(f'<path d="M{CXX + 56} 222H830" stroke="{DARK}" stroke-width="38"/><path d="M{CXX + 54} 222H830" stroke="#f3f6f8" stroke-width="28"/>'); A.move(f'<path d="M{CXX + 50} 222H830" stroke-width="28"/>', lambda t: {'stroke': col(t)}, {'stroke': HOT}, ht)
    A.add(f'<path d="M{CXX - 60} 268H{CXX - 34}V282H{CXX - 60}ZM{CXX + 34} 268H{CXX + 60}V282H{CXX + 34}Z" fill="{IR}" stroke="{DARK}" stroke-width="3.500"/><path d="M430 368H{CXX - 58}V284M{CXX - 58} 266V160M830 368H{CXX + 58}V284M{CXX + 58} 266V240M{CXX + 58} 204V160" fill="none" stroke="{DARK}" stroke-width="3.500"/>')
    # white dots show the way of the water
    for sg in (-1, 1): D.dots(A, f'M{CXX + sg * 26} 440V312Q{CXX + sg * 26} 292 {CXX + sg * 20} 282T{CXX + sg * 48} 252V236' + (f'Q{CXX + 48} 222 {CXX + 66} 222H826' if sg > 0 else f'Q{CXX - 48} 200 {CXX - 20} 200H{CXX + 30}Q{CXX + 48} 214 {CXX + 70} 216H826'), '#fff', 16, 50, big, bt, 8, '1')
    D.dots(A, f'M826 222H{CXX + 40}Q{CXX + 24} 224 {CXX + 14} 244V262Q{CXX + 14} 290 {CXX + 40} 300V440', '#fff', 16, 50, small, st, 8, '0'); D.dots(A, f'M826 230H{CXX + 40}Q{CXX - 14} 224 {CXX - 14} 244V262Q{CXX - 14} 290 {CXX - 40} 300V440', '#fff', 16, 50, small, st, 8, '0')
    # cap: lid with its ears, big spring, big valve with rubber, small valve in the middle
    A.add(f'<path d="M{CXX - 96} 92Q{CXX - 96} 74 {CXX - 78} 74H{CXX + 78}Q{CXX + 96} 74 {CXX + 96} 92V188H{CXX + 80}V136H{CXX - 80}V188H{CXX - 96}Z" fill="#c4ccd3" stroke="{DARK}" stroke-width="4" stroke-linejoin="round"/><path d="M{CXX - 124} 96H{CXX - 96}V120H{CXX - 124}Q{CXX - 132} 108 {CXX - 124} 96ZM{CXX + 124} 96H{CXX + 96}V120H{CXX + 124}Q{CXX + 132} 108 {CXX + 124} 96Z" fill="#c4ccd3" stroke="{DARK}" stroke-width="4"/><path d="M{CXX - 80} 86H{CXX + 80}" stroke="#eef1f4" stroke-width="7" stroke-linecap="round"/><rect x="{CXX - 48}" y="54" width="96" height="22" rx="7" fill="#e4e9ed" stroke="{DARK}" stroke-width="4"/><rect x="{CXX - 72}" y="138" width="144" height="13" rx="4" fill="#39424a"/>')
    k = 100; coil = 'M-40 0H40' + ''.join(f'L{-40 if q % 2 else 40} {k * q / 7:.1f}' for q in range(1, 8)) + 'H40'; up = lambda t: 26 * big(t)
    A.move(f'<path d="{coil}" fill="none" stroke="#fff" stroke-width="10" stroke-linejoin="round"/><path d="{coil}" fill="none" stroke-width="6" stroke-linejoin="round" stroke-linecap="round" stroke="{DARK}"/>', lambda t: {'transform': f'translate({CXX}px,152px) scale(1,{f((98 - up(t)) / k)})'}, {'transform': f'translate({CXX}px,152px) scale(1,.72)'}, bt)
    A.move(f'<path d="M{CXX - 50} 250H{CXX - 15}V262H{CXX - 50}ZM{CXX + 15} 250H{CXX + 50}V262H{CXX + 15}Z" fill="#f0a030" stroke="{DARK}" stroke-width="3"/><path d="M{CXX - 50} 262H{CXX - 16}V268H{CXX - 50}ZM{CXX + 16} 262H{CXX + 50}V268H{CXX + 16}Z" fill="#23282e"/>', lambda t: {'transform': at(0, -up(t))}, {'transform': at(0, -26)}, bt)
    A.move(f'<path d="M{CXX} 236V270M{CXX - 12} 236H{CXX + 12}" stroke="{DARK}" stroke-width="5"/><rect x="{CXX - 24}" y="269" width="48" height="10" rx="3" fill="#3fae6a" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(0, -up(t) + 18 * small(t))}, {'transform': at(0, -26)}, sorted(bt + st))
    # the push of the hot water, the pull of the cooling water
    arrow = lambda sg, c_: f'<path d="M0 {34 * sg}V{-6 * sg}" stroke="#fff" stroke-width="26"/><path d="M-30 {-2 * sg}H30L0 {-42 * sg}Z" fill="{c_}" stroke="#fff" stroke-width="5"/><path d="M0 {34 * sg}V{-6 * sg}" stroke="{c_}" stroke-width="17"/>'
    A.move(arrow(1, '#b3261e'), lambda t: {'transform': at(CXX, 382 - 9 * math.sin(2 * math.pi * t)), 'opacity': f(ramp(t, 1.1, 1.5) * (1 - ramp(t, 5.3, 5.7)))}, {'transform': at(CXX, 380), 'opacity': '1'}, sorted([0, 1.1, 1.5, 5.3, 5.7] + [1.5 + .125 * q for q in range(31)]))
    A.move(arrow(-1, '#1c6ea8'), lambda t: {'transform': at(CXX, 392 + 9 * math.sin(2 * math.pi * t)), 'opacity': f(ramp(t, 7.5, 7.9) * (1 - ramp(t, 11.2, 11.6)))}, {'transform': at(CXX, 392), 'opacity': '0'}, sorted([0, 7.5, 7.9, 11.2, 11.6] + [7.9 + .125 * q for q in range(27)])); A.add('</g>')
    # thermometer
    A.add(f'<path d="M782 58a10 10 0 0 1 20 0V128a18 18 0 1 1 -20 0Z" fill="#fff" stroke="{DARK}" stroke-width="4"/>'); water('<circle cx="792" cy="143" r="11"/>'); A.move('<rect x="787.500" y="-80" width="9" height="82"/>', lambda t: {'transform': f'translate(0px,140px) scale(1,{f(.3 + .7 * hot(t))})', 'fill': col(t)}, {'transform': 'translate(0px,140px)', 'fill': HOT}, ht)
    for n_, x, y, tx, ty in ((1, 478, 206, CXX - 46, 254), (2, 478, 300, CXX - 20, 274)):
        k = 24 / math.dist((x, y), (tx, ty)); A.add(f'<path d="M{x + (tx - x) * k:.0f} {y + (ty - y) * k:.0f}L{tx} {ty}" stroke="#fff" stroke-width="6"/><path d="M{x + (tx - x) * k:.0f} {y + (ty - y) * k:.0f}L{tx} {ty}" stroke="{ENGC}" stroke-width="2.500"/><circle cx="{tx}" cy="{ty}" r="4.500" fill="{ENGC}" stroke="#fff" stroke-width="1.500"/>'); big_num(A, n_, x, y, W[n_ - 1])
    A.steps(W); A.save()

def main():
    petrol_path(); diesel_path(); ignition(); charging(); starting(); water_cooling()
    air_cooling(); oil_path(); dipstick(); clutch(); camshaft(); turbocharger()
    power_path(); transfer_case(); power_steering(); engine_brake(); tire_air(); carburettor(); taking_in(); radiator_cap()
if __name__ == '__main__': main()
