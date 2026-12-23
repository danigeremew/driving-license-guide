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
FUEL, HIGH, STEEL, DARK, OIL, MAIN = '#f0a818', '#d1481f', '#aeb6bd', '#454d55', '#c08a12', '#a05d0c'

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
def four_stroke(diesel=False):
    A = Anim('diesel-four-stroke' if diesel else 'four-stroke', 300, 356, 10); T = A.dur; main = '#a05d0c'
    R, L, CX, CY, HEAD = 38, 112, 150, 286, 104
    ang = lambda t: t / T * 720                                     # crank angle; 0 = piston at the top
    pin = lambda t: CY - (R * math.cos(math.radians(ang(t))) + math.sqrt(L * L - (R * math.sin(math.radians(ang(t)))) ** 2))
    crown = lambda t: pin(t) - 26
    lift = lambda t, a: 13 * math.sin(math.radians(ang(t) - a)) ** 2 if a <= ang(t) <= a + 180 else 0
    S = T * 445 / 720                                               # still picture: early in the power stroke
    # cylinder, coloured by what is inside it
    cols = [(0, '#d6ecfa'), (180, '#bfe0f5'), (345, '#8fbfe0'), (362, '#ff8a2a'), (400, '#f2622e'), (520, '#e9a27c'), (560, '#c3c7cb'), (700, '#d3d6d9'), (720, '#d6ecfa')]
    if diesel: cols[2:4] = [(335, '#efb08a'), (366, '#ff9a4a')]          # squeezed air gets hot
    def gas(t):
        a = ang(t)
        for (a0, c0), (a1, c1) in zip(cols, cols[1:]):
            if a <= a1:
                k = (a - a0) / (a1 - a0); return '#' + ''.join(f'{round(int(c0[i:i+2], 16) * (1 - k) + int(c1[i:i+2], 16) * k):02x}' for i in (1, 3, 5))
    A.add(f'<rect x="88" y="{HEAD}" width="124" height="142" rx="4" fill="#aeb6bd"/><circle cx="{CX}" cy="{CY}" r="64" fill="#dfe3e6" stroke="#aeb6bd" stroke-width="8"/>')
    A.move(f'<rect x="105" y="{HEAD}" width="90" height="142"/>', lambda t: {'fill': gas(t)}, {'fill': gas(S)}, [T * a / 720 for a, _ in cols])
    # everything under the piston
    A.add(f'<clipPath id="{A.name}-cyl"><rect x="104" y="100" width="92" height="140"/></clipPath><g clip-path="url(#{A.name}-cyl)">')
    A.move('<rect x="104" y="0" width="92" height="170" fill="#dfe3e6"/>', lambda t: {'transform': at(0, crown(t) + 20)}, {'transform': at(0, crown(S) + 20)})
    A.add(f'</g><path d="M88 246H105V252H88ZM195 246H212V252H195Z" fill="#aeb6bd"/><circle cx="{CX}" cy="{CY}" r="60" fill="#eef0f2"/><rect x="105" y="222" width="90" height="26" fill="#eef0f2"/>')
    # crank, rod, piston
    A.move(f'<path d="M-13 0 -9 -{R}A9 9 0 0 1 9 -{R}L13 0 22 20A30 30 0 0 1 -22 20Z" fill="{main}"/><circle r="9" fill="#fff" stroke="{main}" stroke-width="4"/>', lambda t: {'transform': at(CX, CY, ang(t))}, {'transform': at(CX, CY, ang(S))}, [0, T])
    rod = lambda t: math.degrees(math.asin(R * math.sin(math.radians(ang(t))) / L))
    A.move(f'<path d="M-6 0 -8 {L}H8L6 0Z" fill="#5d666e"/><circle cy="{L}" r="11" fill="#5d666e"/><circle cy="{L}" r="4.5" fill="#fff"/>', lambda t: {'transform': at(CX, pin(t), -rod(t))}, {'transform': at(CX, pin(S), -rod(S))})
    top, ring = ('-26H-22Q-18 -10 0 -10T22 -26H45', '-45 -18H-23M23 -18H45M-45 -6H45') if diesel else ('-26H44', '-44 -18H44M-44 -9H44')
    A.move(f'<path d="M-{45 if diesel else 44} {top}V22H20V10H-20V22H-{45 if diesel else 44}Z" fill="#7b858e"/><path d="M{ring}" stroke="#e4e8eb" stroke-width="3"/><circle r="6" fill="#fff" stroke="#454d55" stroke-width="3"/>', lambda t: {'transform': at(CX, pin(t))}, {'transform': at(CX, pin(S))})
    # head with intake (left) and exhaust (right) ports
    A.add(f'<rect x="80" y="54" width="140" height="{HEAD - 54}" rx="6" fill="#aeb6bd"/><path d="M34 70H96Q126 70 126 {HEAD}" fill="none" stroke="#cfe8f8" stroke-width="22"/><path d="M266 70H204Q174 70 174 {HEAD}" fill="none" stroke="#e1e3e5" stroke-width="22"/>')
    A.add('<path d="M34 58H80M34 82H80M220 58H266M220 82H266" stroke="#8b949c" stroke-width="4"/>')
    for x, a in ((126, 0), (174, 540)):
        A.move(f'<path d="M{x} 30V{HEAD - 6}" stroke="#454d55" stroke-width="5"/><path d="M{x - 15} {HEAD}L{x - 4} {HEAD - 9}H{x + 4}L{x + 15} {HEAD}Z" fill="#454d55"/><rect x="{x - 9}" y="26" width="18" height="7" rx="3" fill="{main}"/>', lambda t, a=a: {'transform': at(0, lift(t, a))}, {'transform': at(0, 0)})
    if diesel: A.add(f'<path d="M150 18V6H262" fill="none" stroke="#8b949c" stroke-width="10"/><path d="M150 18V6H262" fill="none" stroke="{FUEL}" stroke-width="5"/><path d="M141 16H159V62H155V{HEAD - 8}L152 {HEAD + 3}H148L145 {HEAD - 8}V62H141Z" fill="#5d666e" stroke="#fff" stroke-width="1.5"/><path d="M150 18V{HEAD - 2}" stroke="{FUEL}" stroke-width="3.500"/>')
    else: A.add(f'<path d="M145 28H155V44H158V60H154V{HEAD + 2}H146V60H142V44H145Z" fill="#fff" stroke="#454d55" stroke-width="2.5"/><path d="M150 14V28" stroke="{INK}" stroke-width="4"/>')
    # air and petrol: in through the left valve, then squeezed
    def path_in(k, x, y):                                           # k 0..1 from the pipe to its place
        P = [(38, 70), (96, 70), (113, 88), (112, HEAD + 8), (x, y)]; k = min(.9999, max(0, k)) * 4; i = int(k); u = k - i
        return P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u
    for j in range(10):
        x, u, t0 = 112 + (j * 37 % 77), .18 + (j * 29 % 67) / 100, T * (12 + j * 12) / 720
        def dot(t, x=x, u=u, t0=t0):
            px, py = path_in((t - t0) / .75, x, HEAD + u * (crown(t) - HEAD)); o = ramp(t, t0, t0 + .15) * (1 - ramp(t, T * .5, T * .515))
            return {'transform': at(px, py), 'opacity': f(o)}
        A.move(f'<circle r="4" fill="{"#e09a00" if j % 3 == 0 and not diesel else "#3f97cf"}"/>', dot, {'opacity': '0'}, [t0 + T * .5 / 26 * i for i in range(27) if t0 + T * .5 / 26 * i < T * .52] + [T * .515, t0])
    # spark and burning
    if diesel:                                                      # the nozzle sprays a mist into the hot air
        for q in range(9):
            g = math.radians(-64 + q * 16); far = 40 if q % 2 else 27
            def mist(t, g=g, far=far, q=q):
                k = max(0, (t - 4.85 - q % 3 * .1)) / .55 % 1; r = 5 + far * k
                return {'transform': at(CX + r * math.sin(g), HEAD + 2 + min(r * math.cos(g), crown(t) + 13 - HEAD)), 'opacity': f(fade(t, 4.8, 5.75, .12) * (1 - .6 * k))}
            A.move(f'<circle r="2.600" fill="#b86a00"/>', mist, {'transform': at(CX + far * .7 * math.sin(g), HEAD + 6 + far * .55 * math.cos(g)), 'opacity': '1'}, [4.8 + i * .0475 for i in range(21)])
    else: A.move('<path d="M0 -13 4 -4 13 -3 6 4 9 13 0 8 -9 13 -6 4 -13 -3 -4 -4Z" fill="#ffd60a" stroke="#fff" stroke-width="1.5"/>', lambda t: {'transform': at(CX, HEAD + 12, 0, .6 + .7 * fade(t, 4.85, 5.7, .3)), 'opacity': f(fade(t, 4.85, 5.7, .2))}, {'transform': at(CX, HEAD + 14), 'opacity': '1'}, [4.85 + i * .085 for i in range(11)])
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

# ── More engine loops (lessons 4.1 to 4.3). Numbers on the parts match the lines of text. ─────────
def num(A, n, x, y, a, b):
    """Numbered badge; it fills with colour while its line of text is lit."""
    t = f'<text y="5.500" font-family="sans-serif" font-size="16" font-weight="700" text-anchor="middle" fill="%s">{n}</text>'
    A.add(f'<g transform="translate({x} {y})"><circle r="13" fill="#fff" stroke="{MAIN}" stroke-width="2.500"/>{t % MAIN}')
    A.move(f'<circle r="16" fill="{MAIN}" stroke="#fff" stroke-width="2.500"/>{t % "#fff"}', lambda t: {'opacity': f(on(t, a, b, A.dur))}, {'opacity': '0'}, [0, a, a + .2, b - .2, b, A.dur])
    A.add('</g>')
def on(t, a, b, T, d=.2):
    """1 inside the window; windows at the ends of the loop stay lit there, like the lines of text."""
    return (1 if a <= 0 else ramp(t, a, a + d)) * (1 if b >= T else 1 - ramp(t, b - d, b))
def blend(c0, c1, k):
    k = max(0, min(1, k)); return '#' + ''.join(f'{round(int(c0[i:i+2], 16) * (1 - k) + int(c1[i:i+2], 16) * k):02x}' for i in (1, 3, 5))
def pipe(A, d, w=11, wall='#7b858e'): A.add(f'<path d="{d}" fill="none" stroke="{wall}" stroke-width="{w + 6}" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#eef1f3" stroke-width="{w}" stroke-linejoin="round"/>')
def feed(A, d, t0, t1, col, w=11, n=18, dot='#fff', gap=18, r=4.5):
    """A pipe fills from its start between t0 and t1; after that dots show the flow. Empties when the loop restarts."""
    T = A.dur; out = lambda t: 1 - ramp(t, T - .5, T - .1)
    A.move(f'<path d="{d}" pathLength="100" stroke-dasharray="100 110" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"/>', lambda t: {'stroke-dashoffset': f(101 * (1 - max(0, min(1, (t - t0) / (t1 - t0))))), 'opacity': f(out(t))}, {'stroke-dashoffset': '0', 'opacity': '1'}, [0, t0, t1, T - .5, T - .3, T - .1])
    A.move(f'<path d="{d}" fill="none" stroke="{dot}" stroke-width="{r}" stroke-linecap="round" stroke-dasharray=".1 {gap - .1:.1f}"/>', lambda t: {'stroke-dashoffset': f(-gap * n * t / T), 'opacity': f(.85 * ramp(t, t1 - .1, t1 + .2) * out(t))}, {'stroke-dashoffset': '0', 'opacity': '.85'}, [0, t1 - .1, t1 + .2, T - .5, T - .1])
def tank(x, y, w, h, col, name):
    lv = y + h * .32
    return (f'<path d="M{x + w - 34} {y + 4}V{y - 16}H{x + w - 14}V{y + 4}" fill="{STEEL}" stroke="{DARK}" stroke-width="3"/><rect x="{x + w - 38}" y="{y - 24}" width="28" height="10" rx="3" fill="{DARK}"/>'
            f'<clipPath id="{name}-tank"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#{name}-tank)"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#eef1f3"/><path d="M{x} {lv}q{w / 8} -7 {w / 4} 0t{w / 4} 0 {w / 4} 0 {w / 4} 0V{y + h}H{x}Z" fill="{col}"/></g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{DARK}" stroke-width="5"/>')
def rotor(A, x, y, r, col, turns, blades=4, still=20):
    """Round pump: housing with a wheel that turns."""
    A.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" stroke="{DARK}" stroke-width="5"/>')
    b = ''.join(f'<path d="M0 0Q{r * .5:.1f} -{r * .1:.1f} {r * .62:.1f} -{r * .42:.1f}" transform="rotate({360 / blades * i:.0f})" fill="none" stroke="{DARK}" stroke-width="{r * .2:.1f}" stroke-linecap="round"/>' for i in range(blades))
    A.move(b + f'<circle r="{r * .24:.1f}" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(x, y, still + 360 * turns * t / A.dur)}, {'transform': at(x, y, still)}, [0, A.dur])
def piston_in(A, x0, x1, y0, y1, floor, period, phase=0, bowl=False, still=.3):
    """A small piston between crown heights y0 and y1; at t = phase it is at the top."""
    w = (x1 - x0) / 2; cx = (x0 + x1) / 2; y = lambda t: y0 + (y1 - y0) * (.5 - .5 * math.cos(2 * math.pi * (t - phase) / period))
    top = f'0H{-w * .5:.1f}Q{-w * .35:.1f} 11 0 11T{w * .5:.1f} 0H{w}' if bowl else f'0H{w}'
    A.add(f'<clipPath id="{A.name}-c{A.n}"><rect x="{x0}" y="0" width="{x1 - x0}" height="{floor}"/></clipPath><g clip-path="url(#{A.name}-c{A.n})">')
    A.move(f'<rect x="{-w}" y="24" width="{2 * w}" height="140" fill="#fff"/><path d="M-5 14H5V110H-5Z" fill="#5d666e"/><path d="M{-w} {top}V32H{-w}Z" fill="#7b858e"/><path d="M{-w} 17H{w}M{-w} 23H{w}" stroke="#e4e8eb" stroke-width="2.500"/>', lambda t: {'transform': at(cx, y(t))}, {'transform': at(cx, y0 + (y1 - y0) * still)}, [period * i / 12 for i in range(int(A.dur / period * 12) + 1)]); A.add('</g>')

def flywheel():
    A = Anim('piston-flywheel', 320, 366, 10); T, P = A.dur, 2.5; CX, CY, R, L = 160, 256, 36, 116; W = [(P * i, P * (i + 1)) for i in range(4)]
    ang = lambda t: 1 + t / P * 360; S = P * .13
    pin = lambda t: CY - (R * math.cos(math.radians(ang(t))) + math.sqrt(L * L - (R * math.sin(math.radians(ang(t)))) ** 2))
    def lit(i, d, off, col=MAIN): return A.el(d, lambda t: {'fill': blend(off, col, on(t, *W[i], T))}, {'fill': off}, [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]])
    teeth = ''.join(f'<rect x="-5" y="-104" width="10" height="12" rx="2" transform="rotate({i * 10})"/>' for i in range(36))
    wheel = lit(3, teeth + '<circle r="96"/>', '#8b949c') + '<circle r="80" fill="#d5dade"/>' + ''.join(f'<circle cy="-58" r="13" fill="#fff" stroke="#8b949c" stroke-width="3" transform="rotate({i * 60})"/>' for i in range(6)) + f'<path d="M0 -92V-83" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'
    A.move(wheel, lambda t: {'transform': at(CX, CY, ang(t))}, {'transform': at(CX, CY, ang(S))}, [0, T])
    # cylinder, cut open, in front of the wheel
    A.add(f'<path d="M100 40H220V186H100Z" fill="{STEEL}"/><rect x="92" y="24" width="136" height="24" rx="6" fill="{STEEL}"/>')
    A.move('<rect x="114" y="48" width="92" height="140"/>', lambda t: {'fill': blend('#ff8a2a', '#eef1f3', (t % (2 * P)) / (P * .5)) if t % (2 * P) < P * .5 else blend('#eef1f3', '#ff8a2a', (t % (2 * P) - 2 * P + .15) / .15)}, {'fill': '#ffab63'}, [x + q for x in (0, 2 * P) for q in (0, .3, .6, .9, 1.25, 2 * P - .15) if x + q <= T] + [2 * P - .001, T])
    A.add('<clipPath id="piston-flywheel-c"><rect x="114" y="48" width="92" height="141"/></clipPath><g clip-path="url(#piston-flywheel-c)">')
    A.move('<rect x="114" y="0" width="92" height="160" fill="#eef1f3"/>', lambda t: {'transform': at(0, pin(t))}, {'transform': at(0, pin(S))}, steps=96); A.add('</g>')
    A.move(lit(2, f'<path d="M-15 0 -10 -{R}A10 10 0 0 1 10 -{R}L15 0 26 20A34 34 0 0 1 -26 20Z"/>', '#4b545c') + f'<circle r="10" fill="#fff" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': at(CX, CY, ang(t))}, {'transform': at(CX, CY, ang(S))}, [0, T])
    rod = lambda t: math.degrees(math.asin(R * math.sin(math.radians(ang(t))) / L)) + .001
    A.move(lit(1, f'<path d="M-7 0 -9 {L}H9L7 0Z"/><circle cy="{L}" r="13"/>', '#5d666e') + f'<circle cy="{L}" r="5" fill="#fff"/>', lambda t: {'transform': at(CX, pin(t), -rod(t))}, {'transform': at(CX, pin(S), -rod(S))}, steps=96)
    A.move(lit(0, '<path d="M-45 -26H45V22H20V10H-20V22H-45Z"/>', '#7b858e') + f'<path d="M-45 -18H45M-45 -9H45" stroke="#e4e8eb" stroke-width="3"/><circle r="6.500" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(CX, pin(t))}, {'transform': at(CX, pin(S))}, steps=96)
    A.add(f'<path d="M64 66V136" stroke="{MAIN}" stroke-width="7"/><path d="M52 70L64 50L76 70ZM52 132L64 152L76 132Z" fill="{MAIN}"/>')            # up and down …
    A.add(f'<path d="M278 206A126 126 0 0 1 270 316" fill="none" stroke="{MAIN}" stroke-width="7"/><path d="M282 312L258 335L260 304Z" fill="{MAIN}"/>')  # … becomes turning
    num(A, 1, 246, 84, *W[0]); num(A, 2, 246, 140, *W[1]); num(A, 3, 160, 314, *W[2]); num(A, 4, 58, 256, *W[3])
    A.add(f'<path d="M206 100L234 88M172 158L234 143" stroke="{MAIN}" stroke-width="2"/>')
    A.steps(W); A.save()

def petrol_path():
    A = Anim('petrol-path', 560, 300, 12); T = A.dur; W = [(0, 2), (2, 4), (4, 6), (6, 9), (9, 12)]; MIX = '#f6c766'
    a, b, c = 'M118 246H198', 'M222 246H286', 'M340 246H362V150H388'
    A.add(tank(14, 176, 128, 92, FUEL, A.name))
    for d in (a, b, c): pipe(A, d)
    # carburettor: narrow in the middle; engine to its right
    A.add(f'<path d="M386 92H446V186H386Z" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/><path d="M416 180V196Q416 216 440 216H474" fill="none" stroke="{DARK}" stroke-width="36"/><path d="M416 176V196Q416 216 440 216H478" fill="none" stroke="#eef1f3" stroke-width="26"/><path d="M398 88H434V112Q434 124 425 134Q425 150 429 160V190H403V160Q407 150 407 134Q398 124 398 112Z" fill="#dff0fb"/>')
    A.add(f'<rect x="372" y="44" width="88" height="40" rx="8" fill="#f7efdd" stroke="{DARK}" stroke-width="4"/><path d="M384 50V78M394 50V78M404 50V78M428 50V78M438 50V78M448 50V78" stroke="#c9b27c" stroke-width="4"/><rect x="366" y="36" width="100" height="11" rx="5" fill="{DARK}"/><path d="M398 82H434V94H398Z" fill="#dff0fb"/>')
    A.add(f'<path d="M462 176H550V288H462Z" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/><path d="M474 194H538V288H474Z" fill="#fff"/><path d="M458 203H478V229H458Z" fill="#eef1f3"/>')
    fill = lambda t: ramp(t, 9, 9.6) * (1 - ramp(t, T - .5, T - .1))
    A.move('<path d="M474 194H538V288H474Z"/>', lambda t: {'fill': blend('#ffffff', '#fbe3ae', fill(t))}, {'fill': '#fbe3ae'}, [0, 9, 9.6, T - .5, T - .1])
    piston_in(A, 474, 538, 232, 250, 286, 1.5)
    A.add(f'<path d="M456 288H556" stroke="{DARK}" stroke-width="5"/>')
    # air from above, and the mixture going down to the engine
    for x in (330, 502): A.add(f'<path d="M{x} 62H{x + (24 if x < 416 else -24)}" stroke="#5aaee0" stroke-width="6" stroke-linecap="round"/><path d="M{x + (22 if x < 416 else -22)} 52L{x + (36 if x < 416 else -36)} 62L{x + (22 if x < 416 else -22)} 72Z" fill="#5aaee0"/>')
    for dx in (-9, 9): A.move(f'<path d="M{416 + dx} 66V118L{416 + dx * .5} 138" fill="none" stroke="#5aaee0" stroke-width="5" stroke-linecap="round" stroke-dasharray=".1 13.900"/>', lambda t: {'stroke-dashoffset': f(-14 * 24 * t / T)}, {'stroke-dashoffset': '0'}, [0, T])
    feed(A, a, .6, 2, FUEL); feed(A, b, 2.6, 4, FUEL); A.add('<path d="M384 143H407V157H384Z" fill="#7b858e"/><path d="M382 145H407V155H382Z" fill="#eef1f3"/>'); feed(A, 'M340 246H362V150H407', 4.8, 6.4, FUEL, 10)
    for q, off in enumerate((-6, 0, 6)):
        A.move(f'<path d="M408 150L{416 + off} 158V196Q{416 + off} {216 - off} 440 {216 - off}H500" fill="none" stroke="{("#e09a00", "#5aaee0", "#e09a00")[q]}" stroke-width="6" stroke-linecap="round" stroke-dasharray=".1 17.900"/>', lambda t, q=q: {'stroke-dashoffset': f(-18 * 20 * t / T - q * 6), 'opacity': f(ramp(t, 6.4 + q * .1, 7) * (1 - ramp(t, T - .5, T - .1)))}, {'stroke-dashoffset': f(-q * 6), 'opacity': '1'}, [0, 6.4, 6.6, 7, T - .5, T - .1])
    rotor(A, 210, 246, 27, '#dfe3e6', 10)
    # filter: dirt stays on the first side of the paper
    A.add(f'<rect x="284" y="220" width="58" height="52" rx="12" fill="#fdf4dd" stroke="{DARK}" stroke-width="5"/><path d="M306 226L312 233L306 240L312 247L306 254L312 261L306 267M318 226L324 233L318 240L324 247L318 254L324 261L318 267" fill="none" stroke="#b39b62" stroke-width="3"/>')
    for i, (x, y) in enumerate(((297, 234), (301, 247), (296, 258), (302, 263))): A.move(f'<circle cx="{x}" cy="{y}" r="3.500" fill="#5b4630"/>', lambda t, i=i: {'transform': at(-16 * (1 - ramp(t, 4 + i * .5, 4.6 + i * .5)), (246 - y) * (1 - ramp(t, 4 + i * .5, 4.6 + i * .5))) , 'opacity': f(ramp(t, 4 + i * .5, 4.3 + i * .5) * (1 - ramp(t, T - .5, T - .1)))}, {'opacity': '1'}, [0, 4 + i * .5, 4.3 + i * .5, 4.6 + i * .5, T - .5, T - .1])
    for n, x, y in ((1, 66, 156), (2, 210, 200), (3, 313, 198), (4, 480, 134), (5, 506, 160)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def diesel_path():
    A = Anim('diesel-path', 560, 300, 12); T, P = A.dur, 1.5; W = [(0, 2), (2, 4), (4, 6.5), (6.5, 9), (9, 12)]
    a, b, c, d = 'M112 250H168', 'M182 236V112H236', 'M352 112H398V206', 'M436 206V34H508V54'
    A.add(tank(14, 180, 118, 88, FUEL, A.name)); pipe(A, a); pipe(A, b); pipe(A, c); pipe(A, d, 7, DARK)
    # injection pump: a plunger squeezes the diesel
    A.add(f'<path d="M380 204H454V284H380Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><rect x="396" y="214" width="42" height="34" fill="#eef1f3"/>')
    squeeze = lambda t: (.5 + .5 * math.cos(2 * math.pi * t / P)) ** 2
    ts = [P * i / 12 for i in range(97)]; ready = lambda t: ramp(t, 6.5, 7) * (1 - ramp(t, T - .5, T - .1))
    A.move('<rect x="396" y="214" width="42" height="34"/>', lambda t: {'fill': blend('#eef1f3', blend(FUEL, HIGH, squeeze(t)), ready(t))}, {'fill': HIGH}, [x for x in ts if x >= 6])
    A.move(f'<rect x="397" y="0" width="40" height="13" fill="{DARK}"/><rect x="412" y="12" width="10" height="26" fill="{DARK}"/>', lambda t: {'transform': at(0, 243 - 15 * squeeze(t))}, {'transform': at(0, 230)}, ts)
    A.add(f'<circle cx="417" cy="272" r="7" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
    # filters
    A.add(f'<rect x="230" y="100" width="128" height="24" rx="5" fill="#7b858e" stroke="{DARK}" stroke-width="4"/>')
    for i, x in enumerate((240, 302)):
        A.add(f'<path d="M{x} 124H{x + 46}V196Q{x + 46} 208 {x + 34} 208H{x + 12}Q{x} 208 {x} 196Z" fill="#fdf4dd" stroke="{DARK}" stroke-width="4"/>')
        A.move(f'<path d="M{x + 2} 126H{x + 44}V196Q{x + 44} 206 {x + 34} 206H{x + 12}Q{x + 2} 206 {x + 2} 196Z" fill="{FUEL}"/>', lambda t, i=i: {'opacity': f(.55 * ramp(t, 4 + i * .8, 4.8 + i * .8) * (1 - ramp(t, T - .5, T - .1)))}, {'opacity': '.55'}, [0, 4 + i * .8, 4.4 + i * .8, 4.8 + i * .8, T - .5, T - .1])
        A.add(''.join(f'<path d="M{x + 10 + k * 9} 134V194" stroke="#a88c4c" stroke-width="3.500"/>' for k in range(4)))
        A.add(''.join(f'<circle cx="{x + 14 + k * 9}" cy="{199 - k % 2 * 4}" r="{3 if i == 0 else 1.8}" fill="#5b4630"/>' for k in range(3)))
    # cylinder with the nozzle
    A.add(f'<path d="M462 92H554V250H462Z" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/><path d="M474 108H542V250H474Z" fill="#dff0fb"/><path d="M456 250H560" stroke="{DARK}" stroke-width="5"/>')
    burn = lambda t: ramp(t % P, .15, .35) * (1 - ramp(t % P, .5, 1)) * (t >= 9) * (1 - ramp(t, T - .5, T - .1))
    A.move('<path d="M474 108H542V250H474Z"/>', lambda t: {'fill': blend('#dff0fb', '#ff9a4a', burn(t))}, {'fill': '#dff0fb'}, [0, 9] + [9 + P * k + q for k in (0, 1) for q in (.15, .25, .35, .5, .75, 1)])
    A.add(f'<path d="M500 50H516V92H512V104L510 112H506L504 104V92H500Z" fill="#5d666e" stroke="#fff" stroke-width="1.500"/>')
    piston_in(A, 474, 542, 132, 178, 248, P, bowl=True)
    feed(A, a, .6, 2, FUEL, n=14); feed(A, b, 2.6, 4, FUEL, n=14); feed(A, c, 5.4, 6.6, FUEL, n=14); feed(A, d, 7.4, 9, HIGH, 7, n=26, gap=14, r=3.5)
    for q in range(9):
        g = math.radians(-60 + q * 15); far = (21, 36, 28)[q % 3]
        def mist(t, g=g, far=far):
            u = (t + .2) % P; k = max(0, min(1, u / .5)); r = 4 + far * k
            return {'transform': at(508 + r * math.sin(g), 112 + r * math.cos(g) * .8), 'opacity': f((1 - ramp(u, .3, .55)) * ramp(u, 0, .04) * (t >= 8.9) * (1 - ramp(t, T - .3, T - .21)))}
        A.move('<circle r="2.800" fill="#b86a00"/>', mist, {'transform': at(508 + far * .8 * math.sin(g), 112 + far * .65 * math.cos(g)), 'opacity': '1'}, [0, 8.9] + [9 + P * k - .2 + z for k in (0, 1) for z in (.001, .05, .15, .25, .35, .45, .55) ] + [T - .21])
    rotor(A, 182, 250, 25, '#dfe3e6', 8)
    for n, x, y in ((1, 60, 160), (2, 216, 262), (3, 294, 80), (4, 358, 246), (5, 536, 66)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def water_cooling():
    A = Anim('water-cooling', 560, 320, 15); T = A.dur; W = [(0, 3), (3, 5), (5, 8), (8, 11.5), (11.5, 15)]; COLD, HOT = '#5fb4e6', '#ee6a4d'
    out = lambda t: 1 - ramp(t, T - .7, T - .1); heat = lambda t: ramp(t, .4, 3.2) * out(t); opened = lambda t: ramp(t, 3.2, 4) * out(t)
    up, low = 'M318 76H150', 'M150 274H262'
    pipe(A, up, 18, DARK); pipe(A, low, 18, DARK)
    A.add(f'<path d="{up}M150 274H320" fill="none" stroke="{COLD}" stroke-width="18"/>')
    # radiator
    A.add(f'<rect x="76" y="44" width="26" height="14" rx="4" fill="{DARK}"/><rect x="30" y="58" width="122" height="236" rx="9" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><rect x="38" y="64" width="106" height="24" rx="4" fill="{COLD}"/><rect x="38" y="262" width="106" height="24" rx="4" fill="{COLD}"/>')
    A.add(f'<rect x="38" y="88" width="106" height="174" fill="#dfe5e9"/>' + ''.join(f'<path d="M{54 + i * 18.5:.1f} 88V262" stroke="{COLD}" stroke-width="9"/>' for i in range(5)))
    hot = ''.join(f'<path d="M{54 + i * 18.5:.1f} {88 + j * 29}v29.500" stroke="{blend(HOT, COLD, j / 5)}" stroke-width="9"/>' for i in range(5) for j in range(6)) + f'<rect x="38" y="64" width="106" height="24" rx="4" fill="{HOT}"/>'
    A.move(hot, lambda t: {'opacity': f(ramp(t, 6.4, 8) * out(t))}, {'opacity': '1'}, [0, 6.4, 6.8, 7.2, 7.6, 8, T - .7, T - .4, T - .1])
    A.add(''.join(f'<path d="M38 {y}H144" stroke="#8b949c" stroke-width="2"/>' for y in range(98, 262, 12)))
    # engine: water around the cylinders
    A.add(f'<rect x="318" y="56" width="196" height="238" rx="10" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    A.move('<path d="M324 64H508V286H324Z"/>', lambda t: {'fill': blend(COLD, HOT, heat(t) * (1 - .25 * ramp(t, 12, 13.5)))}, {'fill': HOT}, [0, .4, 1.1, 1.8, 2.5, 3.2, 12, 13.5, T - .7, T - .4, T - .1])
    for i, x in enumerate((350, 428)):
        A.add(f'<rect x="{x - 6}" y="98" width="66" height="152" fill="{STEEL}" stroke="{DARK}" stroke-width="2.500"/><rect x="{x + 1}" y="106" width="52" height="144" fill="#fff"/>')
        A.move(f'<rect x="{x + 1}" y="106" width="52" height="60" fill="#ff9a4a"/>', lambda t, i=i: {'opacity': f(max(0, math.cos(math.pi * (t + i * .75) / .75)) ** 2 * .9)}, {'opacity': '.5' if i else '0'}, [.75 * k / 6 for k in range(121)])
        piston_in(A, x + 1, x + 53, 122, 160, 250, 1.5, i * .75, still=.7 - i * .4)
    A.add(f'<path d="M340 250H494V258H340Z" fill="{STEEL}" stroke="{DARK}" stroke-width="2.500"/>')
    # hot water in the upper hose; cool water in the lower one
    A.move(f'<path d="{up}" pathLength="100" stroke-dasharray="100 110" fill="none" stroke="{HOT}" stroke-width="18"/>', lambda t: {'stroke-dashoffset': f(101 * (1 - max(0, min(1, (t - 4) / 2.4)))), 'opacity': f(out(t))}, {'stroke-dashoffset': '0', 'opacity': '1'}, [0, 4, 6.4, T - .7, T - .4, T - .1])
    turn = lambda t: max(0, t - 3.6) / (T - 3.6)
    for d in ('M320 76H140', 'M144 274H262', 'M54 92V262M91 92V262M128 92V262', 'M308 274H500V80H336', 'M416 262V84'):
        A.move(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="5.500" stroke-linecap="round" stroke-dasharray=".1 21.900"/>', lambda t: {'stroke-dashoffset': f(-22 * 20 * turn(t)), 'opacity': f(.25 + .65 * opened(t))}, {'stroke-dashoffset': '0', 'opacity': '.9'}, [0, 3.2, 3.6, 4, T - .7, T - .1])
    # thermostat: a flap that heat opens
    A.add(f'<rect x="290" y="56" width="44" height="40" rx="7" fill="#fff" stroke="{DARK}" stroke-width="5"/>')
    A.move('<rect x="293" y="67" width="38" height="18"/>', lambda t: {'fill': blend('#ffffff', HOT, opened(t))}, {'fill': HOT}, [0, 3.2, 3.6, 4, T - .7, T - .4, T - .1])
    A.move(f'<rect x="-3.500" y="-14" width="7" height="28" rx="3" fill="{MAIN}"/><circle r="4" fill="#fff" stroke="{MAIN}" stroke-width="2.500"/>', lambda t: {'transform': at(312, 76, .01 + 82 * opened(t))}, {'transform': at(312, 76, 82)}, [0, 3.2, 3.4, 3.6, 3.8, 4, T - .7, T - .5, T - .3, T - .1])
    # fan, seen from the side, pulls air through the radiator
    A.add(f'<path d="M214 172H318" stroke="{DARK}" stroke-width="8"/>')
    for ph in (0, 90): A.move(f'<path d="M-6 -6Q-15 -40 -4 -66Q8 -44 6 0Q15 40 4 66Q-8 44 -6 -6Z" fill="{["#5d666e", "#7b858e"][ph > 0]}"/>', lambda t, ph=ph: {'transform': f'translate(212px,172px) scale(1,{f(math.cos(math.radians(ph) + 2 * math.pi * t / 1.5) or .01)})'}, {'transform': f'translate(212px,172px) scale(1,{f([1, .45][ph > 0])})'}, [1.5 * k / 12 for k in range(121)])
    A.add(f'<rect x="202" y="160" width="20" height="24" rx="6" fill="{DARK}"/>')
    for y in (130, 172, 214): A.move(f'<path d="M8 {y}H15" stroke="#7cc4ee" stroke-width="6" stroke-linecap="round"/><path d="M13 {y - 9}L27 {y}L13 {y + 9}Z" fill="#7cc4ee"/>', lambda t, y=y: {'transform': at(-4 + 9 * (t / 1.5 % 1), 0), 'opacity': f(math.sin(math.pi * (t / 1.5 % 1)))}, {'opacity': '1'}, [1.5 * k + q for k in range(10) for q in (0.001, .375, .75, 1.125, 1.499)])
    rotor(A, 284, 274, 26, '#cfe8f8', 10)
    # thermometer
    A.add(f'<path d="M530 100a8 8 0 0 1 16 0V196a15 15 0 1 1 -16 0Z" fill="#fff" stroke="{DARK}" stroke-width="4"/><circle cx="538" cy="209" r="9" fill="{HOT}"/>')
    A.move(f'<rect x="534.500" y="-94" width="7" height="100" fill="{HOT}"/>', lambda t: {'transform': f'translate(0px,204px) scale(1,{f(.15 + .8 * heat(t) - .2 * ramp(t, 8, 12) * out(t))})'}, {'transform': 'translate(0px,204px) scale(1,.75)'}, [0, .4, 1.1, 1.8, 2.5, 3.2, 8, 10, 12, T - .7, T - .4, T - .1])
    for n, x, y in ((1, 538, 262), (2, 312, 32), (3, 234, 50), (4, 91, 176), (5, 284, 228)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def oil_path():
    A = Anim('oil-path', 330, 380, 12.5); T, P = A.dur, 1.25; W = [(0, 2), (2, 4.5), (4.5, 6.5), (6.5, 9.5), (9.5, 12.5)]; CX, CY, R, L = 186, 254, 27, 88
    ang = lambda t: 1 + 360 * t / P; S = .3; ts = [P * i / 16 for i in range(161)]
    pin = lambda t: CY - (R * math.cos(math.radians(ang(t))) + math.sqrt(L * L - (R * math.sin(math.radians(ang(t)))) ** 2))
    out = lambda t: 1 - ramp(t, T - .5, T - .1)
    # block, head and pan, cut open
    A.add(f'<path d="M108 20Q108 8 120 8H252Q264 8 264 20V74H108Z" fill="#eef1f3" stroke="{DARK}" stroke-width="5"/><path d="M92 74H280V298H92Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><path d="M140 80H232V196H262V298H112V196H140Z" fill="#fff"/><path d="M246 70H260V200H246Z" fill="#fff"/>')
    A.add(f'<path d="M96 298H276L262 362Q260 370 250 370H122Q112 370 110 362Z" fill="#fff" stroke="{DARK}" stroke-width="5"/><path d="M103 322q20 -6 41 0t41 0 41 0 42 0L259 361Q258 367 250 367H122Q114 367 113 361Z" fill="{OIL}"/>')
    suck, rise, gal, top, mid = 'M186 346H46V322', 'M46 290V252', 'M46 192V160H116', 'M116 162V42H172', 'M116 158V254H160'
    pipe(A, suck, 9); pipe(A, rise, 9); pipe(A, gal, 9); pipe(A, top, 9); pipe(A, mid, 9)
    A.add(f'<path d="M168 340H204L212 360H160Z" fill="#fff" stroke="{DARK}" stroke-width="4"/><path d="M168 350H204M176 342V359M186 342V359M196 342V359" stroke="{DARK}" stroke-width="2"/>')
    feed(A, suck, 2.2, 3.6, OIL, 9, n=20, gap=16, r=4, dot='#ffe9a8'); feed(A, rise, 3.9, 4.6, OIL, 9, n=20, gap=16, r=4, dot='#ffe9a8'); feed(A, gal, 5.8, 6.6, OIL, 9, n=20, gap=16, r=4, dot='#ffe9a8')
    feed(A, mid, 6.8, 8.2, OIL, 9, n=20, gap=16, r=4, dot='#ffe9a8'); feed(A, top, 6.8, 8.2, OIL, 9, n=20, gap=16, r=4, dot='#ffe9a8')
    rotor(A, 46, 306, 21, '#f3e2b3', 14)
    A.add(f'<rect x="24" y="192" width="44" height="60" rx="8" fill="#fdf4dd" stroke="{DARK}" stroke-width="5"/>')
    A.move(f'<rect x="27" y="195" width="38" height="54" rx="5" fill="{OIL}"/>', lambda t: {'opacity': f(.6 * ramp(t, 4.6, 5.6) * out(t))}, {'opacity': '.6'}, [0, 4.6, 5.1, 5.6, T - .5, T - .3, T - .1])
    A.add('<path d="M33 201V243M42 201V243M50 201V243M59 201V243" stroke="#8a6a1c" stroke-width="3.500"/>')
    # moving parts; a gold ring shows when oil reaches them
    reach = lambda t: ramp(t, 8, 8.6) * out(t); rt = [0, 8, 8.3, 8.6, T - .5, T - .3, T - .1]
    A.move(f'<path d="M-12 0 -8 -{R}A8 8 0 0 1 8 -{R}L12 0 19 15A25 25 0 0 1 -19 15Z" fill="#5d666e"/>', lambda t: {'transform': at(CX, CY, ang(t))}, {'transform': at(CX, CY, ang(S))}, [0, T])
    A.add(f'<circle cx="{CX}" cy="{CY}" r="11" fill="#fff" stroke="{DARK}" stroke-width="4"/>'); A.move(f'<circle cx="{CX}" cy="{CY}" r="11" fill="#ffe9a8" stroke="{OIL}" stroke-width="6"/>', lambda t: {'opacity': f(reach(t))}, {'opacity': '1'}, rt)
    rod = lambda t: math.degrees(math.asin(R * math.sin(math.radians(ang(t))) / L)) + .001
    A.move(f'<path d="M-5 0 -7 {L}H7L5 0Z" fill="#8b949c"/><circle cy="{L}" r="9" fill="#8b949c"/><circle cy="{L}" r="4" fill="#fff"/>', lambda t: {'transform': at(CX, pin(t), -rod(t))}, {'transform': at(CX, pin(S), -rod(S))}, ts)
    A.move(f'<path d="M-45 -24H45V18H19V9H-19V18H-45Z" fill="#7b858e"/><path d="M-45 -16H45M-45 -8H45" stroke="#e4e8eb" stroke-width="3"/><circle r="5.500" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(CX, pin(t))}, {'transform': at(CX, pin(S))}, ts)
    A.move('<path d="M-13 0A13 13 0 0 0 13 0Q12 -14 0 -25Q-12 -14 -13 0Z" fill="#5d666e"/>', lambda t: {'transform': at(CX, 42, 30 + 180 * t / P)}, {'transform': at(CX, 42, 130)}, [0, T])
    A.add(f'<circle cx="{CX}" cy="42" r="7" fill="#fff" stroke="{DARK}" stroke-width="3"/>'); A.move(f'<circle cx="{CX}" cy="42" r="7.500" fill="#ffe9a8" stroke="{OIL}" stroke-width="5"/>', lambda t: {'opacity': f(reach(t))}, {'opacity': '1'}, rt)
    # used oil falls back into the pan
    for i, (x, y0, y1) in enumerate(((253, 84, 318), (253, 84, 318), (253, 84, 318), (150, 268, 320), (222, 268, 320), (172, 284, 320), (206, 284, 320))):
        d = 1.5 if i < 3 else 1; s0 = 8.7 + (i * .5 if i < 3 else i * .23 % 1)
        def drop(t, x=x, y0=y0, y1=y1, d=d, s0=s0):
            k = max(0, t - s0) / d % 1; return {'transform': at(x, y0 + (y1 - y0) * k * (.4 + .6 * k)), 'opacity': f((t >= s0) * min(1, k * 8) * (1 - ramp(k, .93, 1)) * out(t))}
        A.move(f'<path d="M0 -8Q6 0 6 3A6 6 0 0 1 -6 3Q-6 0 0 -8Z" fill="{OIL}"/>', drop, {'transform': at(x, y0 + (y1 - y0) * (.2 + i * .13 % .7)), 'opacity': '1'}, [0, s0] + [s0 + d * (c + z) for c in range(4) for z in (.001, .12, .35, .6, .8, .93, .999) if s0 + d * (c + z) < T])
    for n, x, y in ((1, 296, 346), (2, 83, 313), (3, 18, 174), (4, 92, 118), (5, 296, 246)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

# ── Car systems (course 5) ───────────────────────────────────────────────────
VOLT, STAR = '#ffcf1a', '<path d="M0 -15 4 -5 15 -4 7 4 10 15 0 9 -10 15 -7 4 -15 -4 -4 -5Z" fill="#ffd60a" stroke="#e2574c" stroke-width="2"/>'
def stripes(A, d, w, still_gap, n, times, col='#fff', op='.55', line=2.5, way=-1):
    """Thin bars sliding across a part, so a shaft seen from the side (or a tread from above) looks like it turns.
    d runs across the part, w is its length. times: [(second, share of n bars passed)]."""
    def off(t):
        for (t0, v0), (t1, v1) in zip(times, times[1:]):
            if t <= t1: return way * still_gap * n * (v0 + (v1 - v0) * (t - t0) / (t1 - t0))
        return way * still_gap * n
    A.move(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="{w}" stroke-dasharray="{line} {still_gap - line}"/>', lambda t: {'stroke-dashoffset': f(off(t))}, {'stroke-dashoffset': '0'}, [t for t, _ in times])
def rod_h(A, x0, x1, y, h, n, times, col='#7b858e'):
    A.add(f'<rect x="{x0}" y="{y - h / 2}" width="{x1 - x0}" height="{h}" fill="{col}" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, f'M{(x0 + x1) / 2} {y - h / 2 + 1.5}V{y + h / 2 - 1.5}', x1 - x0 - 3, 8, n, times)
def tyre(A, x, y, w, h, along, n, times, way=1):
    """Tyre from above; along = 'x' or 'y', the way it rolls."""
    A.add(f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="7" fill="#23282e"/>')
    d = f'M{x - w / 2 + 4} {y}H{x + w / 2 - 4}' if along == 'x' else f'M{x} {y - h / 2 + 4}V{y + h / 2 - 4}'
    stripes(A, d, (h if along == 'x' else w) - 8, 12, n, times, '#8b949c', '1', 4, way)

def ignition():
    A = Anim('ignition', 560, 300, 12); T = A.dur; W = [(0, 2), (2, 4), (4, 6), (6, 9), (9, 12)]; turn = 2.4
    low, mid = 'M104 176V112H142', 'M194 112H246'
    for d in (low, mid): pipe(A, d, 5, DARK)
    A.add(f'<rect x="14" y="198" width="122" height="82" rx="8" fill="{MAIN}"/><rect x="14" y="198" width="122" height="20" rx="6" fill="#2d315f"/><rect x="25" y="184" width="18" height="16" rx="3" fill="#8b949c"/><rect x="94" y="180" width="20" height="20" rx="3" fill="{RED}"/><path d="M27 244H43M96 244H114M105 235V253" stroke="#fff" stroke-width="5"/><path d="M58 226V270M75 226V270M92 226V232" stroke="#fff" stroke-opacity=".25" stroke-width="3"/>')
    # coil: many turns of wire make the small power large
    A.add(f'<rect x="246" y="66" width="54" height="104" rx="10" fill="#2d315f"/><rect x="262" y="52" width="22" height="16" rx="4" fill="{DARK}"/>' + ''.join(f'<path d="M253 {y}H293" stroke="#e08a3c" stroke-width="5"/>' for y in range(80, 162, 10)))
    A.move(''.join(f'<path d="M253 {y}H293" stroke="{VOLT}" stroke-width="5"/>' for y in range(80, 162, 10)), lambda t: {'opacity': f(ramp(t, 4, 5.4) * (1 - ramp(t, T - .5, T - .1)))}, {'opacity': '1'}, [0, 4, 4.5, 5, 5.4, T - .5, T - .1])
    # wires from the distributor to the plugs
    cx, cy, r = 384, 146, 50; ends = [(cx - 25, cy - 25), (cx + 25, cy - 25), (cx + 25, cy + 25), (cx - 25, cy + 25)]; Y = (40, 108, 176, 244)
    wires = [f'M{ends[0][0]} {ends[0][1]}V44H486', f'M{ends[1][0]} {ends[1][1]}H446V112H486', f'M{ends[2][0]} {ends[2][1]}H446V180H486', f'M{ends[3][0]} {ends[3][1]}V248H486']
    for d in wires: A.add(f'<path d="{d}" fill="none" stroke="#b3261e" stroke-width="12" stroke-linejoin="round"/><path d="{d}" fill="none" stroke="#f3d9d6" stroke-width="5" stroke-linejoin="round"/>')
    feed(A, low, .5, 2, VOLT, 5, n=22, gap=14, r=3, dot='#8a5b00'); feed(A, mid, 2.7, 4, VOLT, 5, n=22, gap=14, r=3, dot='#8a5b00')
    fires = lambda i: [6 + turn * k + turn / 4 * i + .15 for k in range(3) if 6 + turn * k + turn / 4 * i + .15 < T - .8]
    pulse = lambda t, i, d: max([0] + [1 - (t - q) / d for q in fires(i) if q <= t < q + d])
    for i in range(4):
        ts = [0] + [q + z for q in fires(i) for z in (-.01, 0, .2, .4, .55)]
        A.move(f'<path d="{wires[i]}" fill="none" stroke="{VOLT}" stroke-width="7" stroke-linejoin="round"/>', lambda t, i=i: {'opacity': f(min(1, 2 * pulse(t, i, .4)))}, {'opacity': '1' if i == 1 else '0'}, ts)
        y = Y[i] + 4
        A.add(f'<path d="M482 {y - 9}H510V{y - 13}H526V{y + 13}H510V{y + 9}H482Z" fill="#fff" stroke="{DARK}" stroke-width="3"/><path d="M526 {y - 7}H540V{y + 7}H526Z" fill="#8b949c"/><path d="M540 {y}H546M534 {y + 12}H554V{y + 3}" fill="none" stroke="{DARK}" stroke-width="3"/>')
        A.move(STAR, lambda t, i=i, y=y: {'transform': at(544, y, 0, .5 + .6 * pulse(t, i, .55)), 'opacity': f(min(1, 3 * pulse(t, i, .55)))}, {'transform': at(544, y), 'opacity': '1' if i == 1 else '0'}, ts)
    A.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#e4e6f3" stroke="{MAIN}" stroke-width="7"/>' + ''.join(f'<circle cx="{x}" cy="{y}" r="8" fill="#c98a3a" stroke="{DARK}" stroke-width="2.500"/>' for x, y in ends))
    A.add(f'<path d="M300 90H318V146H{cx}" fill="none" stroke="#b3261e" stroke-width="12" stroke-linejoin="round"/><path d="M300 90H318V146H{cx}" fill="none" stroke="#f3d9d6" stroke-width="5" stroke-linejoin="round"/>'); feed(A, f'M300 90H318V146H{cx}', 5.2, 6.1, VOLT, 5, n=30, gap=14, r=3, dot='#8a5b00')
    A.move(f'<path d="M-6 -5H26V5H-6Z" fill="{MAIN}"/><circle r="10" fill="{MAIN}"/><circle r="4" fill="#fff"/>', lambda t: {'transform': at(cx, cy, 225 + 90 * (math.floor((t - 6.15) / .6) + ramp((t - 6.15) / .6 % 1, .6, 1)) + 1080)}, {'transform': at(cx, cy, -45)}, [0] + [6.15 + .6 * (k + z) for k in range(-11, 10) for z in (.001, .6, .7, .8, .9, .999) if 0 < 6.15 + .6 * (k + z) < T])
    # key
    A.add(f'<circle cx="168" cy="112" r="28" fill="#dfe3e6" stroke="{DARK}" stroke-width="5"/>')
    A.move(f'<rect x="-15" y="-4" width="30" height="8" rx="3" fill="{DARK}"/><path d="M-9 -4V4M9 -4V4" stroke="{AMBER}" stroke-width="3"/>', lambda t: {'transform': at(168, 112, 90.001 - 90 * (ramp(t, 2.1, 2.6) - ramp(t, T - .5, T - .1)))}, {'transform': at(168, 112, .001)}, [0, 2.1, 2.2, 2.35, 2.5, 2.6, T - .5, T - .3, T - .1])
    for n, x, y in ((1, 75, 176), (2, 168, 62), (3, 273, 32), (4, 384, 218), (5, 520, 78)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def power_path():
    A = Anim('power-path', 620, 250, 12.5); T = A.dur; W = [(2.5 * i, 2.5 * (i + 1)) for i in range(5)]; Y = 125; GO = '#49b96f'
    G = lambda t0: [(0, 0), (t0, 0), (T, 1)]
    A.add(f'<path d="M22 {Y}Q22 36 74 34H560Q604 34 606 {Y}Q604 216 560 216H74Q22 214 22 {Y}Z" fill="#eceef7" stroke="#c4c8e2" stroke-width="4"/><path d="M46 88H590M46 162H590" stroke="#c4c8e2" stroke-width="9"/>')
    for y in (30, 220): tyre(A, 106, y, 74, 30, 'x', 40, G(10))
    for y in (30, 220): tyre(A, 498, y, 74, 34, 'x', 40, G(10))
    # axle shafts, then the parts in front of them
    for y0, y1 in ((47, 100), (150, 203)):
        A.add(f'<rect x="491" y="{y0}" width="14" height="{y1 - y0}" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, f'M492.500 {(y0 + y1) / 2}H503.500', y1 - y0 - 3, 8, 40, G(9.6))
    rod_h(A, 316, 462, Y, 16, 60, G(6.6)); rod_h(A, 156, 206, Y, 14, 60, G(1.4))
    A.add(f'<rect x="52" y="82" width="92" height="86" rx="8" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>' + ''.join(f'<circle cx="{74 + 24 * i}" cy="{Y}" r="9" fill="#fff" stroke="{DARK}" stroke-width="3"/>' for i in range(3)))
    for i in range(3): A.move(f'<circle cx="{74 + 24 * i}" cy="{Y}" r="7.500" fill="#ff8a2a"/>', lambda t, i=i: {'opacity': f(max(0, math.cos(2 * math.pi * (t / 1.25 - i / 3))) ** 3)}, {'opacity': '1' if i == 1 else '0'}, [1.25 * k / 8 for k in range(81)])
    A.add(f'<rect x="146" y="78" width="11" height="94" rx="3" fill="{DARK}"/><rect x="161" y="86" width="9" height="78" rx="3" fill="{MAIN}"/><rect x="174" y="82" width="11" height="86" rx="3" fill="{DARK}"/>')
    A.add(f'<path d="M206 88H286L314 106V144L286 162H206Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    for x, y, r, n, sg in ((234, 113, 17, 8, 1), (234, 142, 11, 12, -1), (270, 110, 12, 12, 1), (270, 139, 16, 8, -1)):
        A.move(''.join(f'<rect x="-3" y="{-r - 3}" width="6" height="7" transform="rotate({k * 45})"/>' for k in range(8)) + f'<circle r="{r}" /><circle r="4" fill="#fff"/>', lambda t, n=n, sg=sg: {'transform': f'rotate({f(.01 + sg * 45 * n * 2 * max(0, t - 3) / (T - 3))}deg)'}, {'transform': 'rotate(0)'}, [0, 3, T]); A.body[-1] = f'<g fill="{MAIN}" transform="translate({x} {y})">{A.body[-1]}</g>'
    for x in (330, 448): A.add(f'<path d="M{x - 9} {Y - 13}H{x + 9}V{Y + 13}H{x - 9}Z" fill="{DARK}"/><path d="M{x - 5} {Y - 8}L{x + 5} {Y + 8}M{x + 5} {Y - 8}L{x - 5} {Y + 8}" stroke="#fff" stroke-width="3"/>')
    A.add(f'<circle cx="498" cy="{Y}" r="34" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    A.move(''.join(f'<path d="M0 -24V-18" stroke="#fff" stroke-width="4" transform="rotate({k * 30})"/>' for k in range(12)), lambda t: {'transform': at(498, Y, .01 + 720 * max(0, t - 8) / (T - 8))}, {'transform': at(498, Y, .01)}, [0, 8, T]); A.add(f'<circle cx="498" cy="{Y}" r="14" fill="{MAIN}"/>')
    # power, part by part
    P = [('M120 125H196', .5, 2.5), ('M196 125H316', 2.8, 5), ('M316 125H466', 5.3, 7.5), ('M466 125H498', 7.8, 8.6), ('M498 125V52', 9.2, 10.4), ('M498 125V198', 9.2, 10.4)]
    for d, a, b in P: feed(A, d, a, b, GO, 7, n=30, gap=14, r=4)
    for y, u in ((52, -1), (198, 1)): show(A, f'<path d="M488 {y}H508L498 {y + 14 * u}Z" fill="{GO}" stroke="#fff" stroke-width="1.500"/>', 10.3, T - .1, '1')
    for n, x, y in ((1, 166, 60), (2, 256, 66), (3, 390, 98), (4, 548, 96), (5, 468, 66)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def clutch():
    A = Anim('clutch', 520, 330, 10); T = A.dur; Y = 150; W = [(0, 5), (5, 10)]; GO = '#1f9d55'
    pr = lambda t: ramp(t, .3, 1) - ramp(t, 4.7, 5.5); pt = [0, .3, .45, .65, .85, 1, 4.7, 4.9, 5.1, 5.3, 5.5]
    run = [(0, 0), (.6, .11), (5.2, .11), (T, 1)]; always = [(0, 0), (T, 1)]
    A.add(f'<rect x="16" y="84" width="122" height="132" rx="8" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    for i in range(3):
        A.add(f'<rect x="{30 + 34 * i}" y="96" width="26" height="60" fill="#fff"/>'); A.move(f'<rect x="{30 + 34 * i}" y="96" width="26" height="14" fill="#7b858e"/>', lambda t, i=i: {'transform': at(0, 20 + 16 * math.cos(2 * math.pi * (t + i / 3)))}, {'transform': at(0, 20 + 14 * (i - 1))}, [k / 8 for k in range(81)])
    rod_h(A, 30, 160, 180, 14, 50, always); A.add(f'<rect x="138" y="{Y - 12}" width="16" height="24" fill="#7b858e"/>')
    # gearbox and its shaft
    rod_h(A, 176, 344, Y, 16, 28, run)
    A.add(f'<rect x="344" y="84" width="138" height="132" rx="8" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    for x, y, r, n, sg in ((382, 134, 24, 10, 1), (382, 184, 16, 16, -1), (438, 130, 16, 16, 1), (438, 176, 24, 10, -1)):
        A.move(''.join(f'<rect x="-4" y="{-r - 4}" width="8" height="9" transform="rotate({k * 45})"/>' for k in range(8)) + f'<circle r="{r}"/><circle r="5" fill="#fff"/><circle cx="0" cy="{-r * .6:.1f}" r="3" fill="#fff"/>', lambda t, n=n, sg=sg: {'transform': f'rotate({f(.01 + sg * 45 * n * next(v0 + (v1 - v0) * (t - a) / (b - a) for (a, v0), (b, v1) in zip(run, run[1:]) if t <= b))}deg)'}, {'transform': 'rotate(0)'}, [t for t, _ in run]); A.body[-1] = f'<g fill="{MAIN}" transform="translate({x} {y})">{A.body[-1]}</g>'
    # flywheel, clutch disc, pressure plate
    A.add(f'<rect x="154" y="62" width="24" height="176" rx="4" fill="{DARK}"/>'); stripes(A, 'M166 66V234', 20, 14, 40, always, '#fff', '.4', 3)
    A.move(f'<rect x="178" y="80" width="5" height="140" fill="#e08a3c"/><rect x="183" y="80" width="8" height="140" fill="{MAIN}"/><rect x="191" y="80" width="5" height="140" fill="#e08a3c"/><rect x="180" y="134" width="24" height="32" rx="4" fill="{MAIN}"/>', lambda t: {'transform': at(9 * pr(t), 0)}, {'transform': at(0, 0)}, pt)
    A.move(f'<path d="M196 72H212V128H222V172H212V228H196Z" fill="#7b858e" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(20 * pr(t), 0)}, {'transform': at(0, 0)}, pt)
    A.add(f'<path d="M178 60H244V104M178 240H244V196" fill="none" stroke="{DARK}" stroke-width="6"/>')
    # pedal, rod and fork
    A.move(f'<path d="M0 -62V40" stroke="{DARK}" stroke-width="9" stroke-linecap="round"/><path d="M-10 -62H6" stroke="{DARK}" stroke-width="9" stroke-linecap="round"/>', lambda t: {'transform': at(234, 238, .01 + 18 * pr(t))}, {'transform': at(234, 238, .01)}, pt)
    A.add(f'<circle cx="234" cy="238" r="7" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
    A.move(f'<path d="M234 278H396" stroke="#7b858e" stroke-width="8" stroke-linecap="round"/><circle cx="234" cy="278" r="5" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(-12.4 * pr(t), 0)}, {'transform': at(0, 0)}, pt)
    foot = f'<path d="M0 0V66" stroke="{DARK}" stroke-width="9"/><circle cy="40" r="5" fill="#fff" stroke="{DARK}" stroke-width="3"/><rect x="-8" y="60" width="15" height="28" rx="4" fill="{DARK}"/>'
    A.move(foot, lambda t: {'transform': at(396, 238, .01 + 18 * pr(t))}, {'transform': at(396, 238, .01)}, pt); A.add(f'<circle cx="396" cy="238" r="7" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
    A.move('<path d="M8 -22Q12 -30 24 -26L66 -2Q76 6 98 4L104 26H30Q12 22 8 -22Z" fill="#8a5a3c"/><path d="M4 -24L12 -26L34 20L104 26V32H28Q14 28 4 -24Z" fill="#33251c"/>', lambda t: {'transform': at(418 - 48 * pr(t), 300 + 2 * pr(t))}, {'transform': at(418, 300)}, pt)
    # does the power get through?
    dash = lambda x: f'<path d="M50 28H{x}" fill="none" stroke="{GO}" stroke-width="8" stroke-dasharray="16 9"/>'
    for x, a, b, st in ((172, 1, 5, '0'), (424, 5.3, T, '1')):
        A.add('<g>'); A.move(dash(x), lambda t, a=a, b=b: {'stroke-dashoffset': f(-25 * 16 * t / T), 'opacity': f(on(t, a, b, T, .25))}, {'stroke-dashoffset': '0', 'opacity': st}, [0, a, a + .25, b - .25, b]); A.add('</g>')
    A.move(f'<path d="M422 12L452 28L422 44Z" fill="{GO}"/>', lambda t: {'opacity': f(on(t, 5.3, T, T, .25))}, {'opacity': '1'}, [0, 5.3, 5.55])
    A.move(f'<g transform="translate(200 28)">{badge(0)}</g>', lambda t: {'opacity': f(on(t, 1, 5, T, .25))}, {'opacity': '0'}, [0, 1, 1.25, 4.75, 5]); A.move(f'<g transform="translate(476 28)">{badge(1)}</g>', lambda t: {'opacity': f(on(t, 5.3, T, T, .25))}, {'opacity': '1'}, [0, 5.3, 5.55])
    A.steps(W); A.save()

def differential():
    A = Anim('differential', 600, 270, 10); T = A.dur; W = [(0, 5), (5, 10)]; Y = 142
    A.add(f'<clipPath id="differential-c"><rect width="216" height="270" rx="10"/></clipPath><g clip-path="url(#differential-c)"><rect width="216" height="270" fill="{GRASS}"/><path d="M62 280V150Q62 66 146 66H230" fill="none" stroke="{ASPHALT}" stroke-width="84"/><path d="M62 280V150Q62 66 146 66H230" fill="none" stroke="#fff" stroke-width="3.500" stroke-dasharray="18 13"/>{tree(166, 170, 17)}{tree(132, 226, 13)}{tree(188, 236, 12)}')
    r = Route((82, 320), (82, 86, 66), (290, 86)); ride(A, car(BLUE), r, [(0, 50), (5, 160), (9.4, r.len - 20), (T, r.len)], 110, .72); A.add('</g>')
    # rear axle from above, front of the car at the top
    cx = 408; even, L, R = [(0, 0), (T, 1)], [(0, 0), (5, 14 / 36), (T, 1)], [(0, 0), (5, 14 / 20), (T, 1)]
    A.add(f'<rect x="{cx - 9}" y="8" width="18" height="86" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, f'M{cx - 7.500} 51H{cx + 7.500}', 83, 8, 60, even)
    for x0, x1, tm, n in ((300, cx - 38, L, 54), (cx + 38, 516, R, 30)): rod_h(A, x0, x1, Y, 16, n, tm)
    for x, tm, n in ((284, L, 36), (532, R, 20)): tyre(A, x, Y, 40, 108, 'y', n, tm)
    A.add(f'<path d="M{cx - 26} 88H{cx + 26}L{cx + 46} 114V170L{cx + 26} 196H{cx - 26}L{cx - 46} 170V114Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><path d="M{cx - 12} 94H{cx + 12}L{cx + 7} 112H{cx - 7}Z" fill="{MAIN}"/><rect x="{cx - 30}" y="114" width="60" height="9" fill="{DARK}"/>'); stripes(A, f'M{cx - 28} 118.500H{cx + 28}', 9, 8, 60, even, '#fff', '.8', 2.5)
    for sg, tm, n in ((-1, L, 45), (1, R, 25)):
        A.add(f'<path d="M{cx + 34 * sg} {Y - 9}L{cx + 12 * sg} {Y - 17}V{Y + 21}L{cx + 34 * sg} {Y + 13}Z" fill="{MAIN}" transform="translate(0 3)"/>'); stripes(A, f'M{cx + 21 * sg} {Y - 10}V{Y + 18}', 16, 7, n, tm, '#fff', '.7', 2.5)
    A.add(f'<path d="M{cx - 10} {Y + 24}H{cx + 10}L{cx + 5} {Y + 34}H{cx - 5}Z" fill="{DARK}"/>')
    arrow = lambda x, h, col: f'<path d="M{x} {Y + h / 2}V{Y - h / 2 + 16}" stroke="{col}" stroke-width="10"/><path d="M{x - 14} {Y - h / 2 + 18}L{x} {Y - h / 2 - 4}L{x + 14} {Y - h / 2 + 18}Z" fill="{col}"/>'
    A.move(arrow(243, 84, '#1f9d55') + arrow(573, 84, '#1f9d55'), lambda t: {'opacity': f(on(t, 0, 5, T))}, {'opacity': '0'}, [0, 4.8, 5]); A.move(arrow(243, 132, '#1f9d55') + arrow(573, 46, AMBER), lambda t: {'opacity': f(on(t, 5, T, T))}, {'opacity': '1'}, [0, 5, 5.2])
    A.steps(W); A.save()

def steering():
    A = Anim('steering', 480, 350, 10); T = A.dur; W = [(2 * i, 2 * i + 2) for i in range(5)]; Y, Z = 72, 154
    turn = lambda t: 25 * math.sin(2 * math.pi * t / 5); ts = [T * i / 60 for i in range(61)]; S = 1.25
    lit = lambda i, d, off='#7b858e': A.el(d, lambda t: {'fill': blend(off, MAIN, on(t, *W[i], T)), 'stroke': blend(off, MAIN, on(t, *W[i], T))}, {'fill': off, 'stroke': off}, [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]])
    A.add(f'<path d="M84 {Y}H396" stroke="{STEEL}" stroke-width="16"/>')
    for x in (74, 406):
        A.move(f'<path d="M0 0V{Z - Y}" stroke="{DARK}" stroke-width="9" stroke-linecap="round"/>' + lit(4, '<rect x="-20" y="-50" width="40" height="100" rx="10" stroke-width="0"/>', '#23282e') + ''.join(f'<path d="M-15 {y}L0 {y + 6}L15 {y}" fill="none" stroke="#8b949c" stroke-width="3.500"/>' for y in range(-40, 42, 14)) + f'<circle r="7" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t, x=x: {'transform': at(x, Y, turn(t) + .001)}, {'transform': at(x, Y, turn(S))}, ts)
    d = Z - Y; px = 268; slide = lambda t: at(-d * math.sin(math.radians(turn(t))), d * (math.cos(math.radians(turn(t))) - 1))
    A.move(f'<path d="M74 {Z}H406" stroke="{DARK}" stroke-width="10"/>' + ''.join(f'<circle cx="{x}" cy="{Z}" r="8.500" fill="#fff" stroke="{DARK}" stroke-width="4"/>' for x in (74, 406)), lambda t: {'transform': slide(t)}, {'transform': slide(S)}, ts)
    A.move(lit(3, f'<path d="M0 0V{d}" stroke-width="13" stroke-linecap="round"/>', '#5d666e'), lambda t: {'transform': at(px, Y, turn(t) + .001)}, {'transform': at(px, Y, turn(S))}, ts)
    A.move(f'<circle cx="{px}" cy="{Z}" r="8.500" fill="#fff" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': slide(t)}, {'transform': slide(S)}, ts)
    # column, gearbox, steering wheel
    cx = 200; A.move(f'<g fill="none">' + f'<path d="M{cx} 96V270" stroke-width="15"/></g>', lambda t: {'stroke': blend('#7b858e', MAIN, on(t, *W[1], T))}, {'stroke': '#7b858e'}, [0, 2, 2.2, 3.8, 4])
    A.move(f'<path d="M{cx - 6} 184H{cx + 6}" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="150" stroke-dasharray="2.500 5.500"/>', lambda t: {'stroke-dashoffset': f(-.25 * turn(t) * 4)}, {'stroke-dashoffset': '0'}, ts)
    A.move(f'<rect x="{cx - 34}" y="40" width="{px - cx + 58}" height="64" rx="10" stroke="{DARK}" stroke-width="5"/>', lambda t: {'fill': blend(STEEL, '#a9addb', on(t, *W[2], T))}, {'fill': STEEL}, [0, 4, 4.2, 5.8, 6])
    A.add(f'<rect x="{cx - 10}" y="46" width="20" height="52" rx="4" fill="{DARK}"/>'); A.move(f'<path d="M{cx} 48V96" fill="none" stroke="#fff" stroke-width="16" stroke-dasharray="3 7"/>', lambda t: {'stroke-dashoffset': f(-turn(t) * 1.2)}, {'stroke-dashoffset': '0'}, ts)
    A.move(''.join(f'<rect x="-5" y="-31" width="10" height="11" rx="2" fill="{MAIN}" transform="rotate({k * 30})"/>' for k in range(12)) + f'<circle r="23" fill="{MAIN}"/><circle r="8" fill="#fff"/>', lambda t: {'transform': at(px - 24, Y, turn(t) + .001)}, {'transform': at(px - 24, Y, turn(S))}, ts)
    A.move('<g>' + lit(0, '<circle r="50" stroke-width="13" fill="none" style="fill:none"/><path d="M-46 4H46M0 4V46" stroke-width="12"/>', DARK) + f'<circle r="15" fill="{DARK}"/><circle r="6" fill="#fff"/><path d="M-6 -50H6" stroke="{AMBER}" stroke-width="13"/></g>', lambda t: {'transform': at(cx, 284, 4 * turn(t) + .001)}, {'transform': at(cx, 284, 4 * turn(S))}, ts)
    for n, x, y in ((1, 278, 300), (2, 232, 196), (3, 150, 30), (4, 308, 128), (5, 456, 72)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def oil_brake():
    A = Anim('oil-brake', 560, 300, 12.5); T = A.dur; W = [(0, 2), (2, 4), (4, 6), (6, 8), (8, 12.5)]; CX, CY = 430, 172; OILB, PRESS = '#e9c46a', '#d1481f'
    up = lambda t: 1 - ramp(t, T - .8, T - .1); ped = lambda t: (.45 * ramp(t, .5, 1.9) + .55 * ramp(t, 2.1, 3.9)) * up(t); pt = [0, .5, .85, 1.2, 1.55, 1.9, 2.1, 2.55, 3, 3.45, 3.9, T - .8, T - .6, T - .4, T - .25, T - .1]
    push = lambda t: ramp(t, 6, 7.8) * up(t); ut = [0, 6, 6.4, 6.9, 7.4, 7.8, T - .8, T - .6, T - .4, T - .25, T - .1]
    # turning drum: full speed, then slowed down by the shoes, then starts again
    v = lambda t: (1 - ramp(t, 7.8, 9.8)) if t < 11.6 else ramp(t, 11.6, T); N = 2500; acc = [0]
    for i in range(N): acc.append(acc[-1] + v((i + .5) * T / N) * T / N)
    ang = lambda t: 360 * 5 * acc[min(N, round(t / T * N))] / acc[-1]
    A.move(f'<circle r="112" fill="{DARK}"/>' + ''.join(f'<rect x="-9" y="-112" width="18" height="13" rx="2" fill="#aeb6bd" transform="rotate({k * 45})"/>' for k in range(8)) + f'<rect x="-9" y="-112" width="18" height="13" rx="2" fill="{AMBER}"/><circle r="97" fill="#f1f2f8"/>', lambda t: {'transform': at(CX, CY, ang(t) + .001)}, {'transform': at(CX, CY, .001)}, [T * i / 100 for i in range(101)])
    A.add(f'<circle cx="{CX}" cy="{CY}" r="20" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/>')
    # shoes turn about the pin at the bottom
    pol = lambda r, a: f'{f(r * math.cos(math.radians(a)))} {f(CY - 244 + r * math.sin(math.radians(a)))}'
    for sg in (-1, 1):
        a0, a1 = (-58, 66) if sg > 0 else (238, 114); sw = 1 if sg > 0 else 0
        A.move(f'<path d="M{pol(78, a0)}A78 78 0 0 {sw} {pol(78, a1)}" fill="none" stroke="{MAIN}" stroke-width="12"/><path d="M{pol(88, a0)}A88 88 0 0 {sw} {pol(88, a1)}" fill="none" stroke="#e08a3c" stroke-width="8"/><path d="M0 0L{pol(78, a1)}" stroke="{MAIN}" stroke-width="12"/>', lambda t, sg=sg: {'transform': at(CX, 244, .001 + 3.6 * sg * push(t))}, {'transform': at(CX, 244, 3.6 * sg)}, ut)
    A.move(f'<path d="M-62 0H-44L-38 -8L-28 8L-18 -8L-8 8L2 -8L12 8L22 -8L32 8L38 0H62" fill="none" stroke="#5d666e" stroke-width="3.500"/>', lambda t: {'transform': f'translate({CX}px,136px) scale({f(1 + .09 * push(t))},1)'}, {'transform': f'translate({CX}px,136px) scale(1.09,1)'}, ut)
    A.add(f'<circle cx="{CX}" cy="244" r="9" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
    for sg in (-1, 1): A.move(f'<path d="M{CX + 12 * sg} 94H{CX + 34 * sg}V112H{CX + 12 * sg}Z" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>', lambda t, sg=sg: {'transform': at(8.5 * sg * push(t), 0)}, {'transform': at(8.5 * sg, 0)}, ut)
    A.add(f'<rect x="{CX - 26}" y="88" width="52" height="30" rx="5" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/><rect x="{CX - 13}" y="94" width="26" height="18" fill="{OILB}"/>'); A.move(f'<rect x="{CX - 13}" y="94" width="26" height="18" fill="{PRESS}"/>', lambda t: {'opacity': f(ramp(t, 5.8, 6.2) * up(t))}, {'opacity': '1'}, [0, 5.8, 6.2, T - .8, T - .1])
    # line, always full of oil; red = under pressure
    d = f'M226 132H262V24H{CX}V94'; pipe(A, d, 7, DARK); A.add(f'<path d="{d}" fill="none" stroke="{OILB}" stroke-width="7" stroke-linejoin="round"/>')
    feed(A, d, 4, 5.9, PRESS, 7, n=16, gap=14, r=3.5)
    # master cylinder and its store of oil
    A.add(f'<rect x="150" y="46" width="60" height="50" rx="7" fill="#fff" stroke="{DARK}" stroke-width="4"/><path d="M153 64H207V88Q207 93 202 93H158Q153 93 153 88Z" fill="{OILB}"/><rect x="164" y="38" width="32" height="10" rx="3" fill="{DARK}"/><rect x="172" y="94" width="16" height="18" fill="{OILB}" stroke="{DARK}" stroke-width="3"/><rect x="120" y="110" width="110" height="44" rx="7" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><rect x="128" y="119" width="98" height="26" fill="{OILB}"/>')
    A.move(f'<rect x="128" y="119" width="98" height="26" fill="{PRESS}"/>', lambda t: {'opacity': f(ramp(t, 2.4, 3.9) * up(t))}, {'opacity': '1'}, [0, 2.4, 2.9, 3.4, 3.9, T - .8, T - .1])
    A.add('<clipPath id="oil-brake-c"><rect x="122" y="110" width="110" height="44"/></clipPath><g clip-path="url(#oil-brake-c)">'); A.move('<rect x="80" y="119" width="54" height="26" fill="#fff"/>', lambda t: {'transform': at(34 * ped(t), 0)}, {'transform': at(34, 0)}, pt); A.add('</g>')
    A.move(f'<path d="M62 132H132" stroke="{DARK}" stroke-width="8"/><rect x="130" y="119" width="15" height="26" fill="#5d666e" stroke="{DARK}" stroke-width="2.500"/>', lambda t: {'transform': at(34 * ped(t), 0)}, {'transform': at(34, 0)}, pt); A.add(f'<path d="M118 108H124V156H118Z" fill="{DARK}"/>')
    th = lambda t: -25 * ped(t)
    A.move(f'<path d="M0 0V146" stroke="{DARK}" stroke-width="10"/><rect x="-9" y="138" width="16" height="36" rx="4" fill="{DARK}"/>', lambda t: {'transform': at(66, 52, th(t) - .001)}, {'transform': at(66, 52, -25)}, pt); A.add(f'<circle cx="66" cy="52" r="9" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
    A.move('<path d="M8 -22Q12 -30 24 -26L66 -2Q76 6 98 4L104 26H30Q12 22 8 -22Z" fill="#8a5a3c"/><path d="M4 -24L12 -26L34 20L104 26V32H28Q14 28 4 -24Z" fill="#33251c"/>', lambda t: {'transform': f'translate({f(68 + 156 * math.sin(math.radians(-th(t))) - 24 * (1 - ped(t)))}px,{f(56 + 156 * math.cos(math.radians(th(t))))}px) scale(-1,1)'}, {'transform': f'translate({f(68 + 156 * math.sin(math.radians(25)))}px,{f(56 + 156 * math.cos(math.radians(25)))}px) scale(-1,1)'}, pt)
    A.add(f'<path d="M500 62L454 98M300 250L350 210" stroke="{MAIN}" stroke-width="2.500"/>')
    for n, x, y in ((1, 28, 104), (2, 238, 86), (3, 346, 24), (4, 506, 56), (5, 294, 254)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def suspension():
    A = Anim('suspension', 600, 250, 11); T = A.dur; W = [(0, 5.5), (5.5, 11)]; RY, SP, H = 206, 230, 20
    bump = lambda x: H * (.5 + .5 * math.cos(math.pi * x / 34)) if abs(x) < 34 else 0
    for i, (zeta, t0, x0) in enumerate(((.5, 1.2, 0), (.035, 6.7, 306))):
        pos = lambda t, t0=t0: 206 - SP * (t - t0)                                    # where the bump is; the front wheel is at 206
        near = lambda t, x: sum(bump(pos(t + k * T) - x) for k in (-1, 0, 1))
        sim = []; w0 = 2 * math.pi * 1.25; dt = T / 4400; st = [[0, 0], [0, 0]]
        for q in range(8800):                                                         # two loops, the second one is kept
            t = (q * dt) % T; row = []
            for s_, x in zip(st, (88, 206)):
                y, vy = s_; wv = (near(t + dt, x) - near(t - dt, x)) / (2 * dt); a = w0 * w0 * (near(t, x) - y) + 2 * zeta * w0 * (wv - vy); s_[1] = vy + a * dt; s_[0] = y + s_[1] * dt; row.append(s_[0])
            if q >= 4400: sim.append(row)
        body = lambda t, sim=sim: sim[min(4399, int(t / dt))]; ts = sorted({T * k / 110 for k in range(111)} | {(t0 + q + z) % T for q in (0, .513) for z in (-.15, -.1, -.05, 0, .05, .1, .15)})
        A.add(f'<g transform="translate({x0} 0)"><clipPath id="suspension-c{i}"><rect width="294" height="250" rx="10"/></clipPath><g clip-path="url(#suspension-c{i})"><rect width="294" height="250" fill="#e6f1f8"/><rect y="{RY}" width="294" height="44" fill="{ASPHALT}"/>')
        n = round(SP * T / 44); A.move(f'<path d="M0 230H294" stroke="#fff" stroke-width="4" stroke-dasharray="22 22"/>', lambda t: {'stroke-dashoffset': f(44 * n * t / T)}, {'stroke-dashoffset': '0'}, [0, T])
        hill = 'M-34 1' + ''.join(f'L{x} {f(-bump(x))}' for x in range(-32, 33, 4)) + 'L34 1Z'; a, b = t0 - .55, t0 + 1.15
        A.move(f'<path d="{hill}" fill="{ASPHALT}"/>', lambda t, a=a, b=b: {'transform': at(pos(max(a, min(b, t))), RY), 'opacity': '1' if a <= t <= b else '0'}, {'transform': at(150, RY), 'opacity': '1'}, [0, a - .001, a, b, b + .001])
        still = t0 + .45
        for k, x in enumerate((88, 206)):
            wy = lambda t, x=x: RY - 25 - near(t, x); by = lambda t, k=k: 128 - body(t)[k] * .8; gap = lambda t: (wy(t) - by(t))
            bad = i == 1; col = '#e2574c' if bad else '#1f9d55'
            coil = '<path d="M-13 0H-3L-13 7L3 14L-13 21L3 28L-13 35L3 42L-13 49L3 53H-3" fill="none" stroke="#5d666e" stroke-width="4" stroke-linejoin="round"/>'
            A.move(coil, lambda t: {'transform': f'translate({x}px,{f(by(t))}px) scale(1,{f(gap(t) / 53)})'}, {'transform': f'translate({x}px,{f(by(still))}px) scale(1,{f(gap(still) / 53)})'}, ts)
            A.move(f'<path d="M12 0V32" stroke="#8b949c" stroke-width="5"/>', lambda t: {'transform': at(x, by(t))}, {'transform': at(x, by(still))}, ts)
            A.move(f'<rect x="6" y="-28" width="12" height="28" rx="3" fill="{col}"/><circle r="25" fill="#23282e"/><circle r="13" fill="#dfe3e6"/><circle r="4" fill="{DARK}"/>' + (f'<path d="M24 -20q5 7 5 10a5 5 0 0 1 -10 0q0 -3 5 -10Z" fill="{OIL}"/>' if bad else ''), lambda t: {'transform': at(x, wy(t))}, {'transform': at(x, wy(still))}, ts)
        def lean(t): r_, fr = body(t); return at(147, 128 - (r_ + fr) / 2 * .8, math.degrees(math.atan2(-(fr - r_) * .8, 118)) + .001)
        A.move(f'<path d="M-104 0V-30Q-102 -42 -84 -45L-60 -78Q-54 -86 -42 -86H22Q34 -86 42 -78L64 -46L92 -40Q104 -36 104 -24V0Z" fill="{BLUE if i == 0 else "#17a07d"}"/><path d="M-66 -48L-48 -74Q-46 -77 -41 -77H-12V-48ZM-4 -48V-77H22Q29 -77 33 -72L50 -48Z" fill="#dcebf3"/><circle cx="20" cy="-60" r="8" fill="{SKIN}"/><path d="M9 -48Q10 -53 20 -53T31 -48Z" fill="#ff8a3d"/><path d="M-104 -9H104" stroke="#fff" stroke-opacity=".35" stroke-width="3"/><path d="M98 -30H104" stroke="#fff3b0" stroke-width="8"/>', lambda t: {'transform': lean(t)}, {'transform': lean(still)}, ts)
        A.add('</g></g>'); num(A, i + 1, x0 + 24, 24, *W[i])
    A.steps(W); A.save()

def car_systems():
    global MAIN; keep, MAIN = MAIN, '#4d5194'
    ignition(); power_path(); clutch(); differential(); steering(); oil_brake(); suspension(); MAIN = keep

# ── The other engine loops (lessons 4.1 to 4.3) ──────────────────────────────
AIR, SMOKE, PAPER = '#5aaee0', '#7d858c', '#c9b27c'
def dots(A, d, col, gap, n, op, times=None, r=5, still='.9', prog=None):
    """Dots running along a line all the time; op(t) says how visible they are, prog(t) how far they have come (0 to 1)."""
    A.move(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{r}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray=".1 {gap - .1:.1f}"/>', lambda t: {'stroke-dashoffset': f(-gap * n * (prog(t) if prog else t / A.dur)), 'opacity': f(op(t))}, {'stroke-dashoffset': '0', 'opacity': still}, times or [0, A.dur])
def tint(A, d, fn, still, times): A.move(d, lambda t: {'fill': fn(t)}, {'fill': still}, times)
def lead(x0, y0, x1, y1): return f'<path d="M{x0} {y0}L{x1} {y1}" stroke="{MAIN}" stroke-width="2.500"/>'

def camshaft():
    A = Anim('camshaft', 300, 356, 9); T, P = A.dur, 4.5; W = [(0, 4.5), (4.5, 6), (6, 9)]; CX, CY = 156, 78; r, r2, d = 22, 10, 26
    ang = lambda t: (t - 1.5) / P * 360                                               # 0 = the high side points down at the valve
    lift = lambda t: max(0, d * math.cos(math.radians(ang(t))) + r2 - r); S = 5.55; ts = [T * i / 120 for i in range(121)]
    # chain from the crankshaft
    kx, ky = 42, 296; a = math.atan2(ky - CY, kx - CX); px, py = -math.sin(a), math.cos(a)
    chain = ''.join(f'M{f(CX + 40 * px * q)} {f(CY + 40 * py * q)}L{f(kx + 20 * px * q)} {f(ky + 20 * py * q)}' for q in (1,)) + f'A20 20 0 0 0 {f(kx - 20 * px)} {f(ky - 20 * py)}L{f(CX - 40 * px)} {f(CY - 40 * py)}A40 40 0 0 0 {f(CX + 40 * px)} {f(CY + 40 * py)}'
    A.add(f'<path d="{chain}" fill="none" stroke="{DARK}" stroke-width="9"/>'); A.move(f'<path d="{chain}" fill="none" stroke="#dfe3e6" stroke-width="4" stroke-dasharray="6 6"/>', lambda t: {'stroke-dashoffset': f(-12 * 42 * t / T)}, {'stroke-dashoffset': '0'}, [0, T])
    for x, y, R, n in ((CX, CY, 36, 1), (kx, ky, 17, 2)):
        A.move(f'<circle r="{R}" fill="{STEEL}" stroke="{DARK}" stroke-width="3"/>' + ''.join(f'<circle cy="{-R * .72:.1f}" r="{R * .14:.1f}" fill="#fff" transform="rotate({k * 60})"/>' for k in range(6)) + f'<circle r="{R * .3:.1f}" fill="{MAIN if n == 2 else DARK}"/>', lambda t, x=x, y=y, n=n: {'transform': at(x, y, n * ang(t) + 721)}, {'transform': at(x, y, 1)}, [0, T])
    # head, port and cylinder
    A.add(f'<path d="M92 168H268V246H92Z" fill="{STEEL}"/><path d="M92 246H220V348H92Z" fill="{STEEL}"/><path d="M106 246H206V348H106Z" fill="#eef6fb"/><path d="M296 200H186Q156 200 156 246" fill="none" stroke="#dff0fb" stroke-width="32"/><path d="M268 184H298M268 216H298" stroke="#8b949c" stroke-width="4"/><path d="M147 160H165V212H147Z" fill="#8b949c"/>')
    dots(A, 'M296 200H192Q168 202 170 236L186 262V330', AIR, 16, 26, lambda t: min(1, lift(t) / 6), ts); dots(A, 'M296 200H192Q146 204 142 236L126 262V330', AIR, 16, 26, lambda t: min(1, lift(t) / 6), ts)
    A.move(f'<path d="M{CX} 108V240" stroke="{DARK}" stroke-width="6"/><path d="M{CX - 26} 247L{CX - 5} 234H{CX + 5}L{CX + 26} 247Z" fill="{DARK}"/><rect x="{CX - 24}" y="{CY + r}" width="48" height="12" rx="4" fill="#5d666e"/>', lambda t: {'transform': at(0, lift(t))}, {'transform': at(0, lift(S))}, ts)
    # spring, squeezed when the valve is open
    A.move(f'<path d="M-17 0H17L-17 9L17 18L-17 27L17 36L-17 45L17 54H-17" fill="none" stroke-width="4" stroke-linejoin="round"/>', lambda t: {'transform': f'translate({CX}px,{f(114 + lift(t))}px) scale(1,{f((54 - lift(t)) / 54)})', 'stroke': blend('#7b858e', MAIN, on(t, *W[2], T))}, {'transform': f'translate({CX}px,{f(114 + lift(S))}px) scale(1,{f((54 - lift(S)) / 54)})', 'stroke': '#7b858e'}, ts + [6.2])
    q = math.acos((r - r2) / d); sx, cx_ = math.sin(q), math.cos(q)
    cam = f'M{f(-r * sx)} {f(r * cx_)}L{f(-r2 * sx)} {f(d + r2 * cx_)}A{r2} {r2} 0 0 0 {f(r2 * sx)} {f(d + r2 * cx_)}L{f(r * sx)} {f(r * cx_)}A{r} {r} 0 1 0 {f(-r * sx)} {f(r * cx_)}Z'
    A.move(f'<path d="{cam}" fill="{MAIN}" stroke="#fff" stroke-width="1.500"/><circle r="8" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(CX, CY, ang(t) + 720)}, {'transform': at(CX, CY, ang(S))}, [0, T])
    A.add(lead(212, 94, 174, 86) + lead(214, 142, 176, 142)); num(A, 1, 62, 172, *W[0]); num(A, 2, 224, 92, *W[1]); num(A, 3, 226, 142, *W[2])
    A.steps(W); A.save()

def piston_rings():
    A = Anim('piston-rings', 320, 350, 10); T, P = A.dur, 2.5; W = [(0, 5), (5, 10)]; ts = [P * i / 16 for i in range(65)]; S = .5
    y = lambda t: 112 + 34 * (.5 - .5 * math.cos(2 * math.pi * t / P)); X0, X1 = 66, 230
    A.add(f'<rect x="34" y="14" width="228" height="326" rx="6" fill="{STEEL}"/><rect x="{X0}" y="34" width="{X1 - X0}" height="306" fill="#fff"/>')
    A.add(f'<clipPath id="piston-rings-c"><rect x="{X0}" y="34" width="{X1 - X0}" height="306"/></clipPath><g clip-path="url(#piston-rings-c)">')
    tint(A, f'<rect x="{X0}" y="34" width="{X1 - X0}" height="150"/>', lambda t: blend('#ff8a2a', '#fbc79a', (y(t) - 112) / 34), '#ff9f4d', ts)
    # oil on the walls and below; the oil ring keeps it down
    A.move(f'<rect x="{X0}" y="26" width="{X1 - X0}" height="300" fill="#fff"/><rect x="{X0}" y="64" width="9" height="300" fill="{OIL}"/><rect x="{X1 - 9}" y="64" width="9" height="300" fill="{OIL}"/>', lambda t: {'transform': at(0, y(t))}, {'transform': at(0, y(S))}, ts)
    A.move(f'<path d="M74 0H222V118H190V84H106V118H74Z" fill="#7b858e"/><path d="M74 0H222V8H74Z" fill="#5d666e"/><rect x="74" y="20" width="148" height="13" fill="#4b545c"/><rect x="74" y="52" width="148" height="13" fill="#4b545c"/>', lambda t: {'transform': at(0, y(t))}, {'transform': at(0, y(S))}, ts)
    for i, (dy, col) in enumerate(((20, '#dfe3e6'), (52, '#dfe3e6'))):
        ring = A.el(f'<rect x="{X0}" y="{dy + 1}" width="24" height="11" rx="2"/><rect x="{X1 - 24}" y="{dy + 1}" width="24" height="11" rx="2"/><rect x="90" y="{dy + 3}" width="116" height="7"/>', lambda t, i=i: {'fill': blend('#dfe3e6', '#ffb01f', on(t, *W[i], T))}, {'fill': '#dfe3e6'}, [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]])
        A.move(ring, lambda t: {'transform': at(0, y(t))}, {'transform': at(0, y(S))}, ts)
    A.move(f'<path d="M140 92H156V260H140Z" fill="#5d666e"/><circle cx="148" cy="92" r="15" fill="#fff" stroke="{DARK}" stroke-width="5"/>', lambda t: {'transform': at(0, y(t))}, {'transform': at(0, y(S))}, ts)
    # hot gas pushes down but cannot pass the first ring
    for i, x in enumerate((96, 131, 166, 201)):
        A.move(f'<path d="M{x} -34V-16" stroke="#fff" stroke-width="7" stroke-linecap="round"/><path d="M{x - 10} -18H{x + 10}L{x} -4Z" fill="#fff"/>', lambda t, i=i: {'transform': at(0, y(t) - 5 + 4 * math.sin(2 * math.pi * t / 1.25)), 'opacity': f(on(t, 0, 5, T))}, {'transform': at(0, y(S) - 4), 'opacity': '1'}, ts + [4.8])
    for i in range(6):                                                                 # drops scraped off the wall
        x = X0 + 5 if i % 2 else X1 - 5; t0 = 5.1 + i * .65
        A.move(f'<path d="M0 -8Q6 0 6 3A6 6 0 0 1 -6 3Q-6 0 0 -8Z" fill="{OIL}" stroke="#fff" stroke-width="1"/>', lambda t, x=x, t0=t0: {'transform': at(x + (6 if x < 100 else -6), y(t0) + 74 + 170 * max(0, min(1, (t - t0) / 1.1)) ** 1.6), 'opacity': f(fade(t, t0, t0 + 1.1, .15))}, {'transform': at(x + (6 if x < 100 else -6), 230 + i * 14), 'opacity': '1'}, [0, t0] + [t0 + 1.1 * k / 8 for k in range(1, 9)] + [T])
    A.add('</g>')
    A.move(f'{lead(230, 27, 284, 27)}', lambda t: {'transform': at(0, y(t))}, {'transform': at(0, y(S))}, ts); A.move(f'{lead(230, 59, 284, 59)}', lambda t: {'transform': at(0, y(t))}, {'transform': at(0, y(S))}, ts)
    for n, dy in ((1, 25), (2, 61)):
        k = len(A.body); num(A, n, 292, dy, *W[n - 1]); b = ''.join(A.body[k:]); del A.body[k:]; A.move(b, lambda t: {'transform': at(0, y(t))}, {'transform': at(0, y(S))}, ts)
    A.steps(W); A.save()

def turbocharger():
    A = Anim('turbocharger', 560, 310, 12); T = A.dur; W = [(0, 3), (3, 6), (6, 8.5), (8.5, 12)]; L, R, Y = 190, 370, 92
    ex, inn, out, fresh = f'M322 236H{R}V120', f'M{L} 120V236H238', f'M{R + 20} {Y}H524', f'M36 {Y}H{L - 20}'
    for d in (ex, inn, out, fresh): pipe(A, d, 20, DARK)
    A.add(f'<rect x="222" y="196" width="116" height="106" rx="6" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    A.add(f'<rect x="246" y="212" width="68" height="88" fill="#fff"/>'); more = lambda t: ramp(t, 9.6, 10.6) * (1 - ramp(t, T - .5, T - .1))
    tint(A, '<rect x="246" y="212" width="68" height="60"/>', lambda t: blend('#e6eaed', '#a5d6f5', more(t)), '#a5d6f5', [0, 9.6, 10.1, 10.6, T - .5, T - .1]); piston_in(A, 246, 314, 236, 258, 300, 1.5)
    A.add('<path d="M232 226H248V246H232ZM312 226H328V246H312Z" fill="#eef1f3"/>')
    A.add(f'<rect x="{L}" y="{Y - 7}" width="{R - L}" height="14" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, f'M280 {Y - 5.5}V{Y + 5.5}', 100, 8, 90, [(0, 0), (4, 0), (T, 1)])
    feed(A, ex, .5, 3, '#c5cace', 20, n=26, gap=20, r=7, dot=SMOKE); feed(A, out, 4.6, 6, '#c5cace', 20, n=26, gap=20, r=7, dot=SMOKE)
    feed(A, fresh, 6.6, 8.2, '#dff0fb', 20, n=22, gap=22, r=7, dot=AIR); feed(A, inn, 8.6, 9.8, '#c3e4f8', 20, n=40, gap=12, r=7, dot=AIR)
    dots(A, 'M182 128V240H238', AIR, 12, 40, lambda t: ramp(t, 9.7, 10) * (1 - ramp(t, T - .5, T - .1)), [0, 9.7, 10, T - .5, T - .1], 6); dots(A, 'M198 128V230H238', AIR, 12, 40, lambda t: ramp(t, 9.7, 10) * (1 - ramp(t, T - .5, T - .1)), [0, 9.7, 10, T - .5, T - .1], 6)
    lit = lambda x, i, off: A.move(f'<circle cx="{x}" cy="{Y}" r="46" stroke="{DARK}" stroke-width="6"/>', lambda t: {'fill': blend(off, '#f3d9b4', on(t, *W[i], T))}, {'fill': off}, [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]])
    lit(R, 1, '#dfe3e6'); lit(L, 2, '#e6f3fb')
    spin = lambda t: .01 + 360 * 9 * max(0, t - 3.6) / (T - 3.6)
    for x, col in ((R, SMOKE), (L, AIR)): A.move(''.join(f'<path d="M0 0Q20 -4 27 -27" transform="rotate({k * 45})" fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round"/>' for k in range(8)) + f'<circle r="11" fill="{DARK}"/><circle r="4" fill="#fff"/>', lambda t, x=x: {'transform': at(x, Y, spin(t))}, {'transform': at(x, Y, 10)}, [0, 3.6, T])
    for n, x, y in ((1, 404, 214), (2, 370, 26), (3, 190, 26), (4, 156, 214)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def carburettor():
    A = Anim('carburettor', 460, 370, 16); T = A.dur; W = [(4 * i, 4 * i + 4) for i in range(4)]; CX = 290
    A.add(f'<path d="M232 20H348V350H232Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><path d="M246 14H334V116C334 142 308 146 308 166V178C308 200 334 206 334 236V356H246V236C246 206 272 200 272 178V166C272 146 246 142 246 116Z" fill="#e9f5fc"/>')
    # bowl with float and inlet
    lv = lambda t: 13 * (ramp(t, 4.2, 5.2) - ramp(t, 5.5, 7)); lt = [0] + [4.2 + .2 * i for i in range(6)] + [5.5 + .25 * i for i in range(7)]
    A.add(f'<path d="M58 132H196V262H58Z" fill="#eef1f3" stroke="{DARK}" stroke-width="5"/>'); A.add('<clipPath id="carburettor-c"><rect x="61" y="135" width="132" height="124"/></clipPath><g clip-path="url(#carburettor-c)">')
    A.move(f'<rect x="60" y="184" width="134" height="100" fill="{FUEL}"/>', lambda t: {'transform': at(0, lv(t))}, {'transform': at(0, 0)}, lt); A.add('</g>')
    pipe(A, 'M14 112H96V136', 9, DARK); A.add(f'<path d="M14 112H96V136" fill="none" stroke="{FUEL}" stroke-width="9"/>')
    inflow = lambda t: ramp(t, 4.8, 5.2) - ramp(t, 6.4, 6.9)
    dots(A, 'M14 112H96V186', '#fff', 14, 24, inflow, [0, 4.8, 5, 5.2, 6.4, 6.6, 6.9], 4, '0'); A.move(f'<path d="M96 140V184" stroke="{FUEL}" stroke-width="5"/>', lambda t: {'opacity': f(inflow(t))}, {'opacity': '0'}, [0, 4.8, 5, 5.2, 6.4, 6.6, 6.9])
    A.move(f'<path d="M96 138L89 150V166H103V150Z" fill="{DARK}"/><path d="M96 164V172H124" fill="none" stroke="{DARK}" stroke-width="5"/>', lambda t: {'transform': at(0, .9 * lv(t))}, {'transform': at(0, 0)}, lt)
    A.move(f'<rect x="118" y="168" width="60" height="30" rx="9" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': at(0, .9 * lv(t)), 'fill': blend('#ffffff', '#f3d9b4', on(t, *W[1], T))}, {'transform': at(0, 0), 'fill': '#ffffff'}, lt + [4, 7.8, 8])
    jet = 'M190 246H216V172H284'; A.add(f'<path d="{jet}" fill="none" stroke="{DARK}" stroke-width="13"/><path d="M188 246H216V172H286" fill="none" stroke="{FUEL}" stroke-width="7"/>')
    # how much goes through: little with the choke shut, much with the pedal down
    flow = lambda t: .45 + .55 * ramp(t, 3.4, 4) if t < 12 else 1
    wide = lambda t: ramp(t, 12.6, 13.6) - ramp(t, 15.2, 15.8); wt = [0, 12.6, 12.85, 13.1, 13.35, 13.6, 15.2, 15.35, 15.5, 15.65, 15.8]
    run = lambda t: (.6 * t + 1.6 * max(0, t - 12.8)) / (.6 * T + 1.6 * (T - 12.8))
    ot = [0, 3.4, 3.7, 4, 12.6, 12.8, 13.1, 13.6, 15.2, 15.5, 15.8]
    for dx, op in ((-26, lambda t: flow(t) if t > 3.4 else .3), (0, flow), (26, lambda t: flow(t) if t > 3.4 else .3)): dots(A, f'M{CX + dx} 14V118Q{CX + dx} 140 {CX + dx * .4:.1f} 160', AIR, 17, 30, op, ot, 6, prog=run)
    for q, (dx, col) in enumerate(((-24, FUEL), (-8, AIR), (8, '#e09a00'), (24, AIR))): dots(A, f'M{CX + dx * .4:.1f} 172Q{CX + dx} 214 {CX + dx} 240V356', col, 17, 30, lambda t: .45 + .55 * max(wide(t), on(t, *W[2], T)), sorted(set(ot + wt + [8, 8.2, 11.8, 12])), 6, prog=lambda t, q=q: run(t) + q * .008)
    A.move(f'<path d="M284 166L298 172L284 178Z" fill="{FUEL}"/><circle cx="302" cy="172" r="4" fill="{FUEL}"/>', lambda t: {'opacity': f(.5 + .5 * math.sin(2 * math.pi * t) ** 2)}, {'opacity': '1'}, [i / 4 for i in range(65)])
    ch = lambda t: 82 - 70 * (1 - ramp(t, 3, 4)) if t < 12 else 82 - 70 * ramp(t, T - .5, T); th = lambda t: 28 + 54 * wide(t)
    flap = lambda col: f'<rect x="-41" y="-4" width="82" height="8" rx="3" fill="{col}"/><circle r="7" fill="#fff" stroke="{DARK}" stroke-width="3.500"/>'
    A.move(flap(MAIN), lambda t: {'transform': at(CX, 66, ch(t))}, {'transform': at(CX, 66, 82)}, [0, 3, 3.25, 3.5, 3.75, 4, T - .5, T - .35, T - .2, T - .05]); A.move(flap(MAIN), lambda t: {'transform': at(CX, 290, th(t))}, {'transform': at(CX, 290, 28)}, wt)
    # accelerator pedal
    A.add(f'<path d="M290 290H374V322" fill="none" stroke="{DARK}" stroke-width="5" stroke-dasharray="8 5"/>'); A.move(f'<rect x="-4" y="-9" width="66" height="13" rx="4" fill="{DARK}"/><path d="M12 -9V4M24 -9V4M36 -9V4M48 -9V4" stroke="#8b949c" stroke-width="3"/>', lambda t: {'transform': at(374, 334, -30 + 24 * wide(t))}, {'transform': at(374, 334, -30)}, wt); A.add(f'<path d="M364 350H452" stroke="{DARK}" stroke-width="5"/>')
    A.move(f'<path d="M412 236V262" stroke="{MAIN}" stroke-width="8"/><path d="M398 260H426L412 282Z" fill="{MAIN}"/>', lambda t: {'transform': at(0, 8 * wide(t)), 'opacity': f(on(t, 12, 16, T))}, {'opacity': '0'}, wt + [12, 12.2])
    A.add(lead(384, 66, 334, 66) + lead(384, 172, 312, 172)); 
    for n, x, y in ((1, 396, 66), (2, 146, 226), (3, 396, 172), (4, 204, 300)): num(A, n, x, y, *W[n - 1])
    A.add(lead(218, 298, 248, 294)); A.steps(W); A.save()

def air_filters():
    A = Anim('air-filters', 600, 236, 10.5); T = A.dur; W = [(0, 3.5), (3.5, 7), (7, 10.5)]
    for i, cx in enumerate((100, 300, 500)):
        A.add(f'<g transform="translate({cx} 0)">')
        A.add(f'<path d="M-84 {"62" if i == 0 else "76"}V176H-18V230H18V176H84V{"62" if i == 0 else "76"}" fill="#eef1f3" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/><path d="M-15 172H15V230H-15Z" fill="#e2f2fc"/><path d="M-90 44H90" stroke="{DARK}" stroke-width="10" stroke-linecap="round"/>')
        if i:                                                                          # oil in the bottom of the bowl
            A.add(f'<path d="M-81 150Q-70 145 -58 150T-34 150H-20V173H-81ZM81 150Q70 145 58 150T34 150H20V173H81Z" fill="{OIL}"/><path d="M-18 176V92M18 176V92" stroke="{DARK}" stroke-width="5"/>')
            A.add('<path d="M-54 48V134M54 48V134" stroke="#8b949c" stroke-width="4"/>')
        if i == 0: A.add(''.join(f'<path d="M{sg * 60} 50V172M{sg * 51} 50V172M{sg * 42} 50V172M{sg * 33} 50V172" stroke="{PAPER}" stroke-width="5"/>' for sg in (-1, 1)))
        if i == 1: A.add(''.join(f'<path d="M{sg * 48} 86L{sg * 24} 104M{sg * 48} 104L{sg * 24} 122M{sg * 48} 122L{sg * 24} 86M{sg * 36} 82V128" stroke="#8b949c" stroke-width="2.500"/>' for sg in (-1, 1)))
        if i == 2: A.add(''.join(f'<path d="M{sg * 49} 58V130M{sg * 41} 58V130M{sg * 33} 58V130M{sg * 25} 58V130" stroke="{PAPER}" stroke-width="4.500"/>' for sg in (-1, 1)))
        for sg in (-1, 1):
            d = f'M{sg * 98} 60H{sg * 67}V138H{sg * 44}V74H{sg * 9}V232'
            if i == 0: d = f'M{sg * 98} 54L{sg * 74} 64V104Q{sg * 74} 112 {sg * 64} 112H{sg * 9}V232'
            dots(A, d, AIR, 14, 36, lambda t, i=i: .55 + .45 * on(t, *W[i], T), [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]], 5)
            for k in range(5):                                                         # dust stays behind
                t0 = .3 + k * 1.7 + (.5 if sg > 0 else 0); end = (sg * 66, 74 + k * 20) if i == 0 else (sg * (73 - k * 5), 156 + k * 7 % 13)
                def dust(t, t0=t0, end=end, sg=sg, i=i):
                    x = max(0, min(1, (t - t0) / 1.1)); mid = (sg * 76, 66); p0 = (sg * 98, 56)
                    q = mix(p0, mid, x * 2.5) if x < .4 else mix(mid, end, (x - .4) / .6); return {'transform': at(*q), 'opacity': f(ramp(t, t0, t0 + .15) * (1 - ramp(t, T - .5, T - .1)))}
                A.move('<circle r="3.600" fill="#5b4630"/>', dust, {'transform': at(*end), 'opacity': '1'}, [0, t0, t0 + .15, t0 + .44, t0 + 1.1, T - .5, T - .1])
        A.add('</g>'); num(A, i + 1, cx, 20, *W[i])
    A.steps(W); A.save()

def radiator_cap():
    A = Anim('radiator-cap', 500, 330, 12); T = A.dur; W = [(0, 6), (6, 12)]; WARM, COOL = '#ee6a4d', '#5fb4e6'
    hot = lambda t: ramp(t, .2, 1.4) - ramp(t, 6, 7.2); ht = [0, .2, .5, .8, 1.1, 1.4, 6, 6.3, 6.6, 6.9, 7.2]
    p = lambda t: ramp(t, 1.4, 2) - ramp(t, 5.2, 5.8); pt = [0, 1.4, 1.55, 1.7, 1.85, 2, 5.2, 5.35, 5.5, 5.65, 5.8]
    v = lambda t: ramp(t, 7.4, 7.9) - ramp(t, 11.2, 11.7); vt = [0, 7.4, 7.55, 7.7, 7.9, 11.2, 11.4, 11.55, 11.7]
    lev = lambda t: 34 * (max(0, min(1, (t - 2.2) / 3)) - max(0, min(1, (t - 8) / 3.2)))
    # radiator top and neck
    A.add(f'<path d="M20 232H88V96H212V232H280V318H20Z" fill="#fff" stroke="{DARK}" stroke-width="6" stroke-linejoin="round"/>')
    A.move('<path d="M23 235H91V200H209V235H277V315H23Z"/>', lambda t: {'fill': blend(COOL, WARM, hot(t))}, {'fill': WARM}, ht)
    A.move('<path d="M91 132H209V201H91Z"/>', lambda t: {'fill': blend(COOL, WARM, hot(t))}, {'fill': WARM}, ht)
    A.add(f'<path d="M88 194H112V204H88ZM212 194H188V204H212Z" fill="{DARK}"/>')
    # tube and expansion tank
    tube = 'M209 150H306V288H352'; pipe(A, tube, 12, DARK); A.add(f'<path d="M206 144H222V156H206Z" fill="{COOL}"/>')
    A.move(f'<path d="{tube}" fill="none" stroke-width="12"/>', lambda t: {'stroke': blend(COOL, WARM, hot(t))}, {'stroke': WARM}, ht)
    A.add(f'<rect x="350" y="140" width="128" height="170" rx="12" fill="#eef1f3" stroke="{DARK}" stroke-width="5"/><rect x="392" y="126" width="44" height="14" rx="4" fill="{DARK}"/><clipPath id="radiator-cap-c"><rect x="353" y="143" width="122" height="164" rx="9"/></clipPath><g clip-path="url(#radiator-cap-c)">')
    A.move('<rect x="350" y="246" width="130" height="120"/>', lambda t: {'transform': at(0, -lev(t)), 'fill': blend(COOL, WARM, .45 * hot(t))}, {'transform': at(0, -20), 'fill': blend(COOL, WARM, .45)}, sorted(ht + [2.2, 5.2, 8, 11.2])); A.add('</g><path d="M366 214H384M366 246H384" stroke="#454d55" stroke-width="4"/>')
    vis = lambda g: lambda t: ramp(g(t), .4, .9)
    dots(A, 'M170 300L182 222L190 200V178L200 150H306V288H372', '#fff', 16, 30, vis(p), pt, 6, '.95'); dots(A, 'M118 300L118 222L108 196V178L118 158H190L206 150', '#fff', 16, 30, vis(p), pt, 6, '.95')
    dots(A, 'M372 288H306V150H186L150 172V232L130 292', '#fff', 16, 30, vis(v), vt, 6, '0')
    # cap: spring and big valve; small valve in its middle
    A.add(f'<path d="M70 118V72Q70 58 84 58H216Q230 58 230 72V118H216V84H84V118Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/><rect x="118" y="40" width="64" height="18" rx="7" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    A.move('<path d="M-36 0H36L-36 15L36 30L-36 45L36 60L-36 75L36 90H-36" fill="none" stroke="#5d666e" stroke-width="5" stroke-linejoin="round"/>', lambda t: {'transform': f'translate(150px,88px) scale(1,{f((92 - 17 * p(t)) / 90)})'}, {'transform': 'translate(150px,88px) scale(1,.83)'}, pt)
    A.move(f'<path d="M100 180H138V194H100ZM162 180H200V194H162Z" stroke="{DARK}" stroke-width="2.500"/>', lambda t: {'transform': at(0, -17 * p(t)), 'fill': blend('#7b858e', '#ffb01f', on(t, *W[0], T))}, {'transform': at(0, -17), 'fill': '#ffb01f'}, sorted(pt + [6 - .2, 6, T - .001]))
    A.move(f'<path d="M150 172V200" stroke="{DARK}" stroke-width="4"/><rect x="133" y="196" width="34" height="9" rx="3" stroke="{DARK}" stroke-width="2.500"/>', lambda t: {'transform': at(0, -17 * p(t) + 14 * v(t)), 'fill': blend('#7b858e', '#ffb01f', on(t, *W[1], T))}, {'transform': at(0, -17), 'fill': '#7b858e'}, sorted(pt + vt + [6, 6.2]))
    A.add(lead(254, 208, 196, 184)); num(A, 1, 262, 214, *W[0]); A.add(lead(44, 208, 136, 200)); num(A, 2, 44, 208, *W[1])
    A.steps(W); A.save()

def air_cooling():
    A = Anim('air-cooling', 560, 312, 9); T = A.dur; W = [(0, 3), (3, 6), (6, 9)]; Y = 150
    A.add('<path d="M90 40Q200 40 262 34H520V268H262Q200 260 90 260Z" fill="#f2f7fa"/>')
    A.move('<path d="M90 40Q200 40 262 34H524M90 260Q200 260 262 268H524" fill="none" stroke-width="10" stroke-linecap="round"/>', lambda t: {'stroke': blend(DARK, MAIN, on(t, *W[1], T))}, {'stroke': DARK}, [0, 3, 3.2, 5.8, 6])
    ys = [68 + 27 * k for k in range(7)]
    A.add(''.join(f'<rect x="312" y="{y - 13.5 - 4}" width="178" height="8" rx="3" fill="#8b949c"/>' for y in ys + [ys[-1] + 27]))
    A.move(''.join(f'<rect x="312" y="{y - 13.5 - 4}" width="178" height="8" rx="3"/>' for y in ys + [ys[-1] + 27]), lambda t: {'fill': '#e8743b', 'opacity': f(.35 + .65 * on(t, *W[2], T))}, {'fill': '#e8743b', 'opacity': '.7'}, [0, 6, 6.2, 8.8, T])
    for k, y in enumerate(ys):
        y0 = Y + (y - Y) * .8; dots(A, f'M112 {f(y0)}Q230 {f(y0)} 300 {y}H350', AIR, 18, 36, lambda t: 1, None, 7); dots(A, f'M452 {y}H540', '#f08a5d', 18, 36, lambda t: 1, None, 7)
    for y in (82, 116, 184, 218): dots(A, f'M8 {y}H80', AIR, 18, 36, lambda t: 1, None, 7)
    # cylinder
    A.add(f'<rect x="350" y="42" width="102" height="222" rx="6" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/><rect x="364" y="56" width="74" height="206" fill="#fff"/>')
    A.move('<rect x="364" y="56" width="74" height="100" fill="#ff8a2a"/>', lambda t: {'opacity': f(.25 + .75 * (.5 + .5 * math.cos(2 * math.pi * t / 1.5)) ** 2)}, {'opacity': '.8'}, [1.5 * k / 8 for k in range(49)]); piston_in(A, 364, 438, 84, 146, 262, 1.5)
    # fan from the side
    A.add(f'<path d="M36 {Y}H92" stroke="{DARK}" stroke-width="9"/>')
    for ph in (0, 90): A.move('<path d="M-7 -8Q-18 -56 -5 -92Q10 -60 7 0Q18 56 5 92Q-10 60 -7 -8Z"/>', lambda t, ph=ph: {'transform': f'translate(94px,{Y}px) scale(1,{f(math.cos(math.radians(ph) + 2 * math.pi * t / .9) or .01)})', 'fill': blend('#7b858e', MAIN, on(t, *W[0], T))}, {'transform': f'translate(94px,{Y}px) scale(1,{[1, .45][ph > 0]})', 'fill': '#7b858e'}, sorted([.9 * k / 12 for k in range(121)] + [2.8, 3]))
    A.add(f'<rect x="82" y="{Y - 15}" width="24" height="30" rx="7" fill="{DARK}"/>')
    A.add(lead(331, 284, 331, 246))
    for n, x, y in ((1, 50, 44), (2, 200, 40), (3, 331, 295)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def overheating():
    A = Anim('overheating', 560, 270, 24); T = A.dur; W = [(4 * i, 4 * i + 4) for i in range(6)]
    A.add('<clipPath id="overheating-c"><rect width="560" height="270" rx="10"/></clipPath><g clip-path="url(#overheating-c)">')
    def scene(a, b, still, draw):
        k = len(A.body); draw(); inner = ''.join(A.body[k:]); del A.body[k:]; A.move(inner, lambda t: {'opacity': f(on(t, a, b, T, .3))}, {'opacity': still}, [0, a, a + .3, b - .3, b, T])
    puffs = lambda x, y, op, n=5: [A.move(f'<circle r="{11 + q % 3 * 3}" fill="#b9c4cc"/>', lambda t, q=q: {'transform': at(x + 16 * math.sin(q * 2.1) + 6 * math.sin(3 * t + q), y - 62 * ((t / 2 + q / n) % 1), 0, .5 + .8 * ((t / 2 + q / n) % 1)), 'opacity': f(.85 * op(t) * math.sin(math.pi * ((t / 2 + q / n) % 1)))}, {'transform': at(x + 16 * math.sin(q * 2.1), y - 12 * q), 'opacity': '.6'}, sorted({(2 * (c - q / n + z)) for c in range(0, 13) for z in (.001, .15, .35, .5, .7, .85, .999) if 0 < 2 * (c - q / n + z) < T})) for q in range(n)]
    def road():
        A.add(f'<rect width="560" height="270" fill="{GRASS}"/><rect y="30" width="560" height="190" fill="{ASPHALT}"/><path d="M0 40H560M0 172H560" stroke="#fff" stroke-width="4"/><path d="M0 106H560" stroke="{AMBER}" stroke-width="4" stroke-dasharray="26 18"/>{tree(70, 248, 13)}{tree(300, 250, 11)}{tree(500, 246, 14)}{tree(180, 12, 12)}{tree(420, 14, 12)}')
        r = Route((-60, 139), (190, 139, 60), (300, 197, 60), (470, 197)); g = pace([(0, 0), (3.2, r.len), (3.9, r.len), (T, r.len)])
        A.move(car(BLUE) + f'<path d="M26 15H33M-32 15H-26" stroke="#ffb01f" stroke-width="6"/>', lambda t: {'transform': at(*r.at(g(t)), 1.2)}, {'transform': at(*r.at(r.len), 1.2)}, [3.2 * i / 40 for i in range(41)])
        puffs(500, 190, lambda t: ramp(t, 2.8, 3.3), 4)
    def side():
        A.add(f'<rect width="560" height="270" fill="#e6f1f8"/><rect y="216" width="560" height="54" fill="{ASPHALT}"/><path d="M0 222H560" stroke="#fff" stroke-width="4"/>')
        bon = lambda t: ramp(t, 8.2, 9.2); off = lambda t: ramp(t, 12.8, 13.4); shake = lambda t: 1.2 * math.sin(2 * math.pi * t * 3) * (1 - off(t)) * (4 <= t <= 16)
        A.move('<rect x="262" y="118" width="94" height="72" fill="#3a4148"/>', lambda t: {'opacity': f(ramp(t, 8.2, 8.5))}, {'opacity': '1'}, [0, 8.2, 8.5, T])
        turn = lambda t: .01 + 360 * (1.4 * min(t, 13) + (.6 * (1 - (1 - min(1, max(0, t - 13))) ** 2)))
        A.add('<circle cx="318" cy="152" r="27" fill="#dfe3e6"/>'); A.move(''.join(f'<path d="M0 0Q14 -5 17 -18" transform="rotate({k * 72})" fill="none" stroke="{DARK}" stroke-width="7" stroke-linecap="round"/>' for k in range(5)) + '<circle r="5" fill="#fff"/>', lambda t: {'transform': at(318, 152, turn(t))}, {'transform': at(318, 152)}, [0, 13, 13.25, 13.5, 13.75, 14, T])
        cover = lambda t: 1 - ramp(t, 8.6, 9)
        A.add(f'<path d="M28 196V150Q32 132 60 128L104 78Q112 70 128 70H212Q228 70 236 80L266 122V190H356V196Z" fill="{BLUE}"/><path d="M76 126L112 86Q116 82 126 82H160V126ZM172 126V82H210Q220 82 225 89L250 126Z" fill="#dcebf3"/><path d="M354 134H366V196H354Z" fill="{BLUE}"/><path d="M356 140H367V156H356Z" fill="#fff3b0"/>')
        A.move(f'<rect x="262" y="124" width="96" height="70" fill="{BLUE}"/>', lambda t: {'opacity': f(cover(t))}, {'opacity': '0'}, [0, 8.6, 8.8, 9, T])
        A.move(f'<path d="M0 0Q50 -6 98 12V22L0 12Z" fill="#2f69b8"/>', lambda t: {'transform': at(264, 116, .01 - 52 * bon(t))}, {'transform': at(264, 116, -52)}, [0, 8.2, 8.45, 8.7, 8.95, 9.2, T])
        A.add(''.join(f'<circle cx="{x}" cy="198" r="28" fill="#23282e"/><circle cx="{x}" cy="198" r="14" fill="#dfe3e6"/>' for x in (92, 300)))
        puffs(318, 116, lambda t: 1 - .85 * ramp(t, 13.2, 15.6), 6)
        # clock: idle for 3 to 5 minutes
        cx, cy = 464, 104; pt = lambda m, r: f'{f(cx + r * math.sin(m * math.pi / 6))} {f(cy - r * math.cos(m * math.pi / 6))}'
        k = len(A.body)
        A.add(f'<circle cx="{cx}" cy="{cy}" r="58" fill="#fff" stroke="{DARK}" stroke-width="6"/><path d="M{cx} {cy}L{pt(3, 50)}A50 50 0 0 1 {pt(5, 50)}Z" fill="#a9dcbb"/>' + ''.join(f'<path d="M{pt(m, 50)}L{pt(m, 43)}" stroke="{DARK}" stroke-width="3"/>' for m in range(12)) + f'<text x="{cx}" y="{cy + 88}" text-anchor="middle" font-family="sans-serif" font-size="22" font-weight="700" fill="{INK}">3 – 5′</text>')
        A.move(f'<path d="M0 6V-40" stroke="{MAIN}" stroke-width="6" stroke-linecap="round"/><circle r="6" fill="{MAIN}"/>', lambda t: {'transform': at(cx, cy, .01 + 135 * max(0, min(1, (t - 4.4) / 3)))}, {'transform': at(cx, cy, 120)}, [0, 4.4, 7.4, T]); c = ''.join(A.body[k:]); del A.body[k:]
        A.move(c, lambda t: {'opacity': f(on(t, 4, 8, T, .3))}, {'opacity': '0'}, [0, 4, 4.3, 7.7, 8, T])
        # look: is the fan turning, is water dripping?
        A.move(f'<circle cx="318" cy="152" r="38" fill="none" stroke="{AMBER}" stroke-width="7"/><path d="M356 152H412" stroke="{AMBER}" stroke-width="5"/><circle cx="452" cy="152" r="40" fill="#fff" stroke="{AMBER}" stroke-width="6"/><path d="M452 126Q470 150 470 160A18 18 0 0 1 434 160Q434 150 452 126Z" fill="#5fb4e6"/><text x="452" y="168" text-anchor="middle" font-family="sans-serif" font-size="24" font-weight="700" fill="#fff">?</text>', lambda t: {'opacity': f(on(t, 9.2, 12, T, .3))}, {'opacity': '1'}, [0, 9.2, 9.5, 11.7, 12, T])
        # engine off, then it cools
        A.move(f'<circle cx="464" cy="82" r="38" fill="#dfe3e6" stroke="{DARK}" stroke-width="6"/>', lambda t: {'opacity': f(on(t, 12, 16, T, .3))}, {'opacity': '0'}, [0, 12, 12.3, 15.7, 16, T]); k = len(A.body)
        A.move(f'<rect x="-5" y="-26" width="10" height="38" rx="4" fill="{DARK}"/><circle cy="18" r="13" fill="{AMBER}" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': at(464, 82, 60 - 60 * ramp(t, 12.6, 13.1) + .01)}, {'transform': at(464, 82)}, [0, 12.6, 12.75, 12.9, 13.1, T])
        A.add(f'<path d="M456 142a8 8 0 0 1 16 0V212a14 14 0 1 1 -16 0Z" fill="#fff" stroke="{DARK}" stroke-width="4"/><circle cx="464" cy="224" r="8" fill="#ee6a4d"/>'); A.move('<rect x="460.500" y="-76" width="7" height="80" fill="#ee6a4d"/>', lambda t: {'transform': f'translate(0px,220px) scale(1,{f(1 - .7 * ramp(t, 13.2, 15.6))})'}, {'transform': 'translate(0px,220px) scale(1,.5)'}, [0, 13.2, 13.8, 14.4, 15, 15.6, T]); c = ''.join(A.body[k:]); del A.body[k:]
        A.move(c, lambda t: {'opacity': f(on(t, 12, 16, T, .3))}, {'opacity': '0'}, [0, 12, 12.3, 15.7, 16, T])
    def cap():
        op = lambda t: ramp(t, 21, 22.2); half = lambda t: ramp(t, 16.8, 17.6); away = lambda t: t >= 20.4
        A.add(f'<rect width="560" height="270" fill="#eef4f7"/><path d="M250 190H540V270H250Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><path d="M262 214H528M262 232H528M262 250H528" stroke="#8b949c" stroke-width="4"/><rect x="366" y="160" width="60" height="32" fill="#8b949c" stroke="{DARK}" stroke-width="5"/>')
        # pressure leaving: a little hiss
        for sg in (-1, 1):
            for q in range(3): A.move(f'<path d="M0 0q{sg * 8} -7 {sg * 16} 0t{sg * 16} 0" fill="none" stroke="#7d9bb0" stroke-width="5" stroke-linecap="round"/>', lambda t, q=q, sg=sg: {'transform': at(396 + sg * (46 + 26 * (t % 1)), 156 - 22 * (q - 1) - 8), 'opacity': f(math.sin(math.pi * (t % 1)) * fade(t, 17.4, 19.8, .4))}, {'opacity': '0'}, [0, 17.4] + [17.4 + .1 * z for z in range(1, 25)] + [T])
        # person
        A.add(f'<path d="M40 270V214Q44 172 92 168H122Q160 172 166 214V270Z" fill="#ff8a3d"/><rect x="94" y="146" width="26" height="30" fill="{SKIN}"/>')
        head = f'<path d="M-30 -34Q-30 -66 2 -66Q32 -64 32 -36L42 -20L32 -16V-4Q32 8 16 8H-4Q-28 6 -30 -34Z" fill="{SKIN}"/><path d="M-34 -28Q-40 -74 2 -76Q36 -74 34 -46Q10 -54 -4 -46Q-10 -40 -10 -26L-18 -18Z" fill="#241a16"/><circle cx="18" cy="-32" r="4" fill="#1a1411"/><path d="M18 -4H30" stroke="#4d2a1b" stroke-width="3" stroke-linecap="round"/><path d="M-8 -26q-7 -5 -8 4t8 8" fill="none" stroke="#5f3a24" stroke-width="4"/>'
        A.move(head, lambda t: {'transform': f'translate(106px,146px) scale({f(1 - 2 * ramp(t, 20.2, 20.8)) if abs(1 - 2 * ramp(t, 20.2, 20.8)) > .05 else ".05"},1)'}, {'transform': 'translate(106px,146px) scale(1,1)'}, [0, 20.2, 20.35, 20.5, 20.65, 20.8, T])
        # hand, cloth and cap move together
        mv = lambda t: f'translate(150px,206px) rotate({f(-12 * op(t))}deg) translate({f(246 + 7 * math.sin(2 * math.pi * half(t)))}px,-50px)'
        mt = [0] + [16.8 + .1 * i for i in range(9)] + [21 + .15 * i for i in range(9)] + [T]
        A.move(f'<path d="M-250 40Q-150 60 -66 6" fill="none" stroke="#ff8a3d" stroke-width="30" stroke-linecap="round"/><path d="M-70 8L-30 -12" stroke="{SKIN}" stroke-width="22" stroke-linecap="round"/><rect x="-40" y="-12" width="80" height="24" rx="6" fill="{DARK}"/><path d="M-48 -8Q-44 -34 -16 -30Q8 -40 30 -28Q52 -26 50 -4L56 18L38 10L24 22L8 12L-10 24L-24 12L-44 20Z" fill="#f4e3b8" stroke="#b39b62" stroke-width="3" stroke-linejoin="round"/><path d="M-34 -20Q-10 -36 18 -24" fill="none" stroke="{SKIN}" stroke-width="17" stroke-linecap="round"/><path d="M-16 -18L22 -14" stroke="{SKIN}" stroke-width="10" stroke-linecap="round"/>', lambda t: {'transform': mv(t)}, {'transform': mv(0)}, mt)
    scene(0, 4, '0', road); scene(4, 16, '1', side); scene(16, 24, '0', cap); A.add('</g>')
    for i in range(6): A.move(f'<circle r="17" fill="{MAIN}" stroke="#fff" stroke-width="3"/><text y="6.500" font-family="sans-serif" font-size="19" font-weight="700" text-anchor="middle" fill="#fff">{i + 1}</text>', lambda t, i=i: {'opacity': f(on(t, *W[i], T, .15))}, {'opacity': '1' if i == 2 else '0'}, [0, W[i][0], W[i][0] + .15, W[i][1] - .15, W[i][1], T]); A.body[-1] = f'<g transform="translate(28 28)">{A.body[-1]}</g>'
    A.steps(W); A.save()

def dipstick():
    A = Anim('dipstick', 560, 300, 14); T = A.dur; W = [(0, 3.5), (3.5, 7), (7, 10.5), (10.5, 14)]
    lv = lambda t: 1 - ramp(t, 3.5, 4.5) + ramp(t, 7, 8) + ramp(t, 10.5, 11.5) - ramp(t, T - .7, T - .05)       # 0 low, 1 right, 2 too high
    lt = [0] + [a + .125 * i for a in (3.5, 7, 10.5) for i in range(9)] + [T - .7 + .13 * i for i in range(6)]
    # engine on level ground
    A.add(f'<path d="M10 276H300" stroke="{DARK}" stroke-width="6"/><path d="M50 276V262H72V276M224 276V262H246V276" fill="{DARK}"/><path d="M60 40H236V170H60Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><path d="M96 54H146V150H96ZM158 54H208V150H158Z" fill="#fff"/>'
          '<path d="M97 82H145V116H97ZM159 104H207V138H159Z" fill="#7b858e"/><path d="M97 90H145M159 112H207" stroke="#e4e8eb" stroke-width="3"/>')
    A.add(f'<path d="M50 170H246L232 262H64Z" fill="#fff" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/><clipPath id="dipstick-c"><path d="M53 173H243L230 259H66Z"/></clipPath><g clip-path="url(#dipstick-c)">')
    A.move(f'<rect x="40" y="0" width="220" height="100" fill="{OIL}"/>', lambda t: {'transform': at(0, 240 - 25 * lv(t))}, {'transform': at(0, 215)}, lt); A.add('</g>')
    A.add(f'<path d="M262 74L222 190" stroke="{DARK}" stroke-width="13"/><path d="M262 74L222 190" stroke="#fff" stroke-width="7"/><path d="M270 50L204 242" stroke="#5d666e" stroke-width="4"/><circle cx="274" cy="38" r="12" fill="none" stroke="{AMBER}" stroke-width="7"/>')
    # step 1: spirit level and a cold thermometer
    A.move(f'<rect x="84" y="284" width="128" height="15" rx="7" fill="#d9f2c4" stroke="{DARK}" stroke-width="3"/><path d="M134 284V299M162 284V299" stroke="{DARK}" stroke-width="2.500"/><ellipse cx="148" cy="291.500" rx="10" ry="4.500" fill="#fff" stroke="#5a9b45" stroke-width="2"/><path d="M20 90a8 8 0 0 1 16 0V146a14 14 0 1 1 -16 0Z" fill="#fff" stroke="{DARK}" stroke-width="4"/><path d="M28 138V158" stroke="#5fb4e6" stroke-width="8" stroke-linecap="round"/><circle cx="28" cy="158" r="8" fill="#5fb4e6"/>', lambda t: {'opacity': f(.35 + .65 * on(t, *W[0], T))}, {'opacity': '1'}, [0, 3.3, 3.5])
    # the end of the stick, close up
    A.add(f'<path d="M206 236L340 30M206 246L340 286" stroke="{MAIN}" stroke-width="2" stroke-dasharray="6 5"/><rect x="340" y="14" width="206" height="272" rx="14" fill="#fdf8ef" stroke="{MAIN}" stroke-width="4"/><path d="M424 18H456V250Q456 264 440 264Q424 264 424 250Z" fill="#dfe3e6" stroke="{DARK}" stroke-width="4"/>')
    A.add('<clipPath id="dipstick-s"><path d="M426 18H454V250Q454 262 440 262Q426 262 426 250Z"/></clipPath><g clip-path="url(#dipstick-s)">'); A.move(f'<rect x="420" y="0" width="40" height="280" fill="{OIL}"/>', lambda t: {'transform': at(0, 226 - 72 * lv(t))}, {'transform': at(0, 154)}, lt); A.add('</g>')
    A.add(f'<path d="M412 118H468M412 194H468" stroke="{NO}" stroke-width="5"/><path d="M476 118V194" stroke="{OK}" stroke-width="7"/>')
    for i, (ok, y) in enumerate(((0, 226), (1, 156), (0, 82))): A.move(f'<g transform="translate(508 {y})">{badge(ok)}</g>', lambda t, i=i: {'opacity': f(on(t, W[i + 1][0] + .8, W[i + 1][1], T))}, {'opacity': '1' if i == 1 else '0'}, [0, W[i + 1][0] + .8, W[i + 1][0] + 1, W[i + 1][1] - .2, W[i + 1][1]])
    for n, x, y in ((1, 28, 200), (2, 384, 226), (3, 384, 156), (4, 384, 82)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

# ── The other electrical and transmission loops (lessons 5.1 to 5.3) ─────────
GO = '#1f9d55'
def word(x, y, t, size=15, col=INK, anchor='middle'): return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="700" text-anchor="{anchor}" fill="{col}">{t}</text>'
def lock(x, y, s=1): return f'<g transform="translate({x} {y}) scale({s})"><path d="M-8 -4V-12a8 8 0 0 1 16 0V-4" fill="none" stroke="{DARK}" stroke-width="5"/><rect x="-14" y="-5" width="28" height="22" rx="4" fill="{AMBER}" stroke="{DARK}" stroke-width="3"/><circle cy="6" r="3.500" fill="{DARK}"/></g>'
def battery(x, y, w=122, h=82):
    """Battery from the front; minus on the left, plus on the right, plus a little thicker."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{MAIN}"/><rect x="{x}" y="{y}" width="{w}" height="{h * .24:.1f}" rx="6" fill="#2d315f"/><rect x="{x + w * .13:.1f}" y="{y - 15}" width="{w * .12:.1f}" height="17" rx="3" fill="#8b949c"/><rect x="{x + w * .69:.1f}" y="{y - 18}" width="{w * .18:.1f}" height="20" rx="3" fill="{RED}"/>'
            f'<path d="M{x + w * .11:.1f} {y + h * .58:.1f}h{w * .15:.1f}M{x + w * .7:.1f} {y + h * .58:.1f}h{w * .16:.1f}M{x + w * .78:.1f} {y + h * .58 - w * .08:.1f}v{w * .16:.1f}" stroke="#fff" stroke-width="5"/>')
def side_car(col):
    """Car from the side, driving to the right; 0,0 is on the ground in the middle. Wheels are drawn by the caller."""
    return f'<g transform="translate(-192 -226)"><path d="M28 196V150Q32 132 60 128L104 78Q112 70 128 70H212Q228 70 236 80L266 122Q330 124 356 142V196Z" fill="{col}"/><path d="M76 126L112 86Q116 82 126 82H160V126ZM172 126V82H210Q220 82 225 89L250 126Z" fill="#dcebf3"/><path d="M344 146H357V160H344Z" fill="#fff3b0"/><path d="M27 148H36V166H27Z" fill="{NO}"/></g>'
WHEEL = '<circle r="28" fill="#23282e"/><circle r="15" fill="#dfe3e6"/><path d="M0 -15V15M-15 0H15" stroke="#7b858e" stroke-width="4"/>'
def rates(parts):
    """[(until second, bars per second)] → how far a turning part has come, for stripes(): (bars in all, times)."""
    t0, v, pts = 0, 0, [(0, 0)]
    for t1, r in parts: v += r * (t1 - t0); pts.append((t1, v)); t0 = t1
    n = round(v) or 1; return n, [(t, q / v if v else 0) for t, q in pts]
def along(pts, t): return next(a + (b - a) * (t - t0) / (t1 - t0) for (t0, a), (t1, b) in zip(pts, pts[1:]) if t <= t1)
def lit(A, inner, a, b, still='0', low=.25): A.move(inner, lambda t: {'opacity': f(low + (1 - low) * on(t, a, b, A.dur))}, {'opacity': still}, [0, a, a + .2, b - .2, b, A.dur])

def starting():
    A = Anim('starting', 560, 306, 15); T = A.dur; W = [(3 * i, 3 * i + 3) for i in range(5)]; CX, CY = 130, 116; AN = (-75, -25, 25, 75)
    ang = lambda t: AN[0] + 50 * (ramp(t, 3, 3.4) + ramp(t, 6, 6.4) + ramp(t, 9, 9.4) - ramp(t, 12, 12.3)) - 100 * ramp(t, T - .4, T - .02)
    up, down = 'M116 203V170', 'M182 146H272V240'
    for d in (up, down): pipe(A, d, 5, DARK)
    A.add(battery(20, 220, 118, 76)); st = lambda t: ramp(t, 9.4, 9.6) - ramp(t, 11.9, 12.1); tt = [0, 9.4, 9.6, 11.9, 12.1]
    for d in (up, down):
        A.move(f'<path d="{d}" fill="none" stroke="{VOLT}" stroke-width="5" stroke-linejoin="round"/>', lambda t: {'opacity': f(st(t))}, {'opacity': '1'}, tt); dots(A, d, '#8a5b00', 14, 40, st, tt, 3)
    # key switch
    A.add(f'<circle cx="{CX}" cy="{CY}" r="62" fill="#dfe3e6" stroke="{DARK}" stroke-width="6"/><circle cx="{CX}" cy="{CY}" r="38" fill="#fff" stroke="#8b949c" stroke-width="3"/>')
    for a, w, x, y in zip(AN, ('LOCK', 'ACC', 'ON', 'START'), (34, 84, 176, 230), (88, 38, 38, 88)):
        q = math.radians(a); A.add(f'<path d="M{f(CX + 45 * math.sin(q))} {f(CY - 45 * math.cos(q))}L{f(CX + 57 * math.sin(q))} {f(CY - 57 * math.cos(q))}" stroke="{DARK}" stroke-width="5"/>' + word(x, y, w, 16))
    A.move(f'<path d="M0 -40L9 -22H-9Z" fill="{RED}"/><rect x="-10" y="-24" width="20" height="48" rx="8" fill="{MAIN}"/><circle r="4" fill="#fff"/>', lambda t: {'transform': at(CX, CY, ang(t) + .01)}, {'transform': at(CX, CY, 75)}, [0] + [a + .1 * i for a in (3, 6, 9, 12, T - .4) for i in range(5)])
    # what each place gives
    lit(A, f'<circle cx="330" cy="56" r="28" fill="none" stroke="{DARK}" stroke-width="8"/><path d="M304 56H356M330 56V82" stroke="{DARK}" stroke-width="7"/>' + lock(352, 76), 0, 3)
    use = lambda t: max(on(t, 3, 9, T), on(t, 12, T, T)); ut = [0, 3, 3.2, 8.8, 9, 12, 12.2, T - .01]
    A.move(f'<rect x="386" y="34" width="70" height="46" rx="7" fill="{MAIN}"/><circle cx="403" cy="57" r="9" fill="#fff"/><rect x="418" y="44" width="30" height="12" rx="2" fill="#bfe3f5"/><path d="M420 66H446" stroke="#fff" stroke-width="4"/><path d="M400 26q6 -9 12 0t12 0" fill="none" stroke="{MAIN}" stroke-width="4"/>', lambda t: {'opacity': f(.25 + .75 * use(t))}, {'opacity': '.25'}, ut)
    A.move(f'<path d="M488 34H502Q520 36 520 57T502 80H488Q480 57 488 34Z" fill="{DARK}"/><path d="M526 40L550 32M528 57H554M526 74L550 82" stroke="{AMBER}" stroke-width="6" stroke-linecap="round"/><circle cx="502" cy="57" r="11" fill="{AMBER}"/>', lambda t: {'opacity': f(.25 + .75 * use(t))}, {'opacity': '.25'}, ut)
    # engine, flywheel and starter motor
    n, tm = rates([(9.5, 0), (12, 9), (T, 26)]); go = lambda t: along(tm, t) * n
    A.add(f'<rect x="412" y="126" width="134" height="118" rx="8" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>')
    ph = lambda t: 2 * math.pi * (max(0, t - 9.5) * .8 if t < 12 else 2 + (t - 12) * 2)
    for i in range(3):
        A.add(f'<rect x="{425 + 38 * i}" y="138" width="30" height="66" fill="#fff"/>'); A.move(f'<rect x="{425 + 38 * i}" y="140" width="30" height="16" fill="#7b858e"/>', lambda t, i=i: {'transform': at(0, 22 + 20 * math.cos(ph(t) + 2.1 * i))}, {'transform': at(0, 22 + 18 * (i - 1))}, [0, 9.5] + [9.5 + k / 12 for k in range(1, 66)])
    A.add(f'<rect x="398" y="176" width="14" height="18" fill="#7b858e"/><rect x="374" y="116" width="25" height="130" rx="3" fill="{DARK}"/>'); stripes(A, 'M386.500 119V243', 21, 12, n, tm, '#fff', '.55', 3.5)
    eng = lambda t: ramp(t, 9.4, 9.7) - ramp(t, 12, 12.3); et = [0, 9.4, 9.5, 9.6, 9.7, 12, 12.1, 12.2, 12.3]; n2, tm2 = rates([(9.5, 0), (12, 14), (T, 0)])
    A.add('<g>'); k = len(A.body); A.add(f'<rect x="-46" y="-5" width="60" height="10" fill="#8b949c"/><rect x="0" y="-15" width="24" height="30" rx="2" fill="#c98a3a" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, 'M12 -13V13', 20, 8, n2, tm2, '#fff', '.7', 2.5); b = ''.join(A.body[k:]); del A.body[k:]
    A.move(b, lambda t: {'transform': at(338 + 36 * eng(t), 263)}, {'transform': at(374, 263)}, et); A.add('</g>')
    A.add(f'<rect x="222" y="238" width="104" height="52" rx="12" fill="{MAIN}" stroke="{DARK}" stroke-width="4"/><path d="M240 240V288M308 240V288" stroke="#2d315f" stroke-width="5"/>'); A.move(STAR, lambda t: {'transform': at(274, 264, 0, .8 + .15 * math.sin(9 * t)), 'opacity': f(st(t))}, {'transform': at(274, 264), 'opacity': '1'}, [0, 9.4] + [9.6 + .23 * i for i in range(11)] + [12.1])
    tick(A, 1, 520, 262, 12.4, T, '0')
    for n_, x, y in ((1, 24, 58), (2, 48, 32), (3, 208, 32), (4, 246, 58), (5, 480, 270)): num(A, n_, x, y, *W[n_ - 1])
    A.steps(W); A.save()

def charging():
    A = Anim('charging', 560, 300, 15); T = A.dur; W = [(3 * i, 3 * i + 3) for i in range(5)]; end = lambda t: 1 - ramp(t, T - .5, T - .1)
    kx, ky, gx, gy, R, r = 104, 206, 246, 92, 38, 22
    A.add(f'<path d="M22 60H140V256H22Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/>')
    for i in range(2):
        A.add(f'<rect x="{36 + 48 * i}" y="74" width="40" height="70" fill="#fff"/>'); A.move(f'<rect x="{36 + 48 * i}" y="76" width="40" height="22" fill="#7b858e"/><path d="M{56 + 48 * i} 98V128" stroke="#5d666e" stroke-width="7"/>', lambda t, i=i: {'transform': at(0, 14 + 13 * math.cos(2 * math.pi * t / .75 + math.pi * i))}, {'transform': at(0, 26 * i)}, [.75 * k / 8 for k in range(161)])
    # generator behind its pulley, then the belt round both pulleys
    A.move(f'<circle cx="{gx}" cy="{gy}" r="46" stroke="{DARK}" stroke-width="6"/>', lambda t: {'fill': blend('#e4e6f3', '#ffe48a', on(t, *W[1], T))}, {'fill': '#e4e6f3'}, [0, 3, 3.2, 5.8, 6]); A.add(f'<path d="M{gx - 32} {gy + 44}V{gy + 62}M{gx + 32} {gy + 44}V{gy + 62}" stroke="{DARK}" stroke-width="7"/>')
    a = math.atan2(gy - ky, gx - kx); q = math.acos((R - r) / math.hypot(gx - kx, gy - ky)); P = lambda x, y, d, w: f'{f(x + d * math.cos(w))} {f(y + d * math.sin(w))}'
    belt = f'M{P(kx, ky, R + 3, a - q)}L{P(gx, gy, r + 3, a - q)}A{r + 3} {r + 3} 0 0 1 {P(gx, gy, r + 3, a + q)}L{P(kx, ky, R + 3, a + q)}A{R + 3} {R + 3} 0 1 1 {P(kx, ky, R + 3, a - q)}Z'
    A.add(f'<path d="{belt}" fill="none" stroke="#23282e" stroke-width="8"/>'); A.move(f'<path d="{belt}" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="3" stroke-dasharray="7 11"/>', lambda t: {'stroke-dashoffset': f(-18 * 150 * t / T)}, {'stroke-dashoffset': '0'}, [0, T])
    for x, y, rr, m in ((kx, ky, R, 21), (gx, gy, r, 34)): A.move(f'<circle r="{rr}" fill="#7b858e" stroke="{DARK}" stroke-width="3"/>' + ''.join(f'<path d="M0 {-rr * .35:.1f}V{-rr * .8:.1f}" transform="rotate({k * 60})" stroke="#fff" stroke-width="{rr * .16:.1f}"/>' for k in range(6)) + f'<circle r="{rr * .22:.1f}" fill="{DARK}"/>', lambda t, x=x, y=y, m=m: {'transform': at(x, y, .01 + 360 * m / 2 * t / T)}, {'transform': at(x, y)}, [0, T])
    # wires, regulator, battery that fills up
    w1, w2 = f'M{gx + 46} {gy}H352', f'M432 {gy}H509V176'
    for d in (w1, w2): pipe(A, d, 6, DARK)
    feed(A, w1, 3.4, 4.6, VOLT, 6, n=40, gap=14, r=3.5, dot='#8a5b00')
    flow = lambda t: ramp(t, 6.8, 7) - ramp(t, 12.1, 12.4); ft = [0, 6.8, 7, 12.1, 12.4]
    A.move(f'<path d="{w2}" fill="none" stroke="{VOLT}" stroke-width="6" stroke-linejoin="round"/>', lambda t: {'opacity': f(flow(t))}, {'opacity': '1'}, ft); dots(A, w2, '#8a5b00', 14, 40, flow, ft, 3.5)
    A.add(f'<rect x="350" y="54" width="84" height="76" rx="8" fill="#fff" stroke="{MAIN}" stroke-width="6"/><path d="M353 {gy}H372M412 {gy}H431" stroke="{DARK}" stroke-width="6"/>')
    A.move(f'<path d="M0 0H42" stroke="{MAIN}" stroke-width="8" stroke-linecap="round"/><circle r="6" fill="{DARK}"/>', lambda t: {'transform': at(372, gy, .01 - 38 * (1 - ramp(t, 6.4, 6.8) + ramp(t, 12, 12.3)))}, {'transform': at(372, gy)}, [0, 6.4, 6.5, 6.6, 6.7, 6.8, 12, 12.1, 12.2, 12.3]); A.add(f'<circle cx="412" cy="{gy}" r="6" fill="{DARK}"/>')
    x, y, w, h = 388, 192, 150, 90; A.add(f'<rect x="{x + 18}" y="{y - 15}" width="18" height="17" rx="3" fill="#8b949c"/><rect x="{x + 108}" y="{y - 18}" width="26" height="20" rx="3" fill="{RED}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#e4e6f3"/><clipPath id="charging-c"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/></clipPath><g clip-path="url(#charging-c)">')
    A.move(f'<rect x="{x}" y="{y + h}" width="{w}" height="{h}" fill="#49b96f"/>', lambda t: {'transform': at(0, -22 - 68 * max(0, min(1, (t - 7.2) / 4.8)) * end(t))}, {'transform': at(0, -60)}, [0, 7.2, 12, T - .5, T - .4, T - .3, T - .2, T - .1]); A.add(f'</g><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{MAIN}" stroke-width="6"/><path d="M{x + 18} {y + 46}h20M{x + 110} {y + 46}h22M{x + 121} {y + 35}v22" stroke="{INK}" stroke-width="5"/>')
    tick(A, 1, x + 75, y + 46, 12.2, T - .1)
    for n, x, y in ((1, 40, 280), (2, 246, 26), (3, 392, 30), (4, 366, 238), (5, 530, 62)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def fuse():
    A = Anim('fuse', 560, 270, 11); T = A.dur; W = [(0, 4.5), (4.5, 11)]; B = 6.6; end = lambda t: ramp(t, T - .35, T - .05)
    top, back = 'M118 162V70H206', 'M354 70H470V112'; ret = 'M470 196V250H42V172'
    for d in (top, back, ret): pipe(A, d, 7, DARK)
    cur = lambda t: 1 if t < B else end(t); hi = lambda t: (ramp(t, 4.5, 5.2) if t < B else 0); ct = [0, 4.5, 4.7, 5, 5.2, B - .01, B, T - .35, T - .2, T - .05]
    for d in (top, back, ret):
        A.move(f'<path d="{d}" fill="none" stroke-width="7" stroke-linejoin="round"/>', lambda t: {'stroke': blend(VOLT, '#ff4a2a', hi(t)), 'opacity': f(cur(t))}, {'stroke': VOLT, 'opacity': '1'}, ct)
        dots(A, d, '#6b3f00', 16, 50, cur, ct, 4, prog=lambda t: (t + 2 * max(0, min(t, B) - 4.7)) / (T + 2 * (B - 4.7)))
    A.add(battery(20, 166, 118, 74))
    # the fuse: a thin strip in a clear case
    A.add(f'<rect x="204" y="26" width="152" height="88" rx="14" fill="#fdf4e6" stroke="{MAIN}" stroke-width="5"/><path d="M196 56H234V84H196ZM326 56H364V84H326Z" fill="#8b949c" stroke="{DARK}" stroke-width="3"/>')
    A.move(f'<path d="M234 70H258Q266 70 268 60T280 50T292 60T302 70H326" fill="none" stroke-width="7"/>', lambda t: {'stroke': blend('#c98a3a', '#ff3b1f', hi(t)), 'opacity': f(1 if t < B else end(t))}, {'stroke': '#c98a3a', 'opacity': '1'}, ct)
    A.move('<path d="M234 70H258Q264 70 266 64M326 70H302Q296 70 294 64" fill="none" stroke="#5b4630" stroke-width="7" stroke-linecap="round"/>', lambda t: {'opacity': f(0 if t < B else 1 - end(t))}, {'opacity': '0'}, ct)
    A.move(STAR, lambda t: {'transform': at(280, 56, 0, .6 + 1.4 * ramp(t, B - .05, B + .25)), 'opacity': f(fade(t, B - .05, B + .7, .15))}, {'transform': at(280, 56), 'opacity': '0'}, [0, B - .05, B + .05, B + .15, B + .25, B + .55, B + .7])
    # lamp
    A.move('<circle cx="470" cy="146" r="62" fill="#ffe27a"/>', lambda t: {'opacity': f(.55 * cur(t) + .3 * hi(t))}, {'opacity': '.55'}, ct)
    A.move(f'<circle cx="470" cy="146" r="36" stroke="{DARK}" stroke-width="5"/>', lambda t: {'fill': blend('#eef1f3', '#ffd23a', cur(t))}, {'fill': '#ffd23a'}, ct); A.add(f'<path d="M452 178V150L461 136L470 152L479 136L488 150V178" fill="none" stroke="{DARK}" stroke-width="4" stroke-linejoin="round"/><path d="M450 176H490V198H450Z" fill="#8b949c" stroke="{DARK}" stroke-width="4"/>')
    tick(A, 1, 520, 96, B + .8, T - .1)
    for n, x, y in ((1, 170, 34), (2, 392, 34)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def battery_order():
    A = Anim('battery-order', 560, 290, 14); T = A.dur; W = [(3.5 * i, 3.5 * i + 3.5) for i in range(4)]
    neg = lambda t: ramp(t, .8, 1.8) - ramp(t, 11.2, 12.2); pos = lambda t: ramp(t, 4.2, 5.2) - ramp(t, 7.7, 8.7)
    nt = [0] + [a + .125 * i for a in (.8, 11.2) for i in range(9)]; pt = [0] + [a + .125 * i for a in (4.2, 7.7) for i in range(9)]
    x, y, w, h = 160, 160, 240, 118
    A.add(f'<rect x="{x + 38}" y="{y - 30}" width="22" height="34" rx="3" fill="#aeb6bd" stroke="{DARK}" stroke-width="3"/><rect x="{x + 176}" y="{y - 30}" width="32" height="34" rx="3" fill="#aeb6bd" stroke="{DARK}" stroke-width="3"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{MAIN}"/><rect x="{x}" y="{y}" width="{w}" height="26" rx="8" fill="#2d315f"/><path d="M{x + 32} {y + 72}h34M{x + 174} {y + 72}h36M{x + 192} {y + 54}v36" stroke="#fff" stroke-width="9"/><path d="M{x + 120} {y + 40}V{y + 106}" stroke="#fff" stroke-opacity=".25" stroke-width="4"/>')
    for cx, col, fn, tm, sg, hw in ((x + 49, '#23282e', neg, nt, -1, 19), (x + 192, '#c9302a', pos, pt, 1, 24)):
        A.move(f'<path d="M{sg * hw} 0H{sg * 66}Q{sg * 92} 0 {sg * 92} -26V-46Q{sg * 92} -66 {sg * 118} -66H{sg * 260}" fill="none" stroke="{col}" stroke-width="16"/><path d="M{-hw} -13H{hw}V13H{-hw}Z" fill="{col}" stroke="#fff" stroke-width="2"/><rect x="{sg * (hw + 9) - 7}" y="-9" width="14" height="18" rx="3" fill="#dfe3e6" stroke="{DARK}" stroke-width="3"/>', lambda t, cx=cx, fn=fn: {'transform': at(cx, y - 16 - 52 * fn(t))}, {'transform': at(cx, y - 16)}, tm)
    # which way it goes
    arrow = lambda d: f'<path d="M0 {22 * d}V{-6 * d}" stroke="{GO if d < 0 else AMBER}" stroke-width="10"/><path d="M-15 {-4 * d}H15L0 {-26 * d}Z" fill="{GO if d < 0 else AMBER}"/>'
    for i, (cx, d, a) in enumerate(((x + 49, 1, .3), (x + 192, 1, 3.7), (x + 192, -1, 7.2), (x + 49, -1, 10.7))):
        A.move(arrow(d), lambda t, cx=cx, a=a: {'transform': at(cx, 34 + 4 * math.sin(2 * math.pi * (t - a) / .8)), 'opacity': f(fade(t, a, a + 2.9))}, {'transform': at(cx, 34), 'opacity': '1' if i == 0 else '0'}, [0, a, a + .25] + [a + .4 + .2 * k for k in range(12)] + [a + 2.9])
    for n, bx, by in ((1, 118, 200), (4, 118, 240), (2, 442, 200), (3, 442, 240)): num(A, n, bx, by, *W[n - 1])
    A.steps(W); A.save()

def car_lights():
    A = Anim('car-lights', 600, 268, 18); T = A.dur; W = [(3 * i, 3 * i + 3) for i in range(6)]
    A.add('<rect width="600" height="268" rx="10" fill="#28304a"/><path d="M0 214H600V258Q600 268 590 268H10Q0 268 0 258Z" fill="#1b2134"/>')
    body = lambda x, glass: f'<g transform="translate({x} 0)"><rect x="-92" y="182" width="34" height="46" rx="7" fill="#0f1320"/><rect x="58" y="182" width="34" height="46" rx="7" fill="#0f1320"/><path d="M-74 112L-54 60Q-50 50 -38 50H38Q50 50 54 60L74 112Z" fill="{BLUE}"/><path d="M-60 110L-44 68Q-42 62 -34 62H34Q42 62 44 68L60 110Z" fill="{glass}"/><path d="M-104 128Q-104 110 -84 110H84Q104 110 104 128V188Q104 198 94 198H-94Q-104 198 -104 188Z" fill="{BLUE}"/><path d="M-100 180H100" stroke="#2a5ea8" stroke-width="7"/>'
    A.add(body(150, '#9fc0d6') + f'<path d="M-36 136H36V160H-36Z" fill="#1d2a44"/><path d="M-32 144H32M-32 152H32" stroke="#5f7fb0" stroke-width="3"/>' + ''.join(f'<circle cx="{sg * 70}" cy="142" r="17" fill="#c7d0da" stroke="#1d2a44" stroke-width="3"/><circle cx="{sg * 70}" cy="170" r="7" fill="#c7d0da" stroke="#1d2a44" stroke-width="2"/><rect x="{sg * 95 - 7}" y="132" width="14" height="22" rx="4" fill="#8f6a2a"/>' for sg in (-1, 1)) + '</g>')
    A.add(body(450, '#6f8fa6') + ''.join(f'<rect x="{sg * 82 - 18}" y="124" width="36" height="17" rx="4" fill="#6e2723"/><rect x="{sg * 82 - 18}" y="143" width="36" height="13" rx="4" fill="#6e2723"/><rect x="{sg * 82 - 18}" y="158" width="36" height="11" rx="4" fill="#8f6a2a"/>' for sg in (-1, 1)) + '<rect x="-34" y="146" width="68" height="26" rx="3" fill="#7f8894"/><path d="M-24 159H24" stroke="#4a5260" stroke-width="6" stroke-dasharray="9 5"/><rect x="-14" y="138" width="28" height="6" rx="2" fill="#4a5260"/></g>')
    def light(inner, a, b, blink=False, still='0'):
        g = (lambda t: on(t, a, b, T, .12) * (1 if not blink else (1 if ((t - a) / .75) % 1 < .55 else 0))); A.move(inner, lambda t: {'opacity': f(g(t))}, {'opacity': still}, [0, a, a + .12, b - .12, b] + ([a + .75 * (k + z) for k in range(4) for z in (.001, .549, .551, .999)] if blink else []))
    glow = lambda x, y, r, c: f'<circle cx="{x}" cy="{y}" r="{r * 2.2:.0f}" fill="{c}" fill-opacity=".28"/><circle cx="{x}" cy="{y}" r="{r * 1.5:.0f}" fill="{c}" fill-opacity=".4"/>'
    light(''.join(f'<path d="M{150 + sg * 70} 142L{150 + sg * 70 - 62} 268H{150 + sg * 70 + 62}Z" fill="#fff3b0" fill-opacity=".35"/>' + glow(150 + sg * 70, 142, 17, '#fff3b0') + f'<circle cx="{150 + sg * 70}" cy="142" r="16" fill="#fffbe0"/>' for sg in (-1, 1)), 0, 3, still='1')
    light(''.join(glow(150 + sg * 70, 170, 9, '#fff3b0') + f'<circle cx="{150 + sg * 70}" cy="170" r="7" fill="#fffbe0"/>' for sg in (-1, 1)), 3, 6)
    light(glow(55, 143, 13, '#ffb01f') + '<rect x="48" y="132" width="14" height="22" rx="4" fill="#ffc23a"/>' + glow(532, 163, 13, '#ffb01f') + '<rect x="514" y="158" width="36" height="11" rx="4" fill="#ffc23a"/>', 6, 9, True)
    light(''.join(glow(450 + sg * 82, 149, 13, '#ff4a3a') + f'<rect x="{450 + sg * 82 - 18}" y="143" width="36" height="13" rx="4" fill="#ff6a58"/>' for sg in (-1, 1)), 9, 12)
    light('<path d="M436 142L408 174H492L464 142Z" fill="#fff3b0" fill-opacity=".5"/><rect x="416" y="146" width="68" height="26" rx="3" fill="#fffbe0"/><path d="M426 159H474" stroke="#28304a" stroke-width="6" stroke-dasharray="9 5"/><rect x="436" y="138" width="28" height="6" rx="2" fill="#fff"/>', 12, 15)
    light(''.join(glow(450 + sg * 82, 132, 21, '#ff2a1a') + f'<rect x="{450 + sg * 82 - 18}" y="124" width="36" height="17" rx="4" fill="#ff2a1a" stroke="#fff" stroke-width="1.500"/>' for sg in (-1, 1)), 15, 18)
    for n, x, y in ((1, 128, 224), (2, 172, 224), (3, 24, 182), (4, 566, 190), (5, 450, 206), (6, 566, 104)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def gearbox():
    A = Anim('gearbox', 600, 300, 15); T = A.dur; W = [(0, 5), (5, 10), (10, 15)]; YI, YO = 78, 186
    r_in, r_out = [(T, .5)], [(5, .5 * 30 / 78), (10, .5 * 62 / 46), (T, -.5 * 26 / 58)]       # turns per second
    bars = lambda R, rt: rates([(t, 2 * math.pi * R * v / 9) for t, v in rt])
    A.add(f'<rect x="54" y="5" width="282" height="269" rx="12" fill="#eceef7" stroke="{DARK}" stroke-width="5"/>')
    def bar(x0, x1, y, R, rt, col, way=-1): A.add(f'<rect x="{x0}" y="{y - R}" width="{x1 - x0}" height="{2 * R}" rx="3" fill="{col}" stroke="{DARK}" stroke-width="2.500"/>'); n, tm = bars(R, rt); stripes(A, f'M{(x0 + x1) / 2} {y - R + 2}V{y + R - 2}', x1 - x0 - 4, 9, n, tm, '#fff', '.55', 2.5, way)
    bar(12, 324, YI, 8, r_in, '#7b858e'); bar(70, 396, YO, 8, r_out, '#7b858e', 1)
    def gear(x, y, R, w, rt, i, way):                                                  # coloured while it is the pair at work
        bar(x - w / 2, x + w / 2, y, R, rt, '#aeb6bd', way); lit(A, f'<rect x="{x - w / 2}" y="{y - R}" width="{w}" height="{2 * R}" rx="3" fill="{MAIN}" fill-opacity=".62" stroke="{MAIN}" stroke-width="3"/>', *W[i], '1' if i == 0 else '0', 0)
    # a pair that is not at work turns freely on the lower shaft, at its own speed
    gear(110, YI, 30, 34, r_in, 0, -1); gear(110, YO, 78, 34, [(T, .5 * 30 / 78)], 0, 1)
    gear(195, YI, 62, 34, r_in, 1, -1); gear(195, YO, 46, 34, [(T, .5 * 62 / 46)], 1, 1)
    gear(280, YI, 26, 34, r_in, 2, -1); gear(280, YO - 58 - 12, 12, 34, [(T, .5 * 26 / 12)], 2, 1); gear(280, YO, 58, 34, [(T, .5 * 26 / 58)], 2, -1)
    # wheel on the road
    WX, WY, WR = 478, 186, 56; tot = sum(v * (b - a) for (a, b), (_, v) in zip(W, r_out)); k = round(tot * 5) / (tot * 5); turn = lambda t: 360 * k * sum(v * max(0, min(t, b) - a) for (a, b), (_, v) in zip(W, r_out))
    A.add(f'<rect x="382" y="{WY + WR}" width="206" height="40" fill="{ASPHALT}"/>'); L = 26; per = 2 * math.pi * WR / L; m = round(tot * per)
    A.move(f'<path d="M384 {WY + WR + 20}H586" stroke="{AMBER}" stroke-width="5" stroke-dasharray="15 11"/>', lambda t: {'stroke-dashoffset': f(L * m * turn(t) / turn(T))}, {'stroke-dashoffset': '0'}, [0, 5, 10, T])
    A.move(f'<circle r="{WR}" fill="#23282e"/><circle r="{WR - 17}" fill="#dfe3e6"/>' + ''.join(f'<path d="M0 -8V{-WR + 19}" transform="rotate({q * 72})" stroke="#7b858e" stroke-width="10"/><path d="M0 {-WR + 2}V{-WR + 11}" transform="rotate({q * 72})" stroke="#8b949c" stroke-width="6"/>' for q in range(5)) + f'<circle r="11" fill="{MAIN}"/>', lambda t: {'transform': at(WX, WY, .01 + turn(t))}, {'transform': at(WX, WY)}, [0, 5, 10, T])
    ar = lambda x0, x1, c: f'<path d="M{x0} 118H{x1}" stroke="{c}" stroke-width="10"/><path d="M{x1} 104L{x1 + (22 if x1 > x0 else -22)} 118L{x1} 132Z" fill="{c}"/>'
    # gear lever
    A.add(f'<rect x="404" y="14" width="148" height="78" rx="10" fill="#fff" stroke="{MAIN}" stroke-width="4"/><path d="M432 36V70M478 36V70M524 36V70M432 53H524" fill="none" stroke="#aeb6bd" stroke-width="8" stroke-linecap="round"/>' + ''.join(word(x, y, q, 14) for x, y, q in ((415, 39, 1), (415, 77, 2), (461, 39, 3), (461, 77, 4), (507, 39, 5), (505, 77, 'R'))))
    P = [(0, 432, 36), (4.9, 432, 36), (5, 432, 53), (5.2, 478, 53), (5.35, 478, 70), (9.9, 478, 70), (10, 478, 53), (10.2, 524, 53), (10.35, 524, 70), (14.6, 524, 70), (14.7, 524, 53), (14.9, 432, 53), (T, 432, 36)]
    A.move(f'<circle r="8.500" fill="{RED}" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(along([(a, b) for a, b, _ in P], t), along([(a, c) for a, _, c in P], t))}, {'transform': at(432, 36)}, [a for a, *_ in P])
    for i, inner in enumerate((ar(452, 486, GO), ar(418, 522, GO), ar(504, 452, AMBER))): show(A, inner, W[i][0] + (.3 if i else 0), W[i][1], '1' if i == 0 else '0')
    for n, x in ((1, 110), (2, 195), (3, 280)): num(A, n, x, 280, *W[n - 1])
    A.steps(W); A.save()

def automatic():
    A = Anim('automatic', 600, 290, 17.5); T = A.dur; W = [(3.5 * i, 3.5 * i + 3.5) for i in range(5)]; K = .5
    A.add(f'<rect x="14" y="10" width="112" height="270" rx="16" fill="#eceef7" stroke="{MAIN}" stroke-width="5"/><path d="M44 44V246" stroke="#aeb6bd" stroke-width="14" stroke-linecap="round"/>')
    ys = [44 + 50.5 * i for i in range(5)]
    for i, q in enumerate('PRNDL'): A.add(word(94, ys[i] + 9, q, 26, '#8b90b5')); lit(A, f'<rect x="74" y="{ys[i] - 20}" width="40" height="40" rx="8" fill="{MAIN}"/>' + word(94, ys[i] + 9, q, 26, '#fff'), *W[i], '1' if i == 3 else '0', 0)
    kn = lambda t: 44 + 50.5 * (sum(ramp(t, 3.5 * i, 3.5 * i + .35) for i in range(1, 5)) - 4 * ramp(t, T - .35, T - .02))
    A.move(f'<rect x="-19" y="-12" width="38" height="24" rx="9" fill="{DARK}"/><path d="M-9 0H9" stroke="#fff" stroke-width="3"/>', lambda t: {'transform': at(44, kn(t))}, {'transform': at(44, ys[3])}, [0] + [3.5 * i + .07 * j for i in range(1, 5) for j in range(6)] + [T - .35 + .066 * j for j in range(6)])
    A.add('<clipPath id="automatic-c"><rect x="142" y="10" width="446" height="270" rx="12"/></clipPath><g clip-path="url(#automatic-c)"><rect x="142" y="10" width="446" height="270" fill="#e6f1f8"/>')
    X = lambda t: 380 - 110 * ramp(t, 3.9, 6.6) if t < 10.8 else 270 + 480 * ((t - 10.8) / 2.7) ** 1.7; roll = lambda x: (x - 380) / (28 * K) * 57.3
    def car_at(x, y, a, still, tm):
        k = len(A.body); A.add(side_car(BLUE))
        for wx in (-100, 108): A.move(WHEEL, lambda t, wx=wx: {'transform': at(wx, -28, .01 + roll(x(t)))}, {'transform': at(wx, -28)}, tm)
        b = ''.join(A.body[k:]); del A.body[k:]; A.move(b, lambda t: {'transform': at(x(t), y(t), .01 + a, K)}, {'transform': still}, tm)
    A.add('<g>'); k = len(A.body); A.add(f'<rect x="142" y="222" width="446" height="60" fill="{ASPHALT}"/><path d="M142 250H588" stroke="{AMBER}" stroke-width="5" stroke-dasharray="26 18"/>' + ''.join(f'<path d="M{x} 222V204" stroke="#7a5b3c" stroke-width="6"/>{tree(x, 186, 20)}' for x in (180, 316, 452, 570)))
    tm = [0] + [3.9 + .18 * i for i in range(16)] + [10.8 + .135 * i for i in range(21)]
    car_at(X, lambda t: 226, 0, at(330, 226, 0, K), tm)
    big = lambda x0, x1, c: f'<path d="M{x0} 70H{x1}" stroke="{c}" stroke-width="13"/><path d="M{x1} 50L{x1 + (30 if x1 > x0 else -30)} 70L{x1} 90Z" fill="{c}"/>'
    show(A, lock(380, 76, 1.9), .1, 3.4); show(A, big(420, 340, AMBER), 3.8, 6.9); show(A, f'<circle cx="270" cy="72" r="28" fill="#fff" stroke="{DARK}" stroke-width="6"/>' + word(270, 83, 0, 32), 7.2, 10.4); show(A, big(260, 440, GO), 10.7, 13.9, '1')
    b = ''.join(A.body[k:]); del A.body[k:]; A.move(b, lambda t: {'opacity': f(1 - ramp(t, 13.8, 14.1) + ramp(t, T - .3, T - .02))}, {'opacity': '1'}, [0, 13.8, 14.1, T - .3, T - .02]); A.add('</g>')
    # L: slow and strong up a steep hill
    k = len(A.body); sl = 20; tn = math.tan(math.radians(sl)); gy = lambda x: 268 - (x - 190) * tn
    A.add(f'<rect x="142" y="10" width="446" height="270" fill="#e6f1f8"/><path d="M142 282V{gy(142):.1f}L588 {gy(588):.1f}V282Z" fill="{GRASS}"/><path d="M142 {gy(142) + 9:.1f}L588 {gy(588) + 9:.1f}" stroke="{ASPHALT}" stroke-width="20"/>')
    HX = lambda t: 270 + 150 * max(0, t - 14) / 3.5; car_at(HX, lambda t: gy(HX(t)) + 1, -sl, at(330, gy(330), -sl, K), [0, 14, T]); A.add(f'<g transform="translate(300 78) rotate({-sl})"><path d="M-46 0H20" stroke="{GO}" stroke-width="20"/><path d="M18 -26L56 0L18 26Z" fill="{GO}"/></g>')
    b = ''.join(A.body[k:]); del A.body[k:]; A.move(b, lambda t: {'opacity': f(ramp(t, 13.8, 14.1) * (1 - ramp(t, T - .3, T - .02)))}, {'opacity': '0'}, [0, 13.8, 14.1, T - .3, T - .02]); A.add('</g>')
    A.steps(W); A.save()

def transfer_case():
    A = Anim('transfer-case', 620, 270, 13.5); T = A.dur; W = [(0, 4.5), (4.5, 9), (9, 13.5)]; Y, FY = 116, 172; FX, RX = 104, 510
    A.move('<rect x="4" y="4" width="612" height="262" rx="12"/>', lambda t: {'fill': blend(blend('#dde1e5', '#f1dfae', ramp(t, 4.4, 4.8)), '#c4a27c', ramp(t, 8.9, 9.3)) if t < T - .3 else blend('#c4a27c', '#dde1e5', ramp(t, T - .3, T - .02))}, {'fill': '#dde1e5'}, [0, 4.4, 4.6, 4.8, 8.9, 9.1, 9.3, T - .3, T - .15, T - .02])
    n, tm = rates([(9, 5), (T, 1.6)]); fr, ft = rates([(4.5, .001), (9, 7), (T, 2.2)]); rr, rt = rates([(9, 7), (T, 2.2)]); four = lambda t: on(t, 4.5, T, T)
    A.add(f'<path d="M22 136Q22 46 74 44H560Q606 44 608 136Q606 228 560 228H74Q22 226 22 136Z" fill="#fff" fill-opacity=".72" stroke="#8b90b5" stroke-width="4"/>')
    for x, w in ((FX, 30), (RX, 34)):
        for y in (38, 234): tyre(A, x, y, 76, w, 'x', n, tm)
    for x, q, tt, dy in ((FX, fr, ft, FY), (RX, rr, rt, Y)):
        A.add(f'<rect x="{x - 7}" y="55" width="14" height="162" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, f'M{x - 5.500} 136H{x + 5.500}', 159, 8, q, tt)
    rod_h(A, 342, 482, Y, 15, rr, rt); rod_h(A, 122, 300, FY, 13, fr, ft); A.add(f'<rect x="222" y="{Y - 6}" width="12" height="12" fill="{DARK}"/>')
    A.add(f'<rect x="136" y="66" width="88" height="86" rx="8" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>' + ''.join(f'<circle cx="{157 + 23 * i}" cy="109" r="9" fill="#fff" stroke="{DARK}" stroke-width="3"/>' for i in range(3)))
    for i in range(3): A.move(f'<circle cx="{157 + 23 * i}" cy="109" r="7.500" fill="#ff8a2a"/>', lambda t, i=i: {'opacity': f(max(0, math.cos(2 * math.pi * (t / 1.125 - i / 3))) ** 3)}, {'opacity': '1' if i == 1 else '0'}, [1.125 * k / 8 for k in range(97)])
    A.add(f'<path d="M232 80H284V152H232Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>'); A.add(f'<rect x="284" y="84" width="58" height="108" rx="8" fill="{MAIN}" stroke="{DARK}" stroke-width="5"/>')
    for x, y in ((FX, FY), (RX, Y)): A.add(f'<circle cx="{x}" cy="{y}" r="24" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><circle cx="{x}" cy="{y}" r="9" fill="{MAIN}"/>')
    for i, q in enumerate(('2H', '4H', '4L')): show(A, word(313, 124, q, 25, '#fff'), W[i][0] + (.1 if i else -.5), W[i][1] + (.5 if i == 2 else 0), '1' if i == 1 else '0')
    # where the power goes
    back = [f'M342 {Y}H{RX - 24}', f'M{RX} {Y - 22}V58', f'M{RX} {Y + 22}V214']; fore = [f'M284 {FY}H{FX + 24}', f'M{FX} {FY - 22}V58', f'M{FX} {FY + 22}V214']; run = lambda t: along(tm, t)
    for d in back: A.add(f'<path d="{d}" fill="none" stroke="#49b96f" stroke-width="7"/>'); dots(A, d, '#fff', 14, 40, lambda t: 1, [0, 9, T], 4, prog=run)
    for d in fore: A.move(f'<path d="{d}" fill="none" stroke="#49b96f" stroke-width="7"/>', lambda t: {'opacity': f(four(t))}, {'opacity': '1'}, [0, 4.5, 4.7]); dots(A, d, '#fff', 14, 40, four, [0, 4.5, 4.7, 9, T], 4, prog=run)
    ring = lambda x, w: ''.join(f'<rect x="{x - 42}" y="{y - w / 2 - 4}" width="84" height="{w + 8}" rx="10" fill="none" stroke="{GO}" stroke-width="6"/>' for y in (38, 234))
    A.add(ring(RX, 34)); A.move(ring(FX, 30), lambda t: {'opacity': f(four(t))}, {'opacity': '1'}, [0, 4.5, 4.7])
    for n_, x in ((1, 356), (2, 392), (3, 428)): num(A, n_, x, 200, *W[n_ - 1])
    A.steps(W); A.save()

def shaft_joints():
    A = Anim('shaft-joints', 600, 290, 10); T, P = A.dur, 2.5; W = [(0, 5), (5, 10)]; X0, Y0, L = 150, 112, 300; ts = [P * i / 16 for i in range(65)]
    q = lambda t: 2 * math.pi * t / P; gy = lambda t: 236 - 24 * math.sin(q(t)); wy = lambda t: gy(t) - 58; wx = lambda t: 470 - 15 * math.cos(q(t) + 1.2)
    A.add('<clipPath id="shaft-joints-c"><rect width="600" height="290" rx="10"/></clipPath><g clip-path="url(#shaft-joints-c)">')
    pts = 'M' + 'L'.join(f'{x} {f(236 - 24 * math.sin(2 * math.pi * (x - 470) / L))}' for x in range(-20, 960, 10)); A.move(f'<path d="{pts}V320H-20Z" fill="{ASPHALT}"/>', lambda t: {'transform': at(-L * (t / P % 1) if t < T else -L, 0)}, {'transform': at(0, 0)}, [z for i in range(4) for z in (P * i, P * (i + 1) - .001)])
    # wheel and differential ride over the bumps
    A.move(f'<circle r="58" fill="#23282e"/><circle r="38" fill="#dfe3e6"/>' + ''.join(f'<path d="M0 -10V-36" transform="rotate({k * 72})" stroke="#aeb6bd" stroke-width="10"/>' for k in range(5)), lambda t: {'transform': at(wx(t), wy(t), .01 + 360 * 8 * t / T)}, {'transform': at(470, 178)}, ts)
    A.move(f'<path d="M-52 -16H-26L-14 -26H18V26H-14L-26 16H-52Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/>', lambda t: {'transform': at(wx(t), wy(t))}, {'transform': at(470, 178)}, ts)
    A.add(f'<path d="M20 60H112L132 84V140L112 164H20Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/>'); A.add(f'<rect x="132" y="{Y0 - 9}" width="16" height="18" fill="{DARK}"/>')
    for x, y, r, sg in ((50, 92, 15, 1), (50, 130, 17, -1), (92, 98, 18, -1), (92, 135, 14, 1)): A.move(''.join(f'<rect x="-3" y="{-r - 3}" width="6" height="7" transform="rotate({k * 45})"/>' for k in range(8)) + f'<circle r="{r}"/><circle r="4" fill="#fff"/>', lambda t, x=x, y=y, sg=sg: {'transform': at(x, y, .01 + sg * 360 * 3 * t / T)}, {'transform': at(x, y)}, [0, T]); A.body[-1] = f'<g fill="{MAIN}">{A.body[-1]}</g>'
    ex, ey = (lambda t: wx(t) - 66), wy; an = lambda t: math.degrees(math.atan2(ey(t) - Y0, ex(t) - X0 - 12))
    k = len(A.body); A.add(f'<rect x="-176" y="-8" width="170" height="16" fill="#8b949c" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, 'M-92 -6.500V6.500', 167, 6, 50, [(0, 0), (T, 1)]); b = ''.join(A.body[k:]); del A.body[k:]; A.move(b, lambda t: {'transform': at(ex(t), ey(t), an(t))}, {'transform': at(404, 178, 15.3)}, ts)
    k = len(A.body); A.add(f'<rect x="4" y="-14" width="142" height="28" fill="#7b858e" stroke="{DARK}" stroke-width="3"/>'); stripes(A, 'M75 -12V12', 138, 8, 60, [(0, 0), (T, 1)]); A.move(f'<rect x="112" y="-18" width="40" height="36" rx="4" stroke="{DARK}" stroke-width="3"/>', lambda t: {'fill': blend('#aeb6bd', AMBER, on(t, *W[1], T))}, {'fill': '#aeb6bd'}, [0, 5, 5.2, 9.8]); b = ''.join(A.body[k:]); del A.body[k:]; A.move(b, lambda t: {'transform': at(X0 + 12, Y0, an(t))}, {'transform': at(162, Y0, 15.3)}, ts)
    joint = f'<circle r="17" stroke="{DARK}" stroke-width="4"/><path d="M-9 -9L9 9M9 -9L-9 9" stroke="{DARK}" stroke-width="6" stroke-linecap="round"/><circle r="4" fill="#fff"/>'
    for x, y, st in ((lambda t: X0 + 8, lambda t: Y0, at(158, Y0)), (ex, ey, at(404, 178))):
        g = A.el(joint, lambda t: {'fill': blend('#aeb6bd', AMBER, on(t, *W[0], T))}, {'fill': '#aeb6bd'}, [0, 4.8, 5, T - .2, T]); A.move(g, lambda t, x=x, y=y: {'transform': at(x(t), y(t), an(t))}, {'transform': st}, ts)
    # how much the slip joint slides
    A.move(f'<path d="M-24 0H24" stroke="{MAIN}" stroke-width="7"/><path d="M-22 -12L-40 0L-22 12ZM22 -12L40 0L22 12Z" fill="{MAIN}"/>', lambda t: {'transform': at((X0 + ex(t)) / 2 + 36, (Y0 + ey(t)) / 2 - 38, an(t)), 'opacity': f(on(t, *W[1], T))}, {'transform': at(320, 100, 15), 'opacity': '0'}, sorted(ts + [4.99, 5.2, 9.8]))
    A.add('</g>'); num(A, 1, 158, 66, *W[0]); num(A, 2, 300, 62, *W[1]); A.steps(W); A.save()

def diff_lock():
    A = Anim('diff-lock', 600, 270, 12); T = A.dur; W = [(0, 5), (5, 12)]; Y = 142; MUD, WET = '#8a6440', '#6d4c2e'; G = 6.4
    A.add(f'<clipPath id="diff-lock-c"><rect width="216" height="270" rx="10"/></clipPath><g clip-path="url(#diff-lock-c)"><rect width="216" height="270" fill="{GRASS}"/><path d="M108 0V270" stroke="#c9ab7f" stroke-width="112"/>{tree(22, 60, 15)}{tree(196, 100, 14)}{tree(18, 210, 13)}<path d="M112 176Q120 156 140 160T168 180Q176 206 160 220T126 222Q108 204 112 176Z" fill="{MUD}"/><path d="M124 180Q132 170 144 174T158 192Q158 208 144 210T124 200Z" fill="{WET}"/>')
    ty = lambda t: 152 + (1.2 * math.sin(16 * t) if t < G else 0) - 330 * (max(0, t - G) / (T - G)) ** 1.6
    A.move(f'<g transform="rotate(-90) scale(1.25)"><rect x="-36" y="-24" width="17" height="8" rx="2" fill="#23282e"/><rect x="-36" y="16" width="17" height="8" rx="2" fill="#23282e"/><rect x="24" y="-21" width="13" height="7" rx="2" fill="#23282e"/><rect x="24" y="14" width="13" height="7" rx="2" fill="#23282e"/>{TRUCK}</g>', lambda t: {'transform': at(108, ty(t))}, {'transform': at(108, 152)}, [.1 * i for i in range(65)] + [G + .28 * i for i in range(21)])
    for i in range(4): A.move(f'<circle r="5" fill="{MUD}"/>', lambda t, i=i: {'transform': at(140 + (i - 1.5) * 9 * ((t / .6 + i / 4) % 1), 196 + 44 * ((t / .6 + i / 4) % 1)), 'opacity': f((1 - (t / .6 + i / 4) % 1) * (1 - ramp(t, 5, 5.4)))}, {'transform': at(140 + 8 * i, 220), 'opacity': '.8'}, [z for c in range(10) for z in (.6 * (c - i / 4) + .001, .6 * (c + 1 - i / 4) - .001) if 0 < z < 5.5] + [5.5])
    A.add('</g>'); cx = 408; nl, L = rates([(G, 0), (T, 5)]); nr, R = rates([(5, 11), (G, 0), (T, 5)]); ni, I = rates([(5, 10), (G, 0), (T, 10)])
    # mud under the right wheel
    A.add(f'<path d="M496 150Q492 92 530 88T578 140Q592 206 548 214T496 150Z" fill="{MUD}"/><path d="M508 120Q530 100 556 118T566 180Q548 200 520 192T508 120Z" fill="{WET}"/>')
    A.add(f'<rect x="{cx - 9}" y="8" width="18" height="86" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/>'); stripes(A, f'M{cx - 7.500} 51H{cx + 7.500}', 83, 8, ni, I)
    for x0, x1, tm, n in ((300, cx - 38, L, nl), (cx + 38, 516, R, nr)): rod_h(A, x0, x1, Y, 16, n, tm)
    for x, tm, n in ((284, L, nl), (532, R, nr)): tyre(A, x, Y, 40, 108, 'y', n, tm)
    A.add(f'<path d="M{cx - 26} 88H{cx + 26}L{cx + 46} 114V170L{cx + 26} 196H{cx - 26}L{cx - 46} 170V114Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><path d="M{cx - 12} 94H{cx + 12}L{cx + 7} 112H{cx - 7}Z" fill="{MAIN}"/><rect x="{cx - 30}" y="114" width="60" height="9" fill="{DARK}"/>')
    for sg in (-1, 1): A.add(f'<path d="M{cx + 34 * sg} {Y - 9}L{cx + 12 * sg} {Y - 17}V{Y + 21}L{cx + 34 * sg} {Y + 13}Z" fill="{MAIN}" transform="translate(0 3)"/>')
    # the lock: a sleeve that joins the two sides
    lk = lambda t: ramp(t, 5.3, 6) - ramp(t, T - .3, T - .02); lt = [0, 5.3, 5.45, 5.65, 5.85, 6, T - .3, T - .15, T - .02]
    A.move(f'<rect x="-34" y="-11" width="68" height="22" rx="4" stroke="{DARK}" stroke-width="3"/><path d="M-20 -8V8M-7 -8V8M7 -8V8M20 -8V8" stroke="{DARK}" stroke-width="2.500"/>', lambda t: {'transform': at(cx, 224 - 78 * lk(t)), 'fill': blend('#dfe3e6', AMBER, lk(t))}, {'transform': at(cx, 146), 'fill': AMBER}, lt)
    A.move(lock(0, 0, 1.1), lambda t: {'transform': at(cx + 58, 224), 'opacity': f(lk(t))}, {'transform': at(cx + 58, 224), 'opacity': '1'}, lt)
    arrow = lambda x, h, col: f'<path d="M{x} {Y + h / 2}V{Y - h / 2 + 16}" stroke="{col}" stroke-width="10"/><path d="M{x - 14} {Y - h / 2 + 18}L{x} {Y - h / 2 - 4}L{x + 14} {Y - h / 2 + 18}Z" fill="{col}"/>'
    show(A, arrow(580, 132, AMBER) + f'<g transform="translate(243 {Y})">{badge(0)}</g>', -.5, 5); show(A, arrow(243, 92, GO) + arrow(580, 92, GO), G, T, '1')
    num(A, 1, 532, 66, *W[0]); num(A, 2, cx - 62, 224, *W[1]); A.steps(W); A.save()

def engine_brake():
    A = Anim('engine-brake', 600, 300, 15); T = A.dur; W = [(0, 4), (4, 9.5), (9.5, 15)]; X0, X1, TOP = 76, 176, 74
    slow = lambda t: ramp(t, 4.6, 8.2) * (1 - ramp(t, 9, 9.8)) + ramp(t, 10.3, 13.8) * (1 - ramp(t, T - .6, T - .02)); N = 300; dt = T / N; acc = [0]
    for i in range(N): acc.append(acc[-1] + dt * (1.6 - 1.05 * slow((i + .5) * dt)))
    tot = acc[-1]; c = round(tot) / tot; ph = lambda t: c * acc[min(N, round(t / dt))]; ts = [dt * i * 2 for i in range(N // 2 + 1)]; py = lambda t: 118 + 32 * (1 - math.cos(2 * math.pi * ph(t)))
    hold = lambda t: ramp(t, 4.3, 4.8) - ramp(t, 9, 9.5); ht = [0, 4.3, 4.4, 4.55, 4.7, 4.8, 9, 9.15, 9.3, 9.5]; cut = lambda t: ramp(t, 9.8, 10) - ramp(t, T - .5, T - .3)
    A.add(f'<rect x="54" y="52" width="144" height="236" rx="8" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>'); pipe(A, 'M176 96H352', 30, DARK)
    A.add(f'<rect x="{X0}" y="{TOP}" width="{X1 - X0}" height="210" fill="#fff"/>')
    tint(A, f'<rect x="{X0}" y="{TOP}" width="{X1 - X0}" height="110"/>', lambda t: blend(blend('#e2c3b1', '#8f979e', hold(t)), '#d6ecfa', cut(t)), '#e2c3b1', sorted(ht + [9.8, 10, T - .5, T - .3]))
    dots(A, 'M150 96H262', SMOKE, 16, 40, lambda t: 1 - cut(t) if t < 4.3 or t > 9 else 1, [0, 9.8, 10, T - .5, T - .3], 9, prog=lambda t: ph(t if t < 4.8 else (4.8 if t < 9 else t - 4.2)) / ph(T - 4.2)); dots(A, 'M286 96H350', SMOKE, 16, 40, lambda t: (1 - hold(t)) * (1 - cut(t)), sorted(ht + [9.8, 10, T - .5, T - .3]), 9, '0')
    A.move('<rect x="180" y="82" width="86" height="28" fill="#7d858c"/>', lambda t: {'opacity': f(.75 * hold(t))}, {'opacity': '.75'}, ht)
    A.move(f'<path d="M0 -15V15" stroke="{MAIN}" stroke-width="8"/><circle r="6" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(274, 96, 82 - 82 * hold(t) + .01)}, {'transform': at(274, 96)}, ht)
    # injector and its spray, once a turn
    A.add(f'<path d="M126 22V40" stroke="{DARK}" stroke-width="10"/><path d="M114 36H138V60L130 78H122L114 60Z" fill="{MAIN}" stroke="{DARK}" stroke-width="3"/><path d="M126 0V24" stroke="{FUEL}" stroke-width="8"/>')
    A.move(f'<path d="M126 80L104 104M126 80L117 108M126 80L135 108M126 80L148 104" stroke="{FUEL}" stroke-width="5" stroke-dasharray="6 5" stroke-linecap="round"/>', lambda t: {'opacity': f(max(0, math.cos(2 * math.pi * ph(t))) ** 2 * (1 - cut(t)) * (1 - hold(t)))}, {'opacity': '0'}, ts)
    show(A, f'<g transform="translate(160 32)">{badge(0)}</g>', 10, T - .3)
    A.move(f'<rect x="{X0 + 2}" y="0" width="{X1 - X0 - 4}" height="54" rx="4" fill="#7b858e"/><path d="M{X0 + 2} 10H{X1 - 2}M{X0 + 2} 20H{X1 - 2}" stroke="#e4e8eb" stroke-width="4"/><path d="M126 34V110" stroke="#5d666e" stroke-width="15"/><circle cx="126" cy="34" r="8" fill="#fff" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': at(0, py(t))}, {'transform': at(0, 140)}, ts); A.add(f'<path d="M50 288H202" stroke="{DARK}" stroke-width="7"/>')
    # speed gauge
    gx, gy = 484, 82; pt = lambda a, r: f'{f(gx + r * math.sin(math.radians(a)))} {f(gy - r * math.cos(math.radians(a)))}'
    A.add(f'<circle cx="{gx}" cy="{gy}" r="64" fill="#fff" stroke="{DARK}" stroke-width="6"/>' + ''.join(f'<path d="M{pt(a, 55)}L{pt(a, 45)}" stroke="{DARK}" stroke-width="4"/>' for a in range(-120, 121, 30)) + word(gx, gy + 46, 'km/h', 14))
    A.move(f'<path d="M0 10V-42" stroke="{RED}" stroke-width="6" stroke-linecap="round"/><circle r="8" fill="{DARK}"/>', lambda t: {'transform': at(gx, gy, 72.01 - 110 * slow(t))}, {'transform': at(gx, gy, -30)}, [0, 4.6] + [4.6 + .45 * i for i in range(1, 9)] + [9, 9.2, 9.4, 9.6, 9.8, 10.3] + [10.3 + .44 * i for i in range(1, 9)] + [T - .6, T - .4, T - .2, T - .02])
    # lorry going downhill; the road slides past at its speed
    A.add('<clipPath id="engine-brake-c"><rect x="222" y="160" width="368" height="130" rx="10"/></clipPath><g clip-path="url(#engine-brake-c)"><rect x="222" y="160" width="368" height="130" fill="#e6f1f8"/><g transform="translate(406 252) rotate(9)">')
    A.add(f'<rect x="-230" y="0" width="460" height="80" fill="{ASPHALT}"/>'); K = round(c * tot * 6.5); A.move(f'<path d="M-230 17H230" stroke="{AMBER}" stroke-width="5" stroke-dasharray="20 15"/>', lambda t: {'stroke-dashoffset': f(35 * K * ph(t) / ph(T))}, {'stroke-dashoffset': '0'}, ts)
    A.add(f'<rect x="-92" y="-70" width="118" height="56" rx="4" fill="#dfe3e6" stroke="#b9c0c6" stroke-width="3"/><path d="M-62 -68V-16M-32 -68V-16M-2 -68V-16" stroke="#b9c0c6" stroke-width="3"/><path d="M32 -14V-62H62L82 -36V-14Z" fill="{MAIN}"/><path d="M42 -54H59L72 -36H42Z" fill="#dcebf3"/><rect x="-94" y="-18" width="176" height="8" fill="{DARK}"/>')
    for x in (-68, -36, 58): A.move('<circle r="14" fill="#23282e"/><circle r="7" fill="#dfe3e6"/><path d="M0 -7V7M-7 0H7" stroke="#7b858e" stroke-width="3"/>', lambda t, x=x: {'transform': at(x, -13, .01 + 360 * ph(t))}, {'transform': at(x, -13)}, ts)
    A.add('</g></g>'); num(A, 1, 34, 130, *W[0]); num(A, 2, 274, 50, *W[1]); num(A, 3, 90, 28, *W[2]); A.steps(W); A.save()

def car_systems_more():
    global MAIN; keep, MAIN = MAIN, '#4d5194'
    starting(); charging(); fuse(); battery_order(); car_lights(); gearbox(); automatic(); transfer_case(); shaft_joints(); diff_lock(); engine_brake(); MAIN = keep

# ── The last car systems loops (lessons 5.3 and 5.4) ─────────────────────────
def shoe(d, hue='#8a5a3c'): return f'<g transform="scale({d} 1)"><path d="M8 -22Q12 -30 24 -26L66 -2Q76 6 98 4L104 26H30Q12 22 8 -22Z" fill="{hue}"/><path d="M4 -24L12 -26L34 20L104 26V32H28Q14 28 4 -24Z" fill="#33251c"/></g>'
def group(A, k, fn, still, times): b = ''.join(A.body[k:]); del A.body[k:]; A.move(b, fn, still, times)

def power_steering():
    A = Anim('power-steering', 580, 330, 13); T = A.dur; W = [(0, 3), (3, 6), (6, 9.5), (9.5, 13)]; OILS = '#e9c46a'; Y, Z = 84, 164; d = Z - Y; XL, XR = 316, 536; CX = 426
    turn = lambda t: 24 * (ramp(t, 6.2, 8.6) - ramp(t, T - 1.1, T - .1)); tt = [0] + [6.2 + .2 * i for i in range(13)] + [T - 1.1 + .1 * i for i in range(11)]; sl = lambda t: -d * math.sin(math.radians(turn(t)))
    suck, press, back = 'M182 96V206', 'M206 232H276V222H492V182', 'M360 148V36H206'
    for p_ in (suck, press, back): pipe(A, p_, 10, DARK)
    A.add(f'<path d="{suck}" fill="none" stroke="{OILS}" stroke-width="10"/>'); feed(A, press, 3.3, 5.8, HIGH, 10, n=34, gap=16); feed(A, back, 9.6, 11, OILS, 10, n=34, gap=16, dot='#7a5a10')
    dots(A, suck, '#7a5a10', 16, 30, lambda t: on(t, 3, T, T), [0, 3, 3.2, T], 4.5)
    A.add(f'<rect x="146" y="22" width="72" height="80" rx="8" fill="#fff" stroke="{DARK}" stroke-width="5"/><rect x="150" y="52" width="64" height="46" rx="4" fill="{OILS}"/><rect x="164" y="10" width="36" height="13" rx="4" fill="{DARK}"/>')
    # front axle from above
    A.add(f'<path d="M{XL} {Y}H{XR}" stroke="{STEEL}" stroke-width="15"/>')
    for x in (XL, XR): A.move(f'<path d="M0 0V{d}" stroke="{DARK}" stroke-width="9" stroke-linecap="round"/><rect x="-18" y="-46" width="36" height="92" rx="9" fill="#23282e"/>' + ''.join(f'<path d="M-13 {y}L0 {y + 6}L13 {y}" fill="none" stroke="#8b949c" stroke-width="3.500"/>' for y in range(-36, 38, 14)) + f'<circle r="6.500" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t, x=x: {'transform': at(x, Y, turn(t) + .001)}, {'transform': at(x, Y, 24)}, tt)
    # steering gear: oil on the right of the piston pushes it to the left
    A.add(f'<path d="M{CX} 184V276" stroke="#7b858e" stroke-width="13"/><path d="M{CX} 184V276" stroke="#fff" stroke-opacity=".5" stroke-width="4"/>')
    A.add(f'<rect x="342" y="142" width="168" height="44" rx="8" fill="{OILS}" stroke="{DARK}" stroke-width="5"/>')
    A.move(f'<rect x="0" y="145" width="150" height="38" fill="{HIGH}"/>', lambda t: {'transform': f'translate({f(CX + sl(t) + 8)}px,0px) scale({f((507 - CX - sl(t) - 8) / 150)},1)', 'opacity': f(ramp(t, 5.7, 6.2) * (1 - ramp(t, T - 1.1, T - .4)))}, {'transform': f'translate({CX - 24.5}px,0px) scale(.7,1)', 'opacity': '1'}, tt + [5.7, 5.9, T - .4])
    A.move(f'<path d="M{XL} {Z}H{XR}" stroke="{DARK}" stroke-width="9"/><rect x="{CX - 8}" y="145" width="16" height="38" fill="{MAIN}" stroke="{DARK}" stroke-width="2.500"/>' + ''.join(f'<circle cx="{x}" cy="{Z}" r="8" fill="#fff" stroke="{DARK}" stroke-width="4"/>' for x in (XL, XR)), lambda t: {'transform': at(sl(t), d * (math.cos(math.radians(turn(t))) - 1))}, {'transform': at(-32.5, -6.9)}, tt)
    A.move(f'<circle r="34" fill="none" stroke="{DARK}" stroke-width="10"/><path d="M-32 3H32M0 3V32" stroke="{DARK}" stroke-width="9"/><circle r="10" fill="{MAIN}"/><path d="M-5 -34H5" stroke="{AMBER}" stroke-width="10"/>', lambda t: {'transform': at(CX, 284, 4 * turn(t) + .001)}, {'transform': at(CX, 284, 96)}, tt)
    # engine, belt and pump
    A.add(f'<path d="M14 118H112V300H14Z" fill="{STEEL}" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/>')
    for i in range(2): A.add(f'<rect x="{23 + 42 * i}" y="130" width="36" height="58" fill="#fff"/>'); A.move(f'<rect x="{23 + 42 * i}" y="132" width="36" height="17" fill="#7b858e"/>', lambda t, i=i: {'transform': at(0, 18 + 16 * math.cos(2 * math.pi * t / 1.3 + math.pi * i))}, {'transform': at(0, 30 * i)}, [1.3 * k / 8 for k in range(81)])
    A.move(f'<circle cx="182" cy="232" r="34" stroke="{DARK}" stroke-width="5"/>', lambda t: {'fill': blend('#e4e6f3', '#ffd9a8', on(t, *W[1], T))}, {'fill': '#e4e6f3'}, [0, 3, 3.2, 5.8, 6])
    belt = 'M66 205H182A27 27 0 0 1 182 259H66A27 27 0 0 1 66 205Z'; A.add(f'<path d="{belt}" fill="none" stroke="#23282e" stroke-width="8"/>'); A.move(f'<path d="{belt}" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="3" stroke-dasharray="7 11"/>', lambda t: {'stroke-dashoffset': f(-18 * 100 * t / T)}, {'stroke-dashoffset': '0'}, [0, T])
    for x in (66, 182): A.move(f'<circle r="23" fill="#7b858e" stroke="{DARK}" stroke-width="3"/>' + ''.join(f'<path d="M0 -8V-18" transform="rotate({k * 60})" stroke="#fff" stroke-width="4"/>' for k in range(6)) + f'<circle r="5" fill="{DARK}"/>', lambda t, x=x: {'transform': at(x, 232, .01 + 60 * 63 * t / T)}, {'transform': at(x, 232)}, [0, T])
    for n, x, y in ((1, 124, 282), (2, 240, 254), (3, 470, 250), (4, 280, 60)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def pulling():
    A = Anim('pulling', 600, 280, 17.5); T, P = A.dur, 3.5; W = [(P * i, P * i + P) for i in range(5)]
    # road from above: the wheel is held straight, but the car drifts to the right
    A.add(f'<clipPath id="pulling-c"><rect width="200" height="280" rx="10"/></clipPath><g clip-path="url(#pulling-c)"><rect width="200" height="280" fill="{GRASS}"/><rect x="24" width="152" height="280" fill="{ASPHALT}"/><path d="M32 0V280M168 0V280" stroke="#fff" stroke-width="4"/><path d="M76 300V-20" stroke="{AMBER}" stroke-width="4" stroke-dasharray="14 12"/>')
    A.add('<path d="M94 270V40" stroke="#fff" stroke-width="5" stroke-dasharray="4 10" stroke-linecap="round"/>')
    u = lambda t: min(1, (t % P) / 3); path_ = lambda t: (94 + 50 * u(t) ** 2, 300 - 270 * u(t)); hd = lambda t: math.degrees(math.atan2(-270, 100 * u(t)))
    ts = sorted({P * i + z for i in range(5) for z in [.3 * k for k in range(11)] + [P - .001]})
    A.move(car(BLUE), lambda t: {'transform': at(*path_(t), hd(t)), 'opacity': f(1 - ramp(t % P, 2.9, 3.2))}, {'transform': at(*path_(1.9), hd(1.9)), 'opacity': '1'}, sorted(ts + [P * i + z for i in range(5) for z in (2.9, 3.05, 3.2)])); A.add('</g>')
    # the car from behind; the fault is on the right
    X, G = 400, 236; lean = lambda t: 3.2 * max(on(t, W[1][0], W[1][1], T), on(t, W[3][0], W[3][1], T), on(t, W[4][0], W[4][1], T)); lt = sorted({0, *(W[i][j] + z for i in (1, 3, 4) for j, z in ((0, 0), (0, .1), (0, .2), (1, -.2), (1, -.1), (1, -.01)))})
    A.add(f'<rect x="214" y="{G}" width="380" height="36" rx="6" fill="{ASPHALT}"/>')
    tread = lambda x, n: f'<rect x="{x - 25}" y="{G - 74}" width="50" height="74" rx="9" fill="#23282e"/>' + ''.join(f'<path d="M{x - 21} {G - 66 + 11 * k}H{x + 21}" stroke="#8b949c" stroke-width="4"/>' for k in range(n))
    A.add(tread(X - 92, 6)); show(A, tread(X + 92, 6), 3.4, T + 1, '1', .1); show(A, tread(X + 92, 0) + f'<path d="M{X + 72} {G - 60}l8 14M{X + 88} {G - 40}l7 12M{X + 100} {G - 64}l7 12" stroke="#4b545c" stroke-width="3"/>', -1, 3.5, '0', .1)
    show(A, f'<rect x="{X + 60}" y="{G - 80}" width="64" height="82" fill="#fff"/><path d="M{X + 70} {G - 54}Q{X + 72} {G - 62} {X + 80} {G - 62}H{X + 104}Q{X + 112} {G - 62} {X + 114} {G - 54}L{X + 126} {G - 14}Q{X + 128} {G} {X + 116} {G}H{X + 68}Q{X + 56} {G} {X + 58} {G - 14}Z" fill="#23282e"/><path d="M{X + 70} {G - 46}H{X + 114}M{X + 67} {G - 34}H{X + 117}M{X + 64} {G - 22}H{X + 120}M{X + 61} {G - 10}H{X + 123}" stroke="#8b949c" stroke-width="4"/>', *W[1])
    A.add(f'<path d="M{X - 68} {G - 38}H{X + 68}" stroke="#7b858e" stroke-width="12"/>')
    spring = lambda x: f'<path d="M{x - 13} {G - 44}L{x + 13} {G - 53}L{x - 13} {G - 62}L{x + 13} {G - 71}L{x - 13} {G - 80}L{x + 13} {G - 89}" fill="none" stroke="#5d666e" stroke-width="5" stroke-linejoin="round"/>'
    A.add(spring(X - 46)); A.move(spring(X + 46), lambda t: {'opacity': f(1 - on(t, *W[3], T))}, {'opacity': '1'}, [0, 10.5, 10.7, 13.8, 14])
    show(A, f'<path d="M{X + 33} {G - 44}L{X + 59} {G - 51}L{X + 36} {G - 58}M{X + 60} {G - 66}L{X + 35} {G - 74}L{X + 59} {G - 82}" fill="none" stroke="{NO}" stroke-width="6" stroke-linejoin="round"/>', *W[3])
    A.move(f'<path d="M{X - 74} 96L{X - 56} 48Q{X - 52} 38 {X - 40} 38H{X + 40}Q{X + 52} 38 {X + 56} 48L{X + 74} 96Z" fill="{BLUE}"/><path d="M{X - 60} 94L{X - 46} 55Q{X - 44} 50 {X - 36} 50H{X + 36}Q{X + 44} 50 {X + 46} 55L{X + 60} 94Z" fill="#dcebf3"/><path d="M{X - 100} 110Q{X - 100} 94 {X - 82} 94H{X + 82}Q{X + 100} 94 {X + 100} 110V150H{X - 100}Z" fill="{BLUE}"/><path d="M{X - 94} 106H{X - 62}V122H{X - 94}ZM{X + 62} 106H{X + 94}V122H{X + 62}Z" fill="{NO}"/><rect x="{X - 28}" y="116" width="56" height="20" rx="3" fill="#fff"/>', lambda t: {'transform': f'translate({X}px,{G}px) rotate({f(.01 + lean(t))}deg) translate({-X}px,{-G}px)'}, {'transform': f'translate({X} {G}) rotate(.01) translate({-X} {-G})'}, lt)
    show(A, ''.join(f'<rect x="{x}" y="{y}" width="34" height="30" rx="3" fill="#c98a3a" stroke="#7a4f1d" stroke-width="3"/><path d="M{x + 17} {y}V{y + 30}" stroke="#7a4f1d" stroke-width="3"/>' for x, y in ((X + 8, 8), (X + 44, 10))), *W[4])
    # the brake on the right wheel holds more
    show(A, f'<circle cx="{X + 92}" cy="{G - 38}" r="24" fill="{HIGH}" stroke="#fff" stroke-width="3"/><circle cx="{X + 92}" cy="{G - 38}" r="9" fill="#fff"/><path d="M{X + 128} {G - 62}q8 8 0 16t0 16M{X + 140} {G - 62}q8 8 0 16t0 16" fill="none" stroke="{HIGH}" stroke-width="4"/>', *W[2])
    A.add(f'<path d="M520 60H552" stroke="{AMBER}" stroke-width="12"/><path d="M550 40L580 60L550 80Z" fill="{AMBER}"/>')
    for i in range(5): num(A, i + 1, 238, 34 + 38 * i, *W[i])
    A.steps(W); A.save()

def disc_brake():
    A = Anim('disc-brake', 580, 280, 11); T = A.dur; W = [(0, 3), (3, 6), (6, 11)]; OILB, PRESS = '#e9c46a', '#d1481f'; up = lambda t: 1 - ramp(t, T - .7, T - .1)
    n, spin = rates([(5.4, 9), (6.2, 7), (7, 4.5), (7.8, 2), (8.4, .6), (9, 0), (T, 0)]); deg = lambda t: 30 * n * along(spin, t); hot = lambda t: (ramp(t, 5.6, 6.6) - ramp(t, 9.4, 10.4)); pr = lambda t: ramp(t, 3.2, 3.8) * up(t); mv = lambda t: ramp(t, 4.6, 5.4) * up(t); cx, cy = 150, 142
    # disc from the side
    A.add(f'<circle cx="{cx}" cy="{cy}" r="128" fill="#23282e"/><circle cx="{cx}" cy="{cy}" r="104" fill="#eef1f3"/>')
    A.move('<circle r="88" fill="#aeb6bd" stroke="#7b858e" stroke-width="4"/>' + ''.join(f'<circle cx="{66 * math.cos(math.radians(30 * k)):.1f}" cy="{66 * math.sin(math.radians(30 * k)):.1f}" r="4.500" fill="#5d666e"/><circle cx="{50 * math.cos(math.radians(30 * k + 15)):.1f}" cy="{50 * math.sin(math.radians(30 * k + 15)):.1f}" r="4" fill="#5d666e"/>' for k in range(12)) + f'<circle r="34" fill="#7b858e"/>' + ''.join(f'<circle cy="-21" r="5" fill="#fff" transform="rotate({k * 60})"/>' for k in range(6)) + f'<circle r="9" fill="{DARK}"/><path d="M0 -86V-74" stroke="{AMBER}" stroke-width="9"/>', lambda t: {'transform': at(cx, cy, .01 + deg(t) * (360 * round(n / 12) / (30 * n)))}, {'transform': at(cx, cy, 20)}, [t for t, _ in spin])
    cal = f'M{cx + 40} {cy - 104}Q{cx + 108} {cy - 70} {cx + 110} {cy}L{cx + 60} {cy}Q{cx + 58} {cy - 40} {cx + 22} {cy - 62}Z'
    A.move(f'<path d="{cal}" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/>', lambda t: {'fill': blend(MAIN, HIGH, .8 * hot(t))}, {'fill': MAIN}, [0, 5.6, 6.1, 6.6, 9.4, 9.9, 10.4])
    # the same, cut through and seen from the edge
    X, TOP = 430, 40; A.add(f'<rect x="{X - 8}" y="60" width="16" height="190" fill="#aeb6bd" stroke="{DARK}" stroke-width="3"/>'); stripes(A, f'M{X} 63V247', 11, 14, n, spin, '#5d666e', '.8', 3)
    A.add(f'<rect x="{X - 40}" y="226" width="80" height="14" fill="#7b858e" stroke="{DARK}" stroke-width="3"/>')
    line_ = f'M{X} 6V26H{X - 92}V104H{X - 82}M{X} 26H{X + 92}V104H{X + 82}'; A.add(f'<path d="M{X - 96} 44H{X + 96}V164H{X + 26}V72H{X - 26}V164H{X - 96}Z" fill="{MAIN}" stroke="{DARK}" stroke-width="5" stroke-linejoin="round"/>')
    pt = [0, 3.2, 3.4, 3.6, 3.8, T - .7, T - .5, T - .3, T - .1]; mt = [0, 4.6, 4.8, 5, 5.2, 5.4, T - .7, T - .5, T - .3, T - .1]
    A.add(f'<path d="{line_}" fill="none" stroke="{DARK}" stroke-width="14" stroke-linejoin="round"/>')
    A.move(f'<path d="{line_}" fill="none" stroke-width="8" stroke-linejoin="round"/>', lambda t: {'stroke': blend(OILB, PRESS, pr(t))}, {'stroke': PRESS}, pt)
    dots(A, f'M{X} 6V26H{X - 92}V104H{X - 72}', '#fff', 14, 24, lambda t: ramp(t, 3.4, 3.7) * (1 - ramp(t, 5.4, 5.7)), [0, 3.4, 3.7, 5.4, 5.7], 4, '0'); dots(A, f'M{X} 6V26H{X + 92}V104H{X + 72}', '#fff', 14, 24, lambda t: ramp(t, 3.4, 3.7) * (1 - ramp(t, 5.4, 5.7)), [0, 3.4, 3.7, 5.4, 5.7], 4, '0')
    for sg in (-1, 1):
        A.move(f'<rect x="{X - 82 if sg < 0 else X + 40}" y="86" width="42" height="56" stroke="{DARK}" stroke-width="2"/>', lambda t: {'fill': blend(OILB, PRESS, pr(t))}, {'fill': PRESS}, pt); A.add(f'<rect x="{X - 40 if sg < 0 else X + 26}" y="86" width="14" height="56" fill="#fff"/>')
        A.move(f'<rect x="{-30 if sg < 0 else 0}" y="88" width="30" height="52" fill="#7b858e" stroke="{DARK}" stroke-width="2.500"/><rect x="{0 if sg < 0 else -6}" y="78" width="6" height="72" fill="{DARK}"/><rect x="{6 if sg < 0 else -16}" y="78" width="10" height="72" fill="#e08a3c"/>', lambda t, sg=sg: {'transform': at(X + sg * (34 - 9.5 * mv(t)), 0)}, {'transform': at(X + sg * 24.5, 0)}, mt)
    show(A, ''.join(f'<path d="M{X + sg * 142} 114H{X + sg * 122}" stroke="{GO}" stroke-width="9"/><path d="M{X + sg * 124} 102L{X + sg * 104} 114L{X + sg * 124} 126Z" fill="{GO}"/>' for sg in (-1, 1)), 5.4, T - .2, '1'); tick(A, 1, cx, cy, 9.1, T - .2)
    for n_, x, y in ((1, 34, 250), (2, X + 40, 22), (3, X + 56, 196)): num(A, n_, x, y, *W[n_ - 1])
    A.steps(W); A.save()

def brake_air():
    A = Anim('brake-air', 580, 300, 11); T, H = A.dur, 5.5; W = [(0, H), (H, T)]; OILB, PRESS = '#e9c46a', '#d1481f'
    A.add(f'<path d="M10 150H570" stroke="#c4c8e2" stroke-width="3" stroke-dasharray="8 8"/>')
    for i, a in enumerate((0, H)):
        q = lambda t, a=a: ramp(t, a + .8, a + 1.8) - ramp(t, a + 4.7, a + 5.3); qt = [0] + [a + z for z in (.8, 1, 1.2, 1.4, 1.6, 1.8, 4.7, 4.85, 5, 5.15, 5.3)]; go = 11 if i == 0 else 40
        k = len(A.body)
        pipe(A, 'M212 74H392', 12, DARK); A.move('<path d="M212 74H396" stroke-width="12"/>', lambda t: {'stroke': blend(OILB, PRESS, q(t) * (1 if i == 0 else .25))}, {'stroke': OILB}, qt)
        A.add(f'<rect x="120" y="50" width="96" height="48" rx="6" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/><rect x="126" y="58" width="86" height="32" fill="#fff"/>')
        A.move('<rect x="0" y="58" width="80" height="32"/>', lambda t: {'transform': f'translate({f(148 + go * q(t))}px,0px) scale({f((212 - 148 - go * q(t)) / 80)},1)', 'fill': blend(OILB, PRESS, q(t) * (1 if i == 0 else .25))}, {'transform': 'translate(148px,0px) scale(.8,1)', 'fill': OILB}, qt)
        A.move(f'<path d="M64 74H142" stroke="{DARK}" stroke-width="7"/><rect x="138" y="58" width="12" height="32" fill="#5d666e" stroke="{DARK}" stroke-width="2.500"/>', lambda t: {'transform': at(go * q(t), 0)}, {'transform': at(0, 0)}, qt)
        A.move(f'<path d="M0 0V104" stroke="{DARK}" stroke-width="9"/><rect x="-7" y="88" width="14" height="30" rx="4" fill="{DARK}"/>', lambda t: {'transform': at(64, 16, .01 - math.degrees(math.atan(go * q(t) / 58)))}, {'transform': at(64, 16)}, qt); A.add(f'<circle cx="64" cy="16" r="7" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
        A.move(f'<g transform="scale(.72)">{shoe(-1)}</g>', lambda t: {'transform': at(46 + 1.7 * go * q(t) - 8 * (1 - ramp(t, a + .3, a + .8) if t < a + 2 else ramp(t, a + 5.3, a + 5.45)), 112 - .16 * go * q(t))}, {'transform': at(38, 112)}, qt + [a + .3, a + .55, a + 5.45])
        # wheel cylinder and shoe against the turning drum
        push = 17 if i == 0 else 3; A.add(f'<rect x="388" y="52" width="46" height="44" rx="5" fill="{STEEL}" stroke="{DARK}" stroke-width="5"/>'); A.move('<rect x="393" y="60" width="26" height="28"/>', lambda t: {'fill': blend(OILB, PRESS, q(t) * (1 if i == 0 else .25))}, {'fill': OILB}, qt)
        n, sp = rates([(a + 1.8, 7), (a + 2.6, 4), (a + 3.2, 1.2), (a + 3.4, 0), (a + 4.9, 0), (T, 7)] if i == 0 else [(T, 6)])
        A.move(f'<circle r="54" fill="none" stroke="{DARK}" stroke-width="13"/>' + ''.join(f'<path d="M0 -58V-49" transform="rotate({z * 30})" stroke="#aeb6bd" stroke-width="7"/>' for z in range(12)) + '<circle r="20" fill="#aeb6bd"/>' + ''.join(f'<path d="M0 -20V-46" transform="rotate({z * 60})" stroke="#dfe3e6" stroke-width="7"/>' for z in range(6)), lambda t: {'transform': at(518, 74, .01 + 30 * n * along(sp, t))}, {'transform': at(518, 74)}, [z for z, _ in sp])
        A.move('<rect x="414" y="66" width="24" height="16" fill="#5d666e"/><path d="M444 44Q432 74 444 104H430V44Z" fill="#4d5194"/><path d="M444 44H451Q439 74 451 104H444Q432 74 444 44Z" fill="#e08a3c"/>', lambda t: {'transform': at(push * q(t) * .72, 0)}, {'transform': at(0, 0)}, qt)
        if i: A.move('<ellipse rx="24" ry="8" fill="#fff" stroke="#5aaee0" stroke-width="3"/><path d="M-10 -2q5 -4 10 0" fill="none" stroke="#5aaee0" stroke-width="2.500"/>', lambda t: {'transform': f'translate({f(300 + 16 * q(t))}px,74px) scale({f(1 - .6 * q(t))},{f(1 - .25 * q(t))})'}, {'transform': 'translate(300px,74px) scale(1,1)'}, qt); A.move('<ellipse rx="13" ry="7" fill="#fff" stroke="#5aaee0" stroke-width="3"/>', lambda t: {'transform': f'translate({f(350 + 12 * q(t))}px,74px) scale({f(1 - .5 * q(t))},{f(1 - .25 * q(t))})'}, {'transform': 'translate(350px,74px) scale(1,1)'}, qt)
        b = ''.join(A.body[k:]); del A.body[k:]; A.add(f'<g transform="translate(0 {8 + 148 * i})">{b}</g>')
        show(A, f'<g transform="translate(300 {38 + 148 * i})">{badge(i == 0)}</g>', a + 3, a + 5.2); num(A, i + 1, 24, 30 + 148 * i, *W[i])
    A.steps(W); A.save()

def handbrake():
    A = Anim('handbrake', 600, 300, 10.5); T = A.dur; W = [(0, 3), (3, 6), (6, 10.5)]; CX, CY, up = 474, 134, (lambda t: 1 - ramp(t, T - .7, T - .1)); lv = lambda t: ramp(t, .6, 2.6) * up(t); cb = lambda t: ramp(t, 3.1, 4.6) * up(t); sh = lambda t: ramp(t, 4.8, 6.2) * up(t)
    lt = [0] + [.6 + .25 * i for i in range(9)] + [T - .7 + .1 * i for i in range(7)]; ct = [0] + [3.1 + .25 * i for i in range(7)] + [T - .7 + .1 * i for i in range(7)]; st = [0] + [4.8 + .2 * i for i in range(8)] + [T - .7 + .1 * i for i in range(7)]
    A.add(f'<path d="M20 176H190" stroke="{DARK}" stroke-width="7"/><path d="M118 176V142H168V176Z" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/><path d="M121 118l6 6 1 -8 7 5 -1 -9 8 4" fill="none" stroke="{DARK}" stroke-width="3"/>')
    cable = f'M150 156H330V106H{CX - 46}'; A.add(f'<path d="{cable}" fill="none" stroke="#c4c8e2" stroke-width="13" stroke-linejoin="round"/>')
    A.move(f'<path d="{cable}" fill="none" stroke-width="5" stroke-linejoin="round"/>', lambda t: {'stroke': blend('#5d666e', HIGH, cb(t))}, {'stroke': HIGH}, ct); A.move(f'<path d="{cable}" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="3 13"/>', lambda t: {'stroke-dashoffset': f(24 * cb(t))}, {'stroke-dashoffset': '0'}, ct)
    # lever with a hand on it
    A.move(f'<path d="M0 0L-104 -10" stroke="{DARK}" stroke-width="13" stroke-linecap="round"/><path d="M-62 -6L-112 -11" stroke="{MAIN}" stroke-width="22" stroke-linecap="round"/><path d="M0 0L4 18" stroke="{DARK}" stroke-width="10" stroke-linecap="round"/><path d="M-104 -28Q-82 -32 -72 -22Q-66 -4 -78 8H-104Q-116 -10 -104 -28Z" fill="{SKIN}"/><path d="M-98 -24V4M-88 -26V5M-79 -23V4" stroke="#6b4129" stroke-width="2.500"/>', lambda t: {'transform': at(146, 150, .01 + 34 * lv(t))}, {'transform': at(146, 150, 34)}, lt); A.add(f'<circle cx="146" cy="150" r="8" fill="#fff" stroke="{DARK}" stroke-width="4"/>')
    # drum with its two shoes
    A.add(f'<circle cx="{CX}" cy="{CY}" r="112" fill="#23282e"/><circle cx="{CX}" cy="{CY}" r="92" fill="{STEEL}"/><circle cx="{CX}" cy="{CY}" r="80" fill="#eff0f7"/>')
    arc = lambda r, a0, a1: f'M{f(r * math.cos(math.radians(a0)))} {f(r * math.sin(math.radians(a0)))}A{r} {r} 0 0 1 {f(r * math.cos(math.radians(a1)))} {f(r * math.sin(math.radians(a1)))}'
    for sg in (-1, 1): A.move(f'<g transform="scale({sg} 1)"><path d="{arc(60, -62, 68)}" fill="none" stroke="{MAIN}" stroke-width="12"/><path d="{arc(69, -52, 56)}" fill="none" stroke="#e08a3c" stroke-width="7"/></g>', lambda t, sg=sg: {'transform': at(CX, CY + 60, .01) + f' rotate({f(sg * 6.5 * sh(t))}deg) translate(0px,-60px)'}, {'transform': f'translate({CX} {CY + 60}) rotate({6.5 * sg}) translate(0 -60)'}, st)
    A.add(f'<circle cx="{CX}" cy="{CY + 60}" r="8" fill="#fff" stroke="{DARK}" stroke-width="4"/><circle cx="{CX}" cy="{CY}" r="20" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/>')
    A.move(f'<rect x="-34" y="-5" width="68" height="10" rx="4" fill="{DARK}"/><circle r="5" fill="#fff"/>', lambda t: {'transform': f'translate({CX}px,{CY - 38}px) rotate({f(.01 - 14 * sh(t))}deg) scale({f(1 + .12 * sh(t))},1)'}, {'transform': f'translate({CX}px,{CY - 38}px) rotate(-14deg) scale(1.12,1)'}, st)
    show(A, ''.join(f'<path d="M{CX + sg * 26} {CY + 26}H{CX + sg * 38}" stroke="{GO}" stroke-width="8"/><path d="M{CX + sg * 36} {CY + 15}L{CX + sg * 54} {CY + 26}L{CX + sg * 36} {CY + 37}Z" fill="{GO}"/>' for sg in (-1, 1)), 5.6, T - .3, '1')
    # the car stays where it is on a hill
    sl = 12; A.add('<clipPath id="handbrake-c"><rect x="20" y="196" width="318" height="98" rx="10"/></clipPath><g clip-path="url(#handbrake-c)"><rect x="20" y="196" width="318" height="98" fill="#e6f1f8"/>' + f'<path d="M20 300V296L338 {296 - 318 * math.tan(math.radians(sl)):.1f}V300Z" fill="{ASPHALT}"/><g transform="translate(176 {296 - 156 * math.tan(math.radians(sl)):.1f}) rotate({-sl}) scale(.34)">{side_car(BLUE)}<g transform="translate(-100 -28)">{WHEEL}</g><g transform="translate(108 -28)">{WHEEL}</g></g></g>'); tick(A, 1, 300, 218, 6.4, T - .2, '1')
    for n, x, y in ((1, 192, 112), (2, 262, 128), (3, 356, 50)): num(A, n, x, y, *W[n - 1])
    A.steps(W); A.save()

def springs():
    A = Anim('springs', 620, 270, 12); T, P = A.dur, 1.5; W = [(0, 4), (4, 8), (8, 12)]; ts = [P * i / 8 for i in range(65)]; q = lambda t: .5 - .5 * math.cos(2 * math.pi * t / P)
    hue = lambda i: (lambda t: blend('#7b858e', MAIN, on(t, *W[i], T))); hts = lambda i: [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]]
    wheel_ = '<circle r="34" fill="#23282e"/><circle r="17" fill="#dfe3e6"/><circle r="6" fill="#454d55"/>'; G = 232
    A.add(f'<path d="M10 {G}H610V262H10Z" fill="{ASPHALT}"/>' + ''.join(f'<path d="M{x} 40V252" stroke="#c4c8e2" stroke-width="3" stroke-dasharray="7 7"/>' for x in (207, 413)))
    # the wheel stays on the road, the frame of the car moves up and down with the load
    for i, x in enumerate((104, 310, 516)):
        A.move(f'<rect x="-88" y="-9" width="176" height="18" rx="4" fill="{STEEL}" stroke="{DARK}" stroke-width="4"/><path d="M0 -40V-24" stroke="{AMBER}" stroke-width="9"/><path d="M-13 -27H13L0 -10Z" fill="{AMBER}"/>', lambda t, x=x: {'transform': at(x, 88 + 22 * q(t))}, {'transform': at(x, 88)}, ts)
    x = 104; A.add(f'<g transform="translate({x} {G - 34})">{wheel_}</g>')
    leaf = ''.join(f'<path d="M{-w} {40 - 40 * (w / 78) ** 2 + g:.1f}Q0 {40 + 40 * (w / 78) ** 2 + g:.1f} {w} {40 - 40 * (w / 78) ** 2 + g:.1f}" fill="none" stroke-width="7"/>' for w, g in ((78, 0), (60, 9), (42, 18), (24, 27)))
    A.move(A.el(leaf, lambda t: {'stroke': hue(0)(t)}, {'stroke': '#7b858e'}, hts(0)), lambda t: {'transform': f'translate({x}px,{f(106 + 22 * q(t))}px) scale(1,{f(1 - .37 * q(t))})'}, {'transform': f'translate({x}px,106px) scale(1,1)'}, ts)
    A.add(f'<rect x="{x - 13}" y="156" width="26" height="30" rx="4" fill="{DARK}"/>'); A.move(f'<path d="M-78 0V12M78 0V12" stroke="{DARK}" stroke-width="8"/><circle cx="-78" cy="13" r="6" fill="#fff" stroke="{DARK}" stroke-width="3"/><circle cx="78" cy="13" r="6" fill="#fff" stroke="{DARK}" stroke-width="3"/>', lambda t: {'transform': at(104, 94 + 22 * q(t))}, {'transform': at(104, 94)}, ts)
    x2 = 310; A.add(f'<g transform="translate({x2} {G - 34})">{wheel_}</g><rect x="{x2 - 34}" y="170" width="68" height="10" rx="3" fill="{DARK}"/>')
    coil = 'M-26 0H26' + ''.join(f'L{26 if k % 2 else -26} {12 * k + 6}' for k in range(6)) + 'V72H-26'; A.move(A.el(f'<path d="{coil}" fill="none" stroke-width="8" stroke-linejoin="round"/>', lambda t: {'stroke': hue(1)(t)}, {'stroke': '#7b858e'}, hts(1)), lambda t: {'transform': f'translate({x2}px,{f(98 + 22 * q(t))}px) scale(1,{f((72 - 22 * q(t)) / 72)})'}, {'transform': f'translate({x2}px,98px) scale(1,1)'}, ts)
    # torsion bar: the arm of the wheel twists the bar
    x3 = 516; k = len(A.body); A.move(f'<rect x="-62" y="-9" width="116" height="18" stroke="{DARK}" stroke-width="3"/>', lambda t: {'fill': hue(2)(t)}, {'fill': '#7b858e'}, hts(2))
    for j in range(5):
        xx = -50 + 23 * j; A.move(f'<path d="M0 -7.500V7.500" stroke="#fff" stroke-width="3"/>', lambda t, xx=xx, j=j: {'transform': f'translate({f(xx)}px,0px) skewX({f(.01 + 52 * q(t) * j / 4)}deg)'}, {'transform': f'translate({f(xx)}px,0px) skewX(.01deg)'}, ts)
    A.add(f'<rect x="-86" y="-18" width="26" height="36" rx="3" fill="{DARK}"/>'); group(A, k, lambda t: {'transform': at(x3, 118 + 22 * q(t))}, {'transform': at(x3, 118)}, ts)
    A.move(f'<path d="M0 0V80" stroke="{DARK}" stroke-width="13"/>', lambda t: {'transform': f'translate({x3 + 58}px,{f(118 + 22 * q(t))}px) scale(1,{f((80 - 22 * q(t)) / 80)})'}, {'transform': f'translate({x3 + 58}px,118px) scale(1,1)'}, ts); A.move(f'<circle r="10" fill="#fff" stroke="{DARK}" stroke-width="4"/>', lambda t: {'transform': at(x3 + 58, 118 + 22 * q(t))}, {'transform': at(x3 + 58, 118)}, ts)
    A.add(f'<rect x="{x3 + 48}" y="{G - 40}" width="26" height="12" fill="{DARK}"/><rect x="{x3 + 66}" y="{G - 68}" width="26" height="68" rx="7" fill="#23282e"/>' + ''.join(f'<path d="M{x3 + 70} {G - 60 + 11 * j}H{x3 + 88}" stroke="#8b949c" stroke-width="3.500"/>' for j in range(6)))
    for n, x in ((1, 24), (2, 230), (3, 436)): num(A, n, x, 28, *W[n - 1])
    A.steps(W); A.save()

def tire_air():
    A = Anim('tire-air', 620, 290, 12); T = A.dur; W = [(0, 4), (4, 8), (8, 12)]; G = 236
    A.add(f'<path d="M10 {G}H610V276H10Z" fill="{ASPHALT}"/>')
    shapes = ('M-44 88Q-50 104 -74 130Q-92 156 -84 196Q-80 212 -66 212Q0 196 66 212Q80 212 84 196Q92 156 74 130Q50 104 44 88Z',
              'M-44 88Q-52 100 -62 124Q-74 156 -70 184Q-64 196 -50 202Q0 226 50 202Q64 196 70 184Q74 156 62 124Q52 100 44 88Z',
              'M-44 88Q-52 100 -66 126Q-80 156 -76 194Q-74 212 -58 212H58Q74 212 76 194Q80 156 66 126Q52 100 44 88Z')
    inner = ('M-32 92Q-40 108 -60 134Q-72 158 -66 184Q0 170 66 184Q72 158 60 134Q40 108 32 92Z', 'M-32 92Q-40 104 -48 128Q-58 154 -54 176Q0 200 54 176Q58 154 48 128Q40 104 32 92Z', 'M-32 92Q-40 104 -52 130Q-62 156 -58 188H58Q62 156 52 130Q40 104 32 92Z')
    for i, x in enumerate((104, 310, 516)):
        k = len(A.body); act = lambda t, i=i: on(t, *W[i], T); wt = [0, W[i][0], W[i][0] + .2, W[i][1] - .2, W[i][1]]
        dy = G - (212 if i != 1 else 214); col = OK if i == 2 else NO
        A.add(f'<path d="{shapes[i]}" fill="#23282e"/><path d="{inner[i]}" fill="#d9eefa"/><path d="M-48 78H48V94H-48Z" fill="#8b949c" stroke="{DARK}" stroke-width="3"/><rect x="-14" y="58" width="28" height="22" fill="#7b858e"/>')
        for g in range(3):                                                             # air: few or many dots pushing about, in three groups
            A.move(''.join(f'<circle cx="{1.35 * 7 * math.sqrt(j + .6) * math.cos(2.4 * j):.1f}" cy="{146 + 7 * math.sqrt(j + .6) * math.sin(2.4 * j):.1f}" r="4.500" fill="#5aaee0"/>' for j in range(g, (5, 16, 10)[i], 3)), lambda t, g=g: {'transform': at(4 * math.sin(2 * math.pi * t / 2 + 2.1 * g), 4 * math.cos(2 * math.pi * t / 2 + 2.1 * g))}, {'transform': at(0, 0)}, [.25 * z for z in range(49)])
        worn = ('M-84 192Q-82 212 -66 212Q-52 208 -38 206M84 192Q82 212 66 212Q52 208 38 206', 'M-34 208Q0 220 34 208', 'M-64 211H64')[i]
        A.move(f'<path d="{worn}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round"/>', lambda t, act=act: {'opacity': f(.35 + .65 * act(t) * (.7 + .3 * math.cos(2 * math.pi * t / .8)))}, {'opacity': '1'}, sorted(wt + [W[i][0] + .2 * z for z in range(20)]))
        if i < 2:
            for j in range(6):
                sx = ((-1 if j % 2 else 1) * (66 + 4 * (j % 3))) if i == 0 else (j - 2.5) * 10; vx = (1 if sx > 0 else -1) * (14 + 5 * (j % 3)); ph = lambda t, j=j: (t / .8 + j / 6) % 1
                A.move('<rect x="-3" y="-2" width="7" height="4" rx="1" fill="#8b949c"/>', lambda t, sx=sx, vx=vx, ph=ph, act=act: {'transform': at(sx + vx * ph(t), 212 - 12 * math.sin(math.pi * ph(t)) + 14 * ph(t), 200 * ph(t) + 1), 'opacity': f(act(t) * (1 - ph(t)))}, {'opacity': '0'}, [0] + sorted({W[i][0] + z / 5 for z in range(21)} | {z for c in range(12) for z in (.8 * (c - j / 6) + .001, .8 * (c + 1 - j / 6) - .001) if W[i][0] < z < W[i][1]}) + [T])
        b = ''.join(A.body[k:]); del A.body[k:]; A.add(f'<g transform="translate({x} {dy})">{b}</g>')
        # gauge
        gx, gy = x + 58, 46; na = (-85, 85, 0)[i]; A.add(f'<circle cx="{gx}" cy="{gy}" r="32" fill="#fff" stroke="{DARK}" stroke-width="5"/><path d="M{gx - 9.200} {gy - 21.200}A23 23 0 0 1 {gx + 9.200} {gy - 21.200}" fill="none" stroke="{OK}" stroke-width="7"/>')
        A.move(f'<path d="M0 6V-20" stroke="{RED}" stroke-width="5" stroke-linecap="round"/><circle r="5" fill="{DARK}"/>', lambda t, na=na, gx=gx: {'transform': at(gx, gy, na + .01 + 2.5 * math.sin(2 * math.pi * t / .75))}, {'transform': at(gx, gy, na)}, [.75 * z / 6 for z in range(97)]); num(A, i + 1, x - 66, 40, *W[i])
        show(A, f'<g transform="translate({x - 66} 84)">{badge(i == 2)}</g>', W[i][0] + .6, W[i][1])
    A.steps(W); A.save()

def car_systems_last():
    global MAIN; keep, MAIN = MAIN, '#4d5194'
    power_steering(); pulling(); disc_brake(); brake_air(); handbrake(); springs(); tire_air(); MAIN = keep

# ── Road rules, second round (lessons 2.1–2.3, checked against Regulation 557/2024) ──
def dash_scroll(A, d, dist, times, col='#fff', w=4, dash=(26, 18), still='0'):
    """Lane line sliding past a car that keeps its place; dist(t) = how far the road has moved."""
    A.move(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash[0]} {dash[1]}"/>', lambda t: {'stroke-dashoffset': f(dist(t))}, {'stroke-dashoffset': still}, times)
def travelled(speed, T, total, n=70):
    """Distance over time from a speed curve, scaled so the loop closes: (function, times)."""
    ts = [T * i / n for i in range(n + 1)]; D = [0]
    for a, b in zip(ts, ts[1:]): D.append(D[-1] + (speed(a) + speed(b)) / 2 * (b - a))
    k = total / D[-1]
    def g(t): i = min(n - 1, int(t / T * n)); return k * (D[i] + (D[i + 1] - D[i]) * (t - ts[i]) / (ts[i + 1] - ts[i]))
    return g, ts
def span(x0, x1, y, text, col='#fff', size=17):
    """Distance arrow with its length."""
    w = len(text.replace('&lt;', '<')) * size * .6 + 12; m = (x0 + x1) / 2
    return f'<path d="M{x0} {y - 9}V{y + 9}M{x1} {y - 9}V{y + 9}M{x0} {y}H{m - w / 2:.0f}M{m + w / 2:.0f} {y}H{x1}" stroke="{col}" stroke-width="3"/>' + word(m, y + 6, text, size, col)
def road(h, y0, y1, trees=()): return f'<rect width="640" height="{h}" rx="10" fill="{GRASS}"/><path d="M0 {y0 - 10}H640V{y1 + 10}H0Z" fill="{KERB}"/><path d="M0 {y0}H640V{y1}H0Z" fill="{ASPHALT}"/><path d="M0 {y0 + 8}H640M0 {y1 - 8}H640" stroke="#fff" stroke-width="3"/>' + ''.join(tree(*q) for q in trees)
def clip(A, k, x, y, w, h, r=10):
    b = ''.join(A.body[k:]); del A.body[k:]; c = f'{A.name}-c{len(A.body)}'
    A.add(f'<clipPath id="{c}"><rect width="{w}" height="{h}" rx="{r}"/></clipPath><g transform="translate({x} {y})"><g clip-path="url(#{c})">{b}</g></g>')
def blink(a, b, on_=.5, every=1): return [(a + every * i, min(b, a + every * i + on_)) for i in range(int((b - a) / every + .999))]
def flashing(A, inner, wins, still='1'):
    A.move(inner, lambda t: {'opacity': '1' if any(a <= t < b for a, b in wins) else '0'}, {'opacity': still}, [q for a, b in wins for q in (a - .03, a, b - .03, b) if 0 <= q <= A.dur])

def flashing_lights():
    A = Anim('flashing-lights', 640, 250, 14); W = [(0, 7), (7, 14)]
    A.add(f'<clipPath id="flashing-lights-c"><rect x="124" width="516" height="250" rx="10"/></clipPath><rect width="116" height="250" rx="10" fill="#dcebf3"/><g clip-path="url(#flashing-lights-c)"><rect x="124" width="516" height="250" fill="{GRASS}"/><path d="M124 34H468V0H588V34H640V216H588V250H468V216H124Z" fill="{KERB}"/><path d="M124 44H478V0H578V44H640V206H578V250H478V206H124Z" fill="{ASPHALT}"/>' + tree(180, 16, 12) + tree(320, 18, 10) + tree(240, 236, 11) + tree(614, 16, 11))
    A.add(f'<path d="M124 125H404M640 125H606M528 0V22M528 228V250" stroke="{AMBER}" stroke-width="4"/>' + zebra(426, 44, 206, 38) + '<path d="M412 127V206" stroke="#fff" stroke-width="7"/>')
    r = Route((80, 166), (700, 166)); S = 290
    ride(A, car(BLUE), Route((553, 300), (553, -60)), [(1.5, 0), (4, 360)], 170); ride(A, car(RED), Route((503, -60), (503, 320)), [(2, 0), (4.6, 380)], None)
    ride(A, car(GREEN), r, [(0, 0), (1.9, S), (4.9, S), (6.9, r.len)], S)
    ride(A, car(GREEN), r, [(7.1, 0), (8.3, 215), (9.4, 268), (10.6, 300), (13.6, r.len)], None)
    walker(A, '#ff8a3d', lambda t: (445, 236 - 220 * max(0, min(1, (t - 7.4) / 3.2))), 7.1, 10.9, {'opacity': '0'}, lambda t: 7.4 < t < 10.6)
    tick(A, True, 370, 125, 5, 6.7); tick(A, True, 370, 125, 11, 13.5); A.add('</g>' + box(28, 34, 60, 166))
    lamp(A, 58, 66, 20, LAMP['red'], blink(0, 7), 1); lamp(A, 58, 117, 20, LAMP['yellow'], blink(7, 14), 0); lamp(A, 58, 168, 20, LAMP['green'], [(-2, -1)], 0)
    A.steps(W); A.save()

def painted_marks():
    A = Anim('painted-marks', 640, 260, 13.5); W = [(0, 4.5), (4.5, 9), (9, 13.5)]; g = .8
    # 1. stopping places: only inside the painted box
    k = len(A.body); A.add(f'<rect width="206" height="260" fill="{ASPHALT}"/><path d="M196 0V260" stroke="{KERB}" stroke-width="22"/><path d="M118 34H186M118 98H186M118 162H186M118 226H186" stroke="#fff" stroke-width="5"/><path d="M28 0V260" stroke="#fff" stroke-width="3"/>' + ''.join(f'<g transform="translate(153 {y}) scale({g})">{car(c)}</g>' for y, c in ((66, '#8b949c'), (194, AMBER))))
    ride(A, car(GREEN), Route((68, 300), (68, 130, 50), (153, 130)), [(.2, 0), (2.4, 232.4)], 400, g); ride(A, car(GREEN), Route((68, 300), (68, 130, 50), (153, 130)), [(2.4, 400), (13.4, 400)], None, g); tick(A, True, 96, 130, 2.7, 4.5); clip(A, k, 0, 0, 206, 260)
    # 2. striped area: nobody drives on it
    k = len(A.body); isl = 'M103 48L142 206Q103 226 64 206Z'
    A.add(f'<rect width="206" height="260" fill="{ASPHALT}"/><path d="M10 0V260M196 0V260" stroke="#fff" stroke-width="4"/><clipPath id="painted-marks-s"><path d="{isl}"/></clipPath><g clip-path="url(#painted-marks-s)"><path d="{"".join(f"M40 {y}l130 -70" for y in range(60, 330, 24))}" stroke="#fff" stroke-width="7"/></g><path d="{isl}" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>')
    show(A, f'<path d="{isl}" fill="{NO}" fill-opacity=".45" stroke="{NO}" stroke-width="5"/>', 5.7, 8, '1'); ghost(A, Route((146, 196), (112, 146, 25), (44, 84)), 5.6, 8, '1')
    ride(A, car(GREEN), Route((166, 300), (166, -50)), [(4.6, 0), (5.9, 78), (7, 104), (8.9, 350)], 70, g); tick(A, False, 103, 146, 5.8, 8, '1'); clip(A, k, 217, 0, 206, 260)
    # 3. give way: triangle and broken line
    k = len(A.body); A.add(f'<rect width="206" height="260" fill="{GRASS}"/><path d="M0 12H206V124H164V260H42V124H0Z" fill="{KERB}"/><path d="M0 20H206V116H156V260H50V116H0Z" fill="{ASPHALT}"/>' + lanes('M0 68H206', AMBER, 4, '16 12') + f'<path d="M103 134V260" stroke="{AMBER}" stroke-width="4"/><path d="M107 124H156" stroke="#fff" stroke-width="7" stroke-dasharray="10 6"/><path d="M116 206H144L130 246Z" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>')
    ride(A, car(BLUE), Route((-40, 92), (260, 92)), [(9.9, 0), (11.7, 300)], 90, g); ride(A, car(RED), Route((250, 44), (-50, 44)), [(9.4, 0), (11.4, 300)], None, g)
    ride(A, car(GREEN), Route((130, 300), (130, 92, 34), (260, 92)), [(9, 0), (10.1, 138), (11.6, 138), (13.4, 325)], 138, g); tick(A, True, 76, 164, 11.7, 13.4); clip(A, k, 434, 0, 206, 260)
    for i, x in enumerate((22, 239, 456)): num(A, i + 1, x, 24, *W[i])
    A.steps(W); A.save()

def left_turn():
    A = Anim('left-turn', 640, 336, 14); W = [(3.5 * i, 3.5 * i + 3.5) for i in range(4)]; pos = [(0, 0), (326, 0), (0, 174), (326, 174)]; g = .8
    flat = lambda line: f'<rect width="314" height="162" fill="{GRASS}"/><path d="M0 24H314V146H0Z" fill="{KERB}"/><path d="M0 32H314V138H0Z" fill="{ASPHALT}"/>' + line
    def want(i, x, y, back):                                       # the car leans to the left, the way is crossed out
        a = W[i][0]; q = lambda t: ramp(t, a + .5, a + 1.1) - ramp(t, a + 2.7, a + 3.2)
        show(A, f'<path d="{back[0]}" fill="none" stroke="#ff8a80" stroke-width="6" stroke-dasharray="12 8"/><path d="{back[1]}" fill="#ff8a80"/>', a + .6, a + 3.4, '1')
        A.move(car(GREEN), lambda t: {'transform': at(x + 10 * q(t), y - 4 * q(t), .01 - 14 * q(t), g)}, {'transform': at(x + 10, y - 4, -14, g)}, [0] + [a + z / 10 for z in (5, 6, 7, 8, 9, 10, 11, 27, 28, 29, 30, 31, 32)])
    for i in range(4):
        k = len(A.body); a = W[i][0]
        if i == 0:                                                 # fog: nothing to be seen far ahead
            A.add(flat(lanes('M0 85H314', AMBER, 4, '18 13'))); A.move(car(BLUE), lambda t: {'transform': at(262 - 26 * ramp(t, 0, 3.4), 59, 180, g)}, {'transform': at(236, 59, 180, g)}, [0, .8, 1.7, 2.6, 3.4, 13.7, 14]); want(0, 74, 111, ('M108 104Q168 96 160 72Q154 58 112 59', 'M118 46L94 59L118 72Z'))
            A.move(''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .62:.0f}" fill="#eef3f6" opacity=".62"/>' for x, y, r in ((214, 40, 52), (268, 70, 62), (222, 100, 58), (290, 118, 60), (232, 142, 50), (300, 24, 48))), lambda t: {'transform': at(7 * math.sin(2 * math.pi * t / 7), 0)}, {'transform': at(0, 0)}, [.7 * z for z in range(21)])
        if i == 1:                                                 # hill: the top hides what is coming
            A.add(f'<rect width="314" height="162" fill="#e6f1f8"/><path d="M0 162V140Q92 134 134 90Q157 64 180 90Q222 134 314 140V162Z" fill="{ASPHALT}"/><path d="M0 140Q92 134 134 90Q157 64 180 90Q222 134 314 140" fill="none" stroke="{KERB}" stroke-width="4"/>')
            sc = lambda c: f'<g transform="scale(.23)">{side_car(c)}<g transform="translate(-100 -28)">{WHEEL}</g><g transform="translate(108 -28)">{WHEEL}</g></g>'
            A.move(f'<g transform="scale(-1 1)">{sc(BLUE)}</g>', lambda t: {'transform': at(262 - 38 * ramp(t, a + .3, a + 3.2), 136 - 13 * ramp(t, a + .3, a + 3.2), .01 + 24 * ramp(t, a + .3, a + 3.2)), 'opacity': '1'}, {'transform': at(224, 123, 24), 'opacity': '1'}, [a + .3 * z for z in range(1, 12)] + [a + 3.49])
            A.add(f'<g transform="translate(98 119) rotate(-37)">{sc(GREEN)}</g>'); show(A, f'<path d="M116 86L236 28" stroke="{DARK}" stroke-width="3" stroke-dasharray="6 6"/>', a + .4, a + 3.4, '1')
            show(A, '<path d="M108 82Q100 44 66 54Q42 62 38 88" fill="none" stroke="#e2574c" stroke-width="6" stroke-dasharray="12 8"/><path d="M26 82L37 106L51 84Z" fill="#e2574c"/>', a + .6, a + 3.4, '1')
        if i == 2:                                                 # 50 m before a junction or a railway
            A.add(flat(f'<path d="M226 0H290V162H226Z" fill="{ASPHALT}"/><path d="M0 85H214M302 85H314M258 0V24M258 146V162" stroke="{AMBER}" stroke-width="4" stroke-dasharray="14 10"/><path d="M220 87V130" stroke="#fff" stroke-width="6"/>')); want(2, 74, 111, ('M108 104Q150 98 146 74Q142 59 112 59', 'M118 46L94 59L118 72Z')); A.add(span(98, 220, 153, '50 m', INK, 15))
        if i == 3: A.add(flat(f'<path d="M0 85H314" stroke="{AMBER}" stroke-width="6"/>')); show(A, f'<path d="M0 85H314" stroke="{NO}" stroke-width="9"/>', a + .7, a + 3.3, '1'); want(3, 100, 111, ('M136 104Q190 98 186 74Q182 59 142 59', 'M148 46L124 59L148 72Z'))
        A.add(f'<g transform="translate({(148, 78, 146, 187)[i]} {(85, 30, 85, 85)[i]})">'); lit(A, badge(False), a + .6, a + 3.4, '1', .35); A.add('</g>'); clip(A, k, *pos[i], 314, 162)
        num(A, i + 1, pos[i][0] + 20, pos[i][1] + 20, *W[i])
    A.steps(W); A.save()

def high_beams():
    A = Anim('high-beams', 640, 230, 17.5); T, P = A.dur, 3.5; W = [(P * i, P * i + P) for i in range(5)]
    dist, ts = travelled(lambda t: 1 - ramp(t, 13.4, 14.4) + ramp(t, 17, 17.5), T, 44 * 52)
    k = len(A.body); A.add('<rect width="640" height="230" fill="#22362f"/><path d="M0 34H640V206H0Z" fill="#171c21"/><path d="M0 42H640M0 198H640" stroke="#aeb6bd" stroke-width="3"/>'); dash_scroll(A, 'M0 120H640', dist, ts, '#c9900e')
    # lit street in town
    town = lambda t: ramp(t, 10.3, 10.6) * (1 - ramp(t, T - .35, T - .05)); shift = lambda t: 640 - max(0, dist(t) - dist(10.5))
    A.move(''.join(f'<circle cx="{x}" cy="62" r="112" fill="#ffe9a8" opacity=".2"/><path d="M{x} 14V40" stroke="#8b949c" stroke-width="5"/><circle cx="{x}" cy="42" r="8" fill="#fff3b0"/><path d="M{x + 40} 0h74v24h-74z" fill="#6f5a48"/><path d="M{x + 50} 7h12v10h-12zM{x + 72} 7h12v10h-12zM{x + 94} 7h12v10h-12z" fill="#ffd873"/>' for x in range(0, 1300, 170)), lambda t: {'transform': at(shift(t), 0), 'opacity': f(town(t))}, {'transform': at(700, 0), 'opacity': '0'}, [t for t in ts if t > 9.8] + [10.3, 10.6, T - .35, T - .05])
    hi = lambda t: max(1 - ramp(t, 3.7, 3.95) if t < 6 else 0, ramp(t, 6.5, 6.75) * (1 - ramp(t, 7.5, 7.75)), ramp(t, T - .25, T)); ht = [0, 3.7, 3.82, 3.95, 6.5, 6.62, 6.75, 7.5, 7.62, 7.75, T - .25, T]; y = lambda t: 160 + 18 * (ramp(t, 13.4, 14.4) - ramp(t, 17, 17.5)); yt = [0] + [13.4 + .125 * z for z in range(9)] + [17, 17.12, 17.25, 17.37, 17.5]
    q = len(A.body); A.move('<path d="M30 -12L440 -78V74L30 12Z" fill="#fff3b0" opacity=".5"/><path d="M30 -9L330 -38V34L30 9Z" fill="#fff" opacity=".35"/>', lambda t: {'opacity': f(hi(t))}, {'opacity': '0'}, ht)
    A.move('<path d="M30 -12L122 -26Q134 2 122 36L30 12Z" fill="#fff3b0" opacity=".75"/>', lambda t: {'opacity': f(1 - hi(t))}, {'opacity': '1'}, ht); A.add(car(GREEN)); group(A, q, lambda t: {'transform': at(130, y(t))}, {'transform': at(130, 160)}, yt)
    low = '<path d="M30 -12L112 -24Q122 0 112 24L30 12Z" fill="#fff3b0" opacity=".6"/>'
    ride(A, low + car(BLUE), Route((740, 80), (-160, 80)), [(3.4, 0), (6.9, 900)], 360); ride(A, low.replace('30 ', '46 ') + TRUCK, Route((330, 160), (820, 160)), [(7, 400), (8.2, 40), (8.9, 0), (9.7, 20), (10.7, 480)], None)
    show(A, span(166, 280, 136, '&lt; 50 m', '#fff', 15), 8, 10); clip(A, k, 0, 0, 640, 230)
    # dashboard sign: blue = high beam, green = dipped
    A.add(f'<rect x="12" y="8" width="72" height="50" rx="10" fill="#0b0e11" stroke="#fff" stroke-width="3"/>'); sign = lambda c, sl: f'<path d="M50 20Q72 33 50 46Q46 33 50 20Z" fill="{c}"/><path d="M42 22L24 {22 + sl}M41 30L23 {30 + sl}M41 38L23 {38 + sl}M42 45L24 {45 + sl}" stroke="{c}" stroke-width="3.500"/>'
    A.move(sign('#4aa3ff', 0), lambda t: {'opacity': f(hi(t))}, {'opacity': '0'}, ht); A.move(sign('#3ddc74', 5), lambda t: {'opacity': f(1 - hi(t))}, {'opacity': '1'}, ht)
    A.steps(W); A.save()

def warn_triangle(s=1): return f'<g transform="scale({s})"><path d="M0 -20L20 15H-20Z" fill="#fff" stroke="{NO}" stroke-width="8" stroke-linejoin="round"/></g>'
def breakdown():
    A = Anim('breakdown', 640, 262, 14); W = [(0, 3), (3, 6), (6, 9), (9, 14)]; R = 192
    A.add(road(262, 40, 216, ((70, 16, 11), (250, 14, 10), (560, 16, 11)))); A.add(lanes('M0 128H640', AMBER, 5, '30 20'))
    haz = f'<path d="M27 -12h7v6h-7zM27 6h7v6h-7zM-34 -12h7v6h-7zM-34 6h7v6h-7z" fill="{AMBER}" stroke="{AMBER}" stroke-width="3"/>'
    ride(A, car(RED), Route((-50, 172), (150, 172, 60), (270, R, 60), (322, R)), [(0, 0), (2, 372), (13.6, 372)], 371, gone=(13.6, 14)); A.add(f'<g transform="translate(320 {R})">'); flashing(A, haz, blink(2, 13.6, .4, .8)); A.add('</g>')
    for x, a in ((96, 3.2), (544, 6.2)):
        A.move(warn_triangle(), lambda t, x=x, a=a: {'transform': at(x, R, 0, .01 + 1 * ramp(t, a, a + .5) + .35 * math.sin(math.pi * ramp(t, a, a + .5))), 'opacity': f(ramp(t, a, a + .15) * (1 - ramp(t, 13.6, 14)))}, {'transform': at(x, R), 'opacity': '1'}, [a + .05 * z for z in range(11)] + [13.6, 14])
    show(A, span(96, 288, 244, '≥ 30 m', INK), 3.7, 13.9, '1'); show(A, span(352, 544, 244, '≥ 30 m', INK), 6.7, 13.9, '1')
    r = Route((-260, 172), (-70, 172, 50), (40, 84, 50), (590, 84, 50), (690, 172, 40), (760, 172)); ride(A, car(BLUE), r, [(8.6, 0), (10, 260), (13.4, r.len)], 560); tick(A, True, 320, 128, 10.6, 13.2, '1')
    A.steps(W); A.save()

def ambulance(): return f'<rect x="-44" y="-19" width="88" height="38" rx="7" fill="#fff" stroke="#c6ccd1" stroke-width="2"/><path d="M-42 0H16" stroke="{NO}" stroke-width="7"/><path d="M24 -14H34Q38 0 34 14H24Q27 0 24 -14Z" fill="#7fb6d6"/><path d="M42 -13V-7M42 7V13" stroke="#fff3b0" stroke-width="4"/><rect x="14" y="-15" width="7" height="30" rx="3" fill="#23282e"/>'
def emergency():
    A = Anim('emergency', 640, 250, 13); T = A.dur; W = [(0, 6), (6, 13)]; dist, ts = travelled(lambda t: ramp(t, 6.2, 6.9) * (1 - ramp(t, 12.5, 13)), T, 50 * 22)
    A.add(road(250, 36, 214, ((90, 13, 9), (300, 12, 9), (540, 13, 9)))); dash_scroll(A, 'M0 125H640', dist, ts, AMBER, 5, (30, 20))
    def amb(route, keys, still):
        k = len(A.body); A.add(ambulance()); flashing(A, '<circle cx="17.500" cy="-9" r="7" fill="#2f7bff"/><circle cx="17.500" cy="-9" r="15" fill="#2f7bff" opacity=".3"/>', blink(0, T, .25, .5)); flashing(A, '<circle cx="17.500" cy="9" r="7" fill="#2f7bff"/><circle cx="17.500" cy="9" r="15" fill="#2f7bff" opacity=".3"/>', blink(.25, T, .25, .5), '0'); b = ''.join(A.body[k:]); del A.body[k:]; ride(A, b, route, keys, still, n=30)
    # everyone pulls over to the right and stops
    for c, x0, x1 in ((GREEN, 250, 470), (BLUE, 60, 280)): ride(A, car(c), Route((x0, 168), (x0 + 90, 168, 40), (x0 + 160, 194, 40), (x1 + 230, 194)), [(0, 0), (1.3, 120), (2.2, x1 - x0), (4.9, x1 - x0), (5.9, x1 - x0 + 70)], None, gone=(5.6, 5.9))
    amb(Route((-90, 146), (730, 146)), [(.7, 0), (2.4, 270), (4.8, 820)], None); tick(A, True, 375, 70, 2.5, 5.2)
    # after it has passed: 100 m behind
    show(A, f'<path d="M190 134H470V206H190Z" fill="{NO}" opacity=".32"/><path d="M190 134V206" stroke="{NO}" stroke-width="5"/>', 7.2, 12.8, '1'); amb(Route((520, 168), (521, 168)), [(6.2, 0), (12.9, 1)], 0); ride(A, car(GREEN), Route((-60, 168), (150, 168)), [(6.2, 0), (7.6, 205), (12.9, 210)], 210)
    show(A, span(190, 470, 186, '≥ 100 m'), 7.4, 12.8, '1'); tick(A, True, 150, 110, 8, 12.6, '1'); A.steps(W); A.save()

# ── Safe driving, second round (lessons 3.1, 3.3, 3.4) ───────────────────────
def taking_in():
    A = Anim('taking-in', 640, 270, 12); T = A.dur; W = [(0, 4), (4, 8), (8, 12)]; keep = lambda t: 1 - .82 * (ramp(t, 4.3, 5) - ramp(t, T - .4, T)); kt = [0, 4.3, 4.5, 4.65, 4.8, 5, T - .4, T - .2, T]
    light = f'<rect x="-20" y="-40" width="40" height="80" rx="9" fill="#1d2126"/><circle cy="-24" r="10" fill="{LAMP["red"]}"/><circle r="10" fill="#4a4a3a"/><circle cy="24" r="10" fill="#33463a"/>'
    cup = f'<path d="M-22 -4H16V18Q16 28 4 28H-10Q-22 28 -22 18Z" fill="#fff" stroke="{DARK}" stroke-width="4"/><path d="M16 2q13 0 13 9t-13 9" fill="none" stroke="{DARK}" stroke-width="4"/><path d="M-14 -12q-6 -8 0 -14t0 -14M4 -12q-6 -8 0 -14t0 -14" fill="none" stroke="#a88462" stroke-width="4" stroke-linecap="round"/>'
    horn = f'<path d="M-26 -9H-10L12 -24V24L-10 9H-26Z" fill="{MAIN}"/><path d="M20 -12q8 12 0 24M29 -20q14 20 0 40" fill="none" stroke="{MAIN}" stroke-width="4" stroke-linecap="round"/>'
    A.move(f'<g transform="translate(66 142)">{cup}</g><g transform="translate(62 224)">{horn}</g>', lambda t: {'opacity': f(keep(t))}, {'opacity': '.25'}, kt)
    show(A, f'<circle cx="66" cy="52" r="51" fill="none" stroke="{MAIN}" stroke-width="6"/>', 4.4, T - .1, '1'); A.add(f'<g transform="translate(66 52)">{light}</g>')
    # head from the side
    A.add(f'<path d="M296 270V226Q258 232 258 204V190L250 184L254 178L240 170Q236 165 241 158L257 134Q252 48 336 46Q424 48 418 136Q416 176 400 196V270Z" fill="{SKIN}"/><path d="M262 104Q262 34 338 32Q438 34 430 142Q428 170 408 190Q392 184 390 150L378 118Q330 122 262 104Z" fill="#241a16"/><path d="M280 270V252Q340 236 416 252V270Z" fill="{MAIN}"/><path d="M262 199H280" stroke="#4c2f1f" stroke-width="4" stroke-linecap="round"/>')
    A.add(f'<path d="M266 138Q278 126 292 138Q278 148 266 138Z" fill="#fff"/><circle cx="275" cy="138" r="5" fill="#1b2026"/><path d="M264 122Q278 114 294 122" fill="none" stroke="#241a16" stroke-width="5" stroke-linecap="round"/><path d="M352 134q24 -10 24 14t-20 24z" fill="#a06d49" stroke="#5e3d28" stroke-width="3"/>')
    brain = 'M300 84Q296 58 326 60Q344 44 366 58Q396 56 396 84Q398 106 372 106Q352 116 334 106Q304 110 300 84Z'
    A.move(f'<path d="{brain}" stroke="#fff" stroke-width="4"/><path d="M322 74q10 8 22 0M350 70v24M364 78q10 8 20 0M314 92q12 6 22 -2" fill="none" stroke="#fff" stroke-width="3.500"/>', lambda t: {'fill': blend('#d98ca0', MAIN, on(t, *W[2], T))}, {'fill': MAIN}, [0, 8, 8.1, 8.2, T - .2, T - .1, T])
    pe, pn, pr_ = 'M122 54Q212 66 262 134', 'M106 144Q170 150 232 166', 'M112 226Q210 252 352 168'
    A.add(f'<path d="{pe}" fill="none" stroke="#b9c0c6" stroke-width="3" stroke-dasharray="4 8"/>'); A.move(f'<path d="{pn}{pr_}" fill="none" stroke="#b9c0c6" stroke-width="3" stroke-dasharray="4 8"/>', lambda t: {'opacity': f(keep(t))}, {'opacity': '.25'}, kt)
    dots(A, pe, LAMP['red'], 30, 40, lambda t: 1, [0, T], 6, '1'); dots(A, pn, '#a88462', 30, 40, lambda t: 1 - on(t, 4.3, T - .1, T), [0, 4.3, 4.6, T - .3, T], 5, '0'); dots(A, pr_, MAIN, 30, 40, lambda t: 1 - on(t, 4.3, T - .1, T), [0, 4.3, 4.6, T - .3, T], 5, '0')
    # what it means
    bub = f'<circle cx="436" cy="66" r="6" fill="#fff" stroke="{MAIN}" stroke-width="3"/><circle cx="455" cy="70" r="9" fill="#fff" stroke="{MAIN}" stroke-width="3"/><rect x="472" y="24" width="160" height="150" rx="22" fill="#fff" stroke="{MAIN}" stroke-width="4"/><path d="M484 92H620V156H484Z" fill="{ASPHALT}"/>' + ''.join(f'<rect x="586" y="{y}" width="24" height="7" fill="#fff"/>' for y in (96, 109, 122, 135, 148)) + f'<path d="M576 94V154" stroke="#fff" stroke-width="5"/><rect x="528" y="34" width="48" height="48" rx="11" fill="#1d2126"/><circle cx="552" cy="58" r="16" fill="{LAMP["red"]}"/><ellipse cx="547" cy="51" rx="6" ry="4" fill="#fff" opacity=".45"/>'
    show(A, bub, 8.2, T, '1'); ride(A, car(GREEN), Route((502, 124), (542, 124)), [(8.5, 0), (9.8, 40), (T - .05, 40)], 40, .72, gone=(T - .3, T - .05)); num(A, 1, 156, 26, *W[0]); num(A, 2, 18, 104, *W[1]); num(A, 3, 452, 28, *W[2]); A.steps(W); A.save()

def drunk_driver():
    A = Anim('drunk-driver', 640, 250, 16); T = A.dur; W = [(4 * i, 4 * i + 4) for i in range(4)]; A.add(road(250, 48, 226, ((60, 18, 11), (200, 20, 10), (540, 18, 11)))); A.add(lanes('M0 137H640', AMBER, 5, '30 20')); LN = 182
    wave = lambda x0, x1, y, amp, per=170: Route(*[(x, y + amp * math.sin(2 * math.pi * (x - x0) / per), 6) for x in range(x0, x1 + 1, 17)])
    tail = lambda r, a, b, still='0': show(A, f'<path d="{r.d(0)}" fill="none" stroke="#ffb4ad" stroke-width="4" stroke-dasharray="4 9" stroke-linecap="round"/>', a, b, still)
    # 1. weaves; the green car keeps straight
    r = wave(-50, 698, LN, 24); tail(r, .5, 3.9, '1'); ride(A, car(RED), r, [(0, 0), (3.9, r.len)], 500, n=60); ride(A, car(GREEN), Route((-50, LN), (400, LN)), [(.9, 0), (4, 330)], 120, gone=(3.7, 4))
    # 2. on the wrong side of the road
    r = Route((-50, LN), (120, LN, 60), (250, 104, 60), (440, 104, 60), (560, LN, 60), (700, LN)); ride(A, car(RED), r, [(4, 0), (7.9, r.len)], None); ride(A, car(BLUE), Route((700, 92), (580, 92, 40), (500, 66, 40), (-60, 66)), [(4.2, 0), (5.7, 250), (6.3, 285), (7.9, 765)], None); tick(A, False, 330, 160, 5.1, 7.4)
    # 3. through a red light
    show(A, zebra(420, 48, 226, 40) + f'<path d="M404 140V220" stroke="#fff" stroke-width="7"/><rect x="352" y="6" width="92" height="34" rx="10" fill="#1d2126" stroke="#fff" stroke-width="3"/><circle cx="370" cy="23" r="10" fill="{LAMP["red"]}"/><circle cx="398" cy="23" r="10" fill="#4a4a3a"/><circle cx="426" cy="23" r="10" fill="#33463a"/>', 8.05, 12)
    ride(A, car(RED), wave(-50, 698, LN, 9, 255), [(8.3, 0), (11, 755)], None); ride(A, car(GREEN), Route((-50, LN), (380, LN)), [(8.9, 0), (10.9, 405), (12, 412)], None, gone=(11.75, 12)); tick(A, False, 520, 137, 9.9, 11.7)
    # 4. stay away and call the police
    r = wave(150, 745, LN, 24); tail(r, 12.3, 15.8); ride(A, car(RED), r, [(12.1, 0), (15.6, r.len)], None, n=50); ride(A, car(GREEN), Route((-60, LN), (40, LN, 40), (120, 200, 40), (180, 200)), [(12.2, 0), (14, 228), (15.8, 230)], None, gone=(15.7, 15.95))
    show(A, f'<path d="M150 104H236L250 128L254 104H262Q274 104 274 92V40Q274 28 262 28H150Q138 28 138 40V92Q138 104 150 104Z" transform="translate(-60 34)" fill="#fff" stroke="{MAIN}" stroke-width="4"/><g transform="translate(118 100)"><path d="M-14 -22q7 -6 11 2l3 7q1 4 -4 7q4 9 12 14q4 -4 8 -2l7 4q7 5 0 11q-6 6 -15 2q-20 -9 -26 -30q-2 -10 4 -15z" fill="{OK}"/></g><g transform="translate(176 100)"><path d="M-22 14H22L18 -2Q0 -9 -18 -2Z" fill="#24407a"/><path d="M-24 14Q0 24 24 14L20 22Q0 28 -20 22Z" fill="#14161a"/><circle cy="4" r="5" fill="#ffd54a"/></g>', 14, 15.8)
    for i in range(4): num(A, i + 1, 24 + 32 * i, 22, *W[i])
    A.steps(W); A.save()

def aggressive_driver():
    A = Anim('aggressive-driver', 640, 250, 13); T = A.dur; W = [(0, 4.2), (4.2, 9), (9, 13)]; A.add(road(250, 48, 226, ((60, 18, 11), (330, 20, 10), (560, 18, 11)))); dash_scroll(A, 'M0 137H640', lambda t: 50 * 46 * t / T, [0, T], AMBER, 5, (30, 20))
    gx = lambda t: 400 - 60 * (ramp(t, 4.3, 5.6) - ramp(t, 9.2, 11)); gy = lambda t: 178 + 18 * (ramp(t, 4.3, 5.4) - ramp(t, 9.2, 10.6)); gt = [0] + [4.3 + .13 * z for z in range(11)] + [9.2 + .15 * z for z in range(13)]
    rx = pace([(0, -60), (1.8, 285), (2.6, 318), (3.4, 300), (4.4, 316), (5.4, 270), (7.2, 420), (8.8, 740), (T, 740)]); ry = lambda t: 178 + 7 * math.sin(4 * t) * ramp(t, 1, 1.6) * (1 - ramp(t, 4, 4.6)) - 86 * ramp(t, 4.9, 6.1); rt = [.12 * z for z in range(75)]
    hd = lambda t: .01 + math.degrees(math.atan2(ry(t + .05) - ry(t - .05), 14))
    k = len(A.body); flashing(A, '<path d="M30 -13L96 -26V26L30 13Z" fill="#fff3b0" opacity=".75"/>', blink(1.8, 4.6, .22, .45), '1'); A.add(car(RED)); group(A, k, lambda t: {'transform': at(rx(t), ry(t), max(-25, min(25, hd(t))))}, {'transform': at(318, 178)}, rt)
    A.move(car(GREEN), lambda t: {'transform': at(gx(t), gy(t))}, {'transform': at(400, 178)}, gt)
    show(A, f'<path d="M300 118q-8 -12 0 -24M286 124q-14 -18 0 -36M330 118q8 -12 0 -24M344 124q14 -18 0 -36" fill="none" stroke="{NO}" stroke-width="5" stroke-linecap="round"/>', 1.8, 4.3, '1')
    show(A, f'<path d="M392 8H484Q494 8 494 18V44Q494 54 484 54H440L424 70L424 54H392Q382 54 382 44V18Q382 8 392 8Z" fill="#fff" stroke="{NO}" stroke-width="4"/>' + word(438, 40, '#!?*', 24, NO), 6.3, 8.6); tick(A, True, 338, 156, 5.7, 8.9); tick(A, True, 400, 137, 10.6, T - .1)
    for i in range(3): num(A, i + 1, 24 + 32 * i, 22, *W[i])
    A.steps(W); A.save()

def rules_and_safety():
    global MAIN; keep, MAIN = MAIN, '#0d6a54'
    flashing_lights(); painted_marks(); left_turn(); high_beams(); breakdown(); emergency()
    MAIN = '#2a62a3'; taking_in(); drunk_driver(); aggressive_driver(); MAIN = keep

if __name__ == '__main__':
    four_stroke(); four_stroke(diesel=True); two_stroke(); flywheel(); petrol_path(); diesel_path(); water_cooling(); oil_path(); car_systems();
    camshaft(); piston_rings(); turbocharger(); carburettor(); air_filters(); radiator_cap(); air_cooling(); overheating(); dipstick()
    car_systems_more()
    car_systems_last(); rules_and_safety()
    both_lines(); crosswalk(); dashed(); solid(); one_way(); island(); vehicle_lights(); pedestrian_lights(); police_all()
