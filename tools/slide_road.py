"""Slide pictures for the signs, rules and safe-driving courses."""
from slide_kit import *

def quiz():      # 300 wide place on a coloured panel: a traffic light that thinks
    return put(240, 470, lights(None), 1.75) + put(372, 120, sway(word(0, 30, '?', 120, AMBER), -10, 10, 3)) + put(96, 210, sway(word(0, 24, '?', 76, WHITE), 12, -8, 3.6))
def remember():
    lines = ''.join(rect(-56, y, 112, 9, '#d5dade', 4) + put(-82, y + 4, seen(line('M-10 0-3 8 12-10', OK, 8), 8 + i * 16, 92, 9)) for i, y in enumerate((-78, -34, 10, 54, 98)))
    pen = put(132, 0, path(put(0, 0, fill('M-10-110H12V0L1 24-10 0Z', B, 'stroke="#fff" stroke-width="4"') + fill('M-10 0H12L1 24Z', '#f6dcb8') + fill('M-3 14H5L1 24Z', INK), 1.1, 32), [(0, t(0, 120)), (8, t(0, 130)), (12, t(8, 122)), (20, t(0, 180)), (24, t(0, 180)), (28, t(8, 171)), (36, t(0, 230)), (40, t(0, 230)), (44, t(8, 220)), (52, t(0, 280)), (56, t(0, 280)), (60, t(8, 270)), (68, t(0, 328)), (72, t(0, 328)), (76, t(8, 318)), (88, t(150, 250)), (100, t(150, 250))], 9))
    return put(220, 240, rect(-130, -160, 260, 330, WHITE, 18) + rect(-130, -160, 260, 46, AMBER, 18) + rect(-130, -134, 260, 20, AMBER) + ''.join(rect(x, -180, 12, 40, DARK, 6) for x in (-84, -28, 28, 74)) + lines, 1.12) + pen

# ── signs ──
def three_signs():
    a = lambda x, h, d, s: put(x, 420, path(put(0, 0, post(h) + put(0, -h, sway(s, -3, 3, 4, d))), [(0, t(0, 0))], 4))
    return scene(sun(410, 70) + cloud(110, 80) + hills(320) + rect(0, 420, 480, 60, ROAD) + line('M0 450H480', AMBER, 6, 'stroke-dasharray="34 24"')
        + a(96, 200, 0, tri(62, line('M0-30V6', INK, 13) + ball(0, 24, 7, INK))) + a(240, 260, 1, ring(58, line('M-26 0H26', INK, 15)))
        + a(384, 190, 2, rect(-54, -54, 108, 108, '#1f6fc4', 14, 'stroke="#fff" stroke-width="6"') + word(0, 26, 'P', 78, WHITE)))
def priority():
    octa = 'M-24-58H24L58-24V24L24 58H-24L-58 24V-24Z'
    return scene(cloud(120, 70) + cloud(380, 110, .8, 12) + hills(300) + street(356, 90) + put(392, 356, post(230) + put(0, -230, pulse(fill(octa, RED, 'stroke="#fff" stroke-width="6"') + word(0, 13, 'STOP', 36, WHITE), 1.06)))
        + put(92, 356, post(190) + put(0, -200, put(0, 0, tri(56), 1, 180))) + put(190, 436, path(car(B, 0, stop=True), [(0, t(-330)), (35, t(0)), (70, t(0)), (100, t(480))], 7), .9))

# ── road lines ──
def road_lines():
    dash = lambda: ''.join(g(K('0%{transform:translateY(0) scale(.02)}100%{transform:translateY(330px) scale(1.7)}', 2.4, 'cubic-bezier(.6,.05,.9,.4)', i * .4), rect(-9, 0, 18, 46, AMBER)) for i in range(6))
    return scene(sun(376, 74) + cloud(120, 76) + hills(230) + fill('M0 210H480V480H0Z', GRASS) + fill('M222 190H258L520 480H-40Z', ROAD) + line('M224 194L-10 480M256 194L490 480', WHITE, 8)
        + put(240, 190, dash()) + ''.join(tree(x, y, s) for x, y, s in ((60, 262, .7), (150, 226, .4), (418, 262, .7), (330, 226, .4)))
        + put(330, 470, bob(rect(-54, -62, 108, 52, B, 16) + fill('M-42-62-28-98H28L42-62Z', B) + fill('M-32-64-22-90H22L32-64Z', GLASS) + rect(-48, -46, 20, 12, '#ff5a4a', 4) + rect(28, -46, 20, 12, '#ff5a4a', 4) + rect(-46, -12, 20, 16, INK, 4) + rect(26, -12, 20, 16, INK, 4), -3, -4, .9)))
def line_groups():
    z = lambda: ''.join(rect(196 + i * 0, 150 + i * 30, 88, 16, WHITE) for i in range(7))
    return scene(rect(0, 126, 480, 228, ROAD) + line('M0 140H480M0 340H480', WHITE, 5) + ''.join(tree(x, y, .6) for x, y in ((60, 116), (420, 110), (110, 440), (380, 450)))
        + blink(line('M-10 240H176M304 240H500', AMBER, 9, 'stroke-dasharray="34 24"'), 5, 0, .25) + blink(z(), 5, 2.5, .25)
        + put(240, 0, path(put(0, 0, walker('#f08a3c'), .72), [(0, t(0, 96)), (50, t(0, 370)), (50.1, t(0, 370)), (100, t(0, 96))], 10)) + put(80, 300, rect(-46, -24, 92, 48, B, 14) + rect(-26, -18, 48, 36, GLASS, 8) + rect(-14, -21, 26, 42, B, 6)), GRASS)
def traffic():
    donkey = put(0, 0, fill('M-46-58Q-46-72-30-72H26L44-98 58-92 54-84 70-70 64-60 48-64 36-42H-40Q-46-46-46-58Z', '#8d8378') + line('M44-98 40-116M54-94 56-112', '#8d8378', 8) + ''.join(put(x, -46, sway(line('M0 0V42', '#7a7066', 9), 16, -16, 1, d)) for x, d in ((-34, 0), (-22, .5), (18, .5), (30, 0))) + ball(56, -80, 3, INK) + rect(-26, -84, 34, 20, '#c98a3a', 6))
    return scene(rect(0, 0, 480, 190, '#cfe6f2') + rect(0, 190, 480, 90, '#7fbbe0') + flow('M-60 224H560', '#ffffff', 5, '30 40', 5) + flow('M-60 256H560', '#ffffff', 5, '24 50', 4)
        + put(0, 60, path(fill('M-60 0Q-66-14-52-14H30Q56-12 62 0 58 10 40 10H-46Q-58 8-60 0Z', WHITE) + fill('M-6 6-34 34H-18L18 6ZM-54-12-66-36H-52L-34-12Z', B) + ''.join(ball(x, -3, 4, '#7fb6d6') for x in range(-30, 40, 14)), [(0, t(-90, 20, -4)), (100, t(570, -10, -4))], 9, 'linear'))
        + put(330, 226, bob(fill('M-90-14H90L70 20H-68Z', B) + rect(-50, -40, 84, 26, WHITE, 4) + rect(-10, -64, 20, 26, RED) + ''.join(ball(x, -27, 4, '#7fb6d6') for x in (-36, -18, 0, 18)), -12, 5, 5))
        + rect(0, 280, 480, 14, '#e6dfd0') + rect(0, 294, 480, 110, ROAD) + line('M0 350H480', AMBER, 6, 'stroke-dasharray="34 24"') + rect(0, 404, 480, 80, '#e6dfd0')
        + put(0, 392, path(put(0, 0, car(AMBER, .9), .8), [(0, t(-130)), (100, t(610))], 6, 'linear')) + put(0, 462, path(put(0, 0, walker(B), .8), [(0, t(-40)), (100, t(520))], 14, 'linear')) + put(0, 466, path(donkey, [(0, t(-240)), (100, t(660))], 16, 'linear', delay=6)))
def flash_red():
    return scene(town(330) + street(330, 100) + rect(330, 336, 16, 90, WHITE) + put(406, 330, lights('r'), 1.35) + put(180, 416, path(car(B, 0, stop=True), [(0, t(-340)), (30, t(0)), (100, t(0))], 8), 1.05))
def town_road():
    return scene(fill('M0 0H480V480H0Z', SKY) + hills(250) + rect(230, 120, 260, 180, '#00000000') + put(210, 74, town(230)) + tree(56, 290, .8) + tree(140, 300, .65) + street(310, 100, -1)
        + put(240, 398, bob(car(B, .8), 0, -3, .7), 1.1))
def road_map():
    pin = lambda x, y, c, d: put(x, y, bob(fill('M0 0Q-26-32-26-52A26 26 0 0 1 26-52Q26-32 0 0Z', c) + ball(0, -52, 10, WHITE), 0, -10, 2, d))
    a, b, c = 'M70 390Q120 250 240 250T420 96', 'M240 250Q300 330 410 330', 'M240 250Q170 190 110 110'
    way = lambda d, w, col: line(d, ROAD, w + 8) + flow(d, col, 5, '18 16', 1.1)
    return put(240, 240, rect(-220, -200, 440, 400, '#f7efdc', 26) + fill('M-220-60Q-120-120-60-190L-190-200Q-220-200-220-174Z', LEAF2) + fill('M60 200Q100 120 220 110V174Q220 200 194 200Z', LEAF2) + line('M-220 60Q-100 20 0 90T220 20', '#9fcfe8', 16)) + way(a, 30, AMBER) + way(b, 20, WHITE) + way(c, 12, WHITE) + pin(70, 390, B, 0) + pin(420, 96, B, .4) + pin(410, 330, OK, .8) + pin(110, 110, AMBER, 1.2) + ball(240, 250, 14, WHITE, f'stroke="{INK}" stroke-width="6"')
def fifty():
    return scene(town(340) + street(340, 100, -1) + put(130, 330, post(150) + put(0, -170, pulse(ring(82, word(0, 28, '50', 78)), 1.05))) + put(330, 210, gauge(96, -80, -8, 4, False) + word(0, 62, 'km/h', 20, DARK)) + put(270, 430, bob(car(B, .7), 0, -3, .7)))
def no_stop(place):
    return lambda: scene(cloud(90, 60) + cloud(360, 50, .8, 12) + place + street(340, 100) + put(394, 340, post(140) + put(0, -160, ball(0, 0, 48, '#1f5fb0', f'stroke="{RED}" stroke-width="11"') + line('M-31-31 31 31M31-31-31 31', RED, 10)))
        + put(200, 428, car(B, 0) + put(0, -150, pulse(tick(False, 30), 1.15, 1.4)), 1))
def hospital():
    return no_stop(rect(40, 110, 270, 230, WHITE, 8, 'stroke="#c6ccd1" stroke-width="4"') + rect(130, 70, 90, 60, WHITE, 8, 'stroke="#c6ccd1" stroke-width="4"') + put(175, 100, pulse(rect(-8, -24, 16, 48, RED, 3) + rect(-24, -8, 48, 16, RED, 3), 1.12)) + ''.join(rect(x, y, 34, 34, GLASS, 4) for x in (62, 112, 206, 256) for y in (150, 206)) + rect(140, 262, 70, 78, '#9fc6dd', 4) + line('M175 262V340', WHITE, 5))()
def bus_stop():
    return no_stop(rect(60, 190, 210, 16, B, 6) + rect(72, 200, 10, 140, MID) + rect(250, 200, 10, 140, MID) + rect(82, 210, 168, 90, GLASS, 0, 'opacity=".8"') + rect(100, 296, 120, 12, '#c98a3a', 4) + put(128, 340, person('#f08a3c'), .9) + put(196, 340, person(OK, skin=SKIN2), .9) + put(300, 340, post(200) + put(0, -196, rect(-30, -30, 60, 60, '#1f6fc4', 10) + rect(-19, -16, 38, 28, WHITE, 5) + ball(-10, 14, 5, WHITE) + ball(10, 14, 5, WHITE))))()
def railway():
    sleepers = ''.join(rect(x, 330, 14, 26, '#8a6a4a') for x in range(-10, 490, 34))
    train = rect(-170, -112, 300, 92, B, 14) + fill('M130-112Q176-104 184-50V-20H120V-112Z', B) + rect(-170, -52, 354, 12, AMBER) + ''.join(rect(x, -96, 40, 34, GLASS, 5) for x in (-154, -100, -46, 8, 62)) + fill('M128-96Q156-92 164-62H128Z', GLASS) + ''.join(put(x, -14, tyre(15, .8)) for x in (-140, -90, 20, 70, 140))
    return scene(cloud(110, 70) + hills(270) + rect(0, 300, 480, 190, GRASS) + rect(0, 326, 480, 34, '#c9bfae') + sleepers + line('M0 332H480M0 350H480', DARK, 6) + put(0, 346, path(train, [(0, t(-220)), (55, t(720)), (100, t(720))], 9, 'linear'))
        + rect(180, 360, 120, 130, ROAD) + line('M240 372V480', AMBER, 6, 'stroke-dasharray="22 16"') + put(100, 420, post(190) + put(0, -190, line('M-46-26 46 26M46-26-46 26', RED, 20) + line('M-46-26 46 26M46-26-46 26', WHITE, 11)) + blink(ball(-20, -130, 13, '#ff3b30'), .9) + blink(ball(20, -130, 13, '#ff3b30'), .9, .45)) + put(240, 474, rect(-38, -58, 76, 46, AMBER, 13) + fill('M-30-58-20-86H20L30-58Z', AMBER) + fill('M-23-60-15-80H15L23-60Z', GLASS) + blink(rect(-34, -46, 16, 10, '#ff5a4a', 4) + rect(18, -46, 16, 10, '#ff5a4a', 4), 2, 0, .6)))
def bridge():
    return scene(cloud(100, 60) + cloud(370, 90, .7, 12) + hills(260) + rect(0, 380, 480, 100, '#7fbbe0') + flow('M-60 420H560', WHITE, 5, '30 40', 5) + flow('M-60 452H560', WHITE, 5, '24 46', 4)
        + fill('M0 300H480V336H0Z', ROAD) + ''.join(fill(f'M{x} 336H{x + 160}V420H{x + 140}Q{x + 140} 356 {x + 80} 356T{x + 20} 420H{x}Z', '#c9bfae') for x in (0, 160, 320)) + line('M0 266H480', '#b8ad9a', 8) + ''.join(line(f'M{x} 266V300', '#b8ad9a', 7) for x in range(20, 480, 44)) + put(240, 316, car(B, 0) + put(0, -152, pulse(tick(False, 34), 1.15, 1.4))))
def abreast():
    up = lambda c: rect(-34, -62, 68, 124, c, 20) + fill('M-26-28Q0-42 26-28L22-6H-22Z', GLASS) + fill('M-22 34H22L25 46Q0 54-25 46Z', GLASS) + rect(-28, -62, 14, 8, '#fff3b0', 3) + rect(14, -62, 14, 8, '#fff3b0', 3) + rect(-28, 55, 14, 7, RED, 3) + rect(14, 55, 14, 7, RED, 3)
    return scene(rect(70, 0, 340, 480, ROAD) + line('M84-20V500M396-20V500', WHITE, 6) + flow('M186-60V560', WHITE, 7, '44 34', .8) + flow('M294-60V560', WHITE, 7, '44 34', .8)
        + put(134, 290, bob(up(OK), 0, -26, 3)) + put(240, 260, bob(up(AMBER), 0, 22, 3)) + put(346, 300, path(up(B), [(0, t(0, 60)), (60, t(0, -110)), (100, t(0, 60))], 5)) + put(240, 90, pulse(tick(False, 40), 1.12, 1.4)) + ''.join(tree(x, y, .5) for x, y in ((36, 120), (30, 320), (446, 220), (444, 430))), GRASS)
def double_park():
    up = lambda c: rect(-32, -58, 64, 116, c, 18) + fill('M-25-26Q0-40 25-26L21-6H-21Z', GLASS) + fill('M-21 32H21L24 44Q0 52-24 44Z', GLASS)
    return scene(rect(60, 0, 300, 480, ROAD) + rect(360, 0, 30, 480, '#e6dfd0') + line('M74 0V480', WHITE, 6) + line('M200-20V500', AMBER, 7, 'stroke-dasharray="40 30"') + ''.join(line(f'M286 {y}H360', WHITE, 5) for y in (20, 170, 320, 470)) + put(322, 95, up(MID)) + put(322, 245, up(OK)) + put(322, 395, up(AMBER))
        + put(246, 245, up(B) + blink(ball(-26, -52, 9, '#ffb300') + ball(26, -52, 9, '#ffb300') + ball(-26, 52, 9, '#ffb300') + ball(26, 52, 9, '#ffb300'), 1)) + put(246, 130, pulse(tick(False, 34), 1.14, 1.4)) + tree(432, 160, .7) + tree(436, 380, .7), GRASS)
def ambulance_go():
    return scene(town(330) + street(330, 110, -1) + ''.join(line(f'M{x} {y}h-50', WHITE, 6, 'opacity=".7"') for x, y in ((70, 250), (50, 290))) + put(250, 424, bob(ambulance(.6), 2, -4, .5), 1.2)
        + put(284, 186, blink(line('M-60 10Q-70-20-52-44M60 10Q70-20 52-44M-88 20Q-104-26-76-64M88 20Q104-26 76-64', RED, 8), .7)))
def horn():
    h = fill('M-60-20H-10L70-66V66L-10 20H-60Q-74 0-60-20Z', AMBER) + rect(-92, -14, 34, 28, DARK, 8) + ''.join(blink(line(d, INK, 9), 1.2, -i * .2) for i, d in enumerate(('M92-26Q106 0 92 26', 'M114-46Q138 0 114 46', 'M136-66Q170 0 136 66')))
    return disc() + put(196, 170, sway(h, -5, 5, .5), 1.1) + put(130, 356, rect(-66, -48, 132, 96, WHITE, 10, 'stroke="#c6ccd1" stroke-width="4"') + rect(-7, -30, 14, 44, RED, 3) + rect(-22, -15, 44, 14, RED, 3) + put(56, 40, tick(False, 24))) + put(338, 356, fill('M-70-12 0-62 70-12V48H-70Z', '#f3e4c8') + fill('M-82-8 0-68 82-8', 'none', f'stroke="{B}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"') + rect(-14, 8, 28, 40, '#8a6a4a', 3) + rect(-50, 4, 24, 22, GLASS, 3) + rect(26, 4, 24, 22, GLASS, 3) + put(60, 40, tick(False, 24)))
def refuel():
    pump = rect(-52, -210, 104, 210, RED, 14) + rect(-36, -190, 72, 56, WHITE, 6) + put(0, -162, blink(word(0, 9, '00.0', 26, INK), 1.2, 0, .5)) + rect(-64, -12, 128, 14, DARK, 5) + drop_(0, -92)
    return scene(rect(40, 90, 400, 34, B, 8) + rect(64, 120, 18, 230, STEEL) + rect(398, 120, 18, 230, STEEL) + rect(0, 340, 480, 140, '#d3d7da') + rect(0, 340, 480, 10, '#bfc5ca')
        + put(96, 372, pump, .98) + put(302, 430, car(AMBER, 0), 1.18) + line('M150 246Q196 220 190 300T214 340', DARK, 10) + flow('M150 246Q196 220 190 300T214 340', '#f0a818', 5, '4 14', .8) + rect(200, 328, 26, 16, DARK, 5)
        + put(230, 200, pulse(forbid(40, rect(-11, -21, 22, 42, INK, 5) + rect(-7, -15, 14, 25, GLASS)), 1.08)) + put(338, 200, pulse(forbid(40, rect(-24, -4, 40, 9, '#f3f5f7', 2, f'stroke="{INK}" stroke-width="3"') + rect(16, -4, 9, 9, '#ff7a2e') + line('M20-10Q12-20 20-28', MID, 4)), 1.08, 2, 1)))
def drop_(x, y): return put(x, y, drop(1.1, '#f0a818'))
def repair():
    hood = put(76, -72, put(0, 0, line('M0 0L40-58', B, 13)))
    return scene(hills(270) + street(320, 120) + put(250, 420, car(B, 0) + hood + put(100, -90, smoke('#c3cad0', 4, 3, -14, -80, 12)), 1.08) + put(420, 440, person('#f08a3c', wave=1), 1.05)
        + put(64, 436, pulse(tri(44) + tri(26), 1.1, 1.4) + rect(-34, 28, 68, 8, DARK, 3)) + blink(ball(142, 370, 11, '#ffb300') + ball(388, 366, 11, '#ffb300'), 1))
def load():
    logs = ''.join(rect(-214, y, 320, 20, c, 10) + ball(-212, y + 10, 10, '#e2bd8c') for y, c in ((-66, '#a06f42'), (-86, '#b07c4c'), (-106, '#a06f42'))) + line('M-120-108V-44M-20-108V-44', DARK, 6)
    return scene(sun(90, 80) + cloud(330, 80) + hills(290) + street(350, 100, -1) + put(284, 434, bob(lorry(B, .9, logs) + put(-216, -56, sway(fill('M0 0H-36L-34 34H0Z', RED), -8, 14, .8)), 0, -3, .6), .98)
        + put(68, 262, line('M0 0H50M0-12V12M50-12V12', INK, 5) + word(25, -22, '2 m', 26)))
def tow():
    return scene(cloud(100, 70) + cloud(360, 60, .8, 12) + hills(280) + street(340, 110, -1) + put(354, 430, bob(car(B, .9), 0, -3, .6), .88) + put(112, 430, bob(car(AMBER, .9), 0, -3, .6, .3) + blink(ball(-112, -44, 10, '#ffb300') + ball(112, -44, 10, '#ffb300'), 1), .88)
        + line('M222 400H246', DARK, 9) + put(234, 0, line('M-14 300V322M14 300V322M-14 311H14', INK, 5) + word(0, 284, '≤ 3 m', 30)))
def law():
    book = put(240, 356, fill('M0-30Q-70-66-170-44V60Q-70 38 0 74 70 38 170 60V-44Q70-66 0-30Z', WHITE, f'stroke="{B}" stroke-width="10" stroke-linejoin="round"') + line('M0-30V74', B, 8) + ''.join(line(f'M{s * 140} {y - 4}Q{s * 80} {y - 14} {s * 28} {y + 8}', '#c9d0d6', 7) for s in (-1, 1) for y in (-6, 20, 42)))
    pan = lambda x: put(x, 0, line('M0 0-34 74M0 0 34 74', DARK, 4) + fill('M-42 74H42Q36 102 0 102T-42 74Z', AMBER))
    return disc() + put(240, 130, rect(-7, -10, 14, 176, DARK, 5) + ball(0, -14, 13, AMBER) + sway(rect(-124, -5, 248, 10, DARK, 5) + put(-118, 0, sway(pan(0), 7, -7, 4)) + put(118, 0, sway(pan(0), 7, -7, 4)), -7, 7, 4)) + book
def injury():
    return disc() + put(210, 350, rect(-160, -20, 320, 26, '#9fc6dd', 8) + rect(-168, -110, 14, 170, MID, 6) + rect(154, -60, 14, 120, MID, 6) + rect(-150, -62, 74, 42, WHITE, 14, 'stroke="#c6ccd1" stroke-width="3"') + head(-108, -66, 24) + rect(-133, -92, 50, 12, WHITE, 5) + fill('M-74-20V-52Q-30-74 60-66T152-30V-20Z', B)
        + line('M-154 60H-134M154 60H174', DARK, 12)) + put(338, 140, clock(74, 4)) + put(150, 130, pulse(rect(-13, -40, 26, 80, RED, 5) + rect(-40, -13, 80, 26, RED, 5), 1.08))

# ── safe driving ──
def study():
    lens = put(300, 200, bob(ball(0, 0, 104, '#ffffffcc', f'stroke="{DARK}" stroke-width="18"') + line('M76 76L142 142', DARK, 30) + put(6, 54, put(0, 0, car(B, 1.4, face=driver()), .72)) + line('M-60-58Q-30-84 6-84', WHITE, 10), -26, 14, 5))
    notes = put(140, 330, rect(-90, -110, 180, 220, '#f7f9fa', 16, 'stroke="#c6ccd1" stroke-width="4"') + ''.join(rect(-62, y, w, 11, '#cfd6dc', 5) for y, w in ((-70, 124), (-40, 96), (-10, 118))) + ''.join(put(x, 84, g(K('0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}', 2.6, delay=i * .4), rect(-13, -66, 26, 66, c, 5))) for i, (x, c) in enumerate(((-44, B), (0, AMBER), (44, OK)))))
    return disc() + notes + lens
def cooperate():
    return scene(town(290) + street(300, 130) + ''.join(rect(216, 308 + i * 26, 76, 13, WHITE) for i in range(5)) + put(110, 412, car(B, 0, face=driver(), stop=True), .82) + flip_at(410, 412, car(AMBER, 0, face=driver(BLUE)), .82)
        + put(254, 0, path(put(0, 0, walker(OK), .95), [(0, t(0, 300)), (60, t(0, 446)), (100, t(0, 446))], 7)) + put(120, 280, path(heart(.8), [(0, t(0, 20, 0, .3), 0), (30, t(0, 0), 1), (80, t(0, -40), 1), (100, t(0, -60), 0)], 4)) + put(404, 280, path(heart(.8, B), [(0, t(0, 20, 0, .3), 0), (30, t(0, 0), 1), (80, t(0, -40), 1), (100, t(0, -60), 0)], 4, delay=2)))
def flip_at(x, y, inner, s=1): return f'<g transform="translate({x} {y}) scale({-s} {s})">{inner}</g>'
def ready():
    icons = (heart(.62), put(0, 14, put(0, 0, car(B, 0), .24)), put(0, 4, cloud_(.42)))
    rows = ''.join(put(0, -62 + i * 74, bubble(28, '', BT) + put(0, 0, ic) + rect(48, -14, 120, 11, '#cfd6dc', 5) + rect(48, 7, 84, 11, '#e4e8eb', 5) + put(200, 0, rect(-20, -20, 40, 40, WHITE, 9, f'stroke="{STEEL}" stroke-width="5"') + seen(line('M-11 0-3 10 17-16', OK, 9), 12 + i * 22, 92, 7))) for i, ic in enumerate(icons))
    return disc() + put(240, 250, rect(-160, -170, 320, 350, WHITE, 22, f'stroke="{B}" stroke-width="10"') + rect(-56, -196, 112, 46, DARK, 14) + ball(0, -180, 9, WHITE) + put(-104, 0, rows))
def cloud_(s): return put(0, 0, ball(18, -22, 20, AMBER) + fill('M-46 14Q-60 14-60 0-58-14-42-14-38-36-14-34 4-46 20-28 42-30 44-8 60-6 58 8 56 16 42 16Z', '#9fc6dd'), s)
def goal():
    p = 'M-20 440Q120 440 170 370T330 250 420 130'
    return scene(sun(80, 80) + cloud(260, 66) + fill('M0 480V430Q130 420 190 350T340 230L430 110 480 90V480Z', LEAF2) + fill('M0 480V470Q190 450 270 380T480 220V480Z', GRASS) + line(p, ROAD, 46) + flow(p, AMBER, 5, '18 16', 1.2)
        + put(424, 120, rect(-4, -84, 8, 90, DARK, 3) + sway(fill('M4-84Q30-94 50-80T86-78V-38Q64-28 46-40T4-42Z', RED), -4, 5, 1.6)) + g(K("0%{offset-distance:0%}85%,100%{offset-distance:92%}", 8, 'linear') + '" style="offset-path:path(\'' + p + "')", put(0, -10, car(B, 1), .5)))
def senses():
    eye = fill('M-150 0Q0-126 150 0 0 126-150 0Z', WHITE, f'stroke="{INK}" stroke-width="12" stroke-linejoin="round"') + bob(ball(0, 0, 54, B) + ball(0, 0, 26, INK) + ball(16, -16, 10, WHITE), 26, 0, 3.4)
    ear = line('M-14 26Q-24-4-16-20-4-40 16-28 32-14 20 6 8 18 8 30-2 40-14 26M-6-8Q2-22 12-10', INK, 7); nose = line('M4-32Q0-6-16 14-20 28-4 28H12', INK, 7); hand = put(0, 4, line('M-15-2V-20M-5-4V-29M5-4V-27M15-2V-18', SKIN, 8.5) + line('M-17 14-27 0', SKIN, 9) + rect(-19, -6, 38, 32, SKIN, 13))
    return disc() + put(240, 176, eye) + ''.join(put(x, 356, bob(bubble(52, i, BT), 0, -9, 2.4, d)) for x, i, d in ((112, ear, 0), (240, nose, .6), (368, hand, 1.2)))
def attention():
    items = ((90, 150, note(MID), 1.5), (386, 120, put(0, 20, put(0, 0, tree(0, 40, .8), .9)), 1), (92, 344, put(0, 20, put(0, 0, car(STEEL, 0), .42)), 1), (390, 344, put(0, 10, rect(-24, -40, 48, 56, '#d9c8b4', 4) + rect(-10, -8, 20, 24, MID)), 1.2))
    return disc() + ''.join(put(x, y, f'<g opacity=".45">{i}</g>', s) for x, y, i, s in items) + ball(240, 240, 104, '#fff5d6') + put(240, 340, lights('r'), .95) + put(240, 240, g(K('0%,100%{transform:scale(1.5) rotate(0deg);opacity:.2}35%,80%{transform:scale(1) rotate(90deg);opacity:1}', 4.5), ball(0, 0, 118, 'none', f'stroke="{B}" stroke-width="12"') + line('M0-150V-96M0 150V96M-150 0H-96M150 0H96', B, 12)))
def influences():
    ic = (put(0, 4, fill('M-36 0 0-32 36 0V34H-36Z', '#f3e4c8') + line('M-42 2 0-36 42 2', B, 9) + rect(-9, 10, 18, 24, '#8a6a4a')), put(-14, 40, person(B), .5) + put(16, 40, person('#f08a3c', skin=SKIN2), .42), heart(1.05), put(0, 4, fill('M0-18Q-20-30-42-22V26Q-20 18 0 30 20 18 42 26V-22Q20-30 0-18Z', WHITE, f'stroke="{OK}" stroke-width="7" stroke-linejoin="round"') + line('M0-18V28', OK, 6)), put(0, 0, tree(0, 44, .85)))
    spots = [(240 + 166 * math.sin(2 * math.pi * i / 5), 244 - 166 * math.cos(2 * math.pi * i / 5)) for i in range(5)]
    return disc() + ''.join(flow(f'M{x:.0f} {y:.0f}L240 244', B, 6, '3 16', 1.4) for x, y in spots) + put(240, 244, ball(0, 0, 84, BT) + sway(wheel(58), -22, 22, 3)) + ''.join(put(round(x), round(y), pulse(bubble(54, i), 1.08, 3, k * .6)) for k, ((x, y), i) in enumerate(zip(spots, ic)))
def body_mind():
    return disc() + put(240, 330, sway(wheel(104), -16, 16, 3.4)) + put(120, 130, pulse(bubble(62, heart(1.15)), 1.08, 1.1)) + put(360, 130, bob(bubble(62, blink(word(0, 24, 'Zz', 54, B), 2, 0, .3)), 0, -8)) + put(240, 96, bubble(52, word(0, 22, '!', 64, RED)))
def licence():
    card = rect(-170, -104, 340, 208, WHITE, 22, f'stroke="{B}" stroke-width="9"') + rect(-170, -104, 340, 46, B, 20) + rect(-170, -76, 340, 20, B) + rect(-146, -36, 100, 116, BT, 10) + f'<clipPath id="lic"><rect x="-146" y="-36" width="100" height="116" rx="10"/></clipPath><g clip-path="url(#lic)">{put(-96, 128, person("#f08a3c"), 1.02)}</g>' + ''.join(rect(-24, y, w, 13, '#cfd6dc', 6) for y, w in ((-30, 160), (0, 120), (30, 146))) + rect(-24, 58, 74, 18, AMBER, 6)
    return disc() + put(230, 200, sway(card, -4, 2, 5)) + put(344, 352, ball(0, 0, 62, BT) + sway(wheel(62), -18, 18, 3)) + put(120, 366, pulse(put(0, 0, fill('M-26 20-40 84-14 70 0 92 14 70 40 84 26 20Z', RED) + ball(0, 0, 46, AMBER) + line('M-18 2-4 17 22-14', WHITE, 11)), 1.06))
def shield():
    return disc() + put(240, 222, pulse(fill('M0-190 150-134V0C150 96 80 160 0 188-80 160-150 96-150 0V-134Z', OK, 'stroke="#fff" stroke-width="12" stroke-linejoin="round"') + fill('M0-164 126-118V0C126 82 66 138 0 162Z', '#ffffff22'), 1.03, 4)) + put(150, 330, walker(B, dur=1.2), 1) + put(214, 330, person('#f08a3c', wave=1, skin=SKIN2), 1) + put(282, 330, person(AMBER), .72) + put(330, 330, person(WHITE, B), 1) + put(236, 446, bob(car(AMBER, 1.2, face=driver(B)), 14, 0, 5), .82)
def rest():
    zz = ''.join(path(word(0, 0, 'z', 44, WHITE), [(0, t(0, 0, 0, .4), 0), (20, t(12, -20, 0, .7), 1), (100, t(60, -110, 12, 1.5), 0)], 4, 'linear', i * 1.33) for i in range(3))
    return scene(ball(388, 86, 42, '#fbe9b0') + ball(370, 74, 38, '#243352') + ''.join(blink(ball(x, y, 3.5, WHITE), 3, i * .5, .3) for i, (x, y) in enumerate(((60, 60), (150, 110), (230, 50), (300, 130), (440, 170), (90, 170)))) + fill('M0 330Q120 250 260 310T480 290V480H0Z', '#1d3a35') + rect(0, 350, 480, 130, '#2b4a43') + put(82, 356, tree(0, 0, 1.2))
        + put(262, 420, car(B, 0, lamp='#8b949c', face=head(44, -82, 10)), 1.12) + put(320, 280, zz) + put(110, 440, bubble(44, put(-4, 6, rect(-20, -16, 36, 32, B, 6) + line('M16-8Q30-6 26 6T14 10', B, 6) + path(line('M-8-26Q-14-34-8-42M6-26Q0-34 6-42', MID, 4), [(0, t(0, 4), .2), (50, t(0, -2), 1), (100, t(0, -8), .1)], 2)))), '#243352')
def weather():
    rain = ''.join(g(K('0%{transform:translate(20px,-60px)}100%{transform:translate(-60px,460px)}', 1.1, 'linear', i * .13), line('M0 0L-6 28', '#cfe8f8', 5)).replace('<g ', f'<g data-x="" ', 1) and put(30 + i * 62 % 480, 0, g(K('0%{transform:translate(20px,-60px)}100%{transform:translate(-60px,480px)}', 1.1, 'linear', i * .17), line('M0 0L-6 28', '#cfe8f8', 5))) for i in range(14))
    return scene(fill('M0 0H480V480H0Z', '#6d8496') + cloud(120, 90, 1.7, 9, '#4d6272') + cloud(350, 80, 1.9, 12, '#435766') + blink(fill('M250 120 214 200H244L226 270 290 176H256L280 120Z', '#ffd84d'), 3.4, 0, 0) + fill('M0 300Q140 240 300 290T480 270V480H0Z', '#4f6b5c') + street(350, 100) + put(240, 436, car(B, 0, face=driver()) + blink(ball(-112, -44, 11, '#ffb300') + ball(116, -50, 11, '#ffb300'), 1), 1.15) + rain, '#6d8496')
def yield_walk():
    return scene(cloud(100, 60) + town(270) + street(280, 150) + ''.join(rect(286, 290 + i * 28, 90, 14, WHITE) for i in range(5)) + put(140, 410, car(B, 0, stop=True, face=driver()), 1.05) + put(0, 420, path(put(0, 0, walker('#f08a3c', dur=.9), 1.15), [(0, t(330, -130)), (100, t(330, 40))], 6)) + put(150, 210, pulse(tick(True, 36), 1.1)))
def three_kinds():
    bulb = fill('M-26 14Q-46-8-34-34 0-64 34-34 46-8 26 14V28H-26Z', AMBER) + rect(-20, 32, 40, 9, DARK, 4) + rect(-14, 44, 28, 8, DARK, 4) + line('M-12-6 0 8 12-6', WHITE, 6)
    return disc() + put(240, 128, pulse(bubble(82, heart(1.7), '#fdecea'), 1.06, 1.2)) + put(126, 326, bob(bubble(82, blink(put(0, 4, bulb, 1.05), 2.4, 0, .45), '#fff5d6'), 0, -8)) + put(354, 326, bubble(82, sway(wheel(48), -30, 30, 2.4), BT)) + flow('M178 190 158 246M302 190 322 246M212 334H268', B, 7, '3 15', 1.4)
def values():
    bar_ = lambda x, h, c, i, d: put(x, 400, g(K('0%{transform:scaleY(.2)}18%,100%{transform:scaleY(1)}', 7, delay=0), rect(-46, -h, 92, h, c, 12)) + put(0, -h - 48, bob(bubble(44, i), 0, -7, 2.4, d)))
    return disc() + bar_(118, 150, B, put(-1, 20, person('#f08a3c'), .34) , 0) + bar_(240, 210, OK, put(0, 0, fill('M0-28 24-18V4Q22 20 0 28-22 20-24 4V-18Z', OK) + line('M-10 0-2 9 12-9', WHITE, 6)), .5) + bar_(362, 180, AMBER, put(0, 0, wheel(26)), 1) + rect(56, 398, 368, 14, DARK, 7)
def drink():
    two = put(290, 212, bob(rect(-150, -100, 300, 200, SKY, 18) + fill('M-20-30H20L130 100H-130Z', ROAD) + line('M0-20V100', AMBER, 7, 'stroke-dasharray="20 14"'), 0, 0))
    view = f'<clipPath id="dr-c"><circle cx="286" cy="196" r="150"/></clipPath><g clip-path="url(#dr-c)">' + rect(120, 30, 340, 340, SKY) + rect(120, 200, 340, 200, GRASS) + g(K('50%{transform:translate(-26px,8px) rotate(-3deg)}', 2.8), fill('M266 170H306L440 370H130Z', ROAD) + line('M286 180V370', AMBER, 9, 'stroke-dasharray="24 18"')) + g(K('50%{transform:translate(30px,-6px)}', 2.8) + '" opacity=".5', put(286, 260, car_front(), .8)) + g(K('50%{transform:translate(-30px,6px)}', 2.8) + '" opacity=".6', put(286, 260, car_front(), .8)) + '</g>' + ball(286, 196, 150, 'none', f'stroke="{DARK}" stroke-width="14"')
    glass = fill('M-46-150H46L36 0Q34 12 0 12T-36 0Z', '#ffffffcc', f'stroke="{DARK}" stroke-width="8" stroke-linejoin="round"') + fill('M-41-104H41L33-4Q30 4 0 4T-33-4Z', '#e8a020') + fill('M-44-126H44L41-100H-41Z', '#fff5d6') + ''.join(put(x, -14, path(ball(0, 0, 5, '#fff', 'opacity=".8"'), [(0, t(0, 0), 0), (20, t(0, -16), 1), (100, t(0, -84), 0)], 2, 'linear', d)) for x, d in ((-14, 0), (4, .7), (18, 1.3)))
    return disc() + view + put(122, 430, sway(glass, -3, 3, 3), 1.1)
def car_front(col=B): return fill('M-58-50-40-100Q-38-106-28-106H28Q38-106 40-100L58-50Z', col) + fill('M-46-54-32-94H32L46-54Z', GLASS) + rect(-68, -54, 136, 50, col, 14) + rect(-62, -10, 26, 18, INK, 5) + rect(36, -10, 26, 18, INK, 5) + ball(-48, -34, 11, '#fff3b0') + ball(48, -34, 11, '#fff3b0') + rect(-24, -36, 48, 16, DARK, 5)
def weave():
    top = rect(-50, -26, 100, 52, B, 16) + rect(-26, -20, 52, 40, GLASS, 9) + rect(-14, -23, 28, 46, B, 7) + ball(46, -17, 6, '#fff3b0') + ball(46, 17, 6, '#fff3b0')
    p = 'M-60 300C40 300 60 150 150 150S250 330 340 320 430 170 560 180'
    return scene(rect(0, 90, 480, 300, ROAD) + line('M0 104H480M0 376H480', WHITE, 6) + line('M0 240H480', AMBER, 7, 'stroke-dasharray="36 26"') + line(p, '#ff8a80', 7, 'stroke-dasharray="4 18"') + g(K('to{offset-distance:100%}', 6, 'linear') + '" style="offset-path:path(\'' + p + "')", top) + ''.join(tree(x, y, .7) for x, y in ((70, 86), (250, 78), (410, 88), (120, 470), (340, 474)))
        + put(384, 316, flip(put(0, 0, rect(-50, -26, 100, 52, AMBER, 16) + rect(-26, -20, 52, 40, GLASS, 9) + rect(-14, -23, 28, 46, AMBER, 7)))) .replace('316', '330') + put(240, 48, pulse(tri(40, line('M0-20V4', INK, 9) + ball(0, 17, 5, INK)), 1.1)), GRASS)
def taxi():
    return scene(sun(410, 72) + town(320) + street(330, 110) + put(0, 424, path(minibus(1), [(0, t(-180)), (30, t(186)), (75, t(186)), (100, t(680))], 8), 1) + put(408, 340, post(150) + put(0, -150, rect(-42, -26, 84, 52, AMBER, 9) + word(0, 11, 'TAXI', 28))) + put(330, 350, person('#f08a3c', wave=1), 1.05))
def myth():
    cup = rect(-54, -50, 92, 86, WHITE, 14, f'stroke="{DARK}" stroke-width="8"') + line('M40-30Q72-28 66 0T36 18', DARK, 9) + rect(-46, -42, 76, 20, '#6b4226', 6) + ''.join(path(line(f'M{x} -64Q{x - 10}-78 {x}-92', MID, 6), [(0, t(0, 8), 0), (40, t(0, 0), 1), (100, t(0, -16), 0)], 2.2, delay=d) for x, d in ((-26, 0), (0, .7), (24, 1.4)))
    bottle = fill('M-16-120H16V-76Q36-56 36-30V56Q36 66 26 66H-26Q-36 66-36 56V-30Q-36-56-16-76Z', '#7a4a1e') + rect(-19, -132, 38, 18, AMBER, 5) + rect(-36, -20, 72, 48, '#fff5d6', 3) + word(0, 13, 'BEER', 24, '#7a4a1e')
    return disc() + put(148, 210, cup, 1.2) + put(334, 220, sway(bottle, -4, 4, 3), 1.15) + put(222, 160, pulse(tick(False, 34), 1.14, 1.4)) + put(400, 130, pulse(tick(False, 34), 1.14, 1.4, .7)) + rect(80, 300, 320, 14, '#c98a3a', 7) + put(240, 372, sway(word(0, 22, '…?', 0) + wheel(46), -20, 20, 2))
def breath():
    dev = rect(-74, -130, 148, 260, DARK, 26) + rect(-54, -106, 108, 76, '#d6f0dc', 8) + rect(-30, -166, 60, 44, WHITE, 8, 'stroke="#c6ccd1" stroke-width="3"') + ball(0, 60, 32, B)
    num = ''.join(g(K((f'0%,{a - .1}%{{opacity:0}}' if a else '') + f'{a}%,{b}%{{opacity:1}}' + (f'{b + .1}%,100%{{opacity:0}}' if b < 100 else ''), 6, 'linear'), word(0, -50, s, 48, c)) for a, b, s, c in ((0, 25, '0.0', OK), (25, 45, '0.2', OK), (45, 65, '0.4', '#c98a00'), (65, 100, '0.6', RED)))
    wind = ''.join(put(0, y, path(line('M0 0Q30-14 60 0T120 0', '#7fbbe0', 9), [(0, t(-70, 0), 0), (40, t(0, 0), 1), (100, t(50, 0), 0)], 2, 'linear', d)) for y, d in ((90, 0), (120, .7), (150, 1.3)))
    return disc() + put(290, 272, dev + num, 1.1) + put(62, 0, put(0, 0, wind)) + put(396, 400, blink(ball(0, 0, 26, RED) + ball(0, 0, 40, RED, 'opacity=".25"'), 1))
def angry():
    storm = put(230, 130, cloud(0, 0, 1.7, 4, '#5b6772')) + put(236, 176, blink(fill('M0 0-26 46H-6L-20 90 30 32H8L22 0Z', '#ffd22e'), 1.1, 0, 0))
    return scene(rect(0, 0, 480, 480, '#f6d9d2') + town(330, ('#e3b9ae', '#e8c6ba', '#dcb0a6', '#e9cdc4')) + street(340, 100, -1) + put(236, 430, bob(car('#c8372d', .5, face=rect(24, -84, 26, 14, INK, 6) + ball(38, -90, 9, SKIN) + line('M36-96 48-91', INK, 3)), 4, -5, .25), 1.15) + storm
        + put(398, 330, blink(line('M0-20Q14 0 0 20M22-36Q46 0 22 36M44-52Q78 0 44 52', RED, 9), .5)) + put(84, 330, smoke('#d9c1bb', 4, 1, -80, -20, 13)), '#f6d9d2')
def quarrel():
    a = lambda c, s, d: put(0, 0, bob(car(c, 0, face=driver(INK)), 10, 0, .5, d))
    return scene(rect(0, 0, 480, 480, '#fbe9d8') + town(300, ('#e6d2bd', '#ead9c8', '#dfc9b4', '#eee0d2')) + street(320, 120) + put(116, 424, a(RED, 1, 0), .82) + flip_at(366, 424, a(AMBER, 1, .25), .82) + put(240, 384, pulse(spark(1.1), 1.4, .5))
        + put(130, 250, sway(bubble(48, word(0, 20, '#!', 46, RED)), -6, 6, .8)) + put(352, 238, sway(bubble(48, word(0, 20, '!?', 46, RED)), 6, -6, .7)), '#fbe9d8')
def calm():
    radio = rect(-120, -60, 240, 120, DARK, 18) + rect(-46, -40, 92, 42, '#bfe3f5', 6) + ball(-82, 0, 24, STEEL) + ball(82, 0, 24, STEEL) + ''.join(put(x, 0, g(K('0%,100%{transform:scaleY(.4)}50%{transform:scaleY(1)}', 1.2, delay=d), rect(-5, -13, 10, 26, B, 3))) for x, d in ((-28, 0), (-10, .3), (8, .6), (26, .9))).replace('translate(', 'translate(') + rect(-40, 18, 80, 16, MID, 6)
    notes = ''.join(put(x, 210, path(note(c), [(0, t(0, 20, 0, .5), 0), (25, t(-8, -20, -8, 1), 1), (100, t(20, -150, 12, 1.2), 0)], 5, 'linear', d)) for x, c, d in ((130, B, 0), (240, AMBER, 1.7), (350, OK, 3.3)))
    return disc() + put(240, 316, radio.replace('-19', '-19'), 1.25) + notes
def stages():
    st = lambda i, c: rect(50 + i * 128, 400 - 86 * (i + 1), 128, 86 * (i + 1), c, 0) + word(114 + i * 128, 384, str(i + 1), 54, WHITE)
    c = [(0, t(0, 0)), (20, t(0, 0)), (33, t(128, -86)), (53, t(128, -86)), (66, t(256, -172)), (92, t(256, -172)), (100, t(256, -172), 0)]
    return disc() + st(0, '#9fb3c8') + st(1, B) + st(2, OK) + rect(40, 398, 404, 14, DARK, 7) + put(114, 314, path(person('#f08a3c', wave=1), c, 7), .92)
def courtesy():
    return scene(sun(80, 70) + cloud(330, 70) + hills(270) + street(320, 130) + put(116, 420, car(B, 0, face=driver()) + put(60, -110, sway(line('M0 0 18-30', '#f08a3c', 9) + ball(20, -36, 8, SKIN), -14, 24, .9)) + blink(ball(120, -52, 13, '#ffe98a') + fill('M122-66 190-92V-20L122-40Z', '#ffe98a', 'opacity=".5"'), 1.6), .84)
        + f'<g transform="translate(0 420)">{path(f"<g transform=scale(-.84,.84)>{car(AMBER, 1, face=driver(BLUE))}</g>".replace("scale(-.84,.84)", chr(34) + "scale(-.84 .84)" + chr(34)), [(0, t(580)), (55, t(360)), (100, t(360))], 6)}</g>' + put(240, 214, pulse(bubble(50, heart(1)), 1.1)))
def crash():
    return scene(cloud(110, 80) + cloud(360, 70, .8, 12) + hills(280) + street(330, 120) + put(108, 424, path(car(B, 0), [(0, t(-190)), (30, t(0)), (34, t(-12, 0, -2)), (100, t(-12, 0, -2))], 6, 'ease-in'), .82) + f'<g transform="translate(372 424)">' + path('<g transform="scale(-.82 .82)">' + car(AMBER, 0) + '</g>', [(0, t(190)), (30, t(0)), (34, t(12, 0, 2)), (100, t(12, 0, 2))], 6, 'ease-in') + '</g>' + put(240, 370, seen(pulse(spark(1.7), 1.15, .5), 30, 92, 6)) + put(240, 210, seen(tri(52, line('M0-26V6', INK, 11) + ball(0, 21, 6, INK)), 36, 92, 6)))

ALL = [quiz, remember, three_signs, priority, road_lines, line_groups, traffic, flash_red, town_road, road_map, fifty, hospital, bus_stop, railway, bridge, abreast, double_park, ambulance_go, horn, refuel, repair, load, tow, law, injury,
       study, cooperate, ready, goal, senses, attention, influences, body_mind, licence, shield, rest, weather, yield_walk, three_kinds, values, drink, weave, taxi, myth, breath, angry, quarrel, calm, stages, courtesy, crash]

def light_cycle(): return scene(cloud(90, 70) + town(400) + rect(0, 400, 480, 80, ROAD) + line('M0 440H480', AMBER, 6, 'stroke-dasharray="36 26"') + put(240, 380, lights(None), 1.75))
def no_left():
    top = lambda c: rect(-24, -44, 48, 88, c, 14) + fill('M-18-20Q0-30 18-20L15-4H-15Z', GLASS) + fill('M-15 24H15L17 33Q0 39-17 33Z', GLASS)
    return scene(rect(170, 0, 140, 480, ROAD) + rect(0, 150, 480, 130, ROAD) + line('M240 300V480M240 0V130', AMBER, 7) + flow('M275 330V250Q275 188 220 188H60', '#ff8a80', 9, '4 20', 1.2) + put(275, 390, bob(top(B) + blink(ball(-20, -38, 8, '#ffb300') + ball(-20, 38, 8, '#ffb300'), .9), 0, -16, 3)) + put(110, 186, pulse(ring(56, line('M18 32V2Q18-12 4-12H-8', INK, 12) + fill('M-6-32V8L-36-12Z', INK) + bar(56)), 1.1, 1.8)) + ''.join(tree(x, y, .8) for x, y in ((80, 130), (400, 130), (90, 400), (400, 420))), GRASS)
def dip_beams():
    beam = lambda s: fill(f'M118-54 {118 + 150}-{96}V6L118-40Z', '#ffe98a', 'opacity=".55"')
    return scene(''.join(ball(x, y, 3, WHITE) for x, y in ((50, 50), (150, 90), (260, 40), (380, 90), (440, 40), (320, 150))) + ball(400, 90, 34, '#fbe9b0') + fill('M0 300Q140 230 280 290T480 270V480H0Z', '#1b3530') + rect(0, 340, 480, 140, '#1d2327') + line('M0 410H480', AMBER, 6, 'stroke-dasharray="36 26"')
        + put(96, 436, g(K('0%,30%{opacity:1}45%,85%{opacity:0}100%{opacity:1}', 6), beam(0)) + fill('M118-54 200-40V-4L118-42Z', '#ffe98a', 'opacity=".5"') + car(B, .9, face=driver()), .8) + '<g transform="translate(0 436)">' + path('<g transform="scale(-.8 .8)">' + fill('M118-54 200-40V-4L118-42Z', '#ffe98a', 'opacity=".5"') + car(AMBER, .9) + '</g>', [(0, t(640)), (30, t(520)), (85, t(384)), (100, t(384), 0)], 6)
        + '</g>' + put(130, 170, bubble(66, put(6, 0, fill('M-4-30Q34-30 34 0T-4 30Z', B) + ''.join(line(f'M-16 {y}H-44', B, 7) for y in (-22, 0, 22))))), '#1e2b44')
def call_police():
    ph = rect(-62, -118, 124, 236, INK, 22) + rect(-50, -96, 100, 178, '#d8ebf5', 8) + word(0, -34, '☎', 0) + put(0, -34, pulse(ball(0, 0, 32, OK) + put(0, 0, line('M-13-12Q-14 2-2 10T14 12', WHITE, 9)), 1.12, 1)) + put(0, 48, rect(-34, -13, 68, 26, RED, 13)) + ball(0, 99, 8, MID)
    pol = car('#f4f6f8', 0) + fill('M-122-46H127V-32Q126-22 116-22H-112Q-122-22-124-32Z', '#2458a8') + rect(-10, -124, 40, 14, DARK, 5) + blink(rect(-8, -128, 17, 14, '#ff3b30', 5), .7) + blink(rect(12, -128, 17, 14, '#2f7bff', 5), .7, .35) + put(-70, -24, tyre(24, 1)) + put(76, -24, tyre(24, 1))
    return disc() + put(136, 190, sway(ph, -5, 3, .7)) + ''.join(put(226, 130, blink(line(d, B, 9), 1.2, -i * .2)) for i, d in enumerate(('M0-20Q12 0 0 20', 'M22-38Q44 0 22 38'))) + put(300, 418, bob(pol, 14, 0, 4), .98)
ALL += [light_cycle, no_left, dip_beams, call_police]
