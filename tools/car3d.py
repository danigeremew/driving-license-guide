"""See-through car seen from the front corner. Real 3D points, so every part lands where it belongs.
x: metres from the front bumper to the back, n: across (+ is the side near us), z: up."""
import math
AZ, EL, DIST, FOC = math.radians(54), math.radians(22), 9.5, 1800
TX, TN, TZ = 2.1, 0, .55; OX, OY = 462, 262
_d = (math.cos(EL) * math.cos(AZ), -math.cos(EL) * math.sin(AZ), -math.sin(EL))      # looking direction in (x, n, z)
_r = (math.sin(AZ), math.cos(AZ), 0)
_u = (math.sin(EL) * math.cos(AZ), -math.sin(EL) * math.sin(AZ), math.cos(EL))
def P(x, n, z):
    q = (x - TX, n - TN, z - TZ); dep = DIST + sum(a * b for a, b in zip(q, _d)); k = FOC / dep
    return OX + k * sum(a * b for a, b in zip(q, _r)), OY - k * sum(a * b for a, b in zip(q, _u))
def F(p): return f'{p[0]:.1f} {p[1]:.1f}'
def curve(pts, closed=False, cont=False):
    """Smooth line through 3D points."""
    q = [P(*p) for p in pts]; n = len(q); g = (lambda i: q[i % n]) if closed else (lambda i: q[max(0, min(n - 1, i))])
    s = ('L' if cont else 'M') + F(q[0])
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        s += f'C{b[0] + (c[0] - a[0]) / 6:.1f} {b[1] + (c[1] - a[1]) / 6:.1f} {c[0] - (d[0] - b[0]) / 6:.1f} {c[1] - (d[1] - b[1]) / 6:.1f} {F(c)}'
    return s + ('Z' if closed else '')
def poly(pts, closed=True): return 'M' + 'L'.join(F(P(*p)) for p in pts) + ('Z' if closed else '')
def ring(x, n, z, r, a0=0, a1=360, k=24): return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / k)), n, z + r * math.sin(math.radians(a0 + (a1 - a0) * i / k))) for i in range(k + (a1 - a0 < 360))]
def mir(pts): return [(x, -n, z) for x, n, z in pts]
def across(f, n1, k=8): return [f(n1 * (1 - 2 * i / k)) for i in range(k + 1)]        # a line from the near side to the far side

FX, RX, WR = .88, 3.62, .325
LINE, SOFT = '#7d8790', '#b4bcc4'
nose = lambda n, z, x0: (x0 + .34 * abs(n / .8) ** 3.2, n, z)
belt = [(.30, .74, .69), (.75, .80, .78), (1.30, .83, .87), (2.1, .86, .91), (3.0, .86, .94), (3.8, .83, .97), (4.25, .77, .97)]
sill = [(1.27, .84, .20), (2.2, .86, .19), (3.23, .85, .20)]
rail = [(1.42, .73, .91), (1.80, .65, 1.18), (2.12, .59, 1.35), (2.6, .58, 1.415), (3.05, .58, 1.39), (3.45, .62, 1.24), (3.92, .70, .985)]
tail = [(4.25, .77, .97), (4.44, .70, .90), (4.50, .68, .62), (4.46, .70, .34), (4.3, .78, .26)]

def wheel(x, n, near):
    """near: 0 = far side, 1 = the face of a wheel on our side, 2 = the dark arch and tread behind it."""
    t = .2 if near else -.2; o, i = ring(x, n, .325, WR), ring(x, n - t, .325, WR)
    s = f'<path d="{curve(i, 1)}" fill="#d3d8dd" stroke="{SOFT}" stroke-width="2"/>'
    if near == 2: return f'<path d="{curve(ring(x, n - .05, .33, .39), 1)}" fill="#dfe3e7"/>' + s
    if near: s = ''
    if not near: return s + f'<path d="{curve(ring(x, n - t, .325, .21), 1)}" fill="#eef0f2" stroke="{SOFT}" stroke-width="1.5"/>'
    s += f'<path d="{curve(o, 1)}" fill="#c9cfd5" stroke="{LINE}" stroke-width="2.5"/><path d="{curve(ring(x, n, .325, .225), 1)}" fill="#f4f6f8" stroke="{LINE}" stroke-width="2"/>'
    for k in range(5):
        a = math.radians(90 + 72 * k); b = .13; pt = lambda q, r: (x + r * math.cos(q), n, .325 + r * math.sin(q))
        s += f'<path d="{poly([pt(a - .32, .06), pt(a - .13, .205), pt(a + .13, .205), pt(a + .32, .06)])}" fill="#dfe4e8" stroke="{SOFT}" stroke-width="1.5"/>'
    return s + f'<path d="{curve(ring(x, n, .325, .05), 1)}" fill="#fff" stroke="{LINE}" stroke-width="1.5"/>'

def arch(x, r=.385): return ring(x, .86, .325, r, 199, -19, 14)
def seat(x, n):
    w = .23
    back = [(x + .42, n + w, .45), (x + .50, n + w, .80), (x + .60, n + w * .9, 1.03), (x + .60, n - w * .9, 1.03), (x + .50, n - w, .80), (x + .42, n - w, .45)]
    base = [(x - .06, n + w, .47), (x + .44, n + w, .43), (x + .44, n - w, .43), (x - .06, n - w, .47)]
    head = [(x + .61, n + .11, 1.07), (x + .64, n + .11, 1.21), (x + .64, n - .11, 1.21), (x + .61, n - .11, 1.07)]
    return ''.join(f'<path d="{curve(q, 1)}" fill="#eceff2" stroke="{SOFT}" stroke-width="1.8" stroke-linejoin="round"/>' for q in (base, back, head))

def car(front=True):
    """Back to front: shadow, far wheels, the shell, what is inside, then the lines of the near side."""
    st = lambda d, w=2.4, c=LINE, fill='none', x='': f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {x}/>'
    s = f'<path d="{curve([(.42, .66, 0), (1.1, .93, 0), (3.2, 1.0, 0), (4.3, .92, 0), (4.62, .55, 0), (4.6, -.5, 0), (4.0, -.9, 0), (.4, -.88, 0), (.08, -.5, 0), (.05, .5, 0)], 1)}" fill="#e6e9ec"/>'
    s += wheel(FX, -.86, 0) + wheel(RX, -.86, 0)
    front_top = across(lambda n: nose(n, .69 + .02 * (1 - abs(n / .74)), .03), .74); front_low = across(lambda n: nose(n, .22, .02), .74)
    far = [front_top[-1], nose(-.66, .60, -.03), nose(-.62, .42, -.05), front_low[-1]]
    cowl = across(lambda n: (1.42 - .16 * (1 - (n / .73) ** 2), n, .91 + .03 * (1 - (n / .73) ** 2)), .73)
    head_ = across(lambda n: (2.12 - .10 * (1 - (n / .59) ** 2), n, 1.35 + .05 * (1 - (n / .59) ** 2)), .59)
    back_top = across(lambda n: (3.05 + .08 * (1 - (n / .58) ** 2), n, 1.39 + .05 * (1 - (n / .58) ** 2)), .58)
    deck = across(lambda n: (3.92 + .06 * (1 - (n / .7) ** 2), n, .985 + .02 * (1 - (n / .7) ** 2)), .70)
    lip = across(lambda n: (4.25 + .16 * (1 - (n / .77) ** 2), n, .97 + .03 * (1 - (n / .77) ** 2)), .77)
    A_, B_ = '#fbfcfd', '#f1f3f6'
    # shell surfaces (no lines), so that the ground and far wheels do not show through
    s += f'<path d="{curve(front_top)}{curve(mir(belt), cont=1)}{curve(lip[::-1], cont=1)}{curve(belt[::-1], cont=1)}Z" fill="{A_}"/>'
    side = curve(belt) + curve(tail[1:], cont=1) + curve(arch(RX)[::-1], cont=1) + curve(sill[::-1], cont=1) + curve(arch(FX)[::-1], cont=1) + 'L' + F(P(*front_low[0])) + 'Z'
    s += f'<path d="{curve(front_top)}{curve(far, cont=1)}{curve(front_low[::-1], cont=1)}Z" fill="{B_}"/>' + st(curve(front_top)) + st(curve(front_low)) + st(curve(far))
    cabin = curve(rail) + curve(deck, cont=1) + curve(mir(rail)[::-1], cont=1) + curve(cowl[::-1], cont=1) + 'Z'
    s += f'<path d="{cabin}" fill="{A_}"/>' + st(curve(mir(rail)), 1.8, SOFT) + st(curve(mir(belt)[:3]), 2) + st(curve(mir(belt)[2:]), 1.6, SOFT)
    # inside: dashboard, steering wheel, seats
    s += st(curve([(1.5, .66, .84), (1.62, .3, .88), (1.62, -.3, .88), (1.5, -.66, .84)]), 1.8, SOFT) + st(curve([(1.62, .62, .72), (1.72, .3, .74), (1.72, -.3, .74), (1.62, -.62, .72)]), 1.8, SOFT)
    s += seat(2.95, -.36) + seat(2.95, .36) + seat(2.0, -.36) + seat(2.0, .36)
    sw = [(1.80 + .07 * math.sin(a), .36 + .17 * math.cos(a), .86 + .155 * math.sin(a)) for a in (math.radians(30 * i) for i in range(12))]
    s += st(curve(sw, 1), 4, '#a3acb5') + st(poly([(1.80, .19, .86), (1.80, .53, .86)], 0), 2.5, '#a3acb5') + st(poly([(1.8, .36, .86), (1.62, .36, .76)], 0), 3, '#a3acb5')
    # glass
    s += f'<path d="{curve(cowl)}{curve(mir(rail[:3]), cont=1)}{curve(head_[::-1], cont=1)}{curve(rail[:3][::-1], cont=1)}Z" fill="#d9e8f1" fill-opacity=".45" stroke="{LINE}" stroke-width="2.2" stroke-linejoin="round"/>'
    s += f'<path d="{curve(rail[2:5])}{curve(back_top, cont=1)}{curve(mir(rail[2:5])[::-1], cont=1)}{curve(head_[::-1], cont=1)}Z" fill="{A_}" fill-opacity=".8" stroke="{LINE}" stroke-width="2"/>'
    s += (wheel(FX, .87, 2) if front else '') + wheel(RX, .87, 2) + f'<path d="{side}" fill="{B_}" fill-opacity=".78"/>'
    s += st(curve(belt) + curve(tail[1:], cont=1) + curve(arch(RX)[::-1], cont=1) + curve(sill[::-1], cont=1) + curve(arch(FX)[::-1], cont=1) + 'L' + F(P(*front_low[0])), 2.6)
    win = [(1.60, .775, .945), (1.92, .69, 1.18), (2.18, .625, 1.31), (2.6, .615, 1.365), (3.02, .615, 1.34), (3.35, .65, 1.22), (3.70, .75, 1.0)]
    s += f'<path d="{curve(win)}{curve([(3.0, .82, .975), (2.2, .825, .955), (1.60, .775, .945)], cont=1)}Z" fill="#d9e8f1" fill-opacity=".45" stroke="{LINE}" stroke-width="2"/>'
    s += st(poly([(2.62, .615, 1.365), (2.60, .825, .965)], 0), 5, '#c4cbd2') + st(curve(rail), 2.6) + st(curve(lip), 2.2) + st(curve(deck), 1.8)
    # doors, handles, crease, hood, lamps and grille
    s += st(curve([(1.46, .835, .90), (1.44, .87, .6), (1.50, .85, .24)]), 1.8, SOFT) + st(curve([(2.60, .85, .93), (2.60, .885, .6), (2.60, .86, .22)]), 1.8, SOFT) + st(curve([(3.55, .84, .96), (3.52, .875, .75), (3.30, .87, .62), (3.18, .86, .4), (3.15, .85, .22)]), 1.8, SOFT)
    for x in (2.36, 3.28): s += st(poly([(x, .875, .80), (x + .17, .875, .805)], 0), 4, SOFT)
    s += st(curve([(1.3, .845, .33), (2.2, .875, .32), (3.2, .86, .33)]), 1.5, SOFT)
    s += st(curve([(.42, .60, .72), (.8, .64, .82), (1.34, .66, .90)]), 1.8, SOFT) + st(curve([(.42, -.60, .72), (.8, -.64, .82), (1.34, -.66, .90)]), 1.8, SOFT)
    lamp = lambda g: [nose(g * .50, .63, .02), nose(g * .73, .665, .03), (.55, g * .785, .70), (.46, g * .765, .61), nose(g * .70, .55, .02), nose(g * .5, .55, .02)] if g > 0 else [nose(-.50, .63, .02), nose(-.68, .655, .02), nose(-.73, .62, .02), nose(-.68, .56, .02), nose(-.5, .55, .02)]
    for g in (1, -1): s += f'<path d="{curve(lamp(g), 1)}" fill="#fff6d6" stroke="{LINE}" stroke-width="1.8"/>'
    gr = lambda z: across(lambda n: nose(n, z, .0), .40)
    s += f'<path d="{curve(gr(.62))}{curve(gr(.50)[::-1], cont=1)}Z" fill="#dde2e6" stroke="{LINE}" stroke-width="1.8" stroke-linejoin="round"/>' + st(curve(gr(.56)), 1.5, SOFT)
    s += st(curve(across(lambda n: nose(n, .44, -.02), .74)), 1.8, SOFT) + f'<path d="{curve(across(lambda n: nose(n, .36, .0), .5))}{curve(across(lambda n: nose(n, .28, .0), .5)[::-1], cont=1)}Z" fill="#e3e7ea" stroke="{SOFT}" stroke-width="1.5"/>'
    s += st(curve([(1.66, .80, .95), (1.60, .98, .96), (1.62, 1.0, 1.06), (1.70, .97, 1.07), (1.72, .82, 1.0)], 1), 2, LINE, '#eef1f4')
    return s + (wheel(FX, .87, 1) if front else '') + wheel(RX, .87, 1)          # front=False: the caller draws the near front wheel
