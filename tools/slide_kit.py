"""Parts for the slide pictures (tools/draw_slides.py): people, vehicles, street furniture and simple movements.

A picture is 480×480. Colours that follow the course use the page's own --brand colours. Every movement is a short
CSS loop on a group whose origin is its own (0, 0): put(x, y, turn(...)) turns around that point."""
import math
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / 'anim'
B, BD, BT = 'var(--brand)', 'var(--brand-dark)', 'var(--brand-tint)'
INK, ROAD, AMBER, RED, OK, BLUE, WHITE = '#1b2026', '#2a3037', '#f2b111', '#d8322a', '#1f9d55', '#3b7dd8', '#ffffff'
STEEL, MID, DARK, PALE, GLASS = '#aeb6bd', '#7b858e', '#454d55', '#e4e8eb', '#dcebf3'
GRASS, LEAF, LEAF2, SKY, SAND = '#bfdcb4', '#8fc48b', '#a9d3a3', '#d8ebf5', '#efe3c8'
SKIN, SKIN2, HAIR = '#8a5a3c', '#6f452c', '#241a15'

class Pic:
    now = None
    def __init__(self, name): self.name, self.css, self.n = 'sl-' + name, [], 0; Pic.now = self
    def key(self, frames, dur, how='ease-in-out', delay=0):
        self.n += 1; c = f'{self.name}-{self.n}'
        self.css.append(f'.{c}{{animation:{c} {dur}s {how} {-delay if delay else 0}s infinite}}@keyframes {c}{{{frames}}}')
        return c
    def save(self, body):
        s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 480" role="img"><style>{"".join(self.css)}</style>{body}</svg>'
        (OUT / f'{self.name}.svg').write_text(s + '\n')

def g(cls, inner, still=''): return f'<g class="{cls}"{still}>{inner}</g>'
def put(x, y, inner, s=1, r=0): return f'<g transform="translate({x} {y})' + (f' rotate({r})' if r else '') + (f' scale({s})' if s != 1 else '') + f'">{inner}</g>'
def flip(inner): return f'<g transform="scale(-1 1)">{inner}</g>'
K = lambda *a, **k: Pic.now.key(*a, **k)
def turn(inner, dur=4, way=1): return g(K(f'to{{transform:rotate({360 * way}deg)}}', dur, 'linear'), inner)
def sway(inner, a, b, dur=3, delay=0): return g(K(f'0%,100%{{transform:rotate({a}deg)}}50%{{transform:rotate({b}deg)}}', dur, delay=delay), inner)
def bob(inner, dx, dy, dur=2.4, delay=0): return g(K(f'50%{{transform:translate({dx}px,{dy}px)}}', dur, delay=delay), inner)
def pulse(inner, s=1.08, dur=2, delay=0): return g(K(f'50%{{transform:scale({s})}}', dur, delay=delay), inner)
def blink(inner, dur=1.2, delay=0, low=.12): return g(K(f'0%,45%{{opacity:1}}55%,95%{{opacity:{low}}}', dur, delay=delay), inner)
def path(inner, stops, dur, how='ease-in-out', delay=0):
    """stops: (percent, 'transform text'[, opacity])"""
    return g(K(''.join(f'{p[0]}%{{transform:{p[1]}' + (f';opacity:{p[2]}' if len(p) > 2 else '') + '}' for p in stops), dur, how, delay), inner)
def t(x=0, y=0, r=0, s=1): return f'translate({x}px,{y}px) rotate({r}deg) scale({s})'
def seen(inner, a, b, dur):
    """visible from percent a to b of the loop, popping in"""
    e = min(100, b + 4)
    return g(K((f'0%,{max(0, a - .1)}%{{opacity:0;transform:scale(.6)}}' if a else '') + f'{a + (4 if a else 0)}%,{b}%{{opacity:1;transform:scale(1)}}' + (f'{e}%,100%{{opacity:0;transform:scale(.6)}}' if b < 100 else ''), dur), inner)
def flow(d, col, w=6, dash='14 16', dur=1.2, way=-1): 
    n = sum(float(x) for x in dash.split()); c = K(f'to{{stroke-dashoffset:{f(n * 2 * way)}}}', dur, 'linear')
    return f'<path class="{c}" d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}" stroke-linecap="round" stroke-linejoin="round"/>'
def f(v): return f'{v:.1f}'.rstrip('0').rstrip('.')
def line(d, col=INK, w=6, more=''): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {more}/>'
def fill(d, col, more=''): return f'<path d="{d}" fill="{col}" {more}/>'
def rect(x, y, w, h, col, r=0, more=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{col}" {more}/>'
def ball(x, y, r, col, more=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}" {more}/>'
def word(x, y, s, size=24, col=INK, w=800): return f'<text x="{x}" y="{y}" font-family="Guide,sans-serif" font-size="{size}" font-weight="{w}" text-anchor="middle" fill="{col}">{s}</text>'

# ── grounds ──
def disc(): return ball(240, 240, 232, WHITE)
def scene(inner, sky=SKY):
    n = Pic.now.name
    return f'<clipPath id="{n}-c"><rect width="480" height="480" rx="34"/></clipPath><g clip-path="url(#{n}-c)"><rect width="480" height="480" fill="{sky}"/>{inner}</g>'
def cloud(x, y, s=1, dur=9, col=WHITE): return put(x, y, bob(f'<path d="M-46 14Q-60 14-60 0-58-14-42-14-38-36-14-34 4-46 20-28 42-30 44-8 60-6 58 8 56 16 42 16Z" fill="{col}"/>', 26, 0, dur), s)
def sun(x, y, r=30): return put(x, y, turn(''.join(f'<path d="M0 {-r - 10}V{-r - 22}" stroke="{AMBER}" stroke-width="7" stroke-linecap="round" transform="rotate({a})"/>' for a in range(0, 360, 45)), 24) + ball(0, 0, r, AMBER))
def hills(y=300): return fill(f'M0 {y}Q80 {y - 80} 180 {y - 20}T360 {y - 40}T520 {y - 10}V480H0Z', LEAF2) + fill(f'M0 {y + 30}Q120 {y - 30} 260 {y + 14}T500 {y}V480H0Z', GRASS)
def street(y=350, h=100, way=0):
    """a road seen from the side, with moving dashes when the traffic stays in place"""
    d = f'M-60 {y + h // 2}H560'
    return rect(0, y - 12, 480, 12, '#e6dfd0') + rect(0, y, 480, h, ROAD) + (flow(d, AMBER, 6, '36 26', 1.1, way) if way else line(d, AMBER, 6, 'stroke-dasharray="36 26"')) + rect(0, y + h, 480, 480, '#e6dfd0')
def town(y=350, cols=('#c9d3da', '#d9c8b4', '#b9c9c2', '#d5cfe0')):
    out = ''
    for i, (x, w, h) in enumerate(((0, 78, 150), (84, 62, 210), (152, 92, 120), (250, 70, 190), (326, 60, 140), (392, 92, 230))):
        out += rect(x, y - h, w, h, cols[i % 4], 4) + ''.join(rect(x + 12 + a * 22, y - h + 16 + b * 30, 12, 16, '#fff', 2, 'opacity=".75"') for a in range((w - 14) // 22) for b in range((h - 20) // 30))
    return out
def tree(x, y, s=1): return put(x, y, rect(-5, -40, 10, 40, '#8a6a4a') + sway(ball(0, -62, 34, LEAF) + ball(-11, -72, 17, LEAF2), -2, 2, 4), s)

# ── vehicles, facing right, origin on the ground in the middle ──
def tyre(r, dur=1.1, col='#d9dee2'):
    w = ball(0, 0, r, INK) + ball(0, 0, r * .6, col) + ''.join(f'<path d="M0 {-r * .16}V{-r * .52}" stroke="{MID}" stroke-width="{r * .16:.1f}" stroke-linecap="round" transform="rotate({a})"/>' for a in range(0, 360, 72)) + ball(0, 0, r * .15, DARK)
    return turn(w, dur) if dur else w
def car(col=B, go=1.1, lamp='#fff3b0', stop=False, face=''):
    body = (fill('M-124-32Q-124-62-94-66L-60-70-28-104Q-20-112-6-112H42Q56-112 66-102L96-70 116-64Q128-60 128-44V-30Q128-20 116-20H-112Q-124-20-124-32Z', col)
            + fill('M-44-72-18-98Q-14-102-8-102H8V-72ZM18-72V-102H40Q50-102 56-96L78-72Z', GLASS) + face
            + line('M13-70V-28M-46-52H-34M24-52H36', '#00000033', 3.5) + fill('M-124-34H128V-28Q126-20 116-20H-112Q-122-20-124-30Z', '#00000026')
            + rect(114, -58, 14, 13, lamp, 4) + rect(-125, -56, 11, 15, '#ff5a4a' if stop else '#c23a30', 3))
    return body + put(-70, -24, tyre(24, go)) + put(76, -24, tyre(24, go))
def head(x, y, r=13, skin=SKIN): return ball(x, y, r, skin) + fill(f'M{x - r} {y - 1}A{r} {r} 0 0 1 {x + r} {y - 1}Q{x + r * .4} {y - r * .7} {x - r * .2} {y - r * .45}T{x - r} {y - 1}Z', HAIR)
def driver(shirt='#f08a3c'): return rect(24, -84, 26, 14, shirt, 6) + head(38, -90, 9)
def minibus(go=1.1):
    """the blue and white minibus taxi"""
    b = (fill('M-140-30V-128Q-140-146-122-146H78Q96-146 104-132L132-84Q140-78 140-64V-30Q140-20 130-20H-130Q-140-20-140-30Z', '#f7f9fa') + fill('M-140-76H137Q140-70 140-64V-30Q140-20 130-20H-130Q-140-20-140-30Z', '#2f6fc4')
         + ''.join(rect(x, -132, 46, 42, GLASS, 5) for x in (-130, -76, -22)) + fill('M34-132H76Q86-132 92-122L112-90H34Z', GLASS) + line('M-28-140V-26M30-140V-26', '#00000026', 3) + rect(126, -62, 14, 14, '#fff3b0', 4) + rect(-141, -64, 9, 18, '#c23a30', 3))
    return b + head(-106, -104, 11) + head(-50, -104, 11, SKIN2) + head(60, -104, 11) + put(-82, -24, tyre(25, go)) + put(84, -24, tyre(25, go))
def lorry(col=B, go=1.2, load=''):
    b = rect(-170, -44, 232, 16, DARK, 4) + (load or rect(-168, -150, 224, 108, '#dfe3e6', 6) + line('M-112-146V-46M-56-146V-46M0-146V-46', '#b9c0c6', 4))
    b += fill('M66-28V-126Q66-136 76-136H116Q126-136 130-128L148-86Q154-80 154-68V-28Z', col) + fill('M80-122H112Q118-122 121-116L134-86H80Z', GLASS) + rect(142, -56, 13, 14, '#fff3b0', 4)
    return b + ''.join(put(x, -26, tyre(27, go)) for x in (-122, -58, 108))
def ambulance(go=.9):
    b = (fill('M-130-30V-130Q-130-140-120-140H44Q54-140 62-130L92-86 124-76Q134-72 134-58V-30Q134-20 124-20H-120Q-130-20-130-30Z', '#fff') + rect(-130, -76, 264, 16, RED) + fill('M50-124 78-86H22V-128H44Q48-128 50-124Z', GLASS)
         + put(-60, -106, rect(-7, -20, 14, 40, RED, 3) + rect(-20, -7, 40, 14, RED, 3)) + rect(120, -56, 14, 13, '#fff3b0', 4) + line('M-130-30V-130Q-130-140-120-140H44Q54-140 62-130L92-86 124-76Q134-72 134-58V-30', '#c6ccd1', 3))
    return b + rect(4, -156, 40, 16, DARK, 5) + blink(rect(6, -160, 17, 15, '#ff3b30', 5), .7) + blink(rect(26, -160, 17, 15, '#2f7bff', 5), .7, .35) + put(-76, -24, tyre(24, go)) + put(80, -24, tyre(24, go))

# ── people: standing, origin between the feet, about 150 high ──
def person(shirt=B, trousers='#33414e', skin=SKIN, wave='', still=True, hold='', hair=True):
    arm = lambda s: f'<path d="M{s * 17}-96Q{s * 28}-78 {s * 24}-58" fill="none" stroke="{shirt}" stroke-width="13" stroke-linecap="round"/>' + ball(s * 24, -53, 6.5, skin)
    up = put(17, -96, sway(line('M0 0Q18-14 22-38', shirt, 13) + ball(23, -46, 7, skin), -8, 16, 1.1)) if wave else arm(1)
    return (line('M-9-50V-8M9-50V-8', trousers, 15) + line('M-10-4H-15M10-4H15', INK, 9) + arm(-1) + up + fill('M-20-92Q-20-108-6-108H6Q20-108 20-92L18-46H-18Z', shirt)
            + rect(-5, -116, 10, 12, skin) + (head(0, -128, 16, skin) if hair else ball(0, -128, 16, skin)) + hold)
def walker(shirt=B, trousers='#33414e', skin=SKIN, dur=1, bag=''):
    leg = lambda d: put(0, -52, sway(line('M0 0V44H7', trousers if d else '#28343f', 14), 24, -24, dur, d * dur / 2))
    arm = lambda d: put(0, -96, sway(line('M0 0V34', shirt, 12) + ball(0, 40, 6.5, skin), -26, 26, dur, d * dur / 2))
    return bob(arm(1) + leg(0) + leg(1) + rect(-13, -106, 26, 62, shirt, 12) + bag + arm(0) + rect(-5, -114, 9, 12, skin) + head(0, -126, 15, skin), 0, -4, dur / 2)

# ── street furniture and signs ──
def post(h=150): return rect(-5, -h, 10, h, STEEL)
def tri(r=44, inner=''): return fill(f'M0 {-r}L{r * .95:.0f} {r * .64:.0f}H{-r * .95:.0f}Z', WHITE, f'stroke="{RED}" stroke-width="{r * .2:.0f}" stroke-linejoin="round"') + inner
def ring(r=44, inner='', col=RED): return ball(0, 0, r, WHITE, f'stroke="{col}" stroke-width="{r * .22:.0f}"') + inner
def bar(r=44): return line(f'M{-r * .68:.0f} {-r * .68:.0f}L{r * .68:.0f} {r * .68:.0f}', RED, r * .2)
def forbid(r, inner): return ball(0, 0, r, WHITE) + inner + ball(0, 0, r, 'none', f'stroke="{RED}" stroke-width="{r * .2:.0f}"') + bar(r)
def lights(on=None, s=1):
    cyc = lambda k: {'r': [(0, 40), (92, 100)], 'y': [(40, 52), (82, 92)], 'g': [(52, 82)]}[k]
    out = rect(-34, -200, 68, 176, '#1d2126', 16, 'stroke="#fff" stroke-width="5"') + rect(-6, -24, 12, 200, MID)
    for k, y, c in (('r', -168, '#ff4b3e'), ('y', -112, '#ffc527'), ('g', -56, '#35d07f')):
        out += ball(0, y, 21, '#3a424a')
        if on == k: out += blink(ball(0, y, 21, c) + ball(0, y, 32, c, 'opacity=".25"'), 1)
        elif on is None:
            fr = ''.join(f'{a}%,{b}%{{opacity:1}}{min(100, b + .1)}%{{opacity:0}}' for a, b in cyc(k)); fr = ('' if cyc(k)[0][0] == 0 else f'0%,{cyc(k)[0][0] - .1}%{{opacity:0}}') + ''.join((f'{a - .1}%{{opacity:0}}' if a and i else '') + f'{a}%,{b}%{{opacity:1}}' + (f'{b + .1}%{{opacity:0}}' if b < 100 else '') for i, (a, b) in enumerate(cyc(k))) + ('' if cyc(k)[-1][1] == 100 else '100%{opacity:0}')
            out += g(K(fr, 9, 'linear'), ball(0, y, 21, c) + ball(0, y, 32, c, 'opacity=".25"'))
    return out
def tick(ok=True, r=26): return ball(0, 0, r, OK if ok else RED, 'stroke="#fff" stroke-width="5"') + line(f'M{-r * .45:.0f} 0 {-r * .12:.0f} {r * .38:.0f} {r * .48:.0f} {-r * .36:.0f}' if ok else f'M{-r * .36:.0f} {-r * .36:.0f}L{r * .36:.0f} {r * .36:.0f}M{r * .36:.0f} {-r * .36:.0f}L{-r * .36:.0f} {r * .36:.0f}', WHITE, r * .22)
def bubble(r, inner, col=WHITE): return ball(0, 0, r, col, 'stroke="#1b202618" stroke-width="3"') + inner
def clock(r=60, dur=6):
    return ball(0, 0, r, WHITE, f'stroke="{B}" stroke-width="{r * .16:.0f}"') + ''.join(f'<path d="M0 {-r * .74:.0f}V{-r * .62:.0f}" stroke="{INK}" stroke-width="4" stroke-linecap="round" transform="rotate({a})"/>' for a in range(0, 360, 30)) + turn(line(f'M0 0V{-r * .36:.0f}', INK, 8), dur * 12) + turn(line(f'M0 0V{-r * .56:.0f}', B, 5.5), dur) + ball(0, 0, 6, INK)
def gauge(r=120, a=-90, b=60, dur=5, hot=True, mark=''):
    arc = lambda p, q, c: line(f'M{r * .8 * math.sin(math.radians(p)):.0f} {-r * .8 * math.cos(math.radians(p)):.0f}A{r * .8:.0f} {r * .8:.0f} 0 0 1 {r * .8 * math.sin(math.radians(q)):.0f} {-r * .8 * math.cos(math.radians(q)):.0f}', c, r * .12, '')
    return ball(0, 0, r, WHITE, f'stroke="{DARK}" stroke-width="{r * .08:.0f}"') + arc(-110, -30, '#5fb4e6' if hot else OK) + arc(-22, 40, OK if hot else AMBER) + arc(48, 110, RED) + mark + sway(fill(f'M-7 0 0 {-r * .72:.0f} 7 0Z', INK), a, b, dur) + ball(0, 0, r * .1, INK)
def drop(s=1, col='#f0a818'): return fill(f'M0 {-26 * s}Q{20 * s} {-2 * s} {20 * s} {10 * s}A{20 * s} {20 * s} 0 0 1 {-20 * s} {10 * s}Q{-20 * s} {-2 * s} 0 {-26 * s}Z', col) + line(f'M{-9 * s} {12 * s}Q{-8 * s} {20 * s} 0 {21 * s}', '#fff', 3.5 * s, 'opacity=".6"')
def spark(s=1, col='#ffd22e'): return fill('M0-34 9-11 33-14 15 4 28 25 4 16-9 36-11 12-34 8-13-4-22-26-3-13Z', col, f'stroke="#fff" stroke-width="3" transform="scale({s})"')
def cog(r, n, col, hole=.32):
    p = ''
    for i in range(n):
        for k, q in ((-.30, .82), (-.20, 1), (.20, 1), (.30, .82)):
            a = 2 * math.pi * (i + k) / n; p += f'{"L" if p else "M"}{r * q * math.sin(a):.1f} {-r * q * math.cos(a):.1f}'
    return fill(p + 'Z', col) + ball(0, 0, r * .56, '#ffffff33') + ball(0, 0, r * hole, WHITE) + ball(0, 0, r * hole * .5, col)
def wheel(r=70, col=INK):
    """a steering wheel"""
    return ball(0, 0, r, 'none', f'stroke="{col}" stroke-width="{r * .2:.0f}"') + line(f'M{-r * .9:.0f} 0H{r * .9:.0f}M0 0V{r * .9:.0f}', col, r * .17) + ball(0, 0, r * .3, B) + ball(0, 0, r * .12, WHITE)
def heart(s=1, col=RED): return fill('M0 26C-40-2-34-34-14-34-4-34 0-24 0-20 0-24 4-34 14-34 34-34 40-2 0 26Z', col, f'transform="scale({s})"')
def smoke(col, n=4, dur=2.4, dx=-110, up=-50, r=16): return ''.join(path(ball(0, 0, r, col), [(0, t(0, 0, 0, .3), 0), (15, t(dx * .15, up * .1, 0, .6), .9), (100, t(dx, up, 0, 1.9), 0)], dur, 'ease-out', i * dur / n) for i in range(n))
def note(col=B): return ball(-8, 16, 9, col) + line('M0 16V-22L20-16', col, 5.5)
