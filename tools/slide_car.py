"""Slide pictures for the engine and car-systems courses."""
from slide_kit import *
import slide_kit as kit
import draw_cars as DC, car3d as C

BOLT = '#c3cad0'
def motor(s=.8, x=240, y=240, period=1.6, fire=True):
    """the cutaway engine of the lessons, running"""
    A = DC.closeup(Pic.now.name + 'm', 6.4, None, B, 600, 480, 4500, .72, .56, 312, 250)
    if fire: DC.engine(A, period, room=lambda i: DC.flash(A, i, period))
    else: DC.engine(A, period)
    C.FOC, C.TX, C.TZ, C.OX, C.OY = DC.HOME
    Pic.now.css += A.css
    return put(x - 305 * s, y - 245 * s, ''.join(A.body), s)
def piston(top=True, h=62, w=92):
    return rect(-w / 2, 0, w, h, BOLT, 8, f'stroke="{DARK}" stroke-width="5"') + ''.join(line(f'M{-w / 2 + 3} {y}H{w / 2 - 3}', DARK, 4) for y in (13, 25)) + ball(0, h * .66, 9, WHITE, f'stroke="{DARK}" stroke-width="5"')
def slider(cx, cy, R, L, dur, part, phase=0):
    """crank at (cx, cy), radius R, rod L; the piston part has its pin at (0, 0)"""
    N = 24; pin, rod, crank = [], [], []
    for i in range(N + 1):
        a = 2 * math.pi * (i / N + phase); px, py = R * math.sin(a), -R * math.cos(a); y = py - math.sqrt(L * L - px * px); q = math.degrees(math.atan2(px, L)) ; p = f(100 * i / N)
        pin.append(f'{p}%{{transform:translate(0,{y:.1f}px)}}'); rod.append(f'{p}%{{transform:translate(0,{y:.1f}px) rotate({-math.degrees(math.asin(px / L)):.2f}deg)}}')
    k = lambda fr: K(''.join(fr), dur, 'linear')
    cr = g(K(f'0%{{transform:rotate({360 * phase}deg)}}to{{transform:rotate({360 * phase + 360}deg)}}', dur, 'linear'), fill(f'M-15 0-12 {-R}A12 12 0 0 1 12 {-R}L15 0 32 34A44 44 0 0 1-32 34Z', B) + ball(0, 0, 12, WHITE, f'stroke="{DARK}" stroke-width="5"'))
    return put(cx, cy, cr + g(k(rod), fill(f'M-8 0-10 {L}H10L8 0Z', MID) + ball(0, L, 14, MID) + ball(0, L, 6, WHITE)) + g(k(pin), part))
def cyl(x, y, w, h, gas='#fbe3cf'): return rect(x - w / 2 - 16, y, w + 32, h, STEEL, 6) + rect(x - w / 2, y + 16, w, h - 16, gas)
def valve(col=B): return line('M0-96V0', DARK, 9) + fill('M-34 14-9-4H9L34 14V20H-34Z', DARK) + rect(-18, -104, 36, 12, col, 4)
def coil(w=44, n=6, h=90, col=B, sw=8): return line('M' + 'L'.join(f'{(-1) ** i * w / 2:.0f} {h * i / n:.0f}' for i in range(n + 1)), col, sw)
def can(col=B, txt=''): return fill('M-60-40H20L44-64H62V80Q62 92 50 92H-48Q-60 92-60 80Z', col) + rect(26, -84, 30, 24, DARK, 5) + line('M-40-40Q-40-70-10-66L10-40', col, 13) + rect(-44, 0, 88, 54, '#ffffffdd', 8) + word(0, 38, txt, 30, BD)
def battery(s=1, wire=True): return put(0, 0, rect(-110, -70, 220, 150, B, 14) + rect(-110, -70, 220, 34, BD, 14) + rect(-78, -96, 40, 28, STEEL, 5) + rect(38, -96, 40, 28, RED, 5) + word(-58, 40, '−', 64, WHITE) + word(58, 40, '+', 64, WHITE), s)
def spanner(col=MID): return fill('M-12-20V110A12 12 0 0 0 12 110V-20Q38-34 34-66 32-82 22-92V-60L0-48-22-60V-92Q-32-82-34-66-38-34-12-20Z', col)
def bottle_pour(col, d=2): return ''
def big_wheel(r=100, go=4):
    tread = ''.join(f'<path d="M-7 {-r - 1}H7V{-r + 12}H-7Z" fill="#3a424a" transform="rotate({a})"/>' for a in range(0, 360, 12))
    spokes = ''.join(f'<path d="M-9 {-r * .16:.0f}L-14 {-r * .56:.0f}H14L9 {-r * .16:.0f}Z" fill="{STEEL}" transform="rotate({a})"/>' for a in range(0, 360, 72))
    w = ball(0, 0, r, INK) + tread + ball(0, 0, r * .66, '#e9edef') + ball(0, 0, r * .6, MID) + spokes + ball(0, 0, r * .6, 'none', 'stroke="#e9edef" stroke-width="5"') + ball(0, 0, r * .18, '#e9edef') + ''.join(f'<circle cy="{-r * .1:.0f}" r="3" fill="{DARK}" transform="rotate({a})"/>' for a in range(0, 360, 72))
    return turn(w, go) if go else w
def therm(level='0%,100%{transform:scaleY(.3)}60%{transform:scaleY(.95)}', dur=5, h=230):
    return rect(-22, -h, 44, h + 10, WHITE, 22, f'stroke="{DARK}" stroke-width="8"') + ball(0, 26, 40, WHITE, f'stroke="{DARK}" stroke-width="8"') + ball(0, 26, 27, RED) + put(0, 8, g(K(level, dur), rect(-10, -h + 30, 20, h - 26, RED, 8))) + ''.join(line(f'M34 {-h + 40 + i * 34}h22', DARK, 5) for i in range(5))
def ghost_car(s=1, go=1.2):
    """a see-through car from the side, to show what is inside"""
    return put(0, 0, fill('M-196-46Q-196-96-150-102L-96-108-46-160Q-34-172-14-172H66Q86-172 102-158L150-108 184-98Q202-92 202-68V-46Q202-32 186-32H-180Q-196-32-196-46Z', '#ffffffb8', f'stroke="{MID}" stroke-width="6" stroke-linejoin="round"') + fill('M-66-112-34-150Q-26-156-18-156H12V-112ZM28-112V-156H64Q80-156 90-146L124-112Z', '#dcebf3cc') + put(-112, -36, tyre(37, go)) + put(120, -36, tyre(37, go)), s)
def front_gears(): return ''

# ── the engine ──
def car_parts():
    return disc() + put(240, 330, bob(fill('M-196-46Q-196-96-150-102L-96-108-46-160Q-34-172-14-172H66Q86-172 102-158L150-108 184-98Q202-92 202-68V-46Q202-32 186-32H-180Q-196-32-196-46Z', B) + fill('M-66-112-34-150Q-26-156-18-156H12V-112ZM28-112V-156H64Q80-156 90-146L124-112Z', GLASS), 0, -46, 5), .92) \
        + put(240, 372, rect(-180, -14, 366, 14, DARK, 6) + line('M-112 0H120', MID, 9) + put(118, -44, rect(-34, -26, 62, 50, STEEL, 6, f'stroke="{DARK}" stroke-width="4"') + rect(-28, -40, 50, 14, B, 4)) + rect(48, -32, 34, 26, AMBER, 5) + flow('M46-18H-108', OK, 7, '4 14', .8) + ball(-112, -4, 14, MID) + put(-150, -34, rect(-20, -14, 40, 26, RED, 4)) + put(-112, 0, tyre(37, 1.2)) + put(120, 0, tyre(37, 1.2)), .92)
def engine_run():
    return disc() + motor(.74, 236, 250) + ''.join(put(60, y, path(line('M0 0H46', c, 9) + fill('M44-13 66 0 44 13Z', c), [(0, t(-16), 0), (40, t(0), 1), (100, t(22), 0)], 1.6, delay=d)) for y, c, d in ((120, '#4aa3da', 0), (158, '#e09a00', .8))) + put(392, 362, turn(cog(48, 10, OK), 5))
def boost():
    fan = lambda c, w: ball(0, 0, 74, c) + ball(0, 0, 58, WHITE) + turn(''.join(f'<path d="M0 0Q30-10 22-52Q2-40 0 0Z" fill="{c}" transform="rotate({a})"/>' for a in range(0, 360, 45)) + ball(0, 0, 12, DARK), 1, w)
    return disc() + rect(130, 226, 220, 22, MID, 6) + line('M150 160V60H40', '#e08a5a', 54) + flow('M40 60H150V160', '#8a4b2a', 6, '12 18', .8, 1).replace('', '') + line('M330 160V60H440', '#9fcfe8', 54) + flow('M440 60H330V160', '#2f7fb8', 6, '12 18', .7) + put(150, 238, fan('#d1703c', 1)) + put(330, 238, fan('#4aa3da', 1)) + line('M330 316V400H240', '#5fb4e6', 46) + flow('M330 316V400H200', WHITE, 9, '4 18', .4) + put(176, 402, rect(-66, -50, 116, 86, STEEL, 10, f'stroke="{DARK}" stroke-width="5"') + ''.join(rect(-54 + i * 26, -36, 18, 44, '#ff9a4a', 3) for i in range(4))) + put(76, 372, pulse(fill('M0-44 30-6H12V34H-12V-6H-30Z', OK), 1.15, 1))
def engine_layers():
    lab = lambda y, k: put(66, y, ball(0, 0, 24, B) + word(0, 10, str(k), 28, WHITE))
    head_ = rect(-130, -36, 260, 60, '#c9d1d7', 8, f'stroke="{DARK}" stroke-width="5"') + rect(-112, -60, 224, 26, B, 8) + ''.join(put(x, 24, line('M0-12V8', DARK, 6) + fill('M-15 14-4 4H4L15 14Z', DARK)) for x in (-96, -60, -20, 20, 60, 96))
    block = rect(-130, -62, 260, 124, STEEL, 8, f'stroke="{DARK}" stroke-width="5"') + ''.join(rect(x, -62, 46, 90, WHITE) + put(x + 23, 0, bob(rect(-21, -50, 42, 30, MID, 4) + line('M0-20V46', MID, 8), 0, 30, .9, d)) for x, d in ((-116, 0), (-54, .45), (8, .45), (70, 0))) + rect(-122, 44, 244, 12, DARK, 5)
    pan = fill('M-130-30H130L104 38H-104Z', '#8a939b', f'stroke="{DARK}" stroke-width="5" stroke-linejoin="round"') + fill('M-112-2H112L98 32H-98Z', '#c08a12')
    return disc() + put(264, 128, bob(head_, 0, -12, 4)) + put(264, 252, block) + put(264, 366, bob(pan, 0, 14, 4)) + lab(120, 1) + lab(252, 2) + lab(372, 3)
def valves():
    port = lambda x, c, d: line(d, STEEL, 62) + line(d, c, 42)
    return disc() + rect(96, 170, 288, 40, STEEL) + port(170, '#cfe8f8', 'M60 120H130Q176 120 176 190') + port(310, '#d3d3d3', 'M420 120H350Q304 120 304 190') + rect(96, 196, 288, 24, STEEL) + rect(118, 206, 244, 210, '#fdeedd') + rect(96, 200, 24, 216, STEEL) + rect(360, 200, 24, 216, STEEL) + rect(148, 180, 56, 30, '#cfe8f8') + rect(276, 180, 56, 30, '#d3d3d3') \
        + put(176, 196, path(valve(OK), [(0, t()), (10, t(0, 30)), (36, t(0, 30)), (46, t()), (100, t())], 4)) + put(304, 196, path(valve(RED), [(0, t()), (50, t()), (60, t(0, 30)), (86, t(0, 30)), (96, t())], 4)) \
        + ''.join(put(70, 120, path(ball(0, 0, 9, '#3f97cf'), [(0, t(), 0), (8 + i * 3, t(), 1), (24 + i * 3, t(106, 40), 1), (40, t(60 + i * 40, 160), 1), (50, t(60 + i * 40, 160), 0), (100, t(), 0)], 4)) for i in range(4)) + ''.join(put(200 + i * 34, 300, path(ball(0, 0, 11, MID), [(0, t(), 0), (50, t(), .9), (66 + i * 3, t(104 - i * 34, -110), .9), (84 + i * 3, t(230 - i * 34, -180), 0), (100, t(), 0)], 4)) for i in range(4)) \
        + put(240, 340, path(rect(-118, 0, 236, 56, BOLT, 6, f'stroke="{DARK}" stroke-width="5"') + line('M-114 14H114M-114 28H114', DARK, 4), [(0, t(0, -60)), (46, t(0, 20)), (96, t(0, -60)), (100, t(0, -60))], 4))
def cam():
    lobe = fill('M-40 10A40 40 0 1 0 40 10Q34-20 14-66 0-86-14-66-34-20-40 10Z', B) + ball(0, 14, 15, WHITE, f'stroke="{DARK}" stroke-width="6"')
    N = 16; lift = lambda k: max(0, 40 * math.cos(math.radians((360 * k / N) - 180)) ) if abs(360 * k / N - 180) < 90 else 0
    fr = ''.join(f'{100 * k / N:.2f}%{{transform:translateY({lift(k):.1f}px)}}' for k in range(N + 1))
    def col(x, d):
        return put(x, 142, g(K('to{transform:rotate(360deg)}', 3, 'linear', d), put(0, -14, lobe))) + put(x, 188, g(K(fr, 3, 'linear', d), rect(-34, 0, 68, 16, DARK, 5) + line('M0 16V170', DARK, 12) + fill('M-46 196-10 166H10L46 196V204H-46Z', DARK))) + put(x, 212, g(K(''.join(f'{100 * k / N:.2f}%{{transform:scaleY({1 - lift(k) / 90 * .7:.2f}) translateY({lift(k) * .9:.1f}px)}}' for k in range(N + 1)), 3, 'linear', d), coil(60, 7, 90, AMBER, 9)))
    return disc() + rect(40, 132, 400, 20, MID, 8) + rect(60, 372, 360, 26, STEEL, 5) + ''.join(rect(x - 46, 370, 92, 30, '#fdeedd') for x in (150, 330)) + col(150, 0) + col(330, 1.5)
def crank_piston():
    return disc() + rect(150, 40, 180, 230, STEEL, 10) + rect(176, 62, 128, 210, '#fdeedd') + put(240, 62, g(K('0%{opacity:1}30%,90%{opacity:0}100%{opacity:1}', 1.8), fill('M-60 0H60V24Q0 74-60 24Z', '#ff9a3c'))) + ball(240, 352, 96, '#f0f3f5', f'stroke="{STEEL}" stroke-width="12"') + slider(240, 352, 52, 150, 1.8, put(0, -42, piston(True, 66, 122)))
def crankshaft():
    thr = ''.join(put(x, 240, g(K(f'0%{{transform:scaleY({s})}}50%{{transform:scaleY({-s})}}100%{{transform:scaleY({s})}}', 2, 'cubic-bezier(.37,0,.63,1)'), rect(-24, -72, 12, 86, B, 4) + rect(12, -72, 12, 86, B, 4) + rect(-20, -82, 40, 20, BOLT, 6, f'stroke="{DARK}" stroke-width="4"') + rect(-24, 8, 12, 38, BD, 4) + rect(12, 8, 12, 38, BD, 4))) for x, s in ((82, 1), (146, -1), (210, -1), (274, 1)))
    return disc() + rect(40, 230, 340, 20, STEEL, 8, f'stroke="{DARK}" stroke-width="4"') + thr + put(384, 240, g(K('to{transform:rotate(360deg)}', 4, 'linear'), cog(84, 30, DARK, .3) + ''.join(f'<circle cy="-46" r="9" fill="#fff" transform="rotate({a})"/>' for a in range(0, 360, 60)))) + put(384, 240, ball(0, 0, 25, AMBER))
def fuels():
    pump = lambda c, l, d: rect(-50, -110, 100, 200, c, 14) + rect(-34, -92, 68, 48, WHITE, 6) + word(0, -56, l, 36, c) + rect(-60, 84, 120, 14, DARK, 5) + line('M50-60Q82-50 74 0T86 40', DARK, 9) + put(0, 16, bob(drop(1.3, '#ffe2a0' if l == 'P' else '#f3c27a'), 0, -8, 2, d))
    return disc() + put(140, 176, pump(B, 'P', 0), .92) + put(322, 176, pump(DARK, 'D', 1), .92) + put(148, 374, pulse(spark(1.3), 1.25, .8)) + put(330, 352, rect(-9, -40, 18, 40, MID, 4) + fill('M-9 0H9L4 12H-4Z', DARK) + ''.join(put(0, 14, path(ball(0, 0, 5, '#b86a00'), [(0, t(), 0), (20, t(math.sin(a) * 14, math.cos(a) * 14), 1), (100, t(math.sin(a) * 58, math.cos(a) * 58), 0)], 1, 'linear', i * .13)) for i, a in enumerate((-.9, -.45, 0, .45, .9, -.2, .2))))
def care_engine():
    return disc() + motor(.6, 250, 272, 2.4, False) + put(96, 150, sway(spanner(B), 24, 48, 1.8), .95) + put(376, 104, put(0, 0, sway(can(AMBER, 'OIL'), -52, -40, 3), .78)) + put(312, 128, path(drop(.8, '#c08a12'), [(0, t(0, 0, 0, .3), 0), (20, t(0, 6), 1), (80, t(0, 64), 1), (100, t(0, 70), 0)], 1.2, 'ease-in'))
def weak():
    return scene(cloud(100, 70) + cloud(360, 60, .8, 12) + fill('M0 480V430L480 230V480Z', GRASS) + line('M-20 424 500 208', ROAD, 60) + line('M-20 424 500 208', AMBER, 5, 'stroke-dasharray="26 20"') + put(262, 306, g(K('0%,100%{transform:rotate(-22.500deg) translateX(-14px)}50%{transform:rotate(-22.500deg) translateX(10px)}', 2.6), car(B, 2.6) + put(-128, -26, smoke('#8b949c', 5, 2, -110, -40, 13))), 1) + put(108, 160, gauge(86, 30, -70, 5, False)))
def smokes():
    pipe_ = lambda y, c, d: put(0, y, rect(300, -20, 180, 40, STEEL, 0) + rect(288, -26, 22, 52, DARK, 8) + put(286, 0, smoke(c, 6, 2.6, -220, -34, 21)))
    return scene(pipe_(104, '#6b9fd6', 0) + pipe_(244, '#23282e', .5) + pipe_(384, '#ffffff', 1), '#c9d6df')
def helpers():
    ic = (drop(1.5, '#f0a818'), put(0, 0, turn(''.join(f'<path d="M0-6Q18-14 14-38Q-4-34 0-6Z" fill="#3f97cf" transform="rotate({a})"/>' for a in range(0, 360, 60)), 3) + ball(0, 0, 8, DARK)), put(0, 0, drop(1.5, '#9a6b00')), spark(1.05))
    return disc() + motor(.5, 240, 246) + ''.join(put(x, y, pulse(bubble(54, i), 1.1, 2.4, k * .6)) for k, ((x, y), i) in enumerate(zip(((92, 116), (388, 116), (92, 376), (388, 376)), ic)))
def fuel_line():
    p = 'M96 316V376H262V276H330'
    return disc() + put(240, 330, ghost_car(.98, 1.2)) + rect(58, 256, 84, 50, WHITE, 10, f'stroke="{DARK}" stroke-width="6"') + rect(64, 274, 72, 27, '#f0a818', 5) + line('M142 288H290', DARK, 14) + line('M142 288H290', '#fff3d6', 7) + flow('M142 288H290', '#f0a818', 7, '3 14', .6) + put(210, 288, ball(0, 0, 18, WHITE, f'stroke="{DARK}" stroke-width="5"') + turn(line('M-9 0H9M0-9V9', B, 6), 1.2)) + put(326, 270, rect(-38, -34, 72, 58, STEEL, 7, f'stroke="{DARK}" stroke-width="5"') + ''.join(put(x, 0, bob(rect(-6, -22, 12, 18, B, 3), 0, 16, .7, d)) for x, d in ((-24, 0), (-6, .35), (12, 0))) + rect(-32, -46, 60, 12, B, 4))
def mixture():
    return disc() + fill('M150 40H330V150Q276 210 330 270V420H150V270Q204 210 150 150Z', '#eef4f8', f'stroke="{DARK}" stroke-width="11" stroke-linejoin="round"') + ''.join(put(x, 0, path(ball(0, 0, 8, '#4aa3da'), [(0, t(0, 50), 0), (15, t(0, 80), 1), (50, t((240 - x) * .5, 210), 1), (90, t(0, 390), 1), (100, t(0, 410), 0)], 2.4, 'linear', i * .4)) for i, x in enumerate((176, 208, 240, 272, 304, 224))) + rect(60, 190, 96, 40, WHITE, 6, f'stroke="{DARK}" stroke-width="7"') + rect(66, 202, 90, 22, '#f0a818') + rect(150, 202, 58, 16, '#f0a818', 5) + ''.join(put(208, 210, path(drop(.45, '#e09a00'), [(0, t(), 0), (12, t(8, 4), 1), (90, t(dx, 170), 1), (100, t(dx, 188), 0)], 1.6, 'linear', i * .4)) for i, dx in enumerate((-20, 14, 44, 76))) + put(240, 344, sway(rect(-80, -7, 160, 14, B, 7), -62, -30, 4) + ball(0, 0, 10, DARK))
def injector():
    sp = ''.join(put(0, 86, path(ball(0, 0, 6, '#b86a00'), [(0, t(), 0), (12, t(18 * math.sin(a), 18 * math.cos(a)), 1), (60, t(104 * math.sin(a), 104 * math.cos(a)), .9), (100, t(150 * math.sin(a), 130 * math.cos(a)), 0)], 1.2, 'ease-out', i * .09)) for i, a in enumerate((-.85, -.6, -.35, -.1, .15, .4, .65, .9, -.7, -.2, .3, .75)))
    return disc() + rect(120, 176, 240, 240, STEEL, 8) + rect(144, 196, 192, 220, '#fdeedd') + put(208, 128, rect(-22, -76, 44, 104, B, 8) + rect(-14, 28, 28, 40, DARK, 4) + fill('M-14 68H14L5 88H-5Z', DARK) + line('M22-50H130', DARK, 14) + flow('M130-50H26', '#f0a818', 6, '4 13', .5) + sp) + put(308, 178, rect(-11, -56, 22, 60, MID, 4) + blink(rect(-7, 4, 14, 56, '#ff6a2a', 7) + rect(-13, 0, 26, 66, '#ff6a2a', 13, 'opacity=".25"'), 3, 0, .35)) + put(240, 352, bob(rect(-94, 0, 188, 58, BOLT, 6, f'stroke="{DARK}" stroke-width="5"') + line('M-90 14H90M-90 28H90', DARK, 4), 0, -26, 1.2))
def clean_fuel():
    return disc() + put(150, 146, sway(can(B, ''), 46, 56, 3), 1) + put(150, 146, '') + flow('M212 168Q236 184 238 236', '#f0a818', 13, '16 4', .5) + put(240, 232, fill('M-78 0H78L18 70V116H-18V70Z', STEEL, f'stroke="{DARK}" stroke-width="7" stroke-linejoin="round"') + ''.join(line(f'M{-62 + i * 14} 14H{62 - i * 14}', WHITE, 4) for i in range(1)) + ''.join(ball(x, y, 6, '#6b4a2a') for x, y in ((-40, 10), (-14, 6), (14, 12), (42, 8)))) + put(240, 400, rect(-90, -52, 180, 96, WHITE, 14, f'stroke="{DARK}" stroke-width="7"') + rect(-80, -6, 160, 42, '#f0a818', 8)) + put(240, 344, path(drop(.6, '#f0a818'), [(0, t(0, 0), 0), (10, t(0, 4), 1), (90, t(0, 44), 1), (100, t(0, 48), 0)], .9, 'ease-in')) + put(388, 210, pulse(tick(True, 38), 1.1))
def heat_share():
    seg = lambda a0, a1, c: f'<path d="M0 0L{150 * math.sin(a0):.1f} {-150 * math.cos(a0):.1f}A150 150 0 {int(a1 - a0 > math.pi)} 1 {150 * math.sin(a1):.1f} {-150 * math.cos(a1):.1f}Z" fill="{c}"/>'
    return disc() + put(200, 246, ball(0, 0, 158, WHITE) + turn('', 9)) + motor(.6, 200, 250) + put(388, 306, therm()) + ''.join(put(x, 110, path(line('M0 0Q-14-18 0-34T0-68', RED, 9), [(0, t(0, 20), 0), (40, t(0, 0), .9), (100, t(0, -28), 0)], 2, delay=d)) for x, d in ((130, 0), (200, .6), (270, 1.2)))
def fins():
    fan = turn(''.join(f'<path d="M-8-10Q-44-70-14-112Q34-96 12-12Z" fill="{B}" stroke="{DARK}" stroke-width="5" transform="rotate({a})"/>' for a in range(0, 360, 60)) + ball(0, 0, 24, DARK) + ball(0, 0, 9, WHITE), 1.4)
    wind = ''.join(put(210, y, path(line('M0 0H52', '#4aa3da', 9) + fill('M50-14 74 0 50 14Z', '#4aa3da'), [(0, t(-20), 0), (40, t(0), 1), (100, t(34), 0)], 1.1, 'linear', d)) for y, d in ((150, 0), (240, .35), (330, .7)))
    return disc() + put(130, 240, fan, .95) + wind + rect(322, 110, 60, 270, STEEL, 4) + ''.join(rect(290, y, 124, 12, MID, 4) for y in range(116, 380, 24)) + put(352, 160, bob(piston(True, 60, 50), 0, 110, 1)) + ''.join(put(414, y, path(line('M0 0Q12-10 24 0T48 0', '#ee6a3a', 7), [(0, t(-10), 0), (40, t(0), 1), (100, t(22), 0)], 1.4, 'linear', d)) for y, d in ((150, 0), (250, .5), (340, .9)))
def radiator():
    return disc() + rect(66, 96, 250, 280, WHITE, 16, f'stroke="{DARK}" stroke-width="9"') + rect(78, 106, 226, 38, '#ee6a4d', 8) + rect(78, 328, 226, 38, '#5fb4e6', 8) + ''.join(rect(x, 144, 14, 184, '#e9dfe8') + flow(f'M{x + 7} 146V326', c, 9, '10 16', 1.1) for x, c in zip(range(90, 300, 26), ('#ee6a4d', '#d87a86', '#5fb4e6', '#ee6a4d', '#d87a86', '#5fb4e6', '#ee6a4d', '#d87a86'))) + ''.join(line(f'M80 {y}H302', '#aeb6bd', 3) for y in range(160, 326, 16)) + rect(160, 74, 60, 26, B, 8) + line('M304 124H420V70', DARK, 40) + line('M304 124H420V70', '#ee6a4d', 26) + flow('M420 70V124H304', WHITE, 6, '4 16', .8) + line('M304 348H430', DARK, 40) + line('M304 348H430', '#5fb4e6', 26) + flow('M304 348H440', WHITE, 6, '4 16', .8) + ''.join(put(22, y, path(line('M0 0H28', '#4aa3da', 8) + fill('M26-11 44 0 26 11Z', '#4aa3da'), [(0, t(-16), 0), (50, t(0), 1), (100, t(14), 0)], 1.2, delay=d)) for y, d in ((180, 0), (240, .4), (300, .8)))
def water_pump():
    ring_ = 'M240 90A150 150 0 1 1 239.900 90'
    return disc() + line(ring_, DARK, 62) + line(ring_, '#cfe8f8', 44) + flow(ring_, '#3f97cf', 11, '3 22', 1) + put(240, 240, ball(0, 0, 96, WHITE, f'stroke="{DARK}" stroke-width="10"') + turn(''.join(f'<path d="M0-12Q44-30 40-80Q4-60 0-12Z" fill="{B}" transform="rotate({a})"/>' for a in range(0, 360, 60)) + ball(0, 0, 22, DARK) + ball(0, 0, 8, WHITE), 1.6))
def thermostat():
    return disc() + rect(140, 40, 200, 400, STEEL, 16) + rect(164, 40, 152, 400, '#cfe8f8') + g(K('0%,20%{opacity:.1}50%,85%{opacity:1}100%{opacity:.1}', 6), rect(164, 40, 152, 400, '#f3937a')) + ''.join(put(190 + i * 33, 0, path(ball(0, 0, 10, WHITE), [(0, t(0, 420), 0), (45, t(0, 420), 0), (50, t(0, 400), 1), (88, t(0, 70), 1), (95, t(0, 50), 0), (100, t(0, 50), 0)], 6, 'linear', i * -.18)) for i in range(4)) + ''.join(put(x, 240, path(rect(0 if s > 0 else -76, -10, 76, 20, B, 6), [(0, t()), (25, t()), (45, t(0, 0, -62 * s)), (85, t(0, 0, -62 * s)), (100, t())], 6) + ball(0, 0, 11, DARK)) for x, s in ((164, 1), (316, -1))) + put(410, 330, therm('0%,20%,100%{transform:scaleY(.25)}50%,85%{transform:scaleY(.95)}', 6), .8)
def too_hot():
    return disc() + put(240, 258, gauge(168, -40, 92, 4) + put(0, 74, word(0, 0, '°C', 38, DARK)) + put(-96, 40, word(0, 0, 'C', 32, '#3f97cf')) + put(96, 40, word(0, 0, 'H', 32, RED))) + ''.join(put(x, 84, path(ball(0, 0, 18, '#c3cad0'), [(0, t(0, 30, 0, .3), 0), (40, t(0, 0), .9), (100, t(dx, -50, 0, 1.7), 0)], 2.2, delay=d)) for x, dx, d in ((150, -20, 0), (240, 0, .7), (330, 20, 1.4)))
def hood_open():
    steam = ''.join(put(x, 268, path(ball(0, 0, 17, '#ffffff', 'opacity=".95"'), [(0, t(0, 20, 0, .4), 0), (30, t(0, -16), 1), (100, t(dx, -120, 0, 2.2), 0)], 2.6, 'ease-out', d)) for x, dx, d in ((330, 10, 0), (350, 30, .6), (318, -14, 1.2), (340, 6, 1.9)))
    return scene(hills(270) + street(330, 110) + put(230, 424, car(B, 0) + line('M74-74 112-138', B, 14), 1.15) + steam + put(100, 150, clock(66, 3)) + put(424, 440, person('#f08a3c'), 1.05))
def pour_water():
    return disc() + put(134, 124, sway(can('#4aa3da', 'H₂O'), 40, 52, 3), .92) + flow('M196 150Q240 160 244 236', '#5fb4e6', 14, '18 4', .5) + rect(110, 250, 260, 180, WHITE, 16, f'stroke="{DARK}" stroke-width="9"') + rect(216, 226, 56, 30, B, 6) + f'<clipPath id="pw-c"><rect x="120" y="260" width="240" height="160" rx="8"/></clipPath><g clip-path="url(#pw-c)">' + g(K('0%{transform:translateY(110px)}80%,100%{transform:translateY(24px)}', 6), rect(110, 250, 260, 200, '#5fb4e6') + flow('M100 250H380', WHITE, 6, '16 14', 1)) + '</g>' + ''.join(line(f'M{x} 262V418', '#aeb6bd', 5) for x in range(144, 350, 24)) + line('M350 300H384M350 340H384', RED, 7)
def oiled_gears():
    return disc() + put(176, 266, turn(cog(108, 14, MID), 6)) + put(338, 206, turn(put(0, 0, cog(70, 9, B), 1, 20), 3.857, -1)) + ''.join(put(x, 60, path(drop(1.1, '#d99a14'), [(0, t(0, 0, 0, .3), 0), (20, t(0, 10), 1), (75, t(0, 90), 1), (85, t(0, 100, 0, .5), 0), (100, t(0, 100), 0)], 1.8, 'ease-in', d)) for x, d in ((176, 0), (262, .6), (338, 1.2))) + put(262, 396, fill('M-140 0Q-130-20-90-14T0-16 90-12 140 0Q120 22 0 22T-140 0Z', '#d99a14'))
def oil_parts():
    return disc() + put(150, 200, rect(-62, -90, 124, 170, AMBER, 16, f'stroke="{DARK}" stroke-width="7"') + ''.join(line(f'M{x} -70V60', '#b67f05', 7) for x in range(-44, 50, 22)) + rect(-50, 74, 100, 22, DARK, 6)) + line('M212 180H286V130', DARK, 30) + line('M212 180H286V130', '#fff3d6', 18) + flow('M212 180H286V130', '#c08a12', 10, '3 16', .9) + put(326, 128, ball(0, 0, 60, WHITE, f'stroke="{DARK}" stroke-width="8"') + put(-20, 0, turn(cog(30, 8, B), 2)) + put(22, 0, turn(put(0, 0, cog(30, 8, MID), 1, 22), 2, -1))) + put(240, 350, fill('M-160-40H160L128 60H-128Z', STEEL, f'stroke="{DARK}" stroke-width="8" stroke-linejoin="round"') + fill('M-140 0H140L122 50H-122Z', '#c08a12') + flow('M-140 0H140', '#ffe9a8', 5, '18 14', 1.6)) + put(396, 262, blink(put(0, 0, fill('M-40 0H-16L-8-14H10L40-24 44-16 22 16H-30Z', RED) + drop_at(54, 6)), 1.4))
def drop_at(x, y): return put(x, y, drop(.5, RED))

# ── electricity ──
def four_electric():
    ic = (spark(1.35), put(0, 0, wheel_key()), put(0, 6, battery(.42)), put(0, 0, bulb()))
    return disc() + flow('M150 150H330V330H150Z', AMBER, 8, '14 14', 1) + ''.join(put(x, y, pulse(bubble(76, i, BT if k % 2 else '#fff5d6'), 1.08, 2.4, k * .6)) for k, ((x, y), i) in enumerate(zip(((146, 146), (334, 146), (334, 334), (146, 334)), ic)))
def wheel_key(): return sway(ball(0, -26, 24, B) + ball(0, -30, 9, WHITE) + rect(-8, -6, 16, 54, STEEL, 4) + rect(6, 22, 13, 9, STEEL) + rect(6, 36, 10, 8, STEEL), 0, 46, 2)
def bulb(): return blink(ball(0, -8, 48, '#ffe98a', 'opacity=".5"'), 2, 0, .2) + ball(0, -10, 30, AMBER) + line('M-12-8-4 6 4-8 12 6', WHITE, 5) + rect(-14, 18, 28, 26, MID, 5) + line('M-14 27H14M-14 36H14', DARK, 3)
def spark_plug():
    return disc() + put(240, 40, line('M0-60V20', INK, 16) + rect(-24, 10, 48, 34, DARK, 8) + fill('M-26 44H26L34 160H-34Z', WHITE, f'stroke="{STEEL}" stroke-width="6"') + ''.join(line(f'M{-28 - i} {66 + i * 24}H{28 + i}', '#d5dbe0', 7) for i in range(4)) + fill('M-58 160H58L66 176V206L58 222H-58L-66 206V176Z', MID) + rect(-42, 222, 84, 84, STEEL) + ''.join(line(f'M-42 {236 + i * 16}L42 {230 + i * 16}', DARK, 4) for i in range(5)) + rect(-14, 306, 28, 26, WHITE, 3, f'stroke="{STEEL}" stroke-width="4"') + line('M0 332V346', DARK, 11) + line('M36 306V388H-6', DARK, 13)) + put(238, 406, blink(spark(1.1), .5, 0, 0)) + ''.join(put(240, 408, path(line('M0 0V-1', AMBER, 7), [(0, t(), 0)], 1)) for _ in ())
def wires():
    w = lambda x, c: f'M{x} 210V{120 - 0}Q{x} 70 {240 + (x - 240) * .3:.0f} 60'
    return disc() + put(240, 330, rect(-170, -30, 340, 120, STEEL, 12, f'stroke="{DARK}" stroke-width="7"') + rect(-150, -58, 300, 34, B, 8)) + ''.join(rect(x - 16, 196, 32, 70, WHITE, 6, f'stroke="{DARK}" stroke-width="5"') + line(f'M{x} 200V130Q{x} 90 {240 + (x - 240) * .35:.0f} 84', '#b3261e', 15) + flow(f'M{240 + (x - 240) * .35:.0f} 84Q{x} 90 {x} 130V200', '#ffd22e', 6, '3 60', 1.2 + i * .1) for i, x in enumerate((116, 198, 282, 364))) + rect(186, 44, 108, 52, DARK, 12) + put(396, 146, pulse(tick(True, 34), 1.12)) + put(104, 388, sway(spanner(B), -34, -14, 1.8), .62)
def key_turn():
    return disc() + ball(240, 236, 168, DARK) + ball(240, 236, 146, WHITE) + ''.join(put(240 + 112 * math.sin(math.radians(a)), 246 - 112 * math.cos(math.radians(a)), word(0, 0, s, 21, DARK)) for a, s in ((-72, 'LOCK'), (-24, 'ACC'), (24, 'ON'), (74, 'START'))) + put(240, 254, path(ball(0, 0, 58, STEEL, f'stroke="{DARK}" stroke-width="7"') + rect(-11, -66, 22, 132, B, 9) + fill('M0-88 14-60H-14Z', RED), [(0, t(0, 0, -72)), (14, t(0, 0, -72)), (22, t(0, 0, -24)), (38, t(0, 0, -24)), (46, t(0, 0, 24)), (62, t(0, 0, 24)), (70, t(0, 0, 72)), (80, t(0, 0, 72)), (86, t(0, 0, 24)), (100, t(0, 0, -72))], 8)) + put(376, 396, sway(wheel_plain(), 0, 0, 3)) 
def wheel_plain(): return ''
def battery_pic():
    lvl = f'<clipPath id="bt-c"><rect x="130" y="176" width="220" height="170" rx="12"/></clipPath><g clip-path="url(#bt-c)">' + g(K('0%{transform:translateY(150px)}70%,92%{transform:translateY(10px)}100%{transform:translateY(150px)}', 6), rect(130, 176, 220, 180, OK)) + '</g>'
    return disc() + rect(112, 158, 256, 206, B, 20) + rect(130, 176, 220, 170, BD, 12) + lvl + rect(150, 126, 54, 36, STEEL, 7, f'stroke="{DARK}" stroke-width="5"') + rect(276, 126, 54, 36, RED, 7, f'stroke="{DARK}" stroke-width="5"') + word(177, 292, '−', 80, WHITE) + word(303, 292, '+', 80, WHITE) + line('M177 126V70H60', INK, 14) + line('M303 126V70H420', RED, 14) + flow('M420 70H303V120', '#ffd22e', 6, '3 18', .8) + put(240, 262, pulse(fill('M8-50-26 8H-4L-10 50 28-10H6Z', '#ffd22e', 'stroke="#fff" stroke-width="5" stroke-linejoin="round"'), 1.15, 1.2))
def battery_care():
    return disc() + put(230, 320, battery(1.15)) + put(330, 126, sway(can('#4aa3da', 'H₂O'), -50, -38, 3), .8) .replace('scale(0.8)', 'scale(.8)') + ''.join(put(262 - i * 0, 160, path(drop(.8, '#5fb4e6'), [(0, t(0, 0, 0, .4), 0), (15, t(0, 4), 1), (85, t(0, 62), 1), (100, t(0, 66), 0)], 1.1, 'ease-in', i * .55)) for i in range(2)) + put(112, 160, sway(rect(-9, -10, 18, 110, '#c98a3a', 6) + rect(-24, 94, 48, 34, MID, 5) + ''.join(line(f'M{x} 128V148', AMBER, 5) for x in (-18, -9, 0, 9, 18)), -16, 14, .8))
def alternator():
    a = 'M150 170A70 70 0 1 0 150 310'
    return disc() + line('M150 158 338 178M150 322 338 270', INK, 14) + flow('M150 158 338 178', WHITE, 4, '8 12', .6) + flow('M338 270 150 322', WHITE, 4, '8 12', .6) + put(150, 240, ball(0, 0, 82, DARK) + turn(ball(0, 0, 70, MID) + ''.join(f'<circle cy="-42" r="13" fill="#fff" transform="rotate({x})"/>' for x in range(0, 360, 60)) + ball(0, 0, 16, DARK), 2)) + put(344, 224, ball(0, 0, 76, WHITE, f'stroke="{B}" stroke-width="14"') + ''.join(f'<path d="M-12-62H12V-40H-12Z" fill="#c9773a" transform="rotate({x})"/>' for x in range(0, 360, 45)) + turn(ball(0, 0, 32, B) + line('M-22 0H22M0-22V22', WHITE, 7), 1.1)) + line('M344 304V400H250', DARK, 13) + flow('M344 304V400H250', '#ffd22e', 7, '3 16', .7) + put(190, 392, battery(.5)) + put(410, 330, blink(spark(.8), .7))
def belt():
    return disc() + line('M130 116 350 156M130 324 350 304', INK, 20) + flow('M130 116 350 156', MID, 7, '4 16', .8) + flow('M350 304 130 324', MID, 7, '4 16', .8) + put(130, 220, ball(0, 0, 104, INK) + turn(ball(0, 0, 90, STEEL) + ''.join(f'<circle cy="-54" r="16" fill="#fff" transform="rotate({x})"/>' for x in range(0, 360, 60)) + ball(0, 0, 20, DARK), 2.4)) + put(350, 230, ball(0, 0, 75, INK) + turn(ball(0, 0, 62, B) + ''.join(f'<circle cy="-36" r="10" fill="#fff" transform="rotate({x})"/>' for x in range(0, 360, 72)) + ball(0, 0, 14, DARK), 1.7)) + put(250, 60, bob(fill('M-16-34H16V0H34L0 34-34 0H-16Z', AMBER), 0, 22, 1.4)) + put(262, 400, sway(spanner(B), 60, 84, 2), .8)
def lamps():
    beam = lambda y, d: blink(fill(f'M330 {y}L480 {y - 46}V{y + 46}Z', '#ffe98a', 'opacity=".55"'), 3, d, .1)
    return scene(''.join(ball(x, y, 3, WHITE) for x, y in ((50, 50), (150, 90), (260, 40), (380, 90), (440, 40))) + rect(0, 350, 480, 130, ROAD) + line('M0 420H480', AMBER, 6, 'stroke-dasharray="36 26"') + blink(fill('M322 354 520 300V430L322 372Z', '#ffe98a', 'opacity=".5"'), 4, 0, .15) + put(190, 424, car(B, 0, lamp='#fff3b0') + blink(ball(-114, -56, 17, '#ff5a4a', 'opacity=".5"') + rect(-125, -62, 12, 24, '#ff5a4a', 4), 1.6), 1.2) + put(130, 160, bubble(64, bulb())) + put(300, 160, bubble(64, rect(-34, -18, 68, 36, GLASS, 8, f'stroke="{DARK}" stroke-width="5"') + rect(-44, -14, 14, 28, MID, 3) + rect(30, -14, 14, 28, MID, 3) + line('M-26 0Q-12-14 0 0T26 0', RED, 5))), '#22304a')

# ── from the engine to the wheels ──
def plates():
    disc_ = lambda c: rect(-13, -120, 26, 240, c, 9) + ''.join(line(f'M-9 {y}H9', '#ffffff66', 4) for y in range(-100, 110, 25))
    spin = lambda x, on: put(x, 240, ''.join(g(K('0%{transform:translateY(-104px);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translateY(104px);opacity:0}', 1, 'linear', i / 4), line('M-7 0H7', WHITE, 6)) for i in range(4)))
    return disc() + rect(30, 228, 160, 24, STEEL, 6, f'stroke="{DARK}" stroke-width="4"') + put(196, 240, disc_(DARK)) + spin(196, 1) + path(rect(256, 228, 190, 24, STEEL, 6, f'stroke="{DARK}" stroke-width="4"') + put(244, 240, disc_(AMBER)) + rect(268, 170, 12, 140, MID, 4), [(0, t(-22)), (40, t(-22)), (52, t(34)), (88, t(34)), (100, t(-22))], 5) + put(330, 330, path(line('M0-30V46', DARK, 13) + rect(-32, 40, 64, 20, INK, 6), [(0, t()), (40, t()), (52, t(-14, 20, 14)), (88, t(-14, 20, 14)), (100, t())], 5)) + put(80, 150, turn(cog(44, 10, B), 2.4))
def grind():
    return disc() + put(170, 226, turn(cog(104, 14, MID), 5)) + put(334, 226, bob(put(0, 0, cog(82, 11, B), 1, 9), -7, 0, .22)) + put(262, 220, blink(spark(1.2), .3, 0, 0)) + put(250, 384, line('M0 40V-30', DARK, 16) + sway(ball(0, -50, 32, INK) + word(0, -40, '1', 30, WHITE), -7, 7, .3)) + put(376, 372, pulse(tick(False, 38), 1.15, 1.2))
def shifter():
    gate = line('M-80-70V70M0-70V70M80-70V70M-80 0H80', DARK, 20) + line('M-80-70V70M0-70V70M80-70V70M-80 0H80', '#e4e8eb', 8)
    s = [(0, t(-80, -70)), (12, t(-80, -70)), (24, t(-80, 70)), (36, t(-80, 70)), (42, t(-80, 0)), (48, t(0, 0)), (54, t(0, -70)), (66, t(0, -70)), (76, t(0, 70)), (88, t(0, 70)), (94, t(0, 0)), (100, t(-80, -70))]
    return disc() + put(176, 250, rect(-122, -128, 244, 256, WHITE, 26, f'stroke="{B}" stroke-width="9"') + gate + ''.join(word(x, y, n, 27, BD) for x, y, n in ((-80, -90, '1'), (-80, 112, '2'), (0, -90, '3'), (0, 112, '4'), (80, -90, '5'), (80, 112, 'R'))) + path(ball(0, 0, 27, INK) + ball(-7, -8, 8, '#ffffff66'), s, 9)) + put(376, 250, rect(-50, -128, 100, 256, WHITE, 24, f'stroke="{B}" stroke-width="9"') + ''.join(word(20, -78 + i * 44, n, 29, BD) for i, n in enumerate('PRNDL')) + path(rect(-34, -13, 34, 26, AMBER, 8), [(0, t(0, -88)), (20, t(0, -88)), (30, t(0, -44)), (45, t(0, -44)), (55, t(0, 0)), (65, t(0, 0)), (75, t(0, 44)), (95, t(0, 44)), (100, t(0, -88))], 9))
def axle():
    return disc() + rect(100, 226, 290, 28, STEEL, 8, f'stroke="{DARK}" stroke-width="5"') + ''.join(put(x, 240, g(K('0%{transform:translateY(-10px);opacity:0}20%,80%{opacity:1}100%{transform:translateY(10px);opacity:0}', .8, 'linear', d), line('M0-3V3', WHITE, 7))) for x, d in ((140, 0), (170, .2), (200, .4), (260, .6), (290, .1))) + put(110, 240, ball(0, 0, 80, MID, f'stroke="{DARK}" stroke-width="7"') + turn(cog(58, 12, B), 3)) + put(370, 240, rect(-34, -132, 80, 264, INK, 26) + f'<clipPath id="ax-c"><rect x="-34" y="-132" width="80" height="264" rx="26"/></clipPath><g clip-path="url(#ax-c)">' + g(K('to{transform:translateY(48px)}', .8, 'linear'), ''.join(line(f'M-34 {y}L6 {y + 18}L46 {y}', '#59636c', 9) for y in range(-200, 160, 24))) + '</g>') + put(230, 126, path(line('M-60 0H40', OK, 15) + fill('M36-24 74 0 36 24Z', OK), [(0, t(-20), .3), (50, t(14), 1), (100, t(-20), .3)], 1.8))
def grease():
    return disc() + put(200, 270, turn(cog(110, 14, MID), 7)) + put(344, 330, turn(put(0, 0, cog(62, 8, B), 1, 12), 4, -1)) + put(330, 120, sway(can(AMBER, 'OIL'), -48, -36, 3), .85) + ''.join(put(252, 146, path(drop(.8, '#c08a12'), [(0, t(0, 0, 0, .4), 0), (15, t(0, 4), 1), (85, t(-6, 44), 1), (100, t(-6, 50), 0)], 1.1, 'ease-in', i * .55)) for i in range(2)) + put(84, 116, sway(spanner(B), 26, 50, 1.8), .72)
def pedals():
    ped = lambda x, w, c, d: put(x, 140, path(line('M0 0V120', DARK, 14) + rect(-w / 2, 110, w, 70, INK, 10) + ''.join(line(f'M{-w / 2 + 12} {126 + i * 14}H{w / 2 - 12}', '#5d666e', 5) for i in range(4)), [(0, t()), (20 + d, t()), (32 + d, 'translate(0px,34px) scale(1,.86)'), (46 + d, 'translate(0px,34px) scale(1,.86)'), (58 + d, t()), (100, t())], 5))
    return disc() + rect(86, 116, 308, 34, B, 10) + ped(140, 74, B, 0) + ped(238, 84, B, 18) + ped(338, 58, B, 36)

# ── chassis, steering and brakes ──
def chassis():
    w = lambda x, y: put(x, y, rect(-25, -46, 50, 92, INK, 14) + line('M-14-30 14-22M-14-6 14 2M-14 18 14 26', '#59636c', 5))
    return disc() + rect(160, 60, 26, 360, B, 9) + rect(294, 60, 26, 360, B, 9) + ''.join(rect(160, y, 160, 20, B, 6) for y in (76, 190, 290, 384)) + line('M96 118H384M96 356H384', MID, 15) + put(96, 118, sway(w(0, 0), -16, 16, 3)) + put(384, 118, sway(w(0, 0), -16, 16, 3)) + w(96, 356) + w(384, 356) + rect(204, 100, 72, 78, STEEL, 9, f'stroke="{DARK}" stroke-width="5"') + line('M240 178V340', DARK, 13) + put(240, 356, ball(0, 0, 27, AMBER, f'stroke="{DARK}" stroke-width="5"')) + ''.join(put(x, y, pulse(coil(26, 5, 36, OK, 6), 1.1, 1.4)) for x, y in ((136, 338), (344, 338)))
def cockpit():
    return disc() + fill('M34 210Q240 130 446 210V270H34Z', DARK) + put(200, 196, gauge(44, -90, 40, 4, False)) + put(290, 196, gauge(34, -60, 0, 5)) + put(190, 288, sway(wheel(100), -34, 34, 3.4)) + ''.join(put(x, 380, bob(line('M0-40V20', DARK, 11) + rect(-w / 2, 14, w, 44, INK, 8), 0, 12, 2, d)) for x, w, d in ((330, 34, 0), (376, 40, .7))) + put(344, 300, line('M0 30V-10', DARK, 10) + sway(ball(0, -20, 17, INK), -8, 8, 2))
def steer():
    w = rect(-30, -58, 60, 116, INK, 17) + line('M-17-38 17-28M-17-8 17 2M-17 22 17 32', '#59636c', 6)
    return disc() + line('M96 130H384', MID, 17) + put(96, 130, sway(w, -26, 26, 3.6)) + put(384, 130, sway(w, -26, 26, 3.6)) + bob(line('M116 176H364', STEEL, 13), 0, 0, 3.6) + line('M240 130V300', DARK, 13) + rect(208, 108, 64, 44, B, 9) + put(240, 330, sway(wheel(96), -60, 60, 3.6)) 
def rack():
    N = ''.join(rect(-150 + i * 18, -12, 9, 14, WHITE) for i in range(17))
    return disc() + bob(rect(60, 268, 360, 30, STEEL, 8, f'stroke="{DARK}" stroke-width="5"') + put(240, 272, N) + ball(60, 283, 18, B) + ball(420, 283, 18, B), -44, 0, 3.6).replace('0px)}}', '0px)}}') + put(240, 226, sway(cog(54, 12, B), 48, -48, 3.6)) + line('M240 220V120', DARK, 16) + put(240, 92, sway(wheel(66), 48, -48, 3.6)) + ball(240, 226, 13, DARK) + ''.join(put(x, 396, sway(rect(-28, -52, 56, 104, INK, 16) + line('M-15-32 15-22M-15-4 15 6M-15 24 15 34', '#59636c', 6), 20, -20, 3.6)) for x in (110, 370)) + line('M150 396H330', MID, 13)
def hydraulic():
    return disc() + put(130, 130, ball(0, 0, 68, WHITE, f'stroke="{DARK}" stroke-width="9"') + turn(''.join(f'<path d="M0-8Q26-20 22-48Q0-36 0-8Z" fill="{B}" transform="rotate({a})"/>' for a in range(0, 360, 60)) + ball(0, 0, 12, DARK), 1.2)) + line('M198 130H350V250', DARK, 30) + line('M198 130H350V250', '#f7d6cf', 18) + flow('M198 130H350V250', RED, 10, '3 16', .6) + rect(110, 256, 290, 84, WHITE, 12, f'stroke="{DARK}" stroke-width="9"') + rect(118, 264, 274, 68, '#f7b7aa', 6) + bob(rect(180, 264, 22, 68, DARK, 4) + rect(24, 288, 168, 20, STEEL, 6, f'stroke="{DARK}" stroke-width="4"') + ball(26, 298, 17, B), 90, 0, 3.4) + put(300, 404, sway(wheel(54), -44, 44, 3.4))
def braking():
    return scene(cloud(100, 70) + cloud(370, 60, .8, 12) + hills(270) + street(330, 110) + ''.join(line(f'M{x} 416H{x + 36}', '#0f1316', 10) for x in range(-20, 190, 52)) + put(196, 428, path(car(B, 0, stop=True), [(0, t(-340)), (30, t(-60)), (48, t(20, 0, 2)), (54, t(16, 0, 0)), (100, t(16))], 5, 'ease-out'), 1.1) + put(410, 330, post(150) + put(0, -166, fill('M-20-48H20L48-20V20L20 48H-20L-48 20V-20Z', RED, 'stroke="#fff" stroke-width="5"') + word(0, 11, 'STOP', 29, WHITE))) + put(196, 230, seen(line('M-52 14Q-66-20-44-44M52 14Q66-20 44-44', RED, 9), 40, 90, 5)))
def foot_brake():
    shoe = fill('M-96-40Q-96-96-60-100L-26-96Q-16-50 34-32 78-16 80 14V26H-96Z', '#6b4226') + rect(-98, 24, 182, 18, INK, 6) + line('M-24-70 4-82M-10-50 18-62', '#e9d9c8', 7)
    return disc() + line('M348 60V200', DARK, 18) + put(348, 60, path(line('M0 0-40 200', DARK, 20) + put(-46, 214, rect(-20, -54, 26, 108, INK, 9), 1, 14), [(0, t()), (30, t()), (45, t(0, 0, -16)), (80, t(0, 0, -16)), (100, t())], 3)) + put(192, 296, path(put(0, 0, shoe, 1, -26), [(0, t(-30, 10)), (30, t(-6, 0)), (45, t(48, 12)), (80, t(48, 12)), (100, t(-30, 10))], 3)) + put(96, 116, blink(ball(0, 0, 32, '#ff5a4a') + ball(0, 0, 50, '#ff5a4a', 'opacity=".25"'), 3, 1.3, .15))
def drum():
    shoe = lambda s: f'<path d="M{s * 20} -112A114 114 0 0 {1 if s > 0 else 0} {s * 20} 112" fill="none" stroke="{B}" stroke-width="30"/><path d="M{s * 22} -130A132 132 0 0 {1 if s > 0 else 0} {s * 22} 130" fill="none" stroke="{AMBER}" stroke-width="13"/>'
    return disc() + put(240, 240, turn(ball(0, 0, 190, DARK) + ball(0, 0, 166, STEEL) + ''.join(f'<rect x="-9" y="-190" width="18" height="24" fill="#6b747d" transform="rotate({a})"/>' for a in range(0, 360, 30)), 5) + ball(0, 0, 154, WHITE) + bob(shoe(-1), -9, 0, 2) + bob(shoe(1), 9, 0, 2) + rect(-46, -128, 92, 38, RED, 10, f'stroke="{DARK}" stroke-width="5"') + put(0, -109, flow('M-34 0H34', WHITE, 6, '3 12', .8)) + line('M-70-40H70', DARK, 6) + ball(0, 0, 36, MID, f'stroke="{DARK}" stroke-width="6"') + ball(0, 0, 13, WHITE) + rect(-26, 98, 52, 26, DARK, 8))
def skid():
    return scene(rect(0, 0, 480, 480, ROAD) + line('M30-10V490M450-10V490', WHITE, 8) + flow('M240 500V-20', AMBER, 9, '46 34', 1.2) + ''.join(tree(0, 0, 0) for _ in ()) + line('M176 480Q168 380 196 300M250 480Q246 390 268 320', '#0d1113', 17) + put(226, 230, sway(rect(-48, -88, 96, 176, B, 28) + fill('M-37-40Q0-60 37-40L31-8H-31Z', GLASS) + fill('M-31 48H31L35 66Q0 78-35 66Z', GLASS) + blink(rect(-42, 78, 24, 11, '#ff3b30', 4) + rect(18, 78, 24, 11, '#ff3b30', 4), .5, 0, .5), 4, 16, 1.6), 1.05) + put(240, 74, pulse(tri(54, line('M0-26V6', INK, 12) + ball(0, 22, 7, INK)), 1.1, 1.2)))
def downhill():
    return scene(sun(80, 80) + cloud(330, 70) + fill('M0 200 480 400V480H0Z', GRASS) + line('M-20 232 500 448', ROAD, 64) + line('M-20 232 500 448', AMBER, 5, 'stroke-dasharray="26 20"') + put(230, 312, g(K('0%,100%{transform:rotate(22.500deg) translateX(-16px)}50%{transform:rotate(22.500deg) translateX(14px)}', 4), lorry(B, 1.8)), .92) + put(390, 190, gauge(72, 10, -40, 4, False)))
def brake_fluid():
    return disc() + rect(150, 170, 180, 190, '#ffffffcc', 18, f'stroke="{DARK}" stroke-width="9"') + rect(186, 138, 108, 36, INK, 9) + f'<clipPath id="bf-c"><rect x="159" y="179" width="162" height="172" rx="11"/></clipPath><g clip-path="url(#bf-c)">' + g(K('0%{transform:translateY(120px)}60%,100%{transform:translateY(36px)}', 5), rect(150, 170, 180, 200, AMBER) + flow('M140 170H340', '#fff5d6', 6, '16 14', 1.2)) + '</g>' + line('M330 210H362M330 316H362', RED, 8) + word(392, 219, 'MAX', 22, DARK) + word(388, 325, 'MIN', 22, DARK) + rect(196, 360, 88, 44, STEEL, 7, f'stroke="{DARK}" stroke-width="6"') + line('M196 384H70', DARK, 15) + flow('M196 384H60', AMBER, 7, '3 15', .9) + put(100, 190, sway(spanner(B), 14, 36, 1.8), .85)

# ── springs, tyres and body ──
def springs():
    k = K('0%,100%{transform:scaleY(1)}50%{transform:scaleY(.72)}', 1.2)
    b = lambda inner: g(K('0%,100%{transform:translateY(0)}50%{transform:translateY(34px)}', 1.2), inner)
    return disc() + b(rect(80, 92, 320, 36, B, 11)) + put(160, 368, g(k, put(0, -240, coil(96, 8, 240, OK, 18)))) + put(326, 368, rect(-30, -140, 60, 140, DARK, 11)) + b(put(326, 128, rect(-11, 0, 22, 130, STEEL, 5, f'stroke="{DARK}" stroke-width="4"'))) + rect(80, 366, 320, 26, DARK, 9) + put(240, 60, path(fill('M-13-40H13V-8H34L0 28-34-8H-13Z', AMBER), [(0, t(0, -8)), (50, t(0, 16)), (100, t(0, -8))], 1.2))
def bumpy():
    d = 'M-120 400Q-90 340-60 400T0 400 60 400 120 400 180 400 240 400 300 400 360 400 420 400 480 400 540 400 600 400'
    return scene(sun(400, 80) + cloud(120, 80) + hills(270) + g(K('to{transform:translateX(-120px)}', 1, 'linear'), fill('M-120 400Q-90 350-60 400T0 400 60 400 120 400 180 400 240 400 300 400 360 400 420 400 480 400 540 400 600 400 660 400V500H-120Z', ROAD)) + put(240, 396, sway(bob(car(B, .7, face=driver()), 0, -20, .5), -5, 5, .5), 1.15) + ''.join(put(x, 210, blink(line('M-14 14 0-8 14 14', RED, 8), .5, d)) for x, d in ((170, 0), (300, .25))))
def tyre_big(): return disc() + rect(60, 398, 360, 18, ROAD, 9) + put(240, 234, big_wheel(166, 6)) + ''.join(line(f'M{x} {y}h-44', '#c3cad0', 9) for x, y in ((66, 150), (54, 210), (66, 270)))
def pump_tyre():
    return disc() + put(172, 262, big_wheel(126, 0)) + put(362, 158, gauge(76, -100, -6, 4, False)) + line('M362 234V330H292', DARK, 13) + flow('M362 234V330H296', '#7fc3ea', 6, '3 16', .7) + put(420, 330, '') + put(384, 398, rect(-58, 0, 116, 18, DARK, 6) + rect(-20, -90, 40, 92, B, 8) + bob(line('M0-90V-130', STEEL, 11) + rect(-38, -146, 76, 17, INK, 8), 0, 34, 1.1)) + put(76, 108, pulse(tick(True, 36), 1.1))
def body_shell():
    return disc() + put(240, 356, line('M-150-20H160', DARK, 15) + put(-86, -8, tyre(38, 2)) + put(96, -8, tyre(38, 2)) + rect(96, -72, 70, 46, STEEL, 6, f'stroke="{DARK}" stroke-width="4"') + rect(-28, -66, 46, 36, '#f08a3c', 7) + rect(-34, -104, 16, 70, '#f08a3c', 7)) + put(240, 356, path(fill('M-170-28Q-170-78-128-84L-82-90-38-142Q-28-152-8-152H58Q76-152 90-140L130-92 158-84Q176-78 176-58V-28H142A48 48 0 0 0 50-28H-38A48 48 0 0 0-134-28Z', B) + fill('M-58-94-28-132Q-22-138-14-138H10V-94ZM24-94V-138H56Q70-138 78-130L108-94Z', GLASS) + rect(162, -72, 15, 15, '#fff3b0', 4) + line('M17-90V-32', '#00000033', 4), [(0, t(0, -120)), (35, t()), (75, t()), (100, t(0, -120))], 6))
def door_check():
    b = 'M-58-50-40-128Q-38-138-24-138H24Q38-138 40-128L58-50Z'
    door = lambda s: put(s * 66, -52, g(K(f'0%,20%{{transform:skewY({s * 24}deg) scaleX(1)}}60%,85%{{transform:skewY(0) scaleX(.06)}}100%{{transform:skewY({s * 24}deg) scaleX(1)}}', 4), fill(f'M0-10H{s * 84}V48H0Z', B) + fill(f'M0-10 {s * 12}-66H{s * 66}L{s * 84}-10Z', '#dcebf3', f'stroke="{B}" stroke-width="8"')))
    return disc() + put(240, 350, fill(b, B) + fill('M-46-56-32-124H32L46-56Z', GLASS) + rect(-70, -58, 140, 62, B, 14) + rect(-62, -2, 28, 26, INK, 6) + rect(34, -2, 28, 26, INK, 6) + ball(-48, -30, 13, '#fff3b0') + ball(48, -30, 13, '#fff3b0') + rect(-24, -34, 48, 18, DARK, 5) + door(-1) + door(1), 1.32) + put(240, 86, pulse(tick(True, 40), 1.1))

ALL = [car_parts, engine_run, boost, engine_layers, valves, cam, crank_piston, crankshaft, fuels, care_engine, weak, smokes, helpers, fuel_line, mixture, injector, clean_fuel, heat_share, fins, radiator, water_pump, thermostat, too_hot, hood_open, pour_water, oiled_gears, oil_parts,
       four_electric, spark_plug, wires, key_turn, battery_pic, battery_care, alternator, belt, lamps, plates, grind, shifter, axle, grease, pedals, chassis, cockpit, steer, rack, hydraulic, braking, foot_brake, drum, skid, downhill, brake_fluid, springs, bumpy, tyre_big, pump_tyre, body_shell, door_check]

def petrol_parts():
    it = lambda x, y, i, d: put(x, y, pulse(bubble(66, i), 1.07, 2.4, d))
    tank_ = rect(-38, -20, 76, 44, WHITE, 8, f'stroke="{DARK}" stroke-width="6"') + rect(-32, 0, 64, 19, '#f0a818', 4) + rect(12, -34, 18, 14, DARK, 3)
    pump_ = ball(0, 0, 32, BT, f'stroke="{DARK}" stroke-width="6"') + turn(line('M-17 0H17M0-17V17', B, 9), 1.2)
    filt = rect(-22, -36, 44, 72, '#fdf4dd', 8, f'stroke="{DARK}" stroke-width="6"') + ''.join(line(f'M{x} -24V24', '#c3a968', 5) for x in (-10, 0, 10))
    return disc() + line('M126 130H350V350H130', DARK, 17) + flow('M126 130H350V350H130', '#f0a818', 8, '3 16', .8) + it(126, 130, tank_, 0) + it(350, 130, pump_, .6) + it(350, 350, filt, 1.2) + it(130, 350, put(0, 0, spark(1.1)), 1.8)
def change_bulb():
    return disc() + put(250, 200, fill('M-170-92H20Q104-92 104 0T20 92H-170Z', B) + rect(24, -74, 46, 148, '#fff8dc', 23) + blink(put(70, 0, fill('M0-60 130-104V104L0 60Z', '#ffe98a', 'opacity=".6"')), 3, 0, .05), .9) + put(150, 380, sway(bulb(), -12, 12, 2), 1.3) + put(300, 382, rect(-52, -26, 104, 52, GLASS, 10, f'stroke="{DARK}" stroke-width="6"') + rect(-66, -20, 20, 40, MID, 4) + rect(46, -20, 20, 40, MID, 4) + line('M-40 0Q-20-20 0 0T40 0', RED, 6))
def three_gears():
    row = lambda y, rs, cols, way, off: ''.join(put(x, y, turn(put(0, 0, cog(r, r // 6, c), 1, off), r / 21, way)) for x, r, c in zip((98, 250, 392), rs, cols))
    return disc() + rect(40, 170, 400, 14, STEEL, 5) + rect(40, 296, 400, 14, STEEL, 5) + row(177, (42, 66, 84), (AMBER, B, OK), 1, 0) + row(303, (84, 60, 42), (MID, MID, MID), -1, 9)
def propshaft():
    tube = rect(92, 214, 296, 52, STEEL, 12, f'stroke="{DARK}" stroke-width="7"') + f'<clipPath id="ps-c"><rect x="96" y="218" width="288" height="44" rx="9"/></clipPath><g clip-path="url(#ps-c)">' + g(K('to{transform:translateY(44px)}', .9, 'linear'), ''.join(line(f'M80 {y}H400', c, w) for y, c, w in ((180, WHITE, 8), (196, '#8b949c', 6), (224, WHITE, 8), (240, '#8b949c', 6)))) + '</g>'
    joint = lambda x: put(x, 240, rect(-22, -46, 44, 92, DARK, 12) + turn(ball(0, 0, 27, AMBER) + line('M-18 0H18M0-18V18', DARK, 9), 1.8))
    return disc() + sway_at(240, 240, tube + joint(84) + joint(396)) + put(120, 96, turn(cog(48, 10, B), 2.4)) + put(196, 96, turn(put(0, 0, cog(48, 10, MID), 1, 18), 2.4, -1)) + put(330, 380, big_wheel(62, 1.6))
def sway_at(x, y, inner): return put(x, y, sway(put(-x, -y, inner), -6, 6, 3))
def pull_side():
    top = rect(-36, -66, 72, 132, B, 21) + fill('M-28-30Q0-45 28-30L23-6H-23Z', GLASS) + fill('M-23 36H23L26 50Q0 59-26 50Z', GLASS) + rect(-29, -66, 15, 8, '#fff3b0', 3) + rect(14, -66, 15, 8, '#fff3b0', 3)
    return scene(rect(110, 0, 260, 480, ROAD) + line('M126-10V490M354-10V490', WHITE, 7) + flow('M240 520V-20', AMBER, 9, '46 34', 1) + line('M200 440V60', WHITE, 5, 'stroke-dasharray="4 16" opacity=".5"') + put(200, 260, path(top, [(0, t(0, 60)), (30, t(0, 20)), (70, t(96, -70, 16)), (85, t(96, -70, 16), 1), (92, t(96, -70, 16), 0), (93, t(0, 60), 0), (100, t(0, 60), 1)], 5)) + put(300, 110, blink(line('M-50 0H20', RED, 14) + fill('M16-24 54 0 16 24Z', RED), 1.2)) + ''.join(tree(x, y, .8) for x, y in ((54, 150), (56, 380), (426, 220), (424, 440))), GRASS)
def mud():
    return scene(cloud(110, 80) + cloud(370, 60, .8, 12) + hills(270) + rect(0, 350, 480, 140, '#8a6238') + fill('M20 396Q60 366 120 372T260 370 400 374 462 398Q440 430 240 430T20 396Z', '#6b4a28') + put(236, 392, sway(rect(-134, -124, 168, 82, OK, 12) + fill('M30-116H70L104-72H128Q138-70 138-58V-34H30Z', OK) + rect(-120, -110, 60, 42, GLASS, 5) + rect(-48, -110, 60, 42, GLASS, 5) + fill('M40-104H64L88-72H40Z', GLASS) + rect(-134, -46, 272, 20, DARK, 6) + put(-82, -14, big_wheel(40, .9)) + put(84, -14, big_wheel(40, .9)), -4, 2, .8), 1.15)
        + ''.join(put(x, 380, path(ball(0, 0, 9, '#6b4a28'), [(0, t(), 0), (10, t(-6, -10), 1), (60, t(dx, -60), 1), (100, t(dx * 1.7, 6), 0)], .9, 'linear', d)) for x, dx, d in ((120, -50, 0), (130, -74, .3), (110, -34, .6), (312, -44, .15), (322, -66, .5))))
def auto_lever():
    return disc() + rect(130, 50, 220, 380, WHITE, 34, f'stroke="{B}" stroke-width="11"') + ''.join(word(290, 122 + i * 70, n, 50, BD) for i, n in enumerate('PRNDL')) + rect(186, 90, 22, 300, PALE, 11, f'stroke="{DARK}" stroke-width="5"') + put(197, 104, path(rect(-34, -22, 68, 44, INK, 16) + rect(-22, -5, 44, 10, AMBER, 5), [(0, t()), (14, t()), (20, t(0, 70)), (34, t(0, 70)), (40, t(0, 140)), (54, t(0, 140)), (60, t(0, 210)), (74, t(0, 210)), (80, t(0, 280)), (94, t(0, 280)), (100, t())], 10))
ALL += [petrol_parts, change_bulb, three_gears, propshaft, pull_side, mud, auto_lever]
