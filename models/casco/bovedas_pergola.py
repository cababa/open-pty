"""Paseo Esteban Huertas north of the vaults: open deck, flowered iron pergola, craft stalls, fig trees and north steps."""
# SPDX-License-Identifier: CC0-1.0
from importlib.util import module_from_spec, spec_from_file_location
from math import acos, asin, ceil, copysign, cos, dist, hypot, pi, sin, sqrt, tan, tau
from pathlib import Path
import random

_spec = spec_from_file_location("bovedas_skin", Path(__file__).with_name("bovedas_skin.py"))
finish = module_from_spec(_spec)
_spec.loader.exec_module(finish)

# Estimates read from the photos, in metres. Ribs, levels and outlines come from the plan.
D = dict(
    bend=8.0,                       # radius of the rounded sea corner
    tube=.048, parapet=.8, landwall=1.0,
    mouth=-1.15,                    # end of the brick grid, from where the walk falls to the north
    strip=1.72,                     # drain strips either side of the middle slab
    grid=(3.72, 1.4, -1.45, -3.62),  # brick bands along the walk, from the sea parapet to the land
    row=3.5, split=41.,             # spacing of the cross bands; where the grid turns with the wall
    head=1.55, riser=(2, 4, 4, 3), tread=.36, landing=(1.35, 1.7, 1.5), stair=1.72,
    terrace=.66, reach=8.9, ring=.14, street=(.4, .57),
    west=-7.6,                      # the paving ends here, where the mapped footpath (way 386583110) starts
    # Old house on the outline of way 301268700, from its corner at the mouth round the walk side. Levels above the terrain.
    lot=((28.28, 137.68), (18.58, 151.86), (12.38, 148.29), (18.25, 130.69)),
    belt=9.1, cornice=13.0, rail=14.05, tower=((4.9, 9.7), (.75, 5.3), 16.75),
)


# Small vector kit.
def add(a, b, f=1.):
    return tuple(x+y*f for x, y in zip(a, b))


def cross(a, b):
    return a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]


def unit(a):
    m = sqrt(sum(x*x for x in a)) or 1
    return tuple(x/m for x in a)


def ease(x):
    x = min(1., max(0., x))
    return x*x*(3-2*x)


def broken(x, *nodes):
    """Value at x on a broken line through (x, value) points."""
    if x <= nodes[0][0]:
        return nodes[0][1]
    for (a, p), (b, q) in zip(nodes, nodes[1:]):
        if x <= b:
            return p+(q-p)*(x-a)/(b-a)
    return nodes[-1][1]


def skin(part, mat, inside, *pts):
    """Face that looks away from a point."""
    n = cross(add(pts[1], pts[0], -1), add(pts[2], pts[0], -1))
    part.face(mat, *(pts if sum(x*(p-q) for x, p, q in zip(n, pts[0], inside)) > 0 else pts[::-1]))


def tube(part, mat, pts, r, n=4, r1=None):
    """Open round bar along a polyline. The radius runs from r to r1."""
    r1 = r if r1 is None else r1
    v = unit(add(pts[-1], pts[0], -1))
    e = (1, 0, 0) if abs(v[2]) > .94 else unit(cross(v, (0, 0, 1)))
    rings = []
    for i, p in enumerate(pts):
        t = unit(add(pts[min(i+1, len(pts)-1)], pts[max(i-1, 0)], -1))
        x = unit(cross(t, e))
        y = cross(t, x)
        q = r+(r1-r)*i/(len(pts)-1)
        rings.append([add(add(p, x, q*cos(tau*(j+.5)/n)), y, q*sin(tau*(j+.5)/n)) for j in range(n)])
    for a, b in zip(rings, rings[1:]):
        for j in range(n):
            part.face(mat, a[j], a[(j+1) % n], b[(j+1) % n], b[j])


def ribbon(part, mat, a, b, w, up=(0, 0, 1)):
    """Flat strip between two points, for near parts, which show both sides."""
    s = unit(cross(add(b, a, -1), up))
    part.face(mat, add(a, s, -w/2), add(b, s, -w/2), add(b, s, w/2), add(a, s, w/2))


def clip(poly, region):
    """Part of a flat shape inside a convex anticlockwise region."""
    for a, b in zip(region, region[1:]+region[:1]):
        side = lambda p: (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        out = []
        for p, q in zip(poly, poly[1:]+poly[:1]):
            x, y = side(p), side(q)
            if x >= 0:
                out.append(p)
            if (x > 0 > y) or (x < 0 < y):
                t = x/(x-y)
                out.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
        poly = [p for p, q in zip(out, out[1:]+out[:1]) if dist(p, q) > 1e-4]
        if len(poly) < 3:
            return []
    return poly


class Site:
    """Levels and frames. u runs north along the walk from the first rib, v towards the sea, h above the deck."""
    def __init__(self, e):
        k, g, n = e.kit, e.plan["pergola"], e.plan["paseoNorth"]
        self.k, self.z, self.g = k, e.level, g
        self.ax = k.Line(tuple(g["start"]), tuple(g["end"]))
        self.last, self.bay = self.ax.length, self.ax.length/(g["ribs"]-1)
        self.ribs = [i*self.bay for i in range(g["ribs"])]
        self.land = [tuple(p) for p in e.map["eastWall"]["en"]]
        self.palace, self.corner = self.uv(self.land[2]), self.uv(self.land[3])
        self.head = self.last+D["head"]
        self.foot = self.head+sum(r-1 for r in D["riser"])*D["tread"]+sum(D["landing"])
        self.end = self.uv(self.land[5])[0]
        self.low = n["deckAtSteps"]
        self.slope = (self.z.deck-self.low)/(self.head-D["mouth"])
        self.house = [self.uv(p) for p in D["lot"]]
        self.seaside(e.plan["seams"]["deckNorth"])

    def seaside(self, seam):
        """Foot of the sea wall. It leaves the mapped line at the seam, and past the bend that line is the edge of the coping,
        which gives the walk its planned width."""
        k, land, q = self.k, self.land, D["bend"]
        self.south, leg = k.Line(land[7], land[6]), k.Line(land[6], land[5])
        half = acos(self.south.u[0]*leg.u[0]+self.south.u[1]*leg.u[1])/2
        c = self.south.xy(self.south.length-q*tan(half), -q)
        top = self.z.deck+D["parapet"]
        lean = lambda h: .1*(h-.12)
        rows = [(land[7], top, self.z.deck-.05)]
        n = self.south.n, self.south.u
        for i in range(6):
            f, r = 2*half*i/5, q+lean(top)
            rows.append(((c[0]+r*(n[0][0]*cos(f)+n[1][0]*sin(f)), c[1]+r*(n[0][1]*cos(f)+n[1][1]*sin(f))), top, self.z.deck-.05))
        u0, u1 = self.uv(leg.a)[0], self.uv(leg.b)[0]
        for u, h, low in ((self.palace[0]+2, None, None), (D["mouth"], None, None), (self.head, self.low+.95, self.low-.1),
                          (self.head+.5, self.low+.9, D["terrace"]-.1), (self.foot, 1.95, D["terrace"]-.1), (self.foot+6, 1.75, .3),
                          (self.end-.05, 1.65, D["street"][1]-.1)):
            h = h or self.deck(u)+D["parapet"]
            rows.append((leg.xy(leg.length*(u-u0)/(u1-u0), lean(h)), h, self.deck(u)-.05 if low is None else low))
        self.wall = k.Chain([p for p, _, _ in rows])
        s = self.wall.k
        self.crest = lambda x: broken(x, *zip(s, [h for _, h, _ in rows]))
        self.behind = lambda x: broken(x, *zip(s, [h for _, _, h in rows]))
        inner = [self.wall.xy(x, -lean(h)-.6) for x, (_, h, _) in zip(s, rows)]
        # The deck starts on the seam itself, on the line of the parapet.
        a, b = (seam[1][0]-seam[0][0], seam[1][1]-seam[0][1]), self.south.u
        w = inner[1][0]-seam[0][0], inner[1][1]-seam[0][1]
        t = (w[0]*b[1]-w[1]*b[0])/(a[0]*b[1]-a[1]*b[0])
        self.edge = [(seam[0][0]+a[0]*t, seam[0][1]+a[1]*t), *inner[1:7]]
        self.inner = k.Chain(inner[::-1])
        self.innertop = lambda x: broken(x, *zip(self.inner.k, [h for _, h, _ in rows][::-1]))
        self.innerfoot = lambda x: broken(x, *zip(self.inner.k, [h for _, _, h in rows][::-1]))

    def uv(self, p):
        q = p[0]-self.ax.a[0], p[1]-self.ax.a[1]
        return q[0]*self.ax.u[0]+q[1]*self.ax.u[1], q[0]*self.ax.n[0]+q[1]*self.ax.n[1]

    def half(self, u):
        """Half of the clear width of the walk."""
        a, b = self.g["walk"]
        return (a+(b-a)*min(1, max(0, u/self.last)))/2

    def deck(self, u):
        return self.z.deck-self.slope*min(max(0, u-D["mouth"]), self.head-D["mouth"])

    def street(self, u):
        a = self.foot+D["reach"]
        return broken(u, (a, D["street"][0]), (self.end, D["street"][1]))

    def at(self, u, v, h=0.):
        return (*self.ax.xy(u, v), self.deck(u)+h)

    def flat(self, u, v, z):
        return (*self.ax.xy(u, v), z)

    def way(self, u, v, h):
        """Direction in the frame of the walk."""
        return u*self.ax.u[0]+v*self.ax.n[0], u*self.ax.u[1]+v*self.ax.n[1], h

    def arch(self, v):
        """Height of the ribs above the deck."""
        a, rise = self.g["posts"]/2, self.g["crown"]-self.g["spring"]
        r = (a*a+rise*rise)/(2*rise)
        return self.g["spring"]+sqrt(max(0, r*r-v*v))-(r-rise) if abs(v) <= a else self.g["spring"]-(abs(v)-a)*.5


class Surface:
    """Path for a skin that lies flat or is drawn out. place(s, d, t) gives its points."""
    def __init__(self, path, place):
        self.length, self.step, self.k, self.xyz = path.length, path.step, path.k, place


def block(part, mat, at, u, v, h, top=None, bottom=False):
    """Closed box in site coordinates."""
    p = [[[at(x, y, z) for z in h] for y in v] for x in u]
    c = tuple(sum(p[i][j][l][m] for i in (0, 1) for j in (0, 1) for l in (0, 1))/8 for m in range(3))
    q = lambda *i: [p[a][b][d] for a, b, d in i]
    skin(part, top or mat, c, *q((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)))
    if bottom:
        skin(part, mat, c, *q((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)))
    for a in (0, 1):
        skin(part, mat, c, *q((a, 0, 0), (a, 1, 0), (a, 1, 1), (a, 0, 1)))
        skin(part, mat, c, *q((0, a, 0), (1, a, 0), (1, a, 1), (0, a, 1)))


def chip(part, mat, at, u, v, h):
    """Small goods: top, walk side and one end."""
    q = lambda *i: [at(u[a], v[b], h[c]) for a, b, c in i]
    c = at(sum(u)/2, sum(v)/2, sum(h)/2)
    for f in (((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), ((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1))):
        skin(part, mat, c, *q(*f))


def sheet(part, mat, at, u, v, h):
    """Level mark on the paving, facing up."""
    skin(part, mat, at(sum(u)/2, sum(v)/2, h-9), at(u[0], v[0], h), at(u[1], v[0], h), at(u[1], v[1], h), at(u[0], v[1], h))


# Walls.
def shell(s):
    k = s.k
    p = k.Parts(4, "Paseo sea wall")
    last = s.wall.length-.01
    k.seawall(p.far("body"), None, None, s.wall, 0, last, s.crest, s.behind, 41, streaks=False)
    lid = lambda x: s.crest(x)-.12
    face = lambda x, d, h: s.wall.xyz(x, d-.1*h, h)
    drains = [5.5+7.9*i for i in range(30) if 5.5+7.9*i < last and lid(5.5+7.9*i) > 3]
    finish.seawall(k, p, "sea face", s.wall, lid, lean=.1, d=.012, origin=0., s1=18., wet=drains)
    finish.seawall(k, p, "sea face", s.wall, lid, lean=.1, d=.012, origin=0., s0=18., s1=last, wet=drains, cells=((13., 9.), (3., 4.5), (.36, 3.1)))
    marks(s, p, face, lid, last, drains)
    ramp, field = W.whitewash(17, 0, 0, .55)
    dirt, cloud, run = W.mottle(3, .5, .5, 2), W.mottle(5, 2.4, 1.2, 2), W.runs(9, s.innertop, .7, .12, .45)
    used = W.coats((W.WHITE, lambda x, h: .05+.05*cloud(x, h)+.3*W.clip(1-(h-s.innerfoot(x)-.05)/.35)**2*(1+dirt(x, h))),
                   (lambda x, h: .45*run(x, h), W.WHITE, .5))
    # Finer beside the terrace, where people sit against it.
    bend = s.inner.k[2]
    for s0, s1, cell in ((.02, bend, .42), (bend, None, 2.4)):
        W.skins(p, "deck face", s.inner, s.innerfoot, lambda x: s.innertop(x)-.12, W.WHITE, used, cells=(14., 4.5, cell), s0=s0, s1=s1, d=.008, seed=7)
    p.finish()

    p = k.Parts(1, "Paseo land edge")
    for i, (line, top, low) in enumerate(landlines(s)):
        k.slab(p.far("wall"), "White", line, 0, line.length, 0, top, -.3, 0, "Coping", bottom=False)
        k.slab(p.mid("wall cap"), "Coping", line, 0, line.length, lambda x: top(x)-.09, lambda x: top(x)+.012, -.34, .035, bottom=False)
        used = W.coats((W.WHITE, lambda x, h: .05+.06*cloud(x, h+9)+.32*W.clip(1-(h-low(x)-.05)/.4)**2*(1+dirt(x, h))),
                       (lambda x, h, f=W.runs(19+i, top, .7, .12, .5): .5*f(x, h), W.WHITE, .5))
        W.skins(p, "walk face", line, low, lambda x: top(x)-.09, W.WHITE, used, cells=(14., 4.5, 1.35), d=.008, seed=8+i, at=[x+.01 for x in line.k[1:-1]])
        if i:  # only the walls north of the palace show their far side
            town = k.Chain([line.xy(x) for x in line.k[::-1]])
            W.skin(p.mid("yard face"), town, 0, lambda x: top(line.length-x)-.1, *W.whitewash(29, 0, 5., 1.), cell=5., d=.31, seed=9)
    # The wall steps up into a pier beside the north trees and ends in a sloping foot.
    v = -s.half(s.head)
    block(p.far("pier"), "White", s.flat, (s.head+1.5, s.head+2.4), (v-.02, v+.34), (0, 3.62), "Coping")
    block(p.far("pier"), "White", s.flat, (s.foot-.6, s.foot), (v-.03, v+.4), (0, 2.6), "Coping")
    a, b = s.foot, s.foot+1.15
    c = s.flat(a-3, v+.2, 0)
    for y in (v-.02, v+.35):
        skin(p.mid("buttress"), "White", s.flat(a+.3, v+.16, .3), s.flat(a, y, 0), s.flat(b, y, 0), s.flat(b, y, .7), s.flat(a, y, 1.75))
    for h in (((a, 1.75), (b, .7)), ((b, .7), (b, 0))):
        skin(p.mid("buttress"), "White shade", c, *[s.flat(x, y, w) for (x, w), y in ((h[0], v-.02), (h[1], v-.02), (h[1], v+.35), (h[0], v+.35))])
    p.finish()


def landlines(s):
    """Low walls on the land side, going north: walk side, top and foot. The first stands clear of the palace, which bounds the deck
    south of it. The others run from the palace to the old house and from there to the steps."""
    k, z = s.k, s.z.deck
    palace = k.Line(s.land[1], s.land[2])
    south = k.Chain([palace.xy(.3, .47), palace.xy(palace.length-.3, .47)])
    yield south, lambda x: z+D["landwall"], lambda x: z-.05
    for nodes in ((s.corner[0]-.1, s.house[0][0]+.05), (s.house[1][0]-.05, s.head-1.6, s.head-1.5, s.foot-.1)):
        line = k.Chain([s.ax.xy(u, -s.half(u)) for u in nodes])
        h = [s.deck(u)+D["landwall"] for u in nodes[:2]]+[3.3, 2.6]
        top = lambda x, line=line, h=h: broken(x, *zip(line.k, h))
        yield line, top, lambda x, line=line, top=top, n=len(nodes): min(s.deck(s.uv(line.xy(x))[0])-.05, top(x)-.5) if n < 4 or x < line.k[-2] else .3


def marks(s, p, face, lid, last, drains):
    """Ledge, pour joints, coping, drains, footing and shrubs of the sea face."""
    k = s.k
    nodes = [0, *[x for x in s.wall.k if 0 < x < last], last]
    for a, b in zip(nodes, nodes[1:]):
        w = [(h-.62, h-.52) for h in (lid(a), lid(b))]  # in line with the wall south of the seam
        if min(lid(a), lid(b)) > 1.7:
            for (d0, i), (d1, j), m in (((.0, 0), (.09, 0), "Seawall dark"), ((.09, 0), (.09, 1), "Seawall light"), ((.09, 1), (.0, 1), "Seawall light")):
                p.mid("ledge").face(m, face(a, d0, w[0][i]), face(b, d0, w[1][i]), face(b, d1, w[1][j]), face(a, d1, w[0][j]))
        for h in (2.6, 4.7):
            if min(lid(a), lid(b)) > h+.9:
                p.near("pour joints").face("Seawall dark", *[face(x, .048, h+y) for x, y in ((a, -.01), (b, -.01), (b, .01), (a, .01))])
    top = Surface(s.wall, lambda x, d, v: s.wall.xyz(x, .055-.1*lid(x)-v, lid(x)+.12+d))
    cloud = W.mottle(61, 1.3, 2., 2)
    W.skin(p.near("coping top"), top, 0., .71, W.WHITE, W.coats((W.WHITE, lambda x, v: .06+.07*cloud(x, v))), cell=2.8, s1=last-.02, lift=.012, seed=6)
    # Footing on the rock from the bend on.
    k.slab(p.mid("footing"), "Seawall brown", s.wall, s.wall.k[2], last, 0, .42, -.2, .24, "Seawall light", back=False, bottom=False)
    for x in drains:
        z = lid(x)-.81
        k.slab(p.near("drains"), "Seawall brown", s.wall, x-.32, x+.32, z-.13, z, .03-.1*z, .3-.1*z, back=False)
        p.near("drains").face("Riser", *[face(x+a, .06, z+b) for a, b in ((-.22, .004), (.22, .004), (.22, .13), (-.22, .13))])
    # Bushes rooted in the wall at the corner and shoots that fall over the coping, as seen from the beach.
    p5 = k.Parts(5, "Sea wall bushes")
    for i, (x, r, h) in enumerate(((s.wall.k[1]-1.2, .75, 1.4), (s.wall.k[3], .6, 1.2), (s.wall.k[5]+.8, .85, 1.7), (s.wall.k[8]+17, .5, 1.1), (s.wall.k[8]+38, .7, 1.6))):
        c = face(x, .1, lid(x))
        shrub(p5, (*c[:2], c[2]-h*.55), r, h, 60+i, "Fig leaf", (), 0)
    p5.finish()


# Paving.
def slabs(base):
    """Concrete of one tone. The spots and joints on it give the grain."""
    return W.DECK, W.coats((W.DECK, lambda x, y: base))


def grit(part, polygon, z, base, count, seed, size=(.012, .055)):
    """Small worn spots, damp marks and pale aggregate that break up the concrete."""
    rng, x, y = random.Random(seed), [p[0] for p in polygon], [p[1] for p in polygon]
    while count:
        c = rng.uniform(min(x), max(x)), rng.uniform(min(y), max(y))
        if not W.inside(c, [polygon]):
            continue
        count -= 1
        a, r = rng.uniform(0, tau), size[0]+(size[1]-size[0])*rng.random()**2
        ring = [(c[0]+r*rng.uniform(.6, 1.2)*cos(a+x), c[1]+r*rng.uniform(.6, 1.2)*sin(a+x)) for x in (0, 1.9, 4.)]
        if all(W.inside(q, [polygon]) for q in ring):
            skin(part, W.DECK.tone(base+rng.choice((-1, -1, 1, 1, 1.6))*rng.uniform(.09, .2)), (*c, -9), *[(*q, (z(*q) if callable(z) else z)+.0145) for q in ring])


def paving(s):
    k, z = s.k, s.z
    p = k.Parts(3, "Paseo deck")
    m, kerb = D["mouth"], lambda u: s.palace[1]+(s.corner[1]-s.palace[1])*(u-s.palace[0])/(s.corner[0]-s.palace[0])
    sea, town = s.ax.xy(m, s.half(m)+.08), s.ax.xy(m, kerb(m))
    deck = [s.land[0], *s.edge, sea, town, s.land[2], s.land[1]]
    W.floors(p, "open deck", deck, z.deck, *slabs(.091), cells=(12., 5., 5.), seed=4)
    grit(p.near("grit"), W.plan([s.edge[-1], sea, town, s.land[2]]), z.deck, .091, 170, 5)
    ground = lambda x, y: s.deck(s.uv((x, y))[0])
    under = [town, sea, s.ax.xy(s.head, s.half(s.head)+.08), s.ax.xy(s.head, -s.half(s.head)-.1), s.ax.xy(s.corner[0]+.3, -s.half(s.corner[0])-.1), s.land[3]]
    W.floors(p, "walk", under, ground, *slabs(.18), cells=(12., 5., 5.), seed=5)
    grit(p.near("grit"), W.plan(under), ground, .18, 240, 6)
    grid(s, p, deck)
    # Under the pergola: open joints and two thin strips of old pavers, sunk between dark gaps.
    rng, at = random.Random(3), s.at
    stone = W.toner(W.DECK, W.coats((W.DECK, lambda x, y: .25)), 5, .16)
    w = .15
    for side in (-1, 1):
        v = side*D["strip"]
        for a in (-1, 1):
            sheet(p.mid("drain gaps"), "Soot", at, (m, s.head-.1), (v+a*w-.022, v+a*w+.022), .016)
        u = m+.02
        while u < s.head-.5:
            l = rng.uniform(.5, .95)
            sheet(p.near("drain pavers"), rng.choice(("Mortar", "Stone grey")) if rng.random() < .12 else stone(u, v), at, (u, u+l-.025), (v-w+.035+rng.uniform(0, .02), v+w-.035-rng.uniform(0, .02)), .021)
            u += l
        for i in range(12):
            u = rng.uniform(0, s.head-1)
            F.tuft(p.near("weeds"), s.at(u, v+rng.choice((-w, w)))[:2], s.deck(u)+.012, rng.uniform(.06, .13), 900+i+50*side, 3, light=.35)
    for i in range(2*len(s.ribs)-1):
        u = (i+.35)*s.bay/2
        for a, b in ((-3.6, -D["strip"]-w-.03), (-D["strip"]+w+.03, D["strip"]-w-.03), (D["strip"]+w+.03, 3.6)):
            sheet(p.near("slab joints"), "Soot", at, (u-.008, u+.008), (a, b), .017)
            sheet(p.near("slabs"), W.DECK.tone(.18+rng.uniform(-.075, .075)), at, (u+.008, u+s.bay/2-.008), (a, b), .0125)
    for i in range(9):  # hairline cracks
        u, v = rng.uniform(2, s.head-3), rng.uniform(-1.2, 1.2)
        for _ in range(5):
            a, b = u+rng.uniform(.15, .5), v+rng.uniform(-.25, .25)
            skin(p.near("cracks"), "Stone dark", at(u, v, -5), at(u, v, .018), at(a, b, .018), at(a, b+.012, .018), at(u, v+.012, .018))
            u, v = a, b
    for _ in range(260):  # fallen bracts and leaves
        u, v = rng.uniform(-4, s.head-1), rng.gauss(0, 1.5)
        a, r = rng.uniform(0, tau), rng.uniform(.015, .032)
        family = rng.choice(("Magenta", "Magenta", "Pink", "Flame", "Yellow", "Golden leaf"))
        skin(p.near("petals"), F.tone(family, rng.random()), at(u, v, -5), *[at(u+r*cos(a+x), v+r*sin(a+x), .022+.012*(x == 0)) for x in (0, 2, 4.2)])
    p.finish()


def grid(s, p, deck):
    """Brick bands on the open deck. They follow the walk near the pergola and the sea wall further south."""
    z, south, m, line = s.z, s.south, D["split"], s.ax
    a, b = south.xy(m, 3), south.xy(m, -13)
    paint = W.toner(*W.paving(6), 6, .07)
    rows, u0 = [D["mouth"]-.1-D["row"]*i for i in range(8)], s.palace[0]
    pieces = ((clip([deck[-1], *deck[:3], deck[-2]], [south.xy(-9, 3), a, b, south.xy(-9, -13)]), south, (-1.42, -4.2, -7., -9.7), [m-.15-D["row"]*i for i in range(13)], (-1., m)),
              (clip([*deck[1:8], line.xy(u0, 4), *deck[-2:]], [a, south.xy(m+30, 3), south.xy(m+30, -30), b]), line, D["grid"], rows, (-25., u0)),
              ([line.xy(u0, 4), line.xy(D["mouth"], 4), *deck[-3:-1]], line, D["grid"], rows, (u0, D["mouth"])))
    for region, line, along, rows, (lo, hi) in pieces:
        region = W.plan(region)
        walk = line is s.ax

        def mark(part, mat, u0, u1, v0, v1, h):
            q = clip(W.plan([line.xy(u0, v1), line.xy(u1, v1), line.xy(u1, v0), line.xy(u0, v0)]), region)
            if q:
                x = sum(c[0] for c in q)/len(q), sum(c[1] for c in q)/len(q)
                skin(part, mat or paint(*x), (*q[0], 0), *[(*c, z.deck+h) for c in q])

        def bed(u0, u1, v0, v1, h):
            mark(p.mid("brick bands"), "Brick light", u0, u1, v0, v1, h)
            mark(p.near("brick bands"), W.JOINT.tone(.35), u0, u1, v0, v1, h+.004)

        def course(u0, u1, v0, v1, long, lengthwise):
            """Bricks one by one near the pergola, in fours further away."""
            a, b = (u0, u1) if lengthwise else (v0, v1)
            n = max(1, round((b-a)/(long if walk and lengthwise and u0 > -9 else 3*long)))
            for i in range(n):
                x, y = a+(b-a)*i/n+.007, a+(b-a)*(i+1)/n-.007
                mark(p.near("bricks"), None, *((x, y, v0+.006, v1-.006) if lengthwise else (u0+.006, u1-.006, x, y)), .0255)
        for u in rows:
            bed(u-.1, u+.1, along[-1], along[0], .016)
            for v1, v0 in zip(along, along[1:]):
                course(u-.1, u+.1, v0+.2, v1-.2, .28, False)
        for i, v in enumerate(along):
            w = .13 if i in (0, 3) else .19
            bed(lo, hi, v-w, v+w, .0175)
            for u0 in range(int(lo), ceil(hi), 3):
                course(max(lo, u0), min(hi, u0+3), v-w, v+w, .24, True)


# Iron.
def iron(s):
    k, g, at, arch = s.k, "Iron light", s.at, s.arch
    p = k.Parts(2, "Pergola")
    half, r = s.g["posts"]/2, D["tube"]
    ends = [-half+half*i/3 for i in range(7)]
    for i, u in enumerate(s.ribs):
        tube(p.mid("ribs"), g, [at(u, v, arch(v)) for v in ends], r, 4)
        for side in (-1, 1):
            v = side*half
            tube((p.mid if i % 4 else p.far)("posts"), g, [at(u, v, 0), at(u, v, half+.02)], r, 3)
            tube(p.near("posts"), g, [at(u, v, 0), at(u, v, s.g["spring"]+.1)], r*1.25, 5)
            p.near("posts").face(g, *[add(at(u, v, s.g["spring"]+.1), (r*1.25*cos(tau*(j+.5)/5), r*1.25*sin(tau*(j+.5)/5), 0)) for j in range(5)])
            tube(p.mid("braces"), g, [at(u, v, 2.22), at(u, side*(half-.56), arch(half-.56)-.02)], r*.62, 3)
    # The middle tube runs a hand's breadth to the side of the lantern chains.
    for v, h in ((-half, 0), (-half*.5, .05), (.07, .05), (half*.5, .05), (half, 0)):
        tube(p.mid("purlins"), g, [at(-.25, v, arch(v)+h), at(s.last+.25, v, arch(v)+h)], r*.82, 5)
    # Wire mesh. The deck falls evenly, so every long wire is one straight run. Cross wires show where the roof is open.
    for i in range(1, 24):
        v = -half+2*half*(i+.5)/24.5
        ribbon(p.near("mesh"), "Iron light", at(-.2, v, arch(v)+.06), at(s.last+.2, v, arch(v)+.06), .008)
    for u0, u1 in ((0, 3.1*s.bay), (13.2*s.bay, s.last)):
        for i in range(int((u1-u0)/.33)):
            u, q = u0+.16+i*.33, (-2.1, -.75, .7, 2.1)
            for a, b in zip(q, q[1:]):
                ribbon(p.near("mesh"), "Iron light", at(u, a, arch(a)+.066), at(u, b, arch(b)+.066), .007)
    p.finish()
    p = k.Parts(7, "Pergola lanterns")
    spare = k.Part(7, "spare")
    for u in s.ribs[:-1]:
        lantern(s, p, spare, u+.56*s.bay)
    p.finish()


def lantern(s, p, spare, u):
    """Kit lantern hung from the ridge. The photos show a pointed foot and plain glazing bars, so those replace the kit's near trim."""
    c, z, q = s.ax.xy(u), s.deck(u)+s.arch(0)-.78, .82
    s.k.lantern(p.mid("heads"), spare, c, z, q)
    near = p.near("trim")
    s.k.lathe(near, "Iron", c, z, [(0, -.14), (.03, -.05), (.105, .067)], 6, 0, False)
    s.k.lathe(near, "Iron", c, z+.63*q, [(.035, 0), (.045, .04), (0, .09)], 6, 0, False)
    for i in range(6):
        t = tau*i/6
        ribbon(near, "Iron", (c[0]+.107*q*cos(t), c[1]+.107*q*sin(t), z+.08*q), (c[0]+.193*q*cos(t), c[1]+.193*q*sin(t), z+.4*q), .021, (cos(t), sin(t), 0))
    tube(near, "Iron", [(*c, z+.74*q), (*c, z+.84)], .011, 3)


# Climbers.
def over(s, u, v, lift=.09):
    """Point on the roof. v may pass the eaves."""
    return s.at(u, v, s.arch(v)+lift)


def growth(s, u, v):
    """Share of the roof that has grown over: thick between the third and the fifteenth bay, elsewhere along the eaves."""
    b, w = u/s.bay, abs(v)
    middle = ease((b-2.45-.3*sin(2.1*v))*3)*ease((15.1-.2*w-b)*.9)
    edge = ease((w-1.5)/.9)*ease((b+.2)*2)*ease((18.4-b)*1.6)
    return max(middle, edge*(.15 if v < 0 and 1 < b < 2.4 else .85))


def canopy(s, u, a):
    """Outer skin of the growth, lumpy and up to two metres above the mesh. It ends at the eaves, so the sides of the walk stay open.
    a runs from 0 on the land side over the top to 1 on the sea side."""
    t = pi*(1.02-1.04*a)
    c, q = cos(t), sin(t)
    full = ease((u/s.bay-1.6)*.8)*ease((15.5-u/s.bay)*.5)
    rise = 1.+full*(.1+1.7*F.noise(u*.4, a*3.6, 0, 71))+.35*F.noise(u*1.3, a*9, 0, 73)
    hang = (.25*F.noise(u*.7, 3*(c > 0), 0, 76)+1.1*(c > 0)*full*ease((F.noise(u*.42, 0, 0, 78)-.42)*4))*(1-abs(q))
    return s.at(u, (2.92+.5*F.noise(u*.55, a*2, 4, 72))*(1 if c > 0 else -1)*abs(c)**.7, 2.85-hang+rise*(1 if q > 0 else -1)*abs(q)**.7)


def outward(s, u, a):
    """Direction out of the canopy."""
    return unit(cross(add(canopy(s, u+.3, a), canopy(s, u-.3, a), -1), add(canopy(s, u, a-.03), canopy(s, u, a+.03), -1)))


# Leaves and flowers.
def toss(rng, spread, *about):
    """Random direction near the sum of some directions."""
    return tuple(sum(x)+rng.gauss(0, spread) for x in zip(*(about or ((0, 0, 0),))))


def leaf(part, mat, foot, way, up, long, wide=.68):
    """One heart-shaped leaf. up is its upper side."""
    way = unit(way)
    side = unit(cross(up, way))
    m = add(foot, way, .36*long)
    part.face(mat, foot, add(m, side, -.5*wide*long), add(foot, way, long), add(m, side, .5*wide*long))


def blade(part, mat, foot, way, up, long, wide=.34):
    """Slender leaf of one triangle, pointed at both ends, for crowns."""
    way = unit(way)
    part.face(mat, foot, add(foot, way, long), add(add(foot, way, .42*long), unit(cross(up, way)), wide*long))


def head(part, c, out, rng, family, count=3, r=.07, light=.5):
    """Bougainvillea blossom: paper bracts that open round one point, lighter on the side that looks out."""
    e, f = F.square(unit(out))
    turn = rng.uniform(0, tau)
    for i in range(count):
        a = turn+tau*(i+rng.uniform(-.2, .2))/min(count, 4)
        side = add(tuple(x*cos(a) for x in e), f, sin(a))
        way = add(side, unit(out), rng.uniform(.1, .9)-.7*(i > 3))
        leaf(part, F.tone(family, light+rng.uniform(-.3, .3)), c, way, add(unit(out), side, -.4), r*rng.uniform(1.3, 2.), .85)


def tuft(part, c, out, rng, family, leaves=3, light=.5, size=.1, count=5, r=.05):
    """Short twig that ends in a blossom, with leaves round its foot."""
    d = unit(toss(rng, .5, out))
    a = add(c, d, -.16)
    ribbon(part, F.tone("Bark", rng.uniform(.3, .9)), a, c, .008, (.3, .2, 1))
    for i in range(leaves):
        way = toss(rng, .7, d)
        leaf(part, F.tone("Vine leaf", light+rng.uniform(-.22, .3)), add(a, d, rng.uniform(.0, .14)), way, toss(rng, .5, out), size*rng.uniform(.7, 1.25))
    if family:
        head(part, c, d, rng, family, count, r, light)


def trail(part, a, d, length, rng, family, light=.5, size=.085, sag=.55):
    """Shoot that hangs from the mesh: a thin stem, leaves to both sides that grow smaller, and blossoms near its end."""
    d = unit(d)
    turn = rng.uniform(-.3, .3)
    side = unit(cross(d, (.2, .1, 1.)))
    way = lambda f: add(add(add(a, d, length*f), side, turn*length*f*f), (0, 0, -sag*length*f*f))
    for i, w in enumerate((.013, .008)):
        ribbon(part, F.tone("Bark", .45+.2*i), way(i/2), way((i+1)/2), w, (.3, .2, 1))
    n = max(4, round(length/.09))
    for i in range(n):
        f = (i+.5+rng.uniform(-.3, .3))/n
        out = add(tuple(x*(1 if i % 2 else -1) for x in side), (0, 0, -.35))
        leaf(part, F.tone("Vine leaf", light+rng.uniform(-.2, .35)), way(f), toss(rng, .35, out, tuple(.6*x for x in d)), toss(rng, .5, (0, 0, 1)), size*(1.2-.5*f)*rng.uniform(.75, 1.2))
    for i in range(round(1+1.7*length) if family else 0):
        head(part, add(way(1-.2*i), side, rng.uniform(-.06, .06)), d, rng, family, 4, rng.uniform(.045, .065), light)


def mass(p, name, rng, c, size, out, paint, leaves, long=.26, wide=.46, draw=blade, core=10, mid=10, far=0, blossoms=(), clear=None, broad=.85):
    """One lump of a crown at c with half sizes `size`, open towards out. Blades cross in its middle, dark ones close by, and leaves stand round them in threes,
    so that no closed body shows between them. broad is the length of the blades of the middle level as a share of the size. paint(k, up) gives the finish from the middle, k=0, to the tips, k=1. blossoms is (family, count, radius)."""
    def put(part, d, k, l, w, how, mat, *ways):
        q = tuple(a+r*k*x for a, r, x in zip(c, size, d))
        q = q if clear is None else (*q[:2], max(clear, q[2]))
        way = unit(toss(rng, .6, *ways))
        how(part, mat, add(q, way, -.35*l), way, toss(rng, .5, d, (0, 0, .4)), l, w)
    r = (size[0]*size[1]*size[2])**(1/3)
    for part, count, l, w, k, tone in ((p.far(name), far, .95, .75, .25, .38), (p.mid(name), mid, broad, .46, .36, .38), (p.near(name), core, .62, .5, .2, 0)):
        for i in range(count):
            d = spot(rng, out)
            put(part, d, k*rng.uniform(.7, 1.3), l*r*rng.uniform(.8, 1.2), w, blade, paint(tone, d[2]), d)
    for i in range(leaves//3):
        d = spot(rng, out)
        k = rng.uniform(.55, .96)
        for j in range(3):
            put(p.near(name+" leaves"), add(d, toss(rng, .55*long/r)), k, long*rng.uniform(.75, 1.25), wide, draw, paint(k, d[2]), tuple(.45*x for x in d), (0, 0, .3))
    for i in range(blossoms[1] if blossoms else 0):
        d = spot(rng, out)
        head(p.near(name+" leaves"), tuple(a+x*y*rng.uniform(.85, 1.1) for a, x, y in zip(c, size, d)), d, rng, blossoms[0], 3, blossoms[2]*rng.uniform(.8, 1.2), .5+.2*d[2])


def spot(rng, out):
    """Direction from the middle of a mass, more often towards its open side."""
    while True:
        d = unit(tuple(rng.gauss(0, 1) for _ in range(3)))
        if sum(x*y for x, y in zip(d, out)) > rng.uniform(-1., .3):
            return d


STRETCH = (  # first and last bay, colours on the land side and by the sea, in the order they follow each other
    (-1, 3.1, ("Magenta", "Snow", "Pink", "Magenta"), ("Orange", "Flame", "Orange", "Pink")),
    (3.1, 7.6, ("Pink", "Magenta", "Snow", "Magenta"), ("Magenta", "Pink", "Snow", "Magenta")),
    (7.6, 12.1, ("Magenta", "Pink", "Magenta", "Magenta"), ("Magenta", "Pink", "Magenta", "Orange")),
    (12.1, 20, ("Flame", "Pink", "Flame", "Pink"), ("Flame", "Orange", "Flame", "Orange")))


SEASIDE = ((3.1, "Orange", "Pink"), (8.6, "Flame", "Orange"), (10.4, "Snow", "Magenta"), (14.6, "Flame", "Magenta"), (20, "Orange", "Flame"))  # as the beach sees it


def hue(s, u, v, a=0.):
    """Flower family at a place. Each holds for a few metres. a is the place across the outer skin, if the flower grows there."""
    if a > .6:
        return next(row[1+(F.noise(u*.5, a*2, 0, 35) > .55)] for row in SEASIDE if u/s.bay < row[0])
    row = next(row[2+(v > 0)] for row in STRETCH if u/s.bay < row[1])
    return row[min(3, max(0, int((F.noise(u*.21, v*.3, 0, 34)*1.9-.45)*4)))]


def spots(rng, count, u0, u1, taken, side=3.1):
    """Random places on the roof, as often as taken(u, v) allows."""
    while count:
        u, v = rng.uniform(u0, u1), rng.uniform(-side, side)
        if rng.random() < taken(u, v):
            count -= 1
            yield u, v


def roof(s):
    """Bougainvillea over the mesh: loose masses in clouds of one colour that let the sky through, dry shoots woven along the mesh below them,
    and flower clusters and hanging shoots where people walk."""
    p, rng = s.k.Parts(5, "Flower roof"), random.Random(21848787)
    for layer in (mantle, weave, boughs, clusters, brow, spill):
        layer(s, p, rng)
    p.finish()


def bloom(u, a):
    """Whether a cloud of flowers lies here."""
    return F.noise(u*.42, a*4, 5, 9) > .47


def coat(s, rng, u, v, c, r, out, flat, family, share, leaves, blossoms, p, clear=None, low=0., mid=9, bud=.075, long=.24, broad=.62, pure=.6):
    """One mass of the roof. share is the part of its leaves that takes the colour of its flowers, and pure the part of
    those without a touch of green."""
    dark = .5*(F.noise(u*.9, v*1.3, 3, 81)-.5)

    def paint(k, up):
        t = low+.12+.4*k+.2*up+dark+rng.uniform(-.14, .14)
        if rng.random() < share*(1 if k > .5 else .6):
            return F.tone(family if k > .5 and rng.random() < pure else family+" haze", t+.16)
        return F.tone("Vine leaf" if rng.random() < .85 else "Tangle", t)
    mass(p, "clumps", rng, c, (r, r, flat*r), out, paint, leaves, long, .54, blade, 0, mid, 0, (family, blossoms, bud), clear, broad)


def mantle(s, p, rng):
    """Growth on the roof in four rows of masses, more of them that hang to the parapet by the sea, and small ones along the eaves of the open north bays."""
    n = 29
    for i in range(n):
        for j in range(4):
            u = 2.7*s.bay+12.1*s.bay*(i+.5*(j % 2)+rng.uniform(-.25, .25))/n
            v = (-2.55, -.85, .85, 2.7)[j]+rng.uniform(-.25, .25)
            a = .5+v/6.6
            r, c = rng.uniform(.95, 1.3), canopy(s, u, min(1, max(0, a)))
            out = outward(s, u, min(.97, max(.03, a)))
            clear = None if j in (0, 3) else s.at(u, v, s.arch(v)+.1)[2]
            c = add(c, out, -.6*r)
            c = (*c[:2], max(c[2], s.at(u, v, s.arch(v)+.45)[2] if clear else 0))
            if rng.random() < growth(s, u, v)+.3:
                full = bloom(u, a)
                coat(s, rng, u, v, c, r, out, .62 if clear else .8, hue(s, u, v, a), .65 if full else .08, (36, 27, 27, 42)[j], (0, 6)[full], p, clear, mid=(8, 8, 8, 10)[j], long=(.26, .24, .24, .3)[j])
    u = 2.7*s.bay
    while u < 15.4*s.bay:  # a hedge of climbers stands on the parapet, closed as far as the old house and open further north
        front = u < 9.4*s.bay
        if front or F.noise(u*.38, 0, 0, 78) > .42:
            for low, high in ((1.35, 1.8), (2.4, 3.))[:2 if front else 1]:
                v, r = rng.uniform(3.35, 3.8), rng.uniform(.8, 1.15)
                full = bloom(u, 1.) and rng.random() < .7
                coat(s, rng, u+rng.uniform(-.4, .4), v, s.at(u, v, rng.uniform(low, high)+.5*(not front)), r, unit(s.way(0, .8, .5)), .85, hue(s, u, v, 1.), .6 if full else .12, 39, 5 if full else 0, p, low=-.03, mid=13, long=.26, broad=.52, pure=.25)
        u += 1.35
    for i in range(38):
        u, side = 14.7*s.bay+(s.last-14.7*s.bay)*(i//2+rng.random())/19, (-1, 1)[i % 2]
        v = side*rng.uniform(2.5, 3.4)
        coat(s, rng, u, v, s.at(u, v, s.arch(v)+rng.uniform(-.9, .5)), rng.uniform(.6, .95), unit(s.way(0, .6*side, .8)), .9, hue(s, u, v), .22, 30, 5, p, low=.06, mid=8, long=.27)


def weave(s, p, rng):
    """Brushwood on the mesh: broad flat bundles for the lighter levels, thin dry shoots and dead leaves close by, all in tapering lengths that run
    along the walk. The sky shows between them."""
    thick = lambda u, v: max(growth(s, u, v), .06*(u < 11))

    def woody(u, v):
        t = rng.random()
        if u < 7*s.bay:  # green and in flower, where the light comes through
            return F.tone(rng.choice(("Vine leaf", "Vine leaf", hue(s, u, v)+" haze", "Tangle")), .1+.6*t)
        return F.tone(*rng.choice((("Bark", .1+.5*t), ("Bark", .1+.5*t), ("Tangle", .1+.4*t), ("Vine leaf", .1+.5*t), (hue(s, u, v)+" haze", .1+.5*t))))
    for part, count, u0, u1, long, wide, lift, mat in ((p.far("thatch"), 440, 9.4, 14.8*s.bay, (1.4, 2.6), (.16, .3), (.2, 1.1), woody), (p.mid("thatch"), 1400, 9., 15*s.bay, (.9, 1.8), (.09, .22), (.1, .4), woody),
                                                       (p.near("twigs"), 940, 0, s.last-2, (1., 3.2), (.012, .03), (-.03, .12), lambda u, v: F.tone(rng.choice(("Bark", "Bark", "Pale bark")), rng.uniform(.05, .9)))):
        for i, (u, v) in enumerate(spots(rng, count, u0, u1, thick)):
            a, l = rng.gauss(0, .4)+pi*(rng.random() < .5) if i % 3 else rng.uniform(0, tau), rng.uniform(*long)*(1 if i % 3 else .6)
            q, r = over(s, u, v, rng.uniform(*lift)), over(s, min(s.last-.5, max(-.3, u+l*cos(a))), max(-3.1, min(3.1, v+l*sin(a))), rng.uniform(*lift))
            w = unit(cross((0, 0, 1), add(r, q, -1)))
            wider = rng.uniform(*wide)*(3 if i % 9 == 0 and wide[1] < .1 else 1)
            part.face(mat(u, v), q, r, add(add(q, add(r, q, -1), rng.uniform(.3, .6)), w, wider))


def boughs(s, p, rng):
    """Boughs that droop over the parapet and carry the outline of the growth to the far level."""
    for i in range(120):
        u, v = 2.8*s.bay+12.2*s.bay*(i+rng.random())/120, rng.uniform(2.7, 3.3)
        a = s.at(u, v, s.arch(2.7)+rng.uniform(.1, 1.))
        b = s.at(u+rng.uniform(-.9, .9), v+rng.uniform(.3, .8), rng.uniform(1.3, 2.6))
        a, b, half = (a, b, -1) if i % 2 else (b, a, 1)
        w, m = s.way(half*rng.uniform(.1, .19), 0, rng.uniform(-.05, .05)), "Vine leaf" if rng.random() < .7 else hue(s, u, v, 1.)+" haze"
        p.far("boughs").face(F.tone(m, rng.uniform(.1, .6)), add(a, w), b, add(a, w, -1))


def clusters(s, p, rng):
    """Flowers and leaves that come through the mesh in clouds, thick over the first bays, and shoots that hang from it."""
    leaves, shoots = p.near("leaves"), p.near("shoots")
    cloud = lambda u, v: growth(s, u, v)*(2.6*F.noise(u*.8, v*.9, 2, 7)-.6)
    for u0, u1, count, most in ((0, 9.5, 30, .4), (9.5, 27, 258, .95), (27, 60, 112, .7), (60, s.last, 25, .7)):
        for u, v in spots(rng, count, u0, u1, cloud if 9 < u0 < 60 else lambda u, v: .15+growth(s, u, v)):
            tuft(leaves, over(s, u, v, rng.uniform(-.16, .02)), (0, 0, -1), rng, hue(s, u, v) if rng.random() < most else None, rng.choice((1, 2, 3)), .7, .1, 4, rng.uniform(.05, .075))
    for i in range(46):
        u, side = rng.uniform(9.6, 24) if i < 28 else rng.uniform(.3, s.last-.3), rng.choice((-1, 1))
        v = side*(rng.uniform(.6, 2.7) if i < 28 else rng.uniform(2.3, 3.3))
        if rng.random() < growth(s, u, v):
            trail(shoots, over(s, u, v, rng.uniform(-.08, .1)), s.way(rng.uniform(-.6, .6), side*rng.uniform(-.5, .5), -rng.uniform(.3, 1.)), rng.uniform(.45, 1.15), rng, hue(s, u, v) if i % 3 else None, .62)


def brow(s, p, rng):
    """Where the growth starts: its thick white and magenta front over the third rib and the loose masses round the first posts."""
    line, south = lambda v: s.bay*(2.4+.12*sin(2.1*v)), unit(s.way(-1, 0, .5))
    for i in range(9):
        v = -3.1+6.2*(i+.5)/9
        family = "Snow" if F.noise(v*.9, 1, 1, 3) > .5 else rng.choice(("Magenta", "Pink", "Magenta"))
        for h in (.42, 1.15):
            coat(s, rng, line(v), v, s.at(line(v)+.5*(h > 1)+rng.uniform(-.1, .1), v, s.arch(v)+h), rng.uniform(.6, .8), south, .8, family, .4, 30, 9, p, s.at(line(v), v, s.arch(v)-.06)[2], mid=6)
    # Leafy masses by the houses, airy ones on bare stems by the sea.
    for u, v, h, r in ((.6, -2.35, 3.9, 1.2), (1.7, -2.5, 4.3, .9), (2.5, -2.6, 3.5, 1.), (-.4, -2.85, 2.95, .8), (.4, -2.9, 2.2, .7), (3.6, -2.9, 2.9, .7)):
        coat(s, rng, u, v, s.at(u, v, h), r, unit(s.way(-.5, .4, .7)), .9, hue(s, u, v), .35, 57, 15, p, low=.1, mid=14, broad=.5)
    for u, v, h, r in ((.2, 3.1, 4.2, .9), (2.2, 3.2, 5., 1.), (3.6, 3.5, 4.2, .9), (5.8, 3.2, 4.5, 1.), (1.4, 4., 3.3, .8), (7.4, 3.3, 3.9, .8), (.9, 3.4, 5.3, .6)):
        coat(s, rng, u, v, s.at(u, v, h), r, unit(s.way(-.3, .6, .7)), .8, hue(s, u, v), .4, 42, 11, p, low=.1, mid=8)
        for _ in range(3):
            d = unit((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1))))
            trail(p.near("shoots"), s.at(u+.6*r*d[0], v+.6*r*d[1], h+.6*r*d[2]), s.way(*d), rng.uniform(.7, 1.1), rng, hue(s, u, v), .6)
    for i in range(16):  # bare stems high over the sea side
        u, v = rng.uniform(-.2, 7), rng.uniform(2.2, 3.2)
        q = [s.at(s.bay*round(u/s.bay)+rng.uniform(.2, .6), rng.uniform(2.5, 2.8), .15), s.at(u, v, 1.5), s.at(u+rng.uniform(-.3, .3), v+rng.uniform(0, .5), 2.8), s.at(u+rng.uniform(-.8, .8), v+rng.uniform(.0, 1.1), 3.9), s.at(u+rng.uniform(-1.3, 1.3), v+rng.uniform(-.3, 1.7), rng.uniform(4.6, 5.7))]
        tube(p.near("stems"), F.tone("Pale bark", rng.uniform(.2, .8)), q, .022, 3, .006)


def spill(s, p, rng):
    """Masses that lean out over the parapet and hang down the sea wall, as the beach shows them."""
    for u, family, scale in ((9.6*s.bay, "Orange", 1.15), (13.4*s.bay, "Magenta", .9), (5.3*s.bay, "Flame", .7)):
        for v, h, r in ((3.5, 2.9, 1.05), (4.1, 2., 1.), (4.6, 1.25, .95), (4.9, .5, .8), (5., -.35, .6)):
            at = u+rng.uniform(-.6, .6)
            coat(s, rng, at, v, s.at(at, v, h+.9*(1-scale)*(h < 1)), r*scale, unit(s.way(0, .8, .5)), .9, family, .15, 39, 3, p, mid=10, long=.3, broad=.78)


# Planting beds: families of leaf, flower, share of flowers. Seen in the photos bay by bay from the south.
SHRUBS = {-1: (("Hedge leaf", (), 0), ("Golden leaf", ("Snow",), .1), ("Hedge leaf", ("Snow",), .34), ("Vine leaf", (), 0), None, ("Golden leaf", (), 0), None, ("Hedge leaf", ("Snow",), .25),
               None, ("Vine leaf", ("Pink",), .2), None, ("Hedge leaf", (), 0), None, ("Golden leaf", (), 0), ("Hedge leaf", ("Flame",), .2), None, ("Golden leaf", ("Snow",), .1)),
          1: (("Golden leaf", ("Orange",), .14), ("Hedge leaf", (), 0), ("Golden leaf", (), 0), ("Vine leaf", ("Magenta",), .36), ("Golden leaf", ("Flame",), .12), None, ("Hedge leaf", ("Snow",), .3), ("Golden leaf", (), 0),
              ("Vine leaf", ("Magenta",), .3), ("Hedge leaf", ("Flame",), .16), None, ("Golden leaf", ("Yellow",), .2), ("Hedge leaf", (), 0), ("Vine leaf", ("Pink",), .3), None, ("Golden leaf", ("Flame",), .16), ("Hedge leaf", ("Snow",), .2))}


def shrub(p, c, r, h, seed, family, flowers, share):
    """Full bush on a few bare stems: dark in the middle, lighter towards the outside, and blossoms."""
    rng = random.Random(seed)
    clear = h*rng.choice((.05, .05, .22))
    for i in range(4):
        a = tau*i/4+rng.uniform(-.5, .5)
        ribbon(p.near("shrub stems"), F.tone("Pale bark", rng.uniform(.2, .7)), add(c, (.07*cos(a), .07*sin(a), 0)), add(c, (.55*r*cos(a), .55*r*sin(a), clear+.4*h)), .03, (-sin(a), cos(a), 0))

    def paint(k, up):
        return F.tone(family if k > .4 and rng.random() < .78 else "Vine leaf" if family == "Golden leaf" else family, .28+.38*k*k+.2*up+rng.uniform(-.1, .22))
    mass(p, "shrubs", rng, add(c, (0, 0, (clear+h)/2)), (r, r, (h-clear)/2), (0, 0, 1), paint, round(145*r), .2, .72, lambda *q: (leaf if rng.random() < .4 else blade)(*q), 26, 12, 0, (flowers[0], round(48*share), .05) if flowers else (), broad=.55)


def trunk(p, foot, head, seed, r, strands, coil):
    """Old climber: a thick stem that sways up beside the post, thinner ones wound round it, and boughs that part under the roof."""
    rng = random.Random(seed)
    turn, hand, wave = rng.uniform(0, tau), rng.choice((-1, 1)), rng.uniform(0, tau)
    n = 8 if strands > 2 else 6
    axis, thick = [], [r*(1.35-.75*i/n) for i in range(n+1)]
    for i in range(n+1):
        t = i/n
        sway = coil*(1.1*sin(pi*t)+.75*sin(tau*t*1.15))
        axis.append(add(add(foot, add(head, foot, -1), t), (sway*cos(wave), sway*sin(wave), 0)))
    lines = [(p.mid("trunks"), axis, thick)]
    for j in range(1, strands):
        q = [.55*x for x in thick]
        line = []
        for i, a in enumerate(axis):
            x, b = thick[i]+q[i]*.7+.5*coil*max(0, i/n-.6), turn+tau*j/(strands-1)+hand*i/n*tau*1.05
            line.append(add(a, (x*cos(b), x*sin(b), 0)))
        lines.append((p.near("trunks"), line, q))
    for j in range(2):
        a, out = axis[n-2+j], rng.uniform(0, tau)
        end = add(head, (rng.uniform(.6, 1.1)*cos(out), rng.uniform(.6, 1.1)*sin(out), rng.uniform(.0, .12)))
        mid = add(add(a, add(end, a, -1), .5), (0, 0, .1))
        lines.append((p.near("trunks"), [a, mid, end], [thick[n-1]*x for x in (.75, .55, .3)]))
    for j, (part, line, q) in enumerate(lines):
        at = rng.uniform(.3, .8)
        for i in range(len(line)-1):  # every length has its own shade
            tube(part, F.tone("Pale bark" if (j+seed) % 2 else "Bark", at+rng.uniform(-.06, .06)), line[i:i+2], q[i], 3, q[i+1])


def beds(s):
    """White kerbs round the posts with a coiled trunk and a shrub in each."""
    p = s.k.Parts(5, "Pergola beds")
    rng = random.Random(28671786)
    for side in (-1, 1):
        for i, plant in enumerate(SHRUBS[side]):
            u = s.ribs[i]
            v = sorted((side*2.08, side*(s.half(u)-.38)))
            block(p.mid("kerbs"), "Coping", s.at, (u-.8, u+.95), v, (-.05, .13), bottom=False)
            sheet(p.mid("soil"), "Soil", s.at, (u-.69, u+.84), (v[0]+.11, v[1]-.11), .142)
            if i % 5 != 4 or side < 0:
                big = i % 6 == 1
                trunk(p, s.at(u+rng.uniform(.3, .6), side*rng.uniform(2.4, 2.75), .1), s.at(u+rng.uniform(-.6, .8), side*rng.uniform(1.7, 2.4), s.arch(2.1)+.05), 70+i+20*side, .08 if big else .055, 3 if big else 2, .24 if big else rng.uniform(.12, .2))
            if plant:
                shrub(p, s.at(u-.15, side*2.75, .13), rng.uniform(.72, .86)+(.12 if side > 0 else .3)*(i < 3), rng.uniform(.95, 1.3)+.35*(i < 3 and side < 0), 120+i+30*side, *plant)
    p.finish()


# Stalls.
CLOTH = ("Flower red", "Flower orange", "Stone plum", "Flower pink", "Brick", "Canvas blue", "Canvas green", "Flower yellow", "Soot", "White")


def table(s, p, u, v, kind, rng):
    """Trestle table with cloth and goods. The first ones stand by the walk, open to it."""
    at, near = s.at, p.near("tables")
    (u0, u1), (v0, v1), h = u, v, .78
    top = dict(jewels="White", sandals="Brick light", hats="Flower red", cloths="Canvas blue", beads="Marble tan")[kind]
    block(near, "Mint" if kind == "cloths" else "Timber old", at, u, v, (h-.05, h-.012))
    wood = "Mint" if kind == "cloths" else "Stone tan"
    for x in (u0+.22, u1-.22):
        for a, b in ((v0+.05, v1-.08), (v1-.05, v0+.08)) if kind != "cloths" else ((v0+.06, v0+.06), (v1-.06, v1-.06)):
            ribbon(near, wood, at(x, a, .0), at(x+.02, b, h-.05), .075, s.way(1, 0, 0))
        ribbon(near, wood, at(x-.01, v0+.16, .22), at(x-.01, v1-.16, .22), .07, s.way(1, 0, 0))
    ribbon(near, wood, at(u0+.22, (v0+v1)/2, .4), at(u1-.22, (v0+v1)/2, .4), .06, s.way(0, 1, 0))
    cloth, n = p.near("cloths"), 6
    fall = [rng.uniform(.1, .34) for _ in range(n+1)]
    cloth.face(top, *[at(x, y, h) for x, y in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))])
    for i in range(n):  # the cloth hangs in folds on the walk side
        a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n
        cloth.face(top, at(a, v1, h), at(a, v1+.03+.03*(i % 2), h-fall[i]), at(b, v1+.03+.03*((i+1) % 2), h-fall[i+1]), at(b, v1, h))
    for x in (u0, u1):
        cloth.face(top, at(x, v0, h), at(x, v0+.05, h-.2), at(x, v1+.02, h-.16), at(x, v1, h))
    goods = p.near("goods")
    spot = lambda i, n, j, m: (u0+.13+(u1-u0-.26)*(i+.5*(j % 2))/(n-.5), v0+.12+(v1-v0-.24)*j/(m-1))
    if kind == "sandals":
        for i in range(10):
            for j in range(3):
                x, y = spot(i, 10, j, 3)
                chip(goods, rng.choice(("Marble tan", "Sand")), at, (x-.04, x+.04), (y-.1, y+.1), (h+.004, h+.045))
                ribbon(goods, rng.choice(("Clay orange", "Terracotta", "Clay orange", "Door light")), at(x, y-.09, h+.051), at(x, y+.085, h+.056), .07)
                ribbon(goods, rng.choice(("Door", "Door dark")), at(x-.045, y+.03, h+.08), at(x+.045, y+.03, h+.08), .05)
    elif kind == "hats":
        for i in range(5):
            for j in range(2):
                x, y = spot(i, 5, j, 2)
                hat(goods, rng.choice(("White", "Marble", "Mortar", "Marble tan")), rng.choice(("Soot", "Brick", "Canvas")), at(x, y, h+.004), .16)
    elif kind == "cloths":
        for i in range(7):
            for j in range(3):
                x, y = spot(i, 7, j, 3)
                z = h+.003
                for _ in range(rng.choice((1, 1, 2))):
                    t = rng.uniform(.025, .05)
                    chip(goods, rng.choice(CLOTH), at, (x-.11, x+.11), (y-.1, y+.1), (z, z+t))
                    z += t+.003
    else:
        for i in range(10):
            for j in range(4):
                x, y = spot(i, 10, j, 4)
                r = rng.uniform(.025, .055)
                if kind == "jewels":
                    sheet(goods, rng.choice(("Iron light", "Granite", "Shutter", "Stone tan", "Soot", "Flower red")), at, (x-r, x+r), (y-r*.5, y+r*.5), h+.006)
                else:
                    sheet(goods, rng.choice(CLOTH), at, (x-.02, x+.02), (y-.075, y+.075), h+.006)
        for _ in range(9):
            x, y, r = rng.uniform(u0+.2, u1-.2), rng.uniform(v0+.2, v1-.2), rng.uniform(.04, .08)
            c = at(x, y, h+r)
            q = [add(c, (r*cos(tau*i/4), r*sin(tau*i/4), -r*.5)) for i in range(4)]
            mat = rng.choice(("Stone tan", "Shutter", "Terracotta", "Flower orange", "Granite"))
            for i in range(4):
                goods.face(mat, q[i], q[(i+1) % 4], c)


def hat(part, mat, band, c, r=.15):
    """Straw hat. The brim dips a little so it reads from the side."""
    q = lambda f, z, i: add(c, (r*f*cos(tau*i/5), r*f*1.12*sin(tau*i/5), z))
    for i in range(5):
        part.face(mat, q(1, 0, i), q(1, 0, i+1), q(.57, .028, i+1), q(.57, .028, i))
        part.face(band, q(.57, .028, i), q(.57, .028, i+1), q(.54, .055, i+1), q(.54, .055, i))
        part.face(mat, q(.54, .055, i), q(.54, .055, i+1), q(.42, .13, i+1), q(.42, .13, i))
    part.face(mat, *[q(.42, .13, i) for i in range(5)])


def canvas(part, mats, corner, sag, rng, n=4, m=3):
    """Tarpaulin tied at four corners, with folds. Near parts show both sides."""
    a, b, c, d = corner
    grid = []
    for i in range(n+1):
        x, y = [tuple(p+(q-p)*i/n for p, q in zip(*w)) for w in ((a, b), (d, c))]
        grid.append([add(tuple(p+(q-p)*j/m for p, q in zip(x, y)), (0, 0, -sag*sin(pi*i/n)*(.4+.6*sin(pi*j/m))-(rng.uniform(0, .13) if 0 < i < n else 0))) for j in range(m+1)])
    for i in range(n):
        for j in range(m):
            q = grid[i][j], grid[i+1][j], grid[i+1][j+1], grid[i][j+1]
            part.face(rng.choice(mats), q[0], q[1], q[2])
            part.face(rng.choice(mats), q[0], q[2], q[3])


def cooler(p, at):
    """Drinks seller's red ice box with a pale lid, on a hand cart beside the first bed. at(a, b, h) takes metres along, across and up."""
    part = p.near("ice box")
    block(part, "Flower red", at, (.05, .43), (-.29, .29), (.1, .4), bottom=True)
    block(part, "Flower red", at, (.035, .445), (-.305, .305), (.33, .37), "Flower red")
    block(part, "White", at, (.03, .45), (-.31, .31), (.4, .455))
    block(part, "White", at, (.08, .4), (-.26, .26), (.455, .475))
    for side in (-1, 1):
        part.face("White", *[at(x, side*.296, h) for x, h in ((.17, .16), (.31, .16), (.31, .28), (.17, .28))])
        tube(part, "Flower red", [at(.49, side*.17, .06), at(.49, side*.17, .95), at(.5, side*.1, 1.1), at(.5, 0, 1.13)], .013, 3)
        hub = [at(.56+.1*cos(tau*i/7), side*.2, .1+.1*sin(tau*i/7)) for i in range(7)]
        part.face("Soot", *hub)
    ribbon(part, "Flower red", at(.05, 0, .075), at(.5, 0, .075), .4, (0, 0, 1))
    ribbon(part, "Flower red", at(.49, -.17, .7), at(.49, .17, .7), .03, (0, 0, 1))


def stalls(s):
    """Craft tables along the land side, molas and dresses hung behind them and tarpaulins overhead."""
    p, at = s.k.Parts(6, "Craft stalls"), s.at
    rng = random.Random(21880975)
    hung = p.near("hung cloths")
    plan = {1: "jewels", 3: "cloths", 4: "beads", 5: "sandals", 6: "hats", 7: "jewels", 8: "cloths", 9: "beads", 10: "sandals", 12: "jewels", 13: "cloths"}
    for i, kind in plan.items():
        u = s.ribs[i]+(1.05 if i > 1 else .95)
        v = -2.62+rng.uniform(-.05, .05)
        table(s, p, (u, u+rng.uniform(1.95, 2.15)), (v, v+.95) if i > 1 else (v+.1, v+1.1), kind, rng)
    for i in (4, 5, 7, 8, 12):  # molas pegged in rows on a cord
        a, b, v = s.ribs[i]+.1, s.ribs[i]+3.8, -3.02
        ribbon(p.near("cords"), "Lawn dry", at(a-.1, v, 2.42), at(b+.1, v, 2.42), .012)
        for c in range(8):
            x0, x1 = a+(b-a)*c/8+.01, a+(b-a)*(c+1)/8-.012
            for r in range(3):
                z0, z1 = .85+.52*r+.02*sin(c*2), 1.36+.52*r+.02*sin(c*2+1)
                sway = .02*sin(c*1.7+r)
                frame, inner = rng.sample(CLOTH[:6], 2) if rng.random() < .75 else rng.sample(CLOTH, 2)
                hung.face(frame, *[at(x, v+sway*(z < z1), z) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
                g = .07
                hung.face(inner, *[at(x, v+.02+sway, z) for x, z in ((x0+g, z0+g), (x1-g, z0+g), (x1-g, z1-g), (x0+g, z1-g))])
                x, z = (x0+x1)/2, (z0+z1)/2
                hung.face(rng.choice(CLOTH), *[at(x+a*.08, v+.032+sway, z+b*.1) for a, b in ((-1, 0), (0, -1), (1, 0), (0, 1))])
    for i in (3, 6, 9, 13):  # dresses, shirts and bags on a line
        a, v = s.ribs[i]+.3, -2.75
        ribbon(p.near("cords"), "Lawn dry", at(a-.3, v, 2.3), at(a+3.6, v, 2.3), .012)
        for c in range(7):
            x, l, w, m = a+.25+.5*c, rng.uniform(.5, .95), rng.uniform(.16, .21), rng.sample(CLOTH, 3)
            z = 2.28
            hung.face(m[0], at(x-w*1.25, v, z-l), at(x+w*1.25, v+.02, z-l), at(x+w*.75, v, z-.1), at(x+w*.35, v, z), at(x-w*.35, v, z), at(x-w*.75, v, z-.1))
            for f0, f1, q in ((.04, .2, m[1]), (.45, .55, m[2])):
                k = lambda f: w*(1.25-.5*f)-.004
                hung.face(q, *[at(x+e*k(f), v+.016, z-l*(1-f)) for e, f in ((-1, f0), (1, f0), (1, f1), (-1, f1))])
    blue, deep = ("Canvas blue", "Canvas blue", "Blue door"), ("Awning", "Canvas", "Awning")
    tarp = p.near("tarpaulins")
    for i, long, mats, (va, ha), (vb, hb) in ((4.1, 1.5, deep, (-2.75, 2.25), (-.6, 2.95)), (6.0, 1.3, blue, (-2.7, 2.6), (-.2, 2.7)), (8.2, 1.6, deep, (-2.75, 2.3), (-.5, 3.0)),
                                              (11.3, 1.5, blue, (-2.8, 2.35), (-.3, 2.75)), (13.6, 1.4, deep, (-2.7, 2.6), (.9, 2.6))):
        a, b = i*s.bay, (i+long)*s.bay
        canvas(tarp, mats, [at(a, va, ha), at(b, va, ha+.25), at(b-.4, vb, hb), at(a+.4, vb, hb-.15)], .3, rng)
    # Over the head of the stairs: a blue one that falls to the sea wall with a pale one at its back, and two towards the houses.
    u = s.last
    canvas(tarp, blue, [at(u-.7, 3.45, 1.7), at(u+1.7, 3.4, 1.5), at(u+1.5, .35, 3.0), at(u-.6, .3, 3.05)], -.12, rng, 4, 4)
    canvas(tarp, ("Tarpaulin",), [at(u-.6, .3, 3.03), at(u+1.5, .35, 2.98), at(u+1.3, -.75, 2.4), at(u-.5, -.8, 2.45)], .06, rng, 3, 2)
    canvas(tarp, blue, [at(u-.6, -1.05, 2.9), at(u+2.9, -1.35, 2.95), at(u+3.1, -3.4, 2.0), at(u-.2, -3.5, 1.75)], .28, rng)
    canvas(tarp, deep, [at(u-4.6, -2.7, 2.2), at(u-2.3, -2.7, 2.5), at(u-2.5, -.9, 2.85), at(u-4.4, -.8, 2.7)], .25, rng)
    for a, b in (((-.6, .3, 3.05), (-4.2, .1, 3.35)), ((1.5, .35, 3.0), (3.2, .9, 3.2)), ((2.9, -1.35, 2.95), (3.2, 2.5, 3.0)), ((-.6, -1.05, 2.9), (-3.0, .1, 3.35))):
        ribbon(p.near("cords"), "Lawn dry", at(u+a[0], a[1], a[2]), at(u+b[0], b[1], b[2]), .014)
    # Molas over the sea-side boxes and a red ice box on its hand cart by the south mouth.
    for c in range(5):
        x, m = u-.4+.44*c, rng.sample(CLOTH[:6], 2)
        for r in range(2):
            z = 1.05+.5*r-.07*c
            hung.face(m[r], *[at(x+a, 3.2, z+b) for a, b in ((0, 0), (.4, -.05), (.4, .42), (0, .46))])
            hung.face(m[1-r], *[at(x+a, 3.18, z+b) for a, b in ((.08, .07), (.32, .03), (.32, .35), (.08, .38))])
    cooler(p, lambda a, b, h: at(.55+a, 1.5+b, h))
    p.finish()


def bench(p, at, slat="Slat"):
    """Slatted bench with curled iron ends. at(a, b, h) takes metres along, towards the walk, and up."""
    n, wood, end = .86, p.near("slats"), p.near("bench ends")
    for b, h, w, up in ((-.13, .43, .1, 0), (0, .43, .1, 0), (.13, .43, .1, 0), (-.245, .6, .1, 1), (-.285, .75, .1, 1), (-.32, .9, .1, 1)):
        across = add(at(0, 1, .3 if up else 0), at(0, 0, 0), -1)
        ribbon(wood, slat, at(-n, b, h), at(n, b, h), w, (0, 0, 1) if not up else across)
    ribbon(wood, "Door", at(-n, .182, .41), at(n, .182, .41), .04, add(at(0, 1, 0), at(0, 0, 0), -1))
    for a in (-n+.06, n-.06):
        for path in (((-.27, 0), (-.17, .22), (-.34, .97)), ((.26, 0), (.16, .22), (.2, .42))):
            tube(end, "Iron", [at(a, b, h) for b, h in path], .02, 3)
        side = add(at(1, 0, 0), at(0, 0, 0), -1)
        for path in (((.2, .42), (.28, .56), (.2, .68), (.09, .63), (.14, .55)), ((.2, .68), (-.27, .7)), ((-.05, .67), (.06, .5), (-.04, .44))):
            for x, y in zip(path, path[1:]):
                ribbon(end, "Iron", at(a, *x), at(a, *y), .034, side)


def seats(s):
    p = s.k.Parts(6, "Paseo benches")
    # Two on the open deck near the first rib, with their backs to the sea wall. The rest stand between the beds and look at the walk.
    for u, side, off in ((-4.6, 1, .72), (-7.2, 1, .72), *((s.ribs[i]+2.08, side, .46) for i, side in ((0, 1), (0, -1), (3, 1), (4, 1), (7, 1), (8, 1), (11, 1), (2, -1)))):
        edge = side*(s.half(u)-off)
        bench(p, lambda a, b, h: s.at(u+a, edge-side*b, h))
    p.finish()


def house(s):
    """White two-storey house on its mapped lot: blank south wall with a belt, balustraded roof terrace with a small tower, and behind the
    stalls an arched door and barred windows."""
    k = s.k
    p = k.Parts(1, "Old house")
    (a, va), (b, vb), back, west = s.house
    g, belt, top, rail = .1, D["belt"], D["cornice"], D["rail"]
    ring = [s.ax.xy(*c) for c in ((west[0]-g, west[1]-g), (a-g, .1-s.half(a)), (b+g, .1-s.half(b)), (back[0]+g, back[1]-g))]
    south, front, north, rear = [k.Line(q, r) for q, r in zip(ring, ring[1:]+ring[:1])]
    walk = lambda x: s.deck(a-g+x)
    base = walk(front.length)
    ledge = lambda x: walk(x)+1.02
    ops = [k.Opening(3.0, 1.35, base+1.55, base+2.7, .67, 8)]+[k.Opening(x, 1.15, base+1.55, base+3.35, 0, 1) for x in (6.2, 9.1, 12., 14.9)]
    k.wall(p.mid("wall"), "White", front, lambda x: walk(x)-.05, belt, ops, t=.2, back=False)
    k.quad(p.far("wall"), "White", front, 0, front.length, belt, top)
    k.quad(p.far("shade"), "Glass dark", front, .3, front.length-.3, base-.1, belt, -.21)
    for line in (south, north, rear):
        k.quad(p.far("wall"), "White", line, 0, line.length, 0, top)
    p.far("terrace").face("Roof grey", *[(*q, top+.02) for q in ring])
    # Mouldings: a flat belt between the storeys and a stepped cornice under the parapet.
    for line in (south, front):
        k.slab(p.mid("belt"), "White stain", line, 0, line.length, belt-.02, belt+.2, 0, .12, "Coping")
        k.slab(p.mid("cornice"), "White stain", line, -.1, line.length+.1, top-.3, top-.12, 0, .14, back=False)
        k.slab(p.far("cornice"), "Whitewash 07", line, -.2, line.length+.2, top-.12, top+.1, -.35, .26, "Whitewash 09")
    k.slab(p.mid("dado"), "White", front, 0, front.length, lambda x: walk(x)-.05, ledge, .012, .09, "Coping")
    # Roof terrace: balustrade, then a stretch of wall that climbs in a curve, then balustrade again.
    n = south.length
    for line, spans in ((south, ((0, 4.4), (8.4, n))), (front, ((0, 5.2), (10.2, front.length))), (north, ((0, north.length),)), (rear, ((0, rear.length),))):
        for x0, x1 in spans:
            k.slab(p.far("rail"), "Whitewash 07", line, x0, x1, rail-.13, rail, -.24, .02, "Whitewash 09")
            solid = line in (north, rear) or x0 > 9 or line is south and not x0
            if solid:
                k.slab(p.mid("parapet"), "Whitewash 04", line, x0, x1, top+.02, rail-.13, -.2, -.02)
                continue
            count = round((x1-x0)/.23)
            for x in (x0+.14, x1-.14):
                k.slab(p.mid("rail posts"), "Whitewash 05", line, x-.14, x+.14, top+.02, rail-.13, -.23, .01, bottom=False)
            for i in range(1, count):
                x = x0+(x1-x0)*i/count
                k.slab(p.near("balusters"), "Whitewash 05", line, x-.05, x+.05, top+.02, rail-.13, -.17, -.06, bottom=False, back=False)
                if not i % 3:
                    k.quad(p.mid("balusters"), "Whitewash 05", line, x-.045, x+.045, top+.02, rail-.13, -.07)
    rise = [(4.4, rail+1.35), (5.4, rail+1.2), (6.4, rail+.85), (7.4, rail+.4), (8.4, rail)]
    for (x0, h0), (x1, h1) in zip(rise, rise[1:]):
        lid = lambda x, x0=x0, x1=x1, h0=h0, h1=h1: h0+(h1-h0)*(x-x0)/(x1-x0)
        k.slab(p.far("gable"), "White", south, x0, x1, top, lid, -.25, 0, "Whitewash 09", ends="start" if x0 < 5 else False)
        k.slab(p.mid("gable cap"), "Whitewash 08", south, x0, x1, lambda x: lid(x)-.12, lambda x: lid(x)+.03, -.3, .07, ends=False)
    # Windows and the arched door behind their grilles.
    trim, pane = p.near("frames"), p.mid("panes")
    for o in ops:
        lo, hi = o.s-o.w/2, o.s+o.w/2
        k.quad(pane, "Glass dark", front, lo, hi, o.z, o.spring+.02+o.rise, -.19)
        for x0, x1 in ((lo, lo+.09), (hi-.09, hi), (o.s-.05, o.s+.05)):
            k.quad(trim, "Blue door", front, x0, x1, o.z, o.spring+.02, -.15)
        for z in (o.z+.02, o.z+.75, o.spring-.07):
            k.quad(trim, "Blue door", front, lo, hi, z, z+.08, -.14)
        if not o.rise:
            k.quad(trim, "Blue door", front, lo+.09, o.s-.05, o.z, o.z+.75, -.155)
        for j in range(9):  # iron grille standing off the wall
            x = lo-.05+(hi-lo+.1)*j/8
            ribbon(p.near("grilles"), "Iron", front.xyz(x, .16, o.z-.08), front.xyz(x, .16, o.spring+(o.rise*sqrt(max(0, 1-((x-o.s)/(o.w/2+.06))**2)) if o.rise else .06)), .02, (*front.n, 0))
        for z in (o.z-.06, (o.z+o.spring)/2, o.spring):
            ribbon(p.near("grilles"), "Iron", front.xyz(lo-.05, .165, z), front.xyz(hi+.05, .165, z), .028, (*front.n, 0))
            for x in (lo-.05, hi+.05):
                ribbon(p.near("grilles"), "Iron", front.xyz(x, 0, z), front.xyz(x, .165, z), .02)

    def window(line, x, w, z0, z1, d=0., leaves=True):
        """Dark opening in a blue frame, with its shutters folded back."""
        k.slab(p.mid("window frames"), "Canvas", line, x-w/2-.1, x+w/2+.1, z0-.1, z1+.1, d, d+.05, back=False)
        k.quad(p.mid("window panes"), "Glass dark", line, x-w/2, x+w/2, z0, z1, d+.06)
        k.quad(p.near("window bars"), "Awning navy", line, x-.03, x+.03, z0, z1, d+.068)
        for side in (-1, 1) if leaves else ():
            k.slab(p.near("shutters"), "Canvas", line, *sorted((x+side*(w/2+.12), x+side*(w+.08))), z0, z1, d+.02, d+.06, back=False)
    window(south, 5.0, .95, belt+1.7, belt+3.0, leaves=False)
    for x in (2.2, 5.6, 9., 12.4, 15.6):
        window(front, x, 1.0, belt+.75, belt+2.6)
    # Dark lean-to eave over the upper windows.
    e = [front.xyz(x, d, z) for x, d, z in ((-.1, 0, top-.35), (-.1, 1.05, top-.95), (front.length, 1.05, top-.95), (front.length, 0, top-.35))]
    p.far("eave").face("Roof tile dark", *e)
    p.mid("eave").face("Timber black", *[add(q, (0, 0, -.05)) for q in e[::-1]])
    # The tower stands back from the south parapet. Its flat roof has a deep blue edge over a timber soffit.
    (x0, x1), (y0, y1), high = D["tower"]
    c = [front.xy(x, -y) for x, y in ((x0, y1), (x0, y0), (x1, y0), (x1, y1))]
    eave = [front.xy(x, -y) for x, y in ((x0-.8, y1+.8), (x0-.8, y0-.7), (x1+.8, y0-.7), (x1+.8, y1+.8))]
    sides = [k.Line(q, r) for q, r in zip(c, c[1:]+c[:1])]
    for line in sides:
        k.quad(p.far("tower"), "White", line, 0, line.length, top, high)
    for q, r in zip(eave, eave[1:]+eave[:1]):
        k.quad(p.far("tower roof"), "Awning navy", k.Line(q, r), 0, dist(q, r), high-.06, high+.28)
    p.far("tower roof").face("Roof grey", *[(*q, high+.28) for q in eave])
    p.mid("tower soffit").face("Timber old", *[(*q, high-.05) for q in eave[::-1]])
    window(sides[0], 2.5, 1.35, top+.1, high-1.0, leaves=False)
    for x in (1.2, 3.3):
        window(sides[1], x, .5, top+1.1, high-.75, leaves=False)
    k.rod(p.far("flagpole"), "Trim grey", (*front.xy(3.6, -1.1), top), (*front.xy(3.6, -1.1), high+1.9), .035, 4)
    # Whitewash gone grey: runs below the belt and the cornice.
    for i, (line, z0, z1, holes, cells) in enumerate(((south, 0, belt-.02, (), (14., 5., 1.7)), (south, belt+.2, top-.3, (), (14., 5., 1.1)), (front, ledge, belt-.02, ops, (9., 5., 1.5)))):
        rain, cloud = W.runs(33+i, z1, 1.9, .2, 1.1), W.mottle(31+i, 1.6, 1.2, 2)
        used = W.coats((W.WHITE, lambda x, h: .16+.05*cloud(x, h)), (lambda x, h: .45*rain(x, h), W.WHITE, .5))
        W.skins(p, "face", line, z0, z1, W.WHITE, used, cells=cells, openings=holes, d=.008, seed=31+i)
    p.finish()


# North end.
def steps(s):
    k, q = s.k, s.flat
    p = k.Parts(3, "North steps")
    rise = (s.low-D["terrace"])/sum(D["riser"])
    u, z, w0 = s.head, s.low, D["stair"]+.05
    rng = random.Random(21778546)
    levels = []
    for g, count in enumerate(D["riser"]):
        for j in range(count):
            full = lambda x: (-s.half(x)-.05, s.half(x)+.08)
            w = full(u) if g == 3 else (-w0, w0)
            skin(p.far("risers"), "White stain", q(u-5, 0, z-.1), q(u, w[0], z-rise), q(u, w[1], z-rise), q(u, w[1], z), q(u, w[0], z))
            for edge, up in ((z-.003, -1), (z-rise+.003, 1)):  # whitewash worn off along the nose, dirt along the foot
                a = w[0]
                while a < w[1]-.2:
                    b = min(w[1], a+rng.uniform(.4, 1.5))
                    skin(p.near("worn paint"), W.WHITE.tone(rng.uniform(.35, .7)), q(u-5, a, z), *[q(u+.006, x, h) for x, h in ((a, edge), (b, edge), (b-rng.uniform(.02, .2), edge+up*rng.uniform(.004, .022)), (a+rng.uniform(.02, .2), edge+up*rng.uniform(.004, .022)))])
                    a = b+rng.uniform(.0, .3)
            z -= rise
            run = D["tread"] if j < count-1 else D["landing"][g] if g < 3 else 0
            if run:
                w = full(u) if g == 3 or (g == 2 and j == count-1) else (-w0, w0)
                if run < 1:
                    sheet(p.far("treads"), "Terrace", q, (u, u+run), w, z)
                else:
                    pad = [s.ax.xy(u, w[1]), s.ax.xy(u, w[0]), s.ax.xy(u+run, w[0]), s.ax.xy(u+run, w[1])]
                    W.floors(p, "landings", pad, z, *slabs(.46), cells=(9., 4., .8), seed=20+g)
                sheet(p.near("nosings"), "Granite", q, (u+run-.045, u+run), w, z+.006)
                levels.append((u, u+run, z))
                u += run
    for _ in range(90):  # fallen fig leaves
        a, b, h = rng.choice(levels)
        x, y, t = rng.uniform(a+.05, b-.05), rng.uniform(-1.6, 1.6), rng.uniform(0, tau)
        skin(p.near("fallen leaves"), rng.choice(("Lawn dry", "Leaf lime", "Flower yellow", "Stone tan")), q(x, y, h-5), *[q(x+.05*cos(t+f), y+.04*sin(t+f), h+.016) for f in (0, 2.2, 4.1)])
    p.finish()

    # White beds that step down beside the stair.
    p = k.Parts(1, "North beds")
    front = s.foot-2*D["tread"]-D["landing"][2]
    base = D["terrace"]+3*rise
    for side in (-1, 1):
        for u0, u1, top in ((s.head-.25, s.head+1.75, 2.46), (s.head+1.75, front, 1.98)):
            far = side*(s.half((u0+u1)/2)+.05)
            v = sorted((side*D["stair"], far))
            block(p.far("beds"), "White", q, (u0, u1), v, (.55, top), "Soil")
            rim = p.mid("bed rims")
            block(rim, "Coping", q, (u1-.2, u1+.03), (v[0]-.03*(side < 0), v[1]+.03*(side > 0)), (top-.16, top+.05))
            block(rim, "Coping", q, (u0, u1-.2), sorted((side*(D["stair"]-.03), side*(D["stair"]+.2))), (top-.16, top+.05))
            for x0, x1, c in (((u1+.012, v[0]), (u1+.012, v[1]), q(u0-4, side*2.4, top)), ((u0, side*(D["stair"]-.012)), (u1, side*(D["stair"]-.012)), q(u0, side*4, top))):
                for _ in range(round(dist(x0, x1)*2.6)):  # thin runs below the rim
                    f, w = rng.uniform(.03, .97), rng.uniform(.01, .06)/dist(x0, x1)
                    a, b, m = [tuple(x0[i]+(x1[i]-x0[i])*(f+g) for i in (0, 1)) for g in (-w, w, 0)]
                    skin(p.near("bed stains"), rng.choice(("White stain", "White shade", "White shade")), c, q(*a, top-.17), q(*b, top-.17), q(*m, max(.7, top-.17-rng.uniform(.06, .75))))
        # Quarter-round bed at the foot.
        reach, width = D["landing"][2]-.2, s.half(front)+.05-D["stair"]
        ring = [(front+reach*cos(t), side*(D["stair"]+width*sin(t))) for t in [pi/2*j/6 for j in range(7)]]
        top, c = base+.42, q(front, side*(D["stair"]+width/2), base+.2)
        skin(p.far("curved beds"), "Soil", q(front, side*2.5, 0), *[q(*r, top) for r in ring], q(front, side*D["stair"], top))
        for r0, r1 in zip(ring, ring[1:]):
            skin(p.far("curved beds"), "White", c, q(*r0, base-.2), q(*r1, base-.2), q(*r1, top), q(*r0, top))
            i0, i1, o0, o1 = [(front+(r[0]-front)*f, side*(D["stair"]+(abs(r[1])-D["stair"])*f)) for f in (.86, 1.02) for r in (r0, r1)]
            rim = p.mid("bed rims")
            skin(rim, "Coping", q(front, side*2.2, top-3), q(*o0, top+.05), q(*o1, top+.05), q(*i1, top+.05), q(*i0, top+.05))
            skin(rim, "Coping", c, q(*o0, top-.12), q(*o1, top-.12), q(*o1, top+.05), q(*o0, top+.05))
        # White boxes that hold the last three pairs of posts.
        for j, i in enumerate((-1, -2, -3)):
            u0 = s.ribs[i]
            v = sorted((side*2.12, side*(3.42-.12*j)))
            front_paint = "Tarpaulin" if side < 0 and not j else "White"
            block(p.mid("boxes"), front_paint, s.at, (u0-.75, u0+.8), v, (-.05, .72), "Soil")
            block(p.near("box rims"), "Coping", s.at, (u0-.77, u0+.82), (v[0]-.02, v[0]+.1), (.62, .75))
            block(p.near("box rims"), "Coping", s.at, (u0-.77, u0+.82), (v[1]-.1, v[1]+.02), (.62, .75))
            shrub(p, s.at(u0, side*2.75, .7), .58, .85+.1*j, 250+j+10*side, "Golden leaf" if j else "Hedge leaf", ("Flame",), .1)
    p.finish()


def lamp(s, p, c, z, h=4.3):
    """Garden lamp of the photos: leafy bell foot, tall fluted column and the kit's six-pane head."""
    k, base = s.k, h-.92
    k.lathe(p.far("lamps"), "Iron", c, z, [(.14, 0), (.045, .7), (.035, base)], 3, 0, False)
    k.lathe(p.mid("lamps"), k.FLUTED, c, z, [(.16, .1), (.085, .75), (.07, .8, .87), (.05, base, .87)], 10, 0, False)
    k.lathe(p.near("lamps"), k.FLUTED, c, z, [(.3, 0), (.29, .06), (.2, .16, .8), (.21, .3, .85), (.14, .42), (.15, .5), (.1, .62, .85), (.09, 1.05, .85), (.115, 1.1), (.075, 1.16)], 10, 0, False)
    k.lathe(p.near("lamps"), "Iron", c, z+base-.05, [(.05, 0), (.085, .04), (.05, .08)], 6, 0, False)
    k.lantern(p.far("lamps"), p.near("lamps"), c, z+base, 1.24, 0, False, p.mid("lamps"))


def sheeting(part, at, length, high, rng):
    """Thin metal sheets in slanting streaks of close greys, with rusty posts between them and a dark gap at the ground.
    at(x, h, d) gives a point x along, h up and d out."""
    greys, inside, n = ("White stain", "Trim grey", "Granite", "Granite", "Paving dark", "Step paint"), at(length/2, high/2, -9), max(1, round(length/1.05))
    for i in range(n):
        a, b, g = length*i/n+.02, length*(i+1)/n-.02, rng.uniform(1, 3)
        foot, head = [[a, *sorted(rng.uniform(a+.05, b-.05) for _ in range(6)), b] for _ in (0, 1)]
        for j in range(7):
            g = min(4.4, max(0, g+rng.uniform(-1.3, 1.3)))
            skin(part, greys[int(g)], inside, at(foot[j], .05, .012), at(foot[j+1], .05, .012), at(head[j+1], high, .012), at(head[j], high, .012))
        for _ in range(4):  # rust along the lower edge
            x, r = rng.uniform(a, b-.12), rng.uniform(.03, .12)
            skin(part, rng.choice(("Door dark", "Timber old")), inside, at(x, .05, .016), at(x+r, .05, .016), at(x+.6*r, .05+rng.uniform(.02, .09), .016))
    for i in range(n+1):
        x = min(length-.02, max(.02, length*i/n))
        skin(part, "Stone grey", inside, *[at(x+u, h, .024) for u, h in ((-.02, 0), (.02, 0), (.02, high), (-.02, high))])
        skin(part, "Door dark", inside, *[at(x+u, h, .028) for u, h in ((.008, 0), (.016, 0), (.016, high*.8), (.008, high))])
    skin(part, "Timber black", inside, *[at(x, h, .008) for x, h in ((0, 0), (length, 0), (length, .05), (0, .05))])


def terrace(s):
    """Brick-edged terrace below the steps with its lamps, kiosk, hat stand and bench, and the street beyond."""
    k, q = s.k, s.flat
    p = k.Parts(3, "North terrace")
    z, u0 = D["terrace"], s.foot
    v0 = s.half(u0)+.12
    span, reach = s.half(u0)+.1, D["reach"]

    def point(out, f):
        """Rounded nose of the terrace. f runs from 0 at the sea wall to 1 at the land side."""
        t0 = -asin(v0/(5+out))
        t = t0+(pi/2-t0)*f
        return u0+(reach+out)*cos(t), -(span+out if t > 0 else 5+out)*sin(t)
    curve = lambda out, n: [point(out, j/n) for j in range(n+1)]
    low, rng = z-D["ring"], random.Random(28643345)
    region = [s.ax.xy(*c) for c in curve(-.2, 10)]+[s.ax.xy(u0, v0)]
    region = region if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(region, region[1:]+region[:1])) > 0 else region[::-1]
    W.floors(p, "slab", region, z, *slabs(.18), cells=(12., 4.5, 1.5), seed=14)
    # Two curved steps: bricks on edge over a course of stretchers, with wide pale mortar.
    for top, out in ((z, 0), (low, .44)):
        inner, outer = curve(out-.25, 9), curve(out, 9)
        for i in range(9):
            for part, mat, o in ((p.far("steps"), "Brick light", 0), (p.near("mortar"), "Mortar", .006)):
                a, b = [q(*point(out+o, (i+f)/9), 0)[:2] for f in (0, 1)]
                skin(part, mat, q(*inner[i], -5), q(*inner[i], top+.012+o), q(*inner[i+1], top+.012+o), (*b, top+.012+o), (*a, top+.012+o))
                skin(part, mat, q(u0, 0, 0), (*a, .1), (*b, .1), (*b, top+.012+o), (*a, top+.012+o))
        n = 72
        for i in range(n):
            t0, t1 = [(i+f)/n for f in (.09, .91)]
            mat = rng.choice(("Brick", "Brick dark", "Brick", "Brick worn"))
            skin(p.near("bricks"), rng.choice(("Brick light", "Brick light", "Brick")), q(*point(0, t0), -5), *[q(*point(out+o, t), top+.026) for o, t in ((-.235, t0), (-.235, t1), (.014, t1), (.014, t0))])
            skin(p.near("bricks"), mat, q(u0, 0, 0), *[q(*point(out+.018, t), h) for t, h in ((t0, top-.088), (t1, top-.088), (t1, top+.014), (t0, top+.014))])
        if out:
            continue
        inner, outer = curve(0, 9), curve(.2, 9)
        for i in range(9):
            skin(p.mid("lower tread"), "Paving light", q(*inner[i], -5), *[q(*r, low+.002) for r in (inner[i], inner[i+1], outer[i+1], outer[i])])

    def band(part, mat, u, v, h):
        c = clip([s.ax.xy(*c) for c in ((u[0], v[0]), (u[0], v[1]), (u[1], v[1]), (u[1], v[0]))], region)
        if c:
            skin(part, mat, (*c[0], z-9), *[(*x, z+h) for x in c])
    for i in range(5):
        u = u0+1.3+1.65*i
        band(p.mid("brick bands"), "Brick light", (u, u+.2), (-6, 6), .016)
    for v, w in ((-.4, .36), (2.4, .3)):
        band(p.mid("brick bands"), "Brick light", (u0, u0+14), (v-w/2, v+w/2), .02)
        for j in range(30):
            band(p.near("brick joints"), "Brick joint", (u0+.1+.3*j, u0+.113+.3*j), (v-w/2, v+w/2), .025)
    for _ in range(90):  # exposed aggregate
        x, y, r = u0+rng.uniform(.2, 8.6), rng.uniform(-3.2, 3), rng.uniform(.012, .035)
        band(p.near("aggregate"), rng.choice(("Paving light", "Paving dark", "Stone grey", "Mortar", "Stone tan")), (x-r, x+r), (y-r, y+r*.8), .013)
    for u, v in ((u0+1.6, -2.7), (u0+6.7, .55)):
        skin(p.near("manhole covers"), "Iron light", q(u, v, -5), *[q(u+.33*cos(tau*i/12), v+.33*sin(tau*i/12), z+.03) for i in range(12)])
        skin(p.near("manhole covers"), "Tread", q(u, v, -5), *[q(u+.26*cos(tau*i/8), v+.26*sin(tau*i/8), z+.036) for i in range(8)])
    # Pavement on to the footpath of the map: pale panels beside the sea wall.
    west = -(s.ax.a[0]-D["west"])/s.ax.u[0]  # where the axis of the walk meets the end line
    edge = lambda v: west-v*s.ax.n[0]/s.ax.u[0]
    town = -s.half(s.last)+.2
    street = W.plan([s.ax.xy(*c) for c in ((u0+.6, v0+.05), (s.end-.1, s.uv(s.land[5])[1]-.65), (edge(3.2), 3.2), (edge(town), town), (u0+.6, town))])
    slope = lambda x, y: s.street(s.uv((x, y))[0])
    W.floors(p, "street", street, slope, *slabs(.0), cells=(15., 5., 5.), seed=15)
    grit(p.near("street grit"), street, slope, .0, 160, 16)
    for i in range(1, 9):
        u = u0+D["reach"]+1.45*i
        lo, hi = max(town, (u-west)*-s.ax.u[0]/s.ax.n[0]) if u > edge(town) else town, 3.3
        if hi-lo > .3:
            skin(p.near("street joints"), "Soot", s.flat(u, lo, -9), *[s.flat(x, y, s.street(x)+.014) for x, y in ((u, lo), (u+.018, lo), (u+.018, hi), (u, hi))])
    p.finish()

    p = k.Parts(6, "North terrace")
    # Kiosk: a white canvas roof with a soft hem on steel poles, over an L-shaped counter of metal sheets with a dark plank on top.
    c, r, h = (u0+2.7, 2.55), 1.25, z+2.05
    corner = [(c[0]+a*r, c[1]+b*r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    on = lambda a, b, f, g, lift=0.: q(*[(a[e]+(b[e]-a[e])*f)*(1-g)+c[e]*g for e in (0, 1)], h+.05+.9*g-.1*sin(pi*g)*(1-abs(2*f-1))+lift)
    for i in range(4):
        a, b = corner[i], corner[(i+1) % 4]
        skin(p.far("tent"), "White" if i % 2 else "White shade", q(*c, h), q(*a, h+.05), q(*b, h+.05), q(*c, h+.95))
        skin(p.mid("tent"), "White shade", q(*c, h+3), q(*a, h+.02), q(*b, h+.02), q(*c, h+.9))
        steps = 0, .3, .62, 1.
        for g0, g1 in zip(steps, steps[1:]):  # the canvas sags a little between its seams
            for j in range(4):
                f = [on(a, b, x, g, .04) for x, g in ((j/4, g0), ((j+1)/4, g0), ((j+1)/4, g1), (j/4, g1))]
                skin(p.near("canvas"), rng.choice(("White", "White", "Coping")), q(*c, h-3), *(f if g1 < 1 else f[:3]))
        for j in range(8):  # hem in folds, grey with dirt at its lower edge
            (m, n), wave = [[a[e]+(b[e]-a[e])*(j+f)/8+(a[e]+b[e]-2*c[e])*.02*((j+f) % 2) for e in (0, 1)] for f in (0, 1)], [.03*((j+f) % 2) for f in (0, 1)]
            low = [h-.2-w for w in wave]
            skin(p.mid("tent"), "White" if j % 2 else "White shade", q(*c, h), q(*m, low[0]), q(*n, low[1]), q(*n, h+.06), q(*m, h+.06))
            out = lambda p: [p[e]+(p[e]-c[e])*.006 for e in (0, 1)]
            skin(p.near("canvas"), rng.choice(("White stain", "White stain", "Mortar")), q(*c, h), q(*out(m), low[0]), q(*out(n), low[1]), q(*out(n), low[1]+rng.uniform(.03, .09)), q(*out(m), low[0]+rng.uniform(.03, .09)))
        pole = [a[e]*.92+c[e]*.08 for e in (0, 1)]
        tube(p.mid("tent"), "Granite", [q(*pole, z), q(*pole, h+.04)], .024, 4)
        tube(p.near("canvas"), "Granite", [q(*pole, h+.0), q(*c, h+.86)], .018, 3)
        other = [b[e]*.92+c[e]*.08 for e in (0, 1)]
        tube(p.near("canvas"), "Granite", [q(*pole, h-.03), q(*other, h-.03)], .018, 3)
    tops = z+.88
    for (a0, a1), (b0, b1) in (((.55, 1.1), (-1.02, 1.0)), ((-1.0, .5), (-1.02, -.6))):
        block(p.mid("counter"), "Granite", q, (c[0]+a0, c[0]+a1), (c[1]+b0, c[1]+b1), (z, tops))
        block(p.mid("counter"), "Door dark", q, (c[0]+a0-.05, c[0]+a1+.14), (c[1]+b0-.12, c[1]+b1+.05), (z+.945, z+.98), bottom=True)
    sheeting(p.near("sheets"), lambda x, y, d: q(c[0]+1.1+d, c[1]-1.02+x, z+y), 2.02, .88, rng)
    sheeting(p.near("sheets"), lambda x, y, d: q(c[0]-1.+x, c[1]-1.02-d, z+y), 2.1, .88, rng)
    for x, y in ((1.08, -1.), (1.08, 0), (1.08, .98), (0, -1.), (-.98, -1.)):  # studs hold the plank clear of the sheets
        tube(p.near("sheets"), "Stone dark", [q(c[0]+x, c[1]+y, tops), q(c[0]+x, c[1]+y, z+.95)], .02, 3)
    # Folding tables with a pale top on bent steel legs.
    for x0, y0, long, wide in ((c[0]-1.6, c[1]-2.4, .8, 1.6), (c[0]+.05, c[1]-1.95, .7, .8)):
        block(p.near("folding table"), "White stain", q, (x0, x0+long), (y0, y0+wide), (z+.72, z+.755), bottom=True)
        for x in (x0+.08, x0+long-.08):
            for y, lean in ((y0+.2, -.12), (y0+wide-.2, .12)):
                tube(p.near("folding table"), "Iron", [q(x, y+lean, z), q(x, y+lean*.7, z+.12), q(x, y-lean*.3, z+.45), q(x, y-lean*.4, z+.72)], .014, 3)
            ribbon(p.near("folding table"), "Iron", q(x, y0+.24, z+.45), q(x, y0+wide-.24, z+.45), .025)
    felt = ("White", "Marble", "White", "Mortar", "Bark light", "Stone plum")
    for i in range(8):
        hat(p.near("hats"), rng.choice(felt), "Soot", q(c[0]-1.4+.36*(i % 2), c[1]-2.2+.38*(i//2), z+.765), .15)
    for i in range(9):  # along the counter, some of them in piles
        for j in range(rng.choice((1, 1, 1, 2))):
            hat(p.near("hats"), rng.choice(felt), rng.choice(("Soot", "Soot", "Brick")), q(*((c[0]+.86+.1*(i % 2), c[1]-.85+.3*i) if i < 6 else (c[0]-.62+.38*(i-6), c[1]-.8)), z+.985+.045*j), .15)
    # Hat stand on castors.
    g = u0+1.7, .75
    tube(p.near("hat stand"), "White", [q(*g, z+.08), q(*g, z+2.25)], .022, 4)
    for i in range(4):
        a = tau*i/4+.4
        tube(p.near("hat stand"), "White", [q(*g, z+.12), q(g[0]+.36*cos(a), g[1]+.36*sin(a), z+.06)], .018, 3)
    for i in range(14):
        a, w = i*2.4, z+.55+.125*i
        e = g[0]+.27*cos(a), g[1]+.27*sin(a)
        ribbon(p.near("hat stand"), "White", q(*g, w-.08), q(*e, w), .014)
        if i < 11:
            hat(p.near("hats"), rng.choice(felt), rng.choice(("Soot", "Brick")), q(*e, w), .14)
    b = u0+5.6
    bench(p, lambda x, y, w: q(b+x, s.half(b)-.45-y, z+w), "Stone red")
    # Utility pole with its blue conduit and transformer, and an empty sign frame beside it.
    y = -s.half(u0)-.05
    k.lathe(p.far("utility pole"), "Trim grey", s.ax.xy(u0+1.9, y), 0, [(.16, 0), (.1, 10.7)], 6)
    tube(p.mid("utility pole"), "Canvas blue", [q(u0+2.1, y+.08, .4), q(u0+2.08, y+.07, 5.8)], .06, 5)
    k.lathe(p.mid("utility pole"), "Granite", s.ax.xy(u0+2.2, y+.3), 7.2, [(.25, 0), (.27, .1), (.27, .85), (.12, .97)], 8)
    tube(p.near("utility pole"), "Trim grey", [q(u0+2.2, y+.3, 7.05), q(u0+1.95, y, 6.7)], .03, 3)
    frame = [q(u0+2.9, y+a, h) for a, h in ((.1, 3.2), (1.0, 3.35), (1.0, 4.35), (.1, 4.2))]
    tube(p.near("sign frame"), "Iron", [q(u0+2.9, y+.55, .5), q(u0+2.9, y+.55, 3.28)], .035, 4)
    for a, b in zip(frame, frame[1:]+frame[:1]):
        tube(p.near("sign frame"), "Iron", [a, b], .025, 3)
    p.finish()
    p = k.Parts(7, "North terrace")
    for u, v, h in ((u0+3.0, -4.2, .32), (u0+4.4, s.half(u0+4)-.4, z)):
        lamp(s, p, s.ax.xy(u, v), h)
    k.box(p.mid("lamps"), "Mortar", s.ax.xy(u0+3.0, -4.2), 0, (.7, .7), 0, .325)
    p.finish()


def figs(s):
    """Clipped fig trees whose crowns meet over the steps: winding limbs that end in leafy masses, close together like a clipped hedge from
    outside and open enough from below to show limbs, hanging roots and pieces of sky."""
    p = s.k.Parts(5, "Fig trees")
    rng = random.Random(28735738)
    soft = lambda x: copysign(abs(x)**.75, x)  # rounds a ball out towards a box
    trees = (s.head+2.9, 2.5, 1.2, 7.9, 4.4), (s.head+2.7, -2.5, 1.2, 8.1, 4.4), (s.head+.3, 2.75, 1.6, 6.4, 3.3)
    for i, (u, v, ground, h, r) in enumerate(trees):
        at = lambda d, f: s.flat(u+r*f*soft(d[0]), v+r*f*soft(d[1]), ground+h*(.68+(.34 if d[2] > 0 else .2)*f*soft(d[2])))
        n = 36 if i < 2 else 20
        for j in range(n):
            z = -.5+1.5*(j+.5)/n
            a, w = 2.39996*j+i, sqrt(1-z*z)
            d = unit((w*cos(a)+rng.uniform(-.12, .12), w*sin(a)+rng.uniform(-.12, .12), z))
            c = at(d, .76)
            if any(hypot(s.uv(c)[0]-t[0], s.uv(c)[1]-t[1]) < .45*t[4] and c[2] < t[2]+.95*t[3] for t in trees[:i]+trees[i+1:]):
                continue
            patch, high = .55*(F.noise(c[0]*.5, c[1]*.5, c[2]*.6, 5)-.5), (c[2]-ground)/h-.7

            def paint(k, up):
                t = -.04+.46*k+.2*up+.9*high+patch+rng.uniform(-.1, .1)+.2*rng.random()**3
                return F.tone("Clipped leaf" if k > .4 and rng.random() < t+.16 else "Fig leaf", t)
            size = r*rng.uniform(.25, .31)
            mass(p, "crowns", rng, c, (size, size, .85*size), unit(add(s.way(d[0], d[1], 0), (0, 0, 1), 1.1*d[2])), paint, round(102*size*size/1.5), .28, .54, blade, 9, 13, 4, broad=.6)
        for part, count, reach, long in ((p.far("shade"), 14, .42, 1.6), (p.mid("shade"), 100 if i < 2 else 50, .55, 1.)):  # crossing leaves deep in the crown
            for _ in range(count):
                d = unit(tuple(rng.gauss(0, 1) for _ in range(3)))
                way = toss(rng, 1)
                blade(part, F.tone("Fig leaf", rng.uniform(0, .16)), add(at(d, rng.uniform(.05, reach)), unit(way), -.5*long), way, toss(rng, 1), long*rng.uniform(.75, 1.2), .46)
        fork = s.flat(u+rng.uniform(-.2, .2), v+rng.uniform(-.2, .2), ground+h*.2)
        tube(p.mid("limbs"), F.tone("Pale bark", .4), [s.flat(u, v, ground-.1), s.flat(u+.05, v, ground+.25), add(fork, (0, 0, .1))], .46, 6, .3)
        for l in range(6):  # fluted foot
            a, hand = tau*l/6, rng.uniform(-.7, .7)
            line = [s.flat(u+f*cos(a+hand*g), v+f*sin(a+hand*g), ground+g*h*.2) for f, g in ((.62, 0.), (.4, .3), (.27, .95))]
            tube(p.near("limbs"), F.tone("Pale bark", rng.uniform(.3, .75)), line, .13, 3, .07)
        for l in range(6):
            a = tau*(l+rng.uniform(-.25, .25))/6
            end = at((cos(a)*.9, sin(a)*.9, rng.uniform(-.35, .3)), .74)
            line = [add(add(fork, (.16*cos(a), .16*sin(a), -.25)), add(end, fork, -1), t) for t in (0, .22, .45, .7, 1)]
            line = [line[0], *[add(q, (rng.uniform(-.34, .34), rng.uniform(-.34, .34), rng.uniform(-.1, .3))) for q in line[1:-1]], line[-1]]
            tube(p.mid("limbs"), F.tone("Pale bark", rng.uniform(.3, .65)), line, .17, 4, .05)
        for _ in range(14 if i < 2 else 8):  # roots hang in curtains
            a, f, long = rng.uniform(0, tau), rng.uniform(.2, .8)*r, rng.uniform(.5, 1.5)
            for _ in range(9):
                c = s.flat(u+f*cos(a)+rng.gauss(0, .16), v+f*sin(a)+rng.gauss(0, .16), ground+h*.55)
                b = add(c, (rng.uniform(-.05, .05), rng.uniform(-.05, .05), -long*rng.uniform(.6, 1.1)))
                w = s.way(*rng.choice(((.011, .004), (.004, .011))), 0)
                p.near("aerial roots").face(F.tone("Bark", rng.uniform(.1, .7)) if rng.random() < .7 else "Door dark", add(c, w), add(c, w, -1), b)
    p.finish()


def build(e):
    global F, W
    F, W = e.kit.flora, e.kit.weather
    s = Site(e)
    for part in (shell, paving, iron, roof, beds, stalls, seats, house, steps, terrace, figs):
        part(s)
