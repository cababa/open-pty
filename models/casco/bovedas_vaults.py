"""Ochre front of Las Bóvedas: weathered plaster, stone doors, dim vaulted rooms, cornice, parapet, pots and café."""
# SPDX-License-Identifier: CC0-1.0
from bisect import bisect
from math import asin, atan2, cos, degrees, dist, hypot, pi, radians, sin, sqrt, tau
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from types import SimpleNamespace
import random

# Own estimates in metres. Openings, courses, coping, sign and plate come from the plan.
W = dict(ring=.27, proud=.034, ledge=.03, reveal=.85, glass=-.5, timber=-.22, out=.05, foot=.11, step=.2, course=.565,
         thick=.62, lip=.05, room=4.4, depth=4.2, roomSpring=2.75, roomCrown=4.75)
# Letter: the two colours that lie in beds across a block, read by eye from the photos. Lower case is the lighter stone of a kind.
STONE = dict(r=("8c5141", "aa7156"), R=("a87455", "85493b"), P=("6b4b47", "87604f"), p=("7f6d67", "6b5855"), t=("b08659", "8d6b49"), b=("8a6b4e", "5c4836"),
             o=("a88d5c", "75623f"), c=("d9c2a5", "b98d70"), d=("554840", "322b27"), a=("8f8068", "655a48"), A=("a0917a", "7b6f5b"),
             s=("bcb0a0", "8f8376"), g=("a09587", "7b7165"), h=("857b6e", "635a4e"), k=("605649", "433b33"), n=("77655a", "463c36"))
# From the south: leaf, stones of the north and south jamb from the top, arch stones from north to south.
# Then the angle at which the north and south leaf stand open, and what the room holds.
DOORS = (
    ("studded", "rbpRbtR", "rrbbcRp", "ptpPopp", (0, 0), None),
    ("glass", "drrPrbb", "RRRocpt", "dddPPPp", (0, 0), "gallery"),
    ("glass", "tRtbttg", "PbrtrPg", "pttPttP", (0, 74), "gallery"),
    ("glass", "rrbrrrP", "rrbRrrr", "rsttdtp", (0, 0), "gallery"),
    ("glass", "ghgkghk", "hpgghgk", "gspsPsg", (78, 0), "tables"),
    ("glass", "sgsshgs", "ghggshg", "gshsgkg", (0, 82), "tables"),
    ("glass", "ghkhhgk", "hghkhhk", "khghgkh", (80, 0), "tables"),
)


def build(e):
    k, z, front = e.kit, e.level, e.plan["vaultFront"]
    wall, trim, step, green, cafe, lights = (k.Parts(i, n) for i, n in (
        (1, "Vault front"), (2, "Vault doors"), (3, "Vault steps"), (5, "Vault pots"), (6, "Vault café"), (7, "Vault lights")))
    # The path runs from the free north corner to the arcade, so that its right side faces the plaza.
    path = k.Line(front["north"], front["south"])
    at = lambda t: path.length-t
    o = front["opening"]
    doors = [k.Opening(at(front["firstDoor"]+front["doorPitch"]*i), o["width"], o["sill"], o["spring"], o["crown"]-o["spring"], 4)
             for i in range(front["doors"])]
    assert len(doors) == len(DOORS)
    corner = [tuple(q) for q in e.map["vaults"]["en"][3:]]
    backs = [k.Line(a, b) for a, b in zip(corner, corner[1:])]
    # Courses that stand proud of both walls meet at the north corner.
    c, s = (sum(x*y for x, y in zip(q, path.u)) for q in (backs[-1].u, backs[-1].n))
    join = abs(s)/(1+c)
    masonry(k, wall, path, doors, front, z, join)
    for i, back in enumerate(backs):
        returned(k, wall, back, front, z, join, i)
    deck(k, wall, trim, lights, path, front, z)
    for i, o in enumerate(doors):
        surround(k, wall, step, path, o, front["surround"], DOORS[i], 40+i, z)
        leaf(k, trim, lights, path, o, DOORS[i], random.Random(60+i))
        if DOORS[i][5]:
            room(k, trim, lights, path, o, DOORS[i][5], random.Random(80+i))
    signs(k, trim, path, front)
    planting(k, green, path, doors, front, z)
    terrace(k, cafe, path, z)
    gap(k, green, cafe, e.plan["seams"]["theatre"], z)
    for p in (wall, trim, step, green, cafe, lights):
        p.finish()


# Plaster. Small upright faces take their tones from a field of colour, so stains end in flecks and not along a cut line.
# Stains are read by eye from the photos, in metres from the south, and moved with the doors. North of the fifth door the photos show only
# a cream tone under grey runs, whose places are guessed.
LIME = (  # lower and upper edge of the band where the paint has gone
    (0, 3.5, 3.4), (.5, 3.4, 3.5), (.9, 3.1, 3.7), (1.3, 2.8, 3.75), (1.6, 2.5, 3.9), (2, 2.35, 3.95), (2.5, 2.6, 4), (2.9, 3, 4.3), (3.15, 3.8, 4.9), (3.5, 3.8, 5.15), (4, 3.8, 5.3), (4.3, 4.25, 5.35),
    (4.7, 4.35, 5.35), (5.7, 4.5, 5.42), (6.8, 4.42, 5.4), (7.4, 4.4, 5.35), (7.65, 4.6, 4.95), (7.85, 4.8, 4.6), (8.15, 4.6, 4.4), (8.3, 4.2, 4.9), (9.2, 4.1, 4.97), (9.7, 3.8, 5), (10.1, 4, 5), (10.4, 4.5, 4.9),
    (10.5, 4.8, 4.6), (11.15, 4.9, 4.7), (11.3, 4.4, 5.4), (11.5, 4.45, 5.35), (11.6, 4.9, 4.7), (11.95, 4.9, 4.8), (12.05, 4.75, 5.5), (12.5, 4.55, 5.3), (12.85, 4.45, 5.05), (13.1, 4.3, 5.2), (13.4, 4.3, 5), (13.65, 4.7, 4.9),
    (13.8, 4.8, 4.5), (14.5, 4, 3.8), (14.65, 3.75, 4), (15.2, 3.75, 4), (15.35, 3.7, 3.7), (15.55, 3.4, 3.85), (15.9, 4, 4.3), (16.45, 4, 4.6), (17.05, 4, 4.8), (17.6, 4.1, 4.7), (18.05, 3.6, 4.15), (18.5, 3.1, 4.15),
    (19, 3.35, 4.15), (19.5, 3.6, 4.1), (20.4, 3.7, 4.2), (21, 3.5, 4.1), (21.7, 3.4, 4.25), (22, 3.3, 4.2), (22.5, 3.9, 4.4), (23.3, 3.9, 4.5), (24, 3.9, 4.4), (24.6, 3.4, 4.2), (25.5, 3.6, 4), (26.6, 3.8, 3.8),
    (27.3, 3.9, 4.5), (28.2, 3.8, 5.2), (29.1, 4.1, 5.4), (29.7, 4., 5.3), (30.5, 3.7, 4.9), (31.2, 3.9, 4.5), (31.8, 4.3, 3.7))
# Ellipses: metres from the south, height, half width, half height.
PINK = ((5.9, 1.35, .7, .6), (6.6, 1.05, .9, .25), (7.4, 1.2, .5, .3), (8.75, 1.2, .4, .4), (5.4, 4.3, 1, .22), (6.7, 4.2, .9, .2), (7.9, 4.75, .4, .8), (4.9, 4.85, .4, .5), (3.2, 4.6, .3, .6), (2.2, 5., .7, .35), (1.5, 4.5, .5, .6),
        (2.6, 1.15, .5, .3), (9.5, 5.2, .5, .2), (11.1, 5, .3, .4), (12.3, 4.2, .5, .2), (14.7, 1.4, .5, .4), (15.7, 3.3, .3, .4), (15.1, 2.6, .25, .5), (18.9, 1.3, .6, .4), (18.1, 5.1, .4, .3), (20.9, 1.4, .6, .4), (26.6, 2.6, .5, .5),
        (28.2, 1.4, .5, .4))
PAINT = ((12.85, 1.92, .62, .6), (12.4, 2.3, .42, .3), (12.3, 2.98, .3, .17), (5.17, 1.3, .1, .8), (5.1, 2.6, .07, .9), (2.4, 2., .35, .32), (9.6, 3.96, .55, .1), (10.9, 3.95, .5, .1), (11.05, 4.6, .16, .5), (13.65, 4.6, .1, .7),
         (14.3, 3.4, .25, .25), (17., 5.2, .8, .2), (19.3, 2.45, .5, .25), (18.6, 1.3, .3, .4), (21.6, 1.7, .28, .33), (27.7, 3., .26, .34), (.35, 5.2, .25, .3))
WARM = ((13.6, 3.5, 1.7, 1.2), (16.8, 5., 1.9, .7), (18.9, 1.9, 1., 1.), (11., 4.6, .6, .8), (2.4, 2.1, .7, .5), (24.9, 2.4, .5, 1.))
CREAM = ((2.1, 1.5, 1.1, .8), (9.4, 5.2, .6, .25), (5.3, 3.3, .4, 1.), (15.4, 2., .6, 1.2), (20.6, 1.8, .8, .8), (18.4, 2.2, .5, .8), (14.4, 5.1, .7, .5), (26.1, 2., .4, 1.), (31.5, 1.7, .6, .7), (37.4, 1.8, .7, .8), (43.9, 1.7, .7, .7))
GRIME = ((.6, 3.4, .8, 2.), (6.6, 3.1, .9, .6), (14.3, 3.1, .7, 1.6), (20., 3.45, .4, .3), (19.8, 5., 1.5, .6), (21.9, 2.6, .5, 1.5), (25.6, 4.6, 1., .8), (28., 3., .7, 1.2), (33.6, 5.1, 1.2, .5), (36, 2.8, .8, 1.4), (41, 4.9, 1.6, .5), (46.4, 3., .8, 2.))
# Black runs: metres from the south, half width, top, foot, strength.
RUNS = ((1., .08, 5.55, 4.9, .7), (2.1, .08, 5.55, 4.1, .95), (2.75, .055, 5.45, 4.1, 1.), (2.42, .08, 5.55, 4.95, .8), (6.25, .17, 4.7, 2.3, .4), (7.9, .15, 5.55, .9, .75), (7.95, .07, 5.3, 4.15, .7), (10.5, .09, 5.55, 4.2, .95),
        (10.95, .08, 5.55, 4.5, .9), (11.76, .16, 5.55, 2.2, .9), (12.3, .18, 5.4, 4.8, .85), (13.35, .14, 5.45, 4.9, .85), (13.95, .22, 5.55, 1.3, .5), (14.75, .2, 5.55, 2., .4), (15.6, .1, 5.5, 4.3, .5), (18.2, .12, 5.5, 4.5, .5),
        (19.5, .2, 5.55, 1.9, .5), (20.1, .25, 3.95, 3.3, .35), (20.9, .22, 5.55, 2.8, .5), (24.9, .25, 5.55, 3.2, .6), (26.2, .2, 5.55, 1.7, .5), (28.9, .2, 5.55, 3.7, .6), (31.3, .2, 5.55, 1.8, .55), (32.5, .16, 5.55, 3.2, .6),
        (34.8, .2, 5.55, 2.2, .5), (38.2, .24, 5.55, 2.9, .6), (40.3, .2, 5.55, 1.5, .5), (44.6, .25, 5.55, 2.1, .6), (6.3, .1, 1.9, 1.2, .3), (36.2, .2, 4.4, 1.6, .4), (43.2, .2, 4.8, 1.8, .45), (47, .15, 5.55, 1.2, .5))
CAP_GOLD = ((.75, 6.2, .3, .4), (1.65, 6.3, .2, .45), (2.65, 6.3, .25, .45), (4.6, 6.2, .5, .4), (6.1, 6.3, .6, .4), (11.8, 6.3, .13, .5), (12.6, 6.4, .1, .3), (17.5, 6.25, .75, .45), (18.9, 6.4, .1, .4), (24.2, 6.4, .3, .3), (27.6, 6.3, .3, .4))
CAP_PINK = ((5.9, 6.1, .7, .35), (9., 6.05, .4, .15), (1.2, 6., .3, .15), (22.2, 6.2, .4, .3))


def between(w, *codes):
    """Function from 0 to 1 that runs through a list of sRGB colours in equal steps."""
    k = [w.lab(w.linear(c)) for c in codes]

    def f(t):
        t = w.clip(t)*(len(k)-1)
        i = min(int(t), len(k)-2)
        return w.unlab(w.mix(k[i], k[i+1], t-i))
    return f


def rise(v, width):
    """Smooth step from 0 to 1 over `width`, half way up at 0."""
    x = min(1., max(0., .5+v/width))
    return x*x*(3-2*x)


def tones(k, keep):
    """Finishes of the kit whose Oklab colour passes keep(light, red, yellow), as (Oklab, name, linear RGB)."""
    w = k.weather
    rows = [(w.lab(w.linear(c)), n, w.linear(c)) for n, (group, c) in k.PAINT.items() if group in ("Concrete", "Paint") and "sunlit" not in n]
    return [r for r in rows if keep(*r[0])]


def paints(k, even=False, grey=False):
    """What old paint, lime or soot can take. With `even`, only finishes of one hue, so that wide faces side by side stay close.
    Lime keeps to the whitewash ramp and paint to one share of yellow, unless `grey` lets the greys of the parapet in: neighbours then
    part in shade and not in hue."""
    def keep(light, red, yellow):
        if not (light > .2 and -.005 < red < .06 and max(-.002, 1.1*red-.01) < yellow < .16 and (red < .022 or yellow < .07)):
            return False
        return (not even or abs(red-.13*yellow) <= .004) and (grey or light < .4 or yellow > max((.045 if red > .011 and light > .74 else .07)*light, 2.1*red))
    white = k.weather.WHITE.names
    return tones(k, keep)+[r for r in tones(k, lambda *lab: lab[0] > .79) if r[1] in white]


def nearest(k, rows, hue=2.2):
    """Function from a colour to the nearest of `rows`, as (name, linear RGB). A step in hue weighs more than one in lightness,
    so that neighbours part in shade and not in colour."""
    w, seen = k.weather, {}

    def pick(c):
        key = tuple(round(300*v) for v in w.lab(c))
        if key not in seen:
            q = [v/300 for v in key]
            seen[key] = min(((q[0]-t[0])**2+hue*hue*((q[1]-t[1])**2+(q[2]-t[2])**2), n, v) for t, n, v in rows)[1:]
        return seen[key]
    return pick


def average(rgb):
    """Mean of several linear colours."""
    return [sum(v)/len(rgb) for v in zip(*rgb)]


def streaked(k, part, path, z0, z1, field, d, seed, wide, pieces, pick, grit=.01):
    """Strip of a wall in upright columns about wide(s) across, each cut askew into up to `pieces` uneven lengths. Returns its Sheet."""
    w, rng, sheet, s, lean = k.weather, random.Random(seed), k.weather.Sheet(), 0., 0.
    while s < path.length-1e-6:
        t = s+wide(s)*rng.uniform(.6, 1.4)
        t = path.length if t > path.length-.5*wide(s) else t
        next_ = rng.uniform(-.25, .25)*wide(s) if t < path.length else 0.
        n = rng.randint(max(1, pieces-2), pieces)
        cuts = sorted(rng.random() for _ in range(n-1))
        cuts = [(0., 0.)]+[(c+x, c-x) for c in cuts for x in (rng.uniform(-.04, .04),) if .06 < c < .94]+[(1., 1.)]
        for (a, b), (e, f) in zip(cuts, cuts[1:]):
            if min(e-a, f-b) < .03:
                continue
            ring = [(s+lean*a, z0+(z1-z0)*a), (t+next_*b, z0+(z1-z0)*b), (t+next_*f, z0+(z1-z0)*f), (s+lean*e, z0+(z1-z0)*e)]
            c = average([field(*w.mix(ring[i], ring[j], v)) for i, j, v in ((0, 2, .25), (0, 2, .5), (0, 2, .75), (1, 3, .3), (1, 3, .7))])
            name, rgb = pick([v*(1+grit*w.clip(rng.gauss(0, 1), -2, 2)) for v in c])
            sheet.append((ring, w.size(*ring[:3])+w.size(ring[0], *ring[2:]), rgb, name))
            part.face(name, *(path.xyz(x, d, h) for x, h in ring))
        s, lean = t, next_
    return sheet


def rock(k, letter, seed, calm=1.):
    """Field of one block in local metres: two stone colours in rough beds, with grain and dark pits. A low `calm` draws them together for wide cells."""
    w, rng = k.weather, random.Random(seed)
    (a, b), m = map(w.linear, STONE[letter]), w.mottle
    beds, blot, fine, shift = m(seed, .55, .085, 2), m(seed+3, .17, .12, 2), m(seed+5, .06, .05, 1), rng.uniform(-.45, .45)
    return lambda s, z: [v*(1+.13*blot(s, z)+.09*fine(s, z))*(1-.5*calm*w.clip(3*blot(s+9, z)-1.9)) for v in w.mix(a, b, .5+calm*(rise(.9*beds(s, z)+.35*blot(s+3, z)+shift, 1.1)-.5))]


def hewn(k, part, path, ring, d, field, cell, seed, wear=.016):
    """Worn face of one block: mortar or shadow shows round its rounded, uneven outline. Returns the mean colour of the stone."""
    w, rng = k.weather, random.Random(seed)
    part.face(rng.choice(("Mortar", "Lime grey", "Paving light") if rng.random() < .4 else ("Riser", "Stone dark")), *(path.xyz(s, d, z) for s, z in ring))
    c, edge = w.middle(ring), []
    for a, p, b in zip(ring[-1:]+ring[:-1], ring, ring[1:]+ring[:1]):
        corner = abs(w.size(a, p, b)) > .12*dist(a, p)*dist(p, b)
        for q, f in ((a, rng.uniform(.4, 2.2)), (b, rng.uniform(.4, 2.2))) if corner else ((b, 0),):
            edge.append(w.mix(w.mix(p, q, min(.3, wear*f/dist(p, q))), c, rng.uniform(.004, .011)/dist(p, c)))
    return plaster(k, part, path, [edge], lambda s, z: cell, field, d+.006, seed, pick=stony(k)).mean()


def stony(k):
    """Nearest finish among those that a weathered block can take."""
    if not hasattr(stony, "pick"):
        stony.pick = nearest(k, tones(k, lambda light, red, yellow: .24 < light < .85 and 0 < red < .068 and .006 < yellow < .08), 1.5)
    return stony.pick


def plaster(k, part, path, rings, cell, field, d, seed, edges=(), grit=.012, pick=None):
    """Wall face inside rings[0] and outside the rest, of uneven cells about cell(s, z) = (wide, tall). Returns its Sheet.

    Some cells lie flat and some stand. They crowd along the outlines in `edges`, take the tone nearest to field(s, z)
    and stay apart where the colour changes."""
    w, rng, points, links, bins = k.weather, random.Random(seed), [], [], {}
    s0, s1, z0, z1 = min(p[0] for p in rings[0]), max(p[0] for p in rings[0]), min(p[1] for p in rings[0]), max(p[1] for p in rings[0])
    probe = [cell(s0+(s1-s0)*i/16, z0+(z1-z0)*j/8) for i in range(17) for j in range(9)]
    side, least, flat = 1.5*max(map(max, probe)), min(a*b for a, b in probe), sum(a/b for a, b in probe)/len(probe)
    bend = w.mottle(seed+900, 4*probe[0][0], 3*probe[0][1], 1)

    def add(p, a, b, gap):
        i, j = int((p[0]-s0)//side), int((p[1]-z0)//side)
        near = (q for u in (i-1, i, i+1) for v in (j-1, j, j+1) for q in bins.get((u, v), ()))
        if all(((p[0]-x)/a)**2+((p[1]-y)/b)**2 >= gap*gap for x, y in near) and (not gap or w.inside(p, rings)):
            bins.setdefault((i, j), []).append(p)
            points.append(p)
    for ring in rings:
        first = len(points)
        for p, q in zip(ring, ring[1:]+ring[:1]):
            a, b = cell(*p)
            n = max(1, round(hypot((q[0]-p[0])/a, (q[1]-p[1])/b)))
            for i in range(n):
                add(w.mix(p, q, i/n), a, b, 0)
        links += [(i, i+1) for i in range(first, len(points)-1)]+[(len(points)-1, first)]
    # Points fall at random and keep their distance, first along the outlines.
    for shape in (*edges, None):
        for _ in range(int((4 if shape else 10)*(s1-s0)*(z1-z0)/least)):
            p = rng.uniform(s0, s1), rng.uniform(z0, z1)
            a, b = cell(*p)
            if rng.random()*a*b > least:
                continue
            if shape:
                p = w.onto(p, .5*a, shape)
                if p:
                    add(p, a, b, .5)
            else:
                f = w.clip(1+.45*bend(*p), .6, 1.7)
                add(p, a*f, b/f, .84)
    # Blender keeps single precision here, so the sheet moves to the origin first.
    out = delaunay_2d_cdt([Vector((x-s0, (y-z0)*flat)) for x, y in points], links, [], 0, 1e-6)
    names, faces, sides = [o[0] for o in out[3]], [], {}
    for f in out[2]:
        f = [names[i] for i in f]
        p = [points[i] for i in f]
        f, p = (f, p) if w.size(*p) > 0 else (f[::-1], p[::-1])
        m = w.middle(p)
        if w.size(*p) > 4e-6 and w.inside(m, rings):
            for i in range(3):
                sides.setdefault(frozenset((f[i], f[i-1])), []).append((len(faces), f[i-2]))
            faces.append((f, w.size(*p), field(*m)))
    # Two triangles of close colour make one cell, squarest cells first.
    pairs, cells = [], []
    for both in sides.values():
        if len(both) == 2:
            (a, i), (b, j) = both
            step = dist(w.lab(faces[a][2]), w.lab(faces[b][2]))
            at = faces[a][0].index(i)
            ring = [i, faces[a][0][at-2], j, faces[a][0][at-1]]
            p = [(points[n][0], points[n][1]*flat) for n in ring]
            turn = max(abs(((q[0]-o[0])*(v[0]-q[0])+(q[1]-o[1])*(v[1]-q[1]))/dist(o, q)/dist(q, v)) for o, q, v in zip(p, p[1:]+p[:1], p[2:]+p[:2]))
            if step < .09 and turn < .85 and all(w.size(o, q, v) > 0 for o, q, v in zip(p, p[1:]+p[:1], p[2:]+p[:2])):
                pairs.append((turn+4*step+rng.uniform(0, .4), a, b, ring))
    left = dict(enumerate(faces))
    for _, a, b, ring in sorted(pairs):
        if a in left and b in left:
            (_, u, c), (_, v, e) = left.pop(a), left.pop(b)
            cells.append((ring, u+v, w.mix(c, e, v/(u+v))))
    pick, sheet = pick or nearest(k, paints(k)), w.Sheet()
    for ring, a, c in cells+list(left.values()):
        shade = 1+grit*w.clip(rng.gauss(0, 1), -2, 2)
        name, rgb = pick([v*shade for v in c])
        ring = [points[i] for i in ring]
        sheet.append((ring, a, rgb, name))
        part.face(name, *(path.xyz(s, d, z) for s, z in ring))
    return sheet


def blur(w, field, a, b):
    """The field averaged over a cell of a by b, for the middle level."""
    at = [(a*(i-1.5)/4, b*(j-1.5)/4) for i in range(4) for j in range(4)]
    return lambda s, z: [sum(v)/16 for v in zip(*(field(s+x, z+y) for x, y in at))]


def spots(L, rows):
    """Rough ellipses, given in metres from the south joint, for `weather.lost`."""
    return [(L-t, z, a, b) for t, z, a, b in rows]


def swell(w, L, rows):
    """Soft rise from 0 to 1 at the middle of each ellipse."""
    def f(s, z):
        return max((1-((s-a)/p)**2-((z-b)/q)**2 for a, b, p, q in rows if abs(s-a) < p and abs(z-b) < q), default=0.)
    rows = spots(L, rows)
    return lambda s, z: max(0., f(s, z))


def water(k, L, seed, rows):
    """Darkness of runs of water with soft ragged sides, given as (metres from the south, half width, top, foot, strength)."""
    w = k.weather
    sway, ragged = w.mottle(seed, 1., .9, 1), w.mottle(seed+1, .11, .3, 2)

    def f(s, z):
        v = 0.
        for t, a, high, low, much in rows:
            x = abs(s-L+t+.4*a*sway(t, z)) if low < z < high else 9.
            if x < 2*a:
                v = max(v, much*w.clip(1.45-x/a+.35*ragged(s, z))*w.clip((z-low)/(high-low)*2.2)**.6)
        return v
    return f


def coat(k, L, low, foot, sign):
    """Field of the front between the plinth at `foot` and the cornice at `low`, and the outlines that its faces follow.

    Old coats lie one over the other: grey lime, pink, the yellow wash that has gone olive, and scraps of bright ochre. Each ends at a
    broken edge. Dirt only darkens them, in soft clouds and runs."""
    w = k.weather
    clip, mix, m = w.clip, w.mix, w.mottle
    wash, rose, ochre, lime = (between(w, *c) for c in (
        ("c9b78f", "c1ae88", "b9a582", "b4a37f", "ae9b73", "a8956c", "a28f66", "9b8a61", "93845c", "8b7d57", "7e7250", "6e6449", "5b533e"), ("dcc2a6", "d0b294", "c4a282", "b28f71", "a07c60"),
        ("d8bd7d", "cfae62", "c9a457", "bf9949", "ae8636", "9b752e", "81632b"), ("ebe9e1", "dfddd4", "d0cdc4", "bdbab0")))
    soot, grey, rust, honey = map(w.linear, ("2c2924", "9a958a", "86603c", "d8bd7d"))
    torn, ragged, fine = m(11, .6, .42, 3), m(13, .22, .24, 2), m(15, .07, .1, 1)
    big, cloud, streak, hair = m(3, .7, .9, 2), m(9, 3.4, 2.4, 1), m(5, .24, 2.4, 2), m(7, .1, 1.1, 1)
    under, left = w.lost(21, spots(L, PINK), rough=1.), w.lost(31, spots(L, PAINT), across=.5, up=.45, rough=.42)
    warm, cream, dull, runs = swell(w, L, WARM), swell(w, L, CREAM), swell(w, L, GRIME), water(k, L, 41, RUNS)

    def bare(s, z):
        """Above 0 where the lime shows."""
        t = clip(L-s, 0, LIME[-1][0]-1e-6)
        i = bisect(LIME, (t, 9.))
        (a, b, c), (p, q, r) = LIME[i-1], LIME[i]
        f = (t-a)/(p-a)
        return min(z-b-(q-b)*f, c+(r-c)*f-z, .34)/.34-.08+.5*torn(s, z)+.36*ragged(s, z)+.26*fine(s, z)-1.6*clip(.8*torn(s+20, z)+.7*ragged(s+9, z)+.3*fine(s+4, z)-.3)

    def pink(s, z):
        """Above 0 where the wash has gone and pink shows: known patches, a hem round the lime, crumbs elsewhere."""
        r = .32*ragged(s, z)+.24*fine(s, z)
        return max(.8*under(s, z)+r, bare(s, z)+.02+.7*torn(s+3, z)+.8*r, .6*torn(s+7, z)+r-.8-clip((L-s-28)/4))

    def paint(s, z):
        """Above 0 where bright ochre is left: known patches, a line under the cornice, one along the plinth, crumbs where the wall is warm."""
        north, r = clip((L-s-9)/6), .2*ragged(s, z)+.1*fine(s, z)
        line = .85-(low-z)/(.2-.06*north)+.9*torn(s*1.6, z*1.5)+1.4*r-.45*north
        return max(left(s, z)+r, line, .3-(z-foot)/.1+.6*torn(s*1.3+5, z)+r-.6*north, .55*warm(s, z)-.62+.6*ragged(s+4, z)+.3*torn(s*2, z*2) if warm(s, z) else -9.)

    def f(s, z):
        north, r, g, sun = clip((L-s-12)/14), ragged(s, z), fine(s, z), left(s, z)
        v = .28+.1*north+.12*big(s, z)+.08*cloud(s, z)+.11*streak(s, z)+.05*hair(s, z)+.12*r+.09*g-.12*cream(s, z)+.12*dull(s, z)-.16*rise(1.75-z+.25*big(s+5, z), .9)
        c = mix(wash(v), honey, clip(cream(s, z)*(.55+1.1*r+.7*g)*(1-2*north)))
        if north:
            c = mix(c, grey, .35*north*clip(.7+.5*big(s+9, z)))
        # Black water, most of it in the first metre below the cornice.
        top = clip(1-(low-z)/(1.+.7*north))
        dark = max(runs(s, z)*(1+.15*r), top*clip(.9*hair(s, z)+1.1*streak(s+3, z)+.8*r+.3*g+.5*big(s+4, z)-.04), .3*clip(1.2*streak(s+4, z)+.5*r+.2*g-.35))
        gone = bare(s, z)
        c = mix(c, rose(.2+.34*r+.3*streak(s, z)+.2*g+.35*clip(gone+.8)*clip((z-3)/.6)), .92*rise(pink(s, z)-.5*dark, .1))
        c = mix(c, lime(.3+.13*r+.1*g+.2*big(s*1.5, z*2)+.1*streak(s, z)), rise(gone, .1))
        # Ochre is bright inside its patches and pale at their rim.
        gold = paint(s, z)
        c = mix(c, ochre(.12+.2*r if 0 < sun < .16 else .4+.2*torn(s*1.5, z)+.12*r+.05*g), .94*rise(gold, .1))
        x = abs(L-s-sign[0]-.03*big(s, z))
        if x < .08 and z < sign[1]:
            c = mix(c, rust, .7*clip(1.4-x/.035+.5*r)*clip((z-1.2)/1.6))
        return mix(c, soot, clip(.96*dark))
    return f, (bare, pink, paint)


def band(k, L, high, top):
    """Field of the parapet from the cornice at `high` to the coping at `top`: grey and black streaks with scraps of paint."""
    w = k.weather
    clip, mix, m = w.clip, w.mix, w.mottle
    wash, ochre, rose = (between(w, *c) for c in (("c9b78f", "b8ad97", "a39f94", "8b8880", "75736d", "5c5a54", "4a4844", "3a3733", "2b2826"), ("cfae62", "c9a457", "b58b38", "9b752e"), ("d0b294", "c4a282", "b28f71")))
    streak, slow, hair, wide, ragged = m(133, .2, 2.6, 2), m(135, 2.2, 9., 1), m(137, .1, 1.4, 1), m(139, .5, 3., 1), m(141, .15, .22, 2)
    gold, pink = (w.lost(131+n, spots(L, rows), across=.25, up=1.2, rough=.8) for n, rows in ((0, CAP_GOLD), (10, CAP_PINK)))

    def f(s, z):
        up, r = (z-high)/(top-high), ragged(s, z)
        v = .42+.06*clip((L-s-7)/5)+.3*streak(s, z)+.16*wide(s, z)+.08*slow(s, z)+.07*hair(s, z)+.05*r+.28*(up-.5)
        c = wash(v)
        c = mix(c, rose(.4+.3*r), .7*rise(max(pink(s, z), .7*r-.6-up)+.4*r-.4*streak(s+7, z)-.2, .6))
        c = mix(c, ochre(.35+.25*r+.15*streak(s, z)), .7*rise(gold(s, z)+.5*r-.5*streak(s+7, z)-.3, .6))
        return mix(c, wash(.95), .9*clip(1.2*streak(s+5, z)+.5*hair(s+2, z)+.3*r-.3-.6*(1-up)))
    return f


def trickles(k, part, path, field, count, hairs, d, seed, start, free, z0, long=(.12, .75), thick=(.004, .011)):
    """Thin runs of dirt from start(s) down, each a chain of narrow faces whose darkness fades, and `hairs`, short single drips
    that crowd in the streaks low on the wall. free(s, z) keeps them off the stones."""
    w, rng, end, soot = k.weather, random.Random(seed), path.length, k.weather.linear("302e29")
    pick, seen, crowd = nearest(k, paints(k)), set(), k.weather.mottle(seed, .3, 1.1, 2)
    for i in range(count+hairs):
        run = i < count
        s, a, dark = .08+(end-.16)*(1-rng.random()**(1.35 if run else 1.7)), rng.uniform(*thick) if run else rng.uniform(.002, .005), rng.uniform(.2, .55) if run else rng.uniform(.12, .4)
        z, reach = (start(s, rng), rng.uniform(*long)) if run else (z0+.12+2.4*rng.random()**1.2, .03+.13*rng.random()**2)
        if not run and .55+.8*crowd(s, z) < rng.random():
            continue
        done = [z] if run else [z, z-reach]
        while done[-1] > z-reach:
            done.append(done[-1]-rng.uniform(.07, .2))
        # Two runs share no ground, so no two faces flicker.
        ground = {(int((s+x)//.03), int(h//.05)) for h in [z-.05*n for n in range(int((z-done[-1])/.05)+2)] for x in ((-.02, 0, .02) if run else (-.007, .007))}
        if not all(free(s, h) for h in done) or seen & ground:
            continue
        seen |= ground
        row = [(s, a*.6 if run else a)]+[(s+rng.uniform(-.008, .008), a*rng.uniform(.6, 1.2)) for _ in done[1:-1]]+[(s+rng.uniform(-.004, .004), a*.3 if run else 0)]
        for i, (hi, lo) in enumerate(zip(done, done[1:])):
            (x0, a0), (x1, a1), m = row[i], row[i+1], (hi+lo)/2
            name = pick(w.mix(field(s, m), soot, dark*(1-(z-m)/reach*.85)))[0]
            part.face(name, *(path.xyz(x, d, h) for x, h in dict.fromkeys(((x1-a1, lo), (x1+a1, lo), (x0+a0, hi), (x0-a0, hi)))))


def flecks(k, part, path, field, count, d, seed, z0, z1, free, grain=0, pits=0, bias=1.6, torn=lambda s, z: 9.):
    """Marks that never overlap: `pits` with a dark heart in a pale rim, then `count` dark specks, pale chips and crumbs where torn(s, z)
    is near 0, then `grain`, single faces close to their ground, thickest at eye height in the south."""
    w, rng, end, bins = k.weather, random.Random(seed), path.length, {}
    pick, cluster = nearest(k, paints(k), 5.), w.mottle(seed, .8, .6, 2)
    pale, dark = [w.linear(c) for c in ("c9b78f", "dcc2a6", "c9b78f", "d8bd7d", "d0b294")], [w.linear(c) for c in ("5b533e", "7e7250", "6e6449")]

    def blot(s, z, r, n, low=.5, long=1.):
        """Uneven outline of n corners, stretched `long` times in any direction."""
        turn, lean = rng.uniform(0, tau), rng.uniform(0, pi)
        ring = [(q*long*cos(turn+tau*i/n), q*sin(turn+tau*i/n)/long) for i in range(n) for q in (r*rng.uniform(low, 1.1),)]
        return [(s+x*cos(lean)-y*sin(lean), z+x*sin(lean)+y*cos(lean)) for x, y in ring]

    def room(s, z, r):
        a, b = int(s//.08), int(z//.08)
        if not free(s, z) or any(hypot(s-x, z-y) < r+q for i in (a-1, a, a+1) for j in (b-1, b, b+1) for x, y, q in bins.get((i, j), ())):
            return False
        bins.setdefault((a, b), []).append((s, z, r))
        return True
    face = lambda c, ring: part.face(pick(c)[0], *(path.xyz(s, d, z) for s, z in ring))
    for i in range(pits+count+grain):
        s, z = .05+(end-.1)*(1-rng.random()**bias), z0+(z1-z0)*rng.random()**1.25
        edge, size = torn(s, z), .005+.022*rng.random()**2.6
        if i < pits:
            r = rng.uniform(.012, .026)
            if room(s, z, 1.2*r):
                under, rim, heart = field(s, z), blot(s, z, r, 5, .8), blot(s, z, r*.45, 5, .8)
                shift = min(range(5), key=lambda j: dist(rim[0], heart[j]))
                heart = heart[shift:]+heart[:shift]
                face(w.mix(under, dark[2], .8), heart)
                for j in range(5):
                    n = (j+1) % 5
                    face(w.mix(under, pale[j % 3], .6+.2*(j % 2)), [rim[j], rim[n], heart[n], heart[j]])
        elif i >= pits+count:
            z = z0+(min(z1, 3.3)-z0)*rng.random()
            size = rng.uniform(.008, .022)
            if room(s, z, size):
                face([v*(1+rng.choice((-1, 1))*rng.uniform(.09, .2)) for v in field(s, z)], blot(s, z, size, 3, .6, rng.uniform(1, 1.7)))
        elif -.25 < edge < .5:
            size = .01+.03*rng.random()**1.5
            if room(s, z, 1.5*size):
                face(w.linear(rng.choice(("c9b78f", "d0b294", "dcc2a6") if edge > 0 else ("dfddd4", "d0cdc4"))), blot(s, z, size, rng.choice((4, 5)), .45, rng.uniform(1, 1.6)))
        elif cluster(s, z) > rng.uniform(-.9, .5) and room(s, z, 1.5*size):
            under = field(s, z)
            spot = size < .011 and rng.random() < .7 or w.lab(under)[0] > .79
            c = w.mix(under, rng.choice(dark if spot else pale), rng.uniform(.3, .75) if spot else rng.uniform(.4, .85))
            face(c, blot(s, z, size, 3 if size < .008 else 4 if size < .017 else 5, .45, rng.uniform(1, 1.6)))


def cracks(k, part, path, field, d, seed, rows, free):
    """Hair cracks from (metres from the south, height, pieces, heading, width), each a chain of thin strips that may fork."""
    w, rng, pick, soot = k.weather, random.Random(seed), nearest(k, paints(k)), k.weather.linear("302e29")
    todo = [(path.length-t, h, n, radians(a), b) for t, h, n, a, b in rows]
    while todo:
        s, h, n, a, b = todo.pop()
        for i in range(n):
            a += rng.uniform(-.55, .55)
            long = rng.uniform(.05, .12)*(1.6 if b > .0025 else 1)
            x, y = s+long*cos(a), h+long*sin(a)
            if not (free(x, y) and free(s, h)):
                break
            u, v = b*(1-.7*i/n), b*(1-.7*(i+1)/n)
            p, q = -sin(a), cos(a)
            part.face(pick(w.mix(field(s, h), soot, .62))[0], *(path.xyz(*g, d, e) for *g, e in ((s-u*p, h-u*q), (x-v*p, y-v*q), (x+v*p, y+v*q), (s+u*p, h+u*q))))
            if n-i > 3 and rng.random() < .22:
                todo.append((x, y, (n-i)//2, a+rng.choice((-1, 1))*rng.uniform(.6, 1.1), v*.8))
            s, h = x, y


def masonry(k, wall, path, doors, front, z, join):
    """Plaster face cut round the doors, plinth, cornice stones, parapet and coping."""
    w, end, (low, high), top = k.weather, path.length, front["cornice"], front["plinth"]
    p = lambda s, d, h: path.xyz(s, d, h)
    order = sorted(doors, key=lambda o: o.s)
    half = front["surround"]["width"]/2
    holes = []
    for o in order:
        a, b = o.s-o.w/2, o.s+o.w/2
        r, zc, lean = circle(o)
        # The plaster stops just behind the outer edge of the stones.
        side, big = half-.035, r+W["ring"]-.035
        holes.append([(o.s-side, 0), *((o.s+side*(.4*i-1), zc+sqrt(big**2-(side*(.4*i-1))**2)) for i in range(6)), (o.s+side, 0)])
        dark = wall.far("reveals")
        arch = [(o.s+r*sin(lean*(.4*i-1)), zc+r*cos(lean*(.4*i-1))) for i in range(6)]
        for (x0, h0), (x1, h1) in zip(arch, arch[1:]):
            dark.face("Stone dark", p(x0, .018, h0), p(x0, -W["reveal"], h0), p(x1, -W["reveal"], h1), p(x1, .018, h1))
        dark.face("Stone dark", p(a, .018, o.z), p(a, -W["reveal"], o.z), p(a, -W["reveal"], o.spring), p(a, .018, o.spring))
        dark.face("Stone dark", p(b, -W["reveal"], o.z), p(b, .018, o.z), p(b, .018, o.spring), p(b, -W["reveal"], o.spring))
    foot, (field, guides) = top-.03, coat(k, end, low, top, (front["sign"]["s"], front["sign"]["z"][0]))
    ring = [(0, foot)]+[q for h in holes for q in ((h[0][0], foot), *h[1:-1], (h[-1][0], foot))]+[(end, foot), (end, low+.02), (0, low+.02)]
    # Faces are finest at eye height, and in the south, where people stand close to the wall.
    def cell(s, h):
        a, b = w.clip((h-2.8)/.8), w.clip((end-s-29)/5)
        return mixed(.053+.031*a, .105, b), mixed(.082+.078*a, .175, b)
    mixed = lambda a, b, t: a+(b-a)*t
    near = plaster(k, wall.near("face"), path, [ring], cell, field, .012, 7, guides)
    plaster(k, wall.mid("face"), path, [ring], lambda s, h: (.42, .74), blur(w, field, .6, .95), .006, 8, grit=0.)
    plaster(k, wall.far("face"), path, [ring], lambda s, h: (3.3, 6.), lambda s, h: near.mean(lambda q: abs(q[0]-s) < 6), 0., 9, grit=0., pick=nearest(k, paints(k, True)))
    free = lambda s, h: all(abs(s-o.s) > half+.04 or h > o.spring+o.rise+W["ring"]+.06 for o in doors) and top+.03 < h < low-.02
    trickles(k, wall.near("trickles"), path, field, 240, 2600, .017, 1739, lambda s, rng: low-.03 if rng.random() < .8 else rng.uniform(1.6, low-.2), free, top)
    flecks(k, wall.near("chips"), path, field, 2900, .0215, 1741, top+.04, low-.06, free, 3000, 45, torn=guides[0])
    # Hair cracks run from the cornice through the bare lime, and craze the wash lower down.
    rng = random.Random(1756)
    cracks(k, wall.near("cracks"), path, field, .026, 1757, [(t, h, 9, 0, .003) for t, h in ((6.8, 5.45), (3.4, 5.2), (12.4, 5.3), (18.7, 5.35), (28.4, 5.2))]
           +[(end*rng.random()**1.6, rng.uniform(1., 3.), rng.randint(4, 9), rng.choice((-80, -60, 80, 100, 10)), .0019) for _ in range(38)], free)
    crown(k, wall, path, front, band(k, end, high, front["coping"][0]), 71, .085, .17)
    course(k, wall, path, front, join, "npnbnpnnp", 7)
    gaps = [-W["out"]*join]+[x for o in order for x in (o.s-half-.004, o.s+half+.004)]+[end]
    size, crust = lambda s: (.12, .075) if s > end-33 else (.36, .1), lambda s, h: .1+.75*w.clip((h-top+.13)/.13)
    for i, (a, b) in enumerate(zip(gaps[::2], gaps[1::2])):
        got = stones(k, wall.mid("plinth"), wall.near("plinth"), path, a, b, W["course"], top, W["out"], 20+i, "nPpnpb" if a > end-9 else "nbnpPa", (.34, .66), size, crust)
        k.slab(wall.far("plinth"), stony(k)(average(got))[0], path, a, b, 0, top-.012, 0, W["out"]-.012, back=False, bottom=False)
        stones(k, wall.near("plinth foot"), wall.near("plinth"), path, a, b, z.brick-.05, W["course"], W["foot"], 40+i, "npnapn", (.5, 1.1), size, lambda s, h: .22)


def crown(k, wall, path, front, field, seed, wide, tall, lower=0.):
    """Streaked parapet above the cornice with its white coping. The far side belongs to `deck`."""
    w, high, foot, top, end = k.weather, front["cornice"][1], *front["coping"], path.length
    ring = [(0, high-.02), (end, high-.02), (end, foot), (0, foot)]
    pick = nearest(k, paints(k, grey=True), 3.)
    near = plaster(k, wall.near("parapet"), path, [ring], lambda s, z: (wide*(1+.5*w.clip((end-s-25)/8)), tall), field, -.008, seed, pick=pick)
    streaked(k, wall.mid("parapet"), path, high-.02, foot, blur(w, field, .3, .3), -.014, seed+1, lambda s: .6 if lower else .3, 2, pick, 0.)
    plaster(k, wall.far("parapet"), path, [ring], lambda s, z: (3.3, 6.), lambda s, z: near.mean(lambda q: abs(q[0]-s) < 6), -.02, seed+2, grit=0., pick=nearest(k, paints(k, True, True)))
    if not lower:
        trickles(k, wall.near("trickles"), path, field, 130, 0, -.003, seed+4, lambda s, rng: foot-.002, lambda s, z: z > high, 0, (.15, .9))
        flecks(k, wall.near("chips"), path, field, 800, .001, seed+5, high+.03, foot-.05, lambda s, z: True, bias=1.3)
    # Mould and rubbed paint along the edge.
    k.quad(wall.far("coping"), "Trim grey", path, 0, end, foot, top-lower, W["lip"])
    old, mould, drip = between(w, "e2e0d8", "cecbc1", "b5b1a6", "999589", "7c776b", "5d584e"), w.mottle(seed+3, .8, .5, 2), w.mottle(seed+6, .16, .2, 2)
    streaked(k, wall.near("coping"), path, foot, top-lower, lambda s, z: old(.24+.16*mould(s, z)+.18*drip(s, z)+.6*w.clip(.35-(z-foot)/(top-foot))), W["lip"]+.006, seed+2, lambda s: .18, 2, pick)
    under = [path.xyz(s, d, foot) for s, d in ((0, -.02), (end, -.02), (end, W["lip"]), (0, W["lip"]))]
    wall.far("coping").face("Seawall", *under)


def course(k, wall, path, front, join, mats, seed, mid=True):
    """Cornice stones before a plain band that shows in their joints."""
    w, (low, high), end = k.weather, front["cornice"], path.length
    # Black mould covers the upper half of the stones.
    crust = lambda s, z: .4+.7*w.clip((z-low)/(high-low)-.25)
    got = stones(k, wall.mid("cornice") if mid else wall.near("cornice"), wall.near("cornice") if mid else None, path, -.12*join if mid else 0, end+(0 if mid else .12*join),
                 low, high, .125, seed, mats, (.38, .62), lambda s: (.17, .1) if s > end-33 else (.4, .1), crust, True)
    got, shelf = stony(k)(average(got))[0], [path.xyz(s, d, high) for s, d in ((0, .12), (end, .12), (end, 0), (0, 0))]
    wall.far("cornice").face(got, *shelf)
    k.slab(wall.far("cornice"), got, path, -.1*join if mid else 0, end+(0 if mid else .1*join), low+.012, high-.012, -.1, .1, back=False)


def stones(k, part, near, path, s0, s1, z0, z1, d, seed, mats, size, cell, crust=lambda s, z: 0., shelf=False):
    """One course of blocks of uneven length under a dark crust(s, z) from 0 to 1. `near`, if given, takes their worn faces in cells of cell(s).
    Returns their colours."""
    w, rng, s, got, soot = k.weather, random.Random(seed), s0, [], k.weather.linear("26231f")
    patchy = w.mottle(seed+500, .3, .14, 2)
    while s < s1-.02:
        b = s+rng.uniform(*size)
        b = s1 if b > s1-size[0]*.7 else b
        out, a, c, low = d+rng.uniform(-.012, .012), s+.003, b-.003, z0+(rng.uniform(0, .018) if shelf else 0)
        ring = [(a, low), (c, low), (c, z1), (a, z1)]
        ground = rock(k, rng.choice(mats), seed+len(got)*7, .5 if near and cell(s)[0] > .2 else 1.)
        field = lambda s, z: w.mix(ground(s, z), soot, w.clip(crust(s, z)+.45*patchy(s, z), 0, .82))
        got.append(hewn(k, near, path, ring, out+.005, field, cell((a+c)/2), seed*50+len(got)) if near else average([field(a+(c-a)*i/4, low+(z1-low)*j/4) for i in (1, 2, 3) for j in (1, 2, 3)]))
        mat = stony(k)(got[-1])[0]
        k.quad(part, mat, path, a, c, low, z1, out)
        if shelf:
            part.face("Stone dark", path.xyz(a, 0, z0), path.xyz(c, 0, z0), path.xyz(c, out, z0), path.xyz(a, out, z0))
        else:
            part.face(mat, path.xyz(a, out, z1), path.xyz(c, out, z1), path.xyz(c, 0, z1), path.xyz(a, 0, z1))
        s = b
    return got


def plainer(k, seed, high, long, rows=()):
    """Quiet field for the walls that no photo shows: dull wash with streaks below `high`, about `long` metres."""
    w = k.weather
    wash, m = between(w, "d9c48f", "b6a578", "989070", "79765f", "57554a", "3a3934"), w.mottle
    slow, streak, hair, grain, runs = m(seed, 1.6, 1.4*long, 2), m(seed+2, .5, 1.3*long, 2), m(seed+4, .2, long, 1), m(seed+6, .3, .4, 1), water(k, 0, seed+8, rows)
    return lambda s, z: wash(.42+.12*slow(s, z)+.09*streak(s, z)+.06*grain(s, z)+.25*w.clip(hair(s, z)-(high-z)/long)+.35*runs(s, z))


def returned(k, wall, path, front, z, join, i):
    """Wall behind the free corner, along the gap beside the theatre. No photo shows it, so it stays plain."""
    w, low, top, last = k.weather, front["cornice"][0], front["plinth"], i == 1
    end = path.length
    field = plainer(k, 90+i, low, 1.6, [(-end*f, a, low+.1, .6, 1.) for f, a in ((.1, .2), (.27, .3), (.5, .22), (.68, .34), (.88, .2))])
    ring = [(0, top-.03), (end, top-.03), (end, low+.02), (0, low+.02)]
    near = plaster(k, wall.near("return"), path, [ring], lambda s, h: (.15, .24) if h < 2.8 else (.26, .5), field, .012, 98+i)
    plaster(k, wall.mid("return"), path, [ring], lambda s, h: (.7, 1.), blur(w, field, .7, 1.), .006, 96+i, grit=0.)
    k.quad(wall.far("return"), nearest(k, paints(k))(near.mean())[0], path, 0, end, top-.03, low+.02)
    crown(k, wall, path, front, plainer(k, 93+4*i, front["coping"][0], .8), 95+4*i, .24, .45, .004*(i+1))
    course(k, wall, path, front, join if last else 0, "npndP", 97+i, False)
    # The plinth runs a little way into the theatre wall and stands in blocks like the one of the front.
    a, b = 0 if last else -.08, end+(W["out"]*join if last else 0)
    k.slab(wall.far("plinth"), stony(k)(k.weather.linear("4d443c"))[0], path, a, b, 0, top-.012, 0, W["out"]-.012, back=False, bottom=False)
    stones(k, wall.near("plinth"), None, path, a, b, z.brick-.05, top, W["out"], 44+i, "nPnhnpn", (.4, .8), None)


def deck(k, wall, trim, lights, path, front, z):
    """White side towards the promenade, with two framed recesses for lamps, and the top of the coping."""
    w, foot, top, end = k.weather, *front["coping"], path.length
    inner = k.Line(path.xy(end, -W["thick"]), path.xy(0, -W["thick"]))
    # Two recesses show in the photos, one vault apart.
    spots, half, h0, h1 = [(0, front["firstDoor"]+front["doorPitch"]*i) for i in (2, 3)], .15, 6.2, 6.5
    holes = [[(s-half, h0), (s-half, h1), (s+half, h1), (s+half, h0)] for _, s in spots]
    big, streak, dirt = w.mottle(101, 1.7, .8, 2), w.mottle(103, .25, 2., 1), w.mottle(109, .9, .35, 2)
    ring = [(0, z.deck-.12), (end, z.deck-.12), (end, foot), (0, foot)]
    near = plaster(k, wall.near("deck face"), inner, [ring, *holes], lambda s, h: (.45, .28), lambda s, h: w.WHITE(
        .1+.04*big(s, h)+.16*w.clip(1.4-(h-z.deck)/.14+.8*dirt(s, h))+.1*w.clip(streak(s, h)-.3-(foot-h))), .012, 102, grit=.02)
    for part, cell, lift in ((wall.mid("deck face"), 4., .005), (wall.far("deck face"), 12., 0.)):
        w.skin(part, inner, z.deck-.12, foot, w.WHITE, lambda s, h: near.mean(), openings=holes, cell=cell, lift=lift, seed=102, grain=.45, grit=0., match=near, calm=.7)
    w.skins(wall, "deck coping", inner, foot, top, *w.whitewash(103, foot-.3, top+.2, .4), (12., 4., 2.), d=W["lip"], seed=104)
    wall.far("coping").face("White shade", *(inner.xyz(s, d, foot) for s, d in ((0, 0), (end, 0), (end, W["lip"]), (0, W["lip"]))))
    big = w.mottle(105, 1.4, 1.4, 2)
    ring = [path.xy(s, d) for s, d in ((0, W["lip"]), (end, W["lip"]), (end, -W["thick"]-W["lip"]), (0, -W["thick"]-W["lip"]))]
    w.floors(wall, "coping top", ring, top-.01, w.WHITE, w.coats((w.WHITE, lambda x, y: .06+.08*big(x, y))), cells=(14., 5., 1.1), seed=106)
    for part, s, flip in ((wall.far("coping"), 0, False), (wall.far("coping"), end, True)):
        for a, b, lo, hi in ((-W["thick"], -.02, front["cornice"][1]-.02, foot), (-W["thick"]-W["lip"], W["lip"], foot, top-.01)):
            f = [path.xyz(s, a, lo), path.xyz(s, b, lo), path.xyz(s, b, hi), path.xyz(s, a, hi)]
            part.face("White stain", *(f[::-1] if flip else f))
    for _, s in spots:
        q = lambda a, d, h: inner.xyz(s+a, d, h)
        box, back = trim.far("deck recesses"), -.17
        box.face("Riser", q(-half, back, h0), q(half, back, h0), q(half, back, h1), q(-half, back, h1))
        for (a, lo), (b, hi) in (((-half, h0), (half, h0)), ((half, h0), (half, h1)), ((half, h1), (-half, h1)), ((-half, h1), (-half, h0))):
            box.face("Stone dark", q(a, 0, lo), q(b, 0, hi), q(b, back, hi), q(a, back, lo))
        # Four slate strips round the hole, not quite square to each other.
        for a, b, lo, hi, mat in ((-.25, .235, h1, h1+.085, "Riser"), (-.23, .25, h0-.09, h0, "Stone dark"), (-.24, -half, h0, h1, "Stone dark"), (half, .24, h0, h1, "Riser")):
            k.slab(trim.mid("deck recesses"), mat, inner, s+a, s+b, lo, hi, 0, .022, back=False)
        k.lathe(lights.near("deck lamps"), "Lantern", q(-.02, -.1, 0)[:2], h0, [(.05, .01), (.06, .05), (.035, .13), (0, .15)], 6)


# Doors.
def circle(o):
    """Radius, centre height and half angle of the segmental arch."""
    r = (o.w**2/4+o.rise**2)/(2*o.rise)
    return r, o.spring+o.rise-r, asin(o.w/2/r)


def surround(k, wall, step, path, o, plan, door, seed, z):
    """Jamb blocks that turn into the reveal, two skewbacks and five arch stones, each with its own colours."""
    rng, flat, cut, near = random.Random(seed), wall.far("surround"), wall.mid("surround"), wall.near("hewn stone")
    half, side, skew, (r, zc, lean) = o.w/2, plan["width"]/2+W["ledge"], plan["jambTop"], circle(o)
    jamb, deep = plan["width"]/2-half, W["glass"]-.03
    arc = lambda a, q: (q*sin(a), zc+q*cos(a))
    rim = lambda x: zc+sqrt((r+W["ring"])**2-x*x)
    p = lambda x, d, h: path.xyz(o.s+x, d, h)
    here, fine = SimpleNamespace(xyz=p), seed < 44
    calm = 1. if fine else .5
    cell, spare = ((.105, .07), (.24, .1)) if fine else ((.26, .07), (.42, .1))

    def stone(letter, ring, out, back):
        """Worn front, then a plain block of the same mean colour behind it with the edges named in `back`, each to its depth."""
        nonlocal seed
        seed += 100
        rgb = hewn(k, near, here, ring, out+.005, rock(k, letter, seed, calm), cell, seed)
        name = stony(k)(rgb)[0]
        cut.face(name, *(p(x, out, h) for x, h in ring))
        for i, d in back.items():
            (a, h), (b, q) = ring[i], ring[(i+1) % len(ring)]
            (cut if d else wall.near("surround")).face(stony(k)([v*(.8 if d else .9) for v in rgb])[0], p(a, d, h), p(b, d, q), p(b, out, q), p(a, out, h))
        return rgb

    for sign, row in ((-1, door[1]), (1, door[2])):
        h, got, inner = (skew-o.z)/len(row), [], sign*(half-.01)
        for i, c in enumerate(row):
            hi, lo = skew-h*i-.003, skew-h*(i+1)+.003
            a, b = sorted((inner, sign*(half+jamb+rng.uniform(-.02, .015))))
            out = W["proud"]+rng.uniform(-.006, .006)
            got.append(stone(c, [(a, lo), (b, lo), (b, hi), (a, hi)], out, {1: deep if sign < 0 else 0, 3: 0 if sign < 0 else deep}))
            # The same block, seen from inside the doorway.
            q = [path.xy(o.s+inner, e) for e in ((out, deep) if sign < 0 else (deep, out))]
            turn = k.Line(*q)
            if door[0] != "studded":
                hewn(k, near, turn, [(0, lo), (turn.length, lo), (turn.length, hi), (0, hi)], .005, rock(k, c, seed+50, calm), spare, seed+50)
        a, b = sorted((sign*half, sign*(half+jamb)))
        flat.face(stony(k)(average(got))[0], p(a, .018, o.z), p(b, .018, o.z), p(b, .018, skew), p(a, .018, skew))
        q = arc(sign*lean, r+W["ring"])
        ring = [(sign*side, skew+.003), (sign*side, rim(side)), q, (inner, o.spring), (inner, skew+.003)]
        rgb = stone(door[3][0 if sign < 0 else -1], ring if sign > 0 else ring[::-1], W["proud"]+.012, {0: 0, 1: 0, 3: deep, 4: 0} if sign > 0 else {0: deep, 2: 0, 3: 0, 4: 0})
        far = [(sign*side, skew), (sign*side, rim(side)-.02), q, (sign*half, o.spring), (sign*half, skew)]
        flat.face(stony(k)(rgb)[0], *(p(x, .018, h) for x, h in (far if sign > 0 else far[::-1])))
    angles = [-lean+2*lean*i/5 for i in range(6)]
    for c, a, b in zip(door[3][1:], angles, angles[1:]):
        u, v = a+.002, b-.002
        m, low, top = (u+v)/2, r-.01, r+W["ring"]+rng.uniform(-.014, .012)
        rgb = stone(c, [arc(u, low), arc(m, low), arc(v, low), arc(v, top), arc(m, top), arc(u, top)], W["proud"]+rng.uniform(-.004, .01), {0: deep, 1: deep, 3: 0, 4: 0})
        flat.face(stony(k)(rgb)[0], *(p(x, .018, h) for x, h in (arc(a, r), arc(b, r), arc(b, r+W["ring"]), arc(a, r+W["ring"]))))
    # One long step, worn hollow, with lichen and grass at its foot.
    a, b, d, far, new = -half-jamb-.02, half+jamb+.02, W["step"], step.far("thresholds"), step.near("thresholds")
    front, tread = here, SimpleNamespace(xyz=lambda s, e, h: p(s, -h, o.z+e))
    cuts, got = [a, a+rng.uniform(.8, 1.4), b], []
    for i, (u, v) in enumerate(zip(cuts, cuts[1:])):
        for way, lo, hi, e in ((front, z.brick, o.z-.012, d), (tread, -d+.006, -.04, 0)):
            got.append(hewn(k, new, way, [(u+.003, lo), (v-.003, lo), (v-.003, hi), (u+.003, hi)], e+.004, rock(k, "aA"[way is tread], seed+7+i), (.17, .07), seed+7+i, .012))
    riser, top = (stony(k)(average(got[i::2]))[0] for i in (0, 1))
    k.slab(far, riser, path, o.s+a, o.s+b, 0, o.z, 0, d, top=top, back=False, bottom=False)
    far.face(top, p(-half, 0, o.z), p(half, 0, o.z), p(half, -W["reveal"], o.z), p(-half, -W["reveal"], o.z))


def leaf(k, trim, lights, path, o, door, rng):
    """Studded timber on the first door, plate glass on the others."""
    half, p = o.w/2, lambda x, d, h: path.xyz(o.s+x, d, h)
    if door[0] == "studded":
        studded(k, trim, path, o, rng)
        return
    d, head, mid, near = W["glass"], 2.94, trim.mid("frames"), trim.near("frames")
    # Plate glass has no frame. Its edges, patch fittings, handles and metal foot tell it from an open door.
    k.quad(mid, "Iron light", path, o.s-half, o.s+half, head-.006, head+.006, d)
    k.quad(mid, "Iron light", path, o.s-half, o.s+half, head+.006, head-.006, d-.01)
    for x in (0, -half+.05):
        k.box(near, "White", p(x, d, 0)[:2], degrees(atan2(path.u[1], path.u[0])), (.1, .03), head-.04, head+.04)
    for sign, angle in ((-1, door[4][0]), (1, door[4][1])):
        c, q, w = cos(radians(angle)), sin(radians(angle)), half-.015
        u = lambda a, out=0.: (sign*(half-.01-a*c)-sign*out*q, d-a*q+out*c)

        def bay(part, mat, a, b, lo, hi, out):
            """A plate on the leaf, on both sides if it stands open."""
            for e, turned in ((out, sign > 0), (-out, sign < 0))[:2 if angle else 1]:
                f = [p(*u(a, e), lo), p(*u(b, e), lo), p(*u(b, e), hi), p(*u(a, e), hi)]
                part.face(mat, *(f[::-1] if turned else f))
        bay(mid, "Trim grey", 0, w, o.z+.008, o.z+.085, .02)
        bay(near, "Iron light", w-.008, w, o.z+.085, head-.01, .004)
        for a in (w-.1, w-.06):
            bay(near, "Iron light", a-.02, a+.02, 1.35, 1.75, .012)
        for h in (1.4, 1.7):
            k.rod(near, "Trim grey", p(*u(w-.08, -.05), h), p(*u(w-.08, .05), h), .017, 4, caps=False)
        k.rod(near, "Trim grey", p(*u(w-.08, .055), 1.36), p(*u(w-.08, .055), 1.74), .012, 4)
        if angle:
            # An open pane shows its dark face at a slant.
            bay(mid, "Glass dark", 0, w, o.z+.085, head-.02, .003)
    near.face("White", *(p(x, d+.012, h) for x, h in ((.03, 1.86), (.21, 1.86), (.21, 1.92), (.03, 1.92))))
    # A pair of small spotlights hangs under the arch stones.
    for x in (-.1, .09):
        crown = o.top(o.s+x)
        k.rod(lights.near("spots"), "Iron", p(x*.4, -.28, crown), p(x, -.28, crown-.1), .012, 3, caps=False)
        k.rod(lights.near("spots"), "White shade", p(x, -.28, crown-.09), p(x*1.7, -.22, crown-.23), .028, 5, .066, caps=False)


def studded(k, trim, path, o, rng):
    """Two leaves of four planks. Rain has bleached the lower half to grey."""
    w, half, d = k.weather, o.w/2, W["timber"]
    p = lambda x, q, h: path.xyz(o.s+x, q, h)
    face = [(x-o.s, h) for x, h in o.outline()]
    grain, blot, edge, pick = w.mottle(5, .045, 1.1, 2), w.mottle(8, .5, .5, 2), -half+.05, stony(k)
    wide = (o.w-.1)/8
    board = [rng.uniform(-.05, .05) for _ in range(8)]

    def wood(s, h):
        x = s-o.s
        i = min(7, max(0, int((x-edge)/wide)))
        grey = w.clip((2.1-h)/1.3+.4*grain(s*1.7, h)+.35*blot(s, h))
        return w.mix(w.ROCK(.3+board[i]+.1*grain(s, h)), w.linear("7d6e62"), .6*grey)
    trim.far("leaves").face(pick(wood(o.s+.1, 2.1))[0], *(p(x, d, h) for x, h in [face[0], face[-1], *face[-2:0:-1]]))
    for i in range(8):
        a, b = edge+wide*i+.004, edge+wide*(i+1)-.004
        lid = lambda s: o.top(s)-.03
        tones = [pick(wood(o.s+(a+b)/2, h))[0] for h in (1.1, 1.9, 2.9)]
        for mat, lo, hi in zip(tones, (o.z+.1, 1.5, 2.35), (1.5, 2.35, None)):
            trim.mid("planks").face(mat, p(a, d+.03, lo), p(b, d+.03, lo), p(b, d+.03, hi or lid(o.s+b)), p(a, d+.03, hi or lid(o.s+a)))
        # Close up each plank splits along its grain, and the grey climbs higher in some of the splits.
        split = [a+(b-a)*f for f in (0, rng.uniform(.25, .45), rng.uniform(.6, .8), 1)]
        for u, v in zip(split, split[1:]):
            h, slant = o.z+.1, 0.
            while h < lid(o.s+v):
                q, lean = h+rng.uniform(.35, .7), rng.uniform(-.09, .09)
                if q > lid(o.s+v)-.3:
                    q, lean = lid(o.s+u), lid(o.s+v)-lid(o.s+u)
                trim.near("planks").face(pick(wood(o.s+(u+v)/2, (h+q)/2))[0], p(u, d+.035, h), p(v, d+.035, h+slant), p(v, d+.035, q+lean), p(u, d+.035, q))
                h, slant = (q, lean) if q < lid(o.s+u)-1e-6 else (9., 0.)
        if i % 4:
            trim.near("planks").face("Timber black", p(a-.007, d+.044, o.z+.1), p(a+.001, d+.044, o.z+.1), p(a, d+.044, lid(o.s+a)-.01), p(a-.006, d+.044, lid(o.s+a)-.01))
    for a, b in ((edge, -.008), (.008, -edge)):
        trim.mid("planks").face("Trim grey", p(a, d+.042, o.z+.015), p(b, d+.042, o.z+.015), p(b, d+.042, o.z+.1), p(a, d+.042, o.z+.1))
    trim.near("planks").face("Timber black", p(-.006, d+.046, o.z+.1), p(.006, d+.046, o.z+.1), p(.004, d+.046, o.spring+o.rise-.04), p(-.004, d+.046, o.spring+o.rise-.04))

    def stud(x, h):
        c, q = p(x, d+.07, h), .021
        ring = [p(x-q, d+.04, h), p(x, d+.04, h-q), p(x+q, d+.04, h), p(x, d+.04, h+q)]
        for a, b in zip(ring, ring[1:]+ring[:1]):
            trim.near("studs").face("Iron", a, b, c)
    for i in range(24):
        for x in (-.085, .085):
            stud(x, o.z+.2+i*.117)
    for h in (o.z+.15, 1.62, 2.52, 3.3):
        for i in range(16):
            x = edge+wide*(i//2+(.27 if i % 2 == 0 else .73))
            if abs(x) > .11:
                stud(x, h)
    k.rod(trim.near("studs"), "Iron", p(-.16, d+.07, 1.6), p(.12, d+.07, 1.6), .02, 4)
    k.rod(trim.near("studs"), "Ochre dull", p(.08, d+.085, 1.48), p(.08, d+.085, 1.57), .03, 5)


def room(k, trim, lights, path, o, kind, rng):
    """Barrel vault behind the door, dim, with a few plain furnishings."""
    half, d0, floor_ = W["room"]/2, -W["reveal"], o.z
    d1 = d0-W["depth"]
    p = lambda x, d, h: path.xyz(o.s+x, d, h)
    shell, near = trim.far("rooms"), trim.near("rooms")
    side, roof, back = {"gallery": ("Timber black", "Riser", "Riser"), "tables": ("Riser", "Timber black", "Riser")}[kind]
    # The far level keeps a plain dark box. The vault appears inside it from the middle level.
    g, top = half+.03, W["roomCrown"]+.03
    for mat, a, h, b, q in ((side, -g, floor_, -g, top), (roof, -g, top, g, top), (side, g, top, g, floor_), ("Seawall dark", g, floor_, -g, floor_)):
        shell.face(mat, p(a, d0, h), p(a, d1, h), p(b, d1, q), p(b, d0, q))
    shell.face(back, p(-g, d1, floor_), p(g, d1, floor_), p(g, d1, top), p(-g, d1, top))
    ring = [(-half*cos(pi*i/6), W["roomSpring"]+(W["roomCrown"]-W["roomSpring"])*sin(pi*i/6)) for i in range(7)]
    for (a, h), (b, q) in zip(ring, ring[1:]):
        trim.mid("vaults").face(roof, p(a, d0, h), p(a, d1+.01, h), p(b, d1+.01, q), p(b, d0, q))
    plate = lambda mat, a, b, lo, hi, out: near.face(mat, p(a, d1+out, lo), p(b, d1+out, lo), p(b, d1+out, hi), p(a, d1+out, hi))
    if kind == "gallery":
        for i in range(3):
            a, w, h = -1.75+1.2*i+rng.uniform(-.1, .1), rng.uniform(.6, .95), rng.uniform(.6, 1.1)
            plate("Bark", a-.05, a+w+.05, 1.75, 1.85+h, .02)
            plate(rng.choice(("Ochre grey", "Seawall light", "Glass blue", "Stone tan")), a, a+w, 1.8, 1.8+h, .03)
        k.box(near, "Seawall light", p(.4, -3.1, 0)[:2], 70, (.4, .4), floor_, 1.6)
        k.lathe(near, "Stone red", p(.4, -3.1, 0)[:2], 1.6, [(.1, 0), (.17, .18), (.08, .34), (.11, .42)], 5)
    else:
        table(k, near, near, p(-.35, -2.2, 0)[:2], floor_, rng.uniform(0, 90), 1, "Seawall light", "Bark")
        plate("Seawall light", -.5, .6, 1.9, 2.7, .03)
    x = rng.uniform(.2, .5)
    k.rod(lights.near("rooms"), "Iron", p(x, d0-1.6, W["roomCrown"]-.05), p(x, d0-1.6, 2.98), .01, 3, caps=False)
    k.lathe(lights.near("rooms"), "Lantern", p(x, d0-1.6, 0)[:2], 2.79, [(.12, 0), (.04, .2)], 5, cap=False)


def signs(k, trim, path, front):
    """Blank bronze plate beside the first door, and blank oval sign."""
    end, (a, b), (lo, hi) = path.length, front["plate"]["s"], front["plate"]["z"]
    far, near = trim.far("plate"), trim.near("plate")
    k.slab(far, "Plaque dark", path, end-b, end-a, lo, hi, 0, .04, back=False)
    for s0, s1, z0, z1 in ((a, b, lo, lo+.02), (a, b, hi-.02, hi), (a, a+.02, lo+.02, hi-.02), (b-.02, b, lo+.02, hi-.02)):
        k.quad(near, "Bronze", path, end-s1, end-s0, z0, z1, .046)
    for s in (a+.045, b-.045):
        for h in (lo+.045, hi-.045):
            k.rod(near, "Aqua metal", path.xyz(end-s, .035, h), path.xyz(end-s, .052, h), .012, 5)
    s, (lo, hi), n = end-front["sign"]["s"], front["sign"]["z"], 14
    h, rz = (lo+hi)/2, (hi-lo)/2
    at = lambda f, d, i: path.xyz(s+f*1.94*rz*cos(tau*i/n), d, h+f*rz*sin(tau*i/n))
    sign = trim.far("oval sign")
    sign.face("Rock dark", *(at(1, .33, i) for i in range(n)))
    for i in range(n):
        sign.face("Lime grey", at(1, 0, i), at(1, 0, i+1), at(1, .33, i+1), at(1, .33, i))
        trim.near("oval sign").face("Riser", at(1, .336, i), at(1, .336, i+1), at(.95, .336, i+1), at(.95, .336, i))
        trim.near("oval sign").face("Rock dark", at(.94, .336, i), at(.94, .336, i+1), at(0, .338, 0))


# Plants.
def tub(k, part, p, z, r, tall, mats, angle=0., n=4):
    """Tapered pot with a rim, square or round. mats are its finishes in turn. Returns the height of the soil."""
    turned = radians(angle)+pi/n
    ring = lambda q, h: [(p[0]+q*cos(turned+tau*i/n), p[1]+q*sin(turned+tau*i/n), z+h) for i in range(n)]
    rows = [ring(r*.72, 0), ring(r*.97, tall-.05), ring(r*1.05, tall-.05), ring(r*1.05, tall), ring(r*.92, tall)]
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i+1) % n
            part.face(mats[i % len(mats)], a[i], a[j], b[j], b[i])
    part.face("Soil", *ring(r*.95, tall-.03))
    return z+tall-.04


def frond(k, crop, family, base, a, up, length, rng, light, pairs, droop, leaflet):
    """Feather leaf: an arched rib with narrow leaflets, each folded along its middle. One leaflet in three shows from the middle level on."""
    f, d, rib = k.flora, (cos(a), sin(a)), [base]
    for j in range(6):
        e = up-droop*2.3*(j/5)**1.2
        rib.append(f.add(rib[-1], (d[0]*cos(e), d[1]*cos(e), sin(e)), length/6))
    at = lambda x: f.mix(rib[min(5, int(x*6))], rib[min(5, int(x*6))+1], x*6-min(5, int(x*6)))
    f.twig(crop, 1, f.tone(family, light+.1), rib[0], rib[4], .02)
    f.limb(crop, 2, family, [rib[0], rib[4]], length*.009, .002, 3, rng, light+.15)
    for j in range(pairs):
        for side in (-1, 1):
            x = .2+.8*(j+.5+.2*side)/pairs
            q, ahead = at(x), f.unit(f.add(at(min(1, x+.05)), at(x-.05), -1))
            flat, wide = f.unit(f.add((-d[1]*side, d[0]*side, 0), ahead, .55+.9*x)), j % 3 == 1
            long, t = length*leaflet*sin(pi*(.2+.7*x))**.6*rng.uniform(.85, 1.1), light+rng.uniform(-.15, .15)
            tip = f.add(f.add(q, flat, long), (0, 0, 1), long*(.16-.5*rng.random()))
            heart, across = f.add(f.mix(q, tip, .36), (0, 0, 1), long*.06), f.unit(f.cross((0, 0, 1), flat))
            w = .023 if wide else .016
            for h, shade in ((w, .07), (-w, -.07)):
                pts = [q, f.add(heart, across, h), tip]
                crop.face(1 if wide else 2, f.tone(family, t+shade), *(pts[::-1] if h > 0 else pts))


def palm(k, green, p, z, h, seed, pot, r, tall, fronds, trunk=0., angle=0.):
    """Palm in a pot: a clump of canes that starts at the rim of a round pot, or a crown on a grey trunk in a square tub."""
    f, rng, mid, near = k.flora, random.Random(seed), green.mid("palms"), green.near("palms")
    foot = tub(k, green.mid("pots"), p, z, r, tall, pot, angle, 4 if trunk else 8)
    crop, hub, reach = f.Crop(None, mid, near), foot+trunk, h-tall-trunk
    if trunk:
        f.limb(crop, 1, "Pale bark", [(*p, foot), (*p, foot+.12), (*p, hub-.2)], .06, .033, 5, rng, .35)
        f.limb(crop, 1, "Palm leaf", [(*p, hub-.22), (*p, hub+.05)], .036, .022, 5, rng, .45)
    for i in range(fronds):
        low, a = i/(fronds-1), 2.39996*i+seed
        up, long = (1.3-1.05*low, 1.3-.2*low) if trunk else (1.5-.95*low, 1.05-.45*low)
        frond(k, crop, "Hedge leaf" if i % 2 else "Palm leaf", (p[0]+(.02 if trunk else .09)*cos(a), p[1]+(.02 if trunk else .09)*sin(a), hub), a, up+rng.uniform(-.08, .08),
              reach*long*rng.uniform(.9, 1.05), rng, .55-.32*low, 13, .62 if trunk else .4, .33 if trunk else .4)
    crop.plant(foot, z+h)
    # Seedlings and dead leaf bases fill the pot.
    k.leaves(near, [f.tone("Hedge leaf", .1), f.tone("Hedge leaf", .3), f.tone("Golden leaf", .3)], (*p, foot+.07), (.62*r, .62*r, .1), 18, rng, .08)


def bush(k, green, p, z, h, seed, pot, r, tall, n, density=.9, angle=0.):
    """Potted shrub."""
    foot = tub(k, green.mid("pots"), p, z, r, tall, pot, angle, n)
    k.flora.shrub(None, green.mid("shrubs"), green.near("shrubs"), p, foot, r*1.35, h-foot+z, seed, density, "Clipped leaf" if seed % 2 else "Hedge leaf")


WHITE_POT, CLAY_POT, IRON_POT = ("White", "White shade"), ("Terracotta", "Clay orange"), ("Green iron", "Green iron")


def planting(k, green, path, doors, front, z):
    """Pots where the photos show them, weeds on the cornice and in the joints, creeper on the parapet."""
    f, end, ground = k.flora, path.length, z.brick
    out = degrees(atan2(path.u[1], path.u[0]))
    at = lambda t, d: path.xy(end-t, d)
    # Arecas stand low and full in round pots by the first galleries.
    palm(k, green, at(11.7, .6), ground, 1.8, 1, WHITE_POT, .25, .42, 20)
    palm(k, green, at(18.75, .62), ground, 1.85, 4, CLAY_POT, .24, .38, 16)
    bush(k, green, at(14.75, .5), ground, .85, 7, CLAY_POT, .22, .3, 8, 1.4)
    # A row of palms in square tubs crosses the walk north of the fourth door.
    for i, (t, d, h) in enumerate(((25., .85, 2.2), (24.95, 2.3, 2.4), (25.05, 3.75, 2.25))):
        palm(k, green, at(t, d), ground, h, 10+i, WHITE_POT, .36, .42, 8, .95, out+4*(i-1))
    bush(k, green, at(26., 1.4), ground, 1.3, 17, WHITE_POT, .3, .4, 4, angle=out+8)
    for t, d, h, r in ((34.55, .75, 2.2, .36), (45.2, .95, 2.9, .42)):
        palm(k, green, at(t, d), ground, h, 20+int(t), IRON_POT, r, r+.08, 9, h*.45, out)
    bush(k, green, at(46.2, 1.5), ground, 1.5, 28, IRON_POT, .38, .44, 4, angle=out)
    rng, tufts, high, half = random.Random(1673), green.near("weeds"), front["cornice"][1], front["surround"]["width"]/2+.2
    for _ in range(16):
        # Ferns root along the cornice, most of all to the north.
        t = end*rng.random()**.75
        k.leaves(tufts, [f.tone("Hedge leaf", x) for x in (.25, .45, .6, .75)], (*at(t, .08), high+.03), (rng.uniform(.12, .3), .1, rng.uniform(.08, .22)), 8, rng, .15, -.3)
    for i in range(11):
        t = rng.uniform(.4, end-.6)
        if all(abs(end-t-o.s) > half for o in doors):
            f.tuft(tufts, at(t, W["foot"]+.05), ground, rng.uniform(.1, .22), 50+i, 5)
    for t, h, r, y, n in ((26.3, 6., .45, 1.3, 14), (30.6, 5.95, .3, .4, 4), (46.1, 6.3, .5, .9, 8)):
        # Creeper hangs flat against the parapet, thinner towards its foot.
        for i in range(n):
            x = (i+.5)/n
            p = at(t+rng.uniform(-r, r)*(1-.6*x), rng.uniform(.08, .15)), h+y*(.5-x)
            k.leaves(green.near("creeper"), [f.tone("Vine leaf", q) for q in (.25, .4, .55, .75)], (*p[0], p[1]), (.13, .13, .13), 11, rng, .13)


# Café.
def table(k, mid, near, p, z, turn, seats, cloth, frame):
    """Small square table under a cloth, with light chairs."""
    a = radians(turn)
    at = lambda x, y, h: (p[0]+x*cos(a)-y*sin(a), p[1]+x*sin(a)+y*cos(a), z+h)
    ring = [(-.38, -.38), (.38, -.38), (.38, .38), (-.38, .38)]
    mid.face(cloth, *(at(*q, .74) for q in ring))
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]+ring[:1]):
        near.face(cloth, at(x0, y0, .56), at((x0+x1)/2*1.03, (y0+y1)/2*1.03, .5), at(x1, y1, .56), at(x1, y1, .74), at(x0, y0, .74))
    k.rod(near, "Iron", at(0, 0, .02), at(0, 0, .72), .03, 4, caps=False)
    k.lathe(near, "Iron", p, z, [(.24, 0), (0, .06)], 6)
    for i in range(seats):
        b = a+tau*i/seats+pi/4*(seats == 2)
        c, q = cos(b), sin(b)
        on = lambda r, w, h: (p[0]+c*r-q*w, p[1]+q*r+c*w, z+h)
        seat = [on(r, w, .45) for r, w in ((.44, -.2), (.44, .2), (.84, .19), (.84, -.19))]
        mid.face(frame, *seat[::-1])
        near.face(frame, *((x, y, h-.025) for x, y, h in seat))
        for (u, v) in zip(seat, seat[1:]+seat[:1]):
            near.face(frame, (*v[:2], v[2]-.025), (*u[:2], u[2]-.025), u, v)
        # The back leans out in three slats between two posts.
        for lo, hi, part in ((.56, .68, near), (.72, .88, mid)):
            r0, r1 = .85+.12*(lo-.45), .85+.12*(hi-.45)
            slat = [on(r0, -.18, lo), on(r0, .18, lo), on(r1, .18, hi), on(r1, -.18, hi)]
            part.face(frame, *slat)
            part.face(frame, *(on(r+.012, w, h) for r, w, h in ((r0, .18, lo), (r0, -.18, lo), (r1, -.18, hi), (r1, .18, hi))))
        for r, w, h in ((.46, -.18, .44), (.46, .18, .44), (.83, -.185, .9), (.83, .185, .9)):
            lean = .05 if h > .5 else 0
            k.rod(near, frame, on(r, w, 0), on(r+lean, w, h), .014, 3, caps=False)


def umbrella(k, cafe, p, z, r, h, turn):
    """Market umbrella on eight ribs: the cloth sags between them and ends in a short valance."""
    lid, under, near = cafe.far("umbrellas"), cafe.mid("umbrellas"), cafe.near("umbrellas")
    rim, top, n = k.disc(p, r, 8, radians(turn)), (*p, z+h+.62), 8
    for i in range(n):
        q, s = rim[i], rim[(i+1) % n]
        lid.face("Canvas green", (*q, z+h), (*s, z+h), top)
        under.face("Leaf dark", (*s, z+h-.012), (*q, z+h-.012), (*p, z+h+.59))
        m = k.mix(q, s, .5)
        out = lambda o, f: k.mix(p, o, f)
        # Close up each panel shows its fold and a darker lower half.
        near.face("Canvas green", (*out(q, 1.004), z+h-.15), (*out(m, 1.004), z+h-.17), (*out(s, 1.004), z+h-.15), (*out(s, 1.004), z+h+.004), (*out(q, 1.004), z+h+.004))
        near.face("Green iron", (*out(q, .12), z+h+.5), (*out(q, .99), z+h+.012), (*out(q, .98), z+h+.034), (*out(q, .12), z+h+.56))
        near.face("Bark light", *((*out(k.mix(q, x, .015), f), z+h+.6*(1-f)-.03) for f, x in ((.98, s), (.98, rim[i-1]), (.1, q))))
    k.rod(under, "Bark light", (*p, z), (*p, z+h+.7), .03, 5)
    k.lathe(near, "Canvas green", p, z+h+.5, [(.3, 0), (0, .16)], 8, radians(turn))
    k.lathe(near, "Seawall light", p, z, [(.27, 0), (.27, .06), (.06, .1)], 6)


def terrace(k, cafe, path, z):
    """Navy canopy before the third and fourth doors, green umbrellas along the garden to the north."""
    rng, end = random.Random(1674), path.length
    at = lambda t, d: path.xy(end-t, d)
    canopy(k, cafe, path, z, end-23.4, end-14.7)
    for i, (t, d) in enumerate(((19.8, 3.7), (22., 2.3))):
        table(k, cafe.mid("tables"), cafe.near("tables"), at(t, d), z.brick, 25*i+8, 2+i, "Brick edge", "White")
    for i, (t, d, r) in enumerate(((28.2, 4.4, 1.45), (32.4, 4.1, 1.35), (36.9, 4.9, 1.45), (42., 4.4, 1.45))):
        umbrella(k, cafe, at(t, d), z.brick, r, 1.98+.08*(i % 2), 11*i)
        table(k, cafe.mid("tables"), cafe.near("tables"), at(t, d), z.brick, rng.uniform(0, 60), 2+i % 2, ("Brick edge", "White shade")[i % 2], "White" if i % 3 else "White shade")


def canopy(k, cafe, path, z, s0, s1, d0=.75, d1=5.7):
    """Hipped navy tent on thin posts. The cloth sags a little between its seams and ends in white-edged scallops."""
    eave, ridge, mid, run = z.brick+2.3, z.brick+3.55, (d0+d1)/2, 2.5
    p = lambda q, h: path.xyz(*q, h)
    a, b, c, d = (s0, d0), (s0, d1), (s1, d1), (s1, d0)
    e, f = (s0+run, mid), (s1-run, mid)
    mats = "Canopy navy", "Awning navy"
    for low, high, n in (((b, c), (e, f), 6), ((c, d), (f, f), 4), ((d, a), (f, e), 6), ((a, b), (e, e), 4)):
        cafe.far("canopy").face("Canopy navy", *dict.fromkeys((p(low[0], eave), p(low[1], eave), p(high[1], ridge), p(high[0], ridge))))
        cafe.mid("canopy").face("Canopy navy", *dict.fromkeys((p(low[1], eave-.03), p(low[0], eave-.03), p(high[0], ridge-.04), p(high[1], ridge-.04))))
        for i in range(n):
            # Each width of cloth bellies between two seams, so the light breaks on it.
            q = lambda t, v: k.mix(p(k.mix(*low, t), eave), p(k.mix(*high, t), ridge), v)
            up = lambda t, v, lift: (lambda x: (*x[:2], x[2]+lift))(q(t, v))
            t0, t1 = i/n, (i+1)/n
            m = (t0+t1)/2
            rows = [(up(t0, v, .03), up(m, v, .008), up(t1, v, .03)) for v in ((0, .5, 1) if high[0] != high[1] else (0, .5, .999))]
            for lo, hi in zip(rows, rows[1:]):
                for j in (0, 1):
                    cafe.near("canopy").face(mats[(i+j) % 2 if i % 3 else 0], lo[j], lo[j+1], hi[j+1], hi[j])
    for g, h in ((b, c), (c, d), (d, a), (a, b)):
        n = round((abs(h[0]-g[0])+abs(h[1]-g[1]))/.6)
        nx, ny = (h[1]-g[1])/dist(g, h), (g[0]-h[0])/dist(g, h)
        away = lambda q, o: (q[0]+nx*o, q[1]+ny*o)
        cafe.mid("canopy").face("Awning navy", p(g, eave-.17), p(h, eave-.17), p(h, eave), p(g, eave))
        for i in range(n):
            u, v = away(k.mix(g, h, i/n), .008), away(k.mix(g, h, (i+1)/n), .008)
            w = k.mix(u, v, .5)
            cafe.near("canopy").face("Awning navy", p(u, eave-.17), p(w, eave-.235), p(v, eave-.17), p(v, eave+.006), p(u, eave+.006))
            for x, y, hx, hy in ((u, w, .17, .235), (w, v, .235, .17)):
                x, y = away(x, .006), away(y, .006)
                cafe.near("canopy").face("White", p(x, eave-hx-.014), p(y, eave-hy-.014), p(y, eave-hy+.008), p(x, eave-hx+.008))
    posts = [(s, q) for s in (s0+.08, (s0+s1)/2, s1-.08) for q in (d0+.08, d1-.08)]
    for q in posts:
        k.rod(cafe.mid("canopy"), "Trim grey", p(q, z.brick), p(q, eave+.02), .026, 5)
        k.lathe(cafe.near("canopy"), "Trim grey", p(q, 0)[:2], z.brick, [(.07, .004), (.03, .03)], 5, cap=False)
    for u, v in ((posts[0], posts[4]), (posts[1], posts[5]), (posts[0], posts[1]), (posts[2], posts[3]), (posts[4], posts[5])):
        k.rod(cafe.near("canopy"), "Trim grey", p(u, eave-.02), p(v, eave-.02), .02, 4, caps=False)


def gap(k, green, cafe, theatre, z):
    """Foot of the open gap: two grey condensers and pots against the theatre side."""
    side = k.Line(*map(tuple, theatre))
    turned = degrees(atan2(side.u[1], side.u[0]))
    for s in (9.3, 10.5):
        p, near = side.xy(s, .75), cafe.near("condensers")
        k.box(cafe.mid("condensers"), "Lime grey", p, turned, (.92, .36), z.brick+.1, z.brick+.92, "Trim grey")
        fan = k.Line(side.xy(s-.46, .93), side.xy(s+.46, .93))
        for r, mat, d in ((.32, "Iron light", .008), (.27, "Iron", .014), (.07, "Lime grey", .022)):
            near.face(mat, *(fan.xyz(.36+r*cos(tau*j/10), d, z.brick+.52+r*sin(tau*j/10)) for j in range(10)))
        for x in (.08, .84):
            k.slab(near, "Iron", fan, x-.03, x+.03, z.brick, z.brick+.1, -.34, -.02, back=False)
    palm(k, green, side.xy(7., 1.35), z.brick, 2.1, 41, WHITE_POT, .36, .42, 7, .8, turned)
    bush(k, green, side.xy(11.6, .8), z.brick, 1.6, 45, WHITE_POT, .33, .42, 4, angle=turned)
