"""Trees, hedges, climbers and grass for the Plaza de Francia scenes. See bovedas.md.

Every face has one flat colour, so foliage comes from many small faces in close
tones. The three levels add up: far parts carry the outline, mid parts lay a
lumpy mantle or broad sprays over it and near parts add leaves, twigs and
flowers. One tone field drives all three, so a plant keeps its colour when the
level changes. Shapes are our own estimates. No photograph, texture or traced
outline is used.

Each helper takes far, mid and near Parts and a fixed `seed`. `density` scales
the mid and near triangles; the leaves grow as their number falls. Counts in the
docstrings are totals at far / mid / near for density 1.
"""
# SPDX-License-Identifier: CC0-1.0
from math import atan2, ceil, cos, dist, hypot, pi, radians, sin, sqrt, tau
import random

# family: finish group, number of tones, sRGB stops from dark to light.
FAMILIES = {
    "Poinciana": ("Paint", 12, "223917", "365720", "50762b", "6e9538", "95b44e"),
    "Fig leaf": ("Paint", 12, "172b15", "24401b", "375822", "50732e", "769442"),
    "Clipped leaf": ("Paint", 12, "1c3315", "335a1f", "557f2b", "7fa53a", "b0c858"),
    "Hedge leaf": ("Paint", 12, "20381a", "385527", "557536", "789447", "a3b660"),
    "Vine leaf": ("Paint", 12, "29401c", "47632a", "6c873b", "96a84a", "bcc163"),
    "Palm leaf": ("Paint", 10, "2b4219", "466227", "6b8436", "93a14a", "bab665"),
    "Golden leaf": ("Paint", 8, "5b5f1f", "8b8629", "b8aa3a", "dcca5c"),
    "Tangle": ("Paint", 6, "55552f", "757a42", "93954f"),
    "Agave leaf": ("Paint", 8, "3f5c4c", "5f7f68", "87a184", "b4c199"),
    "Grass": ("Paint", 12, "46642a", "5d7a34", "7b8c42", "9b984f", "b8a45c", "cdb26d"),
    "Bark": ("Concrete", 8, "3a2d25", "57463a", "766253", "988370"),
    "Pale bark": ("Concrete", 8, "4a4036", "6d6153", "918471", "b3a68f"),
    "Cane": ("Concrete", 6, "857d70", "a69e90", "c4bdb0"),
    "Flame": ("Paint", 8, "a8261a", "d23a20", "e85d2d", "f28a49"),
    "Magenta": ("Paint", 8, "8c2068", "bd3089", "db50aa", "ec8bcb"),
    "Pink": ("Paint", 8, "b02d62", "da4c84", "ee7dab", "f7b4d0"),
    "Orange": ("Paint", 8, "b03a22", "d65b33", "ea7f4b", "f3a87c"),
    "Snow": ("Paint", 6, "bdbbb0", "e0ddd5", "f8f6f1"),
    "Yellow": ("Paint", 6, "d0a01d", "ebc22f", "f6df66"),
    "Pot": ("Concrete", 6, "a5611f", "c47c28", "d8973c"),
    "Clay": ("Concrete", 6, "8c4a31", "b0623f", "c97d58"),
}


BLOOMS = "Flame", "Magenta", "Pink", "Orange", "Snow", "Yellow"


def ramp(n, *stops):
    """n close sRGB tones that run evenly through the given stops."""
    rgb, out = [bytes.fromhex(s) for s in stops], []
    for i in range(n):
        f = i/(n-1)*(len(rgb)-1)
        j = min(int(f), len(rgb)-2)
        out.append("%02x%02x%02x" % tuple(round(a+(b-a)*(f-j)) for a, b in zip(rgb[j], rgb[j+1])))
    return out


def blend(a, b, t):
    return "%02x%02x%02x" % tuple(round(x+(y-x)*t) for x, y in zip(bytes.fromhex(a), bytes.fromhex(b)))


# Flowers and leaves seen together from afar.
FAMILIES |= {name+" haze": ("Paint", 6, *(blend(a, b, .45) for a, b in zip(ramp(3, *FAMILIES[name][2:]), ("47632a", "6c873b", "96a84a")))) for name in BLOOMS}
PAINT = {f"{name} {i}": (group, c) for name, (group, n, *stops) in FAMILIES.items() for i, c in enumerate(ramp(n, *stops))}


def tone(family, t):
    """Finish name for t from 0, darkest, to 1, lightest."""
    n = FAMILIES[family][1]
    return f"{family} {min(n-1, max(0, int(t*n)))}"


# Small vector kit.
def add(a, b, f=1.):
    return a[0]+b[0]*f, a[1]+b[1]*f, a[2]+b[2]*f


def mix(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def cross(a, b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def unit(a):
    r = hypot(*a) or 1.
    return a[0]/r, a[1]/r, a[2]/r


def area(p):
    return hypot(*cross(add(p[1], p[0], -1), add(p[2], p[0], -1)))/2


def square(n):
    """Two unit vectors that make a right-handed frame with the unit vector n."""
    e = unit(cross((0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0), n))
    return e, cross(n, e)


def noise(x, y=0., z=0., seed=0):
    """Smooth value noise from 0 to 1, about one bump per unit."""
    i, j, k = x//1, y//1, z//1
    u, v, w = [f*f*(3-2*f) for f in (x-i, y-j, z-k)]
    total = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                n = (int(i+a)*374761393+int(j+b)*668265263+int(k+c)*1440662683+seed*1274126177) & 0xffffffff
                n = (n ^ n >> 13)*1103515245 & 0xffffffff
                total += (u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)*((n ^ n >> 16) & 0xffff)/65535
    return total


def fine(density):
    """Leaves grow as their number falls, so that a plant stays as full and keeps its colour."""
    return density**-.5


def ground(z):
    return z if callable(z) else lambda x, y: z


class Crop:
    """Triangles of one plant, kept until its height is known. Levels: 0 far, 1 mid, 2 near."""
    def __init__(self, far, mid, near):
        self.parts, self.faces = (far or mid, mid, near), []

    def face(self, level, mat, a, b, c):
        self.faces.append((level, mat, a, b, c))

    def quad(self, level, mat, a, b, c, d):
        self.faces += (level, mat, a, b, c), (level, mat, a, c, d)

    def plant(self, foot=None, top=None):
        """Write the parts. Nothing goes below foot, and a plant with a top ends exactly there."""
        k, seen = 1., set()
        if top is not None:
            k = (top-foot)/(max(p[2] for f in self.faces for p in f[2:])-foot)
        for level, mat, *pts in self.faces:
            if foot is not None:
                pts = [(x, y, foot+max(0, h-foot)*k) for x, y, h in pts]
            # The lighter levels are stored in whole centimetres, so test them that way too.
            part, q = self.parts[level], [tuple(round(v, 5 if level == 2 else 2) for v in p) for p in pts]
            key = id(part), *sorted(q)
            if area(pts) > 2e-6 and area(q) > (2e-6 if level == 2 else 5e-4) and key not in seen:
                seen.add(key)
                part.face(mat, *pts)


# Wood.
def curve(pts, k=3):
    """Smooth line through the points with k steps for each span."""
    out = []
    for i in range(len(pts)-1):
        a, b, c, d = pts[max(0, i-1)], pts[i], pts[i+1], pts[min(len(pts)-1, i+2)]
        for j in range(k):
            t = j/k
            out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p, q, r, s in zip(a, b, c, d)))
    return out+[tuple(pts[-1])]


def limb(crop, level, family, pts, r0, r1, sides, rng, light=.5, bend=1.):
    """Tapered branch. It closes to a point when r1 is 0. `bend` shapes the taper."""
    rings, side = [], None
    for i, p in enumerate(pts):
        d = unit(add(pts[min(i+1, len(pts)-1)], pts[max(i-1, 0)], -1))
        side = unit(add(side, d, -dot(side, d))) if side else square(d)[0]
        up = cross(d, side)
        r = r0+(r1-r0)*(i/(len(pts)-1))**bend
        rings.append([p] if r <= 0 else [add(add(p, side, r*cos(tau*j/sides)), up, r*sin(tau*j/sides)) for j in range(sides)])
    grain = [rng.uniform(-.16, .16) for _ in range(sides)]
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            k, mat = (j+1) % sides, tone(family, light+grain[j]+rng.uniform(-.09, .09))
            if len(b) == 1:
                crop.face(level, mat, a[j], a[k], b[0])
            else:
                crop.quad(level, mat, a[j], a[k], b[k], b[j])


def twig(crop, level, mat, a, b, w):
    """One thin tapering face."""
    s = unit(cross(add(b, a, -1), (.31, .17, 1.)))
    crop.face(level, mat, add(a, s, -w/2), b, add(a, s, w/2))


# Leaves.
def leaf(crop, level, family, t, base, d, n, length, width, droop=0.):
    """Leaf from base along d. n is its upper side."""
    s = cross(n, d)
    tip = add(add(base, d, length), (0, 0, -1), droop*length)
    crop.face(level, tone(family, t), add(add(base, d, length*.2), s, -width/2), tip, add(add(base, d, length*.12), s, width/2))


def flower(crop, level, family, c, n, r, rng, petals=3):
    """Three bracts in a shallow cup, or an open flower with more petals."""
    e, f = square(n)
    turn = rng.uniform(0, tau)
    foot = add(c, n, -r*.35)
    for i in range(petals):
        a, w = turn+tau*i/petals, tau/petals*.36
        q = [add(add(add(c, e, r*cos(x)), f, r*sin(x)), n, r*rng.uniform(-.1, .3)) for x in (a-w, a+w)]
        crop.face(level, tone(family, rng.uniform(.1, 1.)), foot, *q)


def bough(crop, level, family, light, line, count, length, width, rng, droop=.3, open=.95, spread=.3, up=(0, 0, 1), tip=0., tilt=.4):
    """Leaves on both sides of a shoot, as on a fern, and one at its end.

    light(point) gives the tone, tip lightens the end and tilt spreads the slopes of the leaves.
    """
    for i in range(count):
        f = 1. if i == count-1 else .12+.8*(i+rng.uniform(-.2, .2))/max(1, count-1)
        k = min(len(line)-2, int(f*(len(line)-1)))
        a, b = line[k], line[k+1]
        o, d = mix(a, b, f*(len(line)-1)-k), unit(add(b, a, -1))
        s = unit(cross(up, d))
        turn = 0. if i == count-1 else (1 if i % 2 else -1)*open*rng.uniform(.75, 1.2)
        d = unit(add(add(tuple(x*cos(turn) for x in d), s, sin(turn)), up, rng.uniform(-.12, .16)))
        n = unit(cross(d, cross(add(up, (rng.uniform(-tilt, tilt), rng.uniform(-tilt, tilt), rng.uniform(-.1, .1))), d)))
        t, long = light(o)+tip*(f-.4)+rng.uniform(-.5, .5)*spread, length*rng.uniform(.8, 1.15)*(1.1-.35*f)
        leaf(crop, level, family, t, o, d, n, long, width*rng.uniform(.8, 1.2), droop*rng.uniform(.6, 1.4))


# Flamboyant.
def flamboyant(far, mid, near, p, z, h, r, seed, density=1., bloom=.4, pods=0):
    """Royal poinciana: a flat umbrella in tiers on thin forked limbs.

    p foot, z ground, h height, r crown radius. bloom 0 to 1 sets the red flowers on top,
    pods the number of long brown seed pods. 60 / 530 / 3,050 triangles at r = 5.
    """
    rng, c = random.Random(seed), Crop(far, mid, near)
    size = density*(r/5)**2
    fork = p[0]+rng.uniform(-.03, .03)*h, p[1]+rng.uniform(-.03, .03)*h, z+h*.25
    rim = lambda a: r*(.8+.4*noise(1.4*cos(a)+9, 1.4*sin(a)+9, 0, seed))

    def at(a, f, dz=0.):
        return p[0]+rim(a)*f*cos(a), p[1]+rim(a)*f*sin(a), z+h*(.92-.23*f**2.4)+dz

    def light(q, up=0.):
        return .46+.7*(noise(q[0]*.7, q[1]*.7, q[2]*.9, seed+1)-.5)+up
    leaflet = .47*fine(density), .13*fine(density)
    # Far: long ragged plates laid like thatch, so that sky shows between them from below.
    # Near leaflets fray the edges of each plate.
    n = round(48*max(1, r/5))
    for i in range(n):
        a, f = i*2.39996, sqrt((i+.5)/n)*.8
        long, wide, b, dz = r*rng.uniform(.42, .56), r*rng.uniform(.11, .16), a+rng.uniform(-.6, .6), h*rng.uniform(-.09, -.03)
        q = at(a, f)
        o = q[0]-p[0]-long*.35*cos(b), q[1]-p[1]-long*.35*sin(b)
        pts = []
        for x, y in ((o[0]+wide*.5*sin(b), o[1]-wide*.5*cos(b)), (o[0]+long*cos(b), o[1]+long*sin(b)), (o[0]-wide*.5*sin(b), o[1]+wide*.5*cos(b))):
            e = atan2(y, x)
            pts.append(at(e, min(1.02, hypot(x, y)/rim(e)), dz))
        c.face(0, tone("Poinciana", .13+.35*light(q)+rng.uniform(-.05, .05)), *pts)
        for x in (pts[0], pts[2]):
            bough(c, 2, "Poinciana", lambda x: light(x, -.12), [add(x, (0, 0, -.03)), add(pts[1], (0, 0, -.03))], round(8*density), *leaflet, rng, .3, 1.1, .34, tilt=.7)
    limb(c, 0, "Bark", [(*p, z), add(fork, (0, 0, h*.05)), at(.4, .05, -.06*h)], h*.048, 0, 4, rng, .42, 2.2)
    # Limbs leave a short trunk, bend outwards, fork once and carry the boughs.
    tips = []
    for i in range(4):
        a = tau*(i+rng.uniform(-.2, .2))/4+.4
        knee = at(a, rng.uniform(.26, .36))
        knee = *knee[:2], z+h*rng.uniform(.46, .56)
        line = curve([add(fork, (0, 0, rng.uniform(-.05, .08)*h)), knee], 1)
        low = add(mix(*line, .5), (0, 0, -h*rng.uniform(.01, .05)))
        limb(c, 1, "Bark", [line[0], low, knee], h*.03, h*.018, 4, rng, .5)
        for side in (-1, 1):
            tip = at(a+side*rng.uniform(.28, .52), rng.uniform(.6, .75), -.1*h)
            half = add(mix(knee, tip, .5), (0, 0, h*rng.uniform(-.045, .03)))
            limb(c, 1, "Bark", [add(knee, (0, 0, -.02)), half, tip], h*.016, 0, 3, rng, .5, .8)
            tips.append((knee, half, tip))
    count, shoots = max(6, round(26*size)), []
    for i in range(count):
        f, a = sqrt((i+.5)/count)*.9, i*2.39996+rng.uniform(-.2, .2)
        b, long = a+rng.uniform(-.5, .5), r*2.05/sqrt(count)*rng.uniform(.85, 1.15)
        q, lift, line = at(a, f), rng.uniform(-.045, .035)*h, []
        for g in (-.42, .08, .58):  # shoots follow the dome and hang at the tip
            x, y = q[0]+g*long*cos(b)-p[0], q[1]+g*long*sin(b)-p[1]
            e = atan2(y, x)
            line.append(at(e, min(1.1, hypot(x, y)/rim(e)), lift-(.1*f*long if g > .5 else 0)))
        root = min((x for t in tips for x in t), key=lambda x: dist(x, q)+(9 if x[2] > q[2] else 0))
        limb(c, 1, "Bark", [root, add(line[1], (0, 0, -.05))], h*.009, 0, 3, rng, .5)
        bough(c, 1, "Poinciana", lambda x: light(x, -.04), line, 9, long*.46, long*.16, rng, .3, 1.1, .22, tilt=.9)
        # Near: side shoots with feathery fronds, a few of them under the bough.
        for j in range(4):
            g, low = .1+.25*j, j in ((1, 2) if i % 2 else (1,))
            k = min(1, int(g*2))
            q = add(mix(line[k], line[k+1], g*2-k), (0, 0, -h*rng.uniform(.07, .13) if low else rng.uniform(.03, .2)))
            e = b+(0 if j == 3 else (1 if j % 2 else -1)*rng.uniform(.6, 1.2))
            reach = long*rng.uniform(.3, .46)
            tip = q[0]+reach*cos(e), q[1]+reach*sin(e), q[2]-reach*(.1+.45*f+.2*low)
            c.face(2, tone("Bark", rng.uniform(.3, .8)), *(add(q, x) for x in ((-.02, .01, -.02), (.02, -.01, -.02))), tip)
            bough(c, 2, "Poinciana", lambda x: light(x, -.18 if low else .08), [q, tip], 14, *leaflet, rng, .3, 1.1, .34)
            shoots.append((noise(tip[0]*.45, tip[1]*.45, 0, seed+3)-(9 if low else 0), tip))
    # Flower heads gather in a few loose masses on the upper shoots.
    shoots.sort(reverse=True)
    for i, (_, q) in enumerate(shoots[:round(40*bloom*size)]):
        q = add(q, (rng.uniform(-.2, .2), rng.uniform(-.2, .2), rng.uniform(.05, .16)))
        if i % 2 == 0:
            flower(c, 1, "Flame", q, (0, 0, 1), .22, rng, 3)
        for _ in range(3):
            flower(c, 2, "Flame", add(q, (rng.uniform(-.24, .24), rng.uniform(-.24, .24), rng.uniform(-.06, .12))), unit((rng.uniform(-.5, .5), rng.uniform(-.5, .5), 1)), .13, rng, 4)
    for _ in range(pods):
        q = at(rng.uniform(0, tau), rng.uniform(.3, .95), -.12*h)
        twig(c, 2, tone("Bark", rng.uniform(0, .3)), q, add(q, (rng.uniform(-.08, .08), rng.uniform(-.08, .08), -rng.uniform(.3, .5))), .05)
    c.plant(z, z+h)


# Rounded crowns: a union of lobes, each (centre, half sizes, squareness). Squareness 2 is an ellipsoid.
def body(crop, level, family, lobes, sides, rings, rng, light, k=1., rough=.05, inset=0.):
    """Closed lumpy shell that follows the outline of the lobes. Its hollows are darker than its bumps.

    Corners lie at the mean height of the spots around them. An inset takes them in to the lowest
    spot, so that a finer shell of the same lobes covers this one. Returns the facets as (points,
    normal, tone) for the leaves that grow on them.
    """
    c = tuple(sum(q[0][i] for q in lobes)/len(lobes) for i in range(3))
    span = max(max(size)+dist(q, c) for q, size, _ in lobes)*1.05
    near = [tuple((inset or .25)*x for x in d) for d in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]

    def outline(d):
        """Distance to the outermost lobe, found by marching inwards."""
        return next((t for t in (span*j/40 for j in range(40, 0, -1)) if any(
            sum((abs(a-b)/s)**e for a, b, s in zip(add(c, d, t), q, size)) < 1 for q, size, e in lobes)), span/40)

    def reach(d):
        spots = [outline(unit(add(d, x))) for x in near]
        return k*rng.uniform(1-rough, 1+rough)*(min(spots) if inset else sum(spots)/7)
    rows = []
    for i in range(rings+1):
        t, ring = pi*i/rings, []
        for j in range(sides if 0 < i < rings else 1):
            d = sin(t)*cos(tau*(j+.5*(i % 2))/sides), sin(t)*sin(tau*(j+.5*(i % 2))/sides), -cos(t)
            ring.append((reach(d), d))
        rows.append(ring)
    mean = [sum(q[0] for q in ring)/len(ring) for ring in rows]
    spots = [[(add(c, d, t), t/m-1) for t, d in ring] for ring, m in zip(rows, mean)]
    facets = []

    def put(*q):
        p = [x[0] for x in q]
        n = unit(cross(add(p[1], p[0], -1), add(p[2], p[0], -1)))
        lump = max(-.2, min(.2, sum(x[1] for x in q)*.6))
        t = light(mix(mix(p[0], p[1], .5), p[2], .33), n)+lump+rng.uniform(-.04, .04)
        crop.face(level, tone(family, t), *p)
        facets.append((p, n, t))
    for i, (a, b) in enumerate(zip(spots, spots[1:])):
        for j in range(sides):
            g = (j+1) % sides
            if i == 0:
                put(a[0], b[g], b[j])
            elif i == rings-1:
                put(b[0], a[j], a[g])
            elif i % 2:  # rings are turned by half a step in alternation
                put(a[j], a[g], b[j])
                put(a[g], b[g], b[j])
            else:
                put(a[j], b[g], b[j])
                put(a[j], a[g], b[g])
    return facets


def shading(lobes, seed, scale, low=.12, high=.95, grain=.5):
    """Tone field of a crown: dark below and in the hollows, light on the upper shoots."""
    z0, z1 = min(c[2]-s[2] for c, s, _ in lobes), max(c[2]+s[2] for c, s, _ in lobes)

    def light(p, n=(0, 0, 0)):
        up = .45*(p[2]-z0)/(z1-z0)+.35*(.5+.5*n[2])+grain*(noise(p[0]*scale, p[1]*scale, p[2]*scale, seed)-.4)
        return low+(high-low)*up
    return light


def scatter(facets, count, rng):
    """About count even spots over the facets: point, normal and tone."""
    size = [area(p) for p, _, _ in facets]
    total, run, i = sum(size), size[0], 0
    for j in range(count):
        t = total*(j+rng.random())/count
        while run < t and i < len(facets)-1:
            i += 1
            run += size[i]
        (a, b, c), n, shade = facets[i]
        f, g = sqrt(rng.random()), rng.random()
        yield mix(a, mix(b, c, g), f), n, shade


def foliage(crop, family, facets, light, rng, grow, mid, near, rise=.3, flowers=(), share=0., out=.5):
    """Short leafy shoots on a crown: a few broad ones in the mid level, fine ones in the near one.

    mid and near are (shoots, leaves, leaf length, leaf width) and grow scales the leaves. rise
    turns the shoots up, or down when negative; out is how far they leave the surface.
    """
    for level, (count, leaves, length, width) in ((1, mid), (2, near)):
        length, width = length*grow, width*grow
        reach, spread, tip, tilt = (1.9, .34, .3, .9) if level == 2 else (.9, .2, .1, .3)
        for i, (q, n, t) in enumerate(scatter(facets, count, rng)):
            a, (e, f) = rng.uniform(0, tau), square(n)
            d = add(add(tuple(x*cos(a) for x in e), f, sin(a)), (0, 0, 1), rise*2)
            d = unit(add(unit(add(d, n, -dot(d, n))), n, out*rng.uniform(.1, 1.2) if level == 2 else .15))
            high = rng.uniform(0, .45) if level == 2 else .06
            q = add(add(q, n, high*length), d, -length*(1.1 if level == 2 else .7))
            if flowers and level == 2 and n[2] > -.1 and rng.random() < share:
                for _ in range(max(1, leaves//3)):
                    flower(crop, 2, flowers[i % len(flowers)], add(add(q, d, length), tuple(rng.uniform(-.5, .5)*length for _ in range(3))), n, length*.32, rng, 4)
            else:
                # Leaves mix the tone of their facet with their own, so that the facets do not show.
                m = unit(add(n, tuple(rng.uniform(-.6, .6) for _ in range(3))))
                t = max(.08, .4*t+.6*light(q, m))+(.4*high-.08 if level == 2 else 0)
                bough(crop, level, family, lambda p: t, [q, add(q, d, length*reach)], leaves, length, width, rng, .08, .9, spread, n, tip, tilt)


def lumps(c, size, count, seed, small=.42, flat=-.25, e=2., core=.7):
    """Lobes spread over a large ellipsoid; the first one is the core."""
    rng, out = random.Random(seed), [(c, tuple(x*core for x in size), e)]
    for i in range(count):
        h = flat+(1-flat)*(i+.5)/count*.97
        a, w = i*2.39996+rng.uniform(-.25, .25), sqrt(1-h*h)
        k = small*rng.uniform(.82, 1.2)
        d = w*cos(a), w*sin(a), h
        out.append((tuple(q+x*s*(1-k*.8) for q, x, s in zip(c, d, size)), (size[0]*k, size[1]*k, size[2]*k*1.05), 2.))
    return out


def great_fig(far, mid, near, p, z, h, r, seed, density=1., crown=None, roots=34):
    """Very large fig: fused trunks, limbs that show from below, hanging roots, dark heavy crown.

    crown is the plan centre of the crown when it leans away from the foot p.
    90 / 670 / 5,100 triangles at r = 7.
    """
    rng, c = random.Random(seed), Crop(far, mid, near)
    size, o = density*(r/7)**2, crown or p
    top = *o, z+h*.63
    lobes = lumps(top, (r, r, h*.37), 12, seed, .47, -.45, core=.62)
    light = shading(lobes, seed, .55*7/r, .06, .86, .4)
    body(c, 0, "Fig leaf", lobes, 8, 5, rng, light, 1.03, .03, .25)
    grid = lambda n: max(5, round(n*size**.35))
    shell = body(c, 1, "Fig leaf", lobes, grid(14), grid(9), rng, light)
    hub = *mix(p, o, .25), z+h*.3
    limb(c, 0, "Pale bark", [(*p, z), mix((*p, z), hub, .3), top], h*.105, h*.04, 6, rng, .4, .5)
    # Trunks fused into one bole, spreading as roots at the foot and as limbs above.
    for i in range(7):
        a = tau*i/7+rng.uniform(-.25, .25)
        ray, b = (cos(a), sin(a), 0), a+rng.uniform(-.35, .35)
        foot, heel = add((*p, z), ray, h*rng.uniform(.11, .17)), add((*p, z+h*rng.uniform(.05, .09)), ray, h*.075)
        waist = add(mix((*p, z), hub, rng.uniform(.6, .85)), ray, h*.055)
        tip = o[0]+r*.74*cos(b), o[1]+r*.74*sin(b), z+h*rng.uniform(.5, .62)
        bend = add(mix(hub, tip, .45), (rng.uniform(-.4, .4), rng.uniform(-.4, .4), h*rng.uniform(-.03, .05)))
        limb(c, 1, "Pale bark", [foot, heel, waist, bend, tip], h*.034, 0, 3, rng, .42, 1.6)
    foliage(c, "Fig leaf", shell, light, rng, fine(density), (round(52*size), 4, .9, .54), (round(690*size), 5, .6, .36), -.1)
    # Hanging roots and the ridges of the bole.
    for i in range(roots):
        a, f = rng.uniform(0, tau), r*sqrt(rng.uniform(.02, .75))
        q = o[0]+f*cos(a), o[1]+f*sin(a), z+h*rng.uniform(.42, .5)
        drop, sway = h*rng.uniform(.06, .27) if i % 9 else q[2]-z, (rng.uniform(-.25, .25), rng.uniform(-.25, .25), 0)
        limb(c, 2, "Bark", [q, add(add(q, sway), (0, 0, -.5*drop)), add(q, (0, 0, -drop))], .02 if i % 9 else .035, 0 if i % 9 else .025, 3, rng, .45)
    for i in range(18):
        a = tau*i/18+rng.uniform(-.12, .12)
        foot = add((*p, z), (cos(a), sin(a), 0), h*rng.uniform(.1, .2))
        waist = add(mix((*p, z), hub, rng.uniform(.4, .6)), (cos(a), sin(a), 0), h*.066)
        limb(c, 2, "Pale bark", curve([foot, add(mix(foot, waist, .3), (cos(a), sin(a), 0), -h*.03), waist, add(hub, (cos(a+.3), sin(a+.3), 0), h*.055)], 2), h*.014, h*.005, 3, rng, .55)
    c.plant(z, z+h)


def clipped_fig(far, mid, near, p, z, h, r, seed, density=1., trunks=3):
    """Street fig clipped to a heavy cushion on twisting trunks. 50 / 470 / 3,500 triangles at r = 4."""
    rng, c = random.Random(seed), Crop(far, mid, near)
    size, low = density*(r/4)**2, .36
    deep = h*(1-low)/2
    top = *p, z+h-deep
    lobes = lumps(top, (r, r, deep), 11, seed, .4, -.2, 2.8)
    light = shading(lobes, seed, .8*4/r, .0, .9, .45)
    body(c, 0, "Clipped leaf", lobes, 7, 4, rng, light, 1.02, .03, .25)
    grid = lambda n: max(5, round(n*size**.35))
    shell = body(c, 1, "Clipped leaf", lobes, grid(11), grid(7), rng, light)
    limb(c, 0, "Pale bark", [(*p, z), (*p, z+h*.6)], h*.045, h*.03, 5, rng, .45)
    for i in range(trunks):
        a = tau*i/trunks+rng.uniform(-.3, .3)
        way = lambda f, t: (p[0]+f*cos(a+.8*sin(5*t)), p[1]+f*sin(a+.8*sin(5*t)), z+h*t)
        limb(c, 1, "Pale bark", [way(h*.03, 0), way(h*.05, .12), way(h*.045, .25), way(r*.3, .37), way(r*.55, .54)], h*.03, 0, 5, rng, .5, 1.6)
        for j in range(3):
            b = a+rng.uniform(-.9, .9)
            limb(c, 2, "Pale bark", curve([way(h*.05, .16+.06*j), way(r*.2, .32), (p[0]+r*.6*cos(b), p[1]+r*.6*sin(b), z+h*.54)], 3), h*.012, 0, 4, rng, .55)
    foliage(c, "Clipped leaf", shell, light, rng, fine(density), (round(44*size), 4, .55, .34), (round(530*size), 5, .41, .25), .5)
    for _ in range(round(16*size)):
        a, f = rng.uniform(0, tau), r*sqrt(rng.uniform(.02, .6))
        q = p[0]+f*cos(a), p[1]+f*sin(a), z+h*(low+.06)
        twig(c, 2, tone("Bark", rng.uniform(.2, .6)), q, add(q, (0, 0, -h*rng.uniform(.06, .16))), .03)
    c.plant(z, z+h)


def small_tree(far, mid, near, p, z, h, r, seed, density=1., family="Clipped leaf", flowers=(), share=.12):
    """Round young tree on one thin stem. 40 / 220 / 1,200 triangles at r = 1.6."""
    rng, c = random.Random(seed), Crop(far, mid, near)
    size = density*(r/1.6)**2
    deep = h*.36
    lobes = lumps((*p, z+h-deep), (r, r, deep), 7, seed, .46, -.6)
    light = shading(lobes, seed, 1.2, .04, .88)
    body(c, 0, family, lobes, 6, 4, rng, light, .98, .03, .25)
    shell = body(c, 1, family, lobes, max(6, round(8*sqrt(size))), max(4, round(5*sqrt(size))), rng, light)
    limb(c, 0, "Bark", [(*p, z), (*p, z+h*.55)], h*.022, h*.016, 3, rng, .5)
    for i in range(4):
        a = tau*i/4+rng.uniform(-.4, .4)
        limb(c, 1, "Bark", [(*p, z+h*.24), (p[0]+r*.55*cos(a), p[1]+r*.55*sin(a), z+h*.6)], h*.013, 0, 3, rng, .5)
    foliage(c, family, shell, light, rng, fine(density), (round(25*size), 4, .32, .21), (round(205*size), 5, .26, .145), .35, flowers, share)
    c.plant(z, z+h)


def topiary(far, mid, near, p, z, h, r, seed, density=1., shape="ball", stem=.3, family="Hedge leaf"):
    """Clipped ball, cone or drum on a stem. stem is its share of the height. 40 / 160 / 900 triangles at r = 0.8."""
    rng, c = random.Random(seed), Crop(far, mid, near)
    size, deep = density*(r/.8)**2, h*(1-stem)/2
    if shape == "cone":
        lobes = [((*p, z+h*stem+2*deep*f), (r*(1.02-f), r*(1.02-f), deep*.34), 2.4) for f in (.17, .38, .6, .82)]
    else:
        lobes = [((*p, z+h-deep), (r, r, deep), 2. if shape == "ball" else 5.)]
    light = shading(lobes, seed, 2.2, .08, .8, .35)
    body(c, 0, family, lobes, 6, 4, rng, light, .92, .03, .12)
    shell = body(c, 1, family, lobes, max(6, round(9*sqrt(size))), max(5, round(6*sqrt(size))), rng, light, 1., .025)
    limb(c, 0, "Bark", [(*p, z), (*p, z+h*(stem+.1))], max(.03, r*.07), max(.025, r*.06), 3, rng, .5)
    foliage(c, family, shell, light, rng, fine(density), (round(10*size), 3, .2, .13), (round(185*size), 4, .14, .09), .2, (), 0, .25)
    c.plant(z, z+h)


def shrub(far, mid, near, p, z, r, h, seed, density=1., family="Hedge leaf", flowers=(), share=.16, leaf_length=.22):
    """Loose bush that starts at the ground. 20 / 90 / 500 triangles at r = 0.7. far may be None."""
    rng, c = random.Random(seed), Crop(far, mid, near)
    size = density*(r/.7)*(.4+.6*max(r, h*.6)/.7)
    lobes = lumps((*p, z+h*.34), (r, r, h*.64), 6, seed, .5, -.2)
    light = shading(lobes, seed, 2., .04, .9)
    if far:
        body(c, 0, family, lobes, 5, 3, rng, light, .98, .03, .25)
    shell = body(c, 1, family, lobes, max(6, round(7*sqrt(size))), max(4, round(4*sqrt(size))), rng, light, .98, .06)
    foliage(c, family, shell, light, rng, fine(density), (round(10*size), 3, .2, .13), (round(84*size), 5, leaf_length, leaf_length*.55), .4, flowers, share, .6)
    c.plant(z, z+h)


def tuft(near, p, z, h, seed, count=12, family="Grass", light=.45):
    """Clump of grass blades."""
    rng, c = random.Random(seed), Crop(near, near, near)
    for i in range(count):
        a = tau*i/count+rng.uniform(-.4, .4)
        lean, w = rng.uniform(.15, .7), h*rng.uniform(.04, .07)
        q = p[0]+h*.08*cos(a), p[1]+h*.08*sin(a), z
        s = (-sin(a)*w, cos(a)*w, 0)
        knee = add(q, (cos(a)*lean*.35, sin(a)*lean*.35, .65), h)
        tip = add(q, (cos(a)*lean, sin(a)*lean, 1-.45*lean), h*rng.uniform(.75, 1.05))
        t = light+rng.uniform(-.2, .25)
        c.quad(2, tone(family, t-.1), add(q, s, -1), add(q, s), add(knee, s, .8), add(knee, s, -.8))
        c.face(2, tone(family, t), add(knee, s, -.8), add(knee, s, .8), tip)
    c.plant(z)


def agave(mid, near, p, z, r, seed, count=22):
    """Rosette of stiff pointed leaves with a fold. 1 in 3 leaves belongs to the mid level."""
    rng, c = random.Random(seed), Crop(mid, mid, near)
    for i in range(count):
        a, up = i*2.39996+rng.uniform(-.1, .1), .12+1.2*(i/count)**1.2
        long, w = r*(1.05-.35*i/count), r*.17
        d, s = (cos(a)*cos(up), sin(a)*cos(up), sin(up)), (-sin(a), cos(a), 0)
        n = cross(d, s)
        base, m = add((*p, z+.02), d, .06*r), add((*p, z+.02), d, long*.45)
        tip, t = add((*p, z+.02), d, long), .25+.6*i/count+rng.uniform(-.1, .1)
        level = 1 if i % 3 == 0 else 2
        for sign in (1, -1):
            side = add(add(m, s, sign*w/2), n, w*.4)
            low = add(add(base, s, sign*w*.3), n, w*.16)
            q = [(base, low, side), (base, side, m), (m, side, tip)]
            for j, x in enumerate(q):
                c.face(level, tone("Agave leaf", t+.06*sign+(.05 if j == 2 else 0)), *(x if sign < 0 else x[::-1]))
    c.plant(z)


# Palms.
def frond(crop, family, base, a, up, length, rng, light, pairs, droop, leaflet, hang):
    """Feather leaf: an arched rib with split leaflets on both sides, wide ones in the mid level."""
    d = cos(a), sin(a)
    s = -d[1], d[0], 0.
    rib = []
    for j in range(7):
        e = up-droop*2.2*(j/6)**1.3
        rib.append(base if not rib else add(rib[-1], (d[0]*cos(e), d[1]*cos(e), sin(e)), length/6))
    at = lambda f: mix(rib[min(5, int(f*6))], rib[min(5, int(f*6))+1], f*6-min(5, int(f*6)))
    limb(crop, 1, family, [rib[0], rib[3], rib[6]], length*.011, 0, 3, rng, light+.15)
    for level, n, wide in ((1, 4, .62), (2, pairs, .5)):
        for j in range(n):
            f = .16+.82*(j+.5)/n
            q, ahead = at(f), unit(add(at(min(1, f+.05)), at(f-.05), -1))
            long = length*leaflet*(sin(pi*(.14+.8*f))**.6)
            for side in (-1, 1):
                lift = rng.uniform(-.25, .3) if level == 2 else .05
                out = unit(add(add(ahead, s, side*1.15), (0, 0, 1), lift))
                tip = add(add(q, out, long*rng.uniform(.85, 1.1)), (0, 0, -1), hang*long)
                w = length*.86/n*wide
                a0, a1 = add(q, ahead, -w/2), add(q, ahead, w/2)
                pts = (a0, a1, tip) if side > 0 else (a1, a0, tip)
                crop.face(level, tone(family, light+.05*side+rng.uniform(-.16, .16)), *pts)


def palm(far, mid, near, p, z, h, seed, density=1., kind="royal", length=None, fronds=None, lean=0., family="Palm leaf"):
    """Royal palm with a smooth grey column and green sheath, leaning coconut palm, or a small garden palm.

    h is the height of the top of the crown. 50 / 420 / 1,100 triangles for a royal palm.
    """
    rng, c = random.Random(seed), Crop(far, mid, near)
    long = length or {"royal": 3.8, "coconut": 4.3, "garden": h*.55}[kind]
    count = fronds or {"royal": 15, "coconut": 17, "garden": 9}[kind]
    a, thick = rng.uniform(0, tau), {"royal": .24, "coconut": .15, "garden": max(.02, h*.022)}[kind]
    hub = p[0]+lean*cos(a), p[1]+lean*sin(a), z+h-long*(.42 if kind == "royal" else .36)
    path = [(*p, z), (p[0]+lean*.45*cos(a), p[1]+lean*.45*sin(a), z+(hub[2]-z)*.33), (p[0]+lean*.8*cos(a), p[1]+lean*.8*sin(a), z+(hub[2]-z)*.68), hub]
    bark = "Cane" if kind == "royal" else "Pale bark"
    limb(c, 0, bark, [path[0], path[2], path[3]], thick*1.15, thick*.75, 5, rng, .5)
    # The column swells at mid height; the coconut trunk has a wide foot.
    rings = 6 if kind != "garden" else 3
    prof = (lambda f: 1.1+.22*sin(pi*f)**2+.25*(1-f)**6) if kind == "royal" else (lambda f: 1.05+.7*(1-f)**7)
    line = curve(path, rings//3)
    for i, (q0, q1) in enumerate(zip(line, line[1:])):
        f0, f1 = i/(len(line)-1), (i+1)/(len(line)-1)
        limb(c, 1, bark, [q0, q1], thick*prof(f0)*(1.02-.25*f0), thick*prof(f1)*(1.02-.25*f1), 7, rng, .55-.1*(i % 2))
    if kind == "royal":
        limb(c, 1, family, [add(hub, (0, 0, -1.3)), add(hub, (0, 0, -.7)), add(hub, (0, 0, .15))], thick*.98, thick*.4, 7, rng, .62)
    if kind == "coconut":
        for i in range(7):
            q = add(hub, (cos(i*2.4)*.26, sin(i*2.4)*.26, -.22-.05*(i % 3)))
            e = [add(q, x, .12) for x in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
            for u, v, w in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)):
                c.face(2, tone("Golden leaf", rng.uniform(.1, .5)), e[u], e[v], e[w])
    for i in range(count):
        f = i/(count-1)
        b, up = i*2.39996+rng.uniform(-.15, .15), {"royal": 1.25-1.35*f, "coconut": 1.2-1.6*f, "garden": 1.2-.9*f}[kind]+rng.uniform(-.1, .1)
        t = .62-.3*f+rng.uniform(-.06, .06)
        span = long*rng.uniform(.88, 1.06)*(.8+.2*sin(pi*min(1, f+.3)))
        droop, leaflet, hang = {"royal": (.5, .2, .3), "coconut": (.62, .24, .5), "garden": (.5, .24, .5)}[kind]
        frond(c, family, hub, b, up, span, rng, t, round((16 if kind == "garden" else 22)*density), droop, leaflet, hang)
        # Far: every second frond as two long faces, folded along the rib.
        if i % 2 == 0:
            d, s = (cos(b), sin(b)), (-sin(b), cos(b), 0)
            m = add(hub, (d[0]*cos(up-.25), d[1]*cos(up-.25), sin(up-.25)), span*.52)
            e = up-.85
            tip = add(m, (d[0]*cos(e), d[1]*cos(e), sin(e)), span*.48)
            for side in (-1, 1):
                q = add(add(m, s, side*span*.1), (0, 0, -1), span*.11)
                x = (hub, m, q) if side > 0 else (hub, q, m)
                y = (m, tip, q) if side > 0 else (m, q, tip)
                c.face(0, tone(family, t-.04), *x)
                c.face(0, tone(family, t-.04), *y)
    c.plant(z, z+h)


def potted(mid, near, p, z, h, seed, plant="palm", pot="Pot", size=.5, angle=0.):
    """Square tapered pot, or a round one when pot is "Clay", with a palm, shrub or agave. h is the full height."""
    c = Crop(mid, mid, near)
    n, tall = (8 if pot == "Clay" else 4), size*.82
    turn = radians(angle)+pi/n
    ring = lambda r, dz: [(p[0]+r*cos(turn+tau*i/n), p[1]+r*sin(turn+tau*i/n), z+dz) for i in range(n)]
    k = 1/cos(pi/n)
    prof = [(size*.36*k, 0), (size*.5*k, tall*.9), (size*.54*k, tall*.9), (size*.54*k, tall), (size*.45*k, tall), (size*.44*k, tall*.9)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        a, b = ring(r0, z0), ring(r1, z1)
        for i in range(n):
            c.quad(1, tone(pot, .45+.3*sin(2.4*i)), a[i], a[(i+1) % n], b[(i+1) % n], b[i])
    soil = ring(*prof[-1])
    for i in range(1, n-1):
        c.face(1, tone("Bark", .1), soil[0], soil[i], soil[i+1])
    c.plant(z)
    if plant == "palm":
        palm(mid, mid, near, p, z+tall*.9, h-tall*.9, seed, kind="garden", length=(h-tall*.9)*.62, fronds=9)
    elif plant == "agave":
        agave(mid, near, p, z+tall*.9, size*.8, seed, 16)
    else:
        shrub(None, mid, near, p, z+tall*.86, size*.62, h-tall*.86, seed)


# Hedges.
def hedge(far, mid, near, path, z, w, h, seed, s0=0., s1=None, d=0., density=1., family="Hedge leaf", flowers=(), share=.06, loose=.5):
    """Leafy hedge along a kit path. z is a height or a function of (x, y). loose 0 is freshly clipped.

    2 / 14 / 90 triangles per metre at a girth (w + 2h) of 1.8 m; the last two grow with the girth.
    """
    rng, c = random.Random(seed), Crop(far, mid, near)
    s1, lift = path.length if s1 is None else s1, ground(z)
    long, girth = s1-s0, density*(w+2*h)/1.8
    tall = lambda s: h*(1-.3*loose*noise(s*1.1, 0, 0, seed)-.12*loose*noise(s*3.1, 5, 0, seed))
    wide = lambda s, side: w*(1-.32*loose*noise(s*1.4, side*7, 0, seed+1))

    def at(s, a, k=1.):
        """Point on the rounded section. a runs evenly from -1, left foot, over the top to 1, right foot."""
        s = min(s1, max(s0, s))
        x, y = section(abs(a))
        x *= 1 if a > 0 else -1
        q = path.xy(s, d+x*wide(s, x > 0)/2*k)
        return *q, lift(*q)+y*tall(s)*k

    def light(q, n):
        return .25+.27*n[2]+.65*(noise(q[0]*1.9, q[1]*1.9, q[2]*2.4, seed+2)-.3)
    # Section from the middle of the top, a = 0, to the foot, a = 1, by equal lengths.
    arc = [(sin(t*pi/40)**.68, cos(t*pi/40)**.68 if t < 20 else 0.) for t in range(21)]
    run = [0.]
    for p, q in zip(arc, arc[1:]):
        run.append(run[-1]+hypot((q[0]-p[0])*w/2, (q[1]-p[1])*h))

    def section(a):
        i = next((i for i in range(1, 20) if run[i] >= a*run[-1]), 20)
        return mix(arc[i-1], arc[i], min(1, (a*run[-1]-run[i-1])/(run[i]-run[i-1])))
    # Far: a plain core just inside the leaves, with no more stations than the curve needs.
    m = max(1, ceil(long/3.5), ceil(long/(3.5*path.step)))
    k = sorted({s0+long*i/m for i in range(m+1)} | {x for x in getattr(path, "k", ()) if s0+.3 < x < s1-.3})
    bend = run[next(i for i in range(21) if arc[i][0] > .82)]/run[-1]
    rows = [[at(s, a, .8) for a in (-1, -bend, bend, 1)] for s in k]
    for a, b in zip(rows, rows[1:]):
        for i in range(3):
            t = light(mix(a[i], b[i+1], .5), (0, 0, 1. if i == 1 else .1))
            c.quad(0, tone(family, .2+.66*t), a[i+1], b[i+1], b[i], a[i])
    c.quad(0, tone(family, .25), *rows[0])
    c.quad(0, tone(family, .25), *rows[-1][::-1])
    # Mid: an uneven mantle and some sprays. Near: leafy shoots, a few of them above the rest.
    m, facets = max(2, round(long*girth/1.05)), []
    rows = [[at(s0+long*(i+(rng.uniform(-.3, .3) if 0 < i < m else 0))/m, a+(rng.uniform(-.1, .1) if abs(a) < 1 else 0), rng.uniform(.84, 1.05) if abs(a) < 1 else .95)
             for a in (-1, -.52, -.04, .5, 1)] for i in range(m+1)]
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            q = a[i+1], b[i+1], b[i], a[i]
            for tri in ((q[:3], (q[0], q[2], q[3])) if rng.random() < .5 else ((q[0], q[1], q[3]), q[1:])):
                n = unit(cross(add(tri[1], tri[0], -1), add(tri[2], tri[0], -1)))
                facets.append((tri, n, light(mix(mix(tri[0], tri[1], .5), tri[2], .33), n)+rng.uniform(-.09, .09)))
    for a in (rows[0], rows[-1][::-1]):
        n = unit(cross(add(a[1], a[0], -1), add(a[4], a[0], -1)))
        facets += [((a[0], a[i], a[i+1]), n, .25) for i in (1, 2, 3)]
    for tri, _, t in facets:
        c.face(1, tone(family, t), *tri)
    foliage(c, family, facets, light, rng, fine(density), (round(.85*girth*long), 4, .26, .17), (round(15.2*girth*long), 5, .21, .135), .3, flowers, share, .15+.7*loose)
    # Leaves that would dip under the ground move up.
    for i, (level, mat, *q) in enumerate(c.faces):
        up = max(lift(x, y)+.015-h for x, y, h in q)
        if level and up > 0:
            c.faces[i] = level, mat, *(add(x, (0, 0, up)) for x in q)
    c.plant()


# Climbers.
def shoot(crop, a, d, length, rng, bloom, leaves=11, heads=2, size=.13, sag=1., light=lambda p: .55):
    """Arching bougainvillea shoot lined with leaves, with heads of three-petal bracts towards its end."""
    side = unit((-d[1], d[0], .001))
    way = rng.uniform(-.25, .25)
    line = [add(add(add(a, d, length*f), side, length*way*f*f), (0, 0, -1), sag*length*f*f*.6) for f in (0, .35, .7, 1)]
    for p, q in zip(line, line[1:]):
        twig(crop, 2, tone("Bark", rng.uniform(.4, .95)), p, q, .016)
    bough(crop, 2, "Vine leaf", light, line, leaves, size, size*.66, rng, .25, 1.15, .4)
    for i in range(heads):
        head(crop, mix(line[2], line[3], 1-.45*i/max(1, heads-1)) if heads > 1 else line[3], rng, bloom, 5)


def head(crop, c, rng, bloom, count=7, r=.11, size=.075):
    """Round flower head of small three-petal bracts."""
    for _ in range(count):
        a, h = rng.uniform(0, tau), rng.uniform(-.6, 1)
        w = sqrt(1-h*h)
        n = w*cos(a), w*sin(a), h
        flower(crop, 2, bloom, add(c, n, r*rng.uniform(.4, 1.1)), n, size*rng.uniform(.8, 1.2), rng, 3)


def spray(near, a, d, length, seed, bloom="Magenta", density=1., sag=1.):
    """One loose flowering shoot from point a along d, for eaves and gaps in a climber."""
    rng, c = random.Random(seed), Crop(near, near, near)
    shoot(c, a, unit(d), length, rng, bloom, max(3, round(14*length*density)), max(1, round(3*length*density)), sag=sag)
    c.plant()


def climber(far, mid, near, surface, size, seed, density=1., bloom=("Magenta", "Pink", "Snow"), cover=None, side=0, thick=.3, hang=.3, eaves=1.2, foot=None):
    """Lace of twigs, small leaves and bracts over surface(u, v), with light between them.

    u runs from 0 to size[0] and v from 0 to size[1]; both should be close to metres. bloom names the
    flower families, which change every few metres. cover(u, v), 0 to 1, thins the growth. The outer
    side is the upper one; set side to 1 (du x dv) or -1 to choose it on a wall. thick, a number or a
    function of (u, v), is the depth of growth above the surface, hang the number of drooping shoots per
    square metre, eaves their number per metre along both long edges. Faces under the height foot are
    left out. 2 / 12 / 107 triangles per square metre on a roof of 100 m²; a metre of edge costs 30.
    """
    rng, c = random.Random(seed), Crop(far, mid, near)
    nu, nv = max(2, ceil(size[0]/.8)), max(2, ceil(size[1]/.5))
    grid = [[surface(size[0]*i/nu, size[1]*j/nv) for j in range(nv+1)] for i in range(nu+1)]
    cells, total, high = [], 0., 0.
    for i in range(nu):
        for j in range(nv):
            n = cross(add(grid[i+1][j+1], grid[i][j], -1), add(grid[i][j+1], grid[i+1][j], -1))
            mid_u, mid_v = size[0]*(i+.5)/nu, size[1]*(j+.5)/nv
            total += hypot(*n)/2*(cover(mid_u, mid_v) if cover else 1.)
            high += n[2]
            cells.append((total, i, j, unit(n)))
    side = side or (1 if high >= 0 else -1)

    def spots(rate):
        """Random spots where the plant has grown: point, outward normal, (u, v)."""
        for _ in range(round(rate*total)):
            for _ in range(20):
                t, lo, hi = rng.uniform(0, total), 0, len(cells)-1
                while lo < hi:
                    m = (lo+hi)//2
                    lo, hi = (lo, m) if cells[m][0] >= t else (m+1, hi)
                _, i, j, n = cells[lo]
                f, g = rng.random(), rng.random()
                u, v = size[0]*(i+f)/nu, size[1]*(j+g)/nv
                if rng.random() < 2.8*noise(u*.75, v*.75, 0, seed)-.45:
                    break
            q = mix(mix(grid[i][j], grid[i+1][j], f), mix(grid[i][j+1], grid[i+1][j+1], f), g)
            yield q, tuple(x*side for x in n), (u, v)

    def hue(u, v):
        return bloom[min(len(bloom)-1, max(0, int((noise(u*.21, v*.3, 0, seed+4)*1.9-.45)*len(bloom))))]

    def light(q, up=0.):
        return .42+.7*(noise(q[0]*.9, q[1]*.9, q[2]*.9, seed+2)-.5)+up

    def along(n):
        a, (e, f) = rng.uniform(0, tau), square(n)
        return add(tuple(x*cos(a) for x in e), f, sin(a))
    deep = ground(thick)
    lift = lambda uv: deep(*uv)*(.25+1.1*noise(uv[0]*.9, uv[1]*.9, 3, seed+7))
    # Far: long narrow runners that stay on the surface and leave gaps. Up close they are the woody tangle.
    for i, (q, n, uv) in enumerate(spots(2)):
        a, long, end = rng.uniform(0, tau), rng.uniform(1.6, 2.8), []
        for x, d, m in zip(uv, (long*cos(a), long*sin(a)), size):
            end.append(min(m, max(0, x+d if 0 < x+d < m else x-d)))
        q, tip = add(q, n, lift(uv)*.6), add(surface(*end), n, lift(end)*rng.uniform(.3, .8))
        k = tuple(rng.uniform(.018, .034)*x for x in unit(cross(n, add(tip, q, -1))))
        mat = tone(hue(*uv)+" haze", rng.uniform(.1, .7)) if i % 3 == 0 else tone("Tangle", light(q)+rng.uniform(-.2, .2))
        c.face(0, mat, add(q, k, -1), tip, add(q, k))
    # Mid: one broad spray of leaves and a few flower masses at each spot.
    for q, n, uv in spots(density*.9):
        o, d = add(q, n, lift(uv)*rng.uniform(.4, 1.)), along(n)
        n = unit(add(n, (0, 0, 1)))  # leaves turn to the sky, also on a wall
        bough(c, 1, "Vine leaf", lambda p: light(p, .08), [o, add(o, d, .7)], 6, .34, .22, rng, .3, 1., .3, n, .1, 2.)
        for _ in range(5):
            e = add(o, tuple(rng.uniform(-.4, .4) for _ in range(3)))
            leaf(c, 1, hue(*uv), rng.uniform(.3, 1.), e, along(n), unit(add(n, along(n), rng.uniform(0, 2.))), .27, .24)

    def held(q, o):
        """The spot o, with a twig from the surface when it is far from it."""
        if dist(q, o) > .35:
            twig(c, 2, tone("Bark", rng.uniform(.3, .8)), q, o, .03)
        return o
    # Near: twigs, leafy shoots and flower heads. A third of it hangs under the surface.
    for i, (q, n, uv) in enumerate(spots(density*5.5)):
        a = add(q, n, rng.uniform(-.05, lift(uv)*.7))
        twig(c, 2, tone("Pale bark" if i % 3 else "Bark", rng.uniform(.1, .9)), a, add(add(a, along(n), rng.uniform(.5, 1.5)), n, rng.uniform(-.1, .1)), rng.uniform(.01, .024))
    for i, (q, n, uv) in enumerate(spots(density*3.2)):
        low = i % 3 == 0
        o = held(q, add(q, n, -.04 if low else lift(uv)*rng.uniform(.4, 1.2)))
        shoot(c, o, unit(add(along(n), n, -.1 if low else rng.uniform(0, .7))), rng.uniform(.5, .9), rng, hue(*uv), 10, 0, .17*fine(density), .5, lambda p: light(p, -.1 if low else .1))
    for i, (q, n, uv) in enumerate(spots(density*2.5)):
        if noise(uv[0]*.8, uv[1]*.8, 0, seed+5)+rng.uniform(-.2, .2) > .38:
            head(c, held(q, add(q, n, -.05 if i % 3 == 0 else lift(uv)*rng.uniform(.7, 1.3))), rng, hue(*uv), 7, .13*fine(density), .075*fine(density))
    for q, n, uv in spots(density*hang):
        shoot(c, add(q, n, -.03), unit(add(along(n), (0, 0, -1), 1.2)), rng.uniform(.35, .85), rng, hue(*uv), 8, 1, .12, .8, light)
    for k in range(round(density*eaves*size[0]*2)):
        u, j = rng.uniform(0, size[0]), rng.choice((0, nv))
        i = min(nu-1, int(u/size[0]*nu))
        if (cover(u, size[1]*j/nv) if cover else 1) > rng.random():
            q = mix(grid[i][j], grid[i+1][j], u/size[0]*nu-i)
            out = unit(add(add(q, grid[i][1 if j == 0 else nv-1], -1), along(cells[i*nv+min(j, nv-1)][3]), .2))
            d, long, flowers = unit(add(out, (0, 0, rng.uniform(-.8, .5)))), rng.uniform(.4, 1.1), hue(u, size[1]*j/nv)
            shoot(c, q, d, long, rng, flowers, 9, 1, .14, 1.1, light)
            for i in range(2 if k % 2 else 0):  # a hint of the fringe for the mid level
                e = add(add(q, d, long*(.35+.4*i)), (0, 0, -1), .3*long*i)
                leaf(c, 1, flowers if i else "Vine leaf", rng.uniform(.3, .8), add(e, (0, 0, .13)), (0, 0, -1), unit((out[0], out[1], .01)), .28, .2)
    if foot is not None:
        c.faces = [f for f in c.faces if min(q[2] for q in f[2:]) > foot]
    c.plant()


def vine(mid, near, foot, head_at, seed, r=.075, strands=3, turns=1.4, coil=.11, leaves=18, bloom="Magenta"):
    """Coiled woody trunk from foot to head_at: strands twist round each other. 40 mid, 290 near triangles."""
    rng, c = random.Random(seed), Crop(mid, mid, near)
    axis = unit(add(head_at, foot, -1))
    e, f = square(axis)
    phase, hand, wave = rng.uniform(0, tau), rng.choice((-1, 1)), rng.uniform(0, tau)

    def way(j, t):
        a = phase+tau*j/strands+hand*tau*turns*(t**.85)+.5*sin(3*t+j)
        k = coil*(1 if j else .45)*(.55+.45*sin(pi*(.15+.8*t)))*(1+.4*noise(t*4, j*3, 0, seed))
        bow = add(tuple(x*sin(tau*t*.8+wave)*coil*.9 for x in e), f, coil*.8*sin(tau*t*.55))
        return add(add(add(mix(foot, head_at, t), bow, min(1, 4*t)), e, k*cos(a)), f, k*sin(a))
    for j in range(strands):
        n, sides, thick = (7, 3, r) if j == 0 else (13, 4, r*rng.uniform(.5, .8))
        limb(c, 1 if j == 0 else 2, "Pale bark" if j % 2 else "Bark", [way(j, i/n) for i in range(n+1)], thick*1.2, thick*.55, sides, rng, .5)
    for i in range(leaves//6):
        t = rng.uniform(.35, .98)
        a = rng.uniform(0, tau)
        shoot(c, way(i % strands, t), unit((cos(a), sin(a), .5)), rng.uniform(.25, .5), rng, bloom, 6, i % 2, .12)
    c.plant(min(foot[2], head_at[2]))


# Grass.
def inside(q, ring):
    hit = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]+ring[:1]):
        if (y0 > q[1]) != (y1 > q[1]) and q[0] < x0+(x1-x0)*(q[1]-y0)/(y1-y0):
            hit = not hit
    return hit


def lawn(far, mid, near, outline, z, seed, holes=(), density=1., dry=.3, blades=1.):
    """Tonal patchwork of grass inside outline and outside holes, all lists of (x, y).

    z is a height or a function of (x, y); the mid sheet lies 2.5 cm and the near one 5 cm above it.
    dry, a number or a function of (x, y), runs from 0, fresh green, to 1, straw.
    0.2 / 1 / 6 triangles per square metre, or more where the outline has many points.
    """
    from mathutils.geometry import delaunay_2d_cdt
    rng, c, lift, straw = random.Random(seed), Crop(far, mid, near), ground(z), ground(dry)
    rings = [[tuple(q[:2]) for q in ring] for ring in (outline, *holes)]
    edge = lambda ring: zip(ring, ring[1:]+ring[:1])
    x0, y0, x1, y1 = [f(q[i] for q in rings[0]) for f in (min, max) for i in (0, 1)]
    free = lambda q: inside(q, rings[0]) and not any(inside(q, ring) for ring in rings[1:])

    def clear(q, gap):
        for ring in rings:
            for a, b in edge(ring):
                t = max(0, min(1, ((q[0]-a[0])*(b[0]-a[0])+(q[1]-a[1])*(b[1]-a[1]))/(dist(a, b)**2 or 1)))
                if hypot(q[0]-a[0]-(b[0]-a[0])*t, q[1]-a[1]-(b[1]-a[1])*t) < gap:
                    return False
        return True

    def shade(x, y):
        return .12+.8*straw(x, y)+.62*(noise(x*.17, y*.17, 0, seed)-.5)+.42*(noise(x*.55, y*.55, 0, seed+1)-.5)
    for level, rate, up in ((0, .2, 0.), (1, .8*density, .025), (2, max(.5, 5-blades)*density, .05)):
        pts, links = [], []
        step = sqrt(2/(rate*.866))
        for ring in rings:
            first = len(pts)
            for a, b in edge(ring):
                n = max(1, round(dist(a, b)/(step*1.3)))
                pts += [mix(a, b, i/n) for i in range(n)]
            links += [(i, i+1 if i+1 < len(pts) else first) for i in range(first, len(pts))]
        for i in range(int((y1-y0)/(step*.866))+2):
            for j in range(int((x1-x0)/step)+2):
                q = x0+(j+.5*(i % 2)+rng.uniform(-.3, .3))*step, y0+(i+rng.uniform(-.3, .3))*step*.866
                if free(q) and clear(q, step*.45):
                    pts.append(q)
        out, _, faces, *_ = delaunay_2d_cdt(pts, links, [], 0, 1e-6)
        for tri in faces:
            q = [tuple(out[i]) for i in tri]
            m = sum(p[0] for p in q)/3, sum(p[1] for p in q)/3
            if free(m):
                if (q[1][0]-q[0][0])*(q[2][1]-q[0][1]) < (q[1][1]-q[0][1])*(q[2][0]-q[0][0]):
                    q.reverse()
                t = shade(*m)+rng.uniform(-.07, .07)*level
                c.face(level, tone("Grass", t), *((x, y, lift(x, y)+up) for x, y in q))
    for _ in range(round(blades*density*(x1-x0)*(y1-y0)/4)):
        o = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if free(o) and clear(o, .2):
            t = shade(*o)
            for i in range(4):  # a tuft of low blades
                a, long, w = tau*i/4+rng.uniform(-.7, .7), rng.uniform(.09, .2), rng.uniform(.012, .024)
                x, y = o[0]+.03*cos(a), o[1]+.03*sin(a)
                zz, u, v = lift(x, y)+.05, cos(a), sin(a)
                c.face(2, tone("Grass", t+rng.uniform(-.1, .25)), (x+w*v, y-w*u, zz), (x+long*u, y+long*v, zz+long*rng.uniform(.35, .7)), (x-w*v, y+w*u, zz))
    c.plant()


def fallen(near, p, z, r, count, seed, family="Flame"):
    """Petals or dead leaves on the ground within r of p. z is a height or a function of (x, y)."""
    rng, c, lift = random.Random(seed), Crop(near, near, near), ground(z)
    for _ in range(count):
        a, f, b = rng.uniform(0, tau), r*sqrt(rng.random())*rng.uniform(.6, 1.1), rng.uniform(0, tau)
        x, y, w = p[0]+f*cos(a), p[1]+f*sin(a), rng.uniform(.03, .06)
        c.face(2, tone(family, rng.random()), *((q := (x+w*cos(b+tau*i/3), y+w*sin(b+tau*i/3)))+(lift(*q)+.012+.02*(i == 0),) for i in range(3)))
    c.plant()
