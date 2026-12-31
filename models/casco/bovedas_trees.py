"""Trees and lamps of the plaza: six poincianas, the great fig and seven lamps. `leaf_cloud` serves other scenes too."""
# SPDX-License-Identifier: CC0-1.0
from math import cos, dist, radians, sin, sqrt, tau
import random

from bovedas_plaza import DIM, FIG, LAMPS, TREES, Site, bar

CROWNS = (2.7, 3.3), (2.5, 3.4), (2.8, 2.7), (3., 2.9), (2.9, 2.9), (2.5, 3.2)  # height of the fork and of the lowest leaves of each poinciana over the lawn


class Edited:
    """Passes a plant on to a part, face by face. `edit` returns the finish and points to draw, or None for no face."""
    def __init__(self, part, edit):
        self.part, self.edit = part, edit

    def face(self, mat, *q):
        if new := self.edit(mat, q):
            self.part.face(new[0], *new[1])


def spindle(crop, level, family, points, radii, sides, rng, light=.5, spin=0.):
    """Round stem through points with a radius at each one. A radius of 0 closes it."""
    f, rings, side = crop.flora, [], None
    for i, (p, r) in enumerate(zip(points, radii)):
        d = f.unit(f.add(points[min(i+1, len(points)-1)], points[max(i-1, 0)], -1))
        side = f.unit(f.add(side, d, -f.dot(side, d))) if side else f.square(d)[0]
        up = f.cross(d, side)
        rings.append([p] if r <= 0 else [f.add(f.add(p, side, r*cos(spin+tau*j/sides)), up, r*sin(spin+tau*j/sides)) for j in range(sides)])
    grain = [rng.uniform(-.1, .1) for _ in range(sides)]
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            k, mat = (j+1) % sides, f.tone(family, light+grain[j]+rng.uniform(-.03, .03))
            if len(b) == 1:
                crop.face(level, mat, a[j], a[k], b[0])
            else:
                crop.quad(level, mat, a[j], a[k], b[k], b[j])


# Leaves. A mass is (centre, half width, direction). light(point, normal, k) gives a tone; k is 0 at the heart of a mass, 1 at its tips.
def sheet(f, o, d, n, long, wide):
    """Corners of a flat leaf as a function of sixteenths of its length and eighths of its width. n is its upper side.

    Steps are whole hundredths of a millimetre and the normal sits in the middle of a rounding step of the export. The triangles
    of one leaf then share their corners in the file, which makes it a third smaller.
    """
    for i in range(60):
        side = f.cross(n, d)
        a, b = [round(x*long/16, 5) for x in d], [round(x*wide/8, 5) for x in side]
        m = f.unit(f.cross(a, b))
        if all(abs(x*1e4-round(x*1e4)) < .22 for x in m):
            break
        d = f.unit(f.add(d, n, 2.3e-4*(-1)**i))
        n = f.unit(f.add(n, side, 1.7e-4*(-1)**(i//2)))
    return lambda x, y: tuple(round(round(p, 5)+x*u+y*v, 5) for p, u, v in zip(o, a, b))


def kite(c, level, mat, o, d, n, long, wide):
    """Leaf with four corners, widest a little before its middle."""
    q = sheet(c.flora, o, d, n, long, wide)
    c.quad(level, mat, q(0, 0), q(7, -4), q(16, 0), q(7, 4))


def blade(c, level, mat, o, d, n, long, wide, turn=.4):
    """Leaf of one triangle: a long edge, and a third corner beside it at share `turn` of its length. n is its upper side."""
    f = c.flora
    side = f.add(f.add(o, d, turn*long), f.cross(n, d), wide)
    c.face(level, mat, o, f.add(o, d, long), side)


def frond(c, level, mat, o, d, n, long, wide, pairs):
    """Feather leaf: pairs of slender leaflets on both sides of a rib."""
    q, step = sheet(c.flora, o, d, n, long, wide), 16//pairs
    for i in range(pairs):
        a, w = i*step, round(4*(1-.5*(i/pairs)**2))
        b, tip = a+round(.75*step), min(17, a+round(1.8*step))
        c.face(level, mat, q(a, 0), q(tip, -w), q(b, 0))
        c.face(level, mat, q(a, 0), q(b, 0), q(tip, w))


def lump(f, o, r, flat, rng, rows=2, sides=4):
    """Triangles of a closed ragged body round o, 2*sides*(rows-1) of them, each with its normal."""
    turn, rings = rng.uniform(0, tau), []
    for i in range(rows+1):
        h, w, ring = -cos(i/rows*tau/2), sin(i/rows*tau/2), []
        for j in range(sides if 0 < i < rows else 1):
            a, k = turn+tau*(j+.5*(i % 2)+rng.uniform(-.2, .2))/sides, r*rng.uniform(.84, 1.14)
            side, lift = max(w, .4*rng.random()), rng.uniform(-.4, .4)/rows
            ring.append((o[0]+k*side*cos(a), o[1]+k*side*sin(a), o[2]+k*flat*(h+lift)))
        rings.append(ring)
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(sides):
            k = (j+1) % sides
            if len(a) == 1:
                facets = [(a[0], b[k], b[j])]
            elif len(b) == 1:
                facets = [(a[j], a[k], b[0])]
            elif i % 2:
                facets = [(a[j], a[k], b[j]), (a[k], b[k], b[j])]
            else:
                facets = [(a[j], b[k], b[j]), (a[j], a[k], b[k])]
            for q in facets:
                yield q, f.unit(f.cross(f.add(q[1], q[0], -1), f.add(q[2], q[0], -1)))


def gather(limbs, size, along):
    """Leaf masses on the outer share `along` of each limb. A limb is a list of points or (points, half width of its masses)."""
    out = []
    for limb in limbs:
        line, r = limb if isinstance(limb[1], (int, float)) else (limb, size)
        spans = [dist(a, b) for a, b in zip(line, line[1:])]
        left, total = sum(spans), sum(spans)
        while left > total*(1-along)-1e-6:
            i, s = 0, left
            while i < len(spans)-1 and s > spans[i]:
                s, i = s-spans[i], i+1
            a, b = line[i], line[i+1]
            out.append((tuple(x+(y-x)*s/spans[i] for x, y in zip(a, b)), r, tuple((y-x)/spans[i] for x, y in zip(a, b))))
            left -= 1.2*r
    return out


def glow(f, masses, seed, low=.05, high=.8):
    """Tone field of a crown: dark at the heart, on the lower sides and in patches, light at the tips above."""
    z0, z1 = min(o[2]-r for o, r, _ in masses), max(o[2]+r for o, r, _ in masses)

    def light(p, n, k):
        up, patch = (p[2]-z0)/(z1-z0), f.noise(p[0]*.6, p[1]*.6, p[2]*.8, seed)-.5
        return low+(high-low)*(.2*up+.36*k+.32*n[2]+.55*patch+.12)
    return light


def core(c, masses, family, light, rng, share=.6, flat=.8, fine=(6, 9)):
    """Heart of the masses. The far level draws it in the mean tone of the leaves. Close by, a dark ragged shell lies over it.

    fine is the number of rows and sides of that shell. Facets inside a neighbour are left out.
    """
    f = c.flora
    for o, r, _ in masses:
        for q, n in lump(f, o, share*r*1.25, flat, rng):
            c.face(0, f.tone(family, light(o, n, .6)), *q)
        near = [(b, share*v) for b, v, _ in masses if b != o and dist(b, o) < share*1.4*(r+v)]
        for q, n in lump(f, o, share*r*1.22, flat, rng, *fine):
            if not any(all((x-b[0])**2+(y-b[1])**2+((z-b[2])/flat)**2 < v*v for x, y, z in q) for b, v in near):
                c.face(2, f.tone(family, light(q[0], n, 0)-rng.uniform(.08, .2)), *q)


def leafage(c, masses, family, light, rng, count, leaf, flat=.8, droop=.3, tufts=9, blunt=False, far=0):
    """Broad leaves in sprigs of three over each mass, `count` leaves on one of half width 1.

    The middle level has `tufts` large ones and the far level `far`. Blunt leaves are single triangles that lie any way round.
    They cost half as much and suit a crown that nobody comes near.
    """
    f = c.flora
    for o, r, d in masses:
        for level, n, (long, wide), sprig in ((0, far, (1.1*r, .6*r), 1), (1, tufts, (.62*r, .38*r), 1), (2, round(count*r*r/3), leaf, 3)):
            turn = rng.uniform(0, tau)
            for i in range(n):
                h = 1-2*(i+.5)/n
                a, w, k = turn+i*2.39996, sqrt(1-h*h), rng.uniform(.62, 1.) if level == 2 else .5*level
                u = f.unit(f.add((w*cos(a), w*sin(a), h), d, .45))
                p = (o[0]+k*r*u[0], o[1]+k*r*u[1], o[2]+k*r*flat*u[2])
                for j in range(sprig):
                    e = f.unit((u[0]+rng.gauss(0, .7), u[1]+rng.gauss(0, .7), u[2]*.7-droop+rng.gauss(0, .5)))
                    up = .6*u[0]+rng.gauss(0, .35), .6*u[1]+rng.gauss(0, .35), .75
                    up, size = f.unit(f.add(up, e, -f.dot(up, e))), rng.uniform(.75, 1.2)
                    x = f.add(p, [rng.gauss(0, .35*long*max(0, level-1)) for _ in range(3)])
                    mat = f.tone(family, light(x, u, k)+rng.uniform(-.1, .1))
                    if level == 2 and not blunt:
                        kite(c, level, mat, x, e, up, long*size, wide*size)
                    else:
                        q = f.cross(up, e)
                        a, b = rng.uniform(.3, .7), rng.uniform(.6, 1.) if blunt else 1.
                        c.face(level, mat, f.add(x, q, -a*wide*size), f.add(f.add(x, e, long*size), q, (1-b)*wide), f.add(x, q, (1-a)*wide*size))


def ferns(c, masses, family, light, rng, shoots=5, count=7, leaf=(.7, .32), pairs=3, droop=.3, under=4, below=True):
    """Feather leaves on shoots that spread from each mass like the ribs of a fan. Returns the ends of the shoots.

    On each shoot `under` plain dark leaves close the crown. The middle level draws them alone, and the far level a long blade over a broad one.
    They lie below the fine leaves, or above them if below is False: do that for masses close over the heads of people.
    """
    f, ends = c.flora, []
    for o, r, d in masses:
        way, lean = f.unit((d[0], d[1], 0)), min(1., sqrt(d[0]*d[0]+d[1]*d[1]))
        for i in range(shoots):
            # Shoots turn away from the middle of the tree, the more so the farther out the mass lies.
            b = (tau*(i+rng.uniform(.2, .8))/shoots-tau/2)*(1-.35*lean)
            e = (way[0]*cos(b)-way[1]*sin(b), way[0]*sin(b)+way[1]*cos(b), 0)
            reach, lift, fall = r*rng.uniform(.85, 1.2), rng.uniform(-.2, .2)*r, d[2]*max(0, f.dot(e, way))
            rib = lambda g: f.add(f.add(o, e, reach*g), (0, 0, 1), lift+reach*(.25*g-(.25+droop)*g*g+fall*g))
            s, hue = (-e[1], e[0], 0), rng.uniform(-.06, .06)

            def tone(p, k):
                return f.tone(family, light(p, (0, 0, .5), k)+hue+rng.uniform(-.04, .04))

            def grow(level, g, v, low, long, wide, k, deep=0.):
                """One leaf at share g of the shoot, on side v of it. low is its fall."""
                p, q = rib(g), rib(g+.05)
                a = rng.uniform(.8, 1.25)*(1-.55*g**3)
                m = f.unit(f.add(f.add(tuple(x*cos(a) for x in f.unit(f.add(q, p, -1))), s, v*sin(a)), (0, 0, -1), low))
                up = rng.gauss(0, .2), rng.gauss(0, .2), 1
                up, p = f.unit(f.add(up, m, -f.dot(up, m))), f.add(p, (0, 0, -deep))
                if level == 1:
                    blade(c, level, tone(p, k), f.add(p, f.cross(up, m), -.4*wide), m, up, long, wide)
                elif pairs == 1:
                    p = f.add(p, (rng.gauss(0, .16), rng.gauss(0, .16), rng.gauss(0, .08)))
                    blade(c, 2, tone(p, k), p, m, up, long, wide, rng.uniform(.3, .6))
                else:
                    frond(c, 2, tone(p, k), p, m, up, long, wide, pairs)
            if below:
                # It slopes down, so that an eye at sea level sees its upper side too. Its wide end hides among the leaves.
                p = f.add(rib(.04), (0, 0, .15*r))
                c.face(0, tone(rib(.6), .1), f.add(p, s, -.2*r), f.add(rib(.95), (0, 0, -.22*r)), f.add(p, s, .2*r))
                # A broad dark one fills the crown from inside, so that the ground does not show through from afar.
                deep = lambda g, v: f.add(f.add(rib(g), s, v*r), (0, 0, -.1*r))
                c.face(0, tone(deep(.5, 0), -.3), deep(.05, 0), deep(.9, -.4), deep(.9, .4))
            for j in range(count):
                g, size = (j+.6)/count, rng.uniform(.8, 1.15)
                grow(2, g, 1 if j % 2 else -1, rng.uniform(.05, .5), leaf[0]*size, leaf[1]*size, .3+.7*g)
            long, wide, deep = (.46*r, .21*r, .3) if below else (.34*r, .16*r, -.3)
            for j in range(under):
                grow(1, .05+.8*j/under, 1 if j % 2 else -1, rng.uniform(.2, .8), long, wide, .1, deep*rng.uniform(.2, 1))
            ends.append((rib(.9), e))
    return ends


def leaf_cloud(parts, limbs, seed, *, flora, family="Fig leaf", form="leaf", size=1., along=.3, count=None, leaf=None, heart=.6,
               flat=.8, droop=.3, low=.05, high=.8):
    """Crown for a list of limbs, as a cloud of small leaves over dark hearts. See the task note leaf-cloud.md.

    parts is (far, mid, near); any of them may be None. form is "leaf" for broad leaves or "fern" for feather leaves.
    """
    c, rng = flora.Crop(*parts), random.Random(seed)
    c.flora, masses = flora, gather(limbs, size, along)
    light = glow(flora, masses, seed, low, high)
    if heart:
        core(c, masses, family, light, rng, heart, flat)
    if form == "leaf":
        leafage(c, masses, family, light, rng, count or 150, leaf or (.3, .14), flat, droop)
    else:
        ferns(c, masses, family, light, rng, count=count or 7, leaf=leaf or (.7, .32), droop=droop)
    c.faces = [q for q in c.faces if parts[q[0]]]
    c.plant()


# Trees.
def crop(s, parts, name):
    """Collector for one plant. It carries the planting helpers with it."""
    c = s.kit.flora.Crop(parts.far(name), parts.mid(name), parts.near(name))
    c.flora = s.kit.flora
    return c


def roots(c, level, family, q, z, a, r, reach, high, width, rng):
    """Surface root: a ridge that leaves the trunk at radius r and sinks into the ground."""
    turn, ridge, foot = rng.uniform(-.35, .35), [], []
    for t, w in ((0, 1.), (.4, .75), (1., .12)):
        e = a+turn*t
        x, y, h = q[0]+(r+reach*t)*cos(e), q[1]+(r+reach*t)*sin(e), z+high*(1-t)**1.6-.02*t
        ridge.append((x, y, h))
        foot.append([(x+v*width*w*sin(e), y-v*width*w*cos(e), z-.03 if t else z+.1*high) for v in (1, -1)])
    for i in (0, 1):
        for v, order in ((0, 1), (1, -1)):
            p = [foot[i][v], foot[i+1][v], ridge[i+1], ridge[i]]
            c.quad(level, c.flora.tone(family, rng.uniform(.35, .7)), *p[::order])


def flamboyant(s, P, q, h, r, deep, lean, bloom, fork, base, seed):
    """Royal poinciana: a leaning trunk, limbs that bend and fork, and feather leaves in layers from a level underside to a low dome."""
    c, f, rng, z = crop(s, P, "flamboyants"), s.kit.flora, random.Random(seed), s.lift(*q)
    way, off = radians(lean[0]), lean[1]
    stand = lambda t, g=1.: (q[0]+off*g*cos(way), q[1]+off*g*sin(way), z+t)
    top, (cx, cy, _) = stand(fork), stand(0, 1.7)
    rim = lambda a: r*(.84+.32*f.noise(1.5*cos(a)+9, 1.5*sin(a)+9, 0, seed))

    def at(a, t, up):
        """Point of the crown at angle a and share t of its radius. up is 0 on its underside and 1 on the dome."""
        dome = h-(h-base)*.62*t**2.4
        return cx+rim(a)*t*cos(a), cy+rim(a)*t*sin(a), z+base+(dome-base)*up

    # Wood: trunk, main limbs, then one bough to each leaf mass.
    big = .034*h+.05
    line = [stand(-.03, 0), stand(.3, .05), stand(.55*fork, .5), top]
    spindle(c, 0, "Pale bark", [line[0], top], [big, big*.8], 3, rng, .4)
    spindle(c, 1, "Pale bark", line+[stand(fork+.3, 1.05)], [big*1.3, big*1.02, big*.94, big*.9, 0], 6, rng, .42)
    spindle(c, 2, "Pale bark", f.curve(line, 2), [big*v for v in (1.6, 1.3, 1.14, 1.08, 1.06, 1.08, 1.2)], 10, rng, .42, .3)
    mains, turn, n = [], rng.uniform(0, tau), 6
    for i in range(n):
        a, steep = turn+tau*(i+rng.uniform(-.2, .2))/n, i % 3 == 0
        knees = [at(a+rng.uniform(-.25, .25), t*rng.uniform(.9, 1.1), up) for t, up in (((.12, .3), (.3, .66)) if steep else ((.26, .16), (.6, .36)))]
        start = f.add(top, (.4*big*cos(a), .4*big*sin(a), -.3 if steep else rng.uniform(-.6, -.2)))
        path = f.curve([start, f.add(f.mix(start, knees[0], .5), (0, 0, .08 if steep else -.12)), *knees], 2)
        path = [path[0]]+[f.add(p, [rng.gauss(0, .17) for _ in range(3)]) for p in path[1:]]
        size = big*rng.uniform(.46, .6)
        spindle(c, 1, "Pale bark", path[::2], [size*v for v in (1., .7, .4, 0)], 3, rng, .38)
        spindle(c, 2, "Pale bark", path, [size*v for v in (1.14, 1.02, .88, .74, .6, .46, .3)], 7, rng, .4)
        mains.append(path)
    masses, count = [], 16
    spots = [(.95*sqrt((i+.35)/count), i*2.39996+turn, rng.uniform(.78, .96)) for i in range(count)]
    spots += [(rng.uniform(.6, .88), tau*(i+rng.uniform(-.2, .2))/6+turn, rng.uniform(.02, .3)) for i in range(6)]
    if h > 8:
        spots += [(rng.uniform(.8, .95), tau*(i+.5+rng.uniform(-.2, .2))/8+turn, rng.uniform(.42, .62)) for i in range(8)]
    for t, a, up in spots:
        o, wide = at(a, t, up), r*rng.uniform(.27, .33)
        root = min((p for m in mains for p in m[2:]), key=lambda p: dist(p, o)+(2 if p[2] > o[2] else 0))
        bend = f.add(f.mix(root, o, .5), (rng.gauss(0, .15), rng.gauss(0, .15), -.12*dist(root, o)))
        path = f.curve([root, bend, f.add(o, (0, 0, -.1))], 2)
        spindle(c, 2, "Pale bark", path, [big*v for v in (.34, .3, .24, .17, .08)], 3, rng, .42)
        masses.append((o, wide, (t*cos(a), t*sin(a), -.3*t if up > .5 else -.1)))
    # The lowest leaves hang close to people and have their leaflets. Higher up each feather leaf is one narrow blade.
    light, ends = glow(f, masses, seed, 0, .84), []
    for low, count, leaf, pairs in ((False, 26, (.66, .22), 1), (True, 9, (.58, .27), 3)):
        some = [m for m, (_, _, up) in zip(masses, spots) if (up < .4) == low]
        ends += ferns(c, some, "Poinciana", light, rng, 5, count, leaf, pairs, .25, 4, not low)
    # Pale bare twigs hang over the sunny side of the domes, and red flowers sit in groups on the ends of outer shoots.
    for i in range(round(26*max(0, deep-.5)/.16)):
        a, v = radians(225)+rng.gauss(0, .9), rng.uniform(-.25, .25)
        path = [f.add(at(a+v*g, .42+.5*g, up), (rng.gauss(0, .12), rng.gauss(0, .12), rng.gauss(0, .06)))
                for g, up in ((0, .82), (.25, .8), (.5, .68), (.75, .52), (1, .38))]
        for a, b, w in zip(path, path[1:], (.07, .06, .045, .03)):
            d = f.unit(f.add(b, a, -1))
            kite(c, 2, f.tone("Pale bark", rng.uniform(.6, 1.)), a, d, f.unit(f.cross(f.cross(d, (0, 0, 1)), d)), 1.06*dist(a, b), w)
    rng.shuffle(ends)
    for p, e in [x for x in ends if (x[0][0]-cx)*x[1][0]+(x[0][1]-cy)*x[1][1] > .42*r][:round(38*bloom*r/5)]:
        for level, petals, size in ((1, 1, .2), (2, 13, .12)):
            for _ in range(petals):
                x, a = f.add(p, (rng.gauss(0, .17), rng.gauss(0, .17), .08+rng.gauss(0, .12))), rng.uniform(0, tau)
                c.face(level, f.tone("Flame", rng.uniform(.3, 1.)), *(f.add(x, (size*cos(a+u), size*sin(a+u), size*rng.uniform(-.6, .7))) for u in (0, 2.1, 4.2)))
    for i in range(7):
        roots(c, 2, "Pale bark", q, z, tau*(i+rng.uniform(-.25, .25))/7, big*1.05, big*rng.uniform(1.6, 3.), big*rng.uniform(.9, 1.5), big*.36, rng)
    c.plant()


def fig(s, P):
    """Great fig: a ribbed bole of fused stems, long bare limbs, hanging roots and a dark crown of separate masses."""
    c, f, rng, z = crop(s, P, "fig"), s.kit.flora, random.Random(68), s.brick
    p, (ox, oy), h, r = FIG["foot"], FIG["crown"], FIG["h"], FIG["r"]
    lobe = lambda x, y, v, a, b: ((ox+r*x, oy+r*y, z+h*v), (r*a, r*a, h*b))
    lobes = [lobe(-.4, .22, .6, .56, .2), lobe(.42, .16, .56, .55, .19), lobe(.02, -.52, .56, .58, .18), lobe(.02, .12, .78, .6, .2),
             lobe(-.62, -.2, .52, .36, .13), lobe(.04, -.84, .5, .36, .12), lobe(.3, .6, .53, .38, .14), lobe(.68, -.22, .53, .33, .13),
             lobe(-.2, .72, .55, .3, .12), lobe(-.3, -.12, .83, .34, .13), lobe(.35, -.1, .79, .36, .13)]

    def skin(bodies, apart, inset):
        """Points about `apart` metres from each other on the outside of a group of bodies (centre, half sizes), with their normals."""
        out = []
        for own in bodies:
            (x, y, v), (a, _, b) = own
            n = round(6*tau*a*(a+b)/apart**2)
            for i in range(n):
                g = 1-2*(i+.5)/n
                e, w = i*2.39996+x, sqrt(1-g*g)
                d = f.unit((w*cos(e)/a, w*sin(e)/a, g/b))
                q = f.add((x+a*w*cos(e), y+a*w*sin(e), v+b*g), d, -min(inset, .7*min(a, b)))
                if all(sum(((m-k)/u)**2 for m, k, u in zip(q, o[0], o[1])) > (.74 if inset else 1.) for o in bodies if o is not own):
                    if all(dist(q, o[0]) > apart for o in out):
                        out.append((q, d))
        return out
    # Hearts fill the lobes. The leaf masses sit on the outside of the hearts, so that none of them lies bare.
    hearts = [(q, rng.uniform(1.5, 1.9)) for q, _ in skin(lobes, 2.45, 1.8)]
    masses = [(f.add(q, d, .25), rng.uniform(1.1, 1.45), d) for q, d in skin([(q, (u, u, .8*u)) for q, u in hearts], 1.6, 0)]
    light = glow(f, masses, 68, .0, .8)
    core(c, [(q, u, None) for q, u in hearts], "Fig leaf", light, rng, .8, fine=(7, 11))
    low = [m for m in masses if m[0][2] < z+.55*h]
    leafage(c, low, "Fig leaf", light, rng, 60, (.3, .15), tufts=6)
    # Towards the sea a few boughs hang down to the wall.
    for i in range(9):
        a, k = radians(108+13.6*i), rng.uniform(.93, 1.05)
        line = [(ox+r*t*k*cos(a), oy+r*t*k*sin(a), z+h*v) for t, v in ((.6, .5), (.84, .5), (.97, .41), (1., rng.uniform(.18, .3)))]
        line = [f.add(p, (rng.gauss(0, .1), rng.gauss(0, .1), 0)) for p in f.curve(line, 2)]
        spindle(c, 2, "Pale bark", line, [.07, .065, .055, .045, .035, .025, .015], 3, rng, .12)
        leafage(c, gather([line], .62, .55), "Fig leaf", light, rng, 95, (.25, .13), 1., .5, 3, far=2)
    leafage(c, [m for m in masses if m[0][2] >= z+.55*h], "Fig leaf", light, rng, 34, (.42, .4), tufts=7, blunt=True, far=1)
    # Bole and limbs.
    hub = lambda t, a=0., g=0.: (p[0]+(ox-p[0])*t+g*cos(a), p[1]+(oy-p[1])*t+g*sin(a), z+h*t)
    for level, sides, k in ((0, 4, .8), (1, 8, .94)):
        spindle(c, level, "Pale bark", [hub(-.002), hub(.04), hub(.12), hub(.24), hub(.34)], [v*k for v in (2.1, 1.4, 1.12, 1.15, 1.3)], sides, rng, .36)
    ways = []
    for i, (a, out, high) in enumerate(((165, .86, .5), (100, .7, .55), (45, .72, .5), (5, .76, .46), (-40, .7, .5), (-95, .78, .48), (-150, .6, .56))):
        a = radians(a)
        path = f.curve([hub(.2, a, .45), hub(.31, a, 1.1), hub(.39, a+.08, r*out*.52), hub(high, a+rng.uniform(-.1, .1), r*out)], 2)
        size = rng.uniform(.4, .52)
        spindle(c, 1, "Pale bark", path[::2], [size*v for v in (.95, .8, .55, .3)], 4, rng, .34)
        spindle(c, 2, "Pale bark", path, [size*v for v in (1.1, 1.04, .98, .84, .7, .55, .36)], 8, rng, .38)
        if i % 2 == 0 or i == 3:
            spindle(c, 0, "Pale bark", [path[1], path[-1]], [size*.7, 0], 3, rng, .3)
        ways.append(path)
        for v in (-1, 1):
            b = a+v*rng.uniform(.35, .6)
            spindle(c, 2, "Pale bark", [path[4], hub(high-.02, b, r*out*.75), hub(high+.09, b+.1*v, r*(out+.1))], [size*.5, size*.36, size*.12], 5, rng, .36)
    # Ribs: stems that grew together, in close tones, spreading as roots.
    m = 34
    for i in range(m):
        a, w = tau*(i+rng.uniform(-.25, .25))/m, rng.uniform(.75, 1.25)
        up, reach, rows = .24+rng.uniform(0, .1), rng.uniform(.85, 1.35), []
        for t, g, wide, proud in ((-.004, 2.35*reach, .16, .1), (.03, 1.52, .13, .14), (.1, 1.16, .1, .12), (.2, 1.12, .1, .11), (up, 1.24, .08, .04)):
            e = a+.12*sin(9*t+i)
            o = hub(t)
            rows.append([(o[0]+x*cos(e)-v*w*wide*sin(e), o[1]+x*sin(e)+v*w*wide*cos(e), o[2])
                         for x, v in ((g*.96, -1), (g+proud*w, -.45), (g+proud*w, .45), (g*.96, 1))])
        shade = rng.uniform(.24, .5)
        for lo, hi in zip(rows, rows[1:]):
            for j, deep in enumerate((.07, -.05, .1)):
                c.quad(2, f.tone("Pale bark", shade+rng.uniform(-.03, .03)-deep), lo[j], lo[j+1], hi[j+1], hi[j])
    # Hanging roots in thin bundles under the limbs, clear of the bust.
    for i in range(16):
        path = ways[i % 7]
        o = f.mix(path[4], path[6], rng.random())
        for _ in range(4):
            q = o[0]+rng.uniform(-.25, .25), o[1]+rng.uniform(-.25, .25), o[2]
            f.twig(c, 2, f.tone("Bark", rng.uniform(.3, .7)), q, f.add(q, (rng.uniform(-.06, .06), rng.uniform(-.06, .06), -rng.uniform(.5, 1.9))), .035)
    c.plant(z, z+h)


def build(e):
    k, s, P, L = e.kit, Site(e), e.kit.Parts(5, "Plaza trees"), e.kit.Parts(7, "Garden lamps")
    f, lift = k.flora, s.lift
    for i, tree in enumerate(TREES):
        flamboyant(s, P, *tree, *CROWNS[i], 300+i)
    fig(s, P)
    # The bole reaches the terrain under the brick, which is the foot of this scene.
    bar(P.far("fig"), f.tone("Pale bark", .3), FIG["foot"], 0, .7, .6, 6)
    for i, (q, _, r, _, _, bloom) in enumerate(TREES[2:5]):
        ground = lambda x, y: lift(x, y)+(.055 if lift(x, y) > s.brick else .026)
        f.fallen(P.near("petals"), q, ground, r, round(90*bloom), 60+i)
        f.fallen(P.near("petals"), q, ground, r*1.1, 30, 70+i, "Pale bark")
    for i, q in enumerate(LAMPS):
        z = s.lift(*q)+(0 if i < 6 else .1)
        # Two lamps stand back from the walks: they keep their cups, glazing bars and spikes, but a plain column.
        heads = Edited(L.near("lamps"), lambda mat, p: (mat, p) if min(x[2] for x in p) > z+3.6 else None)
        k.cluster(L.mid("lamps"), None, heads if i in (4, 5) else L.near("lamps"), q, z, DIM["turn"]+i*7)
        # Beyond two kilometres only the post is left, inside the column.
        bar(L.far("lamps"), "Iron", q, z+.3, z+3.7, .03)
    P.finish()
    L.finish()
