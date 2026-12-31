"""Weathered plaster, stone, brick and paint as jointed surfaces, not overlays. See bovedas.md."""
# SPDX-License-Identifier: CC0-1.0
# A field gives the colour of a surface at every point, built from smooth masks and ramps of close tones.
# The helpers cut the surface into small uneven faces, and each face takes the tone nearest to the field.
# Walls use (s, z) along a kit path, floors and rock use (x, y). Every random choice follows `seed`.
from math import ceil, cos, dist, floor, hypot, radians, sin, sqrt
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import random

PAINT = {}


# Colour. Fields and averages are linear RGB, tones are the sRGB names in PAINT.
def linear(code):
    return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in (c/255 for c in bytes.fromhex(code)))


def lab(c):
    """Oklab, where equal steps look equal."""
    l, m, s = (max(0, x*c[0]+y*c[1]+z*c[2])**(1/3) for x, y, z in (
        (.4122214708, .5363325363, .0514459929), (.2119034982, .6806995451, .1073969566), (.0883024619, .2817188376, .6299787005)))
    return (.2104542553*l+.793617785*m-.0040720468*s, 1.9779984951*l-2.428592205*m+.4505937099*s, .0259040371*l+.7827717662*m-.808675766*s)


def unlab(c):
    l, m, s = ((c[0]+x*c[1]+y*c[2])**3 for x, y in ((.3963377774, .2158037573), (-.1055613458, -.0638541728), (-.0894841775, -1.291485548)))
    return (4.0767416621*l-3.3077115913*m+.2309699292*s, -1.2684380046*l+2.6097574011*m-.3413193965*s, -.0041960863*l-.7034186147*m+1.707614701*s)


def mix(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def clip(x, lo=0., hi=1.):
    return min(hi, max(lo, x))


class Ramp:
    """Close tones through a list of colours. ramp(t) is a colour, ramp.tone(t) a name in PAINT.

    The listed colours sit at equal steps, so colours that lie close together give finer shades between them.
    """
    def __init__(self, name, group, n, *codes):
        k = [lab(linear(c)) for c in codes]
        self.names, self.rgb = [], []
        for i in range(n):
            at = (len(k)-1)*i/(n-1)
            j = min(int(at+1e-9), len(k)-2)
            c = unlab(mix(k[j], k[j+1], at-j))
            code = "".join(f"{round(255*clip(12.92*v if v <= .0031308 else 1.055*max(0, v)**(1/2.4)-.055)):02x}" for v in c)
            self.names.append(f"{name} {i+1:02}")
            self.rgb.append(linear(code))
            PAINT[self.names[-1]] = group, code

    def __call__(self, t):
        t = clip(t)*(len(self.rgb)-1)
        i = min(int(t), len(self.rgb)-2)
        return mix(self.rgb[i], self.rgb[i+1], t-i)

    def tone(self, t):
        return self.names[round(clip(t)*(len(self.names)-1))]


# From pale to dark. The first tone of WHITE is the kit's White.
PLASTER = Ramp("Plaster", "Concrete", 16, "d3d1ca", "bfbdb3", "b8a987", "ae9b73", "a49168", "99885f", "8b7d57", "756a4c", "554d3b", "2b2824")
PINK = Ramp("Pink coat", "Concrete", 5, "dcc2a6", "c4a282", "a07c60")
GOLD = Ramp("Old ochre", "Concrete", 6, "cfae62", "b58b38", "94702c", "655028")
WHITE = Ramp("Whitewash", "Paint", 13, "f3f1ea", "dfddd4", "c5c2b7", "a5a195", "827d71", "5d584e")
SEA = Ramp("Sea wall", "Concrete", 14, "c2bbae", "958d80", "70675b", "554c41", "3b342c", "231f1b", "161412")
BRICK = Ramp("Old brick", "Concrete", 14, "c79a80", "b57a60", "a06650", "875145", "6d4844", "503b39", "352c2c")
JOINT = Ramp("Sand joint", "Concrete", 5, "b5a88e", "8d8067", "5f5644", "3e382f")
ROCK = Ramp("Shore rock", "Concrete", 14, "b9a283", "9b7859", "855539", "664636", "49362c", "2f2723", "1c1a19")
DECK = Ramp("Deck concrete", "Concrete", 12, "bdb7aa", "9d978a", "817b6d", "686254", "504c3e", "3a382e")
MOSS = Ramp("Moss", "Concrete", 5, "8d8f62", "656b45", "3f4631")
BRONZE = Ramp("Aged bronze", "Metal", 10, "7c9388", "546a61", "3a4a44", "26302d", "161b1a")
MARBLE = Ramp("Old marble", "Paint", 10, "ebe7de", "d6cfc2", "bab3a5", "979084", "6f6a60")


# Masks. Each returns a function of two coordinates.
def spot(i, j, seed):
    n = (i*374761393+j*668265263+seed*974634777) & 0xffffffff
    n = (n ^ n >> 13)*1274126177 & 0xffffffff
    return (n ^ n >> 16)/4294967296


def noise(x, y, seed):
    """Smooth value noise from 0 to 1."""
    i, j = floor(x), floor(y)
    u, v = x-i, y-j
    u, v = u*u*(3-2*u), v*v*(3-2*v)
    a, b, c, d = spot(i, j, seed), spot(i+1, j, seed), spot(i, j+1, seed), spot(i+1, j+1, seed)
    return a+(b-a)*u+(c-a+(a-b-c+d)*u)*v


def mottle(seed, across=1., up=1., octaves=3):
    """Cloudy variation around 0, mostly within -1 and 1. The sizes are metres."""
    def f(x, y):
        v, w, k = 0., 1., 1.
        for i in range(octaves):
            v += w*(noise(x*k/across+7.3*i, y*k/up+3.1*i, seed+i)-.5)
            w, k = w*.55, k*2.13
        return 2.3*v
    return f


def foot(z0, height, power=1.6):
    """1 at the foot of the wall, 0 at `height` above it."""
    return lambda s, z: clip(1-(z-z0)/height)**power


def tide(z, width, seed, wander=.12):
    """Mark left by the water, crisp above and soft below."""
    n = mottle(seed, 1.7, 9.)

    def f(s, h):
        above = h-z-wander*n(s, 0)
        return 0. if above > 0 else max(0., 1+above/width)
    f.edge = lambda s, h: (z+wander*n(s, 0)-h)/width
    return f


def runs(seed, top, length=1.6, width=.12, amount=.4, at=()):
    """Water below a cornice, fading downwards. `at` adds known runs as (s, width, length)."""
    def f(s, z):
        u = (top(s) if callable(top) else top)-z
        if u < 0:
            return 0.
        x = s+.06*(noise(z*1.3, 0, seed+5)-.5)
        reach = length*(.2+1.8*noise(x/width/3, 2, seed+1)**2)
        v = clip((noise(x/width/1.6, 0, seed)-1+amount)/.22)*clip(1.6*(1-u/reach)) if u < reach else 0.
        for c, w, l in at:
            w *= .75+.5*noise(z*1.1, c, seed+3)
            if abs(x-c) < w and u < l:
                v = max(v, clip(1.5*(1-abs(x-c)/w))*clip(3*(1-u/l))*(.7+.45*noise(x*5, z*1.1, seed+9)))
        return clip(v)
    f.edge = lambda s, z: 2.*(f(s, z)-.4)
    return f


def lost(seed, spots=(), amount=0., across=1.2, up=.8, rough=.55):
    """Outline of missing plaster, above 0 inside. `spots` are ellipses (s, z, rs, rz), `amount` scatters more."""
    big, fine = mottle(seed, across, up, 2), mottle(seed+7, across*.3, up*.3, 2)

    def f(s, z):
        v = amount-1+1.1*big(s, z) if amount else -9.
        for a, b, p, q in spots:
            if abs(s-a) < 2*p and abs(z-b) < 2*q:
                v = max(v, 1-hypot((s-a)/p, (z-b)/q)+rough*.7*big(s, z))
        return v+rough*.45*fine(s, z)
    return f


def repairs(seed, areas):
    """Trowelled patches, above 0 inside. `areas` are (s, z, width, height)."""
    n = mottle(seed, .5, .5, 2)
    return lambda s, z: max((min(w/2-abs(s-a), h/2-abs(z-b))/.12 for a, b, w, h in areas), default=-9.)+.35*n(s, z)


def cover(shape, soft=.12, amount=1.):
    """Mask from an outline. The mesh follows the outline, so its edge stays clean."""
    def f(x, y):
        v = clip(.5+shape(x, y)/soft/2)
        return amount*v*v*(3-2*v)
    f.edge = shape
    return f


def moss(seed, z0, height=.5):
    n = mottle(seed, .5, .3)
    return lambda s, z: clip(1.25*(1-(z-z0)/height)+.8*n(s, z)-.35)


def coats(base, *layers):
    """Field from a base (ramp, tone) and layers (mask, ramp, tone). Tones run from 0 to 1 and may be functions."""
    ramp, tone = base

    def f(x, y):
        c = ramp(tone(x, y) if callable(tone) else tone)
        for mask, r, t in layers:
            m = mask(x, y)
            if m > 0:
                c = mix(c, r(t(x, y) if callable(t) else t), min(1, m))
        return c
    f.edges = [m.edge for m, *_ in layers if hasattr(m, "edge")]
    if callable(tone):
        # The mesh also follows the tone steps of the base, so shades meet in clouds and not in triangles.
        n = len(ramp.names)-1
        f.bands = [lambda x, y: (lambda u: u-round(u))(tone(x, y)*n+.5)]
    return f


# Meshing.
def inside(p, rings):
    hit = False
    for ring in rings:
        for (x0, y0), (x1, y1) in zip(ring, ring[1:]+ring[:1]):
            if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1-x0)*(p[1]-y0)/(y1-y0)+x0:
                hit = not hit
    return hit


def size(a, b, c):
    return ((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))/2


def onto(p, r, shape):
    """The point of an outline nearest to p, or None when it passes further than r away."""
    v, h = shape(*p), .02
    if abs(v) > 3:
        return None
    x, y = (shape(p[0]+h, p[1])-v)/h, (shape(p[0], p[1]+h)-v)/h
    m = x*x+y*y
    if m > .04 and abs(v)/sqrt(m) < r:
        return p[0]-v*x/m, p[1]-v*y/m


def mesh(rings, cell, seed, grain=1., edges=(), bands=(), lines=(), tilt=0., trace=.32):
    """Uneven triangles inside rings[0] and outside the rest, as (points, triangles, fixed count).

    Ring and line points stay exactly as given. `cell` is the edge length, or a function of position, and gives
    about 2/cell² faces per square metre. Outlines in `edges` are followed in steps of `trace` times the cell.
    `grain` above 1 stretches faces along y, turned by `tilt` degrees.
    """
    rng, g, a = random.Random(seed), sqrt(grain), radians(tilt)
    c, s = cos(a), sin(a)
    flat = lambda p: ((c*p[0]+s*p[1])*g, (c*p[1]-s*p[0])/g)
    back = lambda q: (c*q[0]/g-s*q[1]*g, s*q[0]/g+c*q[1]*g)
    near = cell if callable(cell) else lambda x, y: cell
    points, links = [], []
    for ring in rings:
        n = len(points)
        points += ring
        links += [(n+i, n+(i+1) % len(ring)) for i in range(len(ring))]
    index = {p: i for i, p in enumerate(points)}
    assert len(index) == len(points), "An outline repeats a point"
    fixed = len(points)
    for line in lines:
        for p in line:
            if p not in index:
                index[p] = len(points)
                points.append(p)
        links += [(index[p], index[q]) for p, q in zip(line, line[1:])]
    q = [flat(p) for p in points]
    x0, x1, y0, y1 = min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q)
    probe = [near(*points[i]) for i in range(0, len(points), max(1, len(points)//40))]
    if callable(cell):
        probe += [near(*back((x0+(x1-x0)*(i+.5)/24, y0+(y1-y0)*(j+.5)/12))) for i in range(24) for j in range(12)]
    fine, bins = min(probe), {}
    side = max(probe)*.5

    def free(p, r, guard):
        i, j, k = int(p[0]//side), int(p[1]//side), ceil(r/side)
        for u in range(i-k, i+k+1):
            for v in range(j-k, j+k+1):
                for x, y, bound in bins.get((u, v), ()):
                    if hypot(p[0]-x, p[1]-y) < (guard if bound else r):
                        return False
        return True

    def grid(pitch):
        """Jittered points over the surface in random order."""
        cells = [(i, j) for i in range(int((x1-x0)/pitch)+1) for j in range(int((y1-y0)/pitch)+1)]
        rng.shuffle(cells)
        return [back((x0+(i+rng.random())*pitch, y0+(j+rng.random())*pitch)) for i, j in cells]

    def add(p, r, guard, soft):
        f = flat(p)
        if free(f, r, guard) and inside(p, rings):
            bins.setdefault((int(f[0]//side), int(f[1]//side)), []).append((*f, soft))
            points.append(p)

    for i, j in links:
        n = max(1, ceil(dist(q[i], q[j])/(fine*.4)))
        for k in range(n):
            f = mix(q[i], q[j], k/n)
            bins.setdefault((int(f[0]//side), int(f[1]//side)), []).append((*f, True))
    # Outlines first, in short steps. Then the areas between them.
    for shape, share in [(e, trace) for e in edges]+[(b, max(trace, .6)) for b in bands]:
        for p in grid(fine*share*.8):
            r = near(*p)*share
            p = onto(p, r, shape)
            if p:
                add(p, r, r*.7, False)
    for p in grid(fine*.45):
        r = near(*p)*.84
        if rng.random() < (fine*.45/r)**2*5:
            add(p, r, r*.5, False)
    # Blender keeps single precision here, so the sheet moves to the origin first.
    out = delaunay_2d_cdt([Vector((u-x0, v-y0)) for u, v in map(flat, points)], links, [], 0, 1e-6)
    assert all(len(o) == 1 for o in out[3]), "Outlines cross or repeat a point"
    names, tris = [o[0] for o in out[3]], []
    for t in out[2]:
        t = [names[i] for i in t]
        p = [points[i] for i in t]
        m = size(*p)
        if abs(m) > 2e-6 and inside((sum(x[0] for x in p)/3, sum(x[1] for x in p)/3), rings):
            tris.append(tuple(t if m > 0 else t[::-1]))
    return points, tris, fixed


def finer(field, cell, bounds, adapt):
    """Cell size that shrinks where the colour changes and grows where it is even, for the same number of faces."""
    base = cell if callable(cell) else lambda x, y: cell
    x0, x1, y0, y1 = bounds
    n, m = max(2, ceil((x1-x0)/.22)), max(2, ceil((y1-y0)/.22))
    px, py = (x1-x0)/n, (y1-y0)/m
    c = [[lab(field(x0+px*i, y0+py*j)) for j in range(m+1)] for i in range(n+1)]
    w = [[max(dist(c[i][j], c[i+1][j])/px, dist(c[i][j], c[i][j+1])/py) for j in range(m)] for i in range(n)]
    mean = sum(map(sum, w))/n/m or 1.
    w = [[clip(1-adapt+adapt*v/mean, .3, 4.) for v in row] for row in w]
    mean = sum(map(sum, w))/n/m
    return lambda x, y: base(x, y)/sqrt(w[int(clip((x-x0)/px, 0, n-1))][int(clip((y-y0)/py, 0, m-1))]/mean)


class Sheet(list):
    """Faces drawn by one call, as (outline, area, linear colour, tone)."""
    def mean(self, test=lambda p: True):
        """Average colour where test(point) holds. Compare levels with it."""
        got = [f for f in self if test(middle(f[0]))]
        total = sum(f[1] for f in got) or 1.
        return tuple(sum(f[1]*f[2][k] for f in got)/total for k in range(3))


def middle(ring):
    return sum(p[0] for p in ring)/len(ring), sum(p[1] for p in ring)/len(ring)


def painter(ramp):
    """Function from a colour to the nearest tone, as (name, colour). With `home` the tone also stays close to that colour,
    above all in hue."""
    tones = [(lab(c), n, c) for r in (ramp if isinstance(ramp, tuple) else (ramp,)) for n, c in zip(r.names, r.rgb)]

    def pick(c, home=None):
        q, o = lab(c), lab(home or c)
        near = [t for t in tones if hypot(t[0][0]-o[0], 2*(t[0][1]-o[1]), 2*(t[0][2]-o[2])) < .04] if home else tones
        return min(((q[0]-t[0])**2+(q[1]-t[1])**2+(q[2]-t[2])**2, n, v) for t, n, v in near or tones)[1:]
    return pick


def tint(tris, ramp, field, seed, grit, match, calm=0.):
    """Tone of each triangle. With `match`, a finer Sheet, each takes the average colour of the faces it covers."""
    pick, rng, out = painter(ramp), random.Random(seed*31+7), Sheet()
    if not match:
        for t in tris:
            m = middle(t)
            c = [sum(v)/3 for v in zip(*(field(*mix(p, m, .4)) for p in t))]
            f = 1+grit*clip(rng.gauss(0, 1), -2, 2)
            name, rgb = pick([v*f for v in c])
            out.append((t, size(*t), rgb, name))
        return out
    bins, goals = {}, []
    for f in match:
        m = middle(f[0])
        bins.setdefault((floor(m[0]), floor(m[1])), []).append((m, f))
    for t in tris:
        got, w = [0., 0., 0.], 0.
        for i in range(floor(min(p[0] for p in t)), floor(max(p[0] for p in t))+1):
            for j in range(floor(min(p[1] for p in t)), floor(max(p[1] for p in t))+1):
                for m, f in bins.get((i, j), ()):
                    if all(size(p, q, m) >= 0 for p, q in zip(t, t[1:]+t[:1])):
                        w += f[1]
                        got = [v+f[1]*x for v, x in zip(got, f[2])]
        goals.append([v/w for v in got] if w else field(*middle(t)))
    # Large faces stay close to the common colour, or their corners would show. What one cannot match, the next make up for.
    whole, owe, usual = match.mean(), [0., 0., 0.], sum(size(*t) for t in tris)/len(tris)
    for t, goal in zip(tris, goals):
        a, goal = size(*t), mix(goal, whole, calm)
        name, rgb = pick([max(0., v+clip(o/max(a, usual), -.04, .04)) for v, o in zip(goal, owe)], goal)
        owe = [o+a*(v-x) for o, v, x in zip(owe, goal, rgb)]
        out.append((t, a, rgb, name))
    return out


# Walls.
def skin(part, path, z0, z1, ramp, field, openings=(), cell=.35, lean=0., s0=0., s1=None, d=0., lift=0., relief=0., seed=1,
         grain=1.5, adapt=.3, grit=.015, at=(), z=0., match=None, calm=0.):
    """Visible face of a wall along a kit path, from z0 to z1, cut exactly round the openings. Returns its Sheet.

    `z0` and `z1` may be functions of s: name their corners in `at`. An opening is a kit Opening or an outline of
    (s, z) points from its left foot over the top to its right foot. The rim stays at offset `d` on the exact points
    that kit.wall uses, and inner points stand `lift` to `lift`+`relief` proud. A face with `lean` steps back that many
    metres per metre above height `z`.
    """
    from bovedas_kit import cuts, level
    s1 = path.length if s1 is None else s1
    curved = 0 < path.step < 1e8
    holes = [list(o) if isinstance(o, (list, tuple)) else o.outline() for o in openings]
    k = cuts(path, s0, s1, [*(p[0] for h in holes for p in h), *at])
    # On a straight wall the points of an arch need no partners in the top and bottom edges.
    ends = k if curved else cuts(path, s0, s1, at)
    reach = cell if callable(cell) else lambda s, z: cell

    def split(a, b):
        """Points from a up to b, close enough for the cell size."""
        n = 1 if curved and abs(a[0]-b[0]) > 1e-9 else max(1, ceil(dist(a, b)/(1.15*reach(*mix(a, b, .5)))))
        return [a]+[mix(a, b, i/n) for i in range(1, n)]

    low, high = lambda s: level(z0, s), lambda s: level(z1, s)
    sill, rings = [], []
    for h in holes:
        a, b = h[0][0], h[-1][0]
        if h[0][1] <= low(a)+1e-6:
            sill.append((a, b, [(a, low(a)), *(p for p in h if p[1] > low(p[0])+1e-6), (b, low(b))]))
        else:
            rings.append([p for i, q in enumerate(h) for p in split(q, h[(i+1) % len(h)])])
    ring = [[(s, low(s))] for s in ends if not any(a-1e-5 < s < b+1e-5 for a, b, _ in sill)]
    ring = [p for r in sorted(ring+[n[2] for n in sill]) for p in r]+[(s, high(s)) for s in reversed(ends)]
    ring = [p for i, q in enumerate(ring) for p in split(q, ring[(i+1) % len(ring)])]
    rings.insert(0, ring)
    # Folds and coarse faces on a curve keep to the stations of the wall behind.
    columns = [s for s in getattr(path, "k", ()) if s0+1e-5 < s < s1-1e-5]
    if curved and reach((s0+s1)/2, (low(s0)+high(s0))/2) > .9*path.step:
        columns = cuts(path, s0, s1)[1:-1]
    lines = []
    for s in columns:
        n = max(2, ceil((high(s)-low(s))/reach(s, (low(s)+high(s))/2)))
        line = [(s, low(s)), *((s, low(s)+(high(s)-low(s))*i/n) for i in range(1, n)), (s, high(s))]
        line = [p for i, p in enumerate(line) if i in (0, n) or inside(p, rings)]
        for a, b in zip(line, line[1:]):
            if inside(mix(a, b, .5), rings) and all(p in ring or inside(p, rings) for p in (a, b)):
                lines.append([a, b])
    box = min(p[0] for p in ring), max(p[0] for p in ring), min(p[1] for p in ring), max(p[1] for p in ring)
    fit = finer(field, cell, box, adapt) if adapt and not match else cell
    points, tris, rim = mesh(rings, fit, seed, grain, *((getattr(field, "edges", ()), getattr(field, "bands", ())) if not match else ((), ())), lines)
    swell = mottle(seed+90, 1.8, 1.8, 2)
    out = [0. if i < rim else lift+relief*clip(.5+.5*swell(*p)) for i, p in enumerate(points)]
    if lift:
        # A face with three rim points would lie on the layer behind, so it gets a raised middle.
        flat, tris = [t for t in tris if max(t) < rim], [t for t in tris if max(t) >= rim]
        for t in flat:
            points.append(middle([points[i] for i in t]))
            out.append(lift)
            tris += [(t[i], t[(i+1) % 3], len(points)-1) for i in range(3)]
    sheet = tint([[points[i] for i in t] for t in tris], ramp, field, seed, grit, match, calm)
    place = [path.xyz(p[0], d+o-lean*(p[1]-z), p[1]) for p, o in zip(points, out)]
    for t, f in zip(tris, sheet):
        part.face(f[3], *(place[i] for i in t))
    return sheet


def skins(parts, name, path, z0, z1, ramp, field, cells=(4.5, 1.8, .35), **more):
    """The same wall face for the far, middle and near levels, each just in front of the last and equal in average colour."""
    near = skin(parts.near(name), path, z0, z1, ramp, field, cell=cells[2], lift=.01, relief=.004, **more)
    more.update(grit=0., grain=.45, match=near)
    mid = skin(parts.mid(name), path, z0, z1, ramp, field, cell=cells[1], lift=.005, calm=.45, **more)
    return skin(parts.far(name), path, z0, z1, ramp, field, cell=cells[0], calm=.7, **more), mid, near


# Floors.
def floors(parts, name, polygon, z, ramp, field, holes=(), cells=(9., 3., .7), match=None, **more):
    """A mottled floor for the three levels, equal in average colour. With `match`, a finer Sheet, only far and mid."""
    near = match or ground(parts.near(name), polygon, z, ramp, field, holes, cells[2], lift=.01, **more)
    more.update(grit=0., match=near)
    mid = ground(parts.mid(name), polygon, z, ramp, field, holes, cells[1], lift=.005, calm=.45, **more)
    return ground(parts.far(name), polygon, z, ramp, field, holes, cells[0], calm=.7, **more), mid, near


def ground(part, polygon, z, ramp, field, holes=(), cell=.7, lift=0., relief=0., seed=1, grain=1., tilt=0., adapt=.3, grit=.015,
          match=None, calm=0.):
    """Floor of concrete, earth or lime on a plan outline with holes. `z` is a height or a function of (x, y)."""
    rings = [plan(r) for r in (polygon, *holes)]
    box = min(p[0] for p in rings[0]), max(p[0] for p in rings[0]), min(p[1] for p in rings[0]), max(p[1] for p in rings[0])
    fit = finer(field, cell, box, adapt) if adapt and not match else cell
    guides = ((), ()) if match else (getattr(field, "edges", ()), getattr(field, "bands", ()))
    points, tris, rim = mesh(rings, fit, seed, grain, *guides, tilt=tilt)
    swell = mottle(seed+90, 1.8, 1.8, 2)
    place = [(*p, (z(*p) if callable(z) else z)+lift+(relief*clip(.5+.5*swell(*p)) if i >= rim else 0)) for i, p in enumerate(points)]
    out = tint([[points[i] for i in t] for t in tris], ramp, field, seed, grit, match, calm)
    for t, f in zip(tris, out):
        part.face(f[3], *(place[i] for i in t))
    return out


def plan(ring):
    """Anticlockwise outline as tuples without repeated points."""
    ring = [tuple(map(float, p[:2])) for p in ring]
    ring = [p for i, p in enumerate(ring) if dist(p, ring[i-1]) > 1e-4]
    return ring if sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(ring, ring[1:]+ring[:1])) > 0 else ring[::-1]


class Region:
    """Plan outline with holes that cuts small pieces to shape."""
    def __init__(self, rings):
        self.rings, self.bins = rings, {}
        for r in rings:
            for a, b in zip(r, r[1:]+r[:1]):
                n = ceil(dist(a, b)/.4)
                for q in {(floor(x)+i, floor(y)+j) for x, y in (mix(a, b, k/n) for k in range(n+1)) for i in (-1, 0, 1) for j in (-1, 0, 1)}:
                    self.bins.setdefault(q, []).append((a, b))

    def cut(self, ring):
        """The parts of a small convex ring that lie inside, as rings."""
        o, near = ring[0], {}
        for x, y in ring:
            near.update(dict.fromkeys(self.bins.get((floor(x), floor(y)), ())))
        cross = [c for c in (clipped(a, b, ring) for a, b in near) if c]
        if not cross:
            return [ring] if inside(middle(ring), self.rings) else []
        points = [(x-o[0], y-o[1]) for x, y in (*ring, *(p for c in cross for p in c))]
        n = len(ring)
        links = [(i, (i+1) % n) for i in range(n)]+[(n+2*i, n+2*i+1) for i in range(len(cross))]
        verts, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in points], links, [], 0, 1e-5, False)
        out = []
        for f in faces:
            t = [(verts[i][0]+o[0], verts[i][1]+o[1]) for i in f]
            t = t if size(*t) > 0 else t[::-1]
            if size(*t) > 5e-5 and inside(middle(t), self.rings):
                out.append(t)
        return out


def clipped(a, b, ring):
    """The part of segment ab inside an anticlockwise convex ring."""
    t0, t1 = 0., 1.
    for p, q in zip(ring, ring[1:]+ring[:1]):
        u, v = size(p, q, a), size(p, q, b)
        if u < 0 and v < 0 or abs(u-v) < 1e-12 and u <= 0:
            return None
        if u < 0:
            t0 = max(t0, u/(u-v))
        elif v < 0:
            t1 = min(t1, u/(u-v))
    if (t1-t0)*dist(a, b) > 1e-4:
        return mix(a, b, t0), mix(a, b, t1)


def bond(pattern, long, wide, box):
    """Lower left corner, length along x and length along y of every brick in a box."""
    x0, x1, y0, y1 = box
    if pattern == "running":
        for j in range(floor(y0/wide), ceil(y1/wide)):
            for i in range(floor(x0/long)-1, ceil(x1/long)):
                yield (i+.5*(j % 2))*long, j*wide, long, wide
        return
    w = long/2
    for i in range(floor(x0/w)-1, ceil(x1/w)):
        for j in range(floor(y0/w)-1, ceil(y1/w)):
            if (i-j) % 4 in (0, 3):
                yield (i*w, j*w, long, w) if (i-j) % 4 == 0 else (i*w, j*w, w, long)


def brick(part, polygon, z=0., pattern="herringbone", ramp=None, field=None, holes=(), size=(.4, .2), joint=.013, angle=0., seed=1,
          lift=.017, where=None, odd=.1, vary=.05, scale=2.6):
    """Brick paving cut to a plan outline with holes, on a bed that shows in the joints. Returns its Sheet, joints included.

    Bricks lie one by one where `where(x, y)` holds, or everywhere. The rest gets pieces `scale` times as large in closer
    tones, with joints and the same average colour. A share `odd` of the bricks is plum, black or orange.
    """
    ramp, rng, region, out = ramp or BRICK, random.Random(seed), Region([plan(r) for r in (polygon, *holes)]), Sheet()
    field, walk = field or paving(seed)[1], where or (lambda x, y: True)
    pick, c, s = painter(ramp), cos(radians(angle)), sin(radians(angle))
    sand = coats((JOINT, lambda x, y, n=mottle(seed+3, 2.5, 2.5, 2): .42+.3*n(x, y)))
    ground(part, polygon, z+lift-.008, JOINT, sand, holes, 3., seed=seed)
    turned = [(c*x+s*y, c*y-s*x) for x, y in region.rings[0]]
    box = min(p[0] for p in turned), max(p[0] for p in turned), min(p[1] for p in turned), max(p[1] for p in turned)
    at = lambda x, y: (c*x-s*y, s*x+c*y)
    seen = lambda size, joint: 1-(size[0]-joint)*(size[1]-joint)/size[0]/size[1]
    broad = size[0]*scale, size[1]*scale
    few, many, owe = seen(broad, 1.4*joint), seen(size, joint), [0., 0., 0.]  # share of the floor that is joint

    def fired(p):
        """Colour of one brick."""
        f = 1+vary*rng.gauss(0, 1)
        v = [x*f for x in field(*p)]
        if rng.random() < odd:
            v = mix(v, ramp(rng.choice((.05, .62, .72, .82))), rng.uniform(.4, .85))
        return v

    def several(p):
        """Colour of one large piece: what the bricks and joints in its place would average."""
        nonlocal owe
        got, f = [fired(p) for _ in range(round(scale*scale))], 1+vary*rng.gauss(0, 1)
        v = [f*(sum(g)/len(got)*(1-many)+(many-few)*j)/(1-few) for g, j in zip(zip(*got), sand(*p))]
        rgb = pick([max(0., x+clip(o, -.04, .04)) for x, o in zip(v, owe)])[1]
        owe = [o+x-y for o, x, y in zip(owe, v, rgb)]
        return rgb

    def lay(x, y, a, b, joint, h, colour, share):
        """One piece with slightly uneven corners."""
        n = lambda: joint*(.5+rng.uniform(-.25, .25))
        ring = [at(*q) for q in ((x+n(), y+n()), (x+a-n(), y+n()), (x+a-n(), y+b-n()), (x+n(), y+b-n()))]
        got, m = region.cut(ring), middle(ring)
        if got:
            name, rgb = pick(colour(m))
            for r in got:
                part.face(name, *((*p, z+h) for p in r))
                out.append((r, area(r), rgb, name))
                out.append((r, area(r)*share/(1-share), sand(*m), "joint"))

    for x, y, a, b in bond(pattern, *broad, box):
        if not all(walk(*at(x+u*a, y+v*b)) for u, v in ((0, 0), (1, 0), (0, 1), (1, 1), (.5, .5))):
            lay(x, y, a, b, 1.4*joint, lift-.004, several, few)
    for x, y, a, b in bond(pattern, *size, box):
        if walk(*at(x+a/2, y+b/2)):
            lay(x, y, a, b, joint, lift, fired, many)
    return out


def area(ring):
    return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(ring, ring[1:]+ring[:1]))/2


# Rock.
def rock(part, outline, high, shore=None, ramp=None, field=None, holes=(), cell=.9, bed=.26, strike=-28., foot=0., drop=0., seed=1, lift=0.,
         wet=.45, match=None):
    """Layered shelves with broken edges, darker towards the water. Returns the Sheet of their tops.

    `high` is the rough height above `foot` as a function of (x, y), or a number reached 6 m from the `shore`, an open
    line of points. Without `shore` the whole outline counts. Let the height fall to 0 at the water, or a cliff shows.
    Beds are `bed` thick and run along `strike` degrees. `drop` lowers a lighter level under the finer one.
    """
    rings = [plan(r) for r in (outline, *holes)]
    ramp = ramp or ROCK
    c, s = cos(radians(strike)), sin(radians(strike))
    long, short, grain, dip = mottle(seed, 5., 1.7, 2), mottle(seed+5, 1.5, .8, 2), mottle(seed+9, 2.2, .6, 2), mottle(seed+12, 2.5, 2.5, 1)
    turn = lambda x, y: (c*x+s*y, c*y-s*x)
    coast = shore or [*rings[0], rings[0][0]]
    rise = high if callable(high) else lambda x, y: high*min(1., min(away((x, y), a, b) for a, b in zip(coast, coast[1:]))/6)

    def beds(x, y):
        """Height in beds before it is cut into steps."""
        q = turn(x, y)
        h = rise(x, y)
        return h/bed+clip(h/bed)*(.9*long(*q)+.55*short(*q))

    def tone(x, y):
        q = turn(x, y)
        return .3+.13*grain(*q)+.07*long(*q)+wet*clip(1-beds(x, y)*bed/.7)
    field = field or coats((ramp, tone))
    points, tris, _ = mesh(rings, cell, seed, 2.2, [lambda x, y: (lambda u: (u-max(1, round(u)))*1.5)(beds(x, y)-drop)], tilt=strike-90, trace=.5)
    # A large face takes the lowest bed it covers, or its far end would stand over the finer shelves.
    under = (lambda t: across(t, .5)) if drop else (lambda t: [middle(t)])
    steps = [max(0, floor(min(beds(*p) for p in under([points[i] for i in t]))-drop)) for t in tris]
    top = lambda i, k: (*points[i], foot+lift+(bed*(k+.16*dip(points[i][0]+9*k, points[i][1])) if k else 0.))
    tops = tint([[points[i] for i in t] for t in tris], ramp, field, seed, 0. if match else .05, match)
    sides, pick, rng = {}, painter(ramp), random.Random(seed+1)
    for t, k, f in zip(tris, steps, tops):
        part.face(f[3], *(top(i, k) for i in t))
        for i, j in zip(t, t[1:]+t[:1]):
            sides[i, j] = k, f[2]
    for (i, j), (k, rgb) in sides.items():
        # Broken faces are darker than the tops, and every bed has its own shade.
        for n in range(sides.get((j, i), (0,))[0], k):
            shade = .5+.28*spot(n, 3, seed)+.1*rng.random()
            part.face(pick([v*shade for v in rgb])[0], top(i, n), top(j, n), top(j, n+1), top(i, n+1))
    return tops


def rocks(parts, name, outline, high, cells=(6., 2.4, .9), **more):
    """The same shelves for the three levels. The lighter ones lie one bed lower, so they never cut through."""
    near = rock(parts.near(name), outline, high, cell=cells[2], lift=.012, **more)
    mid = rock(parts.mid(name), outline, high, cell=cells[1], drop=1., lift=.006, match=near, **more)
    return rock(parts.far(name), outline, high, cell=cells[0], drop=2., match=near, **more), mid, near


def across(t, step):
    """Points over a triangle, about `step` apart, corners included."""
    a, b, c = t
    n = ceil(max(dist(a, b), dist(b, c), dist(c, a))/step)
    return [tuple((x*i+y*j+z*(n-i-j))/n for x, y, z in zip(a, b, c)) for i in range(n+1) for j in range(n+1-i)]


def away(p, a, b):
    """Distance from p to segment ab."""
    x, y = b[0]-a[0], b[1]-a[1]
    t = clip(((p[0]-a[0])*x+(p[1]-a[1])*y)/(x*x+y*y))
    return hypot(p[0]-a[0]-t*x, p[1]-a[1]-t*y)


# Edges.
def chipped(edge, depth=.02, every=.35, seed=1, side=(0., -1.), width=(.03, .14)):
    """An edge with small nicks towards `side`, about one every `every` metres. Its own points stay in place."""
    rng, out = random.Random(seed), [tuple(edge[0])]
    for a, b in zip(edge, edge[1:]):
        length = dist(a, b)
        s = every*rng.uniform(.2, 1.2)
        while True:
            w = rng.uniform(*width)
            if s+w > length-.02:
                break
            deep = depth*rng.uniform(.35, 1.)
            for t, d in ((0, 0), (rng.uniform(.15, .4), deep), (rng.uniform(.55, .85), deep*rng.uniform(.4, 1.)), (1, 0)):
                p = mix(a, b, (s+w*t)/length)
                out.append(tuple(x+v*d for x, v in zip(p, side)))
            s += w+every*rng.uniform(.4, 1.6)
        out.append(tuple(b))
    return out


def nosing(part, path, s0, s1, z, front, back, ramp, field, bare, d=0., depth=.02, every=.35, seed=1):
    """Worn edge of a coping or step: a strip `front` high, one `back` deep and chips that show `bare`, a tone from 0 to 1."""
    from bovedas_kit import cuts
    pick, raw = painter(ramp), (ramp[-1] if isinstance(ramp, tuple) else ramp)
    k = cuts(path, s0, s1)
    row = chipped([(s, 0.) for s in k], depth, every, seed, (0., 1.))
    lip, top = [path.xyz(s, d, z-c) for s, c in row], [path.xyz(s, d-1.3*c, z) for s, c in row]
    for i, (a, b) in enumerate(zip(row, row[1:])):
        j = i+1
        shade = lambda h: pick([sum(v)/3 for v in zip(*(field(a[0]+(b[0]-a[0])*t, h) for t in (.15, .5, .85)))])[0]
        part.face(shade(z-front/2), path.xyz(a[0], d, z-front), path.xyz(b[0], d, z-front), lip[j], lip[i])
        part.face(shade(z+back/2), top[i], top[j], path.xyz(b[0], d-back, z), path.xyz(a[0], d-back, z))
        if a[1] or b[1]:
            part.face(raw.tone(bare), *dict.fromkeys((lip[i], lip[j], top[j], top[i])))


def toner(ramp, field, seed=1, grit=.03):
    """Function from two coordinates to a tone, for faces that a module draws itself: marble, bronze, steps."""
    pick, rng = painter(ramp), random.Random(seed)
    return lambda x, y: pick([v*(1+grit*rng.gauss(0, 1)) for v in field(x, y)])[0]


# Finishes. Each returns (ramps, field), ready for skins(parts, name, path, z0, z1, *plaster(...)).
def plaster(seed, z0, z1, lime=None, pink=(), gold=(), wet=(), north=lambda s: 0.):
    """Old ochre wall between z0 and z1: dull wash, pink undercoat, scraps of bright paint, bare lime and black water.

    `lime`, `pink` and `gold` are ellipses (s, z, rs, rz), `wet` lists long runs as (s, width, length).
    Without `lime` a broken band lies below the top. `north` darkens a stretch, from 0 to 1.
    """
    big, streak, cloud = mottle(seed, .7, 1.3, 2), mottle(seed+2, .3, 2.6, 1), mottle(seed+6, 3.2, 2.2, 1)
    bare, under, paint = lost(seed+8, lime or (), rough=.85), lost(seed+18, pink, rough=.9), lost(seed+28, gold, rough=.95)
    if lime is None:
        scraps = mottle(seed+9, 2.4, .7, 2)
        bare = lambda s, z: .45-abs(z1-z-.95)/.7+1.1*scraps(s, z)
    halo = lambda s, z: max(bare(s, z)+.38+.4*big(s*2, z), under(s, z))
    scrap = lambda s, z: max(paint(s, z), .75-(z1-z)/.32+.9*big(s*1.7, z), 1.1*cloud(s*1.7, z*2)-.95+.35*north(s)+.4*big(s*2, z))
    water, rain = runs(seed+38, z1, 1.3, .1, .4, wet), runs(seed+42, z1, 3.2, .17, .5)
    return (PLASTER, PINK, GOLD), coats(
        (PLASTER, lambda s, z: .47+.1*north(s)+.15*big(s, z)+.09*streak(s, z)+.09*cloud(s, z)),
        (cover(halo, .25, .85), PINK, lambda s, z: .3+.2*big(s, z)), (cover(scrap, .2, .9), GOLD, lambda s, z: .3+.3*big(s, z)),
        (cover(bare, .16), PLASTER, lambda s, z: .1+.05*cloud(s*2, z*2)), (lambda s, z: (.2+.55*north(s))*rain(s, z), PLASTER, .82),
        (water, PLASTER, .93), (moss(seed+48, z0, .4), PLASTER, .82))


def parapet(seed, z1, warm=lambda s: 0.):
    """Wall above a cornice: grey and black streaks under the coping at z1 with some ochre left, more where `warm`."""
    fine, slow = mottle(seed, .25, 1.6, 2), mottle(seed+2, 2.4, 9., 1)
    wide, thin = runs(seed+4, z1, 1.8, .4, .7), runs(seed+7, z1, 1.2, .13, .6)
    left = lambda s, z: .8*slow(s*1.4, z)-.6+.9*warm(s)+.4*fine(s, z)
    return (PLASTER, GOLD, SEA), coats(
        (PLASTER, lambda s, z: .56+.1*fine(s, z)+.1*slow(s, z)-.12*warm(s)), (cover(left, .3, .75), GOLD, .22),
        (lambda s, z: wide(s, z)*(.8-.5*warm(s)), SEA, .55), (thin, SEA, lambda s, z: .76+.1*fine(s, z)))


def whitewash(seed, z0, z1, age=.5, wet=(), bare=()):
    """White paint: thin grey runs below the coping, dirt at the foot, and render where the paint has gone."""
    big, slow, scraps = mottle(seed, 2.2, 1.5, 2), mottle(seed+3, 5., 3., 1), mottle(seed+17, 1.1, .6, 2)
    water, gone = runs(seed+5, z1, 1., .2, .15+.3*age, wet), lost(seed+8, bare, rough=.9)
    dirt, green = foot(z0, .5, 1.2), moss(seed+13, z0, .22)
    low = lambda s, z: max(gone(s, z), 1.1*scraps(s, z)-1.35+.8*age-(z-z0)/.9)
    return (WHITE, MOSS), coats(
        (WHITE, lambda s, z: .03+.07*age+.06*age*big(s, z)+.02*slow(s, z)+.24*age*dirt(s, z)*(1+.7*big(s, z))),
        (cover(low, .25), WHITE, lambda s, z: .4+.08*big(s, z)), (lambda s, z: .6*age*water(s, z), WHITE, .5),
        (lambda s, z: .6*age*green(s, z), MOSS, .6))


def seaface(seed, z0, z1, holes=(), pale=(), salt=1.2):
    """Brown-black render above the sea: pale salt low down, scoured plaster round black holes, long runs."""
    big, streak, slow = mottle(seed, .9, 2.4, 2), mottle(seed+2, .28, 2.6, 1), mottle(seed+4, 5., 3., 1)
    worn, hole = lost(seed+6, pale, rough=1.), lost(seed+16, holes, rough=1.1)
    line, dark, light = tide(z0+salt, salt, seed+22, .3), runs(seed+25, z1, 3., .16, .5), runs(seed+31, z1, 3.4, .1, .3)
    return SEA, coats(
        (SEA, lambda s, z: .47+.09*big(s, z)+.07*streak(s, z)+.07*slow(s, z)-.2*line(s, z)),
        (lambda s, z: .7*dark(s, z), SEA, .72), (cover(worn, .35, .8), SEA, lambda s, z: .22+.16*streak(s*1.3, z)+.06*big(s, z)),
        (lambda s, z: .5*light(s, z), SEA, .15), (cover(hole, .14), SEA, .97))


def paving(seed):
    """Worn brick, a little darker and paler from place to place."""
    slow, damp = mottle(seed, 6., 4., 2), mottle(seed+4, 1.6, 1.6, 2)
    return BRICK, coats((BRICK, lambda x, y: .3+.05*slow(x, y)+.05*damp(x, y)))


def concrete(seed, stains=()):
    """Deck or court: cloudy grey with damp stains, ellipses (x, y, rx, ry), and moss where it stays wet."""
    big, slow, wet = mottle(seed, 1.2, 1.2, 2), mottle(seed+3, 5., 5., 2), lost(seed+6, stains, .32, 1.8, 1.8, .7)
    green = mottle(seed+15, 2.2, 2.2, 2)
    return (DECK, MOSS), coats((DECK, lambda x, y: .36+.07*big(x, y)+.09*slow(x, y)), (cover(wet, .5, .7), DECK, lambda x, y: .66+.08*big(x, y)),
                               (lambda x, y: .5*clip(green(x, y)*1.6-.9), MOSS, .6))


def marble(seed, z0, height=.5):
    """Weathered marble, grey in the folds and dirty at the foot."""
    big, vein, dirt = mottle(seed, .35, .6, 2), mottle(seed+3, .09, .7, 1), foot(z0, height)
    return MARBLE, coats((MARBLE, lambda s, z: .22+.12*big(s, z)+.05*vein(s, z)+.35*dirt(s, z)))


def bronze(seed):
    """Dark bronze with green on the parts that rain reaches. The second coordinate is height."""
    big, run = mottle(seed, .3, .5, 2), mottle(seed+3, .06, .5, 1)
    return BRONZE, coats((BRONZE, lambda s, z: .58+.2*big(s, z)+.14*run(s, z)))
