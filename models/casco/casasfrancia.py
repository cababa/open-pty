"""The two houses on the north side of Plaza de Francia. Rebuild with .venv-blender/bin/python -B models/casco/casasfrancia.py"""
# SPDX-License-Identifier: CC0-1.0
from math import atan2, cos, degrees, hypot, pi, sin, tau
from pathlib import Path
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bovedas import CREDIT, PLAN, kit
from embajadafrancia import FOOT, HOUSES, ROAD, bar, block, bricks, flat, outline, pavement, plate, ribbon, ring, rounded

NAME, TITLE, AT, LIMITS = "casasfrancia", "Casas al norte de Plaza de Francia", (-4, 120), (1800, 11000, 58000)
COLLECTIONS = ("Walls", "Openings and trim", "Roofs", "Steps and base", "Awnings and ironwork", "Furniture", "Lamps")
weather, flora, Line, Chain, Opening = kit.weather, kit.flora, kit.Line, kit.Chain, kit.Opening

# Corners from four solved photos: the fronts stand .9 m north of the map and up to .7 m east. The backs keep the mapped line.
W, J, E, NW, NJ, NE = (-20.28, 110.5), (-3.07, 114.16), (14.73, 118.06), (-22.69, 122.2), (-5.49, 125.88), (12.13, 129.64)
WEST, SIDE, REAR = Line(W, J), Line(NW, W), Line(NJ, NW)
EAST, FLANK, BACK, PARTY = Line(J, E), Line(E, NE), Line(NE, NJ), Line(NJ, J)
# All sizes in metres. s runs along a wall as the viewer sees it, d stands out from it, z is the height above the terrain.
# West house: (centre s, width, foot, spring) of its round arches. On the side street s counts from the back.
LOW, HIGH, TOP = (1.41, 2.66, 5.25), (1.43, 7.02, 9.72), 11.07
LOWER, UPPER = [(s, *LOW) for s in (2.56, 7.06, 11.1, 15.29)], [(s, *HIGH) for s in (2.62, 7.14, 11.15, 15.36)]
LANE, LANEUP, LANEDOOR = [(s, *LOW) for s in (2.3, 9.)], [(s, *HIGH) for s in (2.3, 5.75, 8.95)], (5.57, 1.25, .6, 5.35)
DOORS = 4.71, 9.09
HIP = (0, 10.67), (10.185, 13.95), (REAR.length, 11.315)  # top of the rear wall, just under the sheets
DECK = dict(z=7., out=1.07, end=17.45, thick=.2, rail=1.05)
METAL = dict(eave=10.77, out=1.5, board=.16, rise=.3068, west=.3563, east=.3223, back=.3135, peak=(7.48, 8.93, 13.97), kink=(11.7, 4.5, 12.61), end=17.52, north=12.4)
# East house.
ARCHES = [(s, 1.57, 2.29, 4.22) for s in (2.12, 5.05, 10.65, 15.48)]
SECOND, THIRD = [(s, 1.64, 6.96, 9.32) for s in (2.14, 6.38, 10.62, 15.49)], [(s, 1.64, 10., 13.5) for s in (2.14, 6.38, 10.62)]
BAYDOOR, DOOR, TRIPLE = (15.42, 2.06, 10., 13.5), (7.45, 1.52, .62, 3.93), [(15.42+1.07*i, .765, 15.45, 17.26) for i in (-1, 0, 1)]
CLAY = dict(z=14.59, out=1.8, rise=.5266, ridge=4.79, under=14.16, end=12.72, bay=12.6, back=7.1)
TOWER = dict(deep=5., cornice=18.04, wall=19.15, floor=13.9, parapet=14.81)
DORMERS = (2.55, 6.44, 10.37)
# The side towards the old barracks is a guess: a door with its own balcony and plain windows round it.
FLANKLOW = [(s, 1.3, 2.29, 4.22) for s in (2.4, 6.6, 10.2)]
FLANKUP = [(2.6, 1.5, 10., 13.3), (6.7, 1.3, 10.9, 13.), (10., 1.3, 10.9, 13.), (2.6, 1.4, 7., 9.3), (6.7, 1.4, 7., 9.3), (10., 1.4, 7., 9.3)]
TRIM, SHUTTER, IRON, WOOD, PALE = "House blue", "Shutter green", "Iron", "Door dark", "Trim grey"
# Both fronts share one warm white in close steps. The kit has nothing close to these.
PLASTER = weather.Ramp("House white", "Paint", 14, "f0ece1", "e6e1d5", "dbd5c7", "c5bdad", "a0978a")
# The same white where the sun of the viewer falls straight on it, which would turn it to cream. Dirt keeps its warm tone.
SUNLIT = weather.Ramp("House white in sun", "Paint", 14, "efede8", "e5e2dc", "dad6cd", "c4bdaf", "a0978a")
OCHRE = weather.Ramp("House ochre", "Paint", 8, "e6bb92", "dbab80", "cb9970", "a87c5a")
kit.PAINT.update({TRIM: ("Paint", "90a7a7"), SHUTTER: ("Paint", "2f9149"), **{n: weather.PAINT[n] for r in (PLASTER, SUNLIT, OCHRE) for n in r.names}})
kit.TWINS.update({(n, 2): m for n, m in zip(PLASTER.names, SUNLIT.names)})
LIGHT, BASE, SOFT, SHADE = (PLASTER.names[i] for i in (0, 2, 4, 7))
RUST = "Old brick 11", "Old brick 12", "Old brick 11", "Old brick 10", "Stone plum", "Old brick 11", "Old brick 10", "Old brick 09"
TILE = "Shore rock 05", "Brick joint", "Old brick 08", "Shore rock 06", "Brick joint", "Shore rock 06", "Old brick 09", "Brick dark", "Shore rock 07", "Clay 0"


def begin():
    at = kit.place(PLAN, AT)
    kit.start(TITLE, at["lat"], at["lon"], NAME, CREDIT.format(NAME),
              "City grid. Outline from the map, fronts moved to fit four photos. Heights and openings are read from them.", COLLECTIONS)


def arch(s, w, z, spring):
    return Opening(s, w, z, spring, w/2)


def square(s, w, z, top):
    return Opening(s, w, z, top, 0)


# Walls.
def paint(seed, ground=None, tones=PLASTER):
    """Quiet old paint in soft clouds, with splashed dirt that fades out above the `ground`."""
    cloud, fine = weather.mottle(seed, 4., 3., 2), weather.mottle(seed+3, .22, .5, 2)
    dirt = weather.foot(ground, .75, 1.3) if ground else lambda s, z: 0.
    return tones, weather.coats((tones, lambda s, z: .13+.05*cloud(s, z)+.018*fine(s, z)+dirt(s, z)*(.24+.16*fine(s, z))))


def wall(p, path, z0, z1, ops=(), seed=1, s0=0., s1=None, deep=.2, at=(), edge=LIGHT, low=False, reveals=None, tones=PLASTER):
    """Wall face cut round real openings, with its reveals. The near face carries the wear and is flat, so that only its tones
    show. Its cells are small within reach of the eye when it is `low`. The far one has its mean tone."""
    rings, s1 = [outline(o) for o in ops], s1 or path.length
    more = dict(openings=[[r[0], *r[:0:-1]] for r in rings], at=at, seed=seed, grit=.004)
    coat = paint(seed, .5 if low else None, tones)
    cell = (lambda s, z: .36 if z < 1.2 else .75 if z < 2.6 else 1.4) if low else 2.
    near = weather.skin(p.near("walls"), path, z0, z1, *coat, cell=cell, d=.01, s0=s0-.01*(s0 == 0), s1=s1+.01*(s1 == path.length), **more)
    weather.skin(p.far("walls"), path, z0, z1, *coat, cell=1e4, adapt=0, match=near, calm=1., s0=s0, s1=s1, **more)
    for r in rings:
        for a, b in zip(r, r[1:]+r[:1]):
            (reveals or p.far("reveals")).face(edge, *[path.xyz(s, d, z) for (s, z), d in ((a, .01), (b, .01), (b, -deep), (a, -deep))])


def console(part, mat, path, s, wide, shape):
    """Bracket below a slab: (d, z) points from the foot at the wall round to the top at the wall, closed at both sides."""
    for e in (-1, 1):
        part.face(mat, *[path.xyz(s+e*wide/2, d, z) for d, z in shape][::-e])
    for (d, z), (c, y) in zip(shape, shape[1:-1]):
        part.face(mat, path.xyz(s-wide/2, d, z), path.xyz(s+wide/2, d, z), path.xyz(s+wide/2, c, y), path.xyz(s-wide/2, c, y))


def frame(part, mat, path, d, s0, s1, z0, z1, w, out=.05, foot=True):
    """Four bars round a rectangle, inside it when w is positive."""
    for a, b, lo, hi in ((s0, s0+w, z0, z1), (s1-w, s1, z0, z1), (s0+w, s1-w, z1-w, z1), *([(s0+w, s1-w, z0, z0+w)] if foot else [])):
        a, b, lo, hi = min(a, b), max(a, b), min(lo, hi), max(lo, hi)
        block(part, mat, path, a, b, lo, hi, d+out, d)


def rim(part, mat, path, d, s0, s1, z0, z1, w):
    """Flat mitred border inside a rectangle."""
    a, b = [(s0, z0), (s1, z0), (s1, z1), (s0, z1)], [(s0+w, z0+w), (s1-w, z0+w), (s1-w, z1-w), (s0+w, z1-w)]
    for i in range(4):
        flat(part, mat, path, d, a[i], a[(i+1) % 4], b[(i+1) % 4], b[i])


def jamb(part, mat, path, s0, s1, z0, z1, d, base=0.):
    """Upright strip with a front and two sides, closed off by other work above and below."""
    flat(part, mat, path, d, (s0, z0), (s1, z0), (s1, z1), (s0, z1))
    for s, e in ((s0, 1), (s1, -1)):
        part.face(mat, *[path.xyz(s, *q) for q in ((base, z0), (d, z0), (d, z1), (base, z1))][::e])


# West house.
def dressing(p, path, o, foot):
    """Blue-grey arch with impost blocks and jambs that run down to `foot`."""
    r, z, body, fine = o.w/2, o.spring, p.mid("surrounds"), p.near("surround lines")
    ring(p.far("surrounds"), TRIM, path, o.s, z, r, r+.15, 0, .03, "f", 4)
    ring(body, TRIM, path, o.s, z, r-.004, r+.155, 0, .05, "fo", 8)
    ring(fine, TRIM, path, o.s, z, r-.004, r+.09, -.2, .054, "i", 8)
    ring(fine, TRIM, path, o.s, z, r+.095, r+.17, .05, .08, "fo", 8)
    for e in (-1, 1):
        a, b = sorted((o.s+e*r, o.s+e*(r+.15)))
        flat(p.far("surrounds"), TRIM, path, .03, (a, foot), (b, foot), (b, z), (a, z))
        a, b = sorted((o.s+e*(r-.004), o.s+e*(r+.155)))
        jamb(body, TRIM, path, a, b, foot, z-.09, .05)
        a, b = sorted((o.s+e*(r+.095), o.s+e*(r+.17)))
        jamb(fine, TRIM, path, a, b, foot, z-.12, .08, .05)
        a, b = sorted((o.s+e*(r-.04), o.s+e*(r+.215)))
        block(body, TRIM, path, a, b, z-.09, z, .1, -.06)
        block(fine, TRIM, path, a+.03, b-.03, z-.15, z-.1, .085, -.03)


def spokes(p, path, o, d, mat, n=5, hub=.2):
    """Thin bars that fan out from a half disc over the leaves."""
    r = o.w/2
    for i in range(1, n+1):
        t = pi*i/(n+1)
        ribbon(p.near("fanlights"), mat, path, d+.02, [(o.s+hub*cos(t), o.spring+.05+hub*sin(t)), (o.s+(r-.02)*cos(t), o.spring+(r-.02)*sin(t))], .034)
    flat(p.near("fanlights"), mat, path, d+.024, *[(o.s+hub*cos(pi*i/6), o.spring+.05+hub*sin(pi*i/6)) for i in range(7)])
    ribbon(p.near("fanlights"), mat, path, d+.028, [(o.s+(r-.03)*cos(pi*i/8), o.spring+(r-.03)*sin(pi*i/8)) for i in range(9)], .06)


# Iron scrolls in the head of an arch, one half, in radii from the middle of its foot.
SCROLLS = (((.36, .04), (.22, .3), (.1, .5), (.08, .67), (.18, .78), (.31, .74), (.35, .61), (.26, .54), (.19, .62)),
           ((.36, .04), (.44, .3), (.52, .52), (.64, .63), (.75, .54), (.72, .41), (.61, .4), (.59, .49)),
           ((.04, .09), (.12, .24), (.24, .25), (.27, .13), (.18, .09), (.15, .16)), ((.42, .06), (.52, .22), (.64, .25), (.68, .14), (.6, .08), (.55, .14)),
           ((.7, .05), (.8, .24), (.9, .22), (.88, .1), (.8, .1)))


def curls(p, path, o, d):
    """Iron scrolls in the head of an arch, the same on both sides of a middle bar."""
    r, z, part = o.w/2, o.spring, p.near("fanlights")
    for e in (-1, 1):
        for line in SCROLLS:
            ribbon(part, IRON, path, d+.004*e, [(o.s+e*x*r, z+y*r) for x, y in line], .015)
    ribbon(part, IRON, path, d+.008, [(o.s+(r-.015)*cos(pi*i/10), z+(r-.015)*sin(pi*i/10)) for i in range(11)], .024)
    for a, b, lo, hi in ((-r, r, .01, .035), (-.012, .012, .03, r-.02)):
        flat(part, IRON, path, d+.012, (o.s+a, z+lo), (o.s+b, z+lo), (o.s+b, z+hi), (o.s+a, z+hi))


def sash(p, path, o, wood, glass, blind=None, scrolls=None):
    """Two glazed leaves with a wooden foot, under a half-round light. `scrolls` is the tone of the pane behind iron curls."""
    a, b, z, d = o.s-o.w/2, o.s+o.w/2, o.spring, -.15
    flat(p.far("windows"), glass, path, d, *outline(o))
    part = p.mid("sashes")
    for s0, s1, z0, z1 in ((a, a+.08, o.z, z), (b-.08, b, o.z, z), (o.s-.06, o.s+.06, o.z, z), (a, b, z-.07, z+.05), (a, b, o.z, o.z+.09)):
        flat(part, wood, path, d+.03, (s0, z0), (s1, z0), (s1, z1), (s0, z1))
    for s0, s1 in ((a+.08, o.s-.06), (o.s+.06, b-.08)):
        rim(p.near("sash bars"), wood, path, d+.036, s0-.006, s1+.006, o.z+1.02, z-.066, .05)
        if blind:
            flat(p.mid("blinds"), blind, path, d+.012, (s0, o.z+1.02), (s1, o.z+1.02), (s1, z-.07), (s0, z-.07))
    flat(p.mid("panels"), SHADE, path, d+.012, (a+.08, o.z+.09), (b-.08, o.z+.09), (b-.08, o.z+1.02), (a+.08, o.z+1.02))
    if scrolls:
        flat(p.mid("panes"), scrolls, path, d+.01, *[(o.s+(a-o.s)*cos(pi*i/8), z+(o.s-a)*sin(pi*i/8)) for i in range(9)][::-1])
        curls(p, path, o, d+.08)
    else:
        spokes(p, path, o, d, wood)


def juliet(p, path, o):
    """Low iron rail with hearts across the foot of a window, with the white panel under it."""
    a, b, d = o.s-o.w/2, o.s+o.w/2, .03
    block(p.mid("panels"), SOFT, path, a, b, o.z-.004, o.z+.19, 0, -.15)
    for z in (o.z+.25, o.z+.98):
        bar(p.near("window iron"), IRON, path.xyz(a, d, z), path.xyz(b, d, z), .013)
    lace(p.near("window iron"), path, a, b, o.z+.25, .73, d, 3)


# One bay of the balcony iron, in shares of its width and height: half a heart on the tall upright, a horn on the short one, a hoop.
HEART = (0, .26), (.23, .39), (.42, .58), (.46, .77), (.36, .91), (.21, .91), (.15, .8), (.23, .72)
HORN = (.5, .22), (.46, .36), (.37, .41), (.29, .36), (.32, .28)
HOOP = (.05, .2), (.16, .04), (.34, .04), (.45, .2)


def lace(part, path, s0, s1, z, h, d, n):
    """Iron rail of n bays: hearts on tall uprights, short uprights with two horns between them, hoops along the foot."""
    w = (s1-s0)/n
    for i in range(n+1):
        bar(part, IRON, path.xyz(s0+w*i, d, z), path.xyz(s0+w*i, d, z+h), .008, path.normal(s0))
        for e in (-1, 1):
            for line, k in ((HEART, .004), (HORN, -.004), (HOOP, .008)) if 0 <= i+e <= n else ():
                ribbon(part, IRON, path, d+k*e, [(s0+w*(i+e*x), z+h*y) for x, y in line], .013)
    for i in range(n):
        x = s0+w*(i+.5)
        flat(part, IRON, path, d, (x-.007, z), (x+.007, z), (x+.007, z+h*.26), (x-.007, z+h*.26))


def french(p, path, o, ajar=None):
    """Tall upper door: glazed leaves with pale curtains, or an open dark doorway with its leaves against the wall."""
    a, b, z, d = o.s-o.w/2, o.s+o.w/2, o.spring, -.15
    flat(p.far("windows"), "Glass dark", path, d, *outline(o))
    spokes(p, path, o, d, "Bark light")
    part = p.mid("sashes")
    flat(part, "Timber black", path, d+.03, (a, z-.12), (b, z-.12), (b, z+.05), (a, z+.05))
    if ajar is None:
        for s0, s1 in ((a, o.s-.02), (o.s+.02, b)):
            flat(part, "Timber black", path, d+.03, (s0, o.z), (s1, o.z), (s1, z-.12), (s0, z-.12))
            flat(p.far("curtains"), "White stain", path, d+.036, (s0+.15, o.z+1.05), (s1-.15, o.z+1.05), (s1-.15, z-.26), (s0+.15, z-.26))
            rim(p.near("sash bars"), "Riser", path, d+.042, s0+.12, s1-.12, o.z+1.02, z-.23, .035)
            rim(p.near("sash bars"), "Riser", path, d+.042, s0+.12, s1-.12, o.z+.15, o.z+.88, .05)
        return
    for e in (-1, 1):
        s0, s1 = sorted((o.s+e*o.w/2, o.s+e*(o.w/2+.68)))
        block(p.far("shutters"), ajar, path, s0, s1, o.z+.05, z-.1, .16, .1)
        flat(p.far("curtains"), "White", path, .166, (s0+.13, o.z+1.1), (s1-.13, o.z+1.1), (s1-.13, z-.24), (s0+.13, z-.24))
        rim(p.near("sash bars"), "Leaf dark" if ajar == SHUTTER else "Riser", path, .166, s0+.12, s1-.12, o.z+.18, o.z+.95, .05)


def drape(p, path, s0, s1, z0, z1, d, folds):
    """Curtain in soft upright folds."""
    w = (s1-s0)/folds
    for i in range(folds):
        a = s0+w*i
        for (x, u), (y, v), m in (((a, 0), (a+w*.55, .06), "Paving light"), ((a+w*.55, .06), (a+w, 0), "White stain")):
            p.near("drapes").face(m, path.xyz(x, d+u, z0), path.xyz(y, d+v, z0), path.xyz(y, d+v, z1), path.xyz(x, d+u, z1))


def sconce(p, path, s, z, k):
    """Small wall lantern on a curved arm."""
    q = path.xy(s, .17*k)
    kit.lathe((p.mid if k > 1 else p.near)("sconces"), "Iron", q, z, [(.05*k, -.02*k), (.11*k, .2*k), (.125*k, .22*k), (.02*k, .33*k)], 5, 0, False)
    for i in range(5):
        t = tau*(i+.5)/5
        part, r = p.near("sconce glass"), .075*k
        c, e = (cos(t), sin(t)), (-sin(t)*.032*k, cos(t)*.032*k)
        part.face("Lantern", *[(q[0]+c[0]*(r+g*.03*k)+v*e[0], q[1]+c[1]*(r+g*.03*k)+v*e[1], z+(.04+.13*g)*k) for v, g in ((-1, 0), (1, 0), (1, 1), (-1, 1))])
    kit.tube(p.near("sconces"), IRON, [path.xyz(s, 0, z+.2*k), path.xyz(s, .06*k, z+.42*k), path.xyz(s, .17*k, z+.4*k), path.xyz(s, .17*k, z+.3*k)], .012*k, (*path.u, 0), 3)


def hoodlet(p, path, s):
    """Blue-grey shelf on two brackets over a cellar door, and the door."""
    a, b = s-.465, s+.465
    flat(p.far("doors"), SOFT if s < 6 else "Timber black", path, .02, (a, .5), (b, .5), (b, 2.87), (a, 2.87))
    frame(p.mid("door frames"), SOFT, path, 0, a-.09, b+.09, .5, 2.96, .09, .05, False)
    frame(p.near("door panels"), SOFT if s < 6 else "Riser", path, .02, a+.1, b-.1, 1.75, 2.75, .05, .02)
    flat(p.near("door panels"), "Olive stain" if s < 6 else "Glass dark", path, .026, (a+.15, 1.8), (b-.15, 1.8), (b-.15, 2.7), (a+.15, 2.7))
    kit.slab(p.far("door hoods"), TRIM, path, s-.8, s+.8, 3.14, 3.26, 0, .3, back=False)
    kit.slab(p.near("hood mouldings"), TRIM, path, s-.72, s+.72, 3.26, 3.33, 0, .24, back=False)
    kit.slab(p.near("hood mouldings"), TRIM, path, s-.74, s+.74, 3.07, 3.14, 0, .22, back=False)
    for e in (-1, 1):
        console(p.mid("hood brackets"), TRIM, path, s+e*.6, .1, [(0, 2.62), (.05, 2.64), (.06, 2.86), (.19, 3.0), (.19, 3.07), (0, 3.07)])


def cellar(p, path, s, w=1.5):
    """Low barred window at the foot of the wall."""
    a, b, lo, hi = s-w/2, s+w/2, 1.62, 2.14
    flat(p.far("windows"), "Glass dark", path, .02, (a, lo), (b, lo), (b, hi), (a, hi))
    frame(p.near("cellar bars"), SOFT, path, 0, a-.04, b+.04, lo-.04, hi+.04, .05, .04)
    for i in range(1, 9):
        x = a+w*i/9
        flat(p.near("cellar bars"), SOFT if i % 3 == 0 else IRON, path, .03, (x-.012, lo), (x+.012, lo), (x+.012, hi), (x-.012, hi))


def westhouse():
    p = kit.Parts(1, "West house walls")
    low, high = [arch(*o) for o in LOWER], [arch(*o) for o in UPPER]
    lane, laneup = [arch(*o) for o in LANE], [arch(*o) for o in LANEUP]
    wall(p, WEST, 0, TOP, low+high, 3, edge=TRIM, low=True)
    wall(p, SIDE, 0, TOP+.07, [*lane, square(*LANEDOOR), *laneup], 5, edge=TRIM, low=True)
    flat(p.far("walls"), BASE, REAR, 0, (0, 0), (REAR.length, 0), *HIP[::-1])
    p.finish()

    p = kit.Parts(2, "West house openings")
    looks = (("White stain", "Glass dark", None, "Seawall"), ("White shade", "Glass dark", "Old marble 06", "Seawall"), ("Trim grey", "Glass dark", "Old ochre 05"), ("White shade", "Glass dark", "White stain", "Stone grey"))
    for o, look in zip(low, looks):
        sash(p, WEST, o, *look)
    for o in lane:
        sash(p, SIDE, o, PALE, "Old marble 07", None, "Seawall" if o.s > 5 else None)
        for i in range(22):
            z = o.z+1.1+.062*i
            flat(p.near("louvres"), "Old marble 05", SIDE, -.125, *[(o.s+x, z+y) for x, y in ((-.6, 0), (.6, 0), (.6, .026), (-.6, .026))])
    for path, row in ((WEST, low), (SIDE, lane)):
        for o in row:
            dressing(p, path, o, 2.49)
            juliet(p, path, o)
            block(p.mid("surrounds"), TRIM, path, o.s-.92, o.s+.92, 2.47, 2.66, .07)
            sconce(p, path, o.s, 2.42, .8)
            cellar(p, path, o.s)
    for i, o in enumerate(high):
        french(p, WEST, o, ajar={0: "Timber black", 3: SHUTTER}.get(i))
        dressing(p, WEST, o, DECK["z"])
    for o in laneup:
        french(p, SIDE, o)
        dressing(p, SIDE, o, DECK["z"])
    a, b = high[0], high[3]
    flat(p.mid("curtains"), "White shade", WEST, -.1, (a.s-.69, 9.05), *[(a.s-.69+1.38*i/14, 9.05-.09*(i % 2)) for i in range(1, 14)], (a.s+.69, 9.05), (a.s+.69, 9.6), (a.s-.69, 9.6))
    flat(p.mid("curtains"), "Paving light", WEST, -.12, (b.s-.6, 7.1), (b.s+.62, 7.1), (b.s+.62, 9.6), (b.s-.6, 9.6))
    drape(p, WEST, b.s-.62, b.s+.64, 7.06, 9.6, -.11, 8)
    for s in DOORS:
        hoodlet(p, WEST, s)
    # Door on the side street: grey frame, dark grille over pale leaves with small panes.
    o = square(*LANEDOOR)
    a, b, z, hi = o.s-o.w/2, o.s+o.w/2, o.z, o.spring
    flat(p.far("doors"), "Old marble 06", SIDE, -.2, (a, z), (b, z), (b, 4.3), (a, 4.3))
    flat(p.far("doors"), "Glass dark", SIDE, -.2, (a, 4.3), (b, 4.3), (b, hi), (a, hi))
    frame(p.mid("surrounds"), TRIM, SIDE, 0, a-.2, b+.2, z, hi+.2, .2, .06, False)
    block(p.mid("surrounds"), TRIM, SIDE, a-.28, b+.28, hi+.2, hi+.28, .12)
    block(p.mid("surrounds"), TRIM, SIDE, a-.02, b+.02, 4.24, 4.36, .02, -.2)
    for i in range(3):
        for j in range(7):
            s0, z0 = a+.17+.32*i, z+.62+.35*j
            flat(p.near("door panels"), "White stain" if (i*3+j*5) % 7 else "Seawall light", SIDE, -.194, (s0, z0), (s0+.26, z0), (s0+.26, z0+.29), (s0, z0+.29))
    for z0, z1 in ((z+.1, z+.52), (3.78, 4.22)):
        rim(p.near("door panels"), SHADE, SIDE, -.194, a+.12, b-.12, z0, z1, .07)
    for i in range(1, 8):
        bar(p.near("window iron"), IRON, SIDE.xyz(a+o.w*i/8, -.1, 4.36), SIDE.xyz(a+o.w*i/8, -.1, hi), .012, SIDE.n)
    for s in (4.84, 9.09, 13.3):
        sconce(p, WEST, s, 9.55, 1.15)
    p.finish()
    balcony()
    metalroof()


def corner(line, k):
    """Line that faces out along the diagonal of the corner at the end of `line` and the start of `k`."""
    x, y = line.n[0]+k.n[0], line.n[1]+k.n[1]
    m, c = hypot(x, y), line.b
    return Line((c[0]+y/m, c[1]-x/m), (c[0]-y/m, c[1]+x/m))


def balcony():
    """Slab that turns the corner on blue-grey brackets, and its iron."""
    p, z, out, t = kit.Parts(4, "West house balcony"), DECK["z"], DECK["out"], DECK["thick"]
    c = Chain([SIDE.xy(.1), W, WEST.xy(DECK["end"])])
    kit.slab(p.far("slab"), LIGHT, c, 0, c.length, z-t, z, 0, out, "Paving", back=False)
    kit.slab(p.near("slab edge"), LIGHT, c, -.012, c.length+.012, z-.09, z+.012, out-.04, out+.035, back=False)
    kit.slab(p.near("slab edge"), SOFT, c, -.006, c.length+.006, z-t+.03, z-.09, out-.04, out+.015, back=False)
    shape = [(0, 6.4), (.16, 6.4), (.17, 6.53), (.52, 6.55), (.66, 6.67), (.88, 6.72), (.88, 6.795), (0, 6.795)]
    for path, row in ((WEST, (1.68, 3.72, 6.19, 7.98, 10.36, 12.02, 14.5, 17.)), (SIDE, (.35, 1.16, 3.2, 4.45, 6.78, 8.1, 10.2))):
        for s in row:
            console(p.mid("brackets"), TRIM, path, s, .24, shape)
    console(p.mid("brackets"), TRIM, corner(SIDE, WEST), 1., .24, [(d*1.38, h) for d, h in shape])
    p.finish()
    p, h, k = kit.Parts(5, "West house iron"), DECK["rail"], out-.06
    runs = [c.xy(.03, k), c.xy(c.k[1], k), c.xy(c.length-.04, k)]
    for a, b in ((c.xy(.03, .02), runs[0]), *zip(runs, runs[1:]), (runs[2], c.xy(c.length-.04, .02))):
        line = Line(a, b)
        kit.quad(p.far("rail"), IRON, line, 0, line.length, z+h-.03, z+h, .02)
        block(p.mid("rail"), IRON, line, 0, line.length, z+h-.012, z+h+.02, .025, -.025)
        bar(p.near("rail"), IRON, line.xyz(0, 0, z+.1), line.xyz(line.length, 0, z+.1), .012)
        n = max(2, round(line.length/.4))
        for i in range(0, n+1, 8):
            x = line.length*i/n
            flat(p.far("rail"), IRON, line, 0, (x-.015, z), (x+.015, z), (x+.015, z+h-.03), (x-.015, z+h-.03))
        for i in range(0, n+1, 4):
            bar(p.mid("rail"), IRON, line.xyz(line.length*i/n, 0, z), line.xyz(line.length*i/n, 0, z+h), .014)
        lace(p.near("rail"), line, 0, line.length, z+.1, h-.1, 0, n)
    guard(p, WEST, DECK["end"]+.05, 8.05, 1.15, 7.)
    p.finish()


def guard(p, path, s, z, r, foot):
    """Quarter fan of spikes that keeps climbers from one balcony to the next. It stands square to the wall."""
    line = Line(path.xy(s, 0), path.xy(s, 2))
    part = p.near("fan guards")
    bar(p.mid("fan guards"), IRON, line.xyz(.03, 0, foot), line.xyz(.03, 0, z+r*1.35), .015)
    for i in range(13):
        t = pi/2*(1-i/13)
        k = r*(1.35-.25*sin(2*t))
        bar(part, IRON, line.xyz(.05, 0, z), line.xyz(.05+k*cos(t), 0, z+k*sin(t)), .009)
    ribbon(part, IRON, line, .012, [(.05+r*.86*cos(pi/2*i/8), z+r*.86*sin(pi/2*i/8)) for i in range(9)], .022)
    for i in range(6):
        bar(part, IRON, line.xyz(.05+.18*i, 0, foot), line.xyz(.05+.18*i, 0, z), .009)


def metalroof():
    """Rusty sheet roof: hips from the plaza corners up to a ridge that runs back, and a low arm along the east house."""
    p, m = kit.Parts(3, "West house roof"), METAL
    o, end, north, (ps, pd, pz), (ks, kd, kz) = m["out"], m["end"], m["north"], m["peak"], m["kink"]
    drop, rng = m["board"], random.Random(5)
    south = lambda s, d: m["eave"]+m["rise"]*(d+o)
    west = lambda s, d: m["eave"]+m["west"]*(s+o)
    east = lambda s, d: pz-m["east"]*(s-ps)
    back = lambda s, d: kz-m["back"]*(d-kd)
    turn = kd+(end-ks)*m["east"]/m["back"]
    at = lambda s, d, z: WEST.xyz(s, -d, z)
    # Each plane: outline in (s, depth), height, whether the ribs run back from the plaza, pitch of the ribs.
    planes = (([(-o, -o), (end, -o), (end, kd), (ks, kd), (ps, pd)], south, True, .24), ([(-o, north), (-o, -o), (ps, pd), (ps, north)], west, False, .24),
              ([(ps, pd), (ks, kd), (end, turn), (end, north), (ps, north)], east, False, .4), ([(ks, kd), (end, kd), (end, turn)], back, True, .4))
    cloud = weather.mottle(8, 5., 4., 2)
    for poly, z, along, pitch in planes:
        p.far("slopes").face("Old brick 11", *[at(s, d, z(s, d)) for s, d in poly])
        q = [(s, d) if along else (d, s) for s, d in poly]
        put = lambda u, v, h: at(*((u, v) if along else (v, u)), z(*((u, v) if along else (v, u)))+h)
        lo, hi = min(u for u, _ in q), max(u for u, _ in q)
        n = round((hi-lo)/pitch)
        turned = 1 if along else -1
        tones = {}
        for i in range(n):
            u, w = lo+(hi-lo)*(i+.5)/n, (hi-lo)/n/2
            t = sorted(a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0]) for a, b in zip(q, q[1:]+q[:1]) if (a[0] <= u) != (b[0] <= u))
            if len(t) < 2 or t[-1]-t[0] < .1:
                continue
            v0, v1 = t[0]-(.05 if t[0] < -o+.01 else 0), t[-1]
            cut = [v0, *(x for x in (2.35*k+1.1*(i//4 % 2) for k in range(7)) if v0+.3 < x < v1-.3), v1]
            for a, b in zip(cut, cut[1:]):
                key = i//4, round(b, 1)
                if key not in tones:
                    x = .5+.42*cloud(*key)+rng.uniform(-.25, .25)
                    tones[key] = RUST[round(weather.clip(x)*(len(RUST)-1))] if rng.random() > .1 else rng.choice(("Old brick 09", "Old brick 08", "Old brick 12"))
                    if along and pitch < .3 and u > 14.1 and b > .3:  # tan and bare sheets at the east end
                        tones[key] = rng.choice(("Rock", "Old brick 09", "Rock") if u < 16.4 else ("Old brick 08", "Old brick 10"))
                for x, y in ((-w, 0), (0, w)):
                    f = [put(u+x, a, .034 if x == 0 else .008), put(u+y, a, .034 if y == 0 else .008), put(u+y, b, .03 if y == 0 else .006), put(u+x, b, .03 if x == 0 else .006)]
                    p.near("sheets").face(tones[key], *f[::turned])
    # Weathered fascia and the brown boards under the wide eaves, which follow the slope.
    far, wood, inner = p.far("eaves"), "Bark 4", o*m["rise"]
    a, b, c, x = (-o, north), (-o, -o), (end, -o), m["eave"]
    for q, r in ((a, b), (b, c)):
        far.face("Seawall", at(*q, x-drop), at(*r, x-drop), at(*r, x), at(*q, x))
    lift = x-drop+o*m["west"]
    far.face(wood, at(0, north, lift), at(0, 0, x-drop+inner), at(*b, x-drop), at(*a, x-drop))
    far.face(wood, at(0, 0, x-drop+inner), at(end, 0, x-drop+inner), at(*c, x-drop), at(*b, x-drop))
    far.face("Seawall", at(*c, x-drop), at(end, 0, x-drop+inner), at(end, 0, x+inner), at(*c, x))
    far.face("Seawall", at(0, north, lift), at(*a, x-drop), at(*a, x), at(ps, north, pz), at(ps, north, pz-drop))
    lines = p.near("soffit boards")
    for i in range(1, 9):
        e = o*i/9
        z0, z1 = x-drop+m["rise"]*(o-e)-.006, x-drop+m["west"]*(o-e)-.006
        lines.face("Bark 1", at(-e, -e, z0), at(-e+.02, -e+.02, z0), at(end, -e+.02, z0), at(end, -e, z0))
        lines.face("Bark 1", at(-e+.02, -e+.02, z1), at(-e, -e, z1), at(-e, north, z1), at(-e+.02, north, z1))
    kit.quad(p.near("sheets"), "Stone grey", Line(at(-o, -o, 0)[:2], at(end, -o, 0)[:2]), 0, end+o, x-.045, x-.03, .012)
    # Ridge and hip strips, the raised sheet and the aerial beside the peak.
    top = at(ps, pd, pz+.05)
    for q, h in (((-o, -o), x+.05), ((ks, kd), kz+.05), ((ps, north), pz+.05)):
        bar(p.mid("ridge"), "Old brick 09", at(*q, h), top, .09)
    # A lifted sheet west of the peak, strips of tar on the front slope and a small aerial.
    lid = [at(s, d, west(s, d)+h) for s, d, h in ((4.95, pd-.7, .12), (6.25, pd-.5, .1), (6.25, pd+1.1, .1), (4.95, pd+1.1, .12))]
    p.mid("lifted sheet").face("Old brick 12", *lid)
    for a, b in zip(lid, lid[1:]+lid[:1]):
        p.mid("lifted sheet").face("Old brick 13", (*a[:2], a[2]-.14), (*b[:2], b[2]-.14), b, a)
    for s0, s1, d0, d1 in ((4.9, 6.6, 5.5, 5.75), (6.4, 7.7, 5.75, 6.15), (7.2, 7.4, 6.2, 7.3), (7.95, 8.1, 6., 7.4), (8.5, 8.62, 6.1, 7.5), (10.9, 11.3, 5.2, 5.4)):
        p.near("tar").face("Old brick 13", *[at(s, d, south(s, d)+.05) for s, d in ((s0, d0), (s1, d0+.05), (s1, d1), (s0, d1-.04))])
    q = at(6., pd+.6, 0)[:2]
    kit.rod(p.near("aerial"), "Iron", (*q, west(6., 0)), (*q, west(6., 0)+.62), .012, 3)
    r = Line(q, at(7., pd+1., 0)[:2])
    for i in range(4):
        kit.rod(p.near("aerial"), "Iron", r.xyz(.14*i-.2, -.17, west(6., 0)+.56), r.xyz(.14*i-.2, .17, west(6., 0)+.56), .007, 3)
    p.finish()


# East house.
# Tone of the glass and of its lower part, which mirrors the houses across the square: evening sky, or shade.
PANES = ("Lantern", "Old marble 03"), ("Seawall light", "Seawall")


def pane(p, path, o, tones, cols=2, ajar=None):
    """Brown framed glass in a square opening: leaves below a row of small lights. The leaf `ajar` stands open on a dark room."""
    a, b, lo, hi, m, d, transom = o.s-o.w/2, o.s+o.w/2, o.z, o.spring, o.w/cols, -.14, .58
    bars, k = p.mid("sashes"), hi-transom
    flat(p.far("windows"), WOOD, path, d, (a, lo), (b, lo), (b, hi), (a, hi))
    if ajar is None:
        flat(p.far("glass"), tones[0], path, d+.02, (a+.12, lo+.14), (b-.12, lo+.14), (b-.12, hi-.12), (a+.12, hi-.12))
    else:
        s = a+m*ajar
        flat(p.far("glass"), "Glass dark", path, d+.02, (s, lo), (s+m, lo), (s+m, k), (s, k))
        flat(p.mid("glass"), tones[0], path, d+.02, *((a+.09, lo+.12), (s, lo+.12), (s, k), (s+m-.09, k), (s+m-.09, hi-.09), (a+.09, hi-.09)))
        line = Line(path.xy(s+m-.02, .01), (path.xy(s+m-.02+.62*m, .01+.76*m)))
        block(p.mid("leaves"), WOOD, line, 0, line.length, lo+.05, k, .02, -.02)
        for e, x in ((line, 0), (Line(line.b, line.a), 0)):
            flat(p.mid("leaves"), tones[0], e, .026, (.09, lo+.16), (line.length-.09, lo+.16), (line.length-.09, k-.1), (.09, k-.1))
    for s0, s1, z0, z1 in ((a, a+.09, lo, hi), (b-.09, b, lo, hi), (a, b, hi-.09, hi), (a, b, lo, lo+.12), (a, b, k-.07, k+.07),
                           *((a+m*i-.07, a+m*i+.07, lo, hi) for i in range(1, cols))):
        flat(bars, WOOD, path, d+.04, (s0, z0), (s1, z0), (s1, z1), (s0, z1))
    for i in range(cols):
        s0, s1 = a+m*i+.08, a+m*(i+1)-.08
        rim(p.near("sash bars"), "Door", path, d+.046, s0-.012, s1+.012, k+.058, hi-.078, .04)
        if i == ajar:
            continue
        rim(p.near("sash bars"), "Door", path, d+.046, s0-.012, s1+.012, lo+.108, k-.058, .045)
        flat(p.near("mirrors"), tones[1], path, d+.026, (s0, lo+.12), (s1, lo+.12), (s1, lo+.12+.27*(k-lo)), (s0, lo+.12+.27*(k-lo)))


def barred(p, path, o):
    """Arched ground-floor window: brown leaves with small panes, iron bars that stand clear of the wall, and a sill."""
    a, b, z, r, d = o.s-o.w/2, o.s+o.w/2, o.spring, o.w/2, -.18
    flat(p.far("windows"), "Glass dark", path, d, *outline(o))
    for s0, s1, z0, z1 in ((a, a+.12, o.z, z), (b-.12, b, o.z, z), (o.s-.13, o.s+.13, o.z, z), (a, b, z-.1, z+.08), (a, b, o.z, o.z+.3)):
        flat(p.mid("sashes"), WOOD, path, d+.03, (s0, z0), (s1, z0), (s1, z1), (s0, z1))
    spokes(p, path, o, d+.01, WOOD, 3, .1)
    for s0, s1 in ((a+.12, o.s-.13), (o.s+.13, b-.12)):
        flat(p.mid("panes"), "Paving dark", path, d+.012, (s0+.05, o.z+.36), (s1-.05, o.z+.36), (s1-.05, z-.14), (s0+.05, z-.14))
        for i in range(1, 4):
            h = o.z+.36+(z-o.z-.5)*i/4
            flat(p.near("sash bars"), WOOD, path, d+.04, (s0, h-.022), (s1, h-.022), (s1, h+.022), (s0, h+.022))
        flat(p.near("sash bars"), WOOD, path, d+.044, ((s0+s1)/2-.02, o.z+.3), ((s0+s1)/2+.02, o.z+.3), ((s0+s1)/2+.02, z-.1), ((s0+s1)/2-.02, z-.1))
    ring(p.mid("surrounds"), LIGHT, path, o.s, z, r-.004, r+.07, 0, .03, "fo", 8)
    for e in (-1, 1):
        s0, s1 = sorted((o.s+e*(r-.004), o.s+e*(r+.07)))
        block(p.mid("surrounds"), LIGHT, path, s0, s1, o.z, z, .03)
    kit.slab(p.mid("sills"), LIGHT, path, a-.13, b+.13, o.z-.17, o.z, 0, .12, back=False)
    iron, n = p.near("window iron"), 10
    for i in range(1, n):
        x = -r+o.w*i/n
        flat(iron, IRON, path, -.06, (o.s+x-.011, o.z), (o.s+x+.011, o.z), *((o.s+x+e*.011, z+(r*r-(x+e*.011)**2)**.5) for e in (1, -1)))
    for h in (o.z+.12, o.z+.72, o.z+1.33, z):
        flat(iron, IRON, path, -.056, (a, h-.012), (b, h-.012), (b, h+.012), (a, h+.012))


def portal(p, path):
    """Moulded stone frame with a carved frieze and a curved pediment, orange double doors under a dark light."""
    o = square(*DOOR)
    a, b, z, hi, split = o.s-o.w/2, o.s+o.w/2, o.z, o.spring, 3.24
    flat(p.far("doors"), "Clay 2", path, -.2, (a, z), (b, z), (b, split), (a, split))
    flat(p.far("doors"), "Glass dark", path, -.2, (a, split), (b, split), (b, hi), (a, hi))
    for i in range(2):
        s0 = a+.05+i*o.w/2
        for z0, z1 in ((z+.12, z+.72), (z+.84, split-.1)):
            frame(p.mid("door panels"), "Door light", path, -.2, s0, s0+o.w/2-.1, z0, z1, .09, .03)
            block(p.near("door panels"), "Terracotta", path, s0+.15, s0+o.w/2-.25, z0+.15, z1-.15, -.175, -.2)
    block(p.near("door panels"), WOOD, path, o.s-.012, o.s+.012, z, split, -.16, -.2)
    block(p.mid("door panels"), WOOD, path, a, b, split-.03, split+.05, -.14, -.2)
    for i in range(1, 7):
        x = a+o.w*i/7
        flat(p.near("door panels"), IRON, path, -.17, (x-.01, split+.05), (x+.01, split+.05), (x+.01, hi), (x-.01, hi))
    for h in (1.32, 1.5):
        kit.lathe(p.near("door knobs"), "Mustard", path.xy(o.s-.06, -.14), h, [(0, 0), (.03, .03), (0, .06)], 5)
    stone, fine, out = p.mid("portal"), p.near("portal lines"), LIGHT
    for e in (-1, 1):
        for s0, s1, d in ((b-o.s, b-o.s+.24, .1), (b-o.s+.24, 1.33, .06)):
            s0, s1 = sorted((o.s+e*s0, o.s+e*s1))
            block(stone, out, path, s0, s1, z, hi, d)
        s0, s1 = sorted((o.s+e*(b-o.s+.1), o.s+e*(b-o.s+.14)))
        flat(fine, SHADE, path, .105, (s0, z), (s1, z), (s1, hi+.05), (s0, hi+.05))
        # Scrolled drop under each end of the frieze.
        console(stone, LIGHT, path, o.s+e*1.2, .2, [(0, 3.3), (.09, 3.34), (.07, 3.6), (.16, 3.9), (.2, 4.5), (0, 4.5)])
    block(stone, out, path, a-.24, b+.24, hi, hi+.14, .1)
    block(stone, SOFT, path, o.s-1.1, o.s+1.1, hi+.14, 4.52, .05)
    for i in range(9):
        # Plain fans stand for the carving.
        c = o.s-.96+.24*i
        ring(fine, LIGHT, path, c, hi+.2, .04, .115, .05, .09, "fo", 4)
        ring(fine, SHADE, path, c, hi+.2, .15, .17, .05, .07, "f", 4)
    kit.slab(stone, out, path, o.s-1.42, o.s+1.42, 4.52, 4.62, 0, .32, back=False)
    r, c = 2.05, 5.16-2.05
    arc = [(o.s+r*sin(t), c+r*cos(t)) for t in [(.76*(1-i/6)) for i in range(13)]]
    plate(stone, LIGHT, path, 0, .1, *[(o.s-1.3, 4.62), (o.s+1.3, 4.62)], *[(s, h) for s, h in arc if h > 4.64])
    for (s0, z0), (s1, z1) in zip(arc, arc[1:]):
        k = lambda s, h, g: (s+(o.s-s)*g/r, h+(c-h)*g/r)
        q = [k(s0, z0, 0), k(s1, z1, 0), k(s1, z1, .17), k(s0, z0, .17)]
        flat(stone, out, path, .3, *q)
        stone.face(out, path.xyz(*[q[1][0], 0, q[1][1]]), path.xyz(q[0][0], 0, q[0][1]), path.xyz(q[0][0], .3, q[0][1]), path.xyz(q[1][0], .3, q[1][1]))
        stone.face(SOFT, path.xyz(q[3][0], 0, q[3][1]), path.xyz(q[2][0], 0, q[2][1]), path.xyz(q[2][0], .3, q[2][1]), path.xyz(q[3][0], .3, q[3][1]))


def carriage(p, path, s, z):
    """Square hanging lantern on a bracket beside the door."""
    q, angle = path.xy(s, .42), degrees(atan2(path.u[1], path.u[0]))
    kit.lathe(p.mid("door lanterns"), "Lantern", q, z, [(.12, 0), (.2, .48)], 4, pi/4+angle*pi/180, False)
    kit.lathe(p.mid("door lanterns"), IRON, q, z+.48, [(.23, 0), (.2, .07), (.09, .17), (0, .2)], 4, pi/4+angle*pi/180, False)
    for i in range(4):
        t = pi/4+angle*pi/180+pi/2*i
        kit.rod(p.near("door lanterns"), IRON, (q[0]+.12*cos(t), q[1]+.12*sin(t), z), (q[0]+.2*cos(t), q[1]+.2*sin(t), z+.48), .014, 3, caps=False)
    kit.box(p.near("door lanterns"), IRON, q, angle, (.2, .2), z-.03, z+.01)
    block(p.near("door lanterns"), IRON, path, s-.03, s+.03, z+.2, z+.95, .03)
    kit.tube(p.near("door lanterns"), IRON, [path.xyz(s, .02, z+.62), path.xyz(s, .2, z+.84), path.xyz(s, .42, z+.8), path.xyz(s, .42, z+.66)], .014, (*path.u, 0), 3)


def quatrefoil(p, path, s, z):
    """Plain four-lobed moulding."""
    line = [(s+.42*k*cos(t), z+.56*k*sin(t)) for i in range(17) for t in [tau*i/16] for k in [1+.16*cos(4*t)]]
    ribbon(p.near("medallions"), SHADE, path, .02, line, .13)
    ribbon(p.near("medallions"), LIGHT, path, .03, [(s+(a-s)*.97, z+(h-z)*.97) for a, h in line], .06)


def easthouse():
    p, z = kit.Parts(1, "East house walls"), CLAY["under"]
    low, second, third = [arch(*o) for o in ARCHES], [square(*o) for o in SECOND], [square(*o) for o in THIRD]
    door, triple, bay = square(*DOOR), [arch(*o) for o in TRIPLE], CLAY["bay"]
    edge = 5.6
    wall(p, EAST, 0, edge, [*low[:3], door], 11, 0, bay, low=True)
    wall(p, EAST, edge, z+.02, [*second[:3], *third], 13, 0, bay)
    wall(p, EAST, 0, edge, low[3:], 15, bay, low=True)
    wall(p, EAST, edge, TOWER["cornice"], [second[3], square(*BAYDOOR), *triple], 17, bay)
    side, upper = [arch(*o) for o in FLANKLOW], [square(*o) for o in FLANKUP]
    wall(p, FLANK, 0, TOWER["floor"]+.02, [*side, *upper], 19, low=True, reveals=p.mid("reveals"))
    wall(p, FLANK, TOWER["floor"]+.02, TOWER["cornice"], (), 21, 0, TOWER["deep"])
    flat(p.far("walls"), BASE, BACK, 0, (0, 0), (BACK.length, 0), (BACK.length, TOWER["parapet"]), (0, TOWER["parapet"]))
    openings(low, second, third, triple, side, upper)
    gable(p)
    tower(p)
    p.finish()
    terraces()
    clayroof()


def openings(low, second, third, triple, side, upper):
    p = kit.Parts(2, "East house openings")
    for o in low:
        barred(p, EAST, o)
    portal(p, EAST)
    for i, o in enumerate((*second, *third)):
        pane(p, EAST, o, PANES[i % 4 > 1], ajar={1: 1, 6: 1}.get(i))
        if i > 3:
            frame(p.near("surround lines"), LIGHT, EAST, 0, o.s-o.w/2-.2, o.s+o.w/2+.2, o.z, o.spring+.2, .07, .035, False)
    o = square(*BAYDOOR)
    pane(p, EAST, o, PANES[1], 3)
    frame(p.near("surround lines"), LIGHT, EAST, 0, o.s-o.w/2-.2, o.s+o.w/2+.2, o.z, o.spring+.2, .07, .035, False)
    for o in triple:
        # Narrow tower lights: brick voussoirs, small panes, white piers with capitals.
        flat(p.far("windows"), "Glass dark", EAST, -.2, *outline(o))
        r = o.w/2
        # Where two arches meet, each stops half way.
        rim = lambda t: min(r+.24, .533/max(abs(cos(t)), .01))
        for i in range(8):
            t0, t1 = pi*i/8, pi*(i+1)/8
            flat(p.mid("surrounds"), "Old brick 08", EAST, .03, *[(o.s+q*cos(t), o.spring+q*sin(t)) for q, t in ((r, t0), (rim(t0), t0), (rim(t1), t1), (r, t1))])
        for i in range(13):
            t0, t1 = pi*(i+.12)/13, pi*(i+.88)/13
            flat(p.near("voussoirs"), ("Brick dark", "Old brick 07", "Brick")[i*5 % 3], EAST, .04,
                 *[(o.s+q*cos(t), o.spring+q*sin(t)) for q, t in ((r, t0), (rim(t0), t0), (rim(t1), t1), (r, t1))])
        spokes(p, EAST, o, -.18, "Timber old", 3, .1)
        for s0, s1, z0, z1 in ((o.s-r, o.s-r+.05, o.z, o.spring), (o.s+r-.05, o.s+r, o.z, o.spring), (o.s-.04, o.s+.04, o.z, o.spring), (o.s-r, o.s+r, o.spring-.05, o.spring+.05)):
            flat(p.mid("sashes"), "Timber old", EAST, -.17, (s0, z0), (s1, z0), (s1, z1), (s0, z1))
        for i in range(5):
            h = o.z+.04+.35*i
            flat(p.near("sash bars"), "Timber old", EAST, -.164, (o.s-r, h-.025), (o.s+r, h-.025), (o.s+r, h+.025), (o.s-r, h+.025))
            for e in (-1, 1):
                flat(p.near("panes"), "Stone grey", EAST, -.19, *[(o.s+e*(.19+x), h+.05+y) for x, y in ((-.1, 0), (.1, 0), (.1, .25), (-.1, .25))])
    z = triple[0].spring
    for x in (-1.6, -.535, .535, 1.6):
        s = BAYDOOR[0]+x
        block(p.mid("piers"), LIGHT, EAST, s-.11, s+.11, z-.1, z+.03, .1)
        block(p.near("piers"), LIGHT, EAST, s-.085, s+.085, z-.2, z-.1, .06)
        block(p.near("piers"), LIGHT, EAST, s-.06, s+.06, 15.45, z-.2, .03)
    kit.slab(p.mid("sills"), LIGHT, EAST, triple[0].s-.55, triple[2].s+.55, 15.29, 15.44, 0, .14, back=False)
    kit.slab(p.near("sills"), LIGHT, EAST, triple[0].s-.45, triple[2].s+.45, 15.18, 15.29, 0, .08, back=False)
    for o in side:
        barred(p, FLANK, o)
    for i, o in enumerate(upper):
        pane(p, FLANK, o, PANES[1])
        if i:
            kit.slab(p.mid("sills"), LIGHT, FLANK, o.s-o.w/2-.12, o.s+o.w/2+.12, o.z-.12, o.z, 0, .1, back=False)
    for path, row, z in ((EAST, (4.25, 8.5), 12.35), (EAST, (4.25, 8.5, 13.7), 8.15)):
        for s in row:
            sconce(p, path, s, z, 1.2)
    for s in (6.1, 8.8):
        carriage(p, EAST, s, 3.1)
    # Mouldings: plinth, pilaster at the bay, faint plaster courses.
    trim = p.mid("mouldings")
    for path, s0, s1, gap in ((EAST, 0, EAST.length, ((6.12, 8.78),)), (FLANK, 0, FLANK.length, ())):
        ends = [s0, *(x for g in gap for x in g), s1]
        for a, b in zip(ends[::2], ends[1::2]):
            kit.slab(trim, LIGHT, path, a, b, 1.5, 1.6, 0, .05, back=False)
            kit.quad(p.near("mouldings"), SOFT, path, a, b, .5, .95, .03)
    block(trim, LIGHT, EAST, CLAY["bay"]-.02, CLAY["bay"]+.16, 1.6, 5.6, .04)
    block(trim, LIGHT, EAST, CLAY["bay"]-.02, CLAY["bay"]+.16, 6.9, 14.1, .04)
    lines = p.near("courses")
    kit.joints(lines, SHADE, EAST, 1.68, 5.44, .345, None, [*low, Opening(DOOR[0], 2.9, .6, 5.2, 0)], .018, .012, 0, EAST.length, .12)
    kit.joints(lines, SOFT, EAST, 6.95, 14.1, .36, None, [*second, *third, square(*BAYDOOR)], .018, .01, 0, EAST.length, .24)
    kit.joints(lines, SOFT, FLANK, 1.68, 5.44, .345, None, side, .018, .012, 0, FLANK.length, .12)
    kit.joints(lines, SOFT, FLANK, 6.95, 13.6, .36, None, upper, .018, .01, 0, FLANK.length, .2)
    kit.joints(lines, SOFT, EAST, 14.3, 18., .37, None, [Opening(BAYDOOR[0], 3.3, 15.1, 18., 0)], .018, .01, CLAY["end"]+.1, EAST.length, .1)
    p.finish()


def gable(p):
    """Stepped gable over the metal roof, its coping and the parapet of the terrace behind it."""
    end = PARTY.length
    at = lambda d, z, out=0.: PARTY.xyz(end-d, out, z)
    rake = [(0, 15.72), (3.95, 17.82), (3.97, 18.02), (4.4, 18.12), (4.85, 18.2), (5.7, 18.2), (5.72, 17.5), (6.56, 17.45), (6.72, 17.05), (7.08, 16.67), (7.1, 14.81), (end, 14.81)]
    top = lambda s: next(z0+(z1-z0)*(end-s-a)/(b-a) for (a, z0), (b, z1) in zip(rake, rake[1:]) if a-1e-6 <= end-s <= b+1e-6)
    weather.skin(p.near("walls"), PARTY, 10.2, top, *paint(23), cell=1.1, d=.01, at=[end-d for d, _ in rake], seed=23, grit=.004)
    p.far("gable").face(BASE, *[at(d, z) for d, z in ((end, 10.2), (0, 10.2), *rake)])
    # Back of the gable over the clay roof and the terrace, and the eaves end that closes the box.
    line = Line(at(0, 0, -.28)[:2], at(end, 0, -.28)[:2])
    flat(p.far("gable"), SOFT, line, 0, (0, 13.88), (end, 13.88), *rake[::-1])
    p.far("gable").face(BASE, at(0, 14.15), at(-1.8, 14.16), at(-1.8, 14.59), at(0, 15.54), at(0, 14.9))
    for (a, y), (b, z) in zip(rake, rake[1:]):
        f = [at(a, y, .06), at(b, z, .06), at(b, z, -.3), at(a, y, -.3)]
        p.far("coping").face(SOFT, *f[::-1])
        if b-a > .1:
            p.mid("coping").face(LIGHT, at(b, z-.1, .06), at(a, y-.1, .06), at(a, y, .06), at(b, z, .06))
    ledge = [(.3, 14.9), (3.6, 16.62), (3.62, 16.85), (4.3, 17.35)]
    for (a, y), (b, z) in zip(ledge, ledge[1:]):
        p.near("gable lines").face(LIGHT, at(b, z, .05), at(a, y, .05), at(a, y+.08, .05), at(b, z+.08, .05))
        p.near("gable lines").face(SHADE, at(b, z-.04, .02), at(a, y-.04, .02), at(a, y, .02), at(b, z, .02))
    q = kit.Parts(2, "East house gable")
    quatrefoil(q, PARTY, end-5.15, 16.4)
    # Small hooded window and two spouts.
    s = end-6.4
    flat(q.far("windows"), "Glass dark", PARTY, .02, (s-.35, 12.6), (s+.35, 12.6), (s+.35, 13.4), (s-.35, 13.4))
    kit.slab(q.mid("hood"), LIGHT, PARTY, s-.5, s+.5, 13.45, 13.57, 0, .3, back=False)
    for d, z in ((4.2, 15.6), (5.75, 14.1)):
        block(q.near("spouts"), SOFT, PARTY, end-d-.11, end-d+.11, z, z+.12, .28)
    q.finish()


CREST = (-1.75, 19.15), (-1.73, 19.42), (-1.4, 19.45), (-1.05, 19.6), (-.75, 19.79), (-.4, 19.91), (.4, 19.91), (.75, 19.79), (1.05, 19.6), (1.4, 19.45), (1.73, 19.42), (1.75, 19.15)


def tower(p):
    """Square look-out over the east bay: string course, cornice and a parapet with a curved crest on every side."""
    q, deep, base, top = kit.Parts(2, "Tower"), TOWER["deep"], TOWER["cornice"], TOWER["wall"]
    a, b, c, e = EAST.xy(CLAY["bay"]), E, FLANK.xy(deep), EAST.xy(CLAY["bay"], -deep)
    west, north = Line(e, a), Line(c, e)
    flat(p.far("walls"), BASE, west, 0, (0, 13.9), (west.length, 13.9), (west.length, base), (0, base))
    flat(p.far("walls"), BASE, north, 0, (0, 13.9), (north.length, 13.9), (north.length, base), (0, base))
    for path in (Line(a, b), Line(b, c), north, west):
        m = path.length/2
        crest = [(m+x*min(1, m/2.6), z) for x, z in CREST]
        flat(p.far("walls"), BASE, path, 0, (0, base), (path.length, base), (path.length, top), *crest[::-1], (0, top))
        rear = Line(path.xy(path.length, -.22), path.xy(0, -.22))
        n = path.length
        flat(p.far("walls"), SOFT, rear, 0, (0, base+.2), (n, base+.2), (n, top), *[(n-s, z) for s, z in crest], (0, top))
        edge = [(0, top), *crest, (path.length, top)]
        for (s0, z0), (s1, z1) in zip(edge, edge[1:]):
            p.far("coping").face(SOFT, path.xyz(s0, .05, z0), path.xyz(s1, .05, z1), path.xyz(s1, -.24, z1), path.xyz(s0, -.24, z0))
            if s1-s0 > .1:
                p.mid("coping").face(SOFT, path.xyz(s0, .05, z0-.08), path.xyz(s1, .05, z1-.08), path.xyz(s1, .05, z1), path.xyz(s0, .05, z0))
        quatrefoil(q, path, m, 18.95)
        if path is not north:
            line = [(s, z-.17) for s, z in crest]
            ribbon(q.near("crest lines"), SHADE, path, .012, line, .035)
    p.far("roof").face("Paving dark", *[(*x, base+.2) for x in (a, b, c, e)])
    round_ = Chain([e, a, b, c])
    kit.slab(p.far("cornice"), LIGHT, round_, 0, round_.length, base, base+.12, 0, .3, back=False)
    kit.slab(q.near("cornice"), LIGHT, round_, 0, round_.length, base-.1, base, 0, .16, back=False, ends=False)
    kit.slab(q.near("cornice"), SHADE, round_, 0, round_.length, base+.12, base+.15, 0, .33, back=False, ends=False)
    # The string course stops at the brick arches.
    s, m = TRIPLE[0][3], BAYDOOR[0]
    for path, s0, s1 in ((west, 0, west.length), (EAST, CLAY["bay"], m-1.72), (EAST, m+1.72, EAST.length), (FLANK, 0, deep)):
        kit.slab(q.mid("string"), LIGHT, path, s0, s1, s-.1, s+.03, 0, .07, back=False)
    q.finish()


def terraces():
    """Solid balcony over the ground floor, iron balconies on the third, the tiled canopy, the roof terrace."""
    p, top, low = kit.Parts(4, "East house balconies"), 6.81, 5.67
    c = Chain([J, E, FLANK.xy(5.2)])
    k, end = 1.2, c.length
    kit.slab(p.far("parapet"), LIGHT, c, .02, end, low, top, k-.16, k, SOFT, bottom=False)
    kit.slab(p.far("parapet"), LIGHT, c, .02, end, low, low+.16, 0, k-.16, "Paving", back=False)
    lip, fine = p.mid("parapet mouldings"), p.near("parapet mouldings")
    kit.slab(lip, LIGHT, c, 0, end+.02, top-.02, top+.06, k-.22, k+.07)
    kit.slab(fine, LIGHT, c, 0, end, top-.1, top-.025, k-.01, k+.03, back=False)
    kit.slab(lip, LIGHT, c, 0, end+.02, low-.02, low+.1, k-.3, k+.09, back=False)
    kit.slab(fine, SOFT, c, 0, end, low+.1, low+.15, k-.01, k+.045, back=False)
    for s in (.17, 4.2, 8.5, 12.8):
        block(lip, LIGHT, c, s-.17, s+.17, low+.15, top-.02, k+.04, k-.01)
        frame(fine, LIGHT, c, k+.04, s-.12, s+.12, low+.25, top-.2, .03, .015)
    # The paint of the walls, with thin runs and a little rust low down, above the moulding.
    run, big = weather.mottle(31, .13, .9, 2), weather.mottle(33, 3.2, 1., 2)
    wet = lambda s, z: weather.clip((low+.4+.12*big(s, 0)-z)/.22)*weather.clip(.35+.9*run(s, z))
    coat = weather.coats((PLASTER, lambda s, z: .14+.05*big(s, z)), (lambda s, z: .55*wet(s, z), PLASTER, .62), (lambda s, z: .5*wet(s, z)*weather.clip(big(s+9, z)), weather.PINK, .5))
    weather.skin(p.near("parapet paint"), c, low+.15, top-.1, (PLASTER, weather.PINK), coat, cell=lambda s, z: .24 if z < low+.45 else .9, d=k+.006, seed=37, s0=.02, s1=end, grit=.004, grain=2.)
    for i in range(24):
        s = .5+.77*i
        flat(fine, "Soot", c, k+.03, *[(s+.028*cos(tau*j/6), low+.27+.028*sin(tau*j/6)) for j in range(6)])
    corbel = [(0, 5.3), (.35, 5.34), (.95, 5.52), (.95, 5.64), (0, 5.64)]
    for s in (.25, 4.38, 8.86, 12.97, 17.9):
        console(p.mid("brackets"), LIGHT, EAST, s, .3, corbel)
    # Third floor.
    z, h = 9.98, 1.1
    iron = kit.Parts(5, "East house iron")
    for path, s0, s1, d, feet in ((EAST, .1, 12.86, .78, (.39, 3.94, 4.54, 8.22, 8.84, 12.54)), (EAST, 13.36, 17.45, .72, (13.8, 17.)), (FLANK, 1.2, 4., .72, (1.5, 3.7))):
        kit.slab(p.far("slabs"), LIGHT, path, s0, s1, z-.2, z, 0, d, "Paving", back=False)
        kit.slab(p.near("slab edge"), LIGHT, path, s0-.03, s1+.03, z-.08, z+.012, d-.05, d+.04, back=False)
        kit.slab(p.near("slab edge"), SOFT, path, s0-.015, s1+.015, z-.14, z-.08, d-.05, d+.02, back=False)
        for s in feet:
            console(p.mid("brackets"), LIGHT, path, s, .22, [(0, z-.5), (.12, z-.48), (.4, z-.33), (.62, z-.3), (.62, z-.2), (0, z-.2)])
        k = d-.06
        pts = [path.xy(s0+.05, .02), path.xy(s0+.05, k), path.xy(s1-.05, k), path.xy(s1-.05, .02)]
        for a, b in zip(pts, pts[1:]):
            line = Line(a, b)
            n = max(3, round(line.length/.135))
            kit.quad(iron.far("rail"), IRON, line, 0, line.length, z+h-.03, z+h, .02)
            for part, y, r in ((iron.mid("rail"), h, .02), (iron.near("rail"), h-.14, .011), (iron.mid("rail"), .09, .014)):
                bar(part, IRON, line.xyz(0, 0, z+y), line.xyz(line.length, 0, z+y), r)
            for i in range(0, n+1, 18):
                x = line.length*i/n
                flat(iron.far("rail"), IRON, line, 0, (x-.015, z), (x+.015, z), (x+.015, z+h-.03), (x-.015, z+h-.03))
            for i in range(n+1):
                q = line.xy(line.length*i/n)
                bar(iron.mid("bars") if i % 9 == 0 else iron.near("bars"), IRON, (*q, z), (*q, z+h), .009 if i % 9 else .015, line.n if i % 9 else None)
    guard(iron, EAST, .16, z+1.1, 1.1, z)
    for path, s0, s1, y in ((EAST, 13., 17.95, 14.02), (FLANK, 1.1, 4.2, 13.6)):
        canopy(p, iron, path, s0, s1, y)
    iron.finish()
    # Roof terrace behind the ridge, and the flat roof at the back.
    f, wall_ = TOWER["floor"], TOWER["parapet"]
    b, e = CLAY["back"], FLANK.length
    p.far("terrace").face("Paving", *[(*q, f) for q in (EAST.xy(.28, -b), EAST.xy(CLAY["bay"], -b), EAST.xy(CLAY["bay"], -TOWER["deep"]), FLANK.xy(TOWER["deep"]), FLANK.xy(e-.02), PARTY.xy(.02, -.28))])
    ring_ = Chain([FLANK.xy(TOWER["deep"]), FLANK.b, PARTY.a])
    kit.quad(p.far("terrace"), BASE, FLANK, TOWER["deep"], e, f+.02, wall_, .01)
    kit.slab(p.mid("terrace"), SOFT, ring_, 0, ring_.length, wall_, wall_+.08, -.24, .06)
    kit.quad(p.far("terrace"), SOFT, Chain([ring_.xy(s, -.2) for s in ring_.k[::-1]]), 0, ring_.length-.4, f, wall_)
    p.finish()


def canopy(p, iron, path, s0, s1, z):
    """Small clay roof on scrolled iron brackets."""
    d, y = .95, z+.32
    p.far("canopy").face("Brick dark", path.xyz(s0, d, z), path.xyz(s1, d, z), path.xyz(s1, 0, y), path.xyz(s0, 0, y))
    p.mid("canopy").face("Bark 2", path.xyz(s0, 0, y-.08), path.xyz(s1, 0, y-.08), path.xyz(s1, d, z-.08), path.xyz(s0, d, z-.08))
    kit.quad(p.mid("canopy"), "Bark 2", path, s0, s1, z-.08, z, d)
    clay(p.near("canopy tiles"), lambda u, v, h: path.xyz(s0+u, d-v, z+.32*v/d+h), [(0, 0), (s1-s0, 0), (s1-s0, d), (0, d)], 5, .3)
    for i in range(3):
        side = Line(path.xy(s0+.55+(s1-s0-1.1)*i/2, 0), path.xy(s0+.55+(s1-s0-1.1)*i/2, 1))
        bar(iron.mid("canopy brackets"), IRON, side.xyz(0, 0, z-.32), side.xyz(d-.1, 0, z-.1), .016)
        bar(iron.near("canopy brackets"), IRON, side.xyz(.02, 0, z-.32), side.xyz(.02, 0, y-.1), .016)
        for x, h in ((.24, .2), (.55, .13)):
            ribbon(iron.near("canopy brackets"), IRON, side, 0, [(x+h*.7*cos(t)*(1-t/9), z-.06+h*.5*sin(t)*(1-t/9)) for t in [.9*i for i in range(7)]], .018)


def clay(part, at, poly, seed, pitch=.29, course=.5, skip=None):
    """Clay barrel tiles on a slope: at(u along the eave, v up the slope, h proud). Each tile stands out over the one below."""
    rng = random.Random(seed)
    lo, hi = min(u for u, _ in poly), max(u for u, _ in poly)
    n = round((hi-lo)/pitch)
    w = (hi-lo)/n
    for i in range(n):
        u = lo+w*(i+.5)
        t = sorted(a[1]+(b[1]-a[1])*(u-a[0])/(b[0]-a[0]) for a, b in zip(poly, poly[1:]+poly[:1]) if (a[0] <= u) != (b[0] <= u))
        if len(t) < 2 or t[-1]-t[0] < .1:
            continue
        v, first = t[0]-.05, True
        while v < t[-1]-.05:
            e = min(v+course, t[-1])
            if not (skip and skip(u, (v+e)/2)):
                tone, q = rng.choice(TILE), w*.47
                foot, head = [at(u+x, v, h) for x, h in ((-q, .02), (0, .11), (q, .02))], [at(u+x, e, h) for x, h in ((-q, .008), (0, .055), (q, .008))]
                part.face(tone, foot[0], foot[1], head[1], head[0])
                part.face(tone, foot[1], foot[2], head[2], head[1])
                part.face("Old brick 13" if first else "Old brick 12", foot[0], foot[2], foot[1])
            v, first = e, False


def clayroof():
    """Clay tile roof with three gabled dormers over a deep white eaves box."""
    p, c = kit.Parts(3, "East house roof"), CLAY
    z, out, k, ridge, end, bay, rear = c["z"], c["out"], c["rise"], c["ridge"], c["end"], c["bay"], c["back"]
    at = lambda s, d, y: EAST.xyz(s, -d, y)
    top = z+k*(out+ridge)
    p.far("slopes").face("Brick joint", at(.05, -out, z), at(end, -out, z), at(end, 0, z+k*out), at(bay, 0, z+k*out), at(bay, ridge, top), at(.05, ridge, top))
    p.far("slopes").face("Brick dark", at(.05, ridge, top), at(bay, ridge, top), at(bay, rear, top-k*(rear-ridge)), at(.05, rear, top-k*(rear-ridge)))
    slope = hypot(1, k)
    hidden = lambda u, v: any(abs(u-s) < .8 and v/slope > out-.15 and z+k*v/slope < 16.4+.95-.68*abs(u-s) for s in DORMERS)
    clay(p.near("tiles"), lambda u, v, h: at(u, v/slope-out, z+k*v/slope+h), [(.05, 0), (end, 0), (end, out*slope), (bay, out*slope), (bay, (out+ridge)*slope), (.05, (out+ridge)*slope)], 3, course=.55, skip=hidden)
    clay(p.near("rear tiles"), lambda u, v, h: at(bay-u, rear-v/slope, top-k*(rear-ridge)+k*v/slope+h), [(0, 0), (bay-.05, 0), (bay-.05, (rear-ridge)*slope), (0, (rear-ridge)*slope)], 4, .45, 1.2)
    bar(p.mid("ridge"), "Old brick 08", at(.05, ridge, top+.02), at(bay, ridge, top+.02), .12)
    # Eaves box with a cove along the wall and small lights in its underside. It passes the end of the bay.
    under = c["under"]
    kit.quad(p.far("eaves"), LIGHT, EAST, 0, end, under, z, out)
    p.far("eaves").face(SOFT, at(0, 0, under), at(end, 0, under), at(end, -out, under), at(0, -out, under))
    p.far("eaves").face(LIGHT, at(end, -out, under), at(end, 0, under), at(end, 0, z+k*out), at(end, -out, z))
    kit.quad(p.mid("eaves"), SOFT, EAST, 0, end+.02, z-.05, z+.005, out+.025)
    for h, d in ((.12, .05), (.06, .12)):
        kit.slab(p.near("cove"), LIGHT, EAST, 0, bay, under-h, under-h+.06, 0, d, back=False)
    for s in (2.6, 6.4, 10.3):
        p.near("eaves lights").face("Soot", at(s-.2, -.8, under-.004), at(s+.2, -.8, under-.004), at(s+.2, -.92, under-.004), at(s-.2, -.92, under-.004))
    p.far("slopes").face(SOFT, at(bay, TOWER["deep"], 13.9), at(bay, rear, 13.9), at(bay, rear, top-k*(rear-ridge)), at(bay, TOWER["deep"], top-k*(TOWER["deep"]-ridge)))
    flat(p.far("slopes"), BASE, Line(at(bay, rear, 0)[:2], at(.28, rear, 0)[:2]), 0, (0, 13.9), (bay-.28, 13.9), (bay-.28, top-k*(rear-ridge)), (0, top-k*(rear-ridge)))
    for i, s in enumerate(DORMERS):
        dormer(p, at, s, i)
    p.finish()


def dormer(p, at, s, i):
    """Gabled dormer: four lights under a dark triangle, white bargeboards, tiles and a knob on the ridge."""
    c = CLAY
    foot, eave, peak, half, front, w = 15.5, 16.42, 17.37, 1.4, .65, .96
    fall = (peak-eave)/half
    level = lambda z: (z-c["z"])/c["rise"]-c["out"]       # depth where the main slope reaches a height
    skin = lambda x: peak-fall*abs(x)
    side = skin(w)-.1
    p.far("dormers").face(BASE, *[at(s+x, 0, z) for x, z in ((-w, foot), (w, foot), (w, side), (0, peak-.1), (-w, side))])
    p.far("dormers").face("Glass dark", *[at(s+x, -.012, z) for x, z in ((-.84, 15.64), (.84, 15.64), (.84, skin(.84)-.16), (0, peak-.24), (-.84, skin(.84)-.16))])
    for e in (-1, 1):
        f = [at(s+e*w, 0, foot), at(s+e*w, level(side), side), at(s+e*w, 0, side)]
        p.far("dormers").face(SOFT, *f[::e])
        roof = [at(s, -front, peak), at(s+e*half, -front, eave), at(s+e*half, level(eave), eave), at(s, level(peak), peak)]
        p.far("dormer roofs").face("Brick dark", *roof[::e])
        lid = [at(s, -front, peak-.05), at(s+e*half, -front, eave-.05), at(s+e*half, level(eave), eave-.05), at(s, level(peak), peak-.05)]
        p.mid("dormer soffits").face("Bark 5", *lid[::-e])
        board = [at(s, -front-.02, peak-.2), at(s+e*half, -front-.02, eave-.2), at(s+e*half, -front-.02, eave), at(s, -front-.02, peak)]
        p.far("bargeboards").face(LIGHT, *board[::e])
        for x in (s+e*(w-.02),):
            a, b = sorted((x, x+e*.1))
            block(p.mid("dormer posts"), LIGHT, EAST, a, b, foot, skin(w)-.06, .05)
        run, slope = front+level(peak), hypot(1, fall)
        long = half*slope
        put = (lambda u, v, h: at(s+half-v/slope, u-front, eave+fall*v/slope+h)) if e > 0 else (lambda u, v, h: at(s-half+v/slope, run-front-u, eave+fall*v/slope+h))
        poly = [(0, 0), (front+level(eave), 0), (run, long), (0, long)] if e > 0 else [(run-front-level(eave), 0), (run, 0), (run, long), (0, long)]
        clay(p.near("dormer tiles"), put, poly, 20+i, .33, .7)
    part = p.mid("dormer sashes")
    for x in (-.8, -.4, 0, .4, .8):
        flat(part, "Door", EAST, .035, (s+x-.04, 15.64), (s+x+.04, 15.64), (s+x+.04, 16.42), (s+x-.04, 16.42))
    flat(part, "Door", EAST, .038, (s-.84, 16.38), (s+.84, 16.38), (s+.84, 16.46), (s-.84, 16.46))
    bar(p.mid("dormer ridges"), "Brick dark", at(s, -front-.05, peak+.03), at(s, level(peak), peak+.03), .09)
    kit.lathe(p.mid("dormer ridges"), "Clay 0", at(s, -front, 0)[:2], peak, [(.1, 0), (.12, .1), (.07, .2), (0, .3)], 6)


# The sides that no photo shows.
def opening(p, path, s, z, w, h, leaf=None):
    """Small framed window with a sill, or a plank door when it has a `leaf` tone. It stands on the wall."""
    a, b, part = s-w/2, s+w/2, p.near("back frames")
    flat(p.mid("back openings"), leaf or "Glass dark", path, .03, (a, z), (b, z), (b, z+h), (a, z+h))
    rim(part, WOOD if leaf else SHADE, path, .036, a, b, z, z+h, .08)
    if leaf:
        for i in range(1, 4):
            x = a+w*i/4
            flat(part, WOOD, path, .036, (x-.012, z+.08), (x+.012, z+.08), (x+.012, z+h-.08), (x-.012, z+h-.08))
        return
    flat(part, SHADE, path, .04, (s-.03, z+.07), (s+.03, z+.07), (s+.03, z+h-.07), (s-.03, z+h-.07))
    flat(part, SHADE, path, .044, (a+.07, z+.66*h), (b-.07, z+.66*h), (b-.07, z+.66*h+.05), (a+.07, z+.66*h+.05))
    kit.slab(part, SOFT, path, a-.1, b+.1, z-.1, z, 0, .13, back=False)


def backs():
    """Rear walls: quiet plaster, a few small windows, a door and two rain pipes. All of it is a guess."""
    p = kit.Parts(1, "House backs")
    shared, tall, ((_, foot), (peak, high), (far, side)) = 6.8, TOWER["parapet"], HIP
    hip = lambda s: foot+(high-foot)*s/peak if s < peak else high+(side-high)*(s-peak)/(far-peak)
    # The next house hides the foot of the west wall from `shared` on.
    for path, z0, z1, a, b, at, seed in ((REAR, 0, hip, 0, shared, (), 25), (REAR, 8.7, hip, shared, REAR.length, (peak,), 26), (BACK, 0, tall, 0, BACK.length, (), 28)):
        weather.skin(p.near("walls"), path, z0, z1, *paint(seed, .1), cell=lambda s, z: 1. if z < 1 else 2.4, d=.012, s0=a, s1=b, at=at, seed=seed, grit=.004)
    for path, b in ((REAR, shared), (BACK, BACK.length)):
        kit.quad(p.near("plinth"), SHADE, path, 0, b, 0, .7, .024)
    for path, row in ((REAR, ((1.5, 2.2, .9, 1.2), (1.5, 7.5, .9, 1.4), (4.9, 7.5, .9, 1.4), (9.3, 9.5, .8, 1.), (13.4, 9.5, .8, 1.))),
                      (BACK, ((3., 2.3, .9, 1.2), (12.6, 2.3, .9, 1.2), (3., 7., 1., 1.5), (7.6, 7., 1., 1.5), (12.6, 7., 1., 1.5), (3., 10.7, 1., 1.4), (9.8, 10.7, 1., 1.4), (15.4, 10.7, .6, .8)))):
        for q in row:
            opening(p, path, *q)
    opening(p, REAR, 4.6, .12, 1., 2.2, "Trim grey")
    opening(p, BACK, 7.6, .12, 1.1, 2.3, "Door")
    for path, s, top in ((REAR, .3, 10.7), (BACK, 16.6, 13.7)):
        kit.rod(p.mid("rain pipes"), SOFT, path.xyz(s, .09, .1), path.xyz(s, .09, top), .055, 5)
        for i in range(5):
            block(p.near("back frames"), SHADE, path, s-.09, s+.09, .8+(top-1.4)*i/4, .86+(top-1.4)*i/4, .16)
    p.finish()


def neighbour():
    """Next house up the lane: an ochre front with two arched doors and one balcony. One photo shows its near end, the rest is a guess."""
    p, f, h = kit.Parts(1, "House up the lane"), Line((-25.25, 130.25), (-23.5, 122.05)), 8.9
    shell, tone, pale, deep = [f.b, (-12.1, 124.42), (-12.69, 127.2), (-8., 128.19), (-9.17, 133.66), f.a], OCHRE.names[2], OCHRE.names[0], OCHRE.names[4]
    kit.quad(p.far("walls"), tone, Chain([*shell, f.b]), 0, Chain([*shell, f.b]).length, 0, h)
    p.far("roof").face("Paving dark", *[(*q, h) for q in shell])
    weather.skin(p.near("walls"), f, .4, h, *paint(27, .45, OCHRE), cell=.85, d=.01, seed=27, grit=.004)
    long, trim, fine = f.length, p.mid("trim"), p.near("trim lines")
    for s in (2.2, 6.1):
        o, r = arch(s, 1.3, .5, 3.45), .65
        flat(p.far("doors"), "Green iron", f, .03, *outline(o))
        ring(trim, pale, f, s, o.spring, r-.01, r+.15, 0, .09, "fo", 8)
        for e in (-1, 1):
            a, b = sorted((s+e*(r-.01), s+e*(r+.15)))
            jamb(trim, pale, f, a, b, .45, o.spring, .09)
        for i in range(2):
            for z0, z1 in ((.6, 1.35), (1.45, 2.6), (2.7, 3.4)):
                rim(p.near("door panels"), "Bronze", f, .036, s-.6+.62*i, s-.02+.62*i, z0, z1, .06)
        flat(p.near("door panels"), "Iron", f, .04, (s-.012, .5), (s+.012, .5), (s+.012, 4.), (s-.012, 4.))
        flat(p.near("door panels"), "Iron", f, .042, (s-r, 3.42), (s+r, 3.42), (s+r, 3.5), (s-r, 3.5))
        # Tall doors behind the rail.
        a, b, lo, hi = s-.6, s+.6, 5., 7.7
        flat(p.far("doors"), "Green iron", f, .03, (a, lo), (b, lo), (b, hi), (a, hi))
        frame(trim, pale, f, 0, a-.13, b+.13, lo, hi+.13, .13, .08, False)
        for i in range(2):
            flat(p.near("door panels"), "Glass dark", f, .036, *[(s-.52+.58*i+x, z) for x, z in ((0, 5.9), (.46, 5.9), (.46, 7.55), (0, 7.55))])
            rim(p.near("door panels"), "Bronze", f, .036, s-.55+.58*i, s-.03+.58*i, 5.1, 5.8, .06)
    kit.slab(trim, pale, f, .12, long-.12, 4.76, 4.95, 0, .86, "Paving", back=False)
    console(trim, tone, f, long/2, long-.5, [(0, 4.2), (.2, 4.28), (.5, 4.55), (.74, 4.76), (0, 4.76)])
    for z0, z1, d, part in ((8.3, 8.42, .14, fine), (8.42, 8.62, .28, trim), (8.62, 8.7, .2, fine)):
        kit.slab(part, pale, f, 0, long, z0, z1, 0, d, back=False)
    for a, b in ((0, 1.4), (3., 5.3), (6.9, long)):
        kit.quad(fine, deep, f, a, b, .4, 1., .03)
    k, z = .8, 4.95
    pts = [f.xy(.18, .02), f.xy(.18, k), f.xy(long-.18, k), f.xy(long-.18, .02)]
    for a, b in zip(pts, pts[1:]):
        line = Line(a, b)
        for y, r in ((1.15, .02), (.1, .013)):
            bar(p.mid("rail"), IRON, line.xyz(0, 0, z+y), line.xyz(line.length, 0, z+y), r)
        n = round(line.length/.15)
        for i in range(n+1):
            bar(p.near("rail"), IRON, line.xyz(line.length*i/n, 0, z), line.xyz(line.length*i/n, 0, z+1.15), .009, line.n)
        for i in range(3, n-2, 7):
            x = line.length*(i+.5)/n
            for e in (-1, 1):
                for v in (-1, 1):
                    ribbon(p.near("rail"), IRON, line, .012, [(x+e*a, z+.62+v*b) for a, b in ((0, .02), (.05, .16), (.15, .2), (.2, .11), (.12, .07))], .014)
    sconce(p, f, 4.15, 2.9, 1.4)
    p.finish()


# Ground. The embassy scene lays the bed of both streets and a plain footpath. This is their finish.
# Per street the direction of its courses in degrees and its outline between the kerbs, the plaza and the houses.
ROADS = ((100.5, ((-23.8, 89.51), (-22.25, 87.24), (-15.07, 88.57), (-17.65, 102.5), (-19.95, 109.7), (-20.9, 109.7), (-23.3, 122.1), (-25.25, 130.2), (-25.95, 133.2), (-30.67, 132.82),
                  (-30.2, 131.6), (-29.07, 131.94), (-25.97, 116.25), (-22.47, 98.27), (-21.91, 95.03), (-22.08, 92.59), (-22.87, 90.49))),
         (11.9, ((-17.65, 102.5), (8.44, 107.98), (10.6, 107.25), (16.45, 108.05), (16.07, 110.78), (22.22, 111.92), (21.81, 114.18), (16.16, 137.71), (11.01, 136.48), (12.4, 130.2),
                 (15.35, 116.5), (14.7, 116.3), (-3.1, 112.35), (-19.95, 109.7))))


def street(p):
    """Small brick over the lane and the north street, with all joints near the houses and fewer further off."""
    rng, spots = random.Random(77), ((-21.5, 106.), (-14., 108.5), (-7., 110.), (0., 111.5), (7., 113.), (14.5, 115.), (-23.5, 113.), (-25., 120.), (16., 121.))
    for angle, line in ROADS:
        p.far("bed").face("Old brick 06", *[(*q, ROAD["z"]+.006) for q in line])
        bricks(p.mid("bed"), p.near("bricks"), line, angle, rng, lambda x, y: min(hypot(x-u, y-v) for u, v in spots))


def footpath(p):
    """Kerb with round corners, and slabs up to the walls of both houses."""
    base = Chain([(-23.45, 122.1), *HOUSES])
    line = [base.xy(k, 1.06) for k in base.k]
    curb = Chain([line[0], *rounded(*line[:3]), line[2], *rounded(*line[2:]), line[4]])
    pavement(p, curb, [*(curb.xy(s, -.19) for s in curb.k), NE, E, J, W, NW], 11.9, 61)


def ground():
    p = kit.Parts(4, "House street")
    street(p)
    footpath(p)
    p.finish()


# Plants and lamps.
# Habit of a pot plant: stems, their lean from the pot in radians (inner, outer), sag, leaves on a stem, leaf length and width,
# leaf families, bloom and its heads on a stem.
HABIT = dict(
    bush=(9, (1.4, .5), .3, 5, .16, .09, ("Hedge leaf", "Vine leaf"), None, 0),
    fern=(11, (1.45, .7), 1.1, 7, .13, .036, ("Vine leaf", "Hedge leaf"), None, 0),
    thicket=(24, (1.4, .1), .75, 8, .2, .085, ("Hedge leaf", "Vine leaf"), None, 0),
    croton=(9, (1.45, .8), .2, 7, .16, .075, ("Golden leaf", "Vine leaf", "Hedge leaf"), None, 0),
    red=(6, (1.4, .6), .35, 5, .12, .065, ("Vine leaf", "Hedge leaf"), "Flame", 1),
    pink=(7, (1.3, .2), .9, 6, .1, .06, ("Vine leaf", "Hedge leaf"), "Magenta", 2),
    gold=(7, (1.35, .55), .5, 6, .105, .06, ("Vine leaf", "Hedge leaf"), "Orange", 1),
    white=(6, (1.4, .6), .4, 5, .12, .065, ("Hedge leaf", "Vine leaf"), "Snow", 1),
    cone=(12, (1.5, 1.15), .05, 13, .13, .08, ("Hedge leaf",), None, 0))


def stems(p, q, z, kind, h, r, seed, dense=1.):
    """Loose plant from thin leafy stems that leave the pot at q and end within the height h and the radius r."""
    count, (inner, outer), sag, leaves, long, wide, families, bloom, heads = HABIT[kind]
    rng, c, count = random.Random(seed), flora.Crop(p.mid("plants"), p.mid("plants"), p.near("plants")), round(HABIT[kind][0]*dense)
    turn = rng.uniform(0, tau)
    for i in range(count):
        f = (i+.5)/count
        a, e = turn+2.39996*i+rng.uniform(-.3, .3), inner+(outer-inner)*f**1.3
        length = min(h/sin(e)/(1-.45*sag*min(1, r/h)), r/max(.05, cos(e)))*rng.uniform(.75, 1.05)
        d = cos(a)*cos(e), sin(a)*cos(e), sin(e)
        line = [(q[0]+d[0]*length*g, q[1]+d[1]*length*g, max(z-.25, z+d[2]*length*g-sag*length*.55*g*g)) for g in (0, .4, .72, 1.)]
        family = families[0 if rng.random() < .6 else rng.randrange(len(families))]
        light = lambda o: .12+.46*min(1, max(0, (o[2]-z)/h))+.12*sin(5*a)
        for a0, b0 in ((line[0], line[2]), (line[2], line[3])):
            flora.twig(c, 2, "Bark 2", a0, b0, .014)
        flora.bough(c, 2, family, light, line, leaves, 1.3*long, 1.35*wide, rng, .3, 1., .35, tilt=.6)
        flora.bough(c, 1, family, light, line, 1+i % 2, long*1.8, wide*1.9, rng, .35, .9, .25, tilt=.6)
        for k in range(heads):
            o = flora.mix(line[2], line[3], 1-.7*k)
            flora.head(c, o, rng, bloom, 3, .06, .055)
            flora.flower(c, 1, bloom, (o[0], o[1], o[2]+.02), (rng.uniform(-.5, .5), rng.uniform(-.5, .5), 1), .075, rng)
    c.plant()


def feathers(p, name, hub, long, rows, seed, count, wide=.042, family="Palm leaf", far=0, low=1.25):
    """Crown of feather leaves. Inner ones stand up and arch over, outer ones hang. `rows` are the leaflets on each side
    of a leaf at the near level, `low` the angle between the first leaf and the last. The first `far` leaves keep a thin
    rib at the far level."""
    rng, c, add, unit = random.Random(seed), flora.Crop(p.far(name) if far else None, p.mid(name), p.near(name)), flora.add, flora.unit
    turn = rng.uniform(0, tau)
    for i in range(count):
        f = (i+.4)/count
        a, up, bend = turn+2.39996*i+rng.uniform(-.2, .2), 1.45-low*f**1.2+rng.uniform(-.08, .08), 1.25+.55*f+rng.uniform(-.15, .15)
        d, s, size = (cos(a), sin(a)), (-sin(a), cos(a), 0.), long*rng.uniform(.85, 1.05)*(.78+.22*sin(pi*min(1, f+.25)))
        rib = [hub]
        for k in range(7):
            e = up-bend*((k+.5)/7)**1.25
            rib.append(add(rib[-1], (d[0]*cos(e), d[1]*cos(e), sin(e)), size/7))
        at = lambda g: flora.mix(rib[min(6, int(g*7))], rib[min(6, int(g*7))+1], g*7-min(6, int(g*7)))
        tone = .47-.32*f+rng.uniform(-.06, .06)
        dry = "Golden leaf" if f > .9 else family
        for (k0, k1), w in (((0, 3), .028), ((3, 7), .016)):
            flora.twig(c, 1, flora.tone("Vine leaf", .35), add(rib[k0], s, w*.3), rib[k1], w)
        if i % max(1, count//max(1, far)) == 0 and far:
            for k0, k1, w in ((0, 3, .07), (3, 6, .05)):
                c.face(0, flora.tone(family, tone-.1), add(rib[k0], s, -w), add(rib[k0], s, w), rib[k1])
        for level, n, w in ((1, max(3, rows//4), 2.2*wide), (2, rows, wide)):
            for k in range(n):
                g = .16+.83*(k+.5)/n
                o, ahead = at(g), unit(add(at(min(1, g+.06)), at(g-.06), -1))
                size_ = long*.19*sin(pi*(.16+.76*g))**.7
                for side in (-1, 1):
                    out = unit(add(add(ahead, s, side*rng.uniform(.8, 1.2)), (0, 0, 1), rng.uniform(0, .4)))
                    tip = add(add(o, out, size_*rng.uniform(.85, 1.12)), (0, 0, -1), size_*rng.uniform(.3, .75))
                    x, y = add(o, ahead, -w/2), add(o, ahead, w/2)
                    c.face(level, flora.tone(dry, tone+.07*side+rng.uniform(-.14, .14)), *((x, y, tip) if side > 0 else (y, x, tip)))
    c.plant()


def plant(p, q, z, kind, h, r, pot="Terracotta", seed=1, dense=1.):
    """Pot with a palm, a stemmed dracaena or a loose bush. h is the full height, r the radius of the leaves."""
    w = min(.24, .1+.11*h)
    tall, part = w*1.35, p.mid("pots")
    kit.lathe(part, pot, q, z, [(w*.7, 0), (w*1.05, tall)], 5, .3*seed, False)
    p.near("pots").face("Bark 1", *[(x, y, z+tall*.9) for x, y in kit.disc(q, w, 5, .3*seed)])
    top = z+tall*.9
    if kind == "palm":
        feathers(p, "plants", (*q, top+.12*h), r*1.35, 8, seed, 8, .04)
    elif kind == "cane":
        # Dracaena: bare canes with rosettes of sword leaves.
        rng, c = random.Random(seed), flora.Crop(None, p.mid("plants"), p.near("plants"))
        for x, y, g in ((.02, 0, 1.), (-.09, .05, .72), (.08, .09, .55)):
            o = q[0]+x, q[1]+y, z+g*(h-r*.55)
            flora.twig(c, 1, "Bark 5", (q[0]+x*.5, q[1]+y*.5, top), o, .035)
            for i in range(22):
                a, e = 2.39996*i, 1.35-1.7*i/22+rng.uniform(-.1, .1)
                d = cos(a)*cos(e), sin(a)*cos(e), sin(e)
                flora.leaf(c, 1 if i % 4 == 0 else 2, "Vine leaf", .75-.5*i/22+rng.uniform(-.1, .1), o, d, flora.unit((-cos(a)*sin(e), -sin(a)*sin(e), cos(e)+.01)), r*g**.5*rng.uniform(.8, 1.05), .045, .25)
        c.plant()
    else:
        if h > 3*r and kind != "cone":
            kit.rod(p.near("stems"), "Bark 3", (*q, top), (*q, z+h-1.6*r), .018, 3, caps=False)
            top, h = z+h-1.8*r, 1.8*r+tall
        stems(p, q, top, kind, z+h-top if h <= 3*r else h-tall, r, seed, dense)


def greens(p, path, s0, s1, d, z, seed):
    """Uneven dark band behind the pots of a balcony. It is all that shows of the plants from far away."""
    rng, n = random.Random(seed), 7
    top = [(s0+(s1-s0)*(i+rng.uniform(.2, .8))/n, z+rng.uniform(.42, .6) if i % 2 else z+rng.uniform(.15, .3)) for i in range(n)]
    p.far("plants").face("Hedge leaf 0", *[path.xyz(s, d, h) for s, h in ((s0, z), (s1, z), *top[::-1])])


def garden():
    p, z, d = kit.Parts(6, "Balcony plants"), DECK["z"]+.012, .8
    clay, dark, pale, mint = "Terracotta", "Timber black", "Stone grey", "Mint"
    # Plants stand close together towards the west corner and thin out to the east.
    row = [(-.55, "croton", 1.05, .4, pale), (.02, "bush", .8, .34, pale), (.5, "gold", 1.55, .5, "Bark light"), (1.05, "gold", 1.45, .44, dark), (1.5, "fern", 1., .3, dark), (1.98, "croton", 1.05, .3, mint),
           (2.38, "fern", 1.15, .4, dark), (2.72, "white", .62, .24, clay), (3.02, "white", .66, .24, clay), (3.36, "red", .7, .24, clay), (3.72, "red", .85, .28, clay), (4.15, "palm", 1.2, .5, clay),
           (5.7, "red", .55, .22, clay), (6.15, "bush", .95, .28, clay), (6.6, "fern", .6, .26, dark), (8.15, "bush", .8, .26, clay), (9.1, "cane", 2.05, .55, dark), (9.62, "fern", .8, .32, dark),
           (12.2, "red", .5, .2, clay), (12.6, "bush", .55, .22, clay), (13.7, "white", .6, .22, pale), (16.25, "red", .75, .28, clay), (16.7, "bush", .95, .32, clay), (17.15, "fern", .7, .28, dark)]
    side = [(11.4, "bush", 1.2, .36, dark), (10.75, "pink", .95, .5, clay), (9.95, "bush", 1.6, .36, dark), (9.2, "pink", .9, .5, dark), (8.5, "croton", 1., .34, clay), (7.7, "palm", 1.9, .75, dark), (6.9, "red", .8, .32, clay),
            (6.1, "pink", .95, .5, clay), (5.1, "fern", 1., .4, dark), (4.1, "palm", 1.8, .7, clay), (3.1, "bush", .9, .34, pale), (2., "pink", .85, .45, clay), (.9, "fern", 1., .4, dark)]
    for i, (path, (s, kind, h, r, pot)) in enumerate([(WEST, x) for x in row]+[(SIDE, x) for x in side]):
        plant(p, path.xy(s, d-.06*(i % 3)), z, kind, h, r, pot, 100+i, 1.7 if path is WEST and s < 4 else 1. if path is WEST else 1.2)
    greens(p, WEST, -.8, 4.4, .55, z, 1)
    greens(p, SIDE, .6, 11.4, .5, z, 2)
    # Third floor of the east house: the plants at the west end hang over the edge.
    z = 9.99
    greens(p, EAST, .15, 5.2, .3, z, 3)
    greens(p, EAST, 6., 12.6, .3, z, 4)
    for i, (s, kind, h, r, pot, dense) in enumerate([(.25, "thicket", 1.6, .62, "Aqua metal", 1.), (.75, "thicket", 1.5, .6, dark, .9), (1.35, "bush", 1.35, .5, dark, 1.4), (2.1, "pink", 1.35, .5, dark, 1.2), (2.75, "gold", 1.25, .45, dark, 1.),
                                              (3.4, "pink", 1.45, .6, dark, 1.2), (4.15, "bush", 1.1, .4, dark, 1.), (4.95, "white", 1.25, .4, clay, 1.), (6.3, "bush", 1.2, .4, dark, 1.), (7.1, "red", 1., .35, clay, 1.),
                                              (7.9, "bush", .95, .34, dark, 1.), (8.6, "white", 1.15, .4, dark, 1.), (9.35, "bush", 1.3, .4, dark, 1.2), (11.1, "bush", .85, .32, clay, 1.), (11.7, "white", 1.1, .38, clay, 1.), (12.35, "bush", .95, .34, dark, 1.)]):
        plant(p, EAST.xy(s, .52), z, kind, h, r, pot, 200+i, 1.3*dense)
    # Thin tree at the joint of the houses, behind the solid parapet: bare stems that carry small sprays.
    rng, c = random.Random(41), flora.Crop(None, p.mid("terrace plants"), p.near("terrace plants"))
    at = lambda s, d, z: EAST.xyz(s, d, z)
    for foot, tip, sag in (((.72, .6, 5.85), (-.35, .75, 7.7), .1), ((.75, .6, 5.85), (.2, .45, 8.75), .1), ((.8, .6, 5.85), (1., .6, 8.95), .05), ((.85, .6, 5.85), (1.65, .5, 8.1), .15), ((.8, .6, 5.85), (1.9, .75, 7.2), .3)):
        line = [at(*(a+(b-a)*g for a, b in zip(foot, tip))) for g in (0, .35, .7, 1.)]
        line = [(x, y, h+sag*sin(pi*g)) for (x, y, h), g in zip(line, (0, .35, .7, 1.))]
        flora.limb(c, 1, "Bark", line, .022, .008, 3, rng, .5)
        for i in range(11):
            g = .34+.66*i/10
            k = min(2, int(g*3))
            o = flora.mix(line[k], line[k+1], g*3-k)
            a, e = rng.uniform(0, tau), rng.uniform(-.1, .9)
            long = rng.uniform(.28, .5)*(1.15-.4*g)
            shoot = [o, (o[0]+cos(a)*long*.5, o[1]+sin(a)*long*.5, o[2]+long*.5*sin(e)), (o[0]+cos(a)*long, o[1]+sin(a)*long, o[2]+long*sin(e)-.06)]
            flora.bough(c, 2, "Vine leaf", lambda q: .25+.2*(q[2]-6)/3, shoot, 7, .19, .11, rng, .3, 1., .4, tilt=.7)
            flora.bough(c, 1, "Vine leaf", lambda q: .25+.2*(q[2]-6)/3, shoot, 2, .27, .15, rng, .3, .9, .3, tilt=.7)
    c.plant()
    plant(p, EAST.xy(10.75, .55), 5.85, "cone", 1.95, .34, dark, 42)
    for i, (s, deep, h) in enumerate(((.8, 9.4, 2.6), (1.5, 8.5, 2.3), (3.4, 9.8, 1.8))):
        plant(p, EAST.xy(s, -deep), TOWER["floor"], "palm", h, 1., clay, 50+i)
    # Window boxes on the low iron rails.
    for path, o, kind in ((WEST, LOWER[0], "pink"), (WEST, LOWER[3], "bush"), (SIDE, LANE[1], "pink"), (WEST, LOWER[1], "white")):
        block(p.mid("boxes"), "Timber black", path, o[0]-.5, o[0]+.5, o[2]+.34, o[2]+.5, .22, .06)
        for j in range(3):
            stems(p, path.xy(o[0]-.34+.34*j, .15), o[2]+.46, kind, .36, .32, 60+j+round(9*o[0]), .75)
    # Two date palms beside the moulded door. Their crowns reach the solid balcony.
    for s, out, hub, seed in ((4.3, .6, 3.5, 3), (10.6, .75, 3.45, 8)):
        q = EAST.xy(s, out)
        kit.lathe(p.mid("palms"), "Bark 2", q, FOOT, [(.15, 0), (.1, .3), (.095, hub-FOOT-.75), (.17, hub-FOOT-.3), (.12, hub-FOOT+.02)], 7, 0, False)
        feathers(p, "palms", (*q, hub), 3.1, 31, seed, 18, .05, far=9, low=1.)
    plant(p, WEST.xy(.95, .55), FOOT, "palm", 1.35, .8, clay, 71)
    p.finish()


def lamppost(p, q, z, h=3.75):
    """Iron post with a square foot and one six-sided lantern."""
    kit.lathe(p.mid("posts"), IRON, q, z, [(.15, 0), (.13, .25), (.085, .34), (.075, .95), (.045, 1.02), (.035, h-.75)], 8, 0, False)
    kit.lathe(p.near("post rings"), IRON, q, z, [(.19, 0), (.19, .07), (.15, .1)], 8, 0, False)
    for y in (.96, 2.1, h-.92):
        kit.lathe(p.near("post rings"), IRON, q, z+y, [(.04, 0), (.075, .03), (.04, .07)], 8, 0, False)
    kit.lantern(p.mid("lanterns"), p.near("lanterns"), q, z+h-.78, 1.05)


def lamps():
    p = kit.Parts(7, "House lamps")
    for path, s, d in ((WEST, 13., .75), (WEST, -.35, .95)):
        lamppost(p, path.xy(s, d), FOOT)
    p.finish()


def build(parts=()):
    westhouse()
    easthouse()
    backs()
    neighbour()
    ground()
    garden()
    lamps()


if __name__ == "__main__":
    begin()
    build()
    kit.finish(LIMITS, AT)
