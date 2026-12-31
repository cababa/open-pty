"""White arcade round the obelisk court, the gallery behind it and the promenade deck above."""
# SPDX-License-Identifier: CC0-1.0
from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from math import atan2, ceil, cos, degrees, dist, pi, radians, sin, sqrt, tau
from pathlib import Path
import random

_spec = spec_from_file_location("bovedas_skin", Path(__file__).with_name("bovedas_skin.py"))
skin = module_from_spec(_spec)
_spec.loader.exec_module(skin)

# Our own estimates in metres, read from photographs with solved cameras. Outlines and levels come from the plan.
SIZE = dict(
    thick=.62, foot=.4, abacus=3.67, lid=6.7, seam=5.86,  # wall
    gap=.27, ring=.265, endRing=.54, proud=.03,           # half the wall between two arches, arch stones
    follow=.55, most=.25, corner=.25, tail=.42,          # how far the wall leaves the plan circle to stay under the lamps
    pier=.215, cap=(.145, .17), lampRoom=.25,              # parapet piers: half width, reach of the cap to the court and the deck
    shaft=.205, ceiling=5.42, beam=5.06,
    step=.12, kerb=.3, brick=.13, seat=(1.55, .32), benches=(10.1, 12.55, 19.1, 21.8, 26.4, 29.1),
    tablet=(1., 1.12, 3.72), tablets=(31.5, 3., -26.4, -53.1, -79.7, -106.4, -133., -159.7), plaque=42.,
    laid=(.4, .2), clear=2.2,                              # one brick of the deck, distance of the terrace kerb from the top step
    lining=.3)                                             # thickness of the wall between the deck and the theatre
# South and west side of the terrace kerb, which the plan leaves open. Degrees and metres from the arcade centre,
# read from the panorama 54069124, then metres up from the stair and out from its plaza side.
SOUTH = ((-142, 11.5), (-132, 11.9), (-120, 12.5), (-108, 13.1), (-96, 13.6), (-84, 13.9), (-72, 13.8), (-60, 13.5), (-48, 13.))
WEST = ((2.2, 3.1), (3., 3.05), (4.4, 2.7), (6.2, 2.05))
# Neutral finishes of the shaded gallery from pale to dark. The viewer lets light under the roof, so the paint carries the shade.
DUSK = "Mortar", "Old marble 05", "Cane 3", "Old marble 06", "Cane 2", "Old marble 07", "Cane 1", "Deck concrete 07"
STONE = "Pale bark 5", "Terrace", "Deck concrete 05", "Pale bark 4", "Pale bark 3", "Pale bark 2", "Pale bark 6"  # tablets, from the clean face to the engraving, then the mouldings
DIRT = "Terrace", "Bark 5"                                 # round the feet of what stands on the deck
OPEN = "Sand joint 05", "Sand joint 05", "Old brick 11", "Sand joint 04"  # joints without sand


@dataclass
class Bow:
    """Round arch on a path: centre station, radius, height of the centre and the corners that every level shares."""
    s: float
    r: float
    z: float
    end: bool
    rim: list

    def at(self, angle, r):
        return self.s+r*sin(angle), self.z+r*cos(angle)


def build(e):
    k, z = e.kit, e.level
    way = Way(e)
    made = {n: k.Parts(c, n) for c, n in ((1, "Arcade"), (1, "Arcade columns"), (1, "Arcade parapet"), (2, "Gallery"), (3, "Promenade deck"),
                                          (6, "Promenade benches"), (7, "Promenade lamps"))}
    wall(k, made["Arcade"], way)
    ends(k, made["Arcade"], way, z)
    columns(k, made["Arcade columns"], way, z)
    parapet(k, made["Arcade parapet"], way, z)
    head(k, made["Arcade parapet"], e, way, z)
    gallery(k, made["Gallery"], way, e, z)
    promenade(k, made["Promenade deck"], e, way, z)
    lining(k, made["Arcade parapet"], e, z)
    seats(k, made["Promenade benches"], way, e, z)
    lamps = made["Promenade lamps"]
    for p in e.plan["arcade"]["lamps"]:
        k.lamp(lamps.far("lamps"), lamps.mid("lamps"), lamps.near("lamps"), tuple(p), z.coping+.01, z.lampTop-z.coping-.01)
        skin.contact(lamps.near("dirt"), ("Old marble 08",), k.Line(tuple(p), (p[0]+1, p[1])), 0, 0, (.17, .17), z.coping+.016)
    for p in made.values():
        p.finish()


class Way:
    """The wall as one chain from the vault front, round the court, to the stair, with its arches and piers.

    The photos show every lamp over a column. The plan lamps stand on a circle about 0.4 m off the arcade's own, so the
    wall leaves the plan radius by up to 0.25 m to stay below them, and the columns take the bearings of the lamps.
    """

    def __init__(self, e):
        k, a, S = e.kit, e.plan["arcade"], SIZE
        self.k, self.c, self.r = k, tuple(a["centre"]), a["radius"]
        (e0, e1), west = [[tuple(q) for q in a["ends"][n]] for n in ("east", "west")]
        self.east, self.west = k.Line(e0, e1), k.Line(*west)
        low = self.west.xy(-S["corner"])
        spots = [self.polar(q) for q in a["lamps"][2:-2]]
        near = [(b, self.r+max(-S["most"], min(S["most"], S["follow"]*(q-S["thick"]/2-self.r)))) for b, q in spots]
        self.knots = [self.polar(e1), *near, self.polar(low)]
        points, marks = [e0], []

        def bay(place, s, r, crown, end):
            far = r/cos(pi/12)
            marks.append((len(points), far, r, crown-r, end))
            points.extend(place(s+far*x) for x in (-1, -sqrt(3)/2, -.5, 0, .5, sqrt(3)/2, 1))

        half, top = a["ends"]["archWidth"]/2, a["ends"]["crown"]
        bay(self.east.xy, self.east.length/2, half, top, True)
        points.append(e1)
        last = len(self.knots)-2
        for i, ((b, r0), (b1, r1)) in enumerate(zip(self.knots, self.knots[1:])):
            m = (r0+r1)/2
            wide = min(a["archWidth"], radians(b-b1)*m-2*S["gap"])
            mid = b1+degrees((S["gap"]+wide/2)/m) if i == 0 else b-degrees((S["gap"]+wide/2)/m) if i == last else (b+b1)/2
            bay(lambda s, mid=mid, m=m: self.face(mid-degrees(s/m)), 0, wide/2, a["crown"], False)
        points.append(low)
        bay(self.west.xy, self.west.length/2, half, top, True)
        # The wall runs on into the leaning side wall of the stair, until it stands under the last lamp.
        points.append(self.west.xy(self.west.length+S["tail"]))
        self.path = path = k.Chain(points)
        self.bows = []
        for i, far, r, h, end in marks:
            rim = [(path.k[i+j], h+far*q) for j, q in enumerate((0, .5, sqrt(3)/2, 1, sqrt(3)/2, .5, 0))]
            self.bows.append(Bow(path.k[i+3], r, h, end, rim))
        self.corners = path.k[marks[1][0]-1], path.k[marks[-1][0]-1]
        self.piers = [self.station(b) for b, _ in near]
        # Coping and deck face need fewer corners than the arches.
        self.top = k.Chain([path.xy(s) for s in sorted({0, *self.corners, *self.piers, *(o.rim[i][0] for o in self.bows for i in (2, 4)), path.length})])
        self.deck = k.Chain([self.top.xy(s, -S["thick"]) for s in self.top.k[::-1]])
        self.lamps = [self.along(tuple(q)) for q in a["lamps"]]

    def polar(self, q):
        b = degrees(atan2(q[1]-self.c[1], q[0]-self.c[0]))
        return b-360 if b > 90 else b, dist(q, self.c)

    def point(self, b, r):
        return self.c[0]+r*cos(radians(b)), self.c[1]+r*sin(radians(b))

    def radius(self, b):
        """Distance of the court face from the centre."""
        return next((r+(r1-r)*(b0-b)/(b0-b1) for (b0, r), (b1, r1) in zip(self.knots, self.knots[1:]) if b >= b1), self.knots[-1][1])

    def face(self, b):
        return self.point(b, self.radius(b))

    def station(self, b, path=None):
        return reach(self.c, (cos(radians(b)), sin(radians(b))), path or self.path, 0)[1]

    def along(self, q, path=None):
        """Station and offset of a point beside the wall."""
        p, best = path or self.path, None
        for i, (a, b) in enumerate(zip(p.p, p.p[1:])):
            l = self.k.Line(a, b)
            s = max(0, min(l.length, (q[0]-a[0])*l.u[0]+(q[1]-a[1])*l.u[1]))
            m = dist(q, l.xy(s))
            if best is None or m < best[0]:
                best = m, p.k[i]+s, (q[0]-a[0])*l.n[0]+(q[1]-a[1])*l.n[1]
        return best[1:]

    def across(self, s):
        """Station on the deck side that faces station s of the court side."""
        k, d = self.top.k, self.deck.k
        s = self.along(self.path.xy(s), self.top)[0]
        i = max(j for j, v in enumerate(k[:-1]) if v <= s)
        return d[-1-i]+(d[-2-i]-d[-1-i])*(s-k[i])/(k[i+1]-k[i])

    def low(self, s):
        """Foot of the wall: the ground at the end piers, the capitals between the arches."""
        return SIZE["foot"] if s < self.bows[1].s or s > self.bows[-2].s else SIZE["abacus"]


def reach(o, u, path, d):
    """Distance along a ray from o to a path drawn at offset d, and the station it meets."""
    pts = [path.xy(s, d) for s in path.k]
    best = 1e9, 0
    for s, s1, a, b in zip(path.k, path.k[1:], pts, pts[1:]):
        v, w = (b[0]-a[0], b[1]-a[1]), (a[0]-o[0], a[1]-o[1])
        det = u[0]*v[1]-u[1]*v[0]
        if abs(det) > 1e-9:
            g, h = (w[0]*v[1]-w[1]*v[0])/det, (w[0]*u[1]-w[1]*u[0])/det
            if g > 0 and -1e-6 <= h <= 1+1e-6:
                best = min(best, (g, s+(s1-s)*h))
    return best


# Shapes along a path.
def sweep(part, mat, path, s0, s1, profile, k, ends=True):
    """Moulding from (d, z) pairs, listed from the front foot up, over and down the back. `mat` may be a function of (s, z)."""
    c = k.cuts(path, s0, s1)
    for a, b in zip(c, c[1:]):
        for (d, z), (d1, z1) in zip(profile, profile[1:]):
            part.face(mat((a+b)/2, (z+z1)/2) if callable(mat) else mat, path.xyz(a, d, z), path.xyz(b, d, z), path.xyz(b, d1, z1), path.xyz(a, d1, z1))
    if ends:
        m = mat(s0, profile[0][1]) if callable(mat) else mat
        part.face(m, *[path.xyz(s0, *q) for q in profile])
        part.face(m, *[path.xyz(s1, *q) for q in profile[::-1]])


def taper(part, mat, path, s, rows, mid=False, caps=True):
    """Block that changes size with height. Rows are (half width, depth, z), from the foot up."""
    def line(h, d, z):
        return [path.xyz(s-h, -.01, z), path.xyz(s-h, d, z), *([path.xyz(s, d, z)] if mid else []), path.xyz(s+h, d, z), path.xyz(s+h, -.01, z)]
    r = [line(*q) for q in rows]
    for lo, hi in zip(r, r[1:]):
        for i in range(len(lo)-1):
            part.face(mat, lo[i], lo[i+1], hi[i+1], hi[i])
    if caps:
        part.face(mat, *r[0][::-1])
        part.face(mat, *r[-1])


def panel(part, near, mat, shade, path, s0, s1, z0, z1, d, k, sides=(True, True)):
    """Pier face with a sunk panel and a raised field in it."""
    b, deep, P = .075, d-.028, path.xyz
    x0, x1, y0, y1 = s0+b, s1-b, z0+b, z1-b*1.5
    for u0, u1, v0, v1 in ((s0, x0, z0, z1), (x1, s1, z0, z1), (x0, x1, z0, y0), (x0, x1, y1, z1)):
        k.quad(part, mat, path, u0, u1, v0, v1, d)
    k.quad(part, mat, path, x0, x1, y0, y1, deep)
    for f in ([P(x0, d, y0), P(x0, deep, y0), P(x0, deep, y1), P(x0, d, y1)], [P(x1, deep, y0), P(x1, d, y0), P(x1, d, y1), P(x1, deep, y1)],
              [P(x0, d, y0), P(x1, d, y0), P(x1, deep, y0), P(x0, deep, y0)], [P(x0, deep, y1), P(x1, deep, y1), P(x1, d, y1), P(x0, d, y1)]):
        near.face(shade, *f)
    if sides[0]:
        part.face(mat, P(s0, -.01, z0), P(s0, d, z0), P(s0, d, z1), P(s0, -.01, z1))
    if sides[1]:
        part.face(mat, P(s1, d, z0), P(s1, -.01, z0), P(s1, -.01, z1), P(s1, d, z1))
    c, w = (s0+s1)/2, max(.04, (x1-x0)/2-.04)
    box = lambda g, h, o: [P(c-g, o, y0+h), P(c+g, o, y0+h), P(c+g, o, y1-h), P(c-g, o, y1-h)]
    lo, hi = box(w, .04, deep+.004), box(w*.45, .09, deep+.034)
    near.face(mat, *hi)
    for i in range(4):
        near.face(shade if i % 2 else mat, lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i])


def strip(part, mat, path, s0, s1, d0, d1, z, k):
    """Flat ribbon seen from above."""
    c = k.cuts(path, s0, s1)
    for a, b in zip(c, c[1:]):
        part.face(mat, path.xyz(a, d1, z), path.xyz(b, d1, z), path.xyz(b, d0, z), path.xyz(a, d0, z))



# Close tones for single stones, and runs of water on white paint.
STONES = ("Snow 4",)*4+("Whitewash 02",)*3+("Whitewash 03",)
RUNS = "Whitewash 04", "Whitewash 05", "Whitewash 05", "Whitewash 06", "Old marble 05"


# The curved wall.
def wall(k, p, way):
    S, w, path, bows, t = SIZE, k.weather, way.path, way.bows, SIZE["thick"]
    tone, P, rng = w.WHITE.tone, path.xyz, random.Random(23)
    holes = [[(o.rim[0][0], 0.), *o.rim, (o.rim[-1][0], 0.)] for o in bows]
    paint = skin.even(.03, .015, 3)
    skin.plain(p, "wall", path, way.low, S["lid"]+.13, paint, (12., 2.4), openings=holes, seed=5)
    # Water gathers beside the corbels and leaks through the joint at deck level.
    runs = p.near("runs of water")
    for s in (way.lamps[0][0], *way.corners, *way.piers):
        for x in (-.31, -.25, .22, .29):
            skin.drip(runs, rng.choice(RUNS), path, s+x+rng.uniform(-.02, .02), S["lid"], rng.uniform(.012, .03), rng.uniform(.4, .9), .017, tip=.4)
    skin.drips(runs, RUNS[:3], path, S["seam"], 120, rng, .017, .3, path.length-.4, (.12, .6), (.005, .02), tip=.4)
    far = p.far("arches")
    for s, turned in ((0, False), (path.length, True)):
        f = [P(s, -t, S["foot"]), P(s, 0, S["foot"]), P(s, 0, S["lid"]), P(s, -t, S["lid"])]
        far.face(tone(.1), *(f[::-1] if turned else f))
    for o in bows:
        for (a, h), (b, h1) in zip(o.rim[:2]+o.rim[4:6], o.rim[1:3]+o.rim[5:]):
            far.face(DUSK[1], P(a, 0, h), P(a, -t, h), P(b, -t, h1), P(b, 0, h1))
        for (s, h), side in ((o.rim[0], 1), (o.rim[-1], -1)) if o.end or o in (bows[1], bows[-2]) else ():
            q = [P(s, 0, way.low(s)), P(s, -t, way.low(s)), P(s, -t, h), P(s, 0, h)]
            far.face(DUSK[0], *q[::side])
        ring(p, w, path, o, lambda s, h: rng.choice(STONES))
        # Side of the wall towards the gallery.
        for (s, h), (s1, h1) in zip(o.rim, o.rim[1:]):
            p.near("inner face").face(DUSK[3], P(s1, -t, h1), P(s, -t, h), P(s, -t, S["ceiling"]), P(s1, -t, S["ceiling"]))
    for o, q in zip(bows[1:-2], bows[2:-1]):
        a, b = way.across(q.rim[0][0]), way.across(o.rim[-1][0])
        k.quad(p.near("inner face"), DUSK[3], way.deck, a, b, S["abacus"], S["ceiling"])
    gaps = [k.Opening(o.s, 2*o.r, S["foot"], o.z, o.r) for o in bows]
    lines, room = p.near("block joints"), .22
    k.joints(lines, "Joint", path, bows[0].z+.08, S["seam"]-.43, .42, 1.4, gaps, .021, .012, clear=room)
    courses(k, lines, path, [S["seam"]-.43, *(S["seam"]+.28*i for i in range(4))], .021, rng)
    # The joint at deck level stands open, dark and full of roots.
    s = .5
    while s < path.length-.8:
        a, b = s, min(path.length-.3, s+rng.uniform(.5, 2.4))
        k.quad(p.near("open joint"), tone(rng.uniform(.35, .9)), path, a, b, S["seam"]-rng.uniform(.004, .018), S["seam"]+.009, .025)
        s = b+rng.uniform(.2, 1.6)
    weeds = p.near("weeds")
    for i, s in enumerate((bows[2].s-.7, bows[5].s+.4, bows[6].s-.3, bows[6].s+.2, bows[8].s+.8, bows[9].s-.2)):
        k.flora.tuft(weeds, path.xy(s, .05), S["seam"]-.02, rng.uniform(.12, .24), 40+i, 6, "Vine leaf" if i % 2 else "Grass")


def courses(k, part, path, levels, d, rng):
    """Joints of long blocks between the given levels, drawn in all but the first and the last level. Some stones have a tone of their own."""
    for i, (z, z1) in enumerate(zip(levels, levels[1:])):
        s = .6+.5*(i % 2)
        while s < path.length-.3:
            k.quad(part, "Joint", path, s-.006, s+.006, z, z1, d)
            wide = rng.uniform(.9, 1.35)
            if rng.random() < .32 and s+wide < path.length-.02:
                k.quad(part, rng.choice(STONES), path, s+.01, s+wide-.01, z+.01, z1-.01, d-.009)
            s += wide
        if i:
            k.quad(part, "Joint", path, 0, path.length, z-.006, z+.006, d)


def ring(p, w, path, o, paint):
    """Stones round an arch: toned voussoirs, a thin hood, the underside and the joints."""
    S, t = SIZE, SIZE["thick"]
    wide = S["endRing"] if o.end else S["ring"]
    m, n, d = 9 if o.end else 8, 12, S["proud"]
    a = [-pi/2+pi*i/n for i in range(n+1)]
    P = lambda x, r, u: path.xyz(o.at(x, r)[0], u, o.at(x, r)[1])
    inner, outer = o.r+wide-.07, o.r+wide
    stones, hood, joints = p.mid("arch stones"), p.mid("arch hoods"), p.near("arch joints")
    tones = [paint(*o.at(-pi/2+pi*(i+.5)/m, o.r+wide/2)) for i in range(m)]
    for x, y in zip(a, a[1:]):
        c = tones[min(m-1, int(((x+y)/2+pi/2)/pi*m))]
        stones.face(c, P(x, o.r, d), P(y, o.r, d), P(y, inner, d), P(x, inner, d))
        # The underside darkens from the front edge inwards.
        for u, v, mat in ((d, -.16, w.WHITE.tone(.24)), (-.16, -t, DUSK[2])):
            stones.face(mat, P(x, o.r, u), P(x, o.r, v), P(y, o.r, v), P(y, o.r, u))
        hood.face(c, P(x, inner, d+.024), P(y, inner, d+.024), P(y, outer, d+.024), P(x, outer, d+.024))
        hood.face(c, P(x, outer, d+.024), P(y, outer, d+.024), P(y, outer, -.01), P(x, outer, -.01))
    for i in range(1, m):
        b = -pi/2+pi*i/m
        joints.face("Joint", *[path.xyz(s, d+.005, h) for s, h in [o.at(b+x*.006/r, r) for x, r in ((-1, o.r), (1, o.r), (1, inner), (-1, inner))]])
        q = [o.at(b+x*.007/o.r, o.r-.005) for x in (-1, 1)]
        joints.face("Joint", path.xyz(q[0][0], d, q[0][1]), path.xyz(q[0][0], -t, q[0][1]), path.xyz(q[1][0], -t, q[1][1]), path.xyz(q[1][0], d, q[1][1]))


def ends(k, p, way, z):
    """Courses, plinth, frieze and impost of the four piers beside the larger arches."""
    S, w, path, t = SIZE, k.weather, way.path, SIZE["thick"]
    b, L, h = way.bows, way.path.length, way.bows[0].z
    spans = [(0, b[0].rim[0][0]), (b[0].rim[-1][0], b[1].rim[0][0]), (b[-2].rim[-1][0], b[-1].rim[0][0]), (b[-1].rim[-1][0], L)]
    trim, lines, tone = p.mid("pier mouldings"), p.near("pier joints"), w.WHITE.tone
    white = w.toner(*skin.even(.05, .03, 9), grit=0)
    for i, (s0, s1) in enumerate(spans):
        x0, x1 = s0-(.045 if i else 0), s1+(.045 if i < 3 else 0)
        sweep(trim, white, path, x0, x1, [(.05, S["foot"]), (.05, z.floor+.15), (.02, z.floor+.2), (-t-.02, z.floor+.2), (-t-.05, z.floor+.15), (-t-.05, S["foot"])], k)
        sweep(trim, white, path, x0-.01 if i else 0, x1+.01 if i < 3 else s1,
              [(.016, h-.12), (.04, h-.1), (.045, h-.07), (.08, h-.055), (.08, h+.012), (-t-.08, h+.012), (-t-.08, h-.055), (-t-.02, h-.12)], k)
        sweep(p.near("pier astragals"), tone(.1), path, x0+.02 if i else 0, x1-.02 if i < 3 else s1, [(.014, h-.42), (.034, h-.41), (.034, h-.385), (.014, h-.375)], k, False)
        skin.hem(p.near("dirt at the foot"), RUNS[:4], path, z.floor+.2, .34, .012, s0+.02, s1-.02, 60+i)
        for j in range(1, 7):
            y = z.floor+.2+(h-.42-z.floor-.2)*j/7
            k.quad(lines, tone(.66), path, s0, s1, y-.006, y+.006, .021)
            for s, side in ((s0, -1), (s1, 1)):
                if 0 < s < L:
                    q = [path.xyz(s+side*.006, u, y+v) for u, v in ((.02, -.006), (-t, -.006), (-t, .006), (.02, .006))]
                    lines.face(tone(.66), *(q if side > 0 else q[::-1]))


def columns(k, p, way, z):
    r, t, top, w = SIZE["shaft"], SIZE["thick"], SIZE["abacus"], k.weather
    tone = w.WHITE.tone
    for s in way.piers:
        c, u, foot = way.path.xy(s, -t/2), way.path.normal(s), z.floor+.12
        angle = degrees(atan2(u[1], u[0]))
        k.lathe(p.far("cores"), tone(.08), c, z.floor, [(.15, 0), (.15, top-z.floor)], 4, cap=False)
        skin.contact(p.near("dirt"), DUSK[7:], k.Line(c, (c[0]+u[0], c[1]+u[1])), 0, 0, (.25, .25), z.floor+.026)
        k.box(p.mid("plinths and abacus"), tone(.2), c, angle, (.5, .5), SIZE["foot"], foot)
        k.box(p.mid("plinths and abacus"), tone(.06), c, angle, (t+.05, .6), top-.09, top)
        k.lathe(p.mid("shafts"), tone(.08), c, foot, [(.225, 0), (.225, .08), (.185, .12), (.163, 2.45), (.265, 2.86)], 7, cap=False)
        for turn, m in (([(r+.055, 0), (r+.055, .07), (r, .15)], .16), ([(r, .15), (r*.86, 2.4)], .07),
                          ([(r*.86, 2.4), (r+.02, 2.43), (r*.9, 2.47), (r*1.02, 2.66), (r*1.42, 2.86)], .1)):
            k.lathe(p.near("turned shafts"), tone(m), c, foot, turn, 20, cap=False)
        # Plain leaves in two rows. No copied ornament.
        for row, (lo, hi, w_) in enumerate(((-.46, -.27, .06), (-.35, -.12, .07))):
            for i in range(8-4*row):
                b = radians(angle)+tau*(i+.5)/(8-4*row)
                q = lambda g, side, h: (c[0]+g*cos(b)-side*sin(b), c[1]+g*sin(b)+side*cos(b), top+h)
                root, bend, tip = r*.95+.01*row, r*1.1+.02+.05*row, r*1.3+.055+.06*row
                p.near("capital leaves").face(tone(.05), q(root, -w_, lo), q(root, w_, lo), q(bend, w_*.9, hi), q(bend, -w_*.9, hi))
                p.near("capital leaves").face(tone(.3), q(bend, -w_*.9, hi), q(bend, w_*.9, hi), q(tip, 0, hi-.03))


# The parapet.
def parapet(k, p, way, z):
    S, t, foot, top, w = SIZE, SIZE["thick"], SIZE["lid"], z.coping, k.weather
    path, deck, line, L, h = way.path, way.deck, way.top, way.path.length, SIZE["pier"]
    tone, rng = w.WHITE.tone, random.Random(5)
    strip(p.far("coping"), tone(.08), line, 0, line.length, -t-.02, .02, top-.02, k)
    skin.plain(p, "deck face", deck, z.deck, top-.02, skin.even(.05, .015, 31), (12., 3.), seed=11)
    courses(k, p.near("deck joints"), deck, [z.deck, foot-.57, foot-.285, foot], .02, rng)
    skin.drips(p.near("deck stains"), RUNS, deck, foot, 90, random.Random(33), .015, .2, deck.length-.5, (.12, .7), (.005, .02), low=z.deck+.13, tip=.4)
    skin.hem(p.near("deck stains"), RUNS[:4], deck, z.deck+S["step"]+.01, .16, .0245, S["clear"]+.6, deck.length-.5, 34, (.6, .08))
    white = w.toner(*skin.even(.05, .03, 37), grit=0)
    sweep(p.mid("coping"), white, line, 0, line.length, [(-.02, foot-.02), (.07, foot+.05), (.07, top), (-t-.045, top), (-t-.045, foot)], k)
    # Worn top of the coping, seen from the deck.
    big, small = w.mottle(41, 1.4, 1.4, 2), w.mottle(43, .35, .35, 1)
    run = [line.xy(s, .065) for s in line.k]+[deck.xy(s, .04) for s in deck.k]
    w.ground(p.near("coping top"), run, top, w.WHITE, w.coats((w.WHITE, lambda x, y: .1+.05*big(x, y)+.03*small(x, y))), cell=.8, lift=.006, seed=13)
    s = 1.
    while s < L-.5:
        p.near("coping joints").face(tone(.7), line.xyz(s-.006, .072, top+.011), line.xyz(s+.006, .072, top+.011), line.xyz(s+.006, -t-.047, top+.011), line.xyz(s-.006, -t-.047, top+.011))
        k.quad(p.near("coping joints"), tone(.55), line, s-.006, s+.006, foot+.05, top, .075)
        s += rng.uniform(.95, 1.3)
    # Each lamp stands on a pier: its station, the pieces towards the court and the deck, and the reach of its cap.
    c0, c1 = way.corners
    piers = [(.27, [(.055, .485)], [(0, .8)], (0, .84))]+[(c0, [(c0-h, c0), (c0, c0+h)], None, (c0-h-.04, way.lamps[1][0]+S["lampRoom"]))]
    piers += [(s, [(s-h, s+h)], None, (s-h-.04, s+h+.04)) for s in way.piers]
    piers += [(c1, [(c1-h, c1), (c1, c1+h)], None, (way.lamps[-2][0]-S["lampRoom"], c1+h+.04)), (L-.27, [(L-.485, L-.055)], None, (L-.54, L))]
    for (s, court, terrace, (a, b)), (_, off) in zip(piers, way.lamps):
        back = max(t+S["cap"][1], S["lampRoom"]-off if s < 1 else 0)
        for x0, x1 in court:
            panel(p.mid("court pilasters"), p.near("pier fields"), white(s, foot), tone(.26), path, x0, x1, foot-.8, foot, .07, k, (x0 != s, x1 != s))
        out = back-t-.08
        for x0, x1 in terrace or court:
            u, v = way.across(x1), way.across(x0)
            panel(p.mid("deck piers"), p.near("pier fields"), white(s+9, foot), tone(.26), deck, u, v, z.deck+.1, foot, out, k, (x1 != s, x0 != s))
            taper(p.near("pier feet"), white(s, z.deck), deck, (u+v)/2, [((v-u)/2+.045, out+.055, z.deck), ((v-u)/2+.03, out+.035, z.deck+S["step"]+.08)])
        y = foot-.8
        taper(p.mid("corbels"), white(s+4, y), path, s, [(.04, .03, y-.46), (h+.02, .145, y-.12), (h+.045, .17, y-.075), (h+.045, .17, y)], len(court) > 1)
        lip = [(.07, foot-.01), (S["cap"][0], foot+.06), (S["cap"][0], top+.01), (-back, top+.01), (-back, foot+.06), (-t-.07, foot-.01)]
        sweep(p.mid("lamp blocks"), white, path, a, b, lip, k)
        # The inner lip was cut away over the seats, so it survives beside the piers only.
        for side, x in ((-1, a), (1, b)):
            u = sorted((x, x+side*rng.uniform(.35, .7)))
            if u[0] > 0 and u[1] < L-.6:
                sweep(p.near("coping lips"), white, deck, way.across(u[1]), way.across(u[0]), [(.02, foot+.005), (.1, foot+.07), (.1, top+.004), (.02, top+.004)], k)
        # Hatch for the lamp cable.
        x = way.across(s)
        if s > 1:
            k.quad(p.near("cable hatches"), rng.choice(("Joint", "Iron", "Seawall light")), deck, x-.07, x+.05, foot-.15, foot-.03, out+.006)


def head(k, p, e, way, z):
    """Pier of the last lamp. It closes the angle between the arcade and the side wall of the stair."""
    S, w, top = SIZE, k.weather, z.coping
    corner, out, up = tuple(e.plan["stair"]["top"][0]), k.Line(*map(tuple, e.plan["stair"]["top"])).u, e.plan["stair"]["down"]
    at = lambda a, b: (corner[0]-up[0]*a+out[0]*b, corner[1]-up[1]*a+out[1]*b)
    tone, around = w.WHITE.tone, lambda g: [at(-g, -.02), at(-g, 1.+g), at(.88+g, 1.+g), at(.88+g, -.02)]
    shaft = k.Chain(around(0))
    skin.plain(p, "stair pier", shaft, z.deck-.5, S["lid"]+.02, skin.even(.05, .015, 47), (12., 3.), seed=48)
    courses(k, p.near("deck joints"), shaft, [z.deck, S["lid"]-.57, S["lid"]-.285, S["lid"]], .02, random.Random(49))
    p.far("stair pier").face(tone(.08), *[(*q, top-.02) for q in around(.03)])
    for part, g, z0, z1, m in ((p.mid("lamp blocks"), .05, S["lid"]+.02, top+.01, .1), (p.mid("stair pier foot"), .04, z.deck-.1, z.deck+S["step"]+.08, .2)):
        r = around(g)
        for a, b in zip(r, r[1:]+r[:1]):
            part.face(tone(m), (*a, z0), (*b, z0), (*b, z1), (*a, z1))
        part.face(tone(m), *[(*q, z1) for q in r])


# The gallery.
def lining(k, p, e, z):
    """Deck side of the wall that closes the vaults towards the theatre: white, with the coping of the vault front."""
    (foot, top), path, t, w = e.plan["vaultFront"]["coping"], k.Chain([tuple(q) for q in e.map["vaults"]["en"][:2:-1]]), SIZE["lining"], k.weather
    sweep(p.far("north wall"), w.WHITE.tone(.06), path, .25, path.length, [(t, z.deck-.05), (t, foot)], k, False)
    sweep(p.far("north wall"), w.WHITE.tone(.04), path, .25, path.length, [(t, foot), (t+.05, foot), (t+.05, top+.012), (-.045, top+.012)], k, False)
    stains = p.near("north wall stains")
    skin.drips(stains, RUNS, path, foot, 26, random.Random(71), t+.012, .5, path.length, (.12, .7), (.005, .02), tip=.4)
    skin.hem(stains, RUNS[1:4], path, z.deck+.035, .16, t+.012, .5, path.length, 72, (.6, .08))


def gallery(k, p, way, e, z):
    S, w, a, roof, t = SIZE, k.weather, e.plan["arcade"], SIZE["ceiling"], SIZE["thick"]
    r = a["backRadius"]
    # The rear wall runs into the back of each outer pier.
    half = a["ends"]["archWidth"]/2+.07
    first, last = way.east.xy(way.east.length/2-half, -t), way.west.xy(way.west.length/2+half, -t)
    b0, b1 = way.polar(first)[0]-3, way.polar(last)[0]+3
    n = 13
    rear = k.Chain([first, *[way.point(b0+(b1-b0)*i/n, r) for i in range(n+1)], last])
    spots = [way.station(b, rear) for b in S["tablets"]]
    skin.plain(p, "rear wall", rear, z.floor-.1, roof+.02, skin.flat(k, DUSK[4]), (20., 5.), seed=15)

    # Floor and ceiling.
    edge = [way.east.b, *[way.point(b, min(way.radius(b)-.07, way.r)) for b in (way.knots[0][0]+(way.knots[-1][0]-way.knots[0][0])*i/18 for i in range(1, 18))], way.path.xy(way.corners[1])]
    behind = [rear.xy(s, -.1) for s in rear.k[::-1]]
    cloud, slow = w.mottle(61, 1.3, 1.3, 2), w.mottle(62, 4., 4., 2)
    dusk = lambda x, y: [v*f for v, f in zip(w.DECK(.46+.05*cloud(x, y)+.05*slow(x, y)), (.96, .99, 1.09))]
    w.floors(p, "floor", [way.east.a, *edge, way.west.b, *behind], z.floor, skin.pool(k, *skin.GREYS), dusk, cells=(20., 7., .75), seed=17, adapt=0)
    head = [way.path.xy(s, -t/2) for s in (0, way.corners[0], *way.piers, way.corners[1], way.path.length)]
    for i, (a, b) in enumerate(zip(head, head[1:])):
        q = [rear.xy(rear.length*x/(len(head)-1), -.45) for x in (i, i+1)]
        p.far("ceiling").face(DUSK[2], (*a, roof), (*q[0], roof), (*q[1], roof), (*b, roof))
    curb = k.Chain(edge)
    sweep(p.mid("floor edge"), w.toner(*w.whitewash(63, z.brick-.6, z.floor+.6, .5)), curb, 0, curb.length, [(.035, z.brick-.02), (.035, z.floor+.02), (-.14, z.floor+.02)], k, False)
    # One beam over each tablet and one between, as in photo 28542166.
    beams, joints, pitch = p.mid("beams"), p.near("floor joints"), (S["tablets"][1]-S["tablets"][-1])/(len(S["tablets"])-2)/2
    bearings = [S["tablets"][1]+pitch*i for i in range(2, 0, -1)]+[S["tablets"][1]-pitch*i for i in range(2*len(S["tablets"])-2)]
    for i, b in enumerate(bearings):
        near, wide = way.radius(b), reach(way.c, (cos(radians(b)), sin(radians(b))), rear, 0)[0]
        l = k.Line(way.point(b, wide+.05), way.point(b, near+t-.05))
        strip(beams, DUSK[1], l, 0, l.length, .13, -.13, S["beam"], k)
        for side in (-1, 1):
            q = [l.xyz(x, side*.13, h) for x, h in ((0, S["beam"]), (l.length, S["beam"]), (l.length, roof), (0, roof))]
            beams.face("Step paint", *q[::side])
        if i % 3:
            # Damp at the beam end, dark in every photo of the ceiling.
            stain = [l.xyz(x, .136, h) for x, h in ((.06, roof), (.06, S["beam"]+.02), (.16, S["beam"]+.03), (.24, S["beam"]+.12), (.3, S["beam"]+.14), (.4, S["beam"]+.26), (.36, roof))]
            p.near("beam damp").face("Soot", *stain)
            skin.blot(p.near("beam damp"), DUSK[6], rear, way.station(b, rear)+.2, roof-.16, .24, .34, random.Random(i), .022)
        strip(joints, "Deck concrete 09", k.Line(way.point(b, near+.1), way.point(b, wide)), 0, wide-near-.1, -.006, .006, z.floor+.016, k)
    sweep(p.mid("skirting"), DUSK[5], rear, 0, rear.length, [(.04, z.floor), (.04, z.floor+.27), (.0, z.floor+.31)], k, False)
    mould, specks = random.Random(58), p.near("mould")
    for _ in range(190):
        s, h, g = mould.uniform(.3, rear.length-.3), roof-abs(mould.gauss(0, 1.3))-.05, .008+.03*mould.random()**3
        if h > z.floor+.5 and all(abs(s-c) > 1.4 or h > 4.5 for c in spots):
            specks.face("Soot", *(rear.xyz(s+x*g, .026, h+y*g) for x, y in ((-1, -.4), (.3, -1), (1, .2), (-.1, .9))))
    for i, s in enumerate(spots):
        tablet(k, p, k.Line(rear.xy(s-1.34), rear.xy(s+1.34)), z.floor, i)
    # A small tablet hangs behind the first arch, in photo 28205483.
    s = way.station(S["plaque"], rear)
    k.slab(p.mid("plaque"), STONE[0], rear, s-.25, s+.25, 3.5, 4.36, -.02, .05, back=False)
    for i in range(9):
        k.quad(p.near("tablet rows"), STONE[4], rear, s-.2, s+.2-.07*(i % 4 == 3), 3.58+.08*i, 3.615+.08*i, .055)
    k.slab(p.mid("plaque"), "Mortar", rear, s-.33, s+.33, 4.36, 4.44, -.02, .1, back=False)
    scored(k, p.near("scored render"), rear, spots, z.floor+.33, roof)


def tablet(k, p, l, floor, i):
    """Marble slab with a segmental top in a projecting frame. Plain face."""
    (wide, foot, top), c, P = SIZE["tablet"], l.length/2, l.xyz
    rng, near, split = random.Random(20+i), p.near("tablet rows"), 1.55+.23*(i % 4)
    # Tan stone, a shade greyer below a bed that differs from slab to slab.
    skin.plain(p, "tablets", l, foot, top+.06, skin.flat(k, STONE[0]), (6., 6.), s0=c-wide, s1=c+wide, d=.12, seed=20+i)
    k.quad(p.mid("tablet rows"), STONE[1], l, c-wide, c+wide, foot, split, .129)
    # Words without letters: a worn strip for each, crossed by a few cuts of the chisel. Some rows are pale, some beds mended.
    beds = [(split-.09, split+.1), (split+.95, split+1.06)][:1+i % 2]
    for h0, h1 in beds:
        k.quad(near, STONE[2], l, c-wide+.03, c+wide-.05, h0, h1, .139)
    skin.hem(near, STONE[2:4], l, foot, .16, .139, c-wide, c+wide, 80+i, (.4, .075))
    rows, tall = 17, .07
    for j in range(rows):
        h, s = foot+.12+(top-foot-.24)*j/(rows-1), c-wide+.08+(.12 if rng.random() < .16 else 0)
        end = c+wide-.08-(rng.uniform(.2, 1.2) if rng.random() < .16 else 0)
        pale = any(a-.05 < h < b for a, b in beds) or rng.random() < .12
        k.quad(p.mid("tablet rows"), STONE[1 if h > split else 3], l, s, end, h, h+tall, .133)
        while s < end-.05:
            word = min(end, s+rng.uniform(.14, .46))
            k.quad(near, STONE[1 if pale else 3 if h > split else 4], l, s, word, h+.008, h+tall-.012, .143)
            s += rng.uniform(.01, .06)
            while s < word-.02:
                # One cut, as thin as the chisel left it: upright or slanted, of any height.
                lean, g, h1 = rng.choice((0., 0., .014, -.014)), rng.uniform(.0035, .005), h+tall*rng.uniform(.75, 1.1)
                near.face(STONE[3 if pale else 5], l.xyz(s-g, .147, h), l.xyz(s+g, .147, h), l.xyz(s+g+lean, .147, h1), l.xyz(s-g+lean, .147, h1))
                s += rng.uniform(.05, .2)
            s = word+.035
    frame, buff = p.mid("tablet frames"), DUSK[1]
    k.slab(frame, DUSK[1], l, c-wide-.27, c+wide+.27, floor, foot-.05, -.1, .2, back=False, bottom=False)
    k.slab(frame, DUSK[0], l, c-wide-.3, c+wide+.3, foot-.05, foot+.02, -.1, .25, back=False)
    for side in (-1, 1):
        x = c+side*(wide+.13)
        taper(frame, DUSK[0], l, x, [(.13, .2, foot), (.13, .2, top-.3), (.17, .29, top-.05), (.17, .3, top+.05)], caps=False)
        taper(p.near("tablet capitals"), DUSK[2], l, x, [(.135, .205, top-.42), (.155, .235, top-.36)])
    # Segmental hood: marble moulding under a white lid, and the marble field below it.
    half, rise, base = wide+.3, .52, top+.05
    r = (half**2+rise**2)/(2*rise)
    a, n = atan2(half, r-rise), 7
    q = lambda b, g, d: P(c+g*sin(b), d, base+rise-r+g*cos(b))
    b = [-a+2*a*j/n for j in range(n+1)]
    for x, y in zip(b, b[1:]):
        for m, g0, d0, g1, d1 in ((STONE[6], r-.2, .13, r-.11, .27), (STONE[0], r-.11, .27, r-.035, .3), (DUSK[0], r-.035, .3, r+.01, .3)):
            frame.face(m, q(x, g0, d0), q(y, g0, d0), q(y, g1, d1), q(x, g1, d1))
        # Shadow line under the arched top.
        near.face(STONE[4], q(x, r-.245, .131), q(y, r-.245, .131), q(y, r-.2, .131), q(x, r-.2, .131))
    frame.face(STONE[0], P(c-wide, .125, top+.03), P(c+wide, .125, top+.03), *[q(y, r-.19, .125) for y in b[::-1]])
    k.slab(frame, buff, l, c-wide, c+wide, top-.03, top+.03, .1, .18, back=False)
    # Plain oval boss where the real slab has a small ornament.
    for g, m, d in ((1, STONE[4], .14), (.8, STONE[1], .15)):
        near.face(m, *[P(c+.14*g*cos(tau*j/10), d, top+.25+.16*g*sin(tau*j/10)) for j in range(10)])


def split(shape, x):
    """The two parts of a convex outline left and right of x, so that no face bends round a corner of the wall."""
    if x is None:
        return [shape]
    out = [], []
    for a, b in zip(shape, shape[1:]+shape[:1]):
        out[a[0] > x].append(a)
        if (a[0]-x)*(b[0]-x) < 0:
            m = x, a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
            for part in out:
                part.append(m)
    return out


def scored(k, part, rear, slabs, z0, z1):
    """Render scored like rough stones: flat pieces with uneven corners and a hair of a darker bed between two, left out behind the tablets."""
    w, rng = k.weather, random.Random(11)
    n, m = round(rear.length/.4), round((z1-z0)/.4)
    L, H = rear.length-.02, z1-z0
    ring = [(.01+L*i/n, z0) for i in range(n)]+[(.01+L, z0+H*i/m) for i in range(m)]+[(.01+L*i/n, z1) for i in range(n, 0, -1)]+[(.01, z0+H*i/m) for i in range(m, 0, -1)]
    points, tris, rim = w.mesh([ring], .44, 7)
    round_ = {}
    for t in tris:
        for i in t:
            round_.setdefault(i, []).append(w.middle([points[j] for j in t]))
    # The bed stays inside the field of the stones, so it shows in the gaps alone.
    ends = [-1.2, *sorted(slabs), rear.length+1.2]
    for a, b in zip(ends, ends[1:]):
        if b-a > 3.2:
            k.quad(part, "Deck concrete 04", rear, a+1.48, b-1.48, z0+.27, z1-.27, .009)
    for c in slabs:
        k.quad(part, "Deck concrete 04", rear, max(.28, c-1.48), min(rear.length-.28, c+1.48), 4.6, z1-.27, .009)
    for i, corners in round_.items():
        s, h = points[i]
        if i < rim or any(abs(s-c) < 1.42 for c in slabs) and h < 4.35:
            continue
        corners.sort(key=lambda q: atan2(q[1]-h, q[0]-s))
        shape = [(x+(s-x)/dist((s, h), (x, y))*.005, y+(h-y)/dist((s, h), (x, y))*.005) for x, y in corners]
        for piece in split(shape, next((b for b in rear.k if min(shape)[0] < b < max(shape)[0]), None)):
            part.face(DUSK[4], *(rear.xyz(x, .0135, y) for x, y in piece))
        # Scratches of the trowel inside the stone.
        for _ in range(rng.choice((0, 0, 1))):
            a, r, x, y = rng.uniform(0, pi), rng.uniform(.03, .07), s+rng.uniform(-.1, .1), h+rng.uniform(-.1, .1)
            part.face(rng.choice(("Deck concrete 04", "Cane 1")), *(rear.xyz(x+u*r*cos(a)-v*sin(a), .018, y+u*r*sin(a)+v*cos(a)) for u, v in ((-1, 0), (.2, -.006), (1, .004))))


# The deck.
def smooth(points, step):
    """Curve through the points, sampled about every `step` metres. The first and last leg only guide it."""
    out = []
    for a, b, c, d in zip(points, points[1:], points[2:], points[3:]):
        n = max(1, ceil(dist(b, c)/step))
        for i in range(n):
            t = i/n
            out.append(tuple(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(3*q-p-3*r+s)*t**3) for p, q, r, s in zip(a, b, c, d)))
    return out+[tuple(points[-2])]


def promenade(k, p, e, way, z):
    """Raised concrete terrace with brick bands round the arcade, herringbone brick over the rest."""
    S, w, m, sea, plan = SIZE, k.weather, e.map, e.plan["seawall"], e.plan
    high, flat = z.deck+S["step"], z.deck
    top, up = [tuple(q) for q in plan["stair"]["top"]], plan["stair"]["down"]
    stair = k.Line(*top)
    at = lambda a, b: (top[0][0]-up[0]*a+stair.u[0]*b, top[0][1]-up[1]*a+stair.u[1]*b)
    # The kerb leaves the parapet well short of the top step and runs beside it, then bends away.
    head = reach(at(S["clear"], 3), (-stair.u[0], -stair.u[1]), way.path, -S["thick"]/2)[1]
    ne, corner, *side, west = [tuple(q) for q in plan["arcade"]["terrace"]["kerb"]]
    bend = [at(*q) for q in WEST[1:]]+[west]+[way.point(*q) for q in SOUTH]+side[::-1]
    curve = smooth([at(S["clear"], 0), at(*WEST[0]), *bend, corner], 2.2)
    front = k.Line(tuple(plan["vaultFront"]["north"]), tuple(plan["vaultFront"]["south"]))
    go = lambda q, d: (q[0]-front.n[0]*d, q[1]-front.n[1]*d)
    kerb = k.Chain([way.path.xy(head, -S["thick"]/2), *curve, corner, ne, go(front.b, .3)])
    ground = [way.path.xy(s, -.32) for s in (.75, way.corners[0], *way.piers, way.corners[1]) if s < head]
    terrace = ground+[kerb.xy(s, -.03) for s in kerb.k[:-1]]
    slabs(k, p, way, terrace, kerb, high)
    # Brick field out to the sea parapet, the stair and the seam.
    wall = k.Chain([tuple(q) for q in m["wall"]["outer"]]+[tuple(plan["seams"]["deckNorth"][1])])
    rim = -(sea["batter"]*(sea["copingSouth"]-.12)+sea["thickness"]-.1)
    down = lambda s: (lambda q: up[0]*(q[0]-top[0][0])+up[1]*(q[1]-top[0][1]))(wall.xy(s, rim))
    start = wall.k[1]*down(0)/(down(0)-down(wall.k[1]))
    vaults = [tuple(q) for q in m["vaults"]["en"]]
    # The single bricks leave out what the parapet and the edge courses cover.
    field, laid = [[go(front.a, d), go(front.b, d), *[kerb.xy(s) for s in kerb.k[-2::-1]], at(0, .5), wall.xy(start, rim), *[wall.xy(s, rim-e*(s < wall.k[8])) for s in wall.k[1:]], vaults[3], vaults[4]]
                   for d, e in ((.3, 0), (.84, .3))]
    colour = fired(k, wall, rim, front)
    band = nearest(k, pavers(k, p, laid, flat, degrees(atan2(front.u[1], front.u[0]))+45, colour).mean())
    w.ground(p.far("bricks"), field, flat, *skin.flat(k, band), cell=20., adapt=0, grit=0)
    dress(k, p, way, kerb, wall, rim, start, front, terrace, high, flat, way.across(head), colour, band)


def nearest(k, colour):
    """Finish of masonry closest to a linear colour."""
    return k.weather.painter(skin.pool(k, *(n for n, (group, _) in k.PAINT.items() if group == "Concrete")))(colour)[0]


def fired(k, wall, rim, front):
    """Colour of the deck brick at a point: one dusty red, a little darker in damp clouds and along both parapets."""
    w = k.weather
    slow, damp, edge = w.mottle(2, 8., 5., 2), w.mottle(4, 1.4, 1.4, 2), k.Chain([wall.xy(s, rim) for s in wall.k])
    near = lambda q: w.clip(1-min(beside(q, edge), beside(q, front)-.3)/1.1)
    dust = w.linear(k.PAINT["Terrace"][1])
    return lambda x, y: w.mix(w.BRICK(.4+.035*slow(x, y)+.03*damp(x, y)+.11*near((x, y))*(.7+.5*damp(x, y))), dust, .1)


def pavers(k, p, field, z, angle, colour):
    """Single bricks in a herringbone bond on a dark bed. Some joints have lost their sand. Returns the Sheet of the bricks."""
    w, rng, out, (long, wide), j = k.weather, random.Random(2), k.weather.Sheet(), SIZE["laid"], .0045
    part, gaps, region, pick, group = p.near("bricks"), p.near("open joints"), w.Region([w.plan(field)]), w.painter(w.BRICK), w.mottle(14, 2.6, 2.6, 2)
    c, s = cos(radians(angle)), sin(radians(angle))
    at, turned = lambda x, y: (c*x-s*y, s*x+c*y), [(c*x+s*y, c*y-s*x) for x, y in field]
    w.ground(part, field, z+.013, *skin.flat(k, "Sand joint 04"), cell=9., adapt=0, grit=0)
    for x, y, a, b in w.bond("herringbone", long, wide, [f(q[i] for q in turned) for i in (0, 1) for f in (min, max)]):
        m = at(x+a/2, y+b/2)
        for r in region.cut([at(*q) for q in ((x+j, y+j), (x+a-j, y+j), (x+a-j, y+b-j), (x+j, y+b-j))]):
            f = 1+.07*rng.gauss(0, 1)
            name, rgb = pick([v*f for v in colour(*m)])
            part.face(name, *((*q, z+.0175) for q in r))
            out.append((r, w.area(r), rgb, name))
        if rng.random() < .05+.09*group(*m):
            # A dark sliver on the line of the bond, here and there past the end of the brick.
            (o, v), u, g = rng.choice(((0, 1), (1, -1))), rng.choice((1., 1.5))*long, rng.uniform(.004, .007)
            ring = [(x+u*o, y-g*v), (x+u*(1-o), y), (x+u*o, y+g*v)] if a > b else [(x+g*v, y+u*o), (x, y+u*(1-o)), (x-g*v, y+u*o)]
            ring = [at(*q) for q in ring]
            if all(w.inside(q, region.rings) for q in ring):
                gaps.face(rng.choice(OPEN), *((*q, z+.022) for q in ring))
    return out


def slabs(k, p, way, terrace, kerb, z):
    """Concrete of the terrace: two or three slabs between two brick bands, each of its own grey, with damp, lichen and open joints."""
    S, w, rng, deck, turn = SIZE, k.weather, random.Random(27), way.deck, 10.6
    bands = [way.polar(way.path.xy(s))[0] for s in (way.corners[0], *way.piers, way.corners[1])]
    halves = [q for a, b in zip(bands, bands[1:]) for q in (a, (a+b)/2)]+bands[-1:]
    ring = [w.plan(terrace)]
    # Each cut runs from the parapet to the kerb. Between some of them a joint crosses the slab.
    cuts = [[way.point(b, r) for r in (way.radius(b)+S["thick"]-.2, turn, reach(way.c, (cos(radians(b)), sin(radians(b))), kerb, -.28)[0])] for b in halves]
    whole = [turn+.3 < dist(q[2], way.c) < 30 and all(w.inside(v, ring) for v in q) for q in cuts]
    across = [i for i in range(1, len(cuts)) if i % 3 == 1 and whole[i-1] and whole[i]]
    lines = [q for q, ok in zip(cuts, whole) if ok]+[[cuts[i-1][1], cuts[i][1]] for i in across]
    age = [rng.uniform(-1, 1) for _ in range(2*len(cuts)+2)]
    pick, thin = w.painter(skin.pool(k, *skin.GREYS)), w.mottle(7, .5, .5, 2)

    def grey(q, f=1.):
        b, r = way.polar(q)
        i = sum(v > b for v in halves)
        c = w.DECK(.4+.045*age[2*i+(i in across and r > turn)])
        return [v*g*f for v, g in zip(c, (.93, 1., 1.12))]
    points, tris, _ = w.mesh(ring, 2.6, 19, lines=lines)
    faces = [[points[i] for i in t] for t in tris]
    area = [w.size(*t) for t in faces]
    mean = [sum(a*c for a, c in zip(area, v))/sum(area) for v in zip(*(grey(w.middle(t)) for t in faces))]
    for t in faces:
        p.far("terrace").face(pick([.95*v for v in mean])[0], *((*q, z) for q in t))
        p.mid("terrace").face(pick(grey(w.middle(t), .96))[0], *((*q, z+.005) for q in t))
    # Damp darkens it in clouds that gather at the parapet and the kerb. Lichen grows there and dry places show paler spots.
    cloud = w.mottle(33, 2.4, 1.9, 2)
    wet = lambda q: cloud(*q)+.35*thin(*q)+1.2*w.clip(1-beside(q, deck)/.5)+.8*w.clip(1-(beside(q, kerb)-.3)/.4)
    points, tris, _ = w.mesh(ring, .4, 21, lines=lines)
    high = [wet(q)-.15 for q in points]
    for t in tris:
        # The part of the triangle where the damp value is above 0.
        shape = []
        for i, j in zip(t, t[1:]+t[:1]):
            if high[i] > 0:
                shape.append(points[i])
            if high[i]*high[j] < 0:
                shape.append(k.mix(points[i], points[j], high[i]/(high[i]-high[j])))
        if len(shape) > 2 and w.area(shape) > 1e-4:
            p.near("damp").face(pick(grey(w.middle([points[i] for i in t]), .92))[0], *((*q, z+.0095) for q in shape))
    box = [f(q[i] for q in terrace) for i in (0, 1) for f in (min, max)]
    for name, count, size, shade, tall in (("lichen", 370, (.025, .085), .82, .0135), ("dry spots", 60, (.03, .1), 1.08, .0095)):
        while count:
            q = rng.uniform(*box[:2]), rng.uniform(*box[2:])
            if w.inside(q, ring) and beside(q, kerb) > .32 and ((wet(q) > -.1) if shade < 1 else (wet(q) < -.35)):
                count -= 1
                skin.stain(p.near(name), pick(grey(q, shade*rng.uniform(.96, 1.04)))[0], q, rng.uniform(*size), z+tall, rng, rng.choice((5, 5, 6)))
    # The joints between the slabs. Those under a band stay hidden.
    joints = p.near("slab joints")
    for i, (q, ok) in enumerate(zip(cuts, whole)):
        if i % 2 and ok:
            seam(joints, k.Line(k.mix(q[0], q[2], .04), q[2]), z+.018, rng)
        if i in across:
            seam(joints, k.Line(cuts[i-1][1], q[1]), z+.018, rng)


def seam(part, line, z, rng):
    """Dark joint of uneven width, here and there closed by dirt."""
    n = max(2, round(line.length/.55))
    wide = [rng.uniform(.004, .009) for _ in range(n+1)]
    for i in range(n):
        if rng.random() < .85:
            a, b = line.length*i/n, line.length*(i+1)/n
            part.face(rng.choice(("Deck concrete 09", "Deck concrete 10", "Soot")), line.xyz(a, wide[i], z), line.xyz(b, wide[i+1], z), line.xyz(b, -wide[i+1], z), line.xyz(a, -wide[i], z))


def cells(path, step):
    """Stations of the bricks along a path, with a joint between two and at every bend."""
    out = []
    for s, s1 in zip(path.k, path.k[1:]):
        n = max(1, round((s1-s)/step))
        out += [(s+(s1-s)*(i+.04)/n, s+(s1-s)*(i+.96)/n) for i in range(n)]
    return out


def beside(q, path):
    """Distance from a point to a path."""
    best = 1e9
    for a, b in zip(path.p, path.p[1:]) if hasattr(path, "p") else ((path.a, path.b),):
        x, y = b[0]-a[0], b[1]-a[1]
        t = max(0, min(1, ((q[0]-a[0])*x+(q[1]-a[1])*y)/(x*x+y*y)))
        best = min(best, dist(q, (a[0]+t*x, a[1]+t*y)))
    return best


def dress(k, p, way, kerb, wall, rim, start, front, terrace, high, flat, head, colour, band):
    """Kerb and bands of single bricks, edge courses, cracks and grass."""
    S, w, rng = SIZE, k.weather, random.Random(17)
    wide, deck = S["kerb"], way.deck
    tone = w.toner(w.BRICK, colour, 18, .08)
    sweep(p.far("kerb"), band, kerb, 0, kerb.length, [(.008, flat-.02), (-.048, high)], k, False)
    bands = p.mid("bands")
    sweep(bands, band, kerb, 0, kerb.length, [(0, flat), (-.02, high+.016), (-wide, high+.016)], k, False)
    bricks = p.near("kerb bricks")
    sweep(bricks, w.JOINT.tone(.6), kerb, 0, kerb.length, [(.004, high-.08), (-.01, high+.02), (-wide, high+.02)], k, False)
    for step, rows in ((S["brick"], [(-.012, high+.027), (-wide-.004, high+.027)]), (2*S["brick"], [(.013, high-.08), (-.012, high+.027)])):
        for a, b in cells(kerb, step):
            bricks.face(tone(*kerb.xy(a)), *(kerb.xyz(s, *rows[i]) for i, s in ((0, a), (0, b), (1, b), (1, a))))
    strip(bands, band, deck, head, deck.length-1.1, 0, .16, high+.016, k)
    # One band runs from each pier to the kerb.
    for s in (way.corners[0], *way.piers, way.corners[1]):
        o, u = way.path.xy(s, -S["thick"]-.05), way.path.normal(s)
        l = k.Line(o, (o[0]-u[0], o[1]-u[1]))
        g, half = reach(o, l.u, kerb, -wide-.005)[0], .15
        strip(bands, band, l, 0, g, -half, half, high+.018, k)
        n = round(g/.14)
        for i in range(n):
            x, x1 = g*i/n+.004, g*(i+1)/n-.004
            p.near("band bricks").face(tone(*l.xy(x)), l.xyz(x, half, high+.0265), l.xyz(x1, half, high+.0265), l.xyz(x1, -half, high+.0265), l.xyz(x, -half, high+.0265))
    # Bricks laid lengthwise at the foot of both parapets, beyond a dark joint.
    for path, a, b, d0, d1 in ((front, .3, front.length-.6, -.62, -.87), (wall, start+.4, wall.k[8], rim-.08, rim-.33)):
        strip(p.mid("edge courses"), band, path, a, b, min(d0, d1), max(d0, d1), flat+.024, k)
        strip(p.near("edge joints"), w.JOINT.tone(.9), path, a, b, d1-.018, d1+.004, flat+.03, k)
        s = a
        while s < b-.5:
            x = min(b, s+.4)
            if not any(s < v < x for v in getattr(path, "k", ())):
                p.near("edge bricks").face(tone(*path.xy(s, d0)), path.xyz(s+.007, d0, flat+.031), path.xyz(x-.007, d0, flat+.031), path.xyz(x-.007, d1+.01, flat+.031), path.xyz(s+.007, d1+.01, flat+.031))
            s = x
    # Cracks with grass in them.
    cracks, hit = p.near("cracks"), w.inside
    for i in range(11):
        b, r = radians(rng.uniform(-170, 25)), rng.uniform(9.4, 12)
        q, a = (way.c[0]+r*cos(b), way.c[1]+r*sin(b)), rng.uniform(0, tau)
        for _ in range(rng.randint(4, 8)):
            a += rng.uniform(-.55, .55)
            q1 = q[0]+cos(a)*rng.uniform(.25, .6), q[1]+sin(a)*rng.uniform(.25, .6)
            if not (hit(q, [terrace]) and hit(q1, [terrace])) or min(beside(x, kerb) for x in (q, q1)) < .4 or min(beside(x, deck) for x in (q, q1)) < .25:
                break
            u, v = -(q1[1]-q[1])/dist(q, q1)*.0035, (q1[0]-q[0])/dist(q, q1)*.0035
            cracks.face(w.DECK.tone(.85), *[(x+j*u, y+j*v, high+.022) for (x, y), j in ((q, 1), (q, -1), (q1, -1), (q1, 1))])
            if rng.random() < .1:
                k.flora.tuft(p.near("grass"), q1, high+.01, rng.uniform(.08, .2), i*9+1, 6)
            q = q1
    # Plants at the foot of the parapet, where photo 21548293 shows them.
    for i, (b, h, family) in enumerate(((-45.4, .36, "Agave leaf"), (-43.8, .28, "Agave leaf"), (-34, .13, "Grass"), (-18, .2, "Grass"), (-118, .15, "Grass"))):
        k.flora.tuft(p.near("grass"), deck.xy(way.station(b, deck), .08), high, h, 70+i, 8, family)


def seats(k, p, way, e, z):
    """White stone benches in the bays of the parapet and iron ones along the vaults."""
    (long, tall), floor, deck = SIZE["seat"], z.deck+SIZE["step"], way.deck
    w, h = k.weather, floor+tall
    tone, body, top = w.WHITE.tone, p.mid("stone seats"), w.toner(*w.whitewash(95, floor, h, .8))
    for i, o in enumerate(way.bows):
        s = way.across(o.s)
        l = k.Line(deck.xy(s-long/2), deck.xy(s+long/2))
        # Thick slab with a hollow under its front edge.
        rows = [(-.08, h-.1), (.38, h-.1), (.45, h-.07), (.45, h), (-.08, h)]
        for (d, y), (d1, y1) in zip(rows, rows[1:]):
            body.face(top(i, y), l.xyz(0, d, y), l.xyz(long, d, y), l.xyz(long, d1, y1), l.xyz(0, d1, y1))
        body.face(top(i, h), *[l.xyz(0, *q) for q in rows])
        body.face(top(i, h), *[l.xyz(long, *q) for q in rows[::-1]])
        for x in (.2, long-.2):
            skin.contact(p.near("dirt"), DIRT, l, x, .1, (.075, .1), floor+.02)
            side = [(-.08, floor-.02), (.2, floor-.02), (.2, floor+.05), (.25, floor+.15), (.38, h-.1), (-.08, h-.1)]
            body.face(tone(.2), *[l.xyz(x-.075, *q) for q in side])
            body.face(tone(.2), *[l.xyz(x+.075, *q) for q in side[::-1]])
            for (d, y), (d1, y1) in zip(side[1:4], side[2:5]):
                body.face(tone(.14), l.xyz(x-.075, d, y), l.xyz(x+.075, d, y), l.xyz(x+.075, d1, y1), l.xyz(x-.075, d1, y1))
    f = e.plan["vaultFront"]
    out = k.Line(tuple(f["south"]), tuple(f["north"]))
    line = k.Line(out.xy(0, .74), out.xy(out.length, .74))
    for s in SIZE["benches"]:
        iron_bench(k, p, line, s, z.deck)


def iron_bench(k, p, l, s, z, long=1.65):
    """Bench of dark red slats on three cast frames. The outer two carry an arm filled with scrolls."""
    mid, near = p.mid("iron benches"), p.near("iron benches")

    def slat(d, h, d1, h1, m):
        mid.face(m, l.xyz(s-long/2, d, z+h), l.xyz(s+long/2, d, z+h), l.xyz(s+long/2, d1, z+h1), l.xyz(s-long/2, d1, z+h1))

    for i in range(4):
        d = .1+.12*i
        slat(d+.1, .43, d, .43, "Brick dark")
        slat(d, .4, d+.1, .4, "Door dark")
    slat(.56, .4, .56, .43, "Door dark")
    for lo, hi in ((.58, .67), (.74, .84)):
        d, d1 = .1-(lo-.43)*.3, .1-(hi-.43)*.3
        slat(d+.025, lo, d1+.025, hi, "Brick dark")
        slat(d1-.005, hi, d-.005, lo, "Door dark")
        slat(d1+.025, hi, d1-.005, hi, "Brick dark")
    u = (*l.u, 0)
    bar = lambda x, r, *rows: k.tube(near, "Iron", [l.xyz(s+x, d, z+h) for d, h in rows], r, u, 3)
    for x in (-long/2+.05, 0, long/2-.05):
        for d in (.65, -.02):
            skin.contact(p.near("dirt"), DIRT[1:], l, s+x, d, (.0, .0), z+.036)
        bar(x, .024, (.65, 0), (.53, .1), (.52, .28), (.58, .41))
        bar(x, .024, (-.02, 0), (.09, .12), (.1, .42), (-.05, .87))
        bar(x, .015, (.52, .16), (.1, .16))
        if x:
            bar(x, .02, (.58, .41), (.6, .53), (.53, .61), (.36, .58), (.2, .62), (.05, .74))
            bar(x, .012, (.5, .42), (.5, .52), (.42, .53), (.38, .43), (.29, .48), (.31, .57))
            bar(x, .012, (.13, .45), (.22, .47), (.19, .58), (.09, .55))
