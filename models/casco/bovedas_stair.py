"""Grand stair on the west side, its two walls, the ball post and the memorial tablet."""
# SPDX-License-Identifier: CC0-1.0
from importlib.util import module_from_spec, spec_from_file_location
from math import asin, cos, hypot, pi, sin, sqrt, tau
from pathlib import Path
import random

_spec = spec_from_file_location("bovedas_skin", Path(__file__).with_name("bovedas_skin.py"))
skin = module_from_spec(_spec)
_spec.loader.exec_module(skin)

# Metres, estimated from the photos listed in bovedas.md. Everything shared comes from the plan.
SIZE = dict(
    nose=.034, deep=.19, brick=(.138, .15), joint=.013,     # brick edge: beyond the riser, along the tread, pitch below and above
    thick=.22, block=.95, drop=.2, pier=(.46, .45),         # side wall under its coping, landing blocks above the landing, rake below them
    post=(1.37, -.42), radius=.31, shaft=1.4, ball=.19,     # beyond the lower landing, out from the arch corner
    tilt=.1, crest=(-.5, .8, .72, .7), lip=.03, lap=.07)    # parapet: seaward fall, start, height over each landing, first dip, white edge
# Lower steps: where each meets the wall, how far out it stays straight, share of a quarter ellipse. The first three pass the post.
BOW = {1: (13.72, 3.2, 1), 2: (13.7, 3.2, 1), 3: (13.88, 3.2, .99), 4: (13.72, 3.2, .985), 5: (13.5, 3.2, .96), 6: (13.3, 3.2, .94),
       7: (13.1, 2.9, .92), 8: (12.92, 2.4, .9), 9: (12.74, 1.9, .88), 10: (12.54, 1.4, .85)}
REACH = {1: -1.01, 2: -.72, 3: -.36, 4: -.13}
TAIL = (13.28, -.7), (13.46, -.95)                          # the lowest step turns back behind the post
BRICKS = ("Brick worn",)*6+("Old brick 07",)*5+("Old brick 06",)*2
BAND = "Old brick 07"                                       # their average, for the lighter levels
RUNS = "Whitewash 04", "Whitewash 05", "Whitewash 06", "Old marble 05"
LIME = "Deck concrete 04", "Sea wall 04", "Terrace", "Deck concrete 05"


def strip(part, mat, low, high):
    """Faces between two rows of points. The viewer reads both rows from left to right."""
    for a, b, c, d in zip(low, low[1:], high[1:], high):
        f = tuple(dict.fromkeys((a, b, c, d)))
        if len(f) > 2:
            part.face(mat, *f)


def pave(part, low, high, tone, every, rng, rows=1):
    """The same strip cut into uneven pieces. Each takes its colour from tone(along, across), with across from 0 to 1."""
    x = 0.
    for a, b, c, d in zip(low, low[1:], high[1:], high):
        long = hypot(b[0]-a[0], b[1]-a[1])
        n = max(1, round(long/every))
        at = [[0., *((i+rng.uniform(-.28, .28))/n for i in range(1, n)), 1.] for _ in range(rows+1)]
        up = [0., *((i+rng.uniform(-.15, .15))/rows for i in range(1, rows)), 1.]
        spot = lambda t, v: tuple(p+(q-p)*v for p, q in zip([p+(q-p)*t for p, q in zip(a, b)], [p+(q-p)*t for p, q in zip(d, c)]))
        for r in range(rows):
            for i in range(n):
                f = [spot(at[r][i], up[r]), spot(at[r][i+1], up[r]), spot(at[r+1][i+1], up[r+1]), spot(at[r+1][i], up[r+1])]
                f = tuple(dict.fromkeys(f))
                if len(f) > 2:
                    part.face(tone(x+long*(i+.5)/n, (up[r]+up[r+1])/2), *f)
        x += long


def bent(*points):
    """Straight lines through (x, y) points as a function of x, level beyond the ends."""
    def f(x):
        for (a, u), (b, v) in zip(points, points[1:]):
            if x <= b:
                return u+(v-u)*max(0., x-a)/(b-a)
        return points[-1][1]
    return f


class Face:
    """Wall face between a foot line and a head line of points in space, as a path for the kit. Right of travel faces the viewer."""
    step = 1e9

    def __init__(self, k, foot, head):
        path = k.Chain([p[:2] for p in foot])
        self.mix, self.k, self.length, self.m, self.rows = k.mix, path.k, path.length, path.m, (foot, head)

    def spot(self, s):
        i = max(0, sum(s > x for x in self.k[1:-1]))
        t = (s-self.k[i])/(self.k[i+1]-self.k[i])
        return [self.mix(r[i], r[i+1], t) for r in (*self.rows, self.m)]

    def xyz(self, s, d, z):
        p, q, m = self.spot(s)
        h = (z-p[2])/(q[2]-p[2])
        return p[0]+(q[0]-p[0])*h+m[0]*d, p[1]+(q[1]-p[1])*h+m[1]*d, z

    def low(self, s):
        return self.spot(s)[0][2]

    def high(self, s):
        return self.spot(s)[1][2]


class Stair:
    """Plan coordinates: `a` runs down from the edge of the deck, `b` out from the arch corner to the sea."""

    def __init__(self, e):
        self.k, self.w, self.z, p = e.kit, e.kit.weather, e.level, e.plan["stair"]
        o, d = p["top"][0], p["down"]
        self.line = self.k.Line(o, (o[0]+d[0]*20, o[1]+d[1]*20))
        self.n, self.low = p["risers"], p["flights"][2]["risers"]
        self.up = self.n-p["flights"][0]["risers"]      # `up` and `low` are the steps level with the landings
        self.rise = (self.z.deck-self.z.brick)/self.n
        a, i, self.a = 0., self.n, {}
        for f, rest in zip(p["flights"], (*p["landings"], 0)):
            for _ in range(f["risers"]):
                self.a[i] = a
                a, i = a+f["tread"], i-1
            a += rest-f["tread"]
        self.inner = p["sideWall"]+p["width"]["top"]
        self.post = self.a[self.low]+SIZE["post"][0], SIZE["post"][1]
        self.side = bent((self.a[self.low+1], p["sideWall"]), (self.a[self.low], self.inner-p["width"]["lowerLanding"]), (self.post[0]-.06, -.08))
        # Sea parapet: height of the inner edge, and the ends of the leaning face.
        self.batter, self.thick, self.south = [e.plan["seawall"][q] for q in ("batter", "thickness", "copingSouth")]
        self.sea = [self.ab(q) for q in e.map["wall"]["outer"][:2]]
        c, up, low = SIZE["crest"], self.h(self.up), self.h(self.low)
        self.crest = bent((c[0], self.south), (self.a[self.up+1], up+c[1]), (self.a[self.up], up+c[2]), (self.a[self.low+1]+.17, low+c[1]-.02),
                          (self.a[self.low]+.31, low+c[3]), (self.sea[0][0], p["notch"]["plazaEdge"]))

    def ab(self, p):
        x, y = p[0]-self.line.a[0], p[1]-self.line.a[1]
        return x*self.line.u[0]+y*self.line.u[1], -x*self.line.n[0]-y*self.line.n[1]

    def xy(self, a, b):
        return self.line.xy(a, -b)

    def at(self, a, b, z):
        return self.line.xyz(a, -b, z)

    def h(self, i):
        return self.z.brick+self.rise*i

    def under(self, *end):
        """Foot of a wall beside the flights, just below the inner corners of the steps, down to a last point."""
        up, low = self.h(self.up), self.h(self.low)
        return bent((0, self.z.deck-.25), (self.a[self.up+1], up-.04), (self.a[self.up], up-.19), (self.a[self.low+1], low-.04), (self.a[self.low], low-.19), end)

    def nosing(self, i, turns=0):
        """Front edge of step i from the plaza side to the sea side. A bow gets `turns` pieces, or enough to look round."""
        a, end = self.a[i], self.inner+.04
        if i not in BOW:
            return [(a, self.side(a)-.04), (a, end)]
        a0, b1, share = BOW[i]
        b0, n = REACH.get(i) or self.side(a0)-.03, turns or (9 if i < 4 else 7 if i < 7 else 5)
        c, t0 = sqrt(1-share*share), asin(share)
        long, wide = (a-a0)/(1-c), (b1-b0)/share
        bow = [(a-long+long*cos(t0*(1-t/n)), b1-wide*sin(t0*(1-t/n))) for t in range(n+1)]
        return [*TAIL]*(i == 1)+bow+[(a, end)]


def build(e):
    s = Stair(e)
    steps(s, e.kit.Parts(3, "Stair"))
    trim, lamps = e.kit.Parts(1, "Stair wall"), e.kit.Parts(7, "Stair")
    side_wall(s, trim, lamps)
    post(s, trim)
    trim.finish()
    lamps.finish()
    tablet(s, e.kit.Parts(2, "Tablet"))
    parapet(s, e.kit.Parts(4, "Stair sea wall"), e.plan["stair"]["parapet"], e.plan["seawall"]["lowWall"]["ledge"])


def blend(w, k, share, first, second):
    """Finish nearest to the average of two lists of finishes."""
    mean = lambda names: [sum(v)/len(names) for v in zip(*(w.linear(k.PAINT[n][1]) for n in names))]
    return w.painter((w.BRICK, w.DECK))(w.mix(mean(second), mean(first), share))[0]


def lay(part, path, x0, x1, z, profile, rng, pitch):
    """One row of bricks across a path, with open joints. `profile` gives (out, up) from the front edge to the back."""
    n, gap = max(1, round((x1-x0)/pitch)), SIZE["joint"]/2
    for i in range(n):
        u, v = [x0+(x1-x0)*(i+t)/n+rng.uniform(-.002, .002) for t in (0, 1)]
        sink, mat = rng.uniform(-.0015, .0015), rng.choice(BRICKS)
        for ends in zip(profile, profile[1:]):
            strip(part, mat, *[[path.xyz(x, d, z+h+sink) for x in (u+gap, v-gap)] for d, h in ends])


def steps(s, p):
    k, w, z0, rng = s.k, s.w, s.z.brick-.1, random.Random(31)
    line, plain = [{i: k.Chain([s.xy(*q) for q in s.nosing(i, n)]) for i in s.a} for n in (0, 3)]
    row = lambda c, d, z: [(q[0]+m[0]*d, q[1]+m[1]*d, z) for q, m in zip(c.p, c.m)]
    nose, deep = SIZE["nose"], SIZE["deep"]
    round_ = lambda e, square=False: [(e-.001, e-.056), *([(e-.003, e-.012)] if square else [(e, e-.024), (e-.02, e-.002)]), (-deep, e)]
    cloud, fine = w.mottle(5, .9, 1., 2), w.mottle(11, .3, 1., 2)
    damp = lambda i, x: w.clip(1-min(x, line[i].length-x)/.7)      # beside the walls

    def tread(i):
        field = w.coats((w.DECK, lambda x, v: .41+.08*cloud(x+9*i, 0)+.07*fine(x+9*i, v*3)+.2*v*v+.12*damp(i, x)), (lambda x, v: .5*damp(i, x)*v, w.MOSS, .8))
        return w.toner(skin.pool(k, *skin.GREYS, "Moss"), lambda x, v: [a*b for a, b in zip(field(x, v), (.95, 1., 1.1))], i, .05)

    def riser(i, more=0.):
        return w.toner((w.DECK, w.MOSS), w.coats(
            (w.DECK, lambda x, v: .46+more+.1*cloud(x+9*i+4, 3)+.12*fine(x+9*i, 5)),
            (lambda x, v: .7*w.clip(damp(i, x)*1.3-.35), w.MOSS, .8)), i+50, .05)

    far_riser = "Rock"  # What riser, brick edge and its shadow add up to from afar.
    far_tread = blend(w, k, .5, BRICKS, ("Deck concrete 07",))
    for i, c in line.items():
        z, curved, flat = s.h(i), i in BOW, i in (s.up, s.low)
        foot = z0 if i == 1 else z-s.rise-.012
        # Line where the next riser stands, with one point for each point of this edge.
        back = lambda h, d=-nose, of=line: [s.at(s.a[s.low]+d, b, h) for _, b in s.nosing(i, 0 if of is line else 3)] if i == s.low-1 else \
            [row(of[i+1], d, h)[0]]*(len(of[i].p)-len(of[i+1].p))+row(of[i+1], d, h)
        # A landing starts at the same height, or light would show between it and the flight below.
        f, z1 = plain[i], z-(.004 if flat else .012)
        strip(p.far("risers"), far_riser, row(f, -nose-.008, foot), row(f, -nose-.008, z1))
        if i < s.n:
            strip(p.far("treads"), BAND if flat else far_tread, row(f, -nose-.008, z1), row(f, -deep, z1) if flat else back(z1, -nose-.008, plain))
        pave(p.mid("risers"), row(c, -nose-.004, foot), row(c, -nose-.004, z-.05), riser(i, .09), 1.1, rng)
        pave(p.near("risers"), row(c, -nose+.001, foot), row(c, -nose+.001, z-.05), riser(i), .5, rng, 1+(i == 1))
        # Lime washed out of the joints runs down the riser, and dirt lies along its foot.
        skin.drips(p.near("lime"), LIME, c, z-.05, 5, rng, -nose+.0055, .1, c.length-.1, (.05, .12), (.006, .022), low=foot+.035, tip=.5)
        strip(p.near("lime"), "Deck concrete 10", row(c, -nose+.0055, foot+.012), row(c, -nose+.0055, foot+.034))
        if i < s.n and not flat:
            pave(p.mid("treads"), row(c, -deep+.01, z-.006), back(z-.006), tread(i), 1.5, rng)
            pave(p.near("treads"), row(c, -deep, z), back(z), tread(i), .4 if curved else .7, rng, 1+curved)
        # Brick edge: a plain red band for the middle level, a mortar bed and single bricks close up.
        lift = .02 if i == s.n else 0
        square = i > s.low
        band = [(-nose, -.07), *round_(-.002, True)]
        for a, b in zip(band, band[1:]):
            strip(p.mid("brick edges"), BAND, row(c, a[0], z+a[1]+lift), row(c, b[0], z+b[1]+lift))
        bed = round_(.003, square)
        for a, b in zip(bed, bed[1:]):
            strip(p.near("mortar"), "Seawall dark" if square else "Terrace", row(c, a[0], z+a[1]+lift), row(c, b[0], z+b[1]+lift))
        lay(p.near("bricks"), c, .03, c.length-.03, z+lift, round_(.007, square), rng, SIZE["brick"][square])
    for i in (s.up, s.low):
        landing(s, p, i, rng)
    p.finish()


def landing(s, p, i, rng):
    """Cement panels between brick bands that run with the flight."""
    k, w, z, wide = s.k, s.w, s.h(i), SIZE["deep"]
    a0, a1 = s.a[i+1]-SIZE["nose"], s.a[i]-wide
    across = lambda a, t, d: s.xy(a, s.side(a)+(s.inner-s.side(a))*t+d)
    for t, d0, d1 in ((0, -.02, wide), (1/3, -wide/2, wide/2), (2/3, -wide/2, wide/2), (1, -wide, .02)):
        path = k.Line(across(a0, t, (d0+d1)/2), across(a1, t, (d0+d1)/2))
        edge = [(wide/2, 0), (-wide/2, 0)]
        for part, mat, h in ((p.mid("landing bands"), BAND, .012), (p.near("mortar"), "Terrace", .017)):
            strip(part, mat, *[[path.xyz(x, d, z+h) for x in (0, path.length)] for d, _ in edge])
        lay(p.near("bricks"), path, 0, path.length, z+.021, edge, rng, SIZE["brick"][1])
    ring = [s.xy(a0, s.side(a0)-.03), s.xy(a1, s.side(a1)-.03), s.xy(a1, s.inner+.03), s.xy(a0, s.inner+.03)]
    cloud, wet = w.mottle(i, 1.1, 1.1, 2), w.mottle(i+3, .9, .9, 2)
    greys, cement = skin.pool(k, *skin.GREYS), lambda x, y: [a*b for a, b in zip(w.DECK(.38+.04*cloud(x, y)), (.94, 1., 1.11))]
    w.floors(p, "landings", ring, z-.004, greys, cement, cells=(9., 2.5, 1.), seed=i, adapt=0)
    # Damp in the panels, as small ragged spots.
    pick = w.painter(greys)
    for _ in range(46):
        a, t = rng.uniform(a0+.2, a1-.2), (rng.randrange(3)+rng.uniform(.18, .82))/3
        q = across(a, t, 0)
        if wet(*q) > -.1+.6*rng.random():
            skin.stain(p.near("landing damp"), pick([v*.84 for v in cement(*q)])[0], q, rng.uniform(.05, .19), z+.0105, rng)


def coat(w, parts, name, face, seed, hem=.3, back=0.):
    """White paint on a wall that twists. The far level stands `back`, so it never cuts through.
    Close up, water has run from the coping, and soft grey dirt lies where the steps or the brick meet the paint."""
    finish = skin.even(.04, .015, seed)
    w.skin(parts.mid(name), face, face.low, face.high, *finish, cell=2.4, adapt=0, grit=0, lift=.005, grain=.45, seed=seed)
    w.skin(parts.far(name), face, face.low, face.high, *finish, cell=6., adapt=0, grit=0, d=-back, seed=seed)
    stains = parts.near("stains")
    skin.drips(stains, RUNS, face, face.high, round(4*face.length), random.Random(seed), .015, .1, face.length-.1, (.15, .8), (.005, .02), tip=.4)
    skin.hem(stains, RUNS[:3], face, face.low, hem, .018, 0, face.length, seed+1, (.6, .12))


def crack(part, face, s, z, rng):
    """Hairline crack that wanders down a wall face from (s, z)."""
    for _ in range(6):
        u, v = s+rng.uniform(-.05, .13), z-rng.uniform(.05, .16)
        part.face("White stain", *[face.xyz(x, .019, h) for x, h in ((s-.004, z), (u-.003, v), (u+.003, v), (s+.004, z))])
        s, z = u, v


def side_wall(s, p, lamps):
    k, w, thick, wide = s.k, s.w, SIZE["thick"], SIZE["pier"][0]
    top = {i: s.h(i)+SIZE["block"] for i in (s.up, s.low)}
    pair = {i: (s.a[i+1]+.02+wide/2, s.a[i]-.01-wide/2) for i in top}
    # Coping height along the wall. It drops behind the front pier of each block.
    rake = [(-.35, s.z.coping-SIZE["drop"]+.15), (0, s.z.coping-SIZE["drop"])]
    for i, (a, b) in pair.items():
        rake += [(a-wide/2, top[i]), (b-.02, top[i]-.015), (b+.02, top[i]-SIZE["drop"]), (b+wide/2, top[i]-SIZE["drop"])]
    rake.append((s.post[0]-.12, s.h(2)+SIZE["shaft"]-.14))
    under = s.under(s.post[0], s.h(4)-.25)
    line = k.Chain([s.xy(a, s.side(a)) for a, _ in rake[::-1]])
    lip = lambda d, h, rows=rake[::-1]: [(q[0]+m[0]*d, q[1]+m[1]*d, z+h) for q, m, (_, z) in zip(line.p, line.m, rows)]
    stairs = Face(k, [(*q, under(a)) for q, (a, _) in zip(line.p, rake[::-1])], lip(0, -.2))
    coat(w, p, "stair face", stairs, 3)
    foot = bent((s.a[s.low+1], 0), (s.a[s.low], -.35), (s.post[0], -.72))
    plaza = Face(k, [s.at(a, foot(a), s.z.brick-.1) for a, _ in rake], lip(-thick, -.2)[::-1])
    coat(w, p, "plaza face", plaza, 5, .34, .05)
    skin.skirt(p.near("stains"), ("Timber old", "Bark 5", "Sea wall 05"), plaza, s.z.brick+.026, 0, 0, plaza.length, 6)
    low, head = s.z.brick-.1, bent(*[(a, z-.2) for a, z in rake])
    back = lambda a: lambda z: s.side(a)-foot(a)-(s.side(a)-thick-foot(a))*(z-low)/(head(a)-low)     # depth of the wall at height z
    # Coping, one moulded section over both faces.
    section = [(0, -.2), (.025, -.185), (.025, -.14), (.05, -.13), (.05, -.012), (.04, 0)]
    section += [(-thick-d, h) for d, h in section[::-1]]
    rows = [lip(d, h) for d, h in section]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        strip(p.mid("coping"), "White shade" if i in (2, 8) else "Coping", a, b)
    rows = [lip(d, h) for d, h in ((0, -.2), (.03, -.02), (-thick-.03, -.02), (-thick, -.2))]
    for a, b in zip(rows, rows[1:]):
        strip(p.far("coping"), "Coping", a, b)
    joints(p, stairs, stairs.low, stairs.high, .75)
    joints(p, plaza, plaza.low, plaza.high, .97)
    for i, at in pair.items():
        for a in at:
            pier(s, p, lamps, a, i, top[i], back(a), top[i]-SIZE["block"])


def joints(p, face, low, high, first, block=1.12):
    """Ruled block joints: long courses for the middle level, faint uprights close up. Short pieces follow a wall that twists."""
    course, x = .355, sorted({*(face.length*i/240 for i in range(241)), *face.k})
    line = lambda part, mat, u, v, y0, y1: part.face(mat, *[face.xyz(s, .021, y) for s, y in ((u, y0), (v, y0), (v, y1), (u, y1))])
    for i in range(18):
        z, run = first+course*i, []
        for u, v in zip(x, x[1:]):
            if max(low(u), low(v)) < z < min(high(u), high(v))-.01:
                if run and run[-1][1] == u and v-run[-1][0] < 1.6 and u not in face.k:
                    run[-1][1] = v
                else:
                    run.append([u, v])
        for u, v in run:
            line(p.mid("joints"), "Terrace", u, v, z-.005, z+.005)
        s = block*(.3+.5*(i % 2))
        while s < face.length-.05:
            y0, y1 = max(z, low(s)), min(z+course, high(s)-.01)
            if y1-y0 > .1 and not any(abs(s-q) < .02 for q in face.k):
                line(p.near("joints"), "Joint", s-.005, s+.005, y0, y1)
            s += block


def stack(part, mat, path, x, half, front, back, rows):
    """Moulded block on a path. rows are (outward offset, height)."""
    level = [[path.xyz(x+u*(half+o), d, z) for u, d in ((-1, front+o), (1, front+o), (1, back-o), (-1, back-o), (-1, front+o))] for o, z in rows]
    for a, b in zip(level, level[1:]):
        strip(part, mat, a, b)
    part.face(mat, *level[-1][:-1])


def frame(part, mat, path, s0, s1, z0, z1, w, proud, d):
    """Raised border that leaves a sunk panel."""
    ring = lambda i, o: [path.xyz(s, o, z) for s, z in ((s0+i, z0+i), (s1-i, z0+i), (s1-i, z1-i), (s0+i, z1-i), (s0+i, z0+i))]
    strip(part, mat, ring(0, d), ring(0, d+proud))
    strip(part, mat, ring(0, d+proud), ring(w, d+proud))
    strip(part, mat, ring(w, d+proud), ring(w, d))


def pier(s, p, lamps, a, i, top, wall, floor):
    """Pier with sunk panels on a moulded base, a bracket on the plaza side and a lamp. wall(z) is the depth of the wall behind it."""
    k, (wide, deep) = s.k, SIZE["pier"]
    t = (s.side(a+.1)-s.side(a-.1))/.2 if i == s.low and a > s.a[i]-1 else 0.
    u = hypot(1, t)
    # Local frame: x runs up the stair, outwards is the stair side. The pier stands clear of the wall on the plaza side.
    path = k.Line(s.xy(a+2/u, s.side(a)+2*t/u), s.xy(a-2/u, s.side(a)-2*t/u))
    half, front, back = wide/2, .05, min(.05-deep, -.05-wall(floor))
    rows = [(.035, floor-.03), (.035, floor+.1), (.004, floor+.135), (0, top-.19), (.028, top-.17), (.028, top-.125), (.055, top-.115), (.055, top-.012), (.045, top)]
    stack(p.mid("piers"), "White", path, 2, half, front, back, rows)
    rear = k.Line(path.b, path.a)
    x = rear.length-2
    for line, at, d in ((path, 2, front), (rear, x, -back)):
        frame(p.mid("panels"), "White", line, at-half+.06, at+half-.06, floor+.2, top-.24, .075, .014, d)
    k.slab(p.near("cable hatches"), "Step paint", path, 1.9, 2.1, top-.36, top-.22, front+.012, front+.02, back=False)
    # Bracket: a moulded shelf that tapers down to the leaning wall.
    under = [(half+.13, .1, .02), (half+.13, .1, -.05), (half+.09, .06, -.08), (half+.09, .06, -.11), (half, 0., -.18), (.11, -9., -.5), (.05, -9., -.57)]
    rows = []
    for v, d, h in under:
        inner = wall(floor+h)
        d = max(d-back, inner+max(.03, .13+.2*h))
        rows.append([rear.xyz(x-v, inner-.03, floor+h), rear.xyz(x-v, d, floor+h), rear.xyz(x+v, d, floor+h), rear.xyz(x+v, inner-.03, floor+h)])
    p.mid("brackets").face("White", *rows[0])
    for j, (lo, hi) in enumerate(zip(rows[1:], rows)):
        strip(p.mid("brackets"), "White shade" if j in (1, 3) else "White", lo, hi)
    strip(p.far("piers"), "White", *[[path.xyz(2+x*half, front-.01, z) for x in (-1, 1)] for z in (floor, top-.02)])
    k.lamp(lamps.far("lamps"), lamps.mid("lamps"), lamps.near("lamps"), path.xy(2, (front+back)/2), top)


def post(s, p):
    k, r, b = s.k, SIZE["radius"], SIZE["ball"]
    c, foot, h = s.xy(*s.post), s.h(1), s.h(2)-s.h(1)+SIZE["shaft"]-.15
    turned = lambda part, sides, *rows: k.lathe(part, "White", c, foot, rows, sides, cap=False)
    ball = lambda n, r: [(r*sin(pi*i/n), h+.09+b-r*cos(pi*i/n)) for i in range(n+1)]
    # Flared base, plain shaft, two beads, a drum and the ball.
    base, neck, drum = [(r+.045, -.05), (r+.045, .25), (r+.003, .33)], [(r+.003, h-.16), (r+.03, h-.12), (r+.03, h-.085), (r+.012, h-.077)], [(r+.03, h-.068), (r+.03, h+.05), (.19, h+.09), (.11, h+.13)]
    turned(p.far("post"), 8, (r-.02, -.2), (r-.02, h+.03), (.1, h+.12))
    turned(p.far("post"), 6, *ball(3, b-.02))
    turned(p.mid("post"), 12, base[0], (r, .33), neck[0], neck[1], *drum[1:])
    turned(p.mid("post"), 10, *ball(6, b-.008))
    for rows in (base, [(r+.003, .33), (r+.003, h-.16)], neck, drum):
        turned(p.near("post"), 40, *[(x+.006, y) for x, y in rows])
    turned(p.near("post"), 20, *ball(8, b))


def tablet(s, p):
    """Plain memorial stone in a white frame beside the west end arch. No lettering, no portrait."""
    k, w, y = s.k, "White", s.k.Line(s.xy(0, 0), s.xy(5, 0))        # upright, in front of the leaning wall
    a0, a1, side = .22, 2.08, .2
    z, base, neck, stone = s.z.brick, .98, 3.1, s.w.MARBLE.tone(.2)
    mid, cloud = (a0+a1)/2, s.w.mottle(72, .3, .22, 2)
    k.slab(p.far("frame"), w, y, a0, a1, z-.1, neck, -.3, .2, back=False, bottom=False)
    k.slab(p.mid("plinth"), w, y, a0-.05, a1+.05, z-.1, base, -.28, .27, back=False, bottom=False)
    k.slab(p.mid("plinth"), w, y, a0-.07, a1+.07, base, base+.05, -.28, .3, back=False)
    for u, v in ((a0, a0+side), (a1-side, a1)):
        k.slab(p.mid("pilasters"), w, y, u, v, base+.05, neck, -.28, .26, back=False, bottom=False)
        k.slab(p.mid("pilasters"), w, y, u-.03, v+.03, neck-.14, neck-.08, -.28, .285, back=False)
    u, v = a0+side, a1-side
    s.w.skins(p, "stone", y, base+.05, 2.66, s.w.MARBLE, s.w.coats((s.w.MARBLE, lambda x, h: .22+.16*cloud(x, h))), cells=(3., 1.2, .24), s0=u, s1=v, d=.204, seed=9)
    # Curved cornice over the stone, flat over the pilasters.
    arc = [a0-.09, u-.02]+[mid+(u-.02-mid)*cos(pi*i/10) for i in range(1, 10)]+[v+.02, a1+.09]
    f = lambda a: neck+.19*sin(pi*min(1, max(0, (a-u+.02)/(v-u+.04))))
    rows = [(-.3, 0), (.27, 0), (.27, .05), (.33, .07), (.34, .15), (-.3, .17)]
    lines = [[y.xyz(a, d, f(a)+h) for a in arc] for d, h in rows]
    for i, (a, b) in enumerate(zip(lines, lines[1:])):
        strip(p.mid("cornice"), "White shade" if i == 2 else w, a, b)
    for j, a in ((0, 1), (-1, -1)):
        ring = [q[j] for q in lines]
        p.mid("cornice").face(w, *(ring if a > 0 else ring[::-1]))
    tym = [y.xyz(a, .216, f(a)) for a in arc[1:-1]]
    p.mid("cornice").face(stone, y.xyz(u, .216, 2.66), y.xyz(v, .216, 2.66), *tym[::-1])
    oval = lambda x, h, d: [y.xyz(mid+x*cos(tau*i/16), d, 2.92+h*sin(tau*i/16)) for i in range(17)]
    strip(p.mid("oval"), w, oval(.22, .27, .217), oval(.21, .26, .24))
    strip(p.mid("oval"), w, oval(.21, .26, .24), oval(.17, .22, .24))
    strip(p.mid("oval"), "White shade", oval(.17, .22, .24), oval(.165, .215, .221))
    p.mid("oval").face("Plaque dark", *oval(.166, .216, .222)[:-1])
    k.slab(p.mid("oval"), "Plaque dark", y, mid-.22, mid+.22, .52, .9, .26, .285, back=False)
    p.finish()


def parapet(s, p, width, sill):
    """Leaning sea wall. Its top follows the flights and lies level along the landings, then dips to a notch at the low plaza wall."""
    k, w, tilt, (foot, far) = s.k, s.w, SIZE["tilt"], s.sea
    bend = [far[0], SIZE["crest"][0], s.a[s.up+1], s.a[s.up], s.a[s.low+1]+.17, s.a[s.low]+.31, foot[0]]

    def edge(i):
        """Sea edge of the top at a bend: where it meets the leaning face."""
        b = foot[1]-s.batter*s.south
        if i > 1:
            b = (foot[1]-s.batter*(s.crest(bend[i])+tilt*s.inner))/(1-s.batter*tilt)
        return b
    slope = (s.south-s.crest(bend[2]))/(bend[2]-bend[1])
    outs = [(a-(tilt*(edge(1)-s.inner)/slope if i == 1 else 0), edge(i)) for i, a in enumerate(bend)]
    top = lambda i, a, b: s.south if i == 0 else s.crest(bend[i])+(s.crest(bend[i+1])-s.crest(bend[i]))*(a-bend[i])/(bend[i+1]-bend[i])-tilt*(b-s.inner)
    head = [(*q, top(max(0, i-1), *q)) for i, q in enumerate(outs)]
    # The ledge starts level with the seventh step. Beside it the wall draws back to its thickness at the notch.
    shelf, back = s.a[7]+.02, edge(6)-width
    inner = lambda a: s.inner+((back-s.inner)*(a-shelf)/(foot[0]-shelf) if a > shelf else (edge(0)-s.thick-s.inner)*a/far[0] if a < 0 else 0)
    crest = lambda a: top(max(i for i, x in enumerate(bend[:-1]) if a >= x), a, inner(a))
    sea = Face(k, [s.at(a, foot[1], 0) for a, _, _ in head[::-1]], [s.at(*q) for q in head[::-1]])
    skin.streaked(p, "sea face", sea, sea.low, sea.high, *skin.seaface(k, 17, sea.high), ((4., 7.), (.8, 2.6), (.24, 1.5)), seed=11)
    # Black holes stand where the photos show them: metres down from the edge of the deck, height, half width, half height.
    holes = (-.6, 1.9, .42, 1.3), (-1.9, 3.2, .32, 1.1), (-3.4, 1.4, .42, 1.1), (-5.7, 2.7, .42, 1.4), (2.2, 2.6, .28, 1.1), (6.2, 2.1, .34, .95), (9.3, 1.1, .3, .7), (14.7, .8, .35, .6), (4.3, 3.1, .22, .8), (-7.4, 3.6, .3, .9)
    skin.scars(p, "holes", sea, [(foot[0]-a, z, h, v) for a, z, h, v in holes], 12, 0.)
    # Top, one sheet for each arm. Its paint turns over the sea edge, and swells to the coping of the next wall.
    lip = [SIZE["lip"]*(1+(i == 0)) for i in range(7)]
    big, worn = w.mottle(61, 1.2, 1.2, 2), w.lost(63, amount=.62, across=1.1, up=1.1)
    cap = w.WHITE, w.coats((w.WHITE, lambda x, y: .08+.07*big(x, y)), (w.cover(worn, .3, .8), w.WHITE, lambda x, y: .19+.08*big(x, y)))
    for i, (a, c) in enumerate(zip(bend, bend[1:])):
        ring = [(a, inner(a)), *[(shelf, s.inner)]*(a < shelf < c), (c, inner(c)), (outs[i+1][0], outs[i+1][1]+lip[i+1]), (outs[i][0], outs[i][1]+lip[i])]
        w.floors(p, "top", [s.xy(*q) for q in ring], lambda x, y, i=i: top(i, *s.ab((x, y))), *cap, cells=(9., 3., 1.1), seed=70+i)
    over = [s.at(a, b+o, z-tilt*o*(i > 1)) for i, ((a, b, z), o) in enumerate(zip(head, lip))][::-1]
    lap = [SIZE["lap"]*(1+.7*(i == 0)) for i in range(7)][::-1]
    drop = lambda q, d: (*q[:2], q[2]-d)
    strip(p.far("edge of the top"), "White", [drop(q, d) for q, d in zip(over, lap)], over)
    strip(p.mid("edge of the top"), "White shade", [drop(s.at(*q), d) for q, d in zip(head[::-1], lap)], [drop(q, d) for q, d in zip(over, lap)])
    # Stair side, down to the steps and to the deck.
    under = s.under(foot[0], s.z.brick-.05)
    at = [*bend[:2], 0, *bend[2:-1], shelf]
    face = Face(k, [s.at(a, inner(a), under(a)) for a in at], [s.at(a, inner(a), crest(a)) for a in at])
    coat(w, p, "stair side", face, 13)
    rng = random.Random(9)
    for a in (-.1, 4.9, 6.7, 9.3, 11.6, 13.1):
        crack(p.near("cracks"), face, a-far[0], crest(a)-.01, rng)
    ledge(s, p, sill, shelf, foot[0], inner, lambda a: crest(a) if a < foot[0] else top(5, a, back), under)
    # Narrow strip over the joint with the next wall, whose coping stands proud.
    k.slab(p.mid("joint"), "White shade", s.line, far[0]-.09, far[0]+.03, s.z.deck-.1, s.south-.01, -inner(far[0])-.1, .07-inner(far[0]), back=False, bottom=False)
    # Pale footing under the tall end, and an old drain.
    grime = w.mottle(81, 1.6, .5, 2)
    q = sea.length-12.2, sea.length
    w.skins(p, "footing", sea, 0., .5, w.SEA, w.coats((w.SEA, lambda s, h: .3+.1*grime(s, h)+.22*w.clip(1-h/.3))), cells=(14., 5., 2.), s0=q[0], s1=q[1], d=.3, seed=8)
    strip(p.far("footing"), "Seawall light", [sea.xyz(x, .3, .5) for x in q], [sea.xyz(x, -.06, .5) for x in q])
    p.far("footing").face("Seawall", *[sea.xyz(q[0], d, z) for d, z in ((-.05, 0.), (.3, 0.), (.3, .5), (-.05, .5))])
    q = lambda d: sea.xyz(foot[0]+3.6, d, 5.4)
    k.rod(p.mid("drain"), "Seawall dark", q(-.1), q(.12), .15, 7)
    k.rod(p.mid("drain"), "Rock wet", q(-.1), q(.128), .1, 7)
    p.finish()


def ledge(s, p, z, a0, a1, inner, crest, under):
    """Narrow set-back beside the lowest steps."""
    k, w = s.k, s.w
    over = Face(k, [s.at(a, inner(a), z-.02) for a in (a0, a1)], [s.at(a, inner(a), crest(a)) for a in (a0, a1)])
    face = Face(k, [s.at(a, s.inner, under(a)) for a in (a0, a1)], [s.at(a, s.inner, z) for a in (a0, a1)])
    coat(w, p, "over the ledge", over, 14, .1)
    coat(w, p, "ledge", face, 15)
    p.far("ledge top").face("White shade", s.at(a0, s.inner, z), s.at(a1, s.inner, z), s.at(a1, inner(a1), z))
    # Behind the hairline joint with the low wall, whose ends stand 1 cm back.
    u, v, b, h = a1-.03, a1+.03, inner(a1)+.012, z-.012
    p.mid("joint").face("White shade", s.at(u, s.inner, h), s.at(v, s.inner, h), s.at(v, b, h), s.at(u, b, h))
    p.mid("joint").face("White shade", s.at(u, b, h), s.at(v, b, h), s.at(v, b, crest(a1)-.01), s.at(u, b, crest(a1)-.01))
