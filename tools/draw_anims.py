#!/usr/bin/env python3
"""Draw the looping illustrations (anim/*.svg). build.py puts them straight into the page.

Movement is worked out here as a function of time and written as CSS keyframes. The plain attributes hold a
clear still picture, which is what prints and what people who turned off motion see. Stdlib only.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / 'anim'
ASPHALT, AMBER, INK, OK, NO = '#2a3037', '#f2b111', '#1b2026', '#1f9d55', '#d8322a'
SKIN = '#8a5a3c'

def f(v): return f'{v:.2f}'.rstrip('0').rstrip('.') if abs(v) >= .005 else '0'
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)
def ramp(t, a, b): return ease((t - a) / (b - a))
def fade(t, a, b, d=.25): return min(ramp(t, a, a + d), 1 - ramp(t, b - d, b))

class Anim:
    """One looping picture. Elements get a class whose keyframes come from sampling a function of time."""
    def __init__(self, name, w, h, dur):
        self.name, self.w, self.h, self.dur, self.css, self.body, self.n = name, w, h, dur, [], [], 0
    def add(self, s): self.body.append(s)
    def el(self, inner, fn, still, times=None, steps=60):
        """fn(t) → dict with any of transform, opacity, fill, stroke; still = the same for the still picture."""
        self.n += 1; c = f'{self.name}-{self.n}'
        times = sorted({0, self.dur, *(times or [self.dur * i / steps for i in range(steps + 1)])})
        rows, last = [], None
        for i, t in enumerate(times):
            r = ';'.join(f'{k}:{v}' for k, v in fn(min(t, self.dur - 1e-6)).items())
            nxt = ';'.join(f'{k}:{v}' for k, v in fn(min(times[i + 1], self.dur - 1e-6)).items()) if i + 1 < len(times) else None
            if not (r == last == nxt): rows.append(f'{f(t / self.dur * 100)}%{{{r}}}')
            last = r
        self.css.append(f'.{c}{{animation:{c} {self.dur}s linear infinite}}@keyframes {c}{{{"".join(rows)}}}')
        att = ' '.join(f'{k}="{v.replace("px", "").replace("deg", "")}"' for k, v in still.items())
        return f'<g class="{c}" {att}>{inner}</g>'
    def move(self, *a, **k): self.add(self.el(*a, **k))
    def steps(self, windows):
        """Light up the matching line of text beside the picture."""
        for i, (a, b) in enumerate(windows):
            c = f'{self.name}-s{i + 1}'; p = lambda t: f(max(0, min(100, t / self.dur * 100))); d = .12
            on, off = 'opacity:1;border-color:var(--brand);background:var(--brand-tint)', 'opacity:.62;border-color:transparent;background:transparent'
            k = (f'0%,{p(b)}%{{{on}}}{p(b + d)}%,{p(self.dur - d)}%{{{off}}}100%{{{on}}}' if a == 0 else
                 f'0%,{p(a)}%{{{off}}}{p(a + d)}%,{p(b - d if b >= self.dur else b)}%{{{on}}}{p(b if b >= self.dur else b + d)}%,100%{{{off}}}')
            self.css.append(f'.an-{self.name} .an-steps li:nth-child({i + 1}){{animation:{c} {self.dur}s linear infinite}}@keyframes {c}{{{k}}}')
    def save(self):
        OUT.mkdir(exist_ok=True)
        s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" role="img"><style>{"".join(self.css)}</style>{"".join(self.body)}</svg>'
        (OUT / f'{self.name}.svg').write_text(s + '\n'); print(self.name, len(s) // 1024, 'KB')

def at(x, y, r=0, s=1): return f'translate({f(x)}px,{f(y)}px)' + (f' rotate({f(r)}deg)' if r else '') + (f' scale({f(s)})' if s != 1 else '')
def badge(ok):
    mark = '<path d="M-7 0 -2 6 8 -6"' if ok else '<path d="M-6 -6 6 6M6 -6 -6 6"'
    return f'<circle r="15" fill="{OK if ok else NO}" stroke="#fff" stroke-width="3"/>{mark} fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'

# ── Four-stroke engine (lesson 4.1) ──────────────────────────────────────────
def four_stroke():
    A = Anim('four-stroke', 300, 356, 10); T = A.dur; main = '#a05d0c'
    R, L, CX, CY, HEAD = 38, 112, 150, 286, 104
    ang = lambda t: t / T * 720                                     # crank angle; 0 = piston at the top
    pin = lambda t: CY - (R * math.cos(math.radians(ang(t))) + math.sqrt(L * L - (R * math.sin(math.radians(ang(t)))) ** 2))
    crown = lambda t: pin(t) - 26
    lift = lambda t, a: 13 * math.sin(math.radians(ang(t) - a)) ** 2 if a <= ang(t) <= a + 180 else 0
    S = T * 445 / 720                                               # still picture: early in the power stroke
    # cylinder, coloured by what is inside it
    cols = [(0, '#d6ecfa'), (180, '#bfe0f5'), (345, '#8fbfe0'), (362, '#ff8a2a'), (400, '#f2622e'), (520, '#e9a27c'), (560, '#c3c7cb'), (700, '#d3d6d9'), (720, '#d6ecfa')]
    def gas(t):
        a = ang(t)
        for (a0, c0), (a1, c1) in zip(cols, cols[1:]):
            if a <= a1:
                k = (a - a0) / (a1 - a0); return '#' + ''.join(f'{round(int(c0[i:i+2], 16) * (1 - k) + int(c1[i:i+2], 16) * k):02x}' for i in (1, 3, 5))
    A.add(f'<rect x="88" y="{HEAD}" width="124" height="142" rx="4" fill="#aeb6bd"/><circle cx="{CX}" cy="{CY}" r="64" fill="#dfe3e6" stroke="#aeb6bd" stroke-width="8"/>')
    A.move(f'<rect x="105" y="{HEAD}" width="90" height="142"/>', lambda t: {'fill': gas(t)}, {'fill': gas(S)}, [T * a / 720 for a, _ in cols])
    # everything under the piston
    A.add('<clipPath id="four-stroke-cyl"><rect x="104" y="100" width="92" height="140"/></clipPath><g clip-path="url(#four-stroke-cyl)">')
    A.move('<rect x="104" y="0" width="92" height="170" fill="#dfe3e6"/>', lambda t: {'transform': at(0, crown(t) + 20)}, {'transform': at(0, crown(S) + 20)})
    A.add(f'</g><path d="M88 246H105V252H88ZM195 246H212V252H195Z" fill="#aeb6bd"/><circle cx="{CX}" cy="{CY}" r="60" fill="#eef0f2"/><rect x="105" y="222" width="90" height="26" fill="#eef0f2"/>')
    # crank, rod, piston
    A.move(f'<path d="M-13 0 -9 -{R}A9 9 0 0 1 9 -{R}L13 0 22 20A30 30 0 0 1 -22 20Z" fill="{main}"/><circle r="9" fill="#fff" stroke="{main}" stroke-width="4"/>', lambda t: {'transform': at(CX, CY, ang(t))}, {'transform': at(CX, CY, ang(S))}, [0, T])
    rod = lambda t: math.degrees(math.asin(R * math.sin(math.radians(ang(t))) / L))
    A.move(f'<path d="M-6 0 -8 {L}H8L6 0Z" fill="#5d666e"/><circle cy="{L}" r="11" fill="#5d666e"/><circle cy="{L}" r="4.5" fill="#fff"/>', lambda t: {'transform': at(CX, pin(t), -rod(t))}, {'transform': at(CX, pin(S), -rod(S))})
    A.move('<path d="M-44 -26H44V22H20V10H-20V22H-44Z" fill="#7b858e"/><path d="M-44 -18H44M-44 -9H44" stroke="#e4e8eb" stroke-width="3"/><circle r="6" fill="#fff" stroke="#454d55" stroke-width="3"/>', lambda t: {'transform': at(CX, pin(t))}, {'transform': at(CX, pin(S))})
    # head with intake (left) and exhaust (right) ports
    A.add(f'<rect x="80" y="54" width="140" height="{HEAD - 54}" rx="6" fill="#aeb6bd"/><path d="M34 70H96Q126 70 126 {HEAD}" fill="none" stroke="#cfe8f8" stroke-width="22"/><path d="M266 70H204Q174 70 174 {HEAD}" fill="none" stroke="#e1e3e5" stroke-width="22"/>')
    A.add('<path d="M34 58H80M34 82H80M220 58H266M220 82H266" stroke="#8b949c" stroke-width="4"/>')
    for x, a in ((126, 0), (174, 540)):
        A.move(f'<path d="M{x} 30V{HEAD - 6}" stroke="#454d55" stroke-width="5"/><path d="M{x - 15} {HEAD}L{x - 4} {HEAD - 9}H{x + 4}L{x + 15} {HEAD}Z" fill="#454d55"/><rect x="{x - 9}" y="26" width="18" height="7" rx="3" fill="{main}"/>', lambda t, a=a: {'transform': at(0, lift(t, a))}, {'transform': at(0, 0)})
    A.add(f'<path d="M145 28H155V44H158V60H154V{HEAD + 2}H146V60H142V44H145Z" fill="#fff" stroke="#454d55" stroke-width="2.5"/><path d="M150 14V28" stroke="{INK}" stroke-width="4"/>')
    # air and petrol: in through the left valve, then squeezed
    def path_in(k, x, y):                                           # k 0..1 from the pipe to its place
        P = [(38, 70), (96, 70), (113, 88), (112, HEAD + 8), (x, y)]; k = min(.9999, max(0, k)) * 4; i = int(k); u = k - i
        return P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u
    for j in range(10):
        x, u, t0 = 112 + (j * 37 % 77), .18 + (j * 29 % 67) / 100, T * (12 + j * 12) / 720
        def dot(t, x=x, u=u, t0=t0):
            px, py = path_in((t - t0) / .75, x, HEAD + u * (crown(t) - HEAD)); o = ramp(t, t0, t0 + .15) * (1 - ramp(t, T * .5, T * .515))
            return {'transform': at(px, py), 'opacity': f(o)}
        A.move(f'<circle r="4" fill="{"#e09a00" if j % 3 == 0 else "#3f97cf"}"/>', dot, {'opacity': '0'}, [t0 + T * .5 / 26 * i for i in range(27) if t0 + T * .5 / 26 * i < T * .52] + [T * .515, t0])
    # spark and burning
    A.move('<path d="M0 -13 4 -4 13 -3 6 4 9 13 0 8 -9 13 -6 4 -13 -3 -4 -4Z" fill="#ffd60a" stroke="#fff" stroke-width="1.5"/>', lambda t: {'transform': at(CX, HEAD + 12, 0, .6 + .7 * fade(t, 4.85, 5.7, .3)), 'opacity': f(fade(t, 4.85, 5.7, .2))}, {'transform': at(CX, HEAD + 14), 'opacity': '1'}, [4.85 + i * .085 for i in range(11)])
    A.move(''.join(f'<path d="M{x} {HEAD + 6}q{w} 14 0 {h}q-{w} -{h - 14} 0 -{h}Z" fill="#ffd36b"/>' for x, w, h in ((122, 8, 24), (150, 11, 32), (178, 8, 24))), lambda t: {'opacity': f(.9 * fade(t, 5.25, 7, .4))}, {'opacity': '.9'}, [5.25, 5.45, 5.65, 6.6, 6.8, 7])
    # smoke: out through the right valve
    for j in range(9):
        x, u, t0 = 188 - (j * 41 % 77), .2 + (j * 23 % 61) / 100, T * (548 + j * 14) / 720
        def puff(t, x=x, u=u, t0=t0):
            k = (t - t0) / .8; y = HEAD + u * (crown(t) - HEAD); px, py = path_in(1 - k, 300 - x, y)
            return {'transform': at(300 - px, py), 'opacity': f(ramp(t, 6.9, 7.3) * (1 - ramp(k, .85, 1)))}
        A.move('<circle r="5" fill="#6e767d"/>', puff, {'opacity': '0'}, [6.9 + 3.1 / 26 * i for i in range(27)])
    # which way the piston goes
    for up in (0, 1):
        d = f'<path d="M0 {"-20V6" if not up else "20V-6"}" stroke="{main}" stroke-width="8"/><path d="M-12 {4 if not up else -4}H12L0 {22 if not up else -22}Z" fill="{main}"/>'
        A.move(d, lambda t, up=up: {'opacity': f(max(fade(t, T / 4 * (up + 2 * q), T / 4 * (up + 2 * q + 1), .15) for q in (0, 1)))}, {'opacity': '0' if up else '1'}, [T / 4 * q + d for q in range(5) for d in (-.15, 0, .15) if 0 <= T / 4 * q + d <= T])
        A.body[-1] = f'<g transform="translate(58 160)">{A.body[-1]}</g>'
    A.steps([(T / 4 * q, T / 4 * (q + 1)) for q in range(4)]); A.save()

# ── Road scenes seen from above; traffic keeps to the right ──────────────────
def car(col): return f'<rect x="-31" y="-16" width="62" height="32" rx="9" fill="{col}"/><rect x="-19" y="-12.500" width="36" height="25" rx="5" fill="#dcebf3"/><rect x="-12" y="-14" width="20" height="28" rx="4" fill="{col}"/><path d="M29 -11V-6M29 6V11" stroke="#fff3b0" stroke-width="4" stroke-linecap="round"/><path d="M-30 -11V-6M-30 6V11" stroke="#d8322a" stroke-width="3"/>'.replace('.500', '.5')
TRUCK = '<rect x="-46" y="-18" width="64" height="36" rx="3" fill="#dfe3e6"/><path d="M-30 -18V18M-14 -18V18M2 -18V18" stroke="#b9c0c6" stroke-width="2"/><rect x="21" y="-16" width="25" height="32" rx="6" fill="#7b858e"/><rect x="33" y="-12" width="7" height="24" rx="2" fill="#dcebf3"/>'

def both_lines():
    A = Anim('both-lines', 640, 230, 13); UP, DOWN = 60, 170; green, blue = '#17a07d', '#3b7dd8'
    A.add(f'<rect width="640" height="230" rx="10" fill="#cfe3c8"/><rect y="14" width="640" height="202" fill="{ASPHALT}"/><path d="M0 22H640M0 208H640" stroke="#fff" stroke-width="3"/>')
    A.add(f'<path d="M0 109H640" stroke="{AMBER}" stroke-width="5"/><path d="M0 121H640" stroke="{AMBER}" stroke-width="5" stroke-dasharray="26 16"/>')
    def run(inner, pos, a, b, still, mark=None, sbadge=None):
        """pos(s) → x, y from second a to b; the vehicle turns the way it moves."""
        ts = [a + (b - a) * i / 44 for i in range(45)]
        def head(t):
            (x0, y0), (x1, y1) = pos(max(0, t - a - .06)), pos(t - a + .06)
            return math.degrees(math.atan2(y1 - y0, x1 - x0)) if math.hypot(x1 - x0, y1 - y0) > .5 else None
        hs, last = {}, None
        for t in ts:
            h = head(t); h = last if h is None else h
            if last is not None:
                while h - last > 180: h -= 360
                while h - last < -180: h += 360
            hs[t] = last = h
        near = lambda t: hs[min(ts, key=lambda q: abs(q - t))]
        A.move(inner, lambda t: {'transform': at(*pos(min(max(t, a), b) - a), near(t)), 'opacity': f(fade(t, a, b, .2)) if a < t < b else '0'}, still, ts + [a - .001 if a else 0, a + .2, b - .2, min(b + .001, A.dur)])
        if mark:
            ok, m0, m1 = mark
            A.move(badge(ok), lambda t: {'transform': at(pos(min(max(t, a), b) - a)[0], pos(min(max(t, a), b) - a)[1] + (47 if ok else 40)), 'opacity': f(fade(t, a + m0, a + m1, .2))}, sbadge, ts + [a + m0, a + m0 + .2, a + m1 - .2, a + m1])
    hid = {'opacity': '0'}
    # 1. dashed side: overtakes
    run(TRUCK, lambda s: (235 + 34 * s, DOWN), 0, 4.8, {'transform': at(335, DOWN), 'opacity': '1'})
    run(car(green), lambda s: (-50 + 162 * s, DOWN - (DOWN - UP) * (ramp(s, .7, 1.65) - ramp(s, 2.95, 3.9))), 0, 4.6, {'transform': at(210, 118, -32), 'opacity': '1'}, (True, 1.6, 3.6), {'transform': at(210, 165), 'opacity': '1'})
    # 2. dashed side: turns back to the left
    r = (DOWN - UP) / 2; x0 = 330; l1, l2 = x0 + 50, math.pi * r
    def uturn(s):
        d = (l1 * 2 + l2) * (s / 3.8)
        if d < l1: return -50 + d, DOWN
        if d < l1 + l2: q = (d - l1) / r; return x0 + r * math.sin(q), DOWN - r + r * math.cos(q)
        return x0 - (d - l1 - l2), UP
    run(car(green), uturn, 4.9, 8.7, hid, (True, 1.9, 3.4), hid)
    # 3. solid side: starts to cross, may not, goes back to its lane
    run(TRUCK, lambda s: (330 - 34 * s, UP), 8.9, 13, hid)
    x3 = lambda s: 690 - 250 * (1 - math.exp(-s * 1.25)) - 34 * s
    A.move(f'<path d="M0 109H640" stroke="{NO}" stroke-width="9"/>', lambda t: {'opacity': f(fade(t, 10.2, 12, .3))}, hid, [10.2, 10.5, 11.7, 12])
    run(car(blue), lambda s: (x3(s), UP + 27 * (ramp(s, .5, 1.5) - ramp(s, 2.2, 3.1))), 8.9, 13, {'transform': at(500, 84, 163), 'opacity': '1'}, (False, 1.35, 3.1), {'transform': at(500, 124), 'opacity': '1'})
    A.steps([(0, 4.8), (4.8, 8.8), (8.8, 13)]); A.save()

# ── Vehicles that follow a drawn route ───────────────────────────────────────
class Route:
    """Straight pieces between points, with rounded corners. at(d) → x, y, heading after d units."""
    def __init__(self, *pts):
        P = [pts[0][:2]]
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1][:2], pts[i][:2], pts[i + 1][:2]; r = pts[i][2] if len(pts[i]) > 2 else 40
            l0, l2 = math.hypot(x0 - x1, y0 - y1), math.hypot(x2 - x1, y2 - y1)
            a, b = (x1 + (x0 - x1) * r / l0, y1 + (y0 - y1) * r / l0), (x1 + (x2 - x1) * r / l2, y1 + (y2 - y1) * r / l2)
            P += [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * x1 + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * y1 + u * u * b[1]) for u in [k / 14 for k in range(15)]]
        P.append(pts[-1][:2]); self.P = [P[0]] + [q for p, q in zip(P, P[1:]) if math.dist(p, q) > .01]
        self.D = [0]; self.H = []
        for p, q in zip(self.P, self.P[1:]):
            h = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
            if self.H: h += 360 * round((self.H[-1] - h) / 360)
            self.H.append(h); self.D.append(self.D[-1] + math.dist(p, q))
        self.len = self.D[-1]
    def at(self, d):
        d = max(0, min(self.len, d)); i = next((i for i in range(len(self.H)) if d <= self.D[i + 1]), len(self.H) - 1)
        u = (d - self.D[i]) / (self.D[i + 1] - self.D[i]); (x0, y0), (x1, y1) = self.P[i], self.P[i + 1]
        mid = (self.D[i] + self.D[i + 1]) / 2; j = i + (1 if d > mid else -1)      # heading eases from piece to piece
        h = self.H[i]
        if 0 <= j < len(self.H):
            m2 = (self.D[j] + self.D[j + 1]) / 2; g = abs(d - mid) / abs(m2 - mid)
            if abs(m2 - mid) < 30: h += (self.H[j] - h) * g
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, h
    def d(self, t):
        return 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in self.P)

def pace(keys):
    """Distance over time through (time, distance) points, without jerks (monotone cubic)."""
    T, D = zip(*keys); n = len(T); s = [(D[i + 1] - D[i]) / (T[i + 1] - T[i]) for i in range(n - 1)]
    m = [s[0]] + [0 if s[i - 1] * s[i] <= 0 else 2 * s[i - 1] * s[i] / (s[i - 1] + s[i]) for i in range(1, n - 1)] + [s[-1]]
    def g(t):
        t = max(T[0], min(T[-1], t)); i = next(i for i in range(n - 1) if t <= T[i + 1]); h = T[i + 1] - T[i]; u = (t - T[i]) / h
        return (2*u**3 - 3*u*u + 1) * D[i] + (u**3 - 2*u*u + u) * h * m[i] + (3*u*u - 2*u**3) * D[i + 1] + (u**3 - u*u) * h * m[i + 1]
    return g

def ride(A, inner, route, keys, still=None, size=1, gone=(), n=44):
    """Drive along a route. still = distance in the still picture, None = not in it. gone = (t0, t1) fades out."""
    g = pace(keys); a, b = keys[0][0], keys[-1][0]; ts = [a + (b - a) * i / n for i in range(n + 1)]
    def fn(t):
        x, y, h = route.at(g(t)); o = 1 if a <= t <= b else 0
        if gone and t > gone[0]: o = 1 - ramp(t, *gone)
        return {'transform': at(x, y, h, size), 'opacity': f(o)}
    ts += [q for q in (a - .01, b + .01, *gone) if 0 <= q <= A.dur]
    s = {'opacity': '0'}
    if still is not None: x, y, h = route.at(still); s = {'transform': at(x, y, h, size)}
    A.move(inner, fn, s, ts); return lambda t: route.at(g(t))

def show(A, inner, a, b, still='0', d=.25):
    A.move(inner, lambda t: {'opacity': f(fade(t, a, b, d))}, {'opacity': still}, [q for q in (a, a + d, b - d, b) if 0 <= q <= A.dur])
def tick(A, ok, x, y, a, b, still='0'):
    A.add(f'<g transform="translate({x} {y})">'); show(A, badge(ok), a, b, still); A.add('</g>')
def ghost(A, route, a, b, still='0', col='#ff8a80'):
    """The way the driver would like to go, as a dashed arrow."""
    x, y, h = route.at(route.len)
    show(A, f'<path d="{route.d(0)}" fill="none" stroke="{col}" stroke-width="6" stroke-dasharray="13 9"/><path d="M-4 -12 16 0 -4 12Z" fill="{col}" transform="translate({f(x)} {f(y)}) rotate({f(h)})"/>', a, b, still)

GRASS, KERB, GREEN, BLUE, RED, TREE = '#cfe3c8', '#e9e4d8', '#17a07d', '#3b7dd8', '#e2574c', '#8fc08a'
def tree(x, y, r=13): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{TREE}"/><circle cx="{x - r * .25}" cy="{y - r * .25}" r="{r * .55:.1f}" fill="#a9d3a3"/>'
def lanes(d, col='#fff', w=4, dash='26 18'): return f'<path d="{d}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}" fill="none"/>'

def walker(A, col, pos, a, b, still, moving, face=0, n=40):
    """A person seen from above, facing up the screen. Legs and arms swing in turn while they walk."""
    ts = [a + (b - a) * i / n for i in range(n + 1)] + [q for q in (a - .01, b + .01) if 0 <= q <= A.dur]
    st = [i / 16 for i in range(int(A.dur * 16) + 1)]
    swing = lambda t: math.sin(t * 8.5) if moving(t) else 0
    def limb_(x, y, sign, inner, stillk):                          # stretches forward and back from the joint
        k = lambda v: max(.06, abs(v)) * (1 if v >= 0 else -1)
        return A.el(inner, lambda t: {'transform': f'translate({x}px,{y}px) scale(1,{f(k(sign * swing(t)))})'}, {'transform': f'translate({x}px,{y}px) scale(1,{f(sign * stillk)})'}, st)
    leg = '<path d="M0 0V-13" stroke="#27324a" stroke-width="7" stroke-linecap="round"/><ellipse cy="-16" rx="4.6" ry="6.5" fill="#171a20"/>'
    arm = f'<path d="M0 0V-11" stroke="{col}" stroke-width="6.5" stroke-linecap="round"/><circle cy="-14" r="3.8" fill="{SKIN}"/>'
    body = (limb_(-5.5, 2, 1, leg, .9) + limb_(5.5, 2, -1, leg, .9) + limb_(-15, 0, -1, arm, .9) + limb_(15, 0, 1, arm, .9)
            + f'<ellipse rx="17" ry="9" fill="{col}" stroke="#1b2026" stroke-width="1.2"/>'
            + f'<circle cy="-2" r="9" fill="{SKIN}" stroke="#1b2026" stroke-width="1"/><circle cy="-11" r="2.3" fill="{SKIN}"/>'       # face and nose point ahead
            + '<path d="M-9 -3Q-9 8 0 8T9 -3Q5 -6 0 -6T-9 -3Z" fill="#241a16"/>')
    A.move(f'<g transform="scale(1.5)">{body}</g>', lambda t: {'transform': at(*pos(t), face), 'opacity': f(fade(t, a, b, .3)) if a < t < b else '0'}, still, ts + [a + .3, b - .3])

# ── Road markings (lesson 2.1) ───────────────────────────────────────────────
def zebra(x, y0, y1, w=50): return ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="12" fill="#fff"/>' for y in range(y0 + 7, y1 - 11, 24))
def crosswalk():
    A = Anim('crosswalk', 640, 250, 10)
    A.add(f'<rect width="640" height="250" rx="10" fill="{GRASS}"/><path d="M0 26H640V224H0Z" fill="{KERB}"/><rect y="40" width="640" height="170" fill="{ASPHALT}"/>' + tree(60, 12, 11) + tree(520, 12, 11) + tree(150, 240, 11) + tree(590, 240, 11))
    A.add(f'<path d="M0 125H270M370 125H640" stroke="{AMBER}" stroke-width="4"/>' + zebra(295, 40, 210) + '<path d="M278 128V210M362 40V122" stroke="#fff" stroke-width="6"/>')
    e, w = Route((-50, 167), (700, 167)), Route((690, 83), (-60, 83))
    ride(A, car(GREEN), e, [(0, 0), (2.4, 290), (7.4, 290), (10, 750)], 290)
    ride(A, car(BLUE), w, [(.5, 0), (2.9, 290), (7.8, 290), (10, 740)], 290)
    walk = lambda t: 2.9 < t < 7.4
    walker(A, '#ff8a3d', lambda t: (320, 232 - 214 * max(0, min(1, (t - 2.9) / 4.5))), 1.2, 8.4, {'transform': at(320, 140)}, walk)
    A.save()

def side_road(A, line):
    """Two-way road with a side road on the left of the green car."""
    A.add(f'<rect width="640" height="250" rx="10" fill="{GRASS}"/><path d="M0 46H398V0H494V46H640V240H0Z" fill="{KERB}"/><path d="M0 56H408V0H484V56H640V230H0Z" fill="{ASPHALT}"/>' + tree(90, 20) + tree(250, 24, 11) + tree(570, 20) + tree(340, 14, 9))
    A.add(f'<path d="M446 0V46" stroke="{AMBER}" stroke-width="4" stroke-dasharray="14 10"/><path d="M0 64H400M492 64H640M0 222H640" stroke="#fff" stroke-width="3"/>' + line)
UP, DOWN = 100, 186
def u_turn(x): return Route((-50, DOWN), (x + 44, DOWN, 43), (x + 44, UP, 43), (-60, UP))
def dashed():
    A = Anim('dashed', 640, 250, 13)
    side_road(A, lanes('M0 143H640', AMBER, 5, '30 20'))
    ride(A, TRUCK, Route((235, DOWN), (720, DOWN)), [(0, 0), (4.4, 160), (6.6, 485)], 75, gone=(4, 4.4))
    over = Route((-50, DOWN), (70, DOWN, 40), (170, UP, 40), (440, UP, 40), (540, DOWN, 40), (700, DOWN))
    ride(A, car(GREEN), over, [(0, 0), (4.4, over.len)], 165); tick(A, True, 200, 143, 1.4, 3.8, '1')
    r = u_turn(300); ride(A, car(GREEN), r, [(4.6, 0), (6.2, 290), (8.7, r.len)], None); tick(A, True, 300, 143, 6.2, 8.2)
    r = Route((-50, DOWN), (465, DOWN, 60), (465, -50)); ride(A, car(GREEN), r, [(8.9, 0), (10.7, 440), (12.9, r.len)], None); tick(A, True, 520, 143, 10.6, 12.6)
    A.steps([(0, 4.5), (4.5, 8.8), (8.8, 13)]); A.save()

def solid():
    A = Anim('solid', 640, 250, 13.5); W = 4.5
    side_road(A, f'<path d="M0 143H640" stroke="{AMBER}" stroke-width="5"/>')
    A.move(f'<path d="M0 143H640" stroke="{NO}" stroke-width="10"/>', lambda t: {'opacity': f(max(fade(t, W * k + 1.4, W * k + 3.2, .3) for k in range(3)))}, {'opacity': '1'}, [W * k + q for k in range(3) for q in (1.4, 1.7, 2.9, 3.2)])
    ways = [Route((225, 172), (250, 150, 20), (290, UP, 30), (440, UP, 30), (500, 165)), Route((250, 172), (318, 165, 40), (318, UP, 34), (215, UP)), Route((330, 172), (465, 165, 55), (465, 24))]
    ride(A, TRUCK, Route((310, DOWN), (720, DOWN)), [(0, 0), (3.4, 150), (4.5, 410)], 60)
    for k, (w, stop, x, y) in enumerate(zip(ways, (180, 205, 285), (268, 318, 440), (143, 143, 143))):
        # comes close to the line, may not cross, drives on in the lane
        r = Route((-50, DOWN), (stop - 60, DOWN, 25), (stop, 172, 25), (stop + 90, DOWN, 25), (700, DOWN)); q = W * k
        ghost(A, w, q + 1.3, q + 3.2, '1' if k == 0 else '0')
        ride(A, car(GREEN), r, [(q, 0), (q + 1.6, stop + 40), (q + 2.7, stop + 62), (q + 4.45, r.len)] if k else [(q, 0), (q + 1.6, stop + 40), (q + 3.1, stop + 62), (q + 4.45, 500)], stop + 50 if k == 0 else None, gone=(q + 4.1, q + 4.45) if k == 0 else ())
        tick(A, False, x, y, q + 1.5, q + 3.2, '1' if k == 0 else '0')
    A.steps([(0, W), (W, 2 * W), (2 * W, 3 * W)]); A.save()

def one_way():
    A = Anim('one-way', 640, 230, 11); y = (48, 115, 182)
    A.add(f'<rect width="640" height="230" rx="10" fill="{GRASS}"/><rect y="8" width="640" height="214" fill="{KERB}"/><rect y="14" width="640" height="202" fill="{ASPHALT}"/><path d="M0 21H640" stroke="{AMBER}" stroke-width="4"/><path d="M0 209H640" stroke="#fff" stroke-width="3"/>' + lanes('M0 82H640M0 149H640'))
    A.add(''.join(f'<path d="M{x} {v}h34v-8l18 11 -18 11v-8h-34z" fill="#fff" opacity=".55"/>' for v in (45, 112, 179) for x in (60, 560)))
    r = Route((-50, y[0]), (150, y[0], 40), (270, y[1], 40), (700, y[1])); ride(A, car(BLUE), r, [(0, 0), (5, r.len)], 215); tick(A, True, 252, 60, 1.2, 3.2, '1')
    r = Route((-50, y[2]), (230, y[2], 40), (350, y[1], 40), (700, y[1])); ride(A, car(GREEN), r, [(1.2, 0), (6, r.len)], None); tick(A, True, 330, 172, 3, 4.8)
    r = Route((-50, y[2]), (700, y[2])); ride(A, car(RED), r, [(5.6, 0), (7.6, 400), (9.2, 450), (11, 750)], 430)
    ghost(A, Route((418, 170), (490, 165, 45), (490, y[0], 55), (380, y[0])), 7.2, 9.5, '1'); tick(A, False, 488, 108, 7.4, 9.5, '1')
    A.steps([(0, 5.6), (5.6, 11)]); A.save()

def island():
    A = Anim('island', 640, 270, 14); W = 14 / 3; m = 135
    A.add(f'<rect width="640" height="270" rx="10" fill="{GRASS}"/><rect y="10" width="640" height="250" fill="{KERB}"/><rect y="18" width="640" height="234" fill="{ASPHALT}"/><path d="M0 25H640M0 245H640" stroke="#fff" stroke-width="3"/>' + lanes('M0 66H640M0 204H640'))
    left, right = f'M-10 {m - 22}H200Q250 {m - 20} 288 {m}Q250 {m + 20} 200 {m + 22}H-10Z', f'M650 {m - 22}H500Q470 {m - 20} 440 {m}Q470 {m + 20} 500 {m + 22}H650Z'
    A.add(f'<clipPath id="island-c"><path d="{left}{right}"/></clipPath><g clip-path="url(#island-c)"><path d="{"".join(f"M{x} {m + 30}l44 -60" for x in range(-40, 660, 22))}" stroke="#fff" stroke-width="6"/></g><path d="{left}{right}" fill="none" stroke="#fff" stroke-width="5"/>')
    show(A, f'<path d="{left}" fill="{NO}" fill-opacity=".45" stroke="{NO}" stroke-width="6"/>', 1.2, 3.5, '1')
    a, b, c, d = 45, 89, 181, 225
    r = Route((-50, c), (700, c)); ghost(A, Route((150, 172), (222, 168, 40), (222, b, 34), (110, b)), 1.1, 3.4, '1')
    ride(A, car(GREEN), r, [(0, 0), (1.6, 160), (2.9, 195), (W, 750)], 175); tick(A, False, 222, m, 1.3, 3.4, '1')
    r = Route((-50, c), (170, c, 40), (260, d, 40), (398, d, 60), (398, a, 70), (-60, a)); ride(A, car(GREEN), r, [(W, 0), (W + 1.6, 300), (W + 3, 540), (2 * W, r.len)], None); tick(A, True, 340, m, W + 1.9, W + 4)
    ride(A, TRUCK, Route((250, d), (720, d)), [(2 * W, 0), (13.7, 170)], None, gone=(13.6, 14))
    r = Route((-50, d), (90, d, 40), (190, c, 40), (440, c, 40), (540, d, 40), (700, d)); ride(A, car(GREEN), r, [(2 * W, 0), (14, r.len)], None); tick(A, True, 340, m, 2 * W + 1.5, 13.5)
    A.steps([(0, W), (W, 2 * W), (2 * W, 14)]); A.save()

# ── Traffic lights (lesson 2.2) ──────────────────────────────────────────────
LAMP = {'red': '#ff3b30', 'yellow': '#ffc61a', 'green': '#2fc25b'}
def lamp(A, x, y, r, col, on, still, sign=''):
    """on = list of (from, to) times; sign = figure cut into the lamp."""
    ts = [q for a, b in on for q in (a - .06, a + .06, b - .06, b + .06) if 0 <= q <= A.dur]
    val = lambda t: max(min(ramp(t, a - .06, a + .06) if a > 0 else 1, 1 - ramp(t, b - .06, b + .06) if b < A.dur else 1) for a, b in on)
    A.add(f'<g transform="translate({x} {y})"><circle r="{r}" fill="#3c434b"/>' + (f'<g fill="#59616a" stroke="#59616a">{sign}</g>' if sign else ''))
    lit = f'<circle r="{r + 5}" fill="{col}" opacity=".25"/>' + (f'<circle r="{r}" fill="#1d2126"/><g fill="{col}" stroke="{col}">{sign}</g>' if sign else f'<circle r="{r}" fill="{col}"/><ellipse cx="-{r * .3:.1f}" cy="-{r * .4:.1f}" rx="{r * .4:.1f}" ry="{r * .25:.1f}" fill="#fff" opacity=".45"/>')
    A.move(lit, lambda t: {'opacity': f(val(t))}, {'opacity': str(still)}, ts); A.add('</g>')
def box(x, y, w, h): return f'<rect x="{x + w / 2 - 5}" y="{y + h}" width="10" height="{250 - y - h}" fill="#6b747d"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#1d2126" stroke="#fff" stroke-width="4"/>'

def vehicle_lights():
    A = Anim('vehicle-lights', 640, 250, 13); R, RY, G, Y = (0, 3.5), (3.5, 5.5), (5.5, 9.5), (9.5, 13)
    A.add(f'<clipPath id="vehicle-lights-c"><rect x="124" width="516" height="250" rx="10"/></clipPath><rect width="116" height="250" rx="10" fill="#dcebf3"/><g clip-path="url(#vehicle-lights-c)"><rect x="124" width="516" height="250" fill="{GRASS}"/><path d="M124 34H468V0H588V34H640V216H588V250H468V216H124Z" fill="{KERB}"/><path d="M124 44H478V0H578V44H640V206H578V250H478V206H124Z" fill="{ASPHALT}"/>' + tree(180, 16, 12) + tree(320, 18, 10) + tree(240, 236, 11) + tree(614, 16, 11))
    A.add(f'<path d="M124 125H404M640 125H606" stroke="{AMBER}" stroke-width="4"/><path d="M528 0V22M528 228V250" stroke="{AMBER}" stroke-width="4"/>' + zebra(426, 44, 206, 38) + '<path d="M412 127V206" stroke="#fff" stroke-width="7"/>')
    r = Route((80, 166), (700, 166)); S = 290                         # S = waiting at the line
    ride(A, car(GREEN), r, [(0, S), (5.7, S), (8.4, r.len)], S); ride(A, car(BLUE), r, [(.2, 0), (2.8, S - 82), (6.2, S - 82), (9.4, 425), (10.7, r.len)], S - 82)
    ride(A, car(GREEN), r, [(9.4, 0), (12.3, S), (13, S)], None); A.add('</g>' + box(28, 34, 60, 166))
    lamp(A, 58, 66, 20, LAMP['red'], [(0, 5.5)], 1); lamp(A, 58, 117, 20, LAMP['yellow'], [RY, Y], 0); lamp(A, 58, 168, 20, LAMP['green'], [G], 0)
    A.steps([R, RY, G, Y]); A.save()

STAND = '<circle cy="-12" r="4"/><path d="M0 -5V4M-3 4V14M3 4V14M-6 -4V4M6 -4V4" stroke-width="4" stroke-linecap="round"/><path d="M-4 -6H4V5H-4Z"/>'
WALK = '<circle cx="1" cy="-13" r="4"/><path d="M0 -5L-1 4M-1 4L6 13M-1 4L-8 13M0 -5L8 2M0 -5L-8 1" stroke-width="4" stroke-linecap="round" fill="none"/>'
def pedestrian_lights():
    A = Anim('pedestrian-lights', 640, 250, 12); go = 5
    A.add(f'<clipPath id="pedestrian-lights-c"><rect x="164" width="476" height="250" rx="10"/></clipPath><rect width="156" height="250" rx="10" fill="#dcebf3"/><g clip-path="url(#pedestrian-lights-c)"><rect x="164" width="476" height="250" fill="{GRASS}"/><path d="M164 28H640V222H164Z" fill="{KERB}"/><path d="M164 44H640V206H164Z" fill="{ASPHALT}"/>' + tree(220, 14, 11) + tree(560, 14, 11) + tree(250, 238, 10) + tree(600, 238, 10))
    A.add(f'<path d="M164 125H348M452 125H640" stroke="{AMBER}" stroke-width="4"/>' + zebra(375, 44, 206) + '<path d="M358 128V206M442 44V122" stroke="#fff" stroke-width="6"/>')
    e, w = Route((120, 166), (700, 166)), Route((690, 84), (110, 84)); se, sw = 200, 212
    for r, s, c, q in ((e, se, GREEN, 0), (w, sw, BLUE, .4)):
        ride(A, car(c), r, [(0, s), (.3 + q, s), (3 + q, r.len)], None); ride(A, car(c), r, [(3 + q, 0), (5 + q, s), (12, s)], s)
    y = lambda t: 244 - 26 * ramp(t, .6, 2) - 188 * max(0, min(1, (t - go - .7) / 4.3))
    walker(A, '#ff8a3d', lambda t: (400, y(t)), .6, 10.8, {'transform': at(400, 130)}, lambda t: .7 < t < 1.9 or go + .7 < t < go + 5)
    A.add('</g>' + box(16, 40, 58, 108) + box(88, 40, 50, 140))
    lamp(A, 45, 69, 20, LAMP['red'], [(0, go)], 0, STAND); lamp(A, 45, 119, 20, LAMP['green'], [(go, 12)], 1, WALK)
    lamp(A, 113, 67, 16, LAMP['red'], [(go - .6, 12)], 1); lamp(A, 113, 110, 16, LAMP['yellow'], [(go - 1.8, go - .6)], 0); lamp(A, 113, 153, 16, LAMP['green'], [(0, go - 1.8)], 0)
    A.steps([(0, go), (go, 12)]); A.save()

# ── Traffic police (lesson 2.2) ──────────────────────────────────────────────
# Left: the officer making the signal. Right: the same junction from above, same way round, so left and right agree.
# Uniform as worn by Addis Ababa traffic police: light blue shirt, navy trousers, black belt, white peaked cap.
SKIN2, SHIRT, SHIRT2, NAVY, BELT = '#75472e', '#8ec5ee', '#6ba6d8', '#1f2b4a', '#15181f'
HAND_OPEN = f'<path d="M-6 -2H6L7.500 9Q7 14 0 14T-7.500 9Z" fill="{SKIN}"/><path d="M-5.400 11L-7 21M-1.900 12L-2.400 24M1.900 12L2.200 23.500M5.300 11L6.600 20" stroke="{SKIN}" stroke-width="3.500" stroke-linecap="round"/><path d="M6 5L12 11" stroke="{SKIN}" stroke-width="3.800" stroke-linecap="round"/>'
HAND_FLAT = f'<path d="M-5 -2H5Q7.500 6 6 15Q5 24 1 25Q-4 25 -5.500 15Q-7 6 -5 -2Z" fill="{SKIN}"/><path d="M4.500 5L9.500 12" stroke="{SKIN}" stroke-width="3.800" stroke-linecap="round"/><path d="M0 14V23" stroke="{SKIN2}" stroke-width="1"/>'
def limb(A, x, y, pose, still, hand, times, side):
    """Arm from the shoulder. pose(t) → shoulder and elbow angle (0 hangs straight down) and, for an arm
    that sweeps in front of the chest, how much of the forearm is seen: 1 out to the side, -1 folded in."""
    look = lambda p: at(0, 36, p[1]) + (f' scale(1,{f(p[2])})' if len(p) > 2 else '')
    fore = f'<path d="M0 0V32" stroke="{NAVY}" stroke-width="16" stroke-linecap="round"/><path d="M0 0V32" stroke="{SHIRT}" stroke-width="13" stroke-linecap="round"/><path d="M{4 * side} 1V30" stroke="{SHIRT2}" stroke-width="3.500" stroke-linecap="round"/><path d="M-7 33H7V37H-7Z" fill="{SHIRT2}"/><g transform="translate(0 39) scale({-side} 1)">{hand}</g>'
    up = f'<path d="M0 0V36" stroke="{NAVY}" stroke-width="19" stroke-linecap="round"/><path d="M0 0V36" stroke="{SHIRT}" stroke-width="16" stroke-linecap="round"/><path d="M{5 * side} 2V34" stroke="{SHIRT2}" stroke-width="4" stroke-linecap="round"/><path d="M-6 10L0 15L6 10M-6 16L0 21L6 16" stroke="{NAVY}" stroke-width="2.600" fill="none"/>'
    if times:
        fore = A.el(fore, lambda t: {'transform': look(pose(t))}, {'transform': look(still)}, times)
        return A.el(up + fore, lambda t: {'transform': at(x, y, pose(t)[0])}, {'transform': at(x, y, still[0])}, times)
    return f'<g transform="translate({x} {y}) rotate({still[0]})">{up}<g transform="translate(0 36) rotate({still[1]})">{fore}</g></g>'

def torso(back):
    s = f'<path d="M-7 -14H7V6H-7Z" fill="{SKIN2}"/><path d="M-28 82L-31 140H-2L0 100 2 140H31L28 82Z" fill="{NAVY}"/>'
    s += f'<path d="M-11 0Q-31 3 -36 14Q-31 30 -28 82H28Q31 30 36 14Q31 3 11 0Q0 {4 if back else 9} -11 0Z" fill="{SHIRT}" stroke="{NAVY}" stroke-width="1.500"/><path d="M13 1Q31 3 36 14Q31 30 28 82H19Q24 40 13 1Z" fill="{SHIRT2}" opacity=".7"/>'
    s += f'<path d="M-31 6L-16 1L-14 7L-30 13ZM31 6L16 1L14 7L30 13Z" fill="{NAVY}"/>'                       # shoulder boards
    if back: s += f'<path d="M0 14V78" stroke="{SHIRT2}" stroke-width="2"/><path d="M-24 22Q0 30 24 22" stroke="{SHIRT2}" stroke-width="2" fill="none"/>'
    else: s += (f'<path d="M-12 -1L0 12L12 -1L8 -5H-8Z" fill="{SHIRT}" stroke="{NAVY}" stroke-width="1.500"/><path d="M-3 9H3L5 40 0 47-5 40Z" fill="{NAVY}"/><path d="M0 48V80" stroke="{SHIRT2}" stroke-width="2"/>'
                f'<path d="M-24 27H-9V44H-24ZM9 27H24V44H9Z" fill="none" stroke="{SHIRT2}" stroke-width="2"/><path d="M-24 27H-9V32L-16.500 35-24 32ZM9 27H24V32L16.500 35 9 32Z" fill="{SHIRT2}"/><circle cx="17" cy="23" r="3.500" fill="{AMBER}"/><rect x="-23" y="21" width="12" height="3.500" fill="#fff"/>')
    s += f'<path d="M-29 76H29V86H-29Z" fill="{BELT}"/>' + ('' if back else '<rect x="-6" y="75" width="12" height="12" rx="2" fill="#d9dfe3"/><rect x="-2.500" y="78.500" width="5" height="5" fill="#8b949c"/>')
    return s
def face(back):
    cap = f'<path d="M-18 -37Q-28 -50 -15 -56Q0 -62 15 -56Q28 -50 18 -37Z" fill="#fff" stroke="{NAVY}" stroke-width="1.500"/><path d="M6 -58Q27 -53 18 -37H8Q14 -48 6 -58Z" fill="#dbe3ea"/><path d="M-18 -40H18V-33H-18Z" fill="{NAVY}"/>'
    if back: return f'<path d="M-14 -36V-20Q-12 -9 0 -9T14 -20V-36Z" fill="{SKIN}"/><path d="M-14.500 -36V-22Q-12 -15 0 -15T14.500 -22V-36Z" fill="#241a16"/><path d="M-16 -27V-20M16 -27V-20" stroke="{SKIN}" stroke-width="4" stroke-linecap="round"/>' + cap
    eyes = ''.join(f'<ellipse cx="{x}" cy="-21" rx="3.200" ry="2.300" fill="#fff"/><circle cx="{x}" cy="-21" r="1.700" fill="#1a1411"/>' for x in (-6, 6))
    return (f'<path d="M-15.500 -26V-20M15.500 -26V-20" stroke="{SKIN2}" stroke-width="5" stroke-linecap="round"/><path d="M-14.500 -36V-20Q-13 -4 0 -4T14.500 -20V-36Z" fill="{SKIN}"/><path d="M-15 -36H-12V-26H-15ZM12 -36H15V-26H12Z" fill="#241a16"/>'
            f'<path d="M-9.500 -25.500Q-6 -28 -2.500 -26M2.500 -26Q6 -28 9.500 -25.500" stroke="#241a16" stroke-width="2" fill="none" stroke-linecap="round"/>{eyes}<path d="M0 -20Q2.500 -15 -.500 -14.500" stroke="{SKIN2}" stroke-width="1.600" fill="none" stroke-linecap="round"/><path d="M-4.500 -10Q0 -8 4.500 -10" stroke="#4d2a1b" stroke-width="2" fill="none" stroke-linecap="round"/>'
            + cap + f'<path d="M-18 -34Q0 -27 18 -34Q14 -27 0 -26.500T-18 -34Z" fill="{BELT}"/><circle cy="-46" r="4.500" fill="{AMBER}" stroke="{NAVY}" stroke-width="1"/>')

CX, CY, OFF, CAR = 284, 100, 27, .56
def beat(t, dur, both, beats=4):
    """0 = arm out, 1 = arm drawn in. A beckon is a quick stroke inwards and a slow return, so its direction reads."""
    if t < 1 or t > dur - .5: return 0
    x = ((t - 1) / (dur - 1.5) * beats) % 1
    if both: return .5 - .5 * math.cos(2 * math.pi * x)
    return ramp(x, 0, .42) if x < .6 else 1 - ramp(x, .6, 1)

def arrow_on(pts, both, col=AMBER, w=5):
    """Curved arrow along points; a head at the end (and at the start when the arm goes both ways)."""
    d = 'M' + 'L'.join(f'{f(x)} {f(y)}' for x, y in pts)
    def head(p, q):
        h = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        return f'<path d="M-3 {-w * 1.5:.1f}L{w * 2} 0L-3 {w * 1.5:.1f}Z" fill="{col}" stroke="#1b2026" stroke-width="1.5" stroke-linejoin="round" transform="translate({f(q[0])} {f(q[1])}) rotate({f(h)})"/>'
    return (f'<path d="{d}" fill="none" stroke="#1b2026" stroke-width="{w + 3}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
            + head(pts[-2], pts[-1]) + (head(pts[1], pts[0]) if both else ''))

def mix(p, q, u): return tuple(a + (b - a) * u for a, b in zip(p, q))
def tip(side, pose, r):
    a = math.radians(pose[0]); b = a + math.radians(pose[1]); k = pose[2] if len(pose) > 2 else 1
    return 29 * side - 36 * math.sin(a) - r * k * math.sin(b), 15 + 36 * math.cos(a) + r * k * math.cos(b)

def top_arm(A, side, out, inn, move, palm):
    """An arm of the officer seen from above; out / inn = (elbow, hand). move(t) → how far from out to inn."""
    sh = (9 * side, 0); ts = [i / 20 for i in range(int(A.dur * 20) + 1)]
    pts = lambda u: (mix(out[0], inn[0], u), mix(out[1], inn[1], u))
    def seg(i, h, col):
        def look(u):
            e, hand = pts(u); a, b = (sh, e) if i == 0 else (e, hand); ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            return {'transform': at(a[0], a[1], ang) + f' scale({f(max(.05, math.dist(a, b) / 10))},1)'}
        return A.el(f'<rect x="0" y="{-h / 2}" width="10" height="{h}" fill="{col}"/>', lambda t: look(move(t)), look(move(0)), ts)
    def dot(i, r, col, inner=''):
        return A.el(inner or f'<circle r="{r}" fill="{col}"/>', lambda t: {'transform': at(*pts(move(t))[i])}, {'transform': at(*pts(move(0))[i])}, ts)
    hand = f'<circle r="4.6" fill="{SKIN}" stroke="#fff" stroke-width="1.2"/>'
    if palm: hand = f'<rect x="-5.5" y="-3" width="11" height="6" rx="3" fill="{SKIN}" stroke="#fff" stroke-width="1.2" transform="rotate({palm[0]})"/>'
    A.add(dot(0, 4.6, '#fff') + seg(0, 9.4, '#fff') + seg(1, 8.4, '#fff') + seg(0, 7, SHIRT) + dot(0, 3.5, SHIRT) + seg(1, 6, SHIRT) + dot(1, 0, '', hand))

def police(n, dur, arms, over, body_x, back, top, cars, lines, arrows, moves=()):
    """arms: {side: (pose, still, hand, times)}; side -1 is on the left of the picture. top: arm drawn from above."""
    A = Anim(f'police-{n}', 400, 200, dur); k = .84
    A.add(f'<clipPath id="police-{n}-a"><rect width="160" height="200" rx="10"/></clipPath><clipPath id="police-{n}-b"><rect x="168" width="232" height="200" rx="10"/></clipPath><g clip-path="url(#police-{n}-a)"><rect width="160" height="200" fill="#efe4cc"/><circle cx="{body_x}" cy="96" r="76" fill="#f7efdd"/><g transform="translate({body_x} 92) scale({k})">')
    parts = {}
    for s in (-1, 1):
        pose, still, hand, times = arms.get(s, (None, (-8 * s, 3 * s), HAND_FLAT, None)); parts[s] = limb(A, 29 * s, 15, pose, still, hand, times, s)
    A.add(''.join(parts[s] for s in (-1, 1) if not over.get(s)) + torso(back) + face(back) + ''.join(parts[s] for s in (-1, 1) if over.get(s)))
    for side, p0, p1, kind in moves:                               # which way the hand moves
        flat = len(p0) > 2
        pts = [tip(side, mix(p0, p1, .06 + .82 * i / 14), 72 if not flat else 52) for i in range(15)]
        if flat: pts = [(x, y - 24) for x, y in pts]
        show(A, arrow_on(pts, kind == 'both'), .9, dur - .5, '1')
    A.add('</g></g>')
    # junction from above
    w = 50; q = lambda x, y, dx, dy: f'<path d="M{x} {y}H{x + dx * 200}V{y + dy * 200}H{x}Z" fill="{KERB}"/><path d="M{x + dx * 9} {y + dy * 9}H{x + dx * 200}V{y + dy * 200}H{x + dx * 9}Z" fill="{GRASS}"/>'
    A.add(f'<g clip-path="url(#police-{n}-b)"><rect x="168" width="232" height="200" fill="{ASPHALT}"/>' + q(CX - w, CY - w, -1, -1) + q(CX + w, CY - w, 1, -1) + q(CX - w, CY + w, -1, 1) + q(CX + w, CY + w, 1, 1) + tree(196, 22, 11) + tree(372, 24, 12) + tree(196, 178, 12) + tree(374, 180, 10))
    A.add(f'<path d="M{CX} 0V{CY - w - 6}M{CX} {CY + w + 6}V200M168 {CY}H{CX - w - 6}M{CX + w + 6} {CY}H400" stroke="{AMBER}" stroke-width="3"/><path d="M{CX + 3} {CY + w + 4}H{CX + w}M{CX - 3} {CY - w - 4}H{CX - w}M{CX - w - 4} {CY + 3}V{CY + w}M{CX + w + 4} {CY - 3}V{CY - w}" stroke="#fff" stroke-width="4"/>')
    for d, a, b in lines: show(A, f'<path d="{d}" stroke="#ff4a3d" stroke-width="8" stroke-linecap="round"/>', a, b, '1')
    for r, a, b in arrows:
        x, y, h = r.at(r.len); show(A, f'<path d="{r.d(0)}" fill="none" stroke="#49d17d" stroke-width="5" stroke-dasharray="9 6"/><path d="M-3 -9 13 0 -3 9Z" fill="#49d17d" transform="translate({f(x)} {f(y)}) rotate({f(h)})"/>', a, b, '1')
    for c in cars: ride(A, car(c[0]), c[1], c[2], c[3], CAR, c[4] if len(c) > 4 else ())
    turn = 180 if back else 0
    A.add(f'<circle cx="{CX}" cy="{CY}" r="18.5" fill="#fff"/><circle cx="{CX}" cy="{CY}" r="18.5" fill="none" stroke="#e2574c" stroke-width="3.500" stroke-dasharray="9.687 9.687"/><g transform="translate({CX} {CY}) rotate({turn}) scale(1.45)">')
    both = any(m[3] == 'both' for m in moves)
    for side, out, inn, palm in top:
        if inn:
            top_arm(A, side, out, inn, lambda t: beat(t, dur, both), palm)
            pts = [mix(out[1], inn[1], .08 + .84 * i / 10) for i in range(11)]
            pts = [(9 * side + (x - 9 * side) * 1.3, y * 1.3 + 3) for x, y in pts]
            show(A, arrow_on(pts, both, AMBER, 2.8), .9, dur - .5, '1')
        else:                                                      # stop: the arm goes out and stays
            A.add(f'<path d="M{9 * side} 0L{out[0][0]} {out[0][1]}L{out[1][0]} {out[1][1]}" stroke="#fff" stroke-width="9.400" fill="none" stroke-linejoin="round" stroke-linecap="round"/><path d="M{9 * side} 0L{out[0][0]} {out[0][1]}L{out[1][0]} {out[1][1]}" stroke="{SHIRT}" stroke-width="6.500" fill="none" stroke-linejoin="round" stroke-linecap="round"/>'
                  f'<rect x="-6" y="-3" width="12" height="6" rx="3" fill="{SKIN}" stroke="#fff" stroke-width="1.200" transform="translate({out[1][0]} {out[1][1]}) rotate({palm[0]})"/>')
    A.add(f'<ellipse rx="13" ry="7.500" fill="{SHIRT}" stroke="#fff" stroke-width="1.400"/><path d="M-11 -2H-5M5 -2H11" stroke="{NAVY}" stroke-width="3"/><path d="M-7.500 1.500Q-9 13.500 0 13.500T7.500 1.500Z" fill="{BELT}" stroke="#fff" stroke-width="1.400"/><circle r="7.500" fill="#fff" stroke="{NAVY}" stroke-width="1.400"/><circle cy="3.500" r="1.800" fill="{AMBER}"/></g></g>')
    import re
    A.body = [re.sub(r'(\.\d)00\b', r'\1', b) for b in A.body]; A.save()

def hold(up, rest, dur, t0=.6, t1=1.2):
    """Raise, hold still, lower: the stop signals."""
    k = lambda t: ramp(t, t0, t1) - ramp(t, dur - .5, dur - .05)
    return (lambda t: tuple(r + (u - r) * k(t) for u, r in zip(up, rest))), up, HAND_OPEN, [0, *(t0 + (t1 - t0) * i / 8 for i in range(9)), *(dur - .5 + .45 * i / 5 for i in range(6)), dur]
def wave(p, q, rest, dur, both=False, still=None):
    """Raise, then make the come-on movement: p is the arm out, q drawn in."""
    def pose(t):
        k = ramp(t, .5, 1) - ramp(t, dur - .5, dur - .05)
        return mix(rest, mix(p, q, beat(t, dur, both)), k)
    return pose, still or mix(p, q, .5), HAND_FLAT, [dur * i / 150 for i in range(151)]

def police_all():
    S, N, W, E = (CX + OFF, 240), (CX - OFF, -40), (130, CY + OFF), (440, CY - OFF); far = 300
    ways = {'S': Route(S, (CX + OFF, -60)), 'N': Route(N, (CX - OFF, 260)), 'W': Route(W, (460, CY + OFF)), 'E': Route(E, (110, CY - OFF))}
    right = {'S': Route(S, (CX + OFF, CY + OFF, 22), (460, CY + OFF)), 'W': Route(W, (CX - OFF, CY + OFF, 22), (CX - OFF, 260)), 'E': Route(E, (CX + OFF, CY - OFF, 22), (CX + OFF, -60))}
    wait = {'S': 240 - (CY + 75), 'N': CY - 75 + 40, 'W': CX - 75 - 130, 'E': 440 - CX - 75}
    bar = {'S': f'M{CX + 4} {CY + 54}H{CX + 48}', 'N': f'M{CX - 4} {CY - 54}H{CX - 48}'}
    short = {'S': Route((CX + OFF, CY + 46), (CX + OFF, 14)), 'W': Route((CX - 46, CY + OFF), (380, CY + OFF)), 'E': Route((CX + 46, CY - OFF), (188, CY - OFF))}
    bend = {'S': Route((CX + OFF, CY + 46), (CX + OFF, CY + OFF, 14), (380, CY + OFF)), 'W': Route((CX - 46, CY + OFF), (CX - OFF, CY + OFF, 14), (CX - OFF, 184)), 'E': Route((CX + 46, CY - OFF), (CX + OFF, CY - OFF, 14), (CX + OFF, 16))}
    def stop(k, c, late=0): D = 6; return (c, ways[k], [(late, 0), (2.4 + late, wait[k]), (D, wait[k])], wait[k], (D - .45, D - .1))
    def go(k): D = 7.5; w = wait[k]; return [(BLUE, ways[k], [(0, w), (1.6, w), (4, ways[k].len)], w + 62), (GREEN, right[k], [(0, w - 42), (2.1, w - 42), (3.6, w), (6.6, right[k].len)], w - 42)]
    L, R0 = (-8, 3), (8, -3); T = 7.5
    seen = lambda k: ([], [(short[k], 1.2, 6.4), (bend[k], 1.2, 6.4)])
    U1, U2, U3 = (-128, -42), (89, 2), (-160, -14)
    police(1, 6, {1: hold(U1, L, 6)}, {}, 68, False, [(1, ((17, 6), (15, 17)), None, (0,))], [stop('S', BLUE)], [(bar['S'], 1, 5.6)], [])
    police(2, 6, {-1: hold(U2, R0, 6)}, {}, 111, False, [(-1, ((-19, 0), (-30, 0)), None, (90,))], [stop('N', GREEN)], [(bar['N'], 1, 5.6)], [])
    police(3, 6, {-1: hold(U2, R0, 6), 1: hold(U3, L, 6)}, {}, 111, False, [(-1, ((-19, 0), (-30, 0)), None, (90,)), (1, ((17, 3), (19, 10)), None, (0,))], [stop('S', BLUE), stop('N', GREEN, .2)], [(bar['S'], 1, 5.6), (bar['N'], 1, 5.6)], [])
    a, b = (82, 6, .8), (80, 10, -.92)
    police(4, T, {-1: wave(a, b, (8, -3, 1), T, still=b)}, {-1: 1}, 100, False, [(-1, ((-20, 1), (-31, 2)), ((-20, 4), (-5, 13)), None)], go('W'), *seen('W'), [(-1, a, b, 'beckon')])
    a, b = (-128, -40), (-134, -100)
    police(5, T, {1: wave(a, b, L, T)}, {1: 1}, 66, False, [(1, ((19, 4), (21, 20)), ((19, -1), (6, -6)), None)], go('S'), *seen('S'), [(1, a, b, 'beckon')])
    a, b = (-18, -4), (-58, -10)
    police(6, T, {1: wave(a, b, L, T, both=True)}, {}, 48, True, [(-1, ((-17, -4), (-25, -11)), ((-17, 5), (-24, 14)), None)], go('S'), *seen('S'), [(1, a, b, 'both')])
    a, b = (-72, -62), (-62, -142)
    police(7, T, {1: wave(a, b, L, T)}, {1: 1}, 55, False, [(1, ((20, 1), (32, 3)), ((20, 4), (6, 12)), None)], go('E'), *seen('E'), [(1, a, b, 'beckon')])

# ── Two-stroke engine (lesson 4.1) ───────────────────────────────────────────
def two_stroke():
    A = Anim('two-stroke', 300, 356, 7); T = A.dur; main = '#a05d0c'; R, L, CX, CY, HEAD = 38, 112, 150, 286, 104
    ang = lambda t: (180 + t / T * 360) % 360; run = lambda t: 180 + t / T * 360    # starts with the piston at the bottom
    when = lambda a: ((a - 180) % 360) / 360 * T
    pin = lambda t: CY - (R * math.cos(math.radians(run(t))) + math.sqrt(L * L - (R * math.sin(math.radians(run(t)))) ** 2)); crown = lambda t: pin(t) - 26
    S = when(75); mix = '#bfe0f5'
    A.add(f'<rect x="88" y="{HEAD}" width="152" height="150" rx="8" fill="#aeb6bd"/><rect x="88" y="{HEAD}" width="30" height="142" fill="#aeb6bd"/><circle cx="{CX}" cy="{CY}" r="64" fill="{mix}" stroke="#aeb6bd" stroke-width="8"/>')
    A.add(f'<path d="M190 174H208Q220 174 220 188V240Q220 256 200 262" fill="none" stroke="{mix}" stroke-width="16"/><path d="M34 166H110" stroke="#e1e3e5" stroke-width="18"/><path d="M34 156H88M34 176H88" stroke="#8b949c" stroke-width="4"/><path d="M34 206H110" stroke="{mix}" stroke-width="18"/><path d="M34 196H88M34 216H88" stroke="#8b949c" stroke-width="4"/>')
    cols = [(0, '#ff8a2a'), (45, '#f2622e'), (110, '#e9a27c'), (150, '#cfd6db'), (200, '#d6ecfa'), (300, '#a9d2ec'), (357, '#8fbfe0'), (360, '#ff8a2a')]
    def gas(t):
        a = ang(t)
        for (a0, c0), (a1, c1) in zip(cols, cols[1:]):
            if a <= a1: k = (a - a0) / (a1 - a0); return '#' + ''.join(f'{round(int(c0[i:i+2], 16) * (1 - k) + int(c1[i:i+2], 16) * k):02x}' for i in (1, 3, 5))
    A.move(f'<rect x="105" y="{HEAD}" width="90" height="142"/>', lambda t: {'fill': gas(t)}, {'fill': gas(S)}, [when(a) for a, _ in cols[:-1]] + [when(359.9)])
    A.add('<clipPath id="two-stroke-cyl"><rect x="104" y="100" width="92" height="146"/></clipPath><g clip-path="url(#two-stroke-cyl)">')
    A.move(f'<rect x="104" y="0" width="92" height="170" fill="{mix}"/>', lambda t: {'transform': at(0, crown(t) + 20)}, {'transform': at(0, crown(S) + 20)})
    A.add('</g>'); A.add(f'<rect x="105" y="236" width="90" height="16" fill="{mix}"/>')
    A.move(f'<path d="M-13 0 -9 -{R}A9 9 0 0 1 9 -{R}L13 0 22 20A30 30 0 0 1 -22 20Z" fill="{main}"/><circle r="9" fill="#fff" stroke="{main}" stroke-width="4"/>', lambda t: {'transform': at(CX, CY, run(t))}, {'transform': at(CX, CY, run(S))}, [0, T])
    # mixture: in below the piston, then up the side passage, then squeezed
    def along(P, k):
        k = min(.9999, max(0, k)) * (len(P) - 1); i = int(k); u = k - i; return P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u
    for j in range(9):
        cx_, cy_ = 112 + j * 53 % 78, 236 + j * 31 % 26 + (12 if j % 2 else 0); gx, u = 113 + j * 37 % 75, .2 + (j * 29 % 62) / 100; col = '#e09a00' if j % 3 == 0 else '#3f97cf'
        def low(t, j=j, cx_=cx_, cy_=cy_, gx=gx, u=u):
            a = (ang(t) - 305) % 360                                  # 0 = the lower port opens
            if a < 190: p = along([(38, 206), (96, 206), (116, 214), (cx_, cy_)], (a - j * 5) / 60); o = ramp(a, j * 5, j * 5 + 8)
            else: p = along([(cx_, cy_), (200, 262), (220, 236), (220, 190), (206, 174), (gx, HEAD + u * (crown(t) - HEAD))], (a - 190 - j * 3) / 62); o = 1 - ramp(a, 281, 283)
            return {'transform': at(*p), 'opacity': f(o)}
        s = low(S); s['opacity'] = '1' if float(s['opacity']) > .5 else '0'; A.move(f'<circle r="4" fill="{col}"/>', low, s, [T * i / 64 for i in range(65)] + [when(305 + 281), when(305 + 283.5)])
        def high(t, gx=gx, u=u): a = ang(t); return {'transform': at(gx, HEAD + u * (crown(t) - HEAD)), 'opacity': f(ramp(a, 226, 228) * (1 - ramp(a, 355, 359)))}
        A.move(f'<circle r="4" fill="{col}"/>', high, {'opacity': '0'}, [when(226 + 134 * i / 20) for i in range(20)] + [when(228), when(355), when(359.5)])
    for j in range(8):
        gx, u = 113 + j * 41 % 75, .25 + (j * 23 % 58) / 100
        def smoke(t, j=j, gx=gx, u=u):
            a = ang(t); y = HEAD + u * (crown(t) - HEAD); return {'transform': at(*along([(gx, y), (118, 166), (90, 166), (40, 166)], (a - 122 - j * 4) / 62)), 'opacity': f(ramp(a, 70, 100) * (1 - ramp(a, 176 + j * 4, 186 + j * 4)))}
        A.move('<circle r="5" fill="#6e767d"/>', smoke, {'opacity': '0'}, [when(70 + 150 * i / 26) for i in range(27) if abs(when(70 + 150 * i / 26)) > .01])
    rod = lambda t: math.degrees(math.asin(R * math.sin(math.radians(run(t))) / L))
    A.move(f'<path d="M-6 0 -8 {L}H8L6 0Z" fill="#5d666e"/><circle cy="{L}" r="11" fill="#5d666e"/><circle cy="{L}" r="4.5" fill="#fff"/>', lambda t: {'transform': at(CX, pin(t), -rod(t))}, {'transform': at(CX, pin(S), -rod(S))})
    A.move('<path d="M-45 -26H45V40H22V12H-22V40H-45Z" fill="#7b858e"/><path d="M-45 -18H45M-45 -9H45" stroke="#e4e8eb" stroke-width="3"/><circle r="6" fill="#fff" stroke="#454d55" stroke-width="3"/>', lambda t: {'transform': at(CX, pin(t))}, {'transform': at(CX, pin(S))})
    A.add(f'<path d="M84 {HEAD}V74Q84 62 96 62H204Q216 62 216 74V{HEAD}Z" fill="#aeb6bd"/><path d="M84 74H216M84 86H216" stroke="#8b949c" stroke-width="3"/><path d="M145 34H155V50H158V66H154V{HEAD + 2}H146V66H142V50H145Z" fill="#fff" stroke="#454d55" stroke-width="2.5"/><path d="M150 18V34" stroke="{INK}" stroke-width="4"/>')
    t0 = T / 2 - .2
    A.move('<path d="M0 -13 4 -4 13 -3 6 4 9 13 0 8 -9 13 -6 4 -13 -3 -4 -4Z" fill="#ffd60a" stroke="#fff" stroke-width="1.5"/>', lambda t: {'transform': at(CX, HEAD + 12, 0, .6 + .7 * fade(t, t0, t0 + .9, .3)), 'opacity': f(fade(t, t0, t0 + .9, .2))}, {'opacity': '0'}, [t0 + i * .09 for i in range(11)])
    A.move(''.join(f'<path d="M{x} {HEAD + 6}q{w} 14 0 {h}q-{w} -{h - 14} 0 -{h}Z" fill="#ffd36b"/>' for x, w, h in ((122, 8, 24), (150, 11, 32), (178, 8, 24))), lambda t: {'opacity': f(.9 * fade(t, T / 2 + .25, T / 2 + 1.7, .4))}, {'opacity': '.9'}, [T / 2 + q for q in (.25, .45, .65, 1.3, 1.5, 1.7)])
    for up in (1, 0):
        q = 0 if up else T / 2; d = f'<path d="M0 {"-20V6" if not up else "20V-6"}" stroke="{main}" stroke-width="8"/><path d="M-12 {4 if not up else -4}H12L0 {22 if not up else -22}Z" fill="{main}"/>'
        A.add('<g transform="translate(262 160)">'); show(A, d, q, q + T / 2, '0' if up else '1', .15); A.add('</g>')
    A.steps([(0, T / 2), (T / 2, T)]); A.save()

if __name__ == '__main__':
    four_stroke(); two_stroke(); both_lines(); crosswalk(); dashed(); solid(); one_way(); island(); vehicle_lights(); pedestrian_lights(); police_all()
