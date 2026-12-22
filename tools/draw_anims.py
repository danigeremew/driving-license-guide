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
    def move(self, inner, fn, still, times=None, steps=60):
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
        self.add(f'<g class="{c}" {att}>{inner}</g>')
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

# ── Traffic police ───────────────────────────────────────────────────────────
VEST, LINE = '#f5c518', '#3a3f45'
def arm(up, fore, side=1):
    """Arm hanging from (0, 0); up and fore turn the shoulder and the elbow."""
    hand = f'<path d="M-4 0V9Q-4 14 0 14T4 9V0Z" fill="{SKIN}"/><path d="M-1.500 13V22M-4.500 12V20M1.500 13V22M4 11V19M-4 6L-8.500 11" stroke="{SKIN}" stroke-width="2.600" stroke-linecap="round"/>'
    return (f'<path d="M-6 -2Q0 -7 6 -2L5 27H-5Z" fill="#fff" stroke="{LINE}" stroke-width="1.500"/>',
            f'<path d="M-5 -1Q0 -5 5 -1L4.500 23H-4.500Z" fill="#fff" stroke="{LINE}" stroke-width="1.500"/><g transform="translate(0 23)">{hand}</g>')
def officer_body():
    return (f'<ellipse cx="0" cy="102" rx="26" ry="5" fill="#000" opacity=".25"/><path d="M-14 48H14L12 100H2L0 62 -2 100H-12Z" fill="{VEST}" stroke="{LINE}" stroke-width="1.5"/><path d="M-13 99H-2V104H-15ZM2 99H13L15 104H2Z" fill="{INK}"/>'
            f'<path d="M-17 6Q0 -2 17 6L15 50H-15Z" fill="{VEST}" stroke="{LINE}" stroke-width="1.5"/><path d="M0 4V44M-12 17H-4V27H-12ZM4 17H12V27H4Z" fill="none" stroke="{LINE}" stroke-width="1.3"/><rect x="-16" y="42" width="32" height="6" fill="{INK}"/><rect x="-3" y="42" width="6" height="6" fill="#c9ced3"/>'
            f'<path d="M-4 -6H4V4H-4Z" fill="{SKIN}"/><ellipse cy="-14" rx="10" ry="12" fill="{SKIN}"/><path d="M-13 -20Q-14 -33 0 -33T13 -20Z" fill="#fff" stroke="{LINE}" stroke-width="1.5"/><path d="M-12 -22H12L10 -16Q0 -20 -10 -16Z" fill="{INK}"/><path d="M-4 -7Q0 -5 4 -7" stroke="{INK}" stroke-width="1.3" fill="none"/><circle cx="-4" cy="-13" r="1.2" fill="{INK}"/><circle cx="4" cy="-13" r="1.2" fill="{INK}"/>')
def car_back(col, lit):
    return f'<ellipse cy="1" rx="38" ry="5" fill="#000" opacity=".3"/><rect x="-31" y="-10" width="13" height="11" rx="3" fill="{INK}"/><rect x="18" y="-10" width="13" height="11" rx="3" fill="{INK}"/><path d="M-34 -8V-26Q-34 -32 -28 -33L-21 -50Q-20 -53 -16 -53H16Q20 -53 21 -50L28 -33Q34 -32 34 -26V-8Z" fill="{col}"/><path d="M-22 -34 -17 -48H17L22 -34Z" fill="#dcebf3"/><rect x="-11" y="-20" width="22" height="7" rx="1.5" fill="#fff"/><path d="M-31 -27H-20V-20H-31ZM20 -27H31V-20H20Z" fill="{lit}"/>'

def police_1():
    """Officer faces the driver, left arm up with the open hand forward: traffic from the front stops."""
    A = Anim('police-1', 360, 250, 6.5); X, Y = 180, 58
    A.add(f'<rect width="360" height="250" rx="10" fill="#dff0f7"/><path d="M0 92H360V250H0Z" fill="#cfe3c8"/><path d="M0 104H360V146H0Z" fill="{ASPHALT}"/><path d="M126 144H234L352 250H8Z" fill="{ASPHALT}"/><path d="M180 176V188M180 200V216M180 230V250" stroke="{AMBER}" stroke-width="5"/><path d="M182 170H263" stroke="#fff" stroke-width="7"/><path d="M0 124H60M84 124H130M230 124H276M300 124H360" stroke="#fff" stroke-width="3" opacity=".7"/>')
    up = lambda t: ramp(t, .9, 1.6) - ramp(t, 6.05, 6.4)
    a, b = arm(0, 0); ts = [.9 + .7 * i / 10 for i in range(11)] + [6.05 + .35 * i / 5 for i in range(6)]
    A.add(f'<g transform="translate({X} {Y})"><g transform="translate(-17 9) rotate(7)">{a}<g transform="translate(0 27)">{b}</g></g>')
    A.add('<g transform="translate(17 9)">')
    A.n += 2; o, i = f'{A.name}-{A.n - 1}', f'{A.name}-{A.n}'
    key = lambda c, F: f'.{c}{{animation:{c} {A.dur}s linear infinite}}@keyframes {c}{{' + ''.join(f'{f(t / A.dur * 100)}%{{transform:{F(t)}}}' for t in sorted({0, A.dur, *ts})) + '}'
    A.css += [key(o, lambda t: f'rotate({f(-7 - 118 * up(t))}deg)'), key(i, lambda t: f'translate(0,27px) rotate({f(-50 * up(t))}deg)')]
    A.add(f'<g class="{o}" transform="rotate(-125)">{a}<g class="{i}" transform="translate(0 27) rotate(-50)">{b}</g></g></g>{officer_body()}</g>')
    # the car comes from the front and stops at the line
    k = lambda t: 1 - (1 - min(1, t / 2.9)) ** 2                    # slows down smoothly
    pos = lambda t: at(292 - 62 * k(t), 268 - 82 * k(t), 0, 1.5 - .72 * k(t))
    ts = [2.9 * j / 24 for j in range(25)] + [5.7, 6.1]
    op = lambda t: f(1 - ramp(t, 5.7, 6.1))
    A.move(car_back('#3b7dd8', '#8e1f1a'), lambda t: {'transform': pos(t), 'opacity': op(t)}, {'transform': pos(3)}, ts)
    lamps = '<path d="M-32 -28H-19V-19H-32ZM19 -28H32V-19H19Z" fill="#ff4a3d" stroke="#ffb3ab" stroke-width="2.5"/>'
    A.move(lamps, lambda t: {'transform': pos(t), 'opacity': f(min(ramp(t, 1.4, 1.6), 1 - ramp(t, 5.7, 6.1)))}, {'transform': pos(3)}, ts + [1.4, 1.6])
    A.save()

four_stroke(); both_lines(); police_1()
