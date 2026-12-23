#!/usr/bin/env python3
"""Draw the course cover banners (anim/banner-<course>.svg). Each scene stands on the cover's road:
the ground line is the bottom of the picture. Looping motion, still picture for print. Stdlib only."""
from draw_anims import Anim, at, fade, f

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
    A = Anim('banner-rules', W, H, 10); A.add(SHADE + hills()); cloud(A, 60, 40, 1, 36)
    A.add('<g fill="#fff" opacity=".2"><path d="M40 420V250H130V420ZM140 420V300H210V420Z"/></g>')
    A.add(''.join(f'<rect x="{x}" y="398" width="20" height="22" fill="#fff"/>' for x in range(318, 470, 34)))
    side_car(A, 40, AMBER, 1, 0)
    light(A, 515, 120, lambda t: 0 if t < 6 else 2 if t < 9 else 1)
    # a person crossing on the zebra while the drivers have red
    A.move(f'<circle cy="-112" r="17" fill="#8a5a3c"/><path d="M-15-92H15L12-48H-12Z" fill="{BLUE}"/><path d="M-6-50-18-4M6-50 18-4M-13-86-28-60M13-86 28-62" stroke="{INK}" stroke-width="10" stroke-linecap="round" fill="none"/>',
           lambda t: {'transform': at(320 + 140 * min(1, t / 5.6), H), 'opacity': f(fade(t, .1, 5.8, .5))}, {'transform': at(380, H), 'opacity': '1'})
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
