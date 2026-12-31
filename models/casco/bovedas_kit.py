"""Shared masonry, lamps and planting for the Plaza de Francia scenes.

Walls are described along a path. `s` runs along it, `d` is the distance out
to the right of travel, towards the viewer, and `z` is up. Every shape is our
own estimate. No photograph, texture or traced outline is used.
"""
# SPDX-License-Identifier: CC0-1.0
from dataclasses import dataclass
from math import atan2, ceil, cos, degrees, dist, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path
import importlib.util
import random

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("point", HERE.parent/"skyline"/"point.py")
host = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(host)
Part = host.Part

# name: (finish group, sRGB). Every export carries exactly these four groups.
PAINT = {
    "White": ("Paint", "f3f1ea"), "White shade": ("Paint", "dcdad2"),
    "White stain": ("Paint", "c9c6bb"), "Joint": ("Concrete", "b9b6ac"),
    "Coping": ("Paint", "f7f5ef"), "Ceiling": ("Paint", "e4e2d6"),
    "Ochre": ("Concrete", "c9a457"), "Ochre light": ("Concrete", "d8bd7d"),
    "Ochre deep": ("Concrete", "c08a35"), "Olive stain": ("Concrete", "8d8460"),
    "Grey stain": ("Concrete", "aeaba0"), "Pink stain": ("Concrete", "cfa88a"),
    "Soot": ("Concrete", "57534a"), "Moss": ("Concrete", "6f7350"),
    "Stone red": ("Concrete", "7d4438"), "Stone plum": ("Concrete", "6a4a49"),
    "Stone tan": ("Concrete", "a07a58"), "Stone grey": ("Concrete", "7b7069"),
    "Stone dark": ("Concrete", "4d4642"), "Mortar": ("Concrete", "cfc6b4"),
    "Brick": ("Concrete", "a5553f"), "Brick light": ("Concrete", "b8684d"),
    "Brick dark": ("Concrete", "8a4434"), "Brick joint": ("Concrete", "77402f"),
    "Paving": ("Concrete", "b9b3a4"), "Paving light": ("Concrete", "cbc6b8"),
    "Paving dark": ("Concrete", "9c978a"), "Tread": ("Concrete", "8f897d"),
    "Seawall": ("Concrete", "77736a"), "Seawall light": ("Concrete", "9a958a"),
    "Seawall dark": ("Concrete", "4c4a45"), "Rock": ("Concrete", "7a5a48"),
    "Rock light": ("Concrete", "94705a"), "Rock dark": ("Concrete", "51403a"),
    "Rock wet": ("Concrete", "3c3532"), "Marble": ("Paint", "d9d2c6"),
    "Plaque": ("Concrete", "b9a582"), "Plaque dark": ("Metal", "3a3d3b"),
    "Iron": ("Metal", "20262a"), "Iron light": ("Metal", "3a444a"),
    "Green iron": ("Metal", "2c4a42"), "Bronze": ("Metal", "3d4a45"),
    "Lantern": ("Glass", "f2e6c2"), "Glass dark": ("Glass", "1d2428"),
    "Glass blue": ("Glass", "39586b"), "Door": ("Concrete", "8a4f31"),
    "Door light": ("Concrete", "a26641"), "Door dark": ("Concrete", "62381f"),
    "Slat": ("Concrete", "9a4a2a"), "Bark": ("Concrete", "6b5746"),
    "Bark light": ("Concrete", "8d7965"), "Leaf": ("Paint", "3f7a3a"),
    "Leaf light": ("Paint", "6aa348"), "Leaf dark": ("Paint", "285a2e"),
    "Leaf lime": ("Paint", "8fbb52"), "Lawn": ("Paint", "7ca650"),
    "Lawn dry": ("Paint", "b7a565"), "Soil": ("Concrete", "6e5440"),
    "Flower red": ("Paint", "d8432e"), "Flower orange": ("Paint", "ee7b34"),
    "Flower pink": ("Paint", "d84a93"), "Flower white": ("Paint", "f6eef0"),
    "Terracotta": ("Concrete", "b5633f"), "Canvas": ("Paint", "1f3f5e"),
    "Canvas green": ("Paint", "1f5b48"), "Canvas blue": ("Paint", "2b62b0"),
    "Awning": ("Paint", "233a78"), "Roof tile": ("Concrete", "bb5a3a"),
    "Roof tile dark": ("Concrete", "95452e"), "Roof grey": ("Concrete", "c4c4bd"),
    "Shutter": ("Paint", "3f7f8c"), "Blue door": ("Paint", "2d5ba3"),
    "Terrace": ("Concrete", "8a8378"), "Marble tan": ("Paint", "c9b78f"),
    "Brick edge": ("Concrete", "6b2f28"), "Brick worn": ("Concrete", "97503d"),
    "Brick blue": ("Concrete", "6d6c78"), "Riser": ("Concrete", "3a352c"),
    "Seawall brown": ("Concrete", "5b5045"), "Rock rust": ("Concrete", "8a5230"),
    "Sand": ("Concrete", "c9b89c"), "Granite": ("Concrete", "b3aea6"),
    "Ochre dull": ("Concrete", "a48b62"), "Ochre grey": ("Concrete", "978d6f"),
    "Lime grey": ("Concrete", "c2c1bd"), "Mustard": ("Concrete", "c79a35"),
    "Clay orange": ("Concrete", "d8834f"), "Timber old": ("Concrete", "81685a"),
    "Timber black": ("Concrete", "2b2826"), "Canopy navy": ("Paint", "1c1f45"),
    "Awning navy": ("Paint", "1b2a52"), "Tarpaulin": ("Paint", "8fa3b5"),
    "Mint": ("Paint", "9cc7b0"), "Aqua metal": ("Metal", "7fa39b"),
    "Flower yellow": ("Paint", "e8c23a"), "Lawn dark": ("Paint", "5d8a3f"),
    "Kerb yellow": ("Paint", "e3b51c"), "Step paint": ("Paint", "7f8280"),
    "Trim grey": ("Paint", "c4c4bb"),
}


def mix(a, b, t):
    return tuple(x+(y-x)*t for x, y in zip(a, b))


def turn(angle):
    """Unit vector for a compass-free plan angle in degrees, 0 is east."""
    return cos(radians(angle)), sin(radians(angle))


class Line:
    """Straight path. Right of travel faces the viewer."""
    def __init__(self, a, b):
        self.a, self.b, self.length = a, b, dist(a, b)
        self.u = (b[0]-a[0])/self.length, (b[1]-a[1])/self.length
        self.n = self.u[1], -self.u[0]
        self.step = 1e9

    def xy(self, s, d=0.):
        return (self.a[0]+self.u[0]*s+self.n[0]*d, self.a[1]+self.u[1]*s+self.n[1]*d)

    def xyz(self, s, d, z):
        return (*self.xy(s, d), z)

    def normal(self, s=0):
        return self.n


class Arc:
    """Circular path in degrees. Clockwise faces the centre, anticlockwise faces out."""
    def __init__(self, centre, r, start, end, step=.62):
        self.c, self.r, self.a0, self.a1, self.step = centre, r, start, end, step
        self.length = abs(radians(end-start))*r
        self.out = 1 if end > start else -1

    def angle(self, s):
        return self.a0+(self.a1-self.a0)*s/self.length

    def xy(self, s, d=0.):
        x, y = turn(self.angle(s))
        r = self.r+self.out*d
        return self.c[0]+x*r, self.c[1]+y*r

    def xyz(self, s, d, z):
        return (*self.xy(s, d), z)

    def normal(self, s=0):
        x, y = turn(self.angle(s))
        return x*self.out, y*self.out


class Chain:
    """Polyline path with mitred offsets."""
    def __init__(self, points, step=1e9):
        self.p, self.step = points, step
        self.k = [0.]
        for a, b in zip(points, points[1:]):
            self.k.append(self.k[-1]+dist(a, b))
        self.length = self.k[-1]
        seg = [Line(a, b).n for a, b in zip(points, points[1:])]
        self.m = []
        for i in range(len(points)):
            a, b = seg[max(0, i-1)], seg[min(i, len(seg)-1)]
            x, y = a[0]+b[0], a[1]+b[1]
            f = 2/(x*x+y*y) if x*x+y*y > .5 else 1
            self.m.append((x*f, y*f))

    def xy(self, s, d=0.):
        i = 0
        while i < len(self.k)-2 and s > self.k[i+1]:
            i += 1
        t = (s-self.k[i])/(self.k[i+1]-self.k[i])
        p, m = mix(self.p[i], self.p[i+1], t), mix(self.m[i], self.m[i+1], t)
        return p[0]+m[0]*d, p[1]+m[1]*d

    def xyz(self, s, d, z):
        return (*self.xy(s, d), z)

    def normal(self, s=0):
        a, b = self.xy(s, 0), self.xy(s, 1)
        r = dist(a, b)
        return (b[0]-a[0])/r, (b[1]-a[1])/r


def cuts(path, s0, s1, extra=()):
    """Stations along a path, close enough for its curvature. A level given as a function of s bends
    only at stations, so pass its break points in `extra`, here and in the shapes below."""
    k = {s0, s1, *(x for x in extra if s0 < x < s1), *(x for x in getattr(path, "k", ()) if s0 < x < s1)}
    k = sorted(k)
    k = [k[0]]+[b for a, b in zip(k, k[1:]) if b-a > 1e-5]
    out = [k[0]]
    for a, b in zip(k, k[1:]):
        n = max(1, ceil((b-a)/path.step-1e-6))
        out += [a+(b-a)*(i+1)/n for i in range(n)]
    return out


def level(z, s):
    return z(s) if callable(z) else z


def tips(ends, s0, s1):
    """End stations to close, and whether the face turns. `ends` is True, False, "start" or "end"."""
    return [(s, turned) for s, turned, name in ((s0, False, "start"), (s1, True, "end")) if ends in (True, name)]


@dataclass
class Opening:
    """Door or arch. `s` centre, `w` clear width, `z` foot, `spring`, `rise`."""
    s: float
    w: float
    z: float
    spring: float
    rise: float
    n: int = 10

    def top(self, x):
        x = max(-self.w/2, min(self.w/2, x-self.s))
        if self.rise <= 0:
            return self.spring
        r = (self.w**2/4+self.rise**2)/(2*self.rise)
        return self.spring+sqrt(max(0, r*r-x*x))-(r-self.rise)

    def stations(self):
        # Even angles keep the arch round at the springing.
        return [self.s-self.w/2*cos(pi*i/self.n) for i in range(self.n+1)] if self.rise > 0 \
            else [self.s-self.w/2, self.s+self.w/2]

    def outline(self):
        a, b = self.s-self.w/2, self.s+self.w/2
        return [(a, self.z)]+[(x, self.top(x)) for x in self.stations()]+[(b, self.z)]


def quad(part, mat, path, s0, s1, z0, z1, d=0., extra=()):
    for a, b in zip(k := cuts(path, s0, s1, extra), k[1:]):
        part.face(mat, path.xyz(a, d, level(z0, a)), path.xyz(b, d, level(z0, b)),
                  path.xyz(b, d, level(z1, b)), path.xyz(a, d, level(z1, a)))


def slab(part, mat, path, s0, s1, z0, z1, d0, d1, top=None, back=True, ends=True, bottom=True, extra=()):
    """Closed box that follows a path. z0 and z1 may be functions of s. Of two slabs that meet end to
    end, close one with ends="start" and the other with ends="end", so that they share no face."""
    assert d1 > d0 and s1 > s0
    k = cuts(path, s0, s1, extra)
    for a, b in zip(k, k[1:]):
        p = lambda s, d, z: path.xyz(s, d, level(z, s))
        part.face(mat, p(a, d1, z0), p(b, d1, z0), p(b, d1, z1), p(a, d1, z1))
        part.face(top or mat, p(a, d1, z1), p(b, d1, z1), p(b, d0, z1), p(a, d0, z1))
        if back:
            part.face(mat, p(b, d0, z0), p(a, d0, z0), p(a, d0, z1), p(b, d0, z1))
        if bottom:
            part.face(mat, p(a, d0, z0), p(b, d0, z0), p(b, d1, z0), p(a, d1, z0))
    for s, turned in tips(ends, s0, s1):
        f = [path.xyz(s, d0, level(z0, s)), path.xyz(s, d1, level(z0, s)),
             path.xyz(s, d1, level(z1, s)), path.xyz(s, d0, level(z1, s))]
        part.face(mat, *(f[::-1] if turned else f))


def wall(part, mat, path, z0, z1, openings=(), t=.5, s0=0., s1=None, d=0., back=None,
         reveal=None, cap=None, ends=True, extra=()):
    """Wall with real openings and reveals. `back` names the rear finish, or False for none."""
    s1 = path.length if s1 is None else s1
    back = mat if back is None else back
    k = cuts(path, s0, s1, [*extra, *(x for o in openings for x in o.stations())])

    def at(a, b):
        m = (a+b)/2
        return next((o for o in openings if abs(m-o.s) < o.w/2), None)

    def panel(a, b, lo, hi):
        la, lb, ha, hb = level(lo, a), level(lo, b), level(hi, a), level(hi, b)
        if max(ha-la, hb-lb) < 1e-4:
            return
        part.face(mat, path.xyz(a, d, la), path.xyz(b, d, lb), path.xyz(b, d, hb), path.xyz(a, d, ha))
        if back:
            part.face(back, path.xyz(b, d-t, lb), path.xyz(a, d-t, la), path.xyz(a, d-t, ha), path.xyz(b, d-t, hb))

    for a, b in zip(k, k[1:]):
        o = at(a, b)
        if o:
            panel(a, b, o.top, z1)
            part.face(reveal or mat, path.xyz(a, d, o.top(a)), path.xyz(a, d-t, o.top(a)),
                      path.xyz(b, d-t, o.top(b)), path.xyz(b, d, o.top(b)))
            if o.z > level(z0, a)+1e-4:
                panel(a, b, z0, o.z)
                part.face(reveal or mat, path.xyz(a, d, o.z), path.xyz(b, d, o.z),
                          path.xyz(b, d-t, o.z), path.xyz(a, d-t, o.z))
        else:
            panel(a, b, z0, z1)
        part.face(cap or mat, path.xyz(a, d, level(z1, a)), path.xyz(b, d, level(z1, b)),
                  path.xyz(b, d-t, level(z1, b)), path.xyz(a, d-t, level(z1, a)))
    for o in openings:
        a, b = o.s-o.w/2, o.s+o.w/2
        lo = o.z
        part.face(reveal or mat, path.xyz(a, d, lo), path.xyz(a, d-t, lo), path.xyz(a, d-t, o.top(a)), path.xyz(a, d, o.top(a)))
        part.face(reveal or mat, path.xyz(b, d-t, lo), path.xyz(b, d, lo), path.xyz(b, d, o.top(b)), path.xyz(b, d-t, o.top(b)))
    for s, turned in tips(ends, s0, s1):
        f = [path.xyz(s, d-t, level(z0, s)), path.xyz(s, d, level(z0, s)),
             path.xyz(s, d, level(z1, s)), path.xyz(s, d-t, level(z1, s))]
        part.face(mat, *(f[::-1] if turned else f))


def surround(part, mats, path, op, width, proud, jamb=6, arch=7, d=0., gap=.012, foot=None):
    """Cut stones round an opening: jamb blocks each side, then voussoirs. Finishes cycle through mats. jamb=0 leaves the bare ring."""
    c, foot = 0, op.z if foot is None else foot

    def stone(quad4):
        nonlocal c
        m = mats[c % len(mats)]
        c += 1
        front = [path.xyz(s, d+proud, z) for s, z in quad4]
        rear = [path.xyz(s, d-.02, z) for s, z in quad4]
        part.face(m, *front)
        for i in range(4):
            j = (i+1) % 4
            part.face(m, rear[i], rear[j], front[j], front[i])

    h = (op.spring-foot)/max(1, jamb)
    for i in range(jamb):
        z0, z1 = foot+h*i+gap/2, foot+h*(i+1)-gap/2
        for side in (-1, 1):
            grow = width*(1.0 if (i+(side > 0)) % 2 else .82)
            a = op.s+side*op.w/2
            b = a+side*grow
            lo, hi = min(a, b), max(a, b)
            stone([(lo, z0), (hi, z0), (hi, z1), (lo, z1)])
    if op.rise <= 0:
        a, b = op.s-op.w/2-width, op.s+op.w/2+width
        for i in range(arch):
            p, q = a+(b-a)*i/arch+gap/2, a+(b-a)*(i+1)/arch-gap/2
            stone([(p, op.spring), (q, op.spring), (q, op.spring+width), (p, op.spring+width)])
        return
    r = (op.w**2/4+op.rise**2)/(2*op.rise)
    zc = op.spring+op.rise-r
    half = atan2(op.w/2, op.spring-zc)
    out = lambda a, q: (op.s+q*sin(a), zc+q*cos(a))
    for i in range(arch):
        a = -half+2*half*i/arch+gap/2/r
        b = -half+2*half*(i+1)/arch-gap/2/r
        n = 1 if arch > 8 else 2
        for j in range(n):
            p, q = a+(b-a)*j/n, a+(b-a)*(j+1)/n
            c -= j > 0
            stone([out(p, r), out(q, r), out(q, r+width), out(p, r+width)][::-1])


def joints(part, mat, path, z0, z1, course, block=None, openings=(), d=.004, w=.013, s0=0., s1=None, clear=0.):
    """Fine grooves drawn as thin strips: running bond, stopped at openings."""
    s1 = path.length if s1 is None else s1
    n = max(1, round((z1-z0)/course))

    def free(s, z):
        for o in openings:
            if abs(s-o.s) < o.w/2+clear and o.z-.05 < z < o.top(s)+clear:
                return False
        return True

    for i in range(n+1):
        z = z0+(z1-z0)*i/n
        edges = [x for o in openings for x in (o.s-o.w/2-clear, o.s+o.w/2+clear)]
        # Solve where the course line meets each arch, by sampling finely.
        k = sorted({s0, s1, *(e for e in edges if s0 < e < s1),
                    *(o.s-o.w/2-clear+(o.w+2*clear)*j/24 for o in openings for j in range(25)
                      if s0 < o.s-o.w/2-clear+(o.w+2*clear)*j/24 < s1)})
        run = None
        for a, b in zip(k, k[1:]):
            if free((a+b)/2, z):
                run = a if run is None else run
                end = b
            elif run is not None:
                quad(part, mat, path, run, end, z-w/2, z+w/2, d)
                run = None
        if run is not None:
            quad(part, mat, path, run, end, z-w/2, z+w/2, d)
        if block and i < n:
            m = max(1, round((s1-s0)/block))
            for j in range(m+1):
                s = s0+(s1-s0)*(j+(.5 if i % 2 else 0))/m
                if s0+.05 < s < s1-.05 and free(s, z+course/2) and free(s, z+.02) and free(s, z+course-.02):
                    quad(part, mat, path, s-w/2, s+w/2, z, z+(z1-z0)/n, d)


def over(laid, mat, ring, gap=.004):
    """Distance out for a new mark with corners (s, z): the lowest step where it meets no mark of another
    finish, so that no two flicker. `laid` lists the marks so far. Marks of one finish may share a step."""
    (a, b), (lo, hi) = [(min(c), max(c)) for c in zip(*ring)]
    taken = {n for n, m, p, q, u, v in laid if m != mat and a < q and p < b and lo < v and u < hi}
    step = next(n for n in range(len(laid)+1) if n not in taken)
    laid.append((step, mat, a, b, lo, hi))
    return step*gap


def patches(part, mats, path, z0, z1, count, seed, openings=(), d=.006, size=(.35, 1.3), tall=1., clear=.35, s0=.2, s1=None):
    """Irregular flat stains and lost plaster, never below z=0. Patches that overlap sit 4 mm apart."""
    rng, laid = random.Random(seed), []
    s1 = path.length-.2 if s1 is None else s1
    z0, bow = max(0, z0), 0 if isinstance(path, Line) else .01
    made = tries = 0
    while made < count and tries < count*12:
        tries += 1
        s, z = rng.uniform(s0, s1), rng.uniform(z0, z1)
        r = rng.uniform(*size)
        n = rng.choice((6, 7, 8))
        ring = []
        for i in range(n):
            a, f = tau*i/n, rng.uniform(.62, 1.12)
            ring.append((min(s1, max(s0, s+cos(a)*r*f)), min(z1, max(z0, z+sin(a)*r*f*tall))))
        if any(abs(x-o.s) < o.w/2+clear and y < o.top(x)+clear for o in openings for x, y in ring+[(s, z)]):
            continue
        mat = rng.choice(mats)
        off = d+bow+over(laid, mat, ring)
        for (x, y), (u, v) in zip(ring, ring[1:]+ring[:1]):
            part.face(mat, path.xyz(s, off, z), path.xyz(x, off, y), path.xyz(u, off, v))
        made += 1


def streaks(part, mats, path, top, count, seed, d=.009, length=(.4, 2.2), width=(.04, .22), openings=(), s0=.1, s1=None):
    """Dark runs of water below a cornice or coping, never below z=0. `top` may be a function of s."""
    rng, laid = random.Random(seed), []
    s1 = path.length-.3 if s1 is None else s1
    for i in range(count):
        s, w, h = rng.uniform(s0, s1), rng.uniform(*width), rng.uniform(*length)
        if any(abs(s-o.s) < o.w/2+.45 for o in openings):
            h *= .35
        z, mat, tip = level(top, s), rng.choice(mats), s+w*rng.uniform(.3, .6)
        low = max(0, z-h)
        if z-low > .01:
            off = d+over(laid, mat, [(tip, low), (s+w, z), (s, z)])
            part.face(mat, path.xyz(tip, off, low), path.xyz(s+w, off, z), path.xyz(s, off, z))


def lathe(part, mat, p, z, profile, n=8, phase=0., cap=True):
    """Turned shape from (radius, height) pairs above z. A third number under 1 flutes the shape at that
    height: it draws every second edge in by that factor, for an even n. Two finishes alternate on the fluted bands."""
    mats = (mat, mat) if isinstance(mat, str) else mat
    ring = [[(p[0]+r*f*cos(t), p[1]+r*f*sin(t), z+h) for i in range(n) for t, f in [(phase+tau*i/n, flute[0] if flute and i % 2 else 1)]]
            for r, h, *flute in profile]
    for (lo, hi), (a, b) in zip(zip(ring, ring[1:]), zip(profile, profile[1:])):
        for i in range(n):
            j = (i+1) % n
            f = [lo[i], lo[j], hi[j], hi[i]]
            if a[0] < 1e-6:
                f = [lo[i], hi[j], hi[i]]
            elif b[0] < 1e-6:
                f = [lo[i], lo[j], hi[i]]
            part.face(mats[i % 2 if len(a)+len(b) > 4 else 0], *f)
    if cap and profile[-1][0] > 1e-6:
        part.face(mats[0], *ring[-1])


def rod(part, mat, a, b, r, n=4, r2=None, caps=True):
    """Straight bar between two points in space. `caps` closes its ends."""
    r2 = r if r2 is None else r2
    v = [q-p for p, q in zip(a, b)]
    m = sqrt(sum(x*x for x in v))
    v = [x/m for x in v]
    e = (0, 0, 1) if abs(v[2]) < .9 else (1, 0, 0)
    x = [v[1]*e[2]-v[2]*e[1], v[2]*e[0]-v[0]*e[2], v[0]*e[1]-v[1]*e[0]]
    q = sqrt(sum(c*c for c in x))
    x = [c/q for c in x]
    y = [v[1]*x[2]-v[2]*x[1], v[2]*x[0]-v[0]*x[2], v[0]*x[1]-v[1]*x[0]]
    ring = lambda o, s: [tuple(o[k]+s*(cos(tau*(i+.5)/n)*x[k]+sin(tau*(i+.5)/n)*y[k]) for k in range(3)) for i in range(n)]
    lo, hi = ring(a, r), ring(b, r2)
    for i in range(n):
        j = (i+1) % n
        part.face(mat, lo[i], lo[j], hi[j], hi[i])
    if caps:
        part.face(mat, *lo[::-1])
        part.face(mat, *hi)


def tube(part, mat, points, r, side, n=4, r2=None):
    """Open-ended bent bar along points in one plane, with `side` the unit vector across that plane."""
    r2, rings = r if r2 is None else r2, []
    for i, p in enumerate(points):
        a, b = points[max(0, i-1)], points[min(len(points)-1, i+1)]
        v = [(y-x)/dist(a, b) for x, y in zip(a, b)]
        y = v[1]*side[2]-v[2]*side[1], v[2]*side[0]-v[0]*side[2], v[0]*side[1]-v[1]*side[0]
        q = r+(r2-r)*i/(len(points)-1)
        rings.append([tuple(p[k]+q*(cos(tau*(j+.5)/n)*side[k]+sin(tau*(j+.5)/n)*y[k]) for k in range(3)) for j in range(n)])
    for lo, hi in zip(rings, rings[1:]):
        for j in range(n):
            part.face(mat, lo[j], lo[(j+1) % n], hi[(j+1) % n], hi[j])


def box(part, mat, p, angle, size, z0, z1, top=None):
    """Upright box centred on p, turned by angle degrees. size is (along, across)."""
    u = turn(angle)
    v = -u[1], u[0]
    ring = [(p[0]+u[0]*a*size[0]/2+v[0]*b*size[1]/2, p[1]+u[1]*a*size[0]/2+v[1]*b*size[1]/2)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    part.prism(mat, ring, z0, z1, top)


def disc(p, r, n=24, phase=0.):
    return [(p[0]+r*cos(phase+tau*i/n), p[1]+r*sin(phase+tau*i/n)) for i in range(n)]


# Furniture. `far`, `mid` and `near` are Parts whose names carry the prefix.
FLUTED = "Iron", "Iron light"


def body_of(far, mid):
    """Where the full shape of a lamp goes. Only a real far part needs a plain stand-in as well."""
    return far if far.name.startswith(("Mid ", "Near ")) else mid


def lantern(far, near, p, z, scale=1., angle=0., bell=False, mid=None):
    """Lamp head .74 tall with its foot at z. The garden head has six panes, a hipped lid and a beaded spike.
    `bell` gives the round parapet head with a domed lid, two straps and a ball. A far part only gets a
    plain stand-in that stays inside. The shape then goes to `mid`, or to `near` without one."""
    k, a = scale, radians(angle)
    turned = lambda part, mat, profile, n: lathe(part, mat, p, z, [(r*k, h*k) for r, h in profile], n, a, False)
    at = lambda t, r, h: (p[0]+r*k*cos(t), p[1]+r*k*sin(t), z+h*k)
    bar = lambda t, r, points: tube(near, "Iron", [at(t, *q) for q in points], r*k, (-sin(t), cos(t), 0), 3)
    body = body_of(far, mid or near)
    if body is not far:
        turned(far, "Lantern", [(.085, .1), (.145, .385)], 6)
        turned(far, "Iron", [(.174, .428), (0, .62)], 6)
        far.face("Iron", *[at(a-tau*i/6, .174, .428) for i in range(6)])
    if bell:
        turned(body, "Lantern", [(.098, .1), (.158, .385)], 9)
        turned(body, "Iron", [(.162, .385), (.19, .44), (.14, .462), (0, .64)], 9)
        turned(near, "Iron", [(.05, .015), (.108, .108)], 9)
        turned(near, "Iron", [(.16, .383), (.2, .442), (.154, .462), (.142, .515), (.062, .585)], 9)
        turned(near, "Iron", [(.056, .582), (.084, .636), (.018, .662)], 8)
        turned(near, "Iron", [(.014, .655), (.034, .695), (0, .74)], 5)
        for t in (a, a+pi):
            bar(t, .011, [(.04, .01), (.165, .15), (.185, .425)])
        return
    turned(body, "Lantern", [(.105, .08), (.19, .4)], 6)
    turned(body, "Iron", [(.19, .398), (.222, .425), (.122, .53), (0, .63)], 6)
    turned(near, "Iron", [(.04, 0), (.098, .05), (.118, .092)], 6)
    turned(near, "Iron", [(.224, .422), (.224, .44)], 6)
    turned(near, "Iron", [(.05, .55), (.088, .572), (.084, .592), (.024, .622)], 6)
    turned(near, "Iron", [(.018, .615), (.034, .645), (.015, .668), (.025, .688), (0, .74)], 5)
    for i in range(6):
        bar(a+tau*i/6, .012, [(.109, .09), (.193, .405)])


def lamp(far, mid, near, p, z, h=2.7):
    """Cast-iron parapet lamp of total height h: round head, fluted column and bell base."""
    k, body = h/2.7, body_of(far, mid)
    turned = lambda part, profile, n, mat="Iron": lathe(part, mat, p, z, [(r*k, y*k, *f) for r, y, *f in profile], n, 0, False)
    if body is not far:
        turned(far, [(.13, 0), (.042, .44)], 4)
        turned(far, [(.036, .44), (.032, 2.06)], 3)
        turned(far, [(.085, 2.06), (.145, 2.345)], 4, "Lantern")
        turned(far, [(.17, 2.385), (0, 2.58)], 4)
        far.face("Iron", *[(x, y, z+2.385*k) for x, y in disc(p, .17*k, 4)[::-1]])
    turned(body, [(.15, 0), (.046, .42)], 3)
    turned(body, [(.064, .4, .8), (.053, 2.06, .8)], 10, FLUTED)
    lantern(body, near, p, z+1.96*k, k, bell=True)
    turned(near, [(.195, 0), (.195, .095), (.138, .15), (.16, .2), (.102, .285, .86), (.078, .395, .86), (.09, .425), (.06, .45)], 12, FLUTED)


def cluster(far, mid, near, p, z, angle=0., h=4.6, heads=4):
    """Garden lamp of total height h on a white block: ringed column, fluted bell base and scrolled arms."""
    body, foot, top = body_of(far, mid), z+.34, z+h-.8
    turned = lambda part, profile, n, y=foot, mat="Iron": lathe(part, mat, p, y, profile, n, radians(angle), False)
    if body is not far:
        turned(far, [(.15, 0), (.05, .7)], 3)
        turned(far, [(.045, .7), (.035, top-.3-foot)], 3)
    box(body, "White", p, angle, (.62, .62), z-.1, foot)
    turned(body, [(.16, 0), (.08, .6)], 6)
    turned(body, [(.07, .6, .87), (.05, top-.5-foot, .87)], 12, mat=FLUTED)
    turned(near, [(.215, 0), (.215, .085), (.165, .12), (.18, .165), (.11, .28, .87), (.096, .6, .87), (.114, .64), (.114, .71), (.066, .75)], 12, mat=FLUTED)
    turned(near, [(.055, 0), (.076, .03), (.05, .06)], 6, foot+(top-foot)*.55)
    turned(near, [(.05, -.72), (.08, -.68), (.056, -.6), (.105, -.44), (.12, -.26), (.03, -.13), (0, .06)], 6, top)
    for i in range(heads):
        t = radians(angle)+tau*(i+.5)/heads
        side = -sin(t), cos(t), 0
        q = lambda r, y: (p[0]+r*cos(t), p[1]+r*sin(t), top+y)
        c = q(.5, 0)[:2]
        if body is not far:
            lathe(far, "Lantern", c, top, [(.08, .1), (.15, .4)], 3, t, False)
            lathe(far, "Iron", c, top, [(.18, .42), (0, .64)], 3, t, False)
            far.face("Iron", *[(x, y, top+.42) for x, y in disc(c, .18, 3, t)[::-1]])
        lantern(body, near, c, top, 1.08, degrees(t))
        tube(body, "Iron", [q(.06, -.33), q(.24, -.32), q(.41, -.37), q(.49, -.27), q(.5, -.1)], .03, side)
        lathe(near, "Iron", c, top, [(.03, -.16), (.052, -.09), (.032, .01)], 6, t, False)
        tube(near, "Iron", [q(.1, -.38), q(.2, -.4), q(.245, -.46), q(.2, -.505), q(.165, -.465), q(.195, -.45)], .019, side, 3, .012)


def bench(mid, near, p, angle, z, length=1.75, slat="Slat"):
    """Slatted bench with cast ends. Sitters look along angle+90."""
    u = turn(angle)
    v = -u[1], u[0]
    at = lambda a, b, h: (p[0]+u[0]*a+v[0]*b, p[1]+u[1]*a+v[1]*b, z+h)
    for i in range(4):
        b = -.18+.12*i
        rod(mid, slat, at(-length/2, b, .43), at(length/2, b, .43), .045, 4)
    for i in range(3):
        rod(mid, slat, at(-length/2, -.25-.03*i, .56+.13*i), at(length/2, -.25-.03*i, .56+.13*i), .045, 4)
    for a in (-length/2+.12, length/2-.12):
        for b, c in ((at(a, -.2, 0), at(a, -.18, .42)), (at(a, .22, 0), at(a, .2, .42)),
                     (at(a, -.2, .42), at(a, -.33, .9)), (at(a, -.27, .66), at(a, .16, .64)), (at(a, .16, .64), at(a, .22, .42))):
            rod(near, "Iron", b, c, .02, 4)


def blob(part, mats, c, size, rng, rings=4, n=9, rough=.16):
    """Rounded leafy mass. size is (rx, ry, rz)."""
    rows = []
    for i in range(1, rings):
        t = pi*i/rings
        rows.append([(c[0]+size[0]*sin(t)*cos(tau*(j+.5*(i % 2))/n)*rng.uniform(1-rough, 1+rough),
                      c[1]+size[1]*sin(t)*sin(tau*(j+.5*(i % 2))/n)*rng.uniform(1-rough, 1+rough),
                      c[2]-size[2]*cos(t)*rng.uniform(1-rough/2, 1+rough/2)) for j in range(n)])
    lo, hi = (c[0], c[1], c[2]-size[2]), (c[0], c[1], c[2]+size[2])
    for j in range(n):
        k = (j+1) % n
        part.face(mats[0], lo, rows[0][k], rows[0][j])
        for a, b, i in zip(rows, rows[1:], range(rings)):
            m = mats[min(len(mats)-1, 1+(i*len(mats)//rings))] if rng.random() < .7 else rng.choice(mats)
            shift = 1 if i % 2 else 0
            if shift:
                part.face(m, a[j], b[k], b[j])
                part.face(m, a[j], a[k], b[k])
            else:
                part.face(m, a[j], a[k], b[j])
                part.face(m, a[k], b[k], b[j])
        part.face(mats[-1], rows[-1][j], rows[-1][k], hi)


def leaves(part, mats, c, size, count, rng, leaf=.34, low=-.35):
    """Loose leaf tufts over a crown. Near parts only, their finishes show both sides."""
    for _ in range(count):
        a, h = rng.uniform(0, tau), rng.uniform(low, 1)
        r = sqrt(max(0, 1-h*h))*rng.uniform(.9, 1.1)
        p = (c[0]+size[0]*r*cos(a), c[1]+size[1]*r*sin(a), c[2]+size[2]*h*rng.uniform(.94, 1.08))
        b, w = a+rng.uniform(-1.2, 1.2), leaf*rng.uniform(.6, 1.3)
        q = (p[0]+w*cos(b), p[1]+w*sin(b), p[2]+rng.uniform(-.5, .35)*w)
        s = (p[0]-w*.45*sin(b), p[1]+w*.45*cos(b), p[2]+rng.uniform(0, .4)*w)
        part.face(rng.choice(mats), p, q, s)


def tree(far, mid, near, p, z, h, spread, seed, mats=("Leaf dark", "Leaf", "Leaf light"), flowers=(), trunk=.32,
         flat=.55, bark="Bark", crowns=6, tufts=170):
    """Broad crown on forked limbs. `flat` below .5 gives an umbrella shape."""
    rng = random.Random(seed)
    fork = z+h*.34
    rod(far, bark, (*p, z-.1), (p[0]+rng.uniform(-.2, .2), p[1]+rng.uniform(-.2, .2), fork), trunk, 7, trunk*.72)
    centre = (*p, z+h*.7)
    size = (spread*.62, spread*.62, h*flat*.5)
    blob(far, mats, centre, size, rng, 4, 9)
    for i in range(crowns):
        a = tau*i/crowns+rng.uniform(-.3, .3)
        q = (p[0]+spread*.56*cos(a), p[1]+spread*.56*sin(a), z+h*rng.uniform(.56, .78))
        rod(mid, bark, (p[0], p[1], fork-.15), (q[0]*.75+p[0]*.25, q[1]*.75+p[1]*.25, q[2]-.2), trunk*.42, 5, trunk*.16)
        s = spread*rng.uniform(.36, .5)
        blob(mid, mats, q, (s, s, h*flat*rng.uniform(.3, .42)), rng, 4, 7)
        leaves(near, [*mats, *flowers], q, (s*1.04, s*1.04, h*flat*.42), tufts//crowns, rng)
    leaves(near, [*mats[1:], *flowers, *flowers], centre, (size[0]*1.04, size[1]*1.04, size[2]*1.06), tufts//2, rng, low=0)


def palm(far, mid, near, p, z, h, seed, length=2.4, fronds=13, trunk=.14):
    """Pinnate palm with drooping folded fronds."""
    rng = random.Random(seed)
    top = (p[0]+rng.uniform(-.3, .3), p[1]+rng.uniform(-.3, .3), z+h)
    rod(far, "Bark light", (*p, z-.05), top, trunk*1.25, 6, trunk*.8)
    for i in range(fronds):
        a, droop = tau*i*.382, rng.uniform(.25, 1.15)
        part = far if i < 5 else mid if i < 9 else near
        pts = []
        for j in range(5):
            t = j/4
            r = length*t*(1-.12*droop*t)
            pts.append((top[0]+r*cos(a), top[1]+r*sin(a), top[2]+length*(.42*t-(.5+.5*droop)*t*t)))
        m = rng.choice(("Leaf", "Leaf light", "Leaf dark"))
        for j in range(4):
            w0, w1 = [.34*length/2.4*sin(pi*min(1, .12+.9*k/4)) for k in (j, j+1)]
            for side in (-1, 1):
                q = lambda k, w: (pts[k][0]-side*w*sin(a), pts[k][1]+side*w*cos(a), pts[k][2]-.5*w)
                f = [pts[j], pts[j+1], q(j+1, w1), q(j, w0)]
                f = f if side > 0 else f[::-1]
                if w1 < 1e-3:
                    f = [x for x in f if x != q(j+1, w1)]
                part.face(m, *dict.fromkeys(f))
                # The lighter levels draw one side only, so give the frond an underside.
                part.face("Leaf dark", *[(x, y, h-.012) for x, y, h in list(dict.fromkeys(f))[::-1]])


def shrub(mid, near, p, z, r, h, seed, mats=("Leaf dark", "Leaf", "Leaf light"), flowers=(), tufts=26):
    rng = random.Random(seed)
    blob(mid, mats, (*p, z+h*.5), (r, r, h*.52), rng, 3, 7)
    leaves(near, [*mats, *flowers], (*p, z+h*.5), (r*1.05, r*1.05, h*.56), tufts, rng, .2)


def pot(mid, near, p, z, seed, mat="Terracotta", plant="palm", h=1.5):
    lathe(mid, mat, p, z, [(.2, 0), (.27, .38), (.3, .4), (.3, .46)], 8)
    if plant == "palm":
        palm(mid, mid, near, p, z+.4, h*.35, seed, length=h*.8, fronds=9, trunk=.05)
    else:
        shrub(mid, near, p, z+.38, .38, h*.6, seed)


def fence(mid, near, points, z, h=.82, gap=.13, mat="Iron"):
    """Iron railing: two rails in the middle level and bars close up."""
    path = Chain(points)
    k = cuts(path, 0, path.length)
    for a, b in zip(k, k[1:]):
        for dz in (.1, h):
            rod(mid, mat, path.xyz(a, 0, z+dz), path.xyz(b, 0, z+dz), .018, 4)
    n = int(path.length/gap)
    for i in range(n+1):
        s = path.length*i/n
        if i % 12 == 0:
            rod(mid, mat, path.xyz(s, 0, z), path.xyz(s, 0, z+h+.05), .022, 4)
        else:
            rod(near, mat, path.xyz(s, 0, z+.08), path.xyz(s, 0, z+h), .009, 3)


def seawall(far, mid, near, path, s0, s1, top, inner, seed, t=.6, batter=.1, foot=0., coping=True,
            streaks=True, ends=True, extra=()):
    """Leaning sea face, white coping and an upright inner face. The sea lies to the right of travel.

    `path` is the mapped foot of the wall. `top` (coping top) and `inner` (ground behind) may be
    functions of s. The face leans inwards by `batter` metres per metre of height. The end faces sit
    1 cm inside, behind any that a module draws itself. `ends` works as in slab.
    """
    k = cuts(path, s0, s1, extra)
    lean = lambda s, z: -batter*(z-foot)
    for a, b in zip(k, k[1:]):
        ha, hb = level(top, a)-.12, level(top, b)-.12
        far.face("Seawall", path.xyz(a, 0, foot), path.xyz(b, 0, foot), path.xyz(b, lean(b, hb), hb), path.xyz(a, lean(a, ha), ha))
        ia, ib = level(inner, a), level(inner, b)
        da, db = lean(a, ha)-t, lean(b, hb)-t
        if ha-ia > .02 or hb-ib > .02:
            far.face("White", path.xyz(b, db, ib), path.xyz(a, da, ia), path.xyz(a, da, ha), path.xyz(b, db, hb))
        if coping:
            q = lambda s, h, out, z: path.xyz(s, lean(s, h)+out, z)
            far.face("Coping", q(a, ha, .06, ha), q(b, hb, .06, hb), q(b, hb, .06, hb+.12), q(a, ha, .06, ha+.12))
            far.face("Coping", q(a, ha, .06, ha+.12), q(b, hb, .06, hb+.12), q(b, hb, -t-.06, hb+.12), q(a, ha, -t-.06, ha+.12))
            far.face("Coping", q(b, hb, -t-.06, hb), q(a, ha, -t-.06, ha), q(a, ha, -t-.06, ha+.12), q(b, hb, -t-.06, hb+.12))
            far.face("White shade", q(a, ha, -t-.06, ha), q(b, hb, -t-.06, hb), q(b, hb, .06, hb), q(a, ha, .06, ha))
    for s, turned in tips(ends, s0, s1):
        s += -.01 if turned else .01
        h = level(top, s)-.12
        d, lid = lean(s, h), .06 if coping else 0
        ring = [(0, foot), (d, h), (d+lid, h), (d+lid, h+2*lid), (d-t-lid, h+2*lid), (d-t-lid, h), (d-t, h), (d-t, foot)]
        ring = [path.xyz(s, *q) for q in dict.fromkeys(ring)]
        far.face("White shade", *(ring[::-1] if turned else ring))
    # Tide mark, damp runs and pale repairs lie on the leaning face, clear of its ends and corners.
    rng, laid, room = random.Random(seed), [], s1-s0-.2
    for i in range(int((s1-s0)*2.2) if streaks and room > .1 else 0):
        w = min(room, rng.uniform(.15, 1.1))
        s = rng.uniform(s0+.1, s1-.1-w)
        e, h, he = s+w, level(top, s)-.13, level(top, s+w)-.13
        if min(h, he)-foot < .6 or any(s < x < e for x in getattr(path, "k", ())):
            continue
        drop = rng.uniform(.5, 1)*(min(h, he)-foot-.05)
        mat = rng.choice(("Seawall dark", "Seawall dark", "Seawall light", "Moss", "White stain"))
        ring = (s+w*.35, h-drop), (s+w*.7, h-drop*.96), (e, he), (s, h)
        out = .008+over(laid, mat, ring)
        (mid if i % 3 == 0 else near).face(mat, *[path.xyz(u, lean(u, z)+out, z) for u, z in ring])


def place(plan, at):
    """Grid position and coordinates of a scene origin given in plaza metres."""
    o = plan["origin"]
    return dict(x=o["x"]+at[0], z=o["z"]-at[1], lat=o["lat"]+at[1]/110601, lon=o["lon"]+at[0]/109967)


# Scene host.
def start(title, lat, lon, stem, credit, survey, collections, view=(0, 0, 4), distance=130):
    assert host.bpy.app.background and host.bpy.app.version[:3] == (5, 3, 1)
    host.LAT, host.LON, host.ANGLE = lat, lon, 0
    host.BLEND, host.GLB = HERE/(stem+".blend"), HERE/(stem+".glb")
    host.TITLE, host.CREDIT, host.PALETTE = title, credit, PAINT
    host.setup()
    scene = host.bpy.context.scene
    scene["Survey"] = survey
    scene["Origin"] = "Terrain level at the origin | X east | Y north | Z up"
    assert len(collections) == 7
    for i, name in enumerate(collections, 1):
        host.COLS[i].name = f"{i:02} {name}"
    for screen in host.bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                v = area.spaces.active.region_3d
                v.view_location, v.view_distance = view, distance
    return scene


class Parts:
    """Named parts created on demand: p.far('Wall'), p.mid('Coping'), p.near('Joints')."""
    def __init__(self, collection, label):
        self.collection, self.label, self.made = collection, label, {}

    def _get(self, prefix, name):
        key = f"{prefix}{self.label} · {name}"
        if key not in self.made:
            self.made[key] = Part(self.collection, key)
        return self.made[key]

    def far(self, name="body"):
        return self._get("", name)

    def mid(self, name="body"):
        return self._get("Mid ", name)

    def near(self, name="body"):
        return self._get("Near ", name)

    def finish(self):
        for part in self.made.values():
            cooled(part)
            clean(part)
            if part.faces:
                part.finish()


def clean(part):
    """Weld points under 0.01 mm apart, then keep one face per set of points and no triangle that is too
    small to export. A sound face with one bad triangle keeps its others, so that no hole opens."""
    at = {}
    spot = [at.setdefault(tuple(round(c, 5) for c in p), len(at)) for p in part.points]
    rows = [(tuple(dict.fromkeys(spot[i] for i in f)), slot) for f, slot in zip(part.faces, part.index)]
    rows = [(f, slot) for f, slot in rows if len(f) > 2]
    # Blender itself splits the faces here, with its own rounding, as it will on export.
    mesh = host.bpy.data.meshes.new("clean")
    mesh.from_pydata(list(at), [], [f for f, _ in rows])
    mesh.calc_loop_triangles()
    split = [[] for _ in rows]
    for t in mesh.loop_triangles:
        a, b, c = [mesh.vertices[i].co for i in t.vertices]
        # The second limit leaves room for the move to the scene origin.
        good = t.area > max(1.5e-6, 2e-5*max((a-b).length, (b-c).length, (c-a).length))
        split[t.polygon_index].append(tuple(t.vertices) if good else None)
    host.bpy.data.meshes.remove(mesh)
    kept = {}
    for (f, slot), tris in zip(rows, split):
        for g in [f] if all(tris) else filter(None, tris):
            kept.setdefault(frozenset(g), (g, slot))
    pts, used = list(at), sorted({i for g, _ in kept.values() for i in g})
    new = {v: k for k, v in enumerate(used)}
    part.points = {pts[v]: k for v, k in new.items()}
    part.faces = [tuple(new[i] for i in g) for g, _ in kept.values()]
    part.index = [slot for _, slot in kept.values()]


def finish(limits, at=(0, 0)):
    """Move to the scene origin, save, reopen, check the detail levels and export."""
    for obj in host.bpy.context.scene.objects:
        for v in obj.data.vertices:
            v.co.x -= at[0]
            v.co.y -= at[1]
        obj.data.update()
    low = min(v.co.z for obj in host.bpy.context.scene.objects for v in obj.data.vertices)
    assert abs(low) < 1e-6, f"Lowest point must be 0, found {low}"
    host.save_reopen()
    mesh = [t for t in host.geometry() if area(t[0]) > 1e-9]
    parts = sorted(((len(o.data.loop_triangles), o.name) for o in host.bpy.context.scene.objects), reverse=True)
    print("LARGEST", " | ".join(f"{n} {name}" for n, name in parts[:8]))
    counts = []
    for tier in range(3):
        pts = [p for tri, _, _, lod in mesh if lod <= tier for p in tri]
        counts.append(len(pts)//3)
        low, high = min(p[2] for p in pts), max(p[2] for p in pts)
        print("LOD", tier, counts[-1], "triangles", round(low, 4), round(high, 4))
        assert counts[-1] <= limits[tier], (tier, counts[-1], limits[tier])
    assert counts[0] < counts[1] < counts[2]
    host.export(mesh)
    print("PLACEMENT", round(low, 5), round(high, 5), counts)
    return counts


def area(t):
    a, b, c = t
    u, v = [q-p for p, q in zip(a, b)], [q-p for p, q in zip(a, c)]
    return hypot(u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2], u[0]*v[1]-u[1]*v[0])/2


# Planting and weathered surfaces live in their own files and bring their own finishes.
for _stem in ("bovedas_flora", "bovedas_weather"):
    _spec = importlib.util.spec_from_file_location(_stem, HERE/(_stem+".py"))
    globals()[_stem[8:]] = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(globals()[_stem[8:]])
    PAINT.update(globals()[_stem[8:]].PAINT)


def cool():
    """Blue-tinted twins of the light whites, because the warm sun of the viewer would turn them to cream.

    Returns {(finish, strength 1 or 2): twin}. Stains keep their warm tone."""
    twins = {}
    for name in ("White", "White shade", "White stain", "Coping", "Snow 4", *weather.WHITE.names):
        code = PAINT[name][1]
        light = weather.clip((sum(bytes.fromhex(code))/765-.62)/.2)
        for k in (1, 2):
            c = [v*(1+(g-1)*light*k/2) for v, g in zip(weather.linear(code), (.971, 1.007, 1.142))]
            tint = "".join(f"{round(255*min(1, 12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055)):02x}" for v in c)
            twins[name, k] = f"{name}, sunlit {k}"
            PAINT[twins[name, k]] = "Paint", tint
    return twins


SUN = -.57, -.34, .75  # towards the sun of the viewer
TWINS = cool()


def cooled(part):
    """Give the light faces of a part their twin for the sun, by their turn towards it."""
    at, names, part.slots, index = list(part.points), list(part.slots), {}, []
    for face, k in zip(part.faces, part.index):
        ring = [at[i] for i in face]
        n = [sum(a[i]*b[j]-a[j]*b[i] for a, b in zip(ring, ring[1:]+ring[:1])) for i, j in ((1, 2), (2, 0), (0, 1))]
        lit = sum(u*v for u, v in zip(n, SUN))/(hypot(*n) or 1)
        index.append(part.slots.setdefault(TWINS.get((names[k], (lit > .1)+(lit > .3)), names[k]), len(part.slots)))
    part.index = index
