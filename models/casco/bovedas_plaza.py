"""Brick plaza, fenced garden, benches, parked cars and two plain statues."""
# SPDX-License-Identifier: CC0-1.0
from math import acos, atan2, ceil, cos, degrees, dist, exp, hypot, pi, radians, sin, sqrt, tan, tau
import random

DIM = dict(
    under=.3, wallInside=.62,                       # how far the brick runs beneath its neighbours
    southWest=(-9.28, 19.4), northBow=(-10., 62.2),  # garden points moved to fit photographs; the first stays 4 m from the stair
    fillets=(3., 2.2, 2.5, 4., 0, 1.2, 1.4, 0),
    kerb=(.36, .15), rail=.8, bar=.18,              # kerb width and rise, fence height and bar pitch
    brick=(.4, .2), turn=22., street=(.32, .16), along=11.9,    # real bricks measure .28 to .31 m; courses follow the south kerb
    fired=.24,                                      # tone of the common brick
    lawn=.46, circle=((1., 44.1), 5.2), basin=((.4, 44.1), 14.), basinSize=(3.5, 5.3),
    base=((7.2, 5.9), 8.), figure=3.1,              # statue steps, their angle, and the figure
)
# Plan positions read from the photographs.
LAMPS = (-7.8, 21.2), (5.1, 27.5), (10.7, 45.), (3.8, 60.4), (-17.7, 57.6), (-14.6, 39.2), (-31.6, 60.8)
TREES = (  # foot, height, crown radius, depth of the crown as a share of the height, lean (degrees, metres), share of red flowers
    ((-16.6, 47.2), 7.7, 6.4, .42, (200, .45), .1), ((-14.5, 57.2), 7.2, 7.8, .4, (20, .5), .06), ((-1., 36.4), 9.5, 6.6, .56, (150, .7), .25),
    ((7.4, 33.4), 8.4, 5.3, .66, (-10, .75), .8), ((10.1, 39.4), 8.8, 4.7, .62, (70, .7), .5), ((-10.7, 38.3), 7.3, 5.2, .45, (250, .5), .3))
FIG = dict(foot=(-34.3, 63.4), crown=(-34.9, 63.7), h=14.4, r=8.4)
BENCHES = ((-7.5, 18.3), (-3., 21.2), (1.1, 23.2), (4.6, 24.4), (9.7, 30.2), (11.4, 34.2), (12.7, 51.7), (12.1, 56.3),
           (6.4, 63.9), (1.4, 63.7), (-5.7, 63.4), (-17.2, 40.4))

MENDS = ((12.9, 34.6), .75), ((-20.6, 28.6), .8), ((-9.4, 71.2), .9), ((9.8, 72.6), .7)      # repairs with new bricks and pale mortar


def unit(a, b):
    r = dist(a, b)
    return (b[0]-a[0])/r, (b[1]-a[1])/r


def fillet(corners, radii, step=1.):
    """Closed ring with rounded corners, in the order given."""
    out, n = [], len(corners)
    for i, (p, r) in enumerate(zip(corners, radii)):
        if not r:
            out.append(p)
            continue
        u, v = unit(p, corners[i-1]), unit(p, corners[(i+1) % n])
        half = acos(max(-1, min(1, u[0]*v[0]+u[1]*v[1])))/2
        m = hypot(u[0]+v[0], u[1]+v[1])
        c = p[0]+(u[0]+v[0])/m*r/sin(half), p[1]+(u[1]+v[1])/m*r/sin(half)
        a = atan2(p[1]+u[1]*r/tan(half)-c[1], p[0]+u[0]*r/tan(half)-c[0])
        k = max(2, ceil((pi-2*half)*r/step))
        out += [(c[0]+r*cos(a+(pi-2*half)*j/k), c[1]+r*sin(a+(pi-2*half)*j/k)) for j in range(k+1)]
    return out


def inside(p, ring):
    odd = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:]+ring[:1]):
        if (ay > p[1]) != (by > p[1]) and p[0] < ax+(p[1]-ay)*(bx-ax)/(by-ay):
            odd = not odd
    return odd


def away(p, line):
    """Distance to an open line of points."""
    best = 1e9
    for a, b in zip(line, line[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        t = max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
        best = min(best, hypot(p[0]-a[0]-t*dx, p[1]-a[1]-t*dy))
    return best


def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)


def frame(p, angle, z=0.):
    """Local axes: along, across to the left, up."""
    c, s = cos(radians(angle)), sin(radians(angle))
    return lambda a, b, h: (p[0]+c*a-s*b, p[1]+s*a+c*b, z+h)


def bar(part, mat, q, z0, z1, r, n=3):
    """Upright bar without caps."""
    ring = [(q[0]+r*cos(tau*j/n), q[1]+r*sin(tau*j/n)) for j in range(n)]
    for a, b in zip(ring, ring[1:]+ring[:1]):
        part.face(mat, (*a, z0), (*b, z0), (*b, z1), (*a, z1))


def block(part, mat, at, x, y, z, top=None, skip=()):
    """Box between pairs of local coordinates. `skip` names faces that nobody sees."""
    (x0, x1), (y0, y1), (z0, z1) = x, y, z
    p = lambda i, j, k: at((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])
    for name, ring in dict(front=((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), right=((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)),
                           back=((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)), left=((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)),
                           top=((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), under=((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))).items():
        if name not in skip:
            part.face(top if top and name == "top" else mat, *(p(*q) for q in ring))


def loft(part, mat, at, rings, n=6):
    """Stacked ovals (x, y, rx, ry, height) closed at the top. `mat` may be a function of angle and height."""
    rows = [[at(x+rx*cos(tau*(j+.5)/n), y+ry*sin(tau*(j+.5)/n), h) for j in range(n)] for x, y, rx, ry, h in rings]
    pick = mat if callable(mat) else lambda *_: mat
    for lo, hi in zip(rows, rows[1:]):
        for j in range(n):
            k = (j+1) % n
            part.face(pick(tau*j/n, lo[j][2]), lo[j], lo[k], hi[k], hi[j])
    part.face(pick(0, rows[-1][0][2]), *rows[-1])


class Site:
    """Outlines, levels and the low mound of the lawn that the other functions share."""
    def __init__(self, e):
        m, k = e.map, e.kit
        self.e, self.kit, self.brick, self.court = e, k, e.level.brick, tuple(e.plan["monument"]["at"])
        g = [tuple(q) for q in m["garden"]["en"]]
        ring = fillet([g[0], DIM["southWest"], g[2], *g[3:7], DIM["northBow"]], DIM["fillets"])
        self.ring = [k.mix(ring[-1], ring[0], .5), *ring]
        self.garden = k.Chain([*self.ring, self.ring[0]])
        self.kerb = self.brick+DIM["kerb"][1]
        self.bed = [self.garden.xy(s, -DIM["kerb"][0]) for s in self.garden.k]
        (w, d), angle = DIM["base"]
        at = frame(tuple(m["arosemena"]["en"]), angle)
        self.base = [at(x*w/2, y*d/2, 0)[:2] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.floor = self.outline(m, e.plan, k)

    def outline(self, m, plan, k):
        """The brick floor, anticlockwise. It ends just under the neighbours."""
        under, r = DIM["under"], plan["seams"]["arcadeFloor"]-DIM["under"]
        west, east = [tuple(q) for q in (plan["arcade"]["ends"]["west"][1], plan["arcade"]["ends"]["east"][0])]
        bearing = lambda q: degrees(atan2(q[1]-self.court[1], q[0]-self.court[0]))
        a0, a1 = bearing(west), bearing(east)
        arc = [(self.court[0]+r*cos(radians(a0+(a1-a0)*i/13)), self.court[1]+r*sin(radians(a0+(a1-a0)*i/13))) for i in range(14)]
        front = k.Line(tuple(plan["vaultFront"]["south"]), tuple(plan["vaultFront"]["north"]))
        c = m["culture"]["en"]
        palace = k.Chain([tuple(c[i]) for i in range(5, 14)])
        # To the north the embassy scene lays its footpath and the brick of the three streets, a little higher.
        north = [tuple(m["parking"]["en"][3]), (-17.95, 102.8), (-15.37, 88.85), (-22.2, 87.55), (-24.1, 89.6), (-33.1, 87.9), (-33.05, 86.95), (-39., 83.5)]
        wall = k.Chain([tuple(q) for q in m["rock"]["west"]])
        a, b = [tuple(q) for q in plan["stair"]["top"]]
        u, side = plan["stair"]["down"], unit(b, a)
        run = plan["stair"]["run"]-1.
        # The floor passes under the last steps and under the edge of the side wall.
        stair = [(b[0]+u[0]*run+side[0]*.2, b[1]+u[1]*run+side[1]*.2), (a[0]+u[0]*run-side[0]*.5, a[1]+u[1]*run-side[1]*.5), (a[0]-side[0]*.5, a[1]-side[1]*.5)]
        rest = [wall.xy(s, -DIM["wallInside"]) for s in wall.k[1:-1]]
        return [*arc, front.xy(-.4, under), front.xy(front.length, under), tuple(m["vaults"]["en"][4]), tuple(plan["seams"]["deckNorth"][0]),
                *(palace.xy(s, under) for s in palace.k), *north, *rest, *stair]

    def lift(self, x, y):
        """Lawn inside the kerb, 7 cm below its top at the edge and a little higher in the middle. Brick outside it."""
        if not inside((x, y), self.bed[:-1]):
            return self.brick
        return self.kerb-.07+.12*smooth(away((x, y), self.bed)/7)

    def beside(self, q, out):
        """Point next to the garden kerb nearest to q, and the outward angle there."""
        g = self.garden
        s = min((g.length*i/900 for i in range(900)), key=lambda s: dist(g.xy(s), q))
        n = g.normal(s)
        return g.xy(s, out), degrees(atan2(n[1], n[0]))

    def gap(self, x, y):
        """Distance to the nearest place where people walk or stop: 0 on the walks, more than 0 beyond them."""
        plan = self.e.plan
        a, b = plan["vaultFront"]["south"], plan["vaultFront"]["north"]
        front = self.kit.Line(tuple(a), tuple(b))
        walks = ((self.garden.p, 1.1 if x < 9 or y > 58 else 2.), ([(-20.8, 26.), (-13.6, 23.6), (-10.4, 17.6), (-6., 16.4), (0, 17.6), (6.4, 20.), (11., 23.6)], 2.),
                 ([(-21., 23.5), (-20.4, 33.5)], 1.9), ([front.xy(1., -1.5), front.xy(45., -1.5)], 1.2), ([(15., 69.), (4., 70.6), (-9., 73.8), (-20.5, 73.2), (-27., 72.4)], .8))
        return max(0., min(away((x, y), line)-r for line, r in walks))


def split(ring, side):
    """Both parts of an outline cut by the line where `side` changes sign: first the positive one."""
    parts = []
    for f in (1, -1):
        out = []
        for a, b in zip(ring, ring[1:]+ring[:1]):
            u, v = f*side(*a), f*side(*b)
            if u >= 0:
                out.append(a)
            if u*v < 0:
                t = u/(u-v)
                out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
        parts.append([q for i, q in enumerate(out) if dist(q, out[i-1]) > .02])
    return parts


def paving(s, T):
    """Two calm floors under the single bricks. Both pavings share one colour field."""
    k, w, z = s.kit, s.kit.weather, s.brick
    slow, damp, patch, rubbed = w.mottle(3, 11., 8., 2), w.mottle(4, 2.6, 2.2, 2), w.mottle(5, 5., 3.4, 2), w.mottle(6, 9., 9., 1)
    shade = lambda x, y: max([0.]+[smooth(1.25-dist((x, y), t[0])/t[2]) for t in TREES]+[smooth(1.2-dist((x, y), FIG["foot"])/8)])
    north = k.Line(*[tuple(q) for q in s.e.map["plaza"]["north"]])
    side = lambda x, y: (x-north.a[0])*north.n[0]+(y-north.a[1])*north.n[1]
    # Dark under the trees, pale where feet rub it, greyer on the street side.
    field = w.coats((w.BRICK, lambda x, y: .36+.07*slow(x, y)+.05*damp(x, y)+.08*shade(x, y)),
                    (lambda x, y: .5*max(0., patch(x, y)-.35), w.BRICK, .18), (lambda x, y: .4*max(0., rubbed(x, y)-.3), w.JOINT, .45),
                    (w.cover(lambda x, y: -side(x, y), .5, .32), w.JOINT, .62))
    plaza, street = split(s.floor, side)
    hole = [s.ring, s.base]
    # What bricks and joints together look like from a few metres.
    seen = lambda x, y: w.mix(field(x, y), w.JOINT(.55), .07)
    middle = [sum(v)/3 for v in zip(seen(0, 20), seen(-24, 45), seen(20, 50))]
    for part, holes in ((plaza, hole), (street, ())):
        for floor, cell, up, calm in ((T.far("brick floor"), 8., 0., .5), (T.mid("brick floor"), 4.6, .005, .25)):
            w.ground(floor, part, z, w.BRICK, lambda x, y: w.mix(seen(x, y), middle, calm), holes, cell, lift=up, adapt=0, grit=0.)
    scattered(s, T.mid("brick pieces"), plaza, field, hole)
    near = T.near("bricks")
    herringbone(s, near, [plaza, *hole], field)
    courses(s, near, [street], field)
    # A pale double course runs from the garden to the court.
    line, top = k.Line((6.6, 23.9), (3.4, 15.2)), z+.037
    course = w.toner(w.BRICK, lambda x, y: w.BRICK(.25+.1*damp(x, y)))
    for i in range(int(line.length/.42)):
        for d in (-.11, .11):
            a, b = .42*i+.007+(d > 0)*.2, .42*(i+1)-.007+(d > 0)*.2
            near.face(course(*line.xy(a, d)), *(line.xyz(t, d+v, top) for t, v in ((a, .1), (b, .1), (b, -.1), (a, -.1))))
    # A pale header course parts the two pavings.
    for i in range(int(north.length/.19)):
        q = [north.xyz(.19*i+u, v, top) for u, v in ((.006, .14), (.184, .14), (.184, -.14), (.006, -.14))]
        if all(inside(p[:2], s.floor) for p in q):
            near.face(course(3*i, 0), *q)
    # Covers in the paving.
    iron, soot = T.mid("covers"), T.near("covers")
    for q, r in (((-10.1, 76.3), .5), ((-3.9, 73.9), .42), ((14.4, 60.4), .36), ((11.2, 21.6), .34)):
        k.lathe(iron, "Iron light", q, z, [(r+.05, 0), (r+.03, .04)], 12)
        for j in range(4):
            a = frame(q, 22, z)
            y, x = r*(-.6+.4*j), r*sqrt(1-(-.6+.4*j)**2)-.05
            soot.face("Soot", a(-x, y-.03, .045), a(x, y-.03, .045), a(x, y+.03, .045), a(-x, y+.03, .045))


def lattice(ring, angle):
    """Map from the lines of a bond to the plan, and the box that the outline fills along those lines."""
    c, d = cos(radians(angle)), sin(radians(angle))
    turned = [(c*x+d*y, c*y-d*x) for x, y in ring]
    return lambda x, y: (c*x-d*y, d*x+c*y), [f(q[i] for q in turned) for i in (0, 1) for f in (min, max)]


def scattered(s, part, ring, field, holes):
    """Middle level: a few pieces darker or paler than the floor."""
    w, rng, pick = s.kit.weather, random.Random(13), s.kit.weather.painter(s.kit.weather.BRICK)
    at, box = lattice(ring, DIM["turn"])
    for x, y, a, b in w.bond("herringbone", 2.4, 1.2, box):
        q = [at(u, v) for u, v in ((x, y), (x+a, y), (x+a, y+b), (x, y+b))]
        if rng.random() < .13 and all(inside(p, ring) and not any(inside(p, h) for h in holes) for p in q):
            part.face(pick(w.mix(field(*q[0]), w.BRICK(rng.choice((.2, .28, .5, .58))), rng.uniform(.3, .6)))[0], *((*p, s.brick+.009) for p in q))


def ribbons(part, mat, rings, angle, first, pitch, wide, z):
    """Straight strips across a floor, `pitch` apart, cut where they leave the outline or meet a hole."""
    at, box = lattice(rings[0], angle)
    for i in range(ceil((box[2]-first)/pitch), int((box[3]-first)//pitch)+1):
        y = first+pitch*i
        for a, b in crossings(rings, at, y):
            if b-a > .05:
                part.face(mat(i) if callable(mat) else mat, *((*at(u, y+v), z) for u, v in ((a, -wide/2), (b, -wide/2), (b, wide/2), (a, wide/2))))


def brickwork(s, seed):
    """Tone of a single brick from the colour of the floor there: most differ a little, some are orange, plum or dusty."""
    w, rng = s.kit.weather, random.Random(seed)
    pick = w.painter(w.BRICK)

    def fired(v):
        r, v = rng.random(), [c*(1+.12*rng.gauss(0, 1)) for c in v]
        if r < .04:
            return rng.choice(("Stone plum", "Stone plum", "Old brick 10"))
        if r < .34:
            v = w.mix(v, w.BRICK(rng.uniform(.03, .22)), rng.uniform(.4, .9))
        elif r < .72:
            v = w.mix(v, w.BRICK(rng.uniform(.42, .64)), rng.uniform(.3, .8))
        return pick(v)[0]
    return fired, rng


def herringbone(s, part, rings, field):
    """Bricks laid two by two at right angles. Long strips carry the joints of both directions. Where a joint would cross a
    brick, a diagonal strip hides it. So a third of the usual faces draws every joint, and the rest serve the tones."""
    w, z, (fired, rng) = s.kit.weather, s.brick, brickwork(s, 11)
    (long, wide), turn = DIM["brick"], DIM["turn"]
    region, (at, box) = w.Region([w.plan(r) for r in rings]), lattice(rings[0], turn)
    base, sand, diagonal = w.BRICK.tone(DIM["fired"]), w.mottle(27, 7., 7., 2), wide/sqrt(2)
    dark = w.BRICK.names[9], w.BRICK.names[10], w.JOINT.names[3], w.BRICK.names[9]
    w.ground(part, rings[0], z, w.BRICK, lambda x, y: w.BRICK.rgb[w.BRICK.names.index(base)], rings[1:], 9., lift=.012, adapt=0, grit=0.)
    ribbons(part, lambda i: dark[i % 4], rings, turn, 0, wide, .011, z+.016)
    ribbons(part, base, rings, turn+45, -2.5*diagonal, 4*diagonal, diagonal, z+.02)
    ribbons(part, lambda i: dark[i*3 % 4], rings, turn+90, 0, wide, .011, z+.024)
    ribbons(part, base, rings, turn+45, -.5*diagonal, 4*diagonal, diagonal, z+.028)
    worn, stain = w.mottle(24, 2.2, 1.7, 2), w.mottle(25, 1.5, 1.2, 2)
    for x, y, a, b in w.bond("herringbone", long, wide, box):
        m = at(x+a/2, y+b/2)
        if not w.inside(m, region.rings):
            continue
        near = exp(-s.gap(*m)/3.)
        if a > b and rng.random() < .42+.53*near:
            # The strips that hide a joint also hide half of the long side of every other brick.
            q = [at(x-.004, y-.006), at(x+wide+.004, y), at(x-.004, y+.006)]
            if all(w.inside(p, region.rings) for p in q):
                part.face(rng.choice(dark) if sand(*m) < .35 else w.JOINT.names[1], *((*p, z+.032) for p in q))
        mend = min(dist(m, q)/r for q, r in MENDS) < 1.
        rub, soot = smooth(1.6*worn(*m)-.5), smooth(2.2*stain(*m)-1.3)
        if mend or rng.random() < (.1+.24*near)*(1+.9*max(rub, soot)):
            v = w.mix(w.mix(field(*m), w.JOINT(.3), .3*rub), w.BRICK(.78), .55*soot)
            if mend:
                v = w.BRICK(.17)
                for r in region.cut([at(*q) for q in ((x, y), (x+a, y), (x+a, y+b), (x, y+b))]):
                    part.face(w.JOINT.names[1], *((*p, z+.032) for p in r))
            j = .01 if mend else .006
            for r in region.cut([at(*q) for q in ((x+j, y+j), (x+a-j, y+j), (x+a-j, y+b-j), (x+j, y+b-j))]):
                part.face(fired(v), *((*p, z+(.036 if mend else .032)) for p in r))


def courses(s, part, rings, field):
    """Street side: staggered courses of small bricks. The strips across it carry the short joints of every other course."""
    w, z, (fired, rng) = s.kit.weather, s.brick, brickwork(s, 12)
    (long, wide), turn = DIM["street"], DIM["along"]
    region, (at, box) = w.Region([w.plan(r) for r in rings]), lattice(rings[0], turn)
    base = w.BRICK.tone(DIM["fired"]+.08)
    w.ground(part, rings[0], z, w.BRICK, lambda x, y: w.BRICK.rgb[w.BRICK.names.index(base)], (), 9., lift=.012, adapt=0, grit=0.)
    ribbons(part, w.BRICK.names[9], rings, turn+90, 0, long, .01, z+.016)
    ribbons(part, base, rings, turn, 1.5*wide, 2*wide, wide, z+.02)
    ribbons(part, lambda i: w.BRICK.names[9 if i % 3 else 10], rings, turn, 0, wide, .009, z+.024)
    for x, y, a, b in w.bond("running", long, wide, box):
        m = at(x+a/2, y+b/2)
        ends = [at(x+u, y+v) for u, v in ((.005, .006), (a-.005, .006), (a-.005, b-.006), (.005, b-.006))]
        if not all(w.inside(p, region.rings) for p in ends):
            continue
        close = exp(-away(m, [(-30., 82.), (-20., 79.5), (-6., 80.5), (9., 84.), (8., 98.)])/4.)
        if round(y/wide) % 2 and rng.random() < .12+.88*close:
            part.face(w.BRICK.names[9], *((*at(x+u, y+v), z+.024) for u, v in ((-.007, .006), (.007, .006), (0, b-.005))))
        if rng.random() < .04+.16*close:
            part.face(fired(field(*m)), *((*p, z+.024) for p in ends))


def crossings(rings, at, y):
    """Where the line at height y of a lattice passes through outlines, as pairs along the lattice."""
    o, u = at(0, 0), at(1, 0)
    c, d = u[0]-o[0], u[1]-o[1]
    hits = []
    for ring in rings:
        turned = [(c*p+d*q, c*q-d*p) for p, q in ring]
        hits += [a[0]+(y+.0003-a[1])*(b[0]-a[0])/(b[1]-a[1]) for a, b in zip(turned, turned[1:]+turned[:1]) if (a[1] > y+.0003) != (b[1] > y+.0003)]
    hits.sort()
    return zip(hits[::2], hits[1::2])


def kerb(s, T):
    """Brick kerb round the garden: a course on edge over the face."""
    g, w, W = s.garden, DIM["kerb"][0], s.kit.weather
    worn = W.toner(W.BRICK, lambda x, y, n=W.mottle(21, 1.4, 1.4, 2): W.BRICK(.36+.12*n(x, y)))
    far, near = T.far("garden kerb"), T.near("kerb bricks")
    for a, b in zip(g.k, g.k[1:]):
        p, q = [(t, *g.xy(t)) for t in (a, b)]
        far.face(worn(*p[1:]), g.xyz(a, 0, s.brick), g.xyz(b, 0, s.brick), g.xyz(b, 0, s.kerb), g.xyz(a, 0, s.kerb))
        far.face(worn(*q[1:]), g.xyz(a, 0, s.kerb), g.xyz(b, 0, s.kerb), g.xyz(b, -w, s.kerb), g.xyz(a, -w, s.kerb))
        T.mid("garden kerb").face(worn(*p[1:]), g.xyz(b, -w, s.kerb-.1), g.xyz(a, -w, s.kerb-.1), g.xyz(a, -w, s.kerb), g.xyz(b, -w, s.kerb))
    rng = random.Random(77)
    m = int(g.length/.4)
    for i in range(m):
        a, b = g.length*i/m+.007, g.length*(i+1)/m-.007
        f, h = worn(3*i, 0), s.kerb+rng.uniform(.005, .011)
        if i % 2:
            near.face(f, g.xyz(a, -.006, h), g.xyz(b, -.006, h), g.xyz(b, .012-w, h), g.xyz(a, .012-w, h))
            near.face(f, g.xyz(a, .01, h-.05), g.xyz(b, .01, h-.05), g.xyz(b, -.006, h), g.xyz(a, -.006, h))
            near.face(f, g.xyz(a, .006, s.brick+.02), g.xyz(b+.4, .006, s.brick+.02), g.xyz(b+.4, .006, s.kerb-.06), g.xyz(a, .006, s.kerb-.06))
        # Joints of the course on edge.
        for u in (0, .2):
            v = (-.004, .014-w) if i % 3 else (.014-w, -.004)
            near.face("Old brick 10", *[g.xyz(a+u+d, e, s.kerb+.016) for d, e in ((-.007, v[0]), (.007, v[0]), (0, v[1]))][::1 if i % 3 else -1])


def fence(s, F):
    """Black railing on the middle of the kerb."""
    g, z, h, d = s.garden, s.kerb, DIM["rail"], -.17
    n = int(g.length/DIM["bar"])
    for a, b in zip(g.k, g.k[1:]):
        for dz, r in ((.11, .013), (h, .02)):
            u = g.normal((a+b)/2)
            s.kit.tube(F.mid("railing"), "Iron", [g.xyz(a, d, z+dz), g.xyz(b, d, z+dz)], r, (*u, 0), 3)
    for i in range(n):
        t = g.length*i/n
        q, u = g.xy(t, d), g.normal(t)
        if i % 15:
            # Two faces at a right angle read as a square bar from any side.
            for v in ((.7, .7), (-.7, .7)):
                c = .012*(u[0]*v[0]-u[1]*v[1]), .012*(u[0]*v[1]+u[1]*v[0])
                F.near("railing").face("Iron", (q[0]-c[0], q[1]-c[1], z+.1), (q[0]+c[0], q[1]+c[1], z+.1), (q[0]+c[0], q[1]+c[1], z+h), (q[0]-c[0], q[1]-c[1], z+h))
        else:
            bar(F.mid("railing"), "Iron", q, z, z+h+.05, .024, 3)
            s.kit.lathe(F.near("railing"), "Iron", q, z+h+.045, [(.045, 0), (0, .05)], 4)


def hedge(s, P, path, w, h, seed, family, tone, blooms, s0, s1, d=0., both=False, step=1.7, long=6., leaf=.18):
    """Clipped hedge. A lumpy body carries sprays and small leaves that lean any way, with a few flowers."""
    f, rng = s.kit.flora, random.Random(seed)
    parts = [get("hedges") for get in (P.far, P.mid, P.near)]
    outline = (.5, 0), (.5, .72), (.3, 1.), (-.3, 1.), (-.5, .72), (-.5, 0)
    run = [0.]
    for (a, b), (u, v) in zip(outline, outline[1:]):
        run.append(run[-1]+hypot((u-a)*w, (v-b)*h))

    def at(t, v, out=0.):
        """Point at t along the path and v metres round the section, from the foot on the right over the top."""
        i = max(j for j in range(5) if run[j] <= v+1e-9)
        g = min(1., (v-run[i])/(run[i+1]-run[i]))
        (a, b), (e, n) = outline[i], outline[i+1]
        lump = 1+.34*(f.noise(t*.9, v*1.3, 0, seed)-.5)
        u = d+(a+(e-a)*g)*w*lump+out*(1 if i < 2 else -1 if i > 2 else 0)
        q = path.xy(t, u)
        return *q, s.lift(*path.xy(t, d))+(b+(n-b)*g)*h*(1+.3*(f.noise(t*.6, 3, 0, seed+1)-.5))+(out if i in (1, 2, 3) else 0)
    shade = lambda t, v, up=0.: f.tone(family, tone+.5*(f.noise(t*.8, v*1.5, 0, seed+2)-.5)+.16*(v/run[2] if v < run[2] else 1)+up)
    ends = run[-1]
    for part, gap, stops in ((parts[0], long, (0, run[2], run[3], ends) if both else (0, run[2], run[3])),
                             (parts[1], step, (0, run[1], run[2], run[3], ends) if both else (0, run[1], (run[2]+run[3])/2, run[4]))):
        n = ceil((s1-s0)/gap)
        cuts = [s0+(s1-s0)*i/n for i in range(n+1)]
        if gap == long:
            bends = s.kit.cuts(path, s0, s1)
            cuts = [t for i, t in enumerate(bends) if i in (0, len(bends)-1) or t-bends[i-1] > 1.4 or i % 2]
        for a, b in zip(cuts, cuts[1:]):
            for u, v in zip(stops, stops[1:]):
                part.face(shade((a+b)/2, (u+v)/2, -.05 if v < run[2]+.01 else -.12), at(a, u, -.07), at(b, u, -.07), at(b, v, -.07), at(a, v, -.07))
    # Broad dark sprays close the body. Small slim leaves in many tones stand over them.
    for size, slim, up, low, high, share, back in ((leaf*1.6, .5, -.12, .01, .03, .8, .8 if both else .3), (leaf, .36, .03, .03, .1, 1.05, 1. if both else .25)):
        y = 0.
        while y < ends-size:
            n = round((s1-s0)/size*share*(1. if y < run[3] else back))
            for i in range(n):
                t = s0+(s1-s0)*(i+rng.uniform(.1, .9))/n
                # A leaf leans any way but down. On top some stand up.
                turn = rng.uniform(-1.8, 1.8)+(pi if y > (run[2]+run[3])/2 else 0)
                wide, tall = size*slim*rng.uniform(.8, 1.15), size*rng.uniform(1., 1.6)
                v0, crown = y+size*rng.uniform(.2, .8), run[2] < y+size < run[3]+size
                q = [at(min(s1, max(s0, t+u*cos(turn)-v*sin(turn))), min(ends, max(0., v0+u*sin(turn)+v*cos(turn))), out)
                     for u, v, out in ((-wide, -.4*tall, low), (wide, -.4*tall, low), (0, .6*tall, rng.uniform(low, high)+(rng.uniform(.03, .13) if crown else 0)))]
                parts[2].face(shade(t, y, up+rng.uniform(-.13, .17)*(slim < .4 or .4)), *q)
            y += size*1.05
    for _ in range(round((s1-s0)*.75) if blooms else 0):
        t, v, mat = rng.uniform(s0, s1), rng.uniform(run[1], run[4] if both else run[3]), rng.choice(blooms)
        for _ in range(3):
            o = at(t+rng.uniform(-.09, .09), v+rng.uniform(-.06, .06), .07)
            a, r = rng.uniform(0, tau), rng.uniform(.045, .07)
            parts[2].face(f.tone(mat, rng.uniform(.2, .9)), *((o[0]+r*cos(a+j), o[1]+r*sin(a+j), o[2]+r*rng.uniform(-.4, .8)) for j in (0, 2.1, 4.2)))


def lawn(s, P):
    """One green with thousands of short strokes in the next tones, worn soil under the trees, and tufts where no mower comes."""
    f, w, lift, rng = s.kit.flora, s.kit.weather, s.lift, random.Random(91)
    slow, damp, dry = w.mottle(8, 9., 7., 2), w.mottle(9, 2.4, 2.4, 2), w.mottle(10, 5., 4., 2)
    # The open south end is a little paler.
    tone = lambda x, y: DIM["lawn"]+.05*slow(x, y)+.03*damp(x, y)+.09*max(0., dry(x, y))*(.4+.6*smooth((36-y)/9))
    p, angle = DIM["basin"]
    a, b = DIM["basinSize"]
    pit = [frame(p, angle)(x*a/2, y*b/2, 0)[:2] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    edge = [s.garden.xy(t, .03-DIM["kerb"][0]) for t in s.garden.k[:-1]]
    for part, cell, up in ((P.far("lawn"), 9., 0.), (P.mid("lawn"), 4.4, .025), (P.near("lawn"), 4.4, .05)):
        points, tris, _ = w.mesh([w.plan(edge), w.plan(pit)], cell, 5)
        for t in tris:
            q = [points[i] for i in t]
            part.face(f.tone("Clipped leaf", DIM["lawn"] if up == .05 else .5*(DIM["lawn"]+tone(*w.middle(q)))), *((x, y, lift(x, y)+up) for x, y in q))
    near, free = P.near("grass blades"), lambda q: inside(q, s.bed[:-1]) and not inside(q, pit)
    # Soil at the foot of each tree, with a thin olive rim where the grass begins.
    bare = lambda q, a, r: r*(.75+.5*f.noise(1.7*cos(a)+q[0], 1.7*sin(a)+q[1], 0, 7))
    rings = [(t[0], .15*t[2]+.9) for t in TREES]
    for q, r in rings:
        for i in range(16):
            u, v = tau*i/16, tau*(i+1)/16
            at = lambda a, g, up: (lambda x, y: (x, y, lift(x, y)+up))(q[0]+g*bare(q, a, r)*cos(a), q[1]+g*bare(q, a, r)*sin(a))
            near.face("Soil", (*q, lift(*q)+.066), at(u, 1, .064), at(v, 1, .064))
            near.face(f"Grass {rng.choice((0, 1, 1, 2))}", at(u, .98, .062), at(u, rng.uniform(1.15, 1.4), .058), at(v, .98, .062))
    spots = [(q[0]+v*cos(a), q[1]+v*sin(a)) for q, r in [(t[0], 1.3) for t in TREES]+[(q, .42) for q in LAMPS[:6]]
             for a, v in ((rng.uniform(0, tau), r+abs(rng.gauss(0, .4))) for _ in range(9))]
    # Along the kerb, where the fence keeps the mower out, and behind the hedge.
    spots += [s.garden.xy(rng.uniform(0, s.garden.length), rng.choice((-.42, -.42, -1.2))-rng.uniform(0, .1)) for _ in range(200)]
    for x, y in filter(free, spots):
        z, light, a = lift(x, y)+.045, tone(x, y)+rng.uniform(-.1, .16), rng.uniform(0, tau)
        for j in range(3):
            b, high, u = a+tau*j/3+rng.uniform(-.5, .5), rng.uniform(.07, .17), rng.uniform(.03, .09)
            near.face(f.tone("Clipped leaf", light+.06*j), (x-.02*sin(b), y+.02*cos(b), z), (x+.02*sin(b), y-.02*cos(b), z), (x+u*cos(b), y+u*sin(b), z+high))
    # Strokes in the next tones, densest where people look over the fence. They gather in light and dark patches.
    for _ in range(3000):
        x, y = s.garden.xy(rng.uniform(0, s.garden.length), -1.15-abs(rng.gauss(0, 4.2)))
        a, long, wide = rng.uniform(0, tau), rng.uniform(.12, .3), rng.uniform(.035, .08)
        q = [(x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)) for u, v in ((-long, -wide), (long, 0), (-.5*long, wide))]
        if all(map(free, q)) and all(dist((x, y), c) > 1.8*r for c, r in rings):
            step = tone(x, y)-DIM["lawn"]+rng.gauss(0, .06)
            near.face(f.tone("Clipped leaf", DIM["lawn"]+(max(.084, step) if step > 0 else min(-.084, step))), *((*p, lift(*p)+(.056 if i else .062)) for i, p in enumerate(q)))


def garden(s, P, T):
    """Lawn, hedges and bushes. The trees and lamps are in bovedas_trees.py."""
    k, f, g, lift = s.kit, s.kit.flora, s.garden, s.lift
    lawn(s, P)
    # Lime green along the fence, dark green across the lawn.
    hedge(s, P, g, .62, .58, 5, "Clipped leaf", .48, ("Flame", "Orange", "Flame"), 0, g.length, -.78, leaf=.142)
    centre, r = DIM["circle"]
    inner = [(k.Arc(centre, r, 198, 422, 2.8), .9, .6, ("Pink", "Flame", "Snow"))]
    inner += [(k.Chain(line), w, h, bloom) for line, w, h, bloom in (([(-4.7, 44.6), (-2.6, 47.8), (.6, 50.2), (4.5, 54.3), (10., 57.9)], 1.15, .72, ("Yellow", "Yellow", "Snow")),
             ([(3.6, 48.9), (6.1, 52.6), (10.3, 55.6)], .95, .66, ("Yellow",)), ([(-15.1, 41.4), (-5.2, 42.)], .85, .55, ()), ([(-15.1, 43.3), (-4.3, 43.5)], .85, .55, ()))]
    for i, (path, w, h, bloom) in enumerate(inner):
        hedge(s, P, path, w, h, 20+i, "Hedge leaf", .3, bloom, 0, path.length, both=True, step=1.5, leaf=.24)
    for i, (q, r, h, bloom) in enumerate((((9.6, 47.3), 1.2, 2., ()), ((6.7, 53.6), .75, 1.3, ("Pink",)), ((3.7, 46.6), .7, .95, ("Pink", "Flame")),
                                          ((-2.2, 47.2), .6, .9, ("Flame",)), ((3.4, 41.4), .55, .8, ("Snow",)), ((.6, 57.4), .5, 1.3, ()), ((-19.6, 50.3), .5, .6, ()))):
        f.shrub(P.far("bushes") if r > 1 else None, P.mid("bushes"), P.near("bushes"), q, lift(*q), r, h, 200+i, .5, flowers=bloom, share=.2)
    basin(s, T)


def basin(s, T):
    """Dry basin in the ring: green rim, a rusty grating over red tiles and a loose concrete lid."""
    k, W = s.kit, s.kit.weather
    p, angle = DIM["basin"]
    a, b = [v/2 for v in DIM["basinSize"]]
    at = frame(p, angle, s.lift(p[0]-a-.2, p[1]))
    mid, near = T.mid("basin"), T.near("basin")
    for x, y in (((-a, a), (-b, .16-b)), ((-a, a), (b-.16, b)), ((-a, .16-a), (.16-b, b-.16)), ((a-.16, a), (.16-b, b-.16))):
        block(mid, "Green iron", at, x, y, (-.12, .3), skip=("under",))
    tile = W.toner(W.BRICK, lambda x, y, n=W.mottle(31, .8, .8, 2): W.BRICK(.62+.12*n(x, y)))
    n = 5
    for i in range(3):
        for j in range(n):
            x0, y0, dx, dy = -a+.16+(2*a-.32)*i/3, -b+.16+(2*b-.32)*j/n, (2*a-.32)/3, (2*b-.32)/n
            mid.face(tile(x0, y0), at(x0, y0, -.1), at(x0+dx, y0, -.1), at(x0+dx, y0+dy, -.1), at(x0, y0+dy, -.1))
    T.far("basin").face("Stone red", *(at(x, y, -.115) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))))
    stone = W.toner(*W.concrete(6))
    lid = [(-1.5, .9, .32), (1.55, .7, .36), (1.7, 2.35, .4), (-1.4, 2.5, .34)]
    top = [at(x, y, h+.05) for x, y, h in lid]
    low = [at(*q) for q in lid]
    mid.face(stone(1, 1), *top)
    for i in range(4):
        mid.face(stone(i, 4), low[i], low[(i+1) % 4], top[(i+1) % 4], top[i])
    ax, ay = [(at(*v, 0)[0]-at(0, 0, 0)[0], at(*v, 0)[1]-at(0, 0, 0)[1], 0) for v in ((1, 0), (0, 1))]
    for i in range(1, 8):
        x = -a+2*a*i/8
        k.tube(near, "Stone tan", [at(x, .1-b, .25), at(x, .8, .25)], .013, ax, 3)
    for i in range(1, 9):
        y = -b+(b+.8)*i/9
        k.tube(near, "Paving light" if i in (3, 6) else "Rock rust", [at(.1-a, y, .27), at(a-.1, y, .27)], .024 if i in (3, 6) else .013, ay, 3)


def bench(k, F, q, facing, slat, length=1.85):
    """Slatted bench on three cast frames with scrolled arms. Sitters look along `facing`."""
    z = q[2]
    at = frame(q, facing-90, z)
    side = tuple(v-o for v, o in zip(at(1, 0, 0), at(0, 0, 0)))
    mid, near = F.mid("benches"), F.near("benches")

    def plank(part, mat, x0, x1, b, h, wide, thick, tilt, under=0):
        """Board centred at (b, h) in the side view, `tilt` degrees from level."""
        c, s = cos(radians(tilt)), sin(radians(tilt))
        ring = [(b+u*wide/2*c-v*thick/2*s, h+u*wide/2*s+v*thick/2*c) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for (y0, h0), (y1, h1) in list(zip(ring, ring[1:]+ring[:1]))[under:]:
            part.face(mat, at(x1, y0, h0), at(x0, y0, h0), at(x0, y1, h1), at(x1, y1, h1))
        for x, ends in ((x0, ring), (x1, ring[::-1])):
            if abs(x) == w:
                near.face(mat, *(at(x, *p) for p in ends))

    w = length/2
    for i in range(5):
        plank(near if i % 2 else mid, slat, -w, w, -.19+.108*i, .45-.02*sin(pi*i/4)+.008*i, .084, .034, 4-3*i, 1)
    for i, h in enumerate((.63, .8)):
        for x0, x1 in ((-w, -.03), (.03, w)):
            plank(mid, slat, x0, x1, -.285-.05*i, h, .135, .03, 107)
    for x in (-w+.12, 0, w-.12):
        cast = lambda part, pts, r, n=3: k.tube(part, "Iron", [at(x, *p) for p in pts], r, side, n)
        # Curved legs on spread feet. The middle frame has no arms.
        cast(mid, [(-.39, .02), (-.27, .13), (-.2, .4), (-.375, .95)], .024)
        cast(mid, [(.36, .02), (.23, .14), (.26, .41)], .024)
        cast(near, [(-.25, .19), (.22, .19)], .013)
        if x:
            cast(near, [(-.23, .4), (.27, .425)], .022)
            cast(near, [(-.31, .66), (-.1, .71), (.16, .69), (.31, .6), (.27, .5), (.17, .52), (.2, .6)], .021)
            cast(near, [(.24, .42), (.08, .55), (-.13, .69)], .013)


def furniture(s, F, P):
    k, f, z = s.kit, s.kit.flora, s.brick
    for i, q in enumerate(BENCHES):
        p, a = s.beside(q, .5)
        # The seats have been painted black and orange-red in turn. Both show in the photographs.
        bench(k, F, (*p, z), a, "Slat" if 0 < i < 6 else "Timber black")
    for q in ((12.67, 49.), (12.5, 54.2)):
        p, a = s.beside(q, .72)
        k.box(F.mid("tables"), "Timber old" if q[1] < 50 else "Timber black", p, a+3, (.66, .66), z+.7, z+.75)
        k.lathe(F.near("tables"), "Iron", p, z, [(.24, 0), (.22, .03), (.06, .06), (.045, .4), (.05, .64), (.16, .7)], 8, cap=False)
    for i, (q, h, plant, pot, size) in enumerate((((12.76, 50.3), 1.7, "palm", "Pot", .52), ((12., 55.2), 1.05, "shrub", "Pot", .5), ((9.9, 63.4), 1.75, "palm", "Pot", .55),
                                                  ((12.9, 36.9), 2.5, "palm", "Pot", .58))):
        p, a = s.beside(q, .55)
        f.potted(P.near("pots") if plant == "shrub" else P.mid("pots"), P.near("pots"), p, z, h, 60+i, plant, pot, size, a+4)
    # Slatted bins in an iron frame, one tall bin with a domed lid.
    for q, mat in (((-1.8, 21.1), "Slat"), ((12.8, 38.), "Slat"), ((12.8, 49.7), "Timber black"), ((-20.6, 48.), "Timber black")):
        p, a = s.beside(q, .42)
        k.lathe(F.mid("bins"), mat, p, z, [(.2, .2), (.23, .72)], 10)
        k.lathe(F.near("bins"), "White shade", p, z, [(.25, .64), (.262, .74), (.2, .765)], 10, cap=False)
        k.lathe(F.near("bins"), "Soot", p, z, [(.2, .73), (0, .728)], 10)
        for j in range(10):
            b = tau*(j+.5)/10
            u = lambda r, h, w: (p[0]+r*cos(b)-w*sin(b), p[1]+r*sin(b)+w*cos(b), z+h)
            F.near("bins").face("Iron", u(.196, .2, -.012), u(.196, .2, .012), u(.226, .7, .012), u(.226, .7, -.012))
        for v in (-1, 1):
            q = frame(p, a+90, z)(.29*v, 0, 0)
            bar(F.mid("bins"), "Iron", q, z, z+.98, .02, 4)
        q = frame(p, a+90, z)
        F.near("bins").face("Iron", q(-.29, -.02, .95), q(.29, -.02, .95), q(.29, -.02, .99), q(-.29, -.02, .99))
        F.near("bins").face("Iron", q(.29, .02, .95), q(-.29, .02, .95), q(-.29, .02, .99), q(.29, .02, .99))
    q = s.garden.xy(min(s.garden.k, key=lambda t: dist(s.garden.xy(t), (12., 38.8)))-2.6, -1.35)
    k.lathe(F.mid("tall bin"), "Iron", q, s.lift(*q), [(.27, 0), (.27, .82), (.3, .84), (.3, .9), (.22, 1.02), (0, 1.08)], 12)
    F.near("tall bin").prism("Soot", [frame(q, 22)(x, y, 0)[:2] for x, y in ((-.31, -.13), (.31, -.13), (.31, .13), (-.31, .13))], s.lift(*q)+.86, s.lift(*q)+.95)
    # Green box on a post, two blank signs and a floodlight mast.
    p, a = s.beside((2.4, 22.9), .28)
    bar(F.mid("box on a post"), "Green iron", p, z, z+1.02, .027, 5)
    k.box(F.mid("box on a post"), "Green iron", p, a, (.27, .22), z+1., z+1.3)
    k.box(F.near("box on a post"), "Iron light", p, a, (.285, .16), z+1.12, z+1.21)
    k.box(F.near("box on a post"), "Iron light", p, a, (.33, .28), z+1.3, z+1.325)
    for q, a, m, size, h in (((8.3, 60.9), 105, "Trim grey", (.03, .34), 1.75), ((-3.9, 62.4), 92, "Timber old", (.04, .62), 1.25)):
        y = s.lift(*q)
        bar(F.mid("signs"), "Trim grey", q, y-.02, y+h, .024, 5)
        k.box(F.mid("signs"), m, frame(q, a)(.045, 0, 0)[:2], a, size, y+h-.45, y+h)
    q = -5.7, 57.5
    y = s.lift(*q)
    k.rod(F.mid("mast"), "Iron light", (*q, y), (*q, y+8.7), .08, 6, .05)
    bar(F.far("mast"), "Iron light", q, y, y+8.65, .05)
    for dz, a in ((8.05, 30), (8.45, -25)):
        k.box(F.mid("mast"), "Trim grey", (q[0]+.25*cos(radians(a)), q[1]+.25*sin(radians(a))), a, (.3, .42), y+dz, y+dz+.24)
    for q, r in (((-3.4, 60.3), .5), ((7.6, 60.5), .42)):
        k.box(F.mid("slabs"), "Granite", q, 20, (r*2, r*1.5), s.lift(*q)-.03, s.lift(*q)+.09, "Paving dark")
    q = -24.4, 84.7
    k.lathe(F.mid("bollards"), "Iron", q, z+.016, [(.075, 0), (.06, .8), (.03, .95)], 6)
    k.lathe(F.near("bollards"), "Iron", q, z+.016, [(.17, 0), (.17, .03), (.08, .07)], 8, cap=False)
    k.lathe(F.near("bollards"), "Iron", q, z+.016, [(.066, .77), (.09, .8), (.035, .95)], 6)
    q = -8.9, 77.9
    k.lathe(F.mid("hydrant"), "Kerb yellow", q, z+.016, [(.17, 0), (.17, .05), (.11, .07), (.11, .46), (.15, .5), (.13, .6), (.05, .68), (.045, .73)], 8)
    for a in (20, 110):
        k.box(F.near("hydrant"), "Kerb yellow" if a == 20 else "Aqua metal", q, a, (.36, .11), z+.33, z+.44)
    booth(s, F)


def booth(s, F):
    """Telephone booth at the bend of the low wall: grey metal frames, glass below, open towards the plaza, no words."""
    k, z = s.kit, s.brick+.016
    q, a = (-34.3, 69.), 8
    at, mid, near = frame(q, a, z), F.mid("booth"), F.near("booth")
    k.box(mid, "Paving dark", q, a, (1.1, 1.1), z-.01, z+.1)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.box(mid, "Trim grey", at(x*.43, y*.43, 0)[:2], a, (.05, .05), z+.1, z+2.12)
    k.box(mid, "Trim grey", q, a, (.94, .94), z+2.08, z+2.36, "Paving light")
    for b in (0, 90, 180, 270):
        p = frame(q, a+b, z)
        pane = lambda mat, y0, y1, h0, h1, d=.43: near.face(mat, p(d, y0, h0), p(d, y1, h0), p(d, y1, h1), p(d, y0, h1))
        pane("Canvas blue" if b % 180 else "Flower yellow", -.41, .41, 2.12, 2.32, .476)
        if b:
            pane("Tarpaulin", -.4, .4, .18, .62, .42)
            for h in (.15, .64, 1.14, 1.62):
                pane("Trim grey", -.41, .41, h-.025, h+.025)
            for y in (-.14, .14):
                pane("Trim grey", y-.012, y+.012, .12, 2.08, .436)
    block(near, "Iron light", at, (-.38, -.24), (-.16, .16), (1., 1.62))
    block(near, "Soot", at, (-.25, -.19), (-.13, -.06), (1.12, 1.52))
    k.box(near, "Iron", at(-.28, .3, 0)[:2], a, (.24, .2), z+.98, z+1.)


def small(s, F):
    """What people have put down for the day: road cones before the embassy and a stall by the garden."""
    k, z = s.kit, s.brick
    for i, q in enumerate(((-30.7, 78.2), (-29.15, 78.5), (-27.4, 79.), (-23.4, 79.4), (-21.8, 79.8), (-3.2, 95.2), (-1.6, 95.6))):
        cone, base = F.mid("cones"), z+.028
        k.box(cone, "Flower red", q, 17*i, (.38, .38), base-.01, base+.035)
        side = [(.135, .035), (.093, .3), (.075, .41), (.06, .5), (.047, .58), (.025, .73)]
        for (r0, h0), (r1, h1), mat in zip(side, side[1:], ("Flower red", "Snow 5", "Flower red", "Snow 5", "Flower red")):
            for j in range(7):
                u, v = [(cos(tau*(j+d)/7), sin(tau*(j+d)/7)) for d in (0, 1)]
                cone.face(mat, *((q[0]+r*c[0], q[1]+r*c[1], base+h) for c, r, h in ((u, r0, h0), (v, r0, h0), (v, r1, h1), (u, r1, h1))))
    # Green canopy on four posts over a table with a red cloth and two blank boards.
    p, a = s.beside((-20.6, 59.), 2.3)
    at, mid = frame(p, a-90, z+.016), F.mid("stall")
    corner = [(-1.45, -1.45), (1.45, -1.45), (1.45, 1.45), (-1.45, 1.45)]
    for (x, y), (u, v) in zip(corner, corner[1:]+corner[:1]):
        bar(mid, "Trim grey", at(x, y, 0)[:2], z+.01, z+2.15, .022, 4)
        g = 1.05
        mid.face("Canvas green", at(x*g, y*g, 1.92), at(u*g, v*g, 1.92), at(u*g, v*g, 2.14), at(x*g, y*g, 2.14))
        mid.face("Canvas green", at(x*g, y*g, 2.14), at(u*g, v*g, 2.14), at(0, 0, 2.85))
        mid.face("Green iron", at(0, 0, 2.8), at(u*g, v*g, 2.12), at(x*g, y*g, 2.12))
        mid.face("Green iron", at(u*1.03, v*1.03, 1.92), at(x*1.03, y*1.03, 1.92), at(x*1.03, y*1.03, 2.12), at(u*1.03, v*1.03, 2.12))
    block(mid, "Flower red", at, (-.9, .9), (.35, 1.05), (.04, .76), skip=("under",))
    near = F.near("stall")
    for x, y, w, d, h, mat in ((-.55, .7, .4, .3, .22, "Timber old"), (.05, .75, .3, .3, .16, "Snow 5"), (.55, .68, .36, .26, .3, "Canvas blue")):
        block(near, mat, at, (x-w/2, x+w/2), (y-d/2, y+d/2), (.765, .765+h), skip=("under",))
    for x, turn in ((-1.05, 14), (1.1, -10)):
        q = frame(at(x, 1.35, 0)[:2], a-90+turn, z+.016)
        block(mid, "White stain", q, (-.3, .3), (-.02, .02), (.12, 1.6), skip=("under",))
    for x, y in ((-.7, -.6), (.5, -.7)):
        chair(near, frame(at(x, y, 0)[:2], a+90, z+.016), "Iron light")


def chair(part, at, mat):
    """Light folding chair, seen from any side."""
    part.face(mat, at(-.2, -.2, .45), at(.2, -.2, .45), at(.2, .2, .45), at(-.2, .2, .45))
    part.face(mat, at(-.26, -.2, .62), at(-.26, .2, .62), at(-.29, .2, .84), at(-.29, -.2, .84))
    for y in (-.2, .2):
        for (x0, h0), (x1, h1) in (((.24, 0), (-.29, .84)), ((-.24, 0), (.2, .45))):
            part.face(mat, at(x0-.014, y, h0), at(x0+.014, y, h0), at(x1+.014, y, h1), at(x1-.014, y, h1))


# Half width, then the heights of nose, foot of the glass, tail and roof, then along the car: both ends, the cabin (rear foot,
# rear top, front top, front foot) and the hubs.
KINDS = dict(suv=(.92, (.9, 1.04, 1.04, 1.72), (-2.2, 2.3), (-2.04, -1.76, .3, 1.14), (-1.33, 1.42)),
             hatch=(.82, (.88, .95, .96, 1.51), (-1.72, 1.85), (-1.56, -1.28, .22, 1.02), (-1.1, 1.2)),
             saloon=(.86, (.86, .92, .95, 1.44), (-2.2, 2.2), (-1.62, -.98, .28, 1.16), (-1.3, 1.36)),
             bus=(.93, (1.02, 1.14, 1.14, 2.), (-2.4, 2.4), (-2.25, -2.16, 1.22, 1.94), (-1.3, 1.52)),
             pickup=(.91, (.96, 1.06, 1.06, 1.74), (-2.6, 2.5), (-.62, -.5, .55, 1.26), (-1.5, 1.6)))
CARS = (  # place, heading, kind, paint, and the yellow band of a taxi
    ((-14.5, 81.8), 85, "suv", "White", True), ((-12., 82.1), 84, "suv", "White", True), ((-9.6, 82.), 86, "hatch", "White stain", False), ((-7.3, 83.1), 84, "suv", "White", True),
    ((-32.2, 74.5), 81, "suv", "Trim grey", False), ((-14.6, 98.1), 99, "pickup", "White", False), ((-11.7, 98.9), 103, "saloon", "Blue door", True),
    ((-8.8, 99.4), 100, "suv", "White", True), ((-3.9, 102.4), 12, "bus", "White", True), ((1.2, 102.2), 101, "saloon", "Kerb yellow", False))


def car(C, p, angle, z, kind, paint, taxi):
    """Parked car with round shoulders, open wheel arches and a glass cabin with posts. No badge, words or plate."""
    at, far, mid, near = frame(p, angle, z), C.far("cars"), C.mid("cars"), C.near("cars")
    wide, (nose, belt, tail, roof), (x0, x1), (r0, r1, f1, f0), hubs = KINDS[kind]
    r, sill = .33, .3

    def both(part, mat, *q):
        """The same face on both sides. The points run round it as seen from the left of the car."""
        for v in (1, -1):
            part.face(mat, *[at(x, v*y, h) for x, y, h in q][::v])

    def across(part, mat, a, b):
        """Face from one side to the other between a, the lower or front point, and b."""
        part.face(mat, at(*a), at(b[0], b[1], b[2]), at(b[0], -b[1], b[2]), at(a[0], -a[1], a[2]))

    top = lambda x: belt+(nose-belt)*smooth((x-f0)/(x1-f0))+(tail-belt)*smooth((r0-x)/.4)
    end = lambda x: max(0., 1-(x-x0)/.2, 1-(x1-x)/.2)
    half = lambda x: wide-.17*end(x)**1.6
    crease = lambda x: .745-.14*end(x)

    def skin(x, row):
        """Point of the body on its left side. Rows run from the sill over the crease and the shoulder to the deck."""
        turn = 1 if x < x0+.01 else -1 if x > x1-.01 else 0
        lean, tuck, h = ((.05, .035, sill+.04*abs(turn)), (0, 0, crease(x)), (.03, .012, top(x)-.1), (.07, .06, top(x)-.025), (.15, .17, top(x)))[row]
        return x+turn*lean, half(x)-tuck, h

    def side(x, h, out=.008):
        """Point on the left flank at height h, a little proud."""
        a, b = (skin(x, 0), skin(x, 1)) if h < crease(x) else (skin(x, 1), skin(x, 2))
        g = (h-a[2])/(b[2]-a[2])
        return x, a[1]+(b[1]-a[1])*g+out, h

    arch = [[(x+.42*cos(pi*j/6), r+.42*sin(pi*j/6)-.03) for j in range(7)] for x in hubs]
    # Far: a narrow body and a cabin. The other levels close round them.
    a, low = wide-.26, min(nose, tail)-.08
    block(far, paint, at, (x0+.2, x1-.25), (-a, a), (sill, low), skip=("under",))
    waist, eaves = belt-.06, roof-.05
    g = 1-.12/(eaves-waist)
    rows = [((r0+.2+(r1-r0-.1)*v, a-.12*v, h), (f0-.25+(f1-f0+.15)*v, a-.12*v, h)) for v, h in ((0, low), (0, waist), (g, eaves-.12), (1, eaves))]
    for (u, v), (y, x), mat in zip(rows, rows[1:], (paint, "Glass dark", paint)):
        both(far, mat, v, u, y, x)
        across(far, mat, y, u)
        across(far, mat, v, x)
    across(far, paint, *rows[3][::-1])
    for x in hubs:
        both(far, "Iron", *[(x+u, a+.01, h) for u, h in ((.2, .08), (-.2, .08), (-.2, .56), (.2, .56))])
    # Flank with the arches cut out of its lower edge.
    ends = [(x, None) for x in (x0, x0+.1, x0+.2)], [(x, None) for x in (x1-.2, x1-.1, x1)]
    foot = [*ends[0], *arch[0][::-1], *arch[1][::-1], *ends[1]]
    lower = [skin(x, 0) if h is None else (x, half(x)-.035*min(1., (.745-h)/.45), max(sill, h)) for x, h in foot]
    for (a, b), (u, v) in zip(zip(lower, lower[1:]), zip(foot, foot[1:])):
        both(mid, paint, b, a, skin(u[0], 1), skin(v[0], 1))
    xs = [x0, x0+.1, x0+.2, (r0+f0)/2, f0, (f0+x1)/2, x1-.2, x1-.1, x1]
    for u, v in zip(xs, xs[1:]):
        for i in (1, 2, 3):
            both(mid, paint, skin(v, i), skin(u, i), skin(u, i+1), skin(v, i+1))
        if u >= f0 or v <= r0+.4 or kind == "pickup" and u < r0:
            across(mid, paint, skin(v, 4), skin(u, 4))
    for i in range(4):
        across(mid, paint, skin(x1, i), skin(x1, i+1))
        across(mid, paint, skin(x0, i+1), skin(x0, i))
    # Cabin: rings at the foot, the top of the glass, the roof edge and the roof, with cut corners.
    b, c = wide-.14, wide-.27
    ring = lambda y, u, v, h, n=.26, m=.1: [(u, y-n, h), (u+m, y, h), (v-1.4*m, y, h), (v, y-n, h)]
    g = .1/(roof-belt)
    rows = [ring(b, r0, f0, belt-.03), ring(c, r1-(r1-r0)*g, f1+(f0-f1)*g, roof-.1), ring(c-.045, r1+.03, f1-.03, roof-.03), ring(c-.16, r1+.14, f1-.2, roof)]
    for i, (lo, hi) in enumerate(zip(rows, rows[1:])):
        mat = paint if i else "Glass dark"
        for j in range(3):
            both(mid, mat, lo[j+1], lo[j], hi[j], hi[j+1])
        across(mid, mat, hi[0], lo[0])
        across(mid, mat, lo[3], hi[3])
    for u, v in zip(rows[3], rows[3][1:]):
        across(mid, paint, v, u)
    disc = lambda x, y, q, n, a0=0., a1=tau: [(x+q*cos(a0+(a1-a0)*i/n), y, r+q*sin(a0+(a1-a0)*i/n)) for i in range(n, -(a1-a0 < tau), -1)]
    for x in hubs:
        both(mid, "Soot", *[(x+u, wide-.23, h) for u, h in ((.62, sill), (-.62, sill), (-.62, .735), (.62, .735))])
        both(mid, "Iron", *disc(x, wide-.03, r, 12))
        both(near, "Trim grey", *disc(x, wide-.022, .21, 10))
        for i in range(5):
            t = tau*i/5+.2
            both(near, "Iron light", *[(x+q*cos(t+e), wide-.016, r+q*sin(t+e)) for q, e in ((.05, 0), (.18, .36), (.18, -.36))])
        tread = disc(x, wide-.03, r, 7, pi, tau), disc(x, wide-.23, r, 7, pi, tau)
        for i in range(7):
            both(near, "Iron", tread[0][i+1], tread[0][i], tread[1][i], tread[1][i+1])
        # Lip of the arch.
        lip = [side(x+.42*cos(pi*j/6), max(sill+.02, r-.03+.42*sin(pi*j/6)), .01) for j in range(7)]
        out = [side(x+.47*cos(pi*j/6), max(sill+.02, r-.03+.445*sin(pi*j/6)), .01) for j in range(7)]
        for j in range(6):
            both(near, "Iron light" if kind == "suv" else paint, out[j], lip[j], lip[j+1], out[j+1])
    # Posts and frames of paint over the glass.
    glass = lambda j, t, h, out=.008: [u+(v-u)*h for u, v in zip([p+(q-p)*t for p, q in zip(rows[0][j], rows[0][j+1])], [p+(q-p)*t for p, q in zip(rows[1][j], rows[1][j+1])])]
    pane = lambda j, t, h: (lambda x, y, z: (x, y+.008, z))(*glass(j, t, h))
    n = f0-r0
    posts = {"pickup": (.5,), "bus": (.28, .52, .76), "saloon": (.46,)}.get(kind, (.27, .62))
    for t in posts:
        both(near, paint if kind != "bus" else "Iron light", pane(1, t+.035/n, 0), pane(1, t-.035/n, 0), pane(1, t-.035/n, 1), pane(1, t+.035/n, 1))
    for j, t, u in ((1, 0, .05), (1, .95, 1), (0, .3, 1), (2, 0, .7)):
        both(near, paint, pane(j, u, 0), pane(j, t, 0), pane(j, t, 1), pane(j, u, 1))
    both(near, "Iron", pane(1, 1, 0), pane(1, 0, 0), pane(1, 0, .1), pane(1, 1, .1))
    # Seams, handles and sill.
    for t in (*posts, .97):
        x = r0+.1+(n-.24)*t
        both(near, "Soot", side(x+.006, sill+.08), side(x-.006, sill+.08), side(x-.006, top(x)-.1), side(x+.006, top(x)-.1))
    for t in posts[-2:]:
        x = r0+.17+(n-.24)*t
        both(near, "Iron light" if taxi else "Trim grey", side(x+.17, .87, .02), side(x, .87, .02), side(x, .9, .02), side(x+.17, .9, .02))
    both(near, "Iron", side(hubs[1]-.44, sill+.02), side(hubs[0]+.44, sill+.02), side(hubs[0]+.44, sill+.1), side(hubs[1]-.44, sill+.1))
    for v in (-1, 1):
        # Mirrors with their glass towards the driver.
        block(near, paint if kind != "bus" else "Iron", at, (f0-.36, f0-.24), sorted((v*(b-.02), v*(wide+.13))), (belt, belt+.14))
        near.face("Glass blue", *[at(f0-.366, v*y, h) for y, h in ((b+.06, belt+.015), (wide+.115, belt+.015), (wide+.115, belt+.125), (b+.06, belt+.125))][::-v])
    # Both ends: bumper, lamps round the corner, grille and a blank plate.
    for x, v, lamp in ((x0, -1, "Flower red"), (x1, 1, "Snow 5")):
        def pane(y0, y1, h0, h1, mat, out=.008):
            def q(y, h):
                a, b = next((a, b) for a, b in ((skin(x, i), skin(x, i+1)) for i in range(4)) if h <= b[2]+1e-6)
                return at(a[0]+(b[0]-a[0])*(h-a[2])/(b[2]-a[2])+v*out, y, h)
            near.face(mat, *[q(y, h) for y, h in ((y0, h0), (y1, h0), (y1, h1), (y0, h1))][::v])
        e, high = half(x)-.012, top(x)-.1
        deep, tall = (.2 if kind in ("bus", "pickup") else .34, .34 if kind == "bus" else .22) if v < 0 else (.36, .17)
        base = max(.61, high-tall)
        for w in (-1, 1):
            pane(*sorted((w*e, w*(e-deep))), base, high, lamp)
            pane(*sorted((w*(e-.06), w*(e-.24))), .5, .56, "Flower red" if v < 0 else "Trim grey")
            if v > 0:
                pane(*sorted((w*(e-.05), w*(e-.2))), base+.03, high-.03, "Trim grey", .014)
        q = [(x-v*d, side(x-v*d, h)[1], h) for d, h in ((.02, base), (.3, base+.05), (.3, high), (.02, high))]
        both(near, lamp, *q[::-v])
        pane(-e+.02, e-.02, sill+.05, .46, "Soot")
        pane(-.17, .17, *((.6, .7) if v < 0 else (.5, .6)), "White stain", .012)
        if v > 0:
            pane(deep-e+.02, e-deep-.02, base, high-.01, "Soot")
        else:
            pane(-e, e, .475, .49, "Soot")
            back = lambda y, h: at(*[u+(v-u)*h for u, v in zip((rows[0][0][0]-.012, 0, rows[0][0][2]), (rows[1][0][0]-.012, 0, rows[1][0][2]))][:1], y, rows[0][0][2]+(rows[1][0][2]-rows[0][0][2])*h)
            for y0, y1, h0, h1, mat in ((-.16, .16, .9, .96, lamp), (-.4, .02, .12, .16, "Soot"), (-c+.2, c-.2, .985, 1.03, "Soot")):
                near.face(mat, back(y1, h0), back(y0, h0), back(y0, h1), back(y1, h1))
    if kind == "suv":
        for v in (-1, 1):
            s = [at(x, v*(c-.1), h) for x, h in ((r1+.25, roof), (r1+.35, roof+.06), (f1-.4, roof+.06), (f1-.25, roof-.01))]
            near.face("Iron light", *s[::v])
            near.face("Iron light", *s[::-v])
    if taxi:
        # Yellow band below the windows, as on the taxis in the photographs.
        for u, v in ((x0+.25, (r0+f0)/2), ((r0+f0)/2, f0), (f0, hubs[1]+.3)):
            both(near, "Kerb yellow", side(v, .765, .012), side(u, .765, .012), side(u, .875, .012), side(v, .875, .012))
    if kind == "pickup":
        near.face("Soot", *[at(x, y, belt+.006) for x, y in ((x0+.24, -.64), (r0-.08, -.64), (r0-.08, .64), (x0+.24, .64))])


def panel(part, tone, corners, across, up, rng):
    """Four-sided face cut into upright cells with wavering sides. Corners run from the lower left anticlockwise; `tone` takes
    metres along and height."""
    a, b, c, d = corners
    size, grid = dist(a, b), []
    mix = lambda p, q, t: tuple(x+(y-x)*t for x, y in zip(p, q))
    for i in range(across+1):
        u, way = i/across, rng.uniform(-.3, .3)
        slip = [0, *((j+way+rng.uniform(-.12, .12))/up for j in range(1, up)), 1]
        grid.append([mix(mix(a, b, v), mix(d, c, v), t) for t in slip for v in [u+(rng.uniform(-.2, .2)/across if 0 < i < across else 0)]])
    for i, (l, r) in enumerate(zip(grid, grid[1:])):
        for j in range(up):
            part.face(tone(size*(i+.5)/across+a[0], (l[j][2]+r[j+1][2])/2), l[j], r[j], r[j+1], l[j+1])


def statues(s, M):
    """A plain standing figure on its stepped base and a plain bust by the fig. No face, lettering or emblem."""
    k, w, z, rng = s.kit, s.kit.weather, s.brick, random.Random(12)
    p, ((a, b), angle) = tuple(s.e.map["arosemena"]["en"]), DIM["base"]
    far, mid, near = M.far("pedestal"), M.mid("pedestal"), M.near("pedestal")
    at = frame(p, angle, z)
    rect = lambda x, y, h=0.: [at(u*x/2, v*y/2, h) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    # The same pale stone throughout: grey dirt gathers on the steps, at the foot of the shaft and below the shoulder.
    big, fine = w.mottle(15, 1.3, .9, 2), w.mottle(16, .35, .6, 2)
    stone = w.coats((w.WHITE, lambda u, h: .27+.05*big(u, h)+.04*fine(u, h)), (lambda u, h: .75*w.clip(1.1-(h-z)/1.5)+.25*max(0., big(u+9, h)), w.DECK, .18),
                    (w.runs(5, z+3.86, 1.1, .16, .4), w.WHITE, .46))
    tone, pale = w.toner((w.WHITE, w.DECK), stone, 3, .02), w.toner((w.WHITE, w.DECK), stone, 3, 0.)
    for part, x, y, h0, h1 in ((far, a, b, 0, .15), (mid, a-.6, b-.6, .13, .3), (far, a-1.2, b-1.2, .13, .45), (far, a-2.6, b-2.2, .44, 1.2)):
        part.prism(pale(h1, z+h1/2), [q[:2] for q in rect(x, y)], z+h0 if h0 else 0, z+h1, pale(h1+4, z+h1))
    # Joints between the step stones, chips and stains on their edges.
    for i, (x, y, h) in enumerate(((a, b, .15), (a-.6, b-.6, .3), (a-1.2, b-1.2, .45))):
        ring = [q[:2] for q in rect(x, y)]
        path = k.Chain([*ring, ring[0]])
        for j in range(int(path.length/1.1)):
            t = 1.1*j+.4+.3*(i % 2)
            near.face("Paving dark", path.xyz(t, .006, z+h-.14), path.xyz(t+.014, .006, z+h-.14), path.xyz(t+.014, .006, z+h), path.xyz(t, .006, z+h))
            e = rng.uniform(.25, .8)
            near.face(tone(t, z+h-.1), path.xyz(t+.03, .005, z+h-.145), path.xyz(t+.03+e, .005, z+h-.145), path.xyz(t+.03+e*.9, .005, z+h-.02), path.xyz(t+.03, .005, z+h-.03))
    foot, top = rect(2.06, 2.06, 1.2), rect(1.8, 1.8, 3.86)
    block4, low4 = rect(a-2.6, b-2.2, .45), rect(a-2.6, b-2.2, 1.2)
    out = lambda q, g: [(p[0]+(x-p[0])*g, p[1]+(y-p[1])*g, h) for x, y, h in q]
    for i in range(4):
        j = (i+1) % 4
        far.face(pale(i, z+2.6), foot[i], foot[j], top[j], top[i])
        f0, f1 = out(foot, 1.006), out(top, 1.007)
        panel(near, tone, (f0[i], f0[j], f1[j], f1[i]), 10, 4, rng)
        b0, b1 = out(block4, 1.003), out(low4, 1.003)
        panel(near, tone, (b0[i], b0[j], b1[j], b1[i]), 13, 2, rng)
        # A flat slab on each side ends at two thirds of the height. The front has a low block instead.
        g = frame(p, angle+90*i-90, z)
        high, half, proud = (.8, .62, .42) if i == 2 else (3., .52, .13)
        face = lambda h: 1.03-.13*(h-1.2)/2.66
        q = [g(x, half*v, h) for h in (1.2, high+(1.2 if i == 2 else 0)) for x, v in ((face(h)+proud, -1), (face(h)+proud, 1), (face(h)-.1, 1), (face(h)-.1, -1))]
        mid.face(pale(i+7, z+2), q[0], q[1], q[5], q[4])
        panel(near, tone, [out([v], 1.004)[0] for v in (q[0], q[1], q[5], q[4])], 4, 3, rng)
        for u, v in ((1, 2), (3, 0)):
            mid.face(pale(i+3, z+1.6), q[u], q[v], q[v+4], q[u+4])
        mid.face(pale(i+4, z+3), q[4], q[5], q[6], q[7])
    far.face("White", *top)
    k.box(far, "White shade", p, angle, (1.46, 1.46), z+3.84, z+4.4, "White")
    for i in range(4):
        j, g0, g1 = (i+1) % 4, rect(1.475, 1.475, 3.86), rect(1.475, 1.475, 4.4)
        panel(near, tone, (g0[i], g0[j], g1[j], g1[i]), 6, 1, rng)
    figure(M, k, "Arosemena", p, z+4.4, DIM["figure"], angle+78)
    q = -35.7, 59.3
    white = w.toner(*w.whitewash(14, z, z+1.5, .5))
    turn = 25
    for part, size, h0, h1 in ((M.mid("bust"), .86, 0, .16), (M.far("bust"), .62, .1, 1.42), (M.mid("bust"), .76, 1.4, 1.52)):
        k.box(part, white(h1, z+h1), q, turn, (size, size), z+h0, z+h1)
    for b in range(4):
        # Sunk panel on each side of the shaft.
        g = frame(q, turn+90*b, z)
        M.near("bust").face(white(b, z+.8), g(.315, -.21, .32), g(.315, .21, .32), g(.315, .21, 1.22), g(.315, -.21, 1.22))
        for y0, y1, h0, h1 in ((-.225, .225, .3, .32), (-.225, .225, 1.22, 1.24), (-.225, -.21, .32, 1.22), (.21, .225, .32, 1.22)):
            M.near("bust").face("Paving dark", g(.318, y0, h0), g(.318, y1, h0), g(.318, y1, h1), g(.318, y0, h1))
    green, at = w.toner(*w.bronze(16)), frame(q, turn-90, z+1.52)
    loft(M.mid("bust"), green, at, [(0, y, *r) for y, *r in ((0, .13, .11, 0), (0, .1, .09, .06), (.01, .22, .13, .08), (0, .31, .15, .16), (-.01, .325, .13, .27), (-.01, .2, .1, .35),
                                                             (0, .075, .078, .395), (.012, .066, .08, .46), (.02, .082, .1, .52), (.012, .088, .108, .59), (.004, .08, .1, .65), (0, .05, .065, .7))], 10)
    # Nose, ears and the edge of the coat, as plain wedges.
    near = M.near("bust")
    for v in (1, -1):
        near.face(green(1, z+2), *[at(*p) for p in ((v*.02, .115, .525), (0, .15, .535), (0, .118, .59))][::v])
        near.face(green(2, z+2), *[at(*p) for p in ((v*.086, .02, .52), (v*.105, -.005, .555), (v*.09, .02, .585))][::v])
        near.face(green(3, z+1.7), *[at(*p) for p in ((v*.02, .165, .2), (v*.09, .15, .31), (v*.05, .11, .38), (v*.005, .15, .26))][::v])


def figure(M, k, name, p, z, h, facing):
    """Standing figure in a long coat, height h, looking along `facing`."""
    base, green = frame(p, facing-90, z), k.weather.toner(*k.weather.bronze(17))
    at = lambda x, y, v: base(x*h, y*h, v*h)
    far, mid = M.far(name), M.mid(name)
    tube = lambda part, pts, r0, r1, side, n=5: k.tube(part, green(r0, pts[0][2]), pts, r0, side, n, r1)
    loft(far, green, at, [(0, 0, .155, .115, .31), (0, 0, .112, .088, .6), (0, 0, .138, .094, .73), (0, 0, .128, .074, .815), (0, 0, .048, .048, .85)], 7)
    loft(far, green, at, [(0, .005, .038, .042, .84), (0, .012, .058, .066, .9), (0, .01, .056, .064, .955), (0, .005, .032, .036, .995)], 5)
    for x, y in ((-.05, -.02), (.055, .035)):
        loft(far, green, at, [(x, y, .045, .05, 0), (x*.9, y*.5, .055, .058, .36)], 5)
        mid.prism("Bronze", [at(x+a, y+b, 0)[:2] for a, b in ((-.04, -.05), (.04, -.05), (.035, .1), (-.035, .1))], z-.01, z+.035*h)
    loft(far, green, at, [(0, 0, .16, .13, -.012), (0, 0, .16, .13, .012)], 4)
    c, t = cos(radians(facing)), sin(radians(facing))
    tube(mid, [at(-.115, 0, .8), at(-.18, .01, .62), at(-.2, .07, .49), at(-.205, .1, .455)], .044*h, .02*h, (c, t, 0))
    tube(mid, [at(.115, 0, .8), at(.185, .03, .66), at(.1, .1, .68), at(.05, .1, .7)], .044*h, .02*h, (0, 0, 1))
    for x in (-.02, .02):
        tube(M.near(name), [at(x*1.6, .083, .8), at(x, .096, .7), at(x*2.2, .104, .36)], .012*h, .01*h, (t, -c, 0), 3)


def build(e):
    k, s = e.kit, Site(e)
    M, T, P, F = k.Parts(1, "Statues"), k.Parts(3, "Plaza"), k.Parts(5, "Garden"), k.Parts(6, "Plaza furniture")
    statues(s, M)
    paving(s, T)
    kerb(s, T)
    small(s, F)
    fence(s, F)
    garden(s, P, T)
    furniture(s, F, P)
    for q, a, *model in CARS:
        car(F, q, a, s.brick+.022, *model)
    for parts in (M, T, P, F):
        parts.finish()
