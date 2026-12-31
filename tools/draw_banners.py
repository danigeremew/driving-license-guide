#!/usr/bin/env python3
"""Draw the course cover banners (anim/banner-<course>.svg). Each scene stands on the cover's road:
the ground line is the bottom of the picture. Looping motion, still picture for print. Stdlib only."""
import math
from draw_anims import Anim, at, fade, ramp, f
import car3d as C, draw_cars as K               # the see-through car of the lessons, used by rules()

W, H = 600, 420
ASPHALT, AMBER, INK, RED, BLUE, GREEN = '#2a3037', '#f2b111', '#1b2026', '#e0222b', '#0a74c2', '#1f9d55'
SHADE = '<g fill="#fff" opacity=".10"><circle cx="330" cy="210" r="190"/></g>'
def post(x, top): return f'<rect x="{x - 6}" y="{top}" width="12" height="{H - top}" fill="#c9d0d6"/><rect x="{x + 1}" y="{top}" width="5" height="{H - top}" fill="#9aa3ab"/>'
def hills(): return '<path d="M20 420Q120 300 230 420ZM150 420Q330 270 520 420ZM420 420Q520 320 600 420Z" fill="#fff" opacity=".13"/>'
def cloud(A, x, y, s, k):
    A.move(f'<path d="M0 26a18 18 0 0 1 18-18 26 26 0 0 1 48-2 18 18 0 0 1 6 36H14A14 14 0 0 1 0 26Z" fill="#fff" opacity=".55"/>',
           lambda t: {'transform': at(x + k * (1 - abs(2 * t / A.dur - 1)), y, 0, s)}, {'transform': at(x, y, 0, s)}, steps=24)
def wheel(A, x, y, r, turns=3):
    A.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/><circle cx="{x}" cy="{y}" r="{r * .58:.0f}" fill="#d9dee2"/>')
    A.move(f'<path d="M-{r * .5:.0f} 0H{r * .5:.0f}M0 -{r * .5:.0f}V{r * .5:.0f}" stroke="#7b858e" stroke-width="5" stroke-linecap="round"/><circle r="{r * .16:.0f}" fill="#454d55"/>',
           lambda t: {'transform': at(x, y, t / A.dur * 360 * turns)}, {'transform': at(x, y)}, [0, A.dur])
def side_car(A, x, col, s=1, turns=4):
    """Side view, facing right, wheels on the ground. 240 wide at s=1."""
    y = H - 30 * s
    A.add(f'<g transform="translate({x} {f(y)}) scale({s})"><path d="M0-18Q2-46 34-50L68-88Q74-96 88-96H146Q160-96 170-84L196-52 222-46Q240-42 240-22V-4Q240 4 230 4H10Q0 4 0-6Z" fill="{col}"/>'
          '<path d="M80-84 56-52H112V-84ZM124-84V-52H178L156-80Q152-84 144-84Z" fill="#dcebf3"/><rect x="228" y="-34" width="12" height="12" rx="3" fill="#fff3b0"/><rect x="0" y="-34" width="9" height="14" rx="3" fill="#d8322a"/></g>')
    for wx in (52, 188): wheel(A, x + wx * s, y, 28 * s, turns)
def tri(cx, cy, r): return f'<path d="M{cx} {cy - r}L{cx + r * .96:.0f} {cy + r * .66:.0f}H{cx - r * .96:.0f}Z" fill="#fff" stroke="{RED}" stroke-width="{r * .17:.0f}" stroke-linejoin="round"/>'
def light(A, x, top, on):
    A.add(post(x, top + 150) + f'<rect x="{x - 36}" y="{top}" width="72" height="170" rx="18" fill="{INK}" stroke="#fff" stroke-width="4"/>')
    for i, col in enumerate((RED, AMBER, GREEN)):
        cy = top + 34 + i * 51
        A.add(f'<circle cx="{x}" cy="{cy}" r="21" fill="#3a4149"/>')
        A.move(f'<circle cx="{x}" cy="{cy}" r="21" fill="{col}"/><circle cx="{x}" cy="{cy}" r="29" fill="{col}" opacity=".25"/>',
               lambda t, i=i: {'opacity': f(1 if on(t) == i else 0)}, {'opacity': '1' if i == 0 else '0'}, steps=80)

def signs():
    A = Anim('banner-signs', W, H, 8); A.add(SHADE + hills()); cloud(A, 80, 50, 1.1, 40); cloud(A, 430, 20, .8, -30)
    A.add('<g transform="translate(168 118) scale(.72)">')   # low and to the right, clear of the title
    A.add(post(110, 190) + tri(110, 150, 72) + f'<path d="M110 122V182M84 152H136" stroke="{INK}" stroke-width="13"/>')
    A.add(post(275, 150) + f'<circle cx="275" cy="120" r="66" fill="#fff" stroke="{RED}" stroke-width="15"/><text x="275" y="141" font-family="Arial,sans-serif" font-size="60" font-weight="700" text-anchor="middle" fill="{INK}">30</text>')
    A.add(post(435, 215) + f'<circle cx="435" cy="180" r="62" fill="{BLUE}" stroke="#fff" stroke-width="5"/><path d="M435 135 466 172H447V224H423V172H404Z" fill="#fff"/>')
    A.add(post(540, 270) + f'<rect x="490" y="220" width="100" height="84" rx="10" fill="{BLUE}" stroke="#fff" stroke-width="4"/><path d="M540 228 582 296H498Z" fill="#fff"/><g stroke="{INK}" stroke-width="6" stroke-linecap="round" fill="none"><path d="M541 254 537 270 527 286M537 270 550 278 552 290M541 256 553 268M540 256 529 270"/></g><circle cx="543" cy="245" r="6" fill="{INK}"/></g>')
    return A

def rules():
    """Red: the car waits behind the line and a person crosses. Green: the car drives on, and the next one stops at red.
    Drawn twice as large and scaled down, so that the lines of the car stay fine."""
    T = 12; A = Anim('banner-rules', W, H, T); A.add(SHADE); cloud(A, 60, 40, 1, 36); cloud(A, 420, 18, .8, -30)
    C.DIST, C.FOC, C.TX, C.TZ, C.OX, C.OY = 17, 122 * 17, 1.35, .5, 612, 520; C.LINE, C.SOFT = '#59636c', '#a3802a'
    x0, x1, n, g = -2.5, 5.0, 1.75, .22; top = lambda m: C.poly([(x0 - m, -n - m, 0), (x1 + m, -n - m, 0), (x1 + m, n + m, 0), (x0 - m, n + m, 0)])
    side = C.poly([(x0 - g, -n - g, 0), (x0 - g, n + g, 0), (x1 + g, n + g, 0), (x1 + g, n + g, -.22), (x0 - g, n + g, -.22), (x0 - g, -n - g, -.22)])
    A.add(f'<g transform="scale(.5)"><path d="{side}" fill="#8e99a3" stroke="#8e99a3" stroke-width="6" stroke-linejoin="round"/><path d="{top(g)}" fill="#dfe5e9" stroke="#dfe5e9" stroke-width="6" stroke-linejoin="round"/><path d="{top(0)}" fill="#353d46"/>')
    bar = lambda a, b, c, d: f'<path d="{C.poly([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)])}" fill="#fff"/>'
    A.add(''.join(bar(-1.95, -.75, -1.68 + .505 * k, -1.41 + .505 * k) for k in range(7)) + bar(-.42, -.28, -1.65, 1.65))
    # the light on the far kerb, at the stop line
    on = lambda t: 0 if t < 6 or t >= 10 else 2 if t < 9 else 1; p, q = C.P(-.35, -1.9, 0), C.P(-.35, -1.9, 2.3)
    A.add(f'<path d="M{C.F(p)}L{C.F(q)}" stroke="#c9d0d6" stroke-width="15" stroke-linecap="round"/><rect x="{q[0] - 48:.0f}" y="{q[1] - 236:.0f}" width="96" height="246" rx="26" fill="{INK}" stroke="#fff" stroke-width="7"/>')
    for i, col in enumerate((RED, AMBER, GREEN)):
        cx, cy = q[0], q[1] - 190 + 77 * i; A.add(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="31" fill="#3a4149"/>')
        A.move(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="54" fill="{col}" opacity=".35"/><circle cx="{cx:.0f}" cy="{cy:.0f}" r="31" fill="{col}"/><circle cx="{cx - 10:.0f}" cy="{cy - 10:.0f}" r="8" fill="#fff" opacity=".6"/>', lambda t, i=i: {'opacity': f(1 if on(t) == i else 0)}, {'opacity': '1' if i == 0 else '0'}, [0, 5.98, 6, 8.98, 9, 9.98, 10])
    # the car waits, drives on at green, and the next one rolls up to the line
    go = lambda t: 0 if t <= 6.5 else -3.4 * ((t - 6.5) / 2) ** 2 if t < 8.5 else -3.4 if t < 8.8 else 1.1 * (1 - ramp(t, 9, 11.2))
    see = lambda t: 1 - ramp(t, 7.7, 8.4) + ramp(t, 8.9, 9.6); mv = [0, 6.5] + [6.5 + .2 * k for k in range(1, 11)] + [8.78, 8.8] + [9 + .2 * k for k in range(12)]
    a, b = C.P(0, 0, 0), C.P(1, 0, 0); k0 = len(A.body); K.D.MAIN = '#0d6a54'
    A.add(C.car().replace('#e6e9ec', 'rgba(0,0,0,.28)').replace('#fbfcfd', '#ffd65f').replace('#f1f3f6', '#f6b91c').replace('fill-opacity=".78"', ''))
    for x in (C.FX, C.RX): K.rolling(A, x, lambda t: go(t) / .325 * 57.3, mv)
    body = ''.join(A.body[k0:]); del A.body[k0:]
    A.move(body, lambda t: {'transform': at((b[0] - a[0]) * go(t), (b[1] - a[1]) * go(t)), 'opacity': f(see(t))}, {'transform': at(0, 0), 'opacity': '1'}, mv + [7.7, 8.05, 8.4, 8.9, 9.25, 9.6])
    # a person walks over the crossing while the car waits (nearer to us than the car, so drawn after it)
    w0, w1 = C.P(-1.35, -1.95, 0), C.P(-1.35, 1.95, 0); walk = lambda t: max(0, min(1, (t - .3) / 4.9)); swing = lambda y, d: lambda t: {'transform': f'translate(0px,{y}px) rotate({f(d * math.sin(2 * math.pi * t))}deg)'}
    leg = lambda d, c: K.spin(A, f'<path d="M0 0L3 52L2 104" fill="none" stroke="{c}" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"/><path d="M-4 112H22" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>', swing(-118, 24 * d), 1)
    arm = lambda d, c: K.spin(A, f'<path d="M0 0L4 66" stroke="{c}" stroke-width="17" stroke-linecap="round"/><circle cx="5" cy="76" r="10" fill="#8a5a3c"/>', swing(-204, -26 * d), 1)
    who = arm(-1, '#c9572f') + leg(-1, '#243447') + leg(1, '#2f4560') + f'<rect x="-25" y="-222" width="50" height="112" rx="22" fill="#e8743b"/><circle cy="-250" r="28" fill="#8a5a3c"/><path d="M-29 -250A29 29 0 0 1 29 -252Q8 -262 -8 -256Q-20 -252 -29 -250Z" fill="{INK}"/>' + arm(1, '#f08a52')
    A.move(f'<ellipse rx="44" ry="15" fill="#000" opacity=".25"/>{who}', lambda t: {'transform': at(w0[0] + (w1[0] - w0[0]) * walk(t), w0[1] + (w1[1] - w0[1]) * walk(t)), 'opacity': f(ramp(t, 0, .5) * (1 - ramp(t, 5.0, 5.5)))}, {'transform': at((w0[0] + w1[0]) / 2, (w0[1] + w1[1]) / 2), 'opacity': '1'}, [0, .25, .3, .5, 5.0, 5.2, 5.5])
    A.add('</g>')
    return A

def safety():
    A = Anim('banner-safety', W, H, 8); A.add(SHADE + hills()); cloud(A, 70, 60, 1, 40); cloud(A, 450, 40, .8, -30)
    side_car(A, 16, '#e8edf0', .86); side_car(A, 372, AMBER, .86)
    # the safe gap between the two cars
    for i in range(3):
        A.move('<path d="M0-24Q18 0 0 24" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>',
               lambda t, i=i: {'transform': at(240 + 38 * i, 372), 'opacity': f(.25 + .75 * fade((t - i * .3) % 2, 0, 1, .4))}, {'transform': at(240 + 38 * i, 372), 'opacity': '1'}, steps=90)
    A.move(f'<path d="M0-96 82-66V0C82 52 44 86 0 100C-44 86-82 52-82 0V-66Z" fill="{GREEN}" stroke="#fff" stroke-width="10" stroke-linejoin="round"/><path d="M-38 2-10 32 42-28" fill="none" stroke="#fff" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>',
           lambda t: {'transform': at(300, 170, 0, 1 + .05 * (1 - abs((t % 4) / 2 - 1)))}, {'transform': at(300, 170)}, steps=40)
    return A

def engine():
    A = Anim('banner-engine', W, H, 8); A.add(SHADE)
    import math
    def gear(x, y, r, n, col, turn):
        teeth = ''.join(f'<rect x="-9" y="-{r + 13}" width="18" height="22" rx="3" transform="rotate({360 * i / n:.1f})"/>' for i in range(n))
        A.move(f'<g fill="{col}">{teeth}<circle r="{r}"/></g><circle r="{r * .42:.0f}" fill="#fff"/><circle r="{r * .18:.0f}" fill="{ASPHALT}"/>',
               lambda t: {'transform': at(x, y, turn * t / A.dur * 360 / n)}, {'transform': at(x, y)}, [0, A.dur])
    gear(96, 190, 52, 10, AMBER, 4); gear(108, 330, 62, 12, '#c9d0d6', -4)
    # engine block with four cylinders
    A.add('<rect x="208" y="150" width="340" height="250" rx="18" fill="#c9d0d6"/><rect x="236" y="104" width="284" height="60" rx="14" fill="#9aa3ab"/><rect x="208" y="372" width="340" height="48" rx="10" fill="#7b858e"/>')
    A.add(f'<rect x="262" y="76" width="66" height="30" rx="8" fill="{INK}"/><rect x="228" y="320" width="300" height="16" rx="8" fill="#7b858e"/>')
    for i, phase in enumerate((0, .5, .5, 0)):
        x = 232 + i * 76
        A.add(f'<rect x="{x}" y="178" width="64" height="146" rx="6" fill="{INK}"/>')
        y = lambda t, p=phase: 214 + 30 * math.cos(2 * math.pi * (t / 2 + p))
        A.move(f'<rect x="-6" y="30" width="12" height="70" fill="#e4e8eb"/><rect x="-28" y="0" width="56" height="40" rx="6" fill="#e4e8eb"/><path d="M-28 10H28M-28 19H28" stroke="#7b858e" stroke-width="4"/>',
               lambda t, x=x, y=y: {'transform': at(x + 32, y(t))}, {'transform': at(x + 32, y(.3))}, steps=96)
        A.move(f'<path d="M0 0 10 14 4 14 9 28-10 10-2 10Z" fill="{AMBER}"/>', lambda t, x=x, p=phase: {'transform': at(x + 32, 180), 'opacity': f(fade((t + p * 2 + 1) % 2, 0, .5, .15))}, {'transform': at(x + 32, 180), 'opacity': '1' if i == 1 else '0'}, steps=96)
    return A

def systems():
    A = Anim('banner-systems', W, H, 8); A.add(SHADE + hills())
    # a car seen from the side with its working parts showing
    A.add('<path d="M30 362Q34 290 110 282L190 190Q204 174 232 174H368Q396 174 416 196L482 274 548 288Q582 296 582 340V368Q582 386 562 386H48Q30 386 30 368Z" fill="#fff" opacity=".22" stroke="#fff" stroke-width="7" stroke-linejoin="round"/>')
    A.add('<path d="M212 198 150 272H282V198ZM306 198V272H450L394 206Q386 198 370 198Z" fill="#dcebf3" opacity=".55"/>')
    A.add(f'<path d="M150 356H466" stroke="#c9d0d6" stroke-width="14"/><rect x="438" y="300" width="92" height="56" rx="10" fill="#c9d0d6"/><path d="M452 300V286H476V300M488 300V286H512V300" stroke="#7b858e" stroke-width="8" fill="none"/>')
    A.add(f'<rect x="360" y="326" width="60" height="46" rx="10" fill="{AMBER}"/><rect x="52" y="318" width="52" height="34" rx="8" fill="{RED}"/><path d="M346 260 392 312" stroke="#e4e8eb" stroke-width="9"/>')
    A.move(f'<circle r="30" fill="none" stroke="{INK}" stroke-width="10"/><path d="M-28 0H28M0 0V28" stroke="{INK}" stroke-width="8"/>',
           lambda t: {'transform': at(336, 250, 40 * (1 - abs((t % 4) - 2)))}, {'transform': at(336, 250)}, steps=40)
    for x in (148, 466):
        A.add(f'<path d="M{x - 26} 298l52 12-52 12 52 12-52 12" fill="none" stroke="{AMBER}" stroke-width="7" stroke-linejoin="round"/>')
        wheel(A, x, 368, 52, 4)
    return A

for draw in (signs, rules, safety, engine, systems): draw().save()
