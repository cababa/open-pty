"""Antiguo Palacio de Justicia · Instituto Nacional de Cultura. See palaciojusticia.md. Rebuild with .venv-blender/bin/python -B models/casco/palaciojusticia.py"""
# SPDX-License-Identifier: CC0-1.0
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path
from types import SimpleNamespace
import random
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bovedas import CREDIT, PLAN, environment, kit

weather = kit.weather

NAME, TITLE, AT, LIMITS = "palaciojusticia", "Antiguo Palacio de Justicia · Instituto Nacional de Cultura", (28, 88), (2500, 14000, 68200)
COLLECTIONS = ("Walls", "Openings and trim", "Roofs", "Steps and base", "Awnings and ironwork", "Furniture", "Lamps")

# Heights count from the forecourt terrace, six risers above the brick. The west front runs
# south along `s` from the north pavilion, and `d` is the distance out to the plaza.
RISE, STEPS = .155, 6
FOOT = environment().level.brick+RISE*STEPS
W = SimpleNamespace(
    pavilion=7.6, recess=1.2, proud=.12, pitch=3.348, pav=3.8, door=.65, ground=(1.7, 3.9), first=(8.28, 10.9), second=(13.82, 16.57),
    sash=1.7, ledge=6.9, roof=18.3, parapet=19.63, wing=7.4, rail=8.67, dome=(36.9, -11.4, 7.7, 8.75, 5.2, .63))
DARK, WOOD, STEEL, NAVY, LINING, PIPING = "Glass dark", "Stone dark", "Steel tube", "Hood navy", "Hood lining", "Tarpaulin"
# Hoods as (distance out, drop, width beyond the opening): upper windows, theatre windows, tall windows of the ground floor.
UPPER, WING, LOW = (1., 1.2, .5), (.8, .8, .06), (1.3, 1.05, .06)
# Step paint, from pale to dark. The levels below the near one use the middle tones.
GREY = weather.Ramp("Step grey", "Paint", 12, "989ba2", "7f8289", "666970")
TREAD, RISER = GREY.tone(.29), GREY.tone(.72)
kit.PAINT.update({n: weather.PAINT[n] for n in GREY.names}, **{NAVY: ("Paint", "002a58"), LINING: ("Paint", "08183a"), STEEL: ("Paint", "8b8f94")})
# Window columns on the sides and the rear: floors, then metres from the first corner of each wall.
SIDES = {5: ("12", 1.9), 6: ("1", 1.6), 7: ("12", 2.5, 5.6, 8.7, 11.8), 8: ("12", 1.47), 9: ("12", 6.3), 10: ("12", *(2.69+3.36*i for i in range(7))),
         11: ("12", 2.2, 6.3, 9.2, 13.3), 12: ("012", 2.7, 12.26, 15.73, 19.2, 22.67, 26.), 14: ("012", 2.86)}
GRIME = lambda age: weather.WHITE.tone(.1+.32*age)  # average tone of `rims`
SMALL = {12: ((6.75, 1.8, 13.8, 14.9), (6.75, 1.8, 9.2, 10.9))}


def begin():
    at = kit.place(PLAN, AT)
    kit.start(TITLE, at["lat"], at["lon"], NAME, CREDIT.format(NAME),
              "City grid. Outline from the map. Heights and openings are estimates.", COLLECTIONS)


# Drawing helpers. Profiles are (distance out, height) pairs read from the underside outwards and up.
def corners(pts, closed):
    """Mitre vector at each corner of a path whose right side faces out."""
    n = [kit.Line(a, b).n for a, b in zip(pts, pts[1:]+(pts[:1] if closed else []))]
    out = []
    for i in range(len(pts)):
        a = n[i-1] if closed or i else n[0]
        b = n[i] if i < len(n) else n[-1]
        x, y = a[0]+b[0], a[1]+b[1]
        out.append((x*2/(x*x+y*y), y*2/(x*x+y*y)))
    return out


def run(part, mat, pts, profile, closed=False, caps=False):
    """Moulding along mitred corners. `mat` is one finish, or one for each step of the profile."""
    m, mats = corners(pts, closed), [mat]*len(profile) if isinstance(mat, str) else mat
    q = lambda i, d, z: (pts[i][0]+m[i][0]*d, pts[i][1]+m[i][1]*d, z)
    for i in range(len(pts) if closed else len(pts)-1):
        j = (i+1) % len(pts)
        for tone, a, b in zip(mats, profile, profile[1:]):
            part.face(tone, q(i, *a), q(j, *a), q(j, *b), q(i, *b))
    if caps:
        part.face(mats[0], *[q(0, *a) for a in profile])
        part.face(mats[0], *[q(len(pts)-1, *a) for a in profile[::-1]])


def skin(part, mat, path, z0, z1, ops=(), d=0., s0=0., s1=None):
    """Front face of a wall with holes. Openings may stand above each other."""
    s1 = path.length if s1 is None else s1
    k = kit.cuts(path, s0, s1, [x for o in ops for x in o.stations()])
    for a, b in zip(k, k[1:]):
        lo = z0, z0
        for o in sorted((o for o in ops if abs((a+b)/2-o.s) < o.w/2), key=lambda o: o.z):
            if o.z > lo[0]+1e-4:
                part.face(mat, path.xyz(a, d, lo[0]), path.xyz(b, d, lo[1]), path.xyz(b, d, o.z), path.xyz(a, d, o.z))
            lo = o.top(a), o.top(b)
        part.face(mat, path.xyz(a, d, lo[0]), path.xyz(b, d, lo[1]), path.xyz(b, d, z1), path.xyz(a, d, z1))


class Blind:
    """Takes faces and draws none."""
    def face(self, *_):
        pass


def limewash(seed, z0, z1, age=.4, sills=(), even=99):
    """Quiet white paint: dirt and moss at the foot, thin runs from the top and below the sills (s0, s1, z, length).

    Above `even` the clean paint keeps one tone, because there each step of the ramp would show as a patch."""
    ramps, paint = weather.whitewash(seed, z0, z1, age)
    clean = weather.WHITE(1/12)

    def base(s, z):
        c = paint(s, z)
        return clean if z > even and c[0] > .8*clean[0] else c

    def drip(s, z):
        best = 0.
        for a, b, top, length in sills:
            if a < s < b and 0 <= top-z < length:
                end = weather.clip(1-min(s-a, b-s)/.3)
                reach = length*(.25+.45*end+.5*weather.noise(s/.19, 3, seed))
                best = max(best, (.3+.6*end)*weather.clip(1.4*(1-(top-z)/reach))*weather.noise(s/.075, z*.6, seed+4)*1.5)
        return min(.75, best)

    def field(s, z):
        m = drip(s, z)
        return weather.mix(base(s, z), weather.WHITE(.55), m) if m > 0 else base(s, z)
    field.edges, field.bands = [*paint.edges, lambda s, z: 2*(drip(s, z)-.3)], paint.bands
    return ramps, field


def paintwork(seed, walk):
    """Grey step paint in close tones, darker along the `walk` lines, which are pairs of points."""
    slow, fine = weather.mottle(seed, 2.4, 2.4, 2), weather.mottle(seed+5, .5, .5, 2)

    def tread(x, y):
        best = 9.
        for (ax, ay), (bx, by) in walk:
            u = weather.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2))
            best = min(best, hypot(x-ax-u*(bx-ax), y-ay-u*(by-ay)))
        return weather.clip(1.25-best/1.1)
    return GREY, weather.coats((GREY, lambda x, y: .24+.09*slow(x, y)+.08*fine(x, y)+.17*tread(x, y)))


def plain(finish, s0, s1, z0, z1):
    """The one tone nearest to the average of a finish over an area."""
    ramps, field = finish
    got = [field(s0+(s1-s0)*(i+.5)/40, z0+(z1-z0)*(j+.5)/12) for i in range(40) for j in range(12)]
    return weather.painter(ramps)([sum(c)/len(got) for c in zip(*got)])[0]


def coat(P, name, path, z0, z1, finish, ops=(), d=0., s0=0., s1=None, cells=(2.2, .8), bare=False, seed=3):
    """Clouded wall face for the middle and near levels, equal in average colour. `bare` leaves the near one to cut stones."""
    more = dict(openings=ops, d=d, s0=s0, s1=path.length if s1 is None else s1, seed=seed)
    near = weather.skin(Blind() if bare else P.wall.near(name), path, z0, z1, *finish, cell=cells[1], lift=.01, relief=.004, **more)
    weather.skin(P.wall.mid(name), path, z0, z1, *finish, cell=cells[0], lift=.005, calm=.75, match=near, grit=0., grain=.45, **more)


def rims(P, name, pts, foot, head, age, gap, seed):
    """Rain-streaked near face of a moulding between two (distance out, height) points of its profile, mitred like `run`.

    Pale clouded lengths and a dark line along the top. A tall face also gets streaks, `gap` apart on average on each
    length of the path."""
    m, rng, part = corners(pts, False), random.Random(seed), P.wall.near(name)
    gaps = gap if isinstance(gap, (list, tuple)) else [gap]*len(pts)
    (d0, z0), (d1, z1) = foot, head
    for i in range(len(pts)-1):
        a, b = [(pts[k][0]+m[k][0]*d0, pts[k][1]+m[k][1]*d0) for k in (i, i+1)]
        path = kit.Line(a, b)
        q = lambda s, z, e: path.xyz(s, e+(d1-d0)*(z-z0)/(z1-z0), z)
        k = max(1, round(path.length/(2.1 if z1-z0 > .3 else 1.3)))
        cut = [0, *(path.length*(j+rng.uniform(-.3, .3))/k for j in range(1, k)), path.length]
        for s, e in zip(cut, cut[1:]):
            part.face(weather.WHITE.tone(.08+.24*age+rng.uniform(-.07, .07)), q(s, z0, .007), q(e, z0, .007), q(e, z1, .007), q(s, z1, .007))
            u, v = (z1-(z1-z0)*rng.uniform(.06, .2) for _ in (0, 1))
            part.face(weather.WHITE.tone(.15+.5*age+rng.uniform(-.1, .1)), q(s, u, .012), q(e, v, .012), q(e, z1, .012), q(s, z1, .012))
        s = rng.uniform(.1, .3)
        while s < path.length-.25 and z1-z0 > .3:
            wet = weather.noise(s/1.9, i, seed)
            w, h = rng.uniform(.05, .12+.16*wet), (z1-z0)*min(1, rng.uniform(.6, 1.2)+.3*wet)
            x = s+w*rng.uniform(.1, .3)
            part.face(weather.WHITE.tone(.16+age*rng.uniform(.12, .28+.45*wet)), q(x, z1-h, .017), q(x+w*.7, z1-h, .017), q(s+w, z1, .017), q(s, z1, .017))
            s += w+gaps[i]*rng.uniform(.1, 1.9)*(1.6-1.2*wet)


def reveal(part, mat, path, o, t, d=0., floor=True):
    ring = o.outline()
    for (a, x), (b, y) in zip(ring, ring[1:]+ring[:floor]):
        part.face(mat, path.xyz(a, d, x), path.xyz(a, d-t, x), path.xyz(b, d-t, y), path.xyz(b, d, y))


def bar(part, mat, path, a, b, w, d):
    """Flat strip on a wall between two (s, z) points."""
    h = hypot(b[0]-a[0], b[1]-a[1])
    x, y = -(b[1]-a[1])/h*w/2, (b[0]-a[0])/h*w/2
    part.face(mat, *[path.xyz(p[0]+f*x, d, p[1]+f*y) for p, f in ((a, -1), (b, -1), (b, 1), (a, 1))])


def fillet(part, mat, path, a, b, w, d, out=.012):
    """Bar with a raised middle between two (s, z) points, so that it catches the light on one side."""
    h = hypot(b[0]-a[0], b[1]-a[1])
    x, y = -(b[1]-a[1])/h*w/2, (b[0]-a[0])/h*w/2
    q = lambda p, f, e: path.xyz(p[0]+f*x, d+e, p[1]+f*y)
    part.face(mat, q(a, -1, 0), q(b, -1, 0), q(b, 0, out), q(a, 0, out))
    part.face(mat, q(a, 0, out), q(b, 0, out), q(b, 1, 0), q(a, 1, 0))


def curl(part, mat, path, c, r, turns, w, d, out=.02, phase=0., side=1, n=14):
    """Spiral bar round the (s, z) point c, wide at the start and closing on itself."""
    at = lambda i: (c[0]+side*r*(1-.82*i/n)*cos(phase+tau*turns*i/n), c[1]+r*(1-.82*i/n)*sin(phase+tau*turns*i/n))
    for i in range(n):
        fillet(part, mat, path, at(i), at(i+1), w*(1-.45*i/n), d, out)


def block(part, mat, path, s0, s1, z0, z1, d0, d1):
    kit.slab(part, mat, path, s0, s1, z0, z1, d0, d1, back=False)


def rib(part, mat, path, s, w, z0, z1, d, out, dim=None):
    """Upright V-shaped fillet. `dim` names another tone for its second side."""
    q = lambda x, e, z: path.xyz(s+x, d+e, z)
    part.face(mat, q(-w/2, 0, z0), q(0, out, z0), q(0, out, z1), q(-w/2, 0, z1))
    part.face(dim or mat, q(0, out, z0), q(w/2, 0, z0), q(w/2, 0, z1), q(0, out, z1))


def stud(part, mat, path, s, z, w, h, d, out):
    """Diamond point."""
    ring = [path.xyz(s+a*w/2, d, z+b*h/2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        part.face(mat, ring[i], ring[(i+1) % 4], path.xyz(s, d+out, z))


def bump(part, mat, path, s, z, r, d, out, n=8, flat=.55):
    """Shallow turned boss on a wall."""
    at = lambda i, f, e: path.xyz(s+r*f*cos(tau*i/n), d+e, z+r*f*sin(tau*i/n))
    for i in range(n):
        part.face(mat, at(i, 1, 0), at(i+1, 1, 0), at(i+1, flat, out), at(i, flat, out))
    part.face(mat, *[at(i, flat, out) for i in range(n)])


def spans(s0, s1, ops, half):
    """Lengths between openings, some of them empty. half(o) is the width taken on each side."""
    k = [s0]
    for o in sorted(ops, key=lambda o: o.s):
        if h := half(o):
            k += o.s-h, o.s+h
    return list(zip(k[::2], [*k[1::2], s1]))


def stone(part, mat, path, ring, d, out=.03, gap=.014, bevel=.02):
    """Bevelled block drawn on a (s, z) ring that runs anticlockwise. High up only the lower bevel stays."""
    c = [sum(p[i] for p in ring)/len(ring) for i in (0, 1)]
    pull = lambda p, g: tuple(p[i]+max(-g, min(g, c[i]-p[i])) for i in (0, 1))
    foot, face = [pull(p, gap) for p in ring], [pull(p, gap+bevel) for p in ring]
    q = lambda p, e: path.xyz(p[0], d+e, p[1])
    part.face(mat, *[q(p, out) for p in face])
    for a, b, c1, c2 in zip(foot, foot[1:]+foot[:1], face[1:]+face[:1], face):
        if c[1] < 2.4 or b[0]-a[0] > (-.05 if c[1] < 3.4 else .05):
            part.face(mat, q(a, 0), q(b, 0), q(c1, out), q(c2, out))


def rustic(P, path, d, s0, s1, ops=(), z=(1.17, 5.95, 9), size=1.08, w=.03, relief=None, ring=.45):
    """Channelled masonry: joints in the middle level, bevelled blocks and arch stones close up. `relief` names their tone at (s, z)."""
    mid, near = P.trim.mid("joints"), P.trim.near("stones" if relief else "upright joints")
    z0, z1, n = z
    h = (z1-z0)/n

    def half(o, z, course):
        base = z0+h*int((o.spring-z0)/h)
        if o.rise <= 0:
            return o.w/2 if z0+h*course < o.spring-.02 and z0+h*(course+1) > o.z+.02 else 0
        if z < base:
            return o.w/2 if z > o.z else 0
        return o.w/2+ring-(ring+.11*o.w)*(z-base)/(z1-base)

    for i in range(n+1):
        for a, b in spans(s0, s1, ops, lambda o: half(o, z0+h*i-.01, i-1)):
            if b-a > .04:
                kit.quad(mid, "Joint", path, a, b, z0+h*i-w/2, z0+h*i+w/2, d+.012)
    for i in range(n):
        lo, hi = z0+h*i, z0+h*(i+1)
        for (a, b), (e, f) in zip(spans(s0, s1, ops, lambda o: half(o, lo+.01, i)), spans(s0, s1, ops, lambda o: half(o, hi-.01, i))):
            if min(b-a, f-e) < .06:
                continue
            u, v = max(a, e), min(b, f)
            m = max(1, round((v-u)/size))
            cut = [u+(v-u)*(j+(.5 if i % 2 else 1))/m for j in range(m-1+i % 2)]
            for (u, x), (v, y) in zip([(a, e), *zip(cut, cut)], [*zip(cut, cut), (b, f)]):
                q = (u, lo), (v, lo), (y, hi), (x, hi)
                if relief:
                    stone(near, relief((u+v)/2, (lo+hi)/2), path, q, d)
                elif v < b:
                    bar(near, "Joint", path, q[1], q[2], w*.7, d+.014)
    for o in (o for o in ops if o.rise > 0 and relief):
        r, foot, top = o.w/2, z0+h*int((o.spring-z0)/h)-o.spring, z1-o.spring
        a, b = (r+ring, foot), (r*.78, top)
        c = b[1]-a[1], a[0]-b[0]
        reach = lambda t: min((c[0]*a[0]+c[1]*a[1])/(c[0]*abs(cos(t))+c[1]*sin(t)), top/sin(t) if sin(t) > .1 else 9)
        at = lambda t, g: (o.s+g*cos(t), o.spring+g*sin(t))
        t0, t1 = asin(foot/r), atan2(top, b[0])
        rays = [t0+(t1-t0)*k/4 for k in range(5)]+[pi/2]
        rays += [pi-t for t in rays[-2::-1]]
        for t, v in zip(rays, rays[1:]):
            m = (t+v)/2
            stone(near, relief(*at(m, r+.3)), path, [at(t, r+.03), at(t, reach(t)), at(v, reach(v)), at(v, r+.03)], d)
            bar(mid, "Joint", path, at(v, r), at(v, reach(v)), w*.8, d+.016)


def casement(mid, near, path, s, w, z0, z1, d, rows=5, mat=WOOD):
    """Two glazed leaves with small panes."""
    a, b = s-w/2, s+w/2
    for part, x in ((near, a+.05), (mid, s), (near, b-.05)):
        bar(part, mat, path, (x, z0), (x, z1), .1, d+.03)
    bar(mid, mat, path, (a, z0+.06), (b, z0+.06), .12, d+.034)
    for i in range(1, rows):
        z = z0+(z1-z0)*i/rows
        bar(near, mat, path, (a, z), (b, z), .035, d+.022)
    for x in (s-w/4, s+w/4):
        bar(near, mat, path, (x, z0), (x, z1), .035, d+.018)


def grille(near, path, s, w, z0, z1, d, gap=.16):
    """Upright bars through flat rails."""
    n, m = round(w/gap), max(2, round((z1-z0)/.42))
    for i in range(n+1):
        rib(near, "Iron", path, s-w/2+w*i/n, .024, z0, z1, d, .014)
    for i in range(m+1):
        z = z0+(z1-z0)*i/m
        fillet(near, "Iron", path, (s-w/2, z), (s+w/2, z), .034, d+.012)


def scallops(near, path, line, step=.2, drop=.07, fine=2):
    """Rounded lobes below an awning, with pale piping if `fine` is 1 or 2. Points are (s, d, z) and run left to right."""
    form = ((0, 0), (.13, .62), (.5, 1), (.87, .62), (1, 0)) if fine > 1 else ((0, 0), (.22, .9), (.78, .9), (1, 0))
    for a, b in zip(line, line[1:]):
        m = max(1, round(sqrt(sum((x-y)**2 for x, y in zip(a, b)))/step))
        for i in range(m):
            lobe = [(*(q := kit.mix(a, b, (i+f)/m))[:2], q[2]-drop*h) for f, h in form]
            near.face(NAVY, *[path.xyz(*q) for q in lobe])
            for u, v in (zip(lobe, lobe[1:]) if fine > 1 else [lobe[1:3]]*fine):
                near.face(PIPING, path.xyz(*u), path.xyz(*v), path.xyz(v[0], v[1], v[2]-.014), path.xyz(u[0], u[1], u[2]-.014))


def awning(P, path, s, w, z, d, out, drop, hem=.16, fine=True):
    """Canvas hood on a bent frame, no two alike: slope and cheeks, then the hem and a dark lining, then canvas that sags."""
    rng = random.Random(round(977*s+331*z+61*path.a[0]))
    a, b = s-w/2, s+w/2
    tip = lambda: (out+rng.uniform(-.07, .04), z-drop+rng.uniform(-.06, .05))
    (e0, z0), (e1, z1) = tip(), tip()
    far, mid = P.awn.far("canvas"), P.awn.mid("canvas lining")
    q = lambda x, e, h: path.xyz(x, d+e, h)
    far.face(NAVY, q(a, e0, z0), q(b, e1, z1), q(b, 0, z), q(a, 0, z))
    far.face(NAVY, q(a, 0, z0), q(a, e0, z0), q(a, 0, z))
    far.face(NAVY, q(b, e1, z1), q(b, 0, z1), q(b, 0, z))
    skirt = (a, 0, z0), (a, e0, z0), (b, e1, z1), (b, 0, z1)
    for u, v in zip(skirt, skirt[1:]):
        mid.face(NAVY, *[q(*k) for k in ((*u[:2], u[2]-hem), (*v[:2], v[2]-hem), v, u)])
    a, b, e0, e1, t = a+.012, b-.012, e0-.012, e1-.012, z-.015
    for f in (((a, e0, z0-hem), (a, 0, z0-hem), (a, 0, t), (a, e0, z0-.015)), ((b, 0, z1-hem), (b, e1, z1-hem), (b, e1, z1-.015), (b, 0, t)),
              ((b, e1, z1-.015), (a, e0, z0-.015), (a, 0, t), (b, 0, t)), ((b, e1, z1-hem), (a, e0, z0-hem), (a, e0, z0-.015), (b, e1, z1-.015))):
        mid.face(LINING, *[q(*k) for k in f])
    if not fine:
        scallops(P.awn.near("canvas hems"), path, [(s0, d+e, h-hem) for s0, e, h in skirt[1:3]], .3, .1, 0)
        return
    # The slope hangs between its frame, and the hem dips with it.
    near, belly = P.awn.near("canvas"), rng.uniform(.7, 1.15)
    a, b, e0, e1 = a-.024, b+.024, e0+.03, e1+.03

    def cloth(u, v):
        e, h = (e0+(e1-e0)*u)*v, z+.012+((z0-z)+(z1-z0)*u)*v
        lift = .045*(1-belly*.85*sin(pi*u)*sin(pi*min(1, v*1.12+.03)))
        return q(a+(b-a)*u, e+lift*.7, h+lift*.7)
    for i in range(3):
        for j in range(3):
            near.face(NAVY, cloth(i/3, (j+1)/3), cloth((i+1)/3, (j+1)/3), cloth((i+1)/3, j/3), cloth(i/3, j/3))
    dip = lambda u: .022*belly*sin(pi*u)
    front = [(a+(b-a)*u, d+e0+(e1-e0)*u, z0+(z1-z0)*u-hem-dip(u)) for u in (0, .33, .67, 1)]
    for u, v in zip(front, front[1:]):
        near.face(NAVY, path.xyz(*u), path.xyz(*v), path.xyz(v[0], v[1], v[2]+hem+.03), path.xyz(u[0], u[1], u[2]+hem+.03))
    scallops(P.awn.near("canvas hems"), path, [(a, d, z0-hem), *front, (b, d, z1-hem)], *((.22, .075) if z < 4.5 else (.29, .085, 1)))


def domed_awning(P, path, s, r, spring, hem, d, deep=.88):
    """Quarter-dome hood over an arched window, sewn from five gores that sag between their bows."""
    def at(u, v, r, sag=0.):
        r *= 1-sag*abs(sin(5*pi*v))
        return path.xyz(s-r*cos(pi*u), d+deep*r*sin(pi*u)*sin(pi/2*v), spring+r*sin(pi*u)*cos(pi/2*v))
    skirt = lambda u, r, z: path.xyz(s-r*cos(pi*u), d+deep*r*sin(pi*u), z)
    for part, mat, r1, n, m, turn, sag in ((P.awn.far("canvas"), NAVY, r, 8, 3, 1, 0.), (P.awn.mid("canvas lining"), LINING, r-.02, 8, 3, -1, 0.),
                                           (P.awn.near("canvas"), NAVY, r+.05, 16, 10, 1, .007)):
        for i in range(n):
            u, v = i/n, (i+1)/n
            part.face(mat, *[skirt(u, r1, hem), skirt(v, r1, hem), skirt(v, r1, spring), skirt(u, r1, spring)][::turn])
            for j in range(m):
                f = [at(u, (j+1)/m, r1, sag), at(v, (j+1)/m, r1, sag), at(v, j/m, r1, sag), at(u, j/m, r1, sag)]
                part.face(mat, *list(dict.fromkeys(tuple(round(x, 6) for x in p) for p in f))[::turn])
    for j in range(1, 5):
        for i in range(16):
            kit.rod(P.awn.near("canvas seams"), PIPING, at(i/16, j/5, r+.054), at((i+1)/16, j/5, r+.054), .008, 3, caps=False)
    scallops(P.awn.near("canvas hems"), path, [(s-(r+.05)*cos(pi*i/16), d+deep*(r+.05)*sin(pi*i/16), hem) for i in range(17)], .22)


def cooler(P, path, s, d, z, w=.85, h=.62, deep=.32, legs=False):
    """Condenser with a fan, on a wall bracket or on the roof."""
    m, n = P.furn.mid("air conditioners"), P.furn.near("air conditioners")
    kit.slab(m, "White shade", path, s-w/2, s+w/2, z, z+h, d, d+deep)
    ring = lambda r, e, k: [path.xyz(s-.12+r*cos(tau*i/k), d+deep+e, z+h/2+r*sin(tau*i/k)) for i in range(k)]
    n.face("Iron light", *ring(.24, .008, 8))
    n.face("Grey stain", *ring(.07, .014, 6))
    for i in range(3):
        bar(n, "Grey stain", path, (s+w/2-.2, z+.15+.15*i), (s+w/2-.05, z+.15+.15*i), .035, d+deep+.008)
    for x in (s-w/2+.1, s+w/2-.1):
        kit.rod(n, STEEL, path.xyz(x, d, z-.03), path.xyz(x, d+deep, z-.03), .02, 3)
        if legs:
            kit.rod(n, STEEL, path.xyz(x, d, z-.3), path.xyz(x, d+deep*.9, z-.04), .016, 3, caps=False)


def cable(part, mat, pts, r=.018):
    for a, b in zip(pts, pts[1:]):
        kit.rod(part, mat, a, b, r, 4 if r > .03 else 3, caps=False)


def rail(P, path, pts, step=1.5, h=.95):
    """Two-tube steel handrail. pts are (s, d, z) on the ramp."""
    m, n = P.awn.mid("ramp rails"), P.awn.near("ramp rails")
    up = lambda p, e: path.xyz(p[0], p[1], p[2]+e)
    for a, b in zip(pts, pts[1:]):
        kit.rod(m, STEEL, up(a, h), up(b, h), .027, 4)
        kit.rod(m, STEEL, up(a, h*.55), up(b, h*.55), .02, 4, caps=False)
        k = max(1, round(sqrt(sum((x-y)**2 for x, y in zip(a, b)))/step))
        for i in range(k+1):
            p = kit.mix(a, b, .03+.94*i/k)
            kit.rod(m if i in (0, k) else n, STEEL, up(p, -.05), up(p, h), .024, 4, caps=False)
            kit.lathe(n, STEEL, path.xy(*p[:2]), p[2]+h-.045, [(.04, 0), (.04, .09)], 5)


def flight(part, path, s0, s1, front, back, top, count, rise, tread, right, west=1):
    """Steps stacked as slabs. `right` widens each lower step. `west` closes the west side of every step (1) or of the top two at once (2)."""
    for k in range(count):
        a, b, d, z = s0, s1+right*k, front+tread*k, top-rise*k
        q = lambda s, e, h: path.xyz(s, e, h)
        part.face(TREAD, q(a, d, z), q(b, d, z), q(b, back, z), q(a, back, z))
        part.face(RISER, q(a, d, z-rise), q(b, d, z-rise), q(b, d, z), q(a, d, z))
        part.face(RISER, q(b, d, z-rise), q(b, back, z-rise), q(b, back, z), q(b, d, z))
        if west < 2 or k < 1:
            part.face(RISER, q(a, back, z-rise*west), q(a, d, z-rise*west), q(a, d, z), q(a, back, z))


def brushed(near, path, s0, s1, d0, d1, z, rng):
    """Tread between d0 and d1 in slanting lengths of close tones, as the brush left it."""
    s, e, k = s0, s0, 0
    while e < s1:
        a, b = s+rng.uniform(.5, 2.4), e+rng.uniform(.5, 2.4)
        a, b = (s1, s1) if max(a, b) > s1-.6 else (a, b) if abs(a-b) < .7 else (a, a+.3)
        k = rng.choice([x for x in (.18, .27, .36, .45) if x != k])
        near.face(GREY.tone(k), *[path.xyz(*q, z) for q in ((s, d1), (a, d1), (b, d0), (e, d0))])
        s, e = a, b


def footworn(near, path, s0, s1, front, top, count, rise, tread, right, rng):
    """Paint rubbed to a pale line along the edges of a flight drawn by `flight`, and dirt in the corners behind."""
    for k in range(count):
        a, b, d, z = s0+.02, s1+right*k-.02, front+tread*k, top-rise*k
        kit.quad(near, GREY.tone(.14), path, a, b, z-.012, z-.002, d+.005)
        kit.quad(near, GREY.tone(1), path, a, b, z-rise+.002, z-rise+.016, d+.005)
        if k:
            near.face(GREY.tone(.86), *[path.xyz(s, e, z+.004) for s, e in ((a, d-tread+.03), (b-right, d-tread+.03), (b-right, d-tread+.004), (a, d-tread+.004))])
            brushed(near, path, a, b-right, d-tread+.034, d-.024, z+.004, rng)
        edge = [(a, .008)]
        while (s := edge[-1][0]+rng.uniform(.5, 2.2)) < b-.7:
            edge.append((s, rng.choice((.006, .009, .013, .02))))
        edge.append((b, .008))
        for (s, u), (e, v) in zip(edge, edge[1:]):
            near.face(GREY.tone(0 if u+v > .024 else .14), *[path.xyz(x, d-y, z+.005) for x, y in ((s, .001), (e, .001), (e, v), (s, u))])


def urn(P, p, z, n):
    """Tall egg on a turned foot, with a flat cap line and `n` sides close up."""
    kit.lathe(P.trim.far("urns"), "White", p, z, [(.12, 0), (.36, .8), (.2, 1.22)], 5)
    kit.lathe(P.trim.mid("urns"), "White", p, z, [(.07, 0), (.26, .44), (.37, .84), (.27, 1.13), (0, 1.26)], 7)
    near = P.trim.near("urns")
    kit.lathe(near, "White", p, z, [(.19, 0), (.19, .05), (.12, .1), (.14, .16)], 10, cap=False)
    kit.lathe(near, "White", p, z, [(.13, .13), (.2, .27), (.28, .41), (.345, .56), (.39, .72), (.41, .88), (.38, 1.04), (.3, 1.18)], n, cap=False)
    kit.lathe(near, "White shade", p, z, [(.315, 1.17), (.22, 1.25), (0, 1.3)], n)


def post(P, p, a):
    """Iron lamp with three round heads on a tall turned pedestal."""
    far, mid, near = P.lamp.far("lamps"), P.lamp.mid("lamps"), P.lamp.near("lamps")
    turned = lambda part, profile, n, z=0., mat="Iron": kit.lathe(part, mat, p, z, profile, n, cap=False)
    turned(far, [(.2, 0), (.05, 1.3), (.045, 4.)], 4)
    turned(mid, [(.32, 0), (.2, .12), (.19, .98), (.24, 1.04), (.13, 1.16), (.15, 1.4), (.085, 1.72)], 8)
    turned(mid, [(.082, 1.7, .86), (.06, 3.85, .86)], 12, mat=kit.FLUTED)
    turned(near, [(.34, 0), (.34, .05), (.24, .13), (.215, .2), (.205, .95), (.275, 1.0), (.275, 1.06), (.15, 1.13)], 10)
    turned(near, [(.14, 1.1, .8), (.19, 1.24, .8), (.12, 1.52, .84), (.135, 1.6), (.1, 1.68)], 12, mat=kit.FLUTED)
    turned(near, [(.075, 2.62), (.105, 2.67), (.105, 2.71), (.08, 2.76), (.1, 2.82), (.07, 2.88)], 8)
    turned(near, [(.062, 3.78), (.1, 3.84), (.075, 3.9), (.15, 4.06), (.16, 4.14), (.06, 4.24), (0, 4.34)], 8)
    for i in range(3):
        t = radians(a+120*i)
        q = lambda r, h: (p[0]+r*cos(t), p[1]+r*sin(t), h)
        side, c = (-sin(t), cos(t), 0), q(.4, 0)[:2]
        kit.lathe(far, "Lantern", c, 4.33, [(.09, 0), (.13, .3)], 4, cap=False)
        kit.lathe(far, "Iron", c, 4.63, [(.17, 0), (0, .28)], 4)
        kit.tube(mid, "Iron", [q(.08, 4.1), q(.2, 3.99), q(.33, 4.04), q(.4, 4.22)], .03, side)
        kit.lathe(near, "Iron", c, 4.08, [(.02, 0), (.05, .05), (.028, .1), (.06, .16)], 8, cap=False)
        kit.tube(near, "Iron", [q(.12, 4.), q(.2, 3.9), q(.29, 3.93), q(.27, 4.), q(.22, 3.98)], .017, side, 3)
        kit.lantern(mid, near, c, 4.2, 1.06, a+120*i, bell=True)
        # Notched brim and a small crown on the lid.
        for k in range(9):
            u, v, m = (tau*(k+f)/9 for f in (.12, .88, .5))
            ring = lambda r, x, h: (c[0]+r*cos(x), c[1]+r*sin(x), h)
            near.face("Iron", ring(.205, u, 4.665), ring(.205, v, 4.665), ring(.235, m, 4.735))
            near.face("Iron", ring(.205, v, 4.665), ring(.205, u, 4.665), ring(.235, m, 4.735))
        kit.lathe(near, "Iron", c, 4.88, [(.045, 0), (.06, .05), (.1, .13)], 8, cap=False)
        kit.lathe(near, "Iron", c, 4.88, [(.1, .13), (.05, .06), (0, .05)], 8)


def window(P, path, o, d=0., hood=UPPER, deep=.32, rows=5, fine=True):
    """Sash, sill, frame and canvas in an opening already cut in the wall."""
    a, b, z, top = o.s-o.w/2, o.s+o.w/2, o.z, o.spring
    ring = [(a, z), (a, top), (b, top), (b, z), (a, z)]
    for i, ((u, x), (v, y)) in enumerate(zip(ring, ring[1:])):
        (P.trim.near if i % 2 else P.trim.mid)("reveals").face("White", path.xyz(u, d, x), path.xyz(u, d-deep, x), path.xyz(v, d-deep, y), path.xyz(v, d, y))
    casement(P.trim.mid("sashes"), P.trim.near("panes"), path, o.s, o.w, z, top, d-deep+.02, rows)
    kit.slab(P.trim.near("window frames"), "White", path, a-.12, b+.12, z-.15, z, d-.02, d+.1, back=False, ends=fine)
    if fine:
        kit.slab(P.trim.near("window frames"), "White", path, a-.13, b+.13, top, top+.13, d, d+.035, back=False, bottom=False)
        for x, y in ((a-.13, a), (b, b+.13)):
            run(P.trim.near("window frames"), "White", [path.xy(x, d), path.xy(y, d)], [(0, z), (.035, z), (.035, top), (0, top)])
    if hood:
        awning(P, path, o.s, o.w+hood[2], top+.04, d+.01, *hood[:2], fine=fine)


def glass(P, path, ops, d, side=.9, ends=""):
    """One dark pane behind each row of openings, with ends that close the view where the reveals are left out."""
    for z in sorted({o.z for o in ops}):
        row = [o for o in ops if o.z == z]
        a, b = min(o.s-o.w/2 for o in row), max(o.s+o.w/2 for o in row)
        a, b, z, top, far = max(min(a, .05), a-side), min(max(b, path.length-.05), b+side), z-.4, row[0].spring+.55, P.trim.far("glass")
        kit.quad(far, DARK, path, a, b, z, top, d)
        for s, x, y in [q for q, end in zip(((a, -.02, d), (b, d, -.02)), "ab") if end in ends]:
            far.face(DARK, path.xyz(s, x, z), path.xyz(s, y, z), path.xyz(s, y, top), path.xyz(s, x, top))


def swags(near, path, s0, s1, d, m=4, z=(18.17, 18.64)):
    """Hanging garlands on the cornice band: three-sided festoons, a knot and two tails."""
    n = max(1, round((s1-s0)/(1.04 if m > 2 else 2.3)))
    for i in range(n):
        c, w = s0+(s1-s0)*(i+.5)/n, (s1-s0)/n
        p = [(c+w*(j/m-.5)*.84, z[1]-.13-.19*sin(pi*j/m), .035+.05*sin(pi*j/m)) for j in range(m+1)]
        for a, b in zip(p, p[1:]):
            q = lambda x, e, h: path.xyz(x[0], d+e, x[1]+h*x[2])
            for (e0, h0), (e1, h1) in (((0, -1), (.06, -.3)), ((.06, -.3), (0, 1))):
                near.face("White", q(a, e0, h0), q(b, e0, h0), q(b, e1, h1), q(a, e1, h1))
        stud(near, "White", path, c-w/2+.05, z[1]-.1, .15, .15, d, .075)
        for y in (-.045, .045) if m > 4 else ():
            rib(near, "White", path, c-w/2+.05+y, .06, z[1]-.36, z[1]-.14, d, .03)


def frieze(P, path, s0, s1, d, blank=None):
    """Flutes above a row of eggs, on both sides of a blank panel."""
    near = P.trim.near("frieze")
    for a, b in ((s0, blank[0]), (blank[1], s1)) if blank else ((s0, s1),):
        n = round((b-a)/.23)
        for i in range(n):
            rib(near, "White", path, a+(b-a)*(i+.5)/n, .17, 17.36, 17.88, d, .05, "White shade")
        n = round((b-a)/.5)
        for i in range(n):
            c, w = a+(b-a)*(i+.5)/n, (b-a)/n
            bump(near, "White", path, c, 17.18, .16, d, .06, 5, .5)
            stud(near, "White", path, c+w/2, 16.97, .22, .18, d, .05)


def centre(P, f):
    """Five arched doors under two rows of five windows, set back between the pavilions."""
    far, trim, near = P.wall.far("front"), P.trim.mid("front trim"), P.trim.near("front relief")
    a, b, d = W.pavilion, f.length-W.pavilion, -W.recess
    mid = [f.length/2+W.pitch*(i-2) for i in range(5)]
    arches = [kit.Opening(s, 2.2, W.door, 3.98, 1.1, 8) for s in mid]
    bays = [kit.Opening(s, 2.26, 8.15, 16.85, 0) for s in mid]
    low = limewash(51, W.door, 5.95, .45)
    high = limewash(52, 5, 17.7, .3, [(s-1.2, s+1.2, 8.15, .7) for s in mid], 5)
    skin(far, plain(low, a, b, W.door, 6), f, W.door, 5.95, arches, d, a, b)
    skin(far, plain(high, a, b, 8, 17), f, 5.95, W.roof, bays, d, a, b)
    coat(P, "front", f, W.door, 5.95, low, arches, d, a, b, bare=True)
    coat(P, "front", f, 5.95, 17.7, high, bays, d, a, b, (2.8, 1.8))
    sunk, rings = [], [kit.Opening(s, 1.66, W.door, 4.05, .83, 8) for s in mid]
    skin(P.wall.far("door ring"), "White shade", f, W.door, 5.4, rings, d-.22, a-1.2, b+1.2)
    for i, (s, o, bay, inner) in enumerate(zip(mid, arches, bays, rings)):
        reveal(P.trim.mid("reveals"), "White", f, o, .22, d, False)
        reveal(P.trim.mid("reveals"), "White", f, inner, .5, d-.22, False)
        for g, h in ((1.045, .05), (.875, .06)):
            ring = kit.Opening(s, 2*g, W.door, 4.0, g, 10).outline()
            for u, v in zip(ring, ring[1:]):
                fillet(near, "White", f, u, v, h, d-.22, .035)
        gate(P, f, s, d-.62, inner, i == 2)
        # Upper bay: sunk panel, two windows and the blank panel between them.
        rows = [kit.Opening(s, W.sash, *z, 0) for z in (W.first, W.second)]
        sunk += rows
        reveal(P.trim.mid("reveals"), "White", f, bay, .12, d)
        panel = limewash(60+i, 6.5, bay.spring, .4, [(s-.98, s+.98, z[0]-.15, 1.5) for z in (W.first, W.second)], 5)
        skin(far, plain(panel, s-1.1, s+1.1, 9, 16), f, bay.z-.1, bay.spring+.3, rows, d-.12, *(s+y*(W.pitch/2 if 0 <= i+y <= 4 else 2.4) for y in (-1, 1)))
        coat(P, "sunk panels", f, bay.z, bay.spring, panel, rows, d-.12, s-1.13, s+1.13, (2.6, 1.7), seed=60+i)
        for o in rows:
            window(P, f, o, d-.12)
        block(trim, "White", f, s-1.2, s+1.2, 11.3, 11.42, d-.12, d+.05)
        block(trim, "White", f, s-1.27, s+1.27, 16.86, 16.98, d, d+.09)
        block(near, "White", f, s-.85, s+.85, 11.72, 13.4, d-.12, d-.08)
        for x in (-1, 1):
            block(near, "White", f, s+x*1.2-.05, s+x*1.2+.05, 8.16, 16.86, d, d+.045)
        for j in range(11):
            rib(near, "White", f, s+.177*(j-5), .13, 7.5, 7.95, d+.012, .045, "White shade")
    glass(P, f, sunk, d-.45, 2.6)
    tone = weather.toner(*low, 5, .02)
    for s0, s1 in zip([a+W.proud]+[s+1.1 for s in mid], [s-1.1 for s in mid]+[b-W.proud]):
        block(trim, "White", f, s0, s1, W.door, 1.16, d, d+.05)
        n = 2 if s1-s0 > .8 else 1
        for j in range(n):
            w = (s1-s0)/n
            stud(trim, "White", f, s0+w*(j+.5), 1.44, w-.04, .5, d+.03, .13)
        block(near, tone((s0+s1)/2, 1.2), f, s0, s1, 1.17, 1.7, d, d+.03)
    rustic(P, f, d, a+W.proud, b-W.proud, arches, (1.71, 5.95, 8), .62, relief=tone)
    for s0, s1 in zip(mid, mid[1:]):
        s = (s0+s1)/2
        bump(trim, "White", f, s, 5.09, .43, d+.02, .06, 14, .8)
        bump(near, "White", f, s, 5.09, .445, d+.02, .075, 20, .88)
        bump(near, "White shade", f, s, 5.09, .33, d+.096, .02, 14, .7)
    # The sign band stays blank.
    line = [f.xy(a, d), f.xy(b, d)]
    run(trim, "White", line, [(0, 5.93), (.07, 5.97), (.07, 6.1), (0, 6.13)])
    run(P.wall.far("ledges"), "White", line, [(0, 6.84), (.17, 6.98), (.2, 7.08), (.2, 7.22), (0, 7.45)])
    run(trim, "White", line, [(0, 7.96), (.08, 8.), (.08, 8.13), (0, 8.15)])
    run(near, "White", line, [(0, 6.78), (.05, 6.8), (.08, 6.88)])
    rims(P, "ledge grime", line, (.2, 7.08), (.2, 7.22), .6, 0, 210)
    for s, w in ((-7.9, .9), (-5, .97), (-1.5, 1.3), (1.5, 1.3), (5, .97), (7.9, .9)):
        block(P.wall.mid("parapet blocks"), GRIME(.7), f, f.length/2+s-w/2, f.length/2+s+w/2, 18.96, 19.74, d-.3, d+.05)
        rims(P, "parapet grime", [f.xy(f.length/2+s+x*w/2, d+.05) for x in (-1, 1)], (0, 18.97), (0, 19.74), .7, .3, round(400+s))
    coursing(P, f, 8.7, 17.4, a, b, bays, d)


def coursing(P, path, z0, z1, s0, s1, ops=(), d=0.):
    """Faint plaster courses on the upper walls."""
    n = round((z1-z0)/.56)
    for i in range(n+1):
        z = z0+(z1-z0)*i/n
        for a, b in spans(s0, s1, ops, lambda o: o.w/2+.14 if o.z-.2 < z < o.spring+.2 else 0):
            if b > a:
                kit.quad(P.trim.near("plaster courses"), "White shade", path, a, b, z-.008, z+.008, d+.019)


def gate(P, f, s, d, o, ajar):
    """Iron lattice doors under a fanlight. The middle pair stands open on a white hall."""
    far, mid, near = P.trim.far("glass"), P.awn.mid("gates"), P.awn.near("gates")
    a, b, z0, z1 = s-o.w/2, s+o.w/2, o.z, 3.72
    if ajar:
        q = lambda x, y, z: f.xyz(x, d-y, z)
        hall = P.wall.far("hall")
        l, r, e, h = s-1.7, s+1.7, 3.6, 4.95
        hall.face("Grey stain", q(l-1, e, z0), q(r+1, e, z0), q(r+1, e, h), q(l-1, e, h))
        hall.face("Stone grey", q(l, -.38, z0), q(l, e, z0), q(l, e, h), q(l, -.38, h))
        hall.face("Stone grey", q(r, e, z0), q(r, -.38, z0), q(r, -.38, h), q(r, e, h))
        hall.face("Stone dark", q(l, .1, h), q(l, e, h), q(r, e, h), q(r, .1, h))
        hall.face(TREAD, q(l, .1, z0), q(r, .1, z0), q(r, e, z0), q(l, e, z0))
        door = kit.Opening(s+.35, 1.5, z0, 2.9, .75, 8)
        ring = [f.xyz(x, d-e+.02, z) for x, z in door.outline()]
        P.wall.mid("hall").face(DARK, *ring[::-1])
        for i in range(6):
            block(P.wall.near("hall stair"), "Marble", f, s+.35-.7, s+.35+.7, z0+.17*i, z0+.17*(i+1), d-e+.03, d-e+1.75-.28*i)
        for x in (-.32, 1.02):
            kit.rod(P.wall.near("hall stair"), "White", q(s+x, e-1.7, z0+.9), q(s+x, e-.1, z0+1.95), .045, 6)
            for i in range(7):
                kit.rod(P.wall.near("hall stair"), "White", q(s+x, e-1.65+.24*i, z0+.1), q(s+x, e-1.65+.24*i, z0+.9+.16*i), .035, 5, caps=False)
    else:
        # The cheeks close the view from the side at the far level, which has no reveals.
        kit.quad(far, DARK, f, a-.8, b+.8, z0, 5.4, d-.12)
        for x, e, g in ((a-.8, .38, -.12), (b+.8, -.12, .38)):
            far.face(DARK, f.xyz(x, d+e, z0), f.xyz(x, d+g, z0), f.xyz(x, d+g, 5.4), f.xyz(x, d+e, 5.4))
    edge, inner = ([(s+(x-s)*k, z0+(z-z0)*h) for x, z in o.outline()] for k, h in ((.99, .997), (.88, .966)))
    for q in zip(edge, inner, inner[1:], edge[1:]):
        mid.face("Iron", *[f.xyz(x, d+.004, z) for x, z in q])
    for z in (z1, z1-.3):
        bar(mid, "Iron", f, (a+.03, z), (b-.03, z), .06, d+.008)
    # Fanlight: rays from a scrolled hub, tied by small arches.
    hub, n = z1+.06, 16
    ray = lambda j, r: (s+r*cos(pi*j/n), min(hub+r*1.27*sin(pi*j/n), o.top(s+r*cos(pi*j/n))-.02))
    for j in range(1, n):
        fillet(near, "Iron", f, ray(j, .2), ray(j, .78), .018, d)
        for u, v in ((-.5, 0), (0, .5)) if j % 2 else ():
            lift = lambda k: ray(j+2*k, .56+.09*cos(pi*k))
            fillet(near, "Iron", f, lift(u), lift(v), .02, d+.012, .008)
    for r in (.2, .34):
        for j in range(0, n, 2):
            fillet(near, "Iron", f, ray(j, r), ray(j+2, r), .026, d+.01)
    for y in (-1, 1):
        curl(near, "Iron", f, (s+y*.1, hub+.09), .09, 1.3, .026, d+.022, .012, -pi/2, y, 8)
    for i in range(6):
        c, w = a+.05+(o.w-.1)*(i+.5)/6, (o.w-.1)/6
        for x in (-1, 1):
            fillet(near, "Iron", f, (c-w/2, z1-.15-x*.12), (c+w/2, z1-.15+x*.12), .018, d+.002*x)
    for side in (-1, 1):
        lo, hi = (a, s) if side < 0 else (s, b)
        path, e = f, d
        if ajar:
            hinge = f.xy(a if side < 0 else b, d)
            swing = f.xy(a+.12 if side < 0 else b-.12, d-.82)
            path, e, lo, hi = kit.Line(*((hinge, swing) if side < 0 else (swing, hinge))), 0, 0, .83
        for x in (lo+.05, hi-.05):
            bar(mid, "Iron", path, (x, z0), (x, z1-.3), .06, e+.006)
        for z in (z0+.05, z0+.42, z0+1.25):
            bar(mid, "Iron", path, (lo, z), (hi, z), .05, e+.01)
        kit.quad(near, "Iron light", path, lo+.08, hi-.08, z0+.09, z0+.39, e-.01)
        stud(near, "Iron light", path, (lo+hi)/2, z0+.24, hi-lo-.3, .2, e-.008, .025)
        lo, hi = lo+.08, hi-.08
        w, h, base = (hi-lo)/3, z1-.3-z0-.45, z0+.45
        for i in (1, 2):
            fillet(near, "Iron", path, (lo+w*i, base), (lo+w*i, base+h), .016, e+.004)
        # Long crossing bars, three meshes to a leaf, with a boss where they meet.
        n = 9
        for i in range(-2, n):
            u, v = (max(0, -i), max(0, i)), (min(3, n-i), min(n, i+3))
            if v[0] > u[0]:
                for turn in (1, -1):
                    p = [(lo+w*x if turn > 0 else hi-w*x, base+h*y/n) for x, y in (u, v)]
                    fillet(near, "Iron", path, *p, .018, e+(.012 if turn > 0 else .002))
        for j in range(1, n, 2):
            stud(near, "Iron", path, lo+w*1.5, base+h*(j+.5)/n, .085, .085, e+.02, .02)
        block(near, "Iron", path, (hi if side < 0 else lo)-.06, (hi if side < 0 else lo)+.06, z0+1.16, z0+1.38, e+.016, e+.045)


def console(near, f, x, e):
    """Keystone as a scrolled bracket, wide and deep at the top, with rows of scales down its face."""
    edge = [(0, 4.98), (.1, 4.98), (.155, 5.02), (.17, 5.08), (.15, 5.16), (.125, 5.26), (.135, 5.4), (.175, 5.53), (.25, 5.64),
            (.33, 5.72), (.38, 5.8), (.385, 5.88), (.35, 5.94), (0, 5.94)]
    half = lambda z: .17+.17*(z-4.98)/.96
    q = lambda y, d, z, out=0.: f.xyz(x+y*(half(z)+out), e+d, z)
    for (d0, z0), (d1, z1) in zip(edge, edge[1:]):
        near.face("White", q(-1, d0, z0), q(1, d0, z0), q(1, d1, z1), q(-1, d1, z1))
    near.face("White", *[q(-1, *p) for p in edge[::-1]])
    near.face("White", *[q(1, *p) for p in edge])
    for c, r, n in (((.225, 5.77), .15, 14), ((.095, 5.08), .07, 9)):
        at = lambda i, k: (c[0]+r*(1-.8*i/n)*k*sin(tau*1.4*i/n+1), c[1]+r*(1-.8*i/n)*k*cos(tau*1.4*i/n+1))
        for i in range(n):
            for y in (-1, 1):
                p = [q(y, *u, .012) for u in (at(i, 1), at(i+1, 1), at(i+1, .8), at(i, .8))]
                near.face("Joint", *(p if y > 0 else p[::-1]))
    face = lambda z: next(d0+(d1-d0)*(z-z0)/(z1-z0) for (d0, z0), (d1, z1) in zip(edge[1:], edge[2:]) if z0 <= z <= z1 and z1 > z0)
    for j in range(8):
        z, n = 5.14+.082*j, 3+j % 2
        for i in range(n):
            c, w = (i+.5)/n*2-1, .92/n
            scale = lambda u, h, out: f.xyz(x+(c+u*w)*half(z)*.92, e+face(z+h)+out, z+h)
            near.face("White", scale(-1, .04, .006), scale(-.6, -.03, .024), scale(.6, -.03, .024), scale(1, .04, .006))


def pavilion(P, f, x):
    """End pavilion: arched window with a hood below, stud frame and sash above, lettered frieze left blank."""
    trim, near = P.trim.mid("front trim"), P.trim.near("front relief")
    a, b, e = x-W.pavilion/2, x+W.pavilion/2, W.proud
    arch = kit.Opening(x, 2.06, .68, 3.97, 1.03, 8)
    sash, panel = kit.Opening(x, 1.62, 8.28, 10.85, 0), kit.Opening(x, 1.66, 11.4, 12.62, 0)
    low = limewash(round(70+x), 0, 5.95, .45, [(x-1.03, x+1.03, .7, .6)])
    high = limewash(round(80+x), 5, 16.5, .3, [(x-1.05, x+1.05, 8.13, .7), (a-e, b+e, 6.8, .7), (x-1.7, x+1.7, 8.0, .8)], 5)
    skin(P.wall.far("front"), plain(low, a, b, 0, 6), f, -FOOT, 5.95, [arch], e, a-e, b+e)
    skin(P.wall.far("front"), plain(high, a, b, 6, 7), f, 5.95, W.ledge, [], e, a-e, b+e)
    skin(P.wall.far("front"), plain(high, a, b, 8, 16), f, W.ledge, W.roof, [sash, panel], 0, a, b)
    coat(P, "front", f, .67, 5.95, low, [arch], e, a-e, b+e, bare=True)
    coat(P, "front", f, 5.95, 6.86, high, [], e, a-e, b+e)
    coat(P, "front", f, 7.3, 16.5, high, [sash, panel], 0, a, b, (2.8, 1.7))
    # Ground floor.
    reveal(P.trim.mid("reveals"), "White", f, arch, .5, e)
    kit.quad(P.wall.far("aprons"), "White shade", f, x-3.5, x+3.5, .4, 1.7, e-.38)
    kit.quad(P.trim.far("glass"), DARK, f, x-3.5, x+3.5, 1.2, 5.3, e-.5)
    block(trim, "White", f, x-1.03, x+1.03, 1.62, 1.74, e-.5, e-.3)
    block(near, "White", f, x-1.03, x+1.03, 1.7, 1.76, e-.4, e-.265)
    for y in (-1, 1):
        kit.quad(trim, "White", f, x+y*.915-.115, x+y*.915+.115, 1.74, 4.5, e-.46)
        block(near, "White", f, x+y*.93-.1, x+y*.93+.1, .7, 1.62, e-.38, e-.29)
        rib(near, "White", f, x+y*.79, .05, 1.76, 4.6, e-.455, .035)
    casement(P.trim.mid("sashes"), P.trim.near("panes"), f, x, 1.6, 1.74, 3.9, e-.48, 5)
    grille(P.awn.near("window bars"), f, x, 1.6, 1.76, 3.75, e-.4, .18)
    for y in (-.52, 0, .52):
        for w, z0, z1, out in ((.2, .8, .9, .09), (.13, .9, 1.42, .065), (.17, 1.42, 1.48, .08), (.21, 1.48, 1.62, .1)):
            block(near, "White", f, x+y-w/2, x+y+w/2, z0, z1, e-.38, e-.38+out)
    block(near, "White", f, x-1.03, x+1.03, .68, .8, e-.38, e-.27)
    domed_awning(P, f, x, 1.06, 3.97, 3.45, e+.01)
    for s0, s1 in ((a-e, x-1.03), (x+1.03, b+e)):
        block(trim, "White", f, s0, s1, .68, 1.13, e, e+.035)
        run(near, "White", [f.xy(s0, e+.03), f.xy(s1, e+.03)], [(0, 1.08), (.03, 1.1), (.03, 1.14), (0, 1.17)])
    rustic(P, f, e, a-e, b+e, [arch], relief=weather.toner(*low, 6, .02))
    q = lambda s, y, z: f.xyz(x+s, e+y, z)
    lo, hi = [(-.16, 0, 5.03), (.16, 0, 5.03), (.16, .06, 5.03), (-.16, .06, 5.03)], [(-.3, 0, 5.9), (.3, 0, 5.9), (.3, .22, 5.9), (-.3, .22, 5.9)]
    for i, j in ((3, 2), (2, 1), (0, 3)):
        trim.face("White", q(*lo[i]), q(*lo[j]), q(*hi[j]), q(*hi[i]))
    console(near, f, x, e)
    # Relief band: plain fans between scrolls, not the original carving.
    block(trim, "White", f, x-1.75, x+1.75, 6.18, 6.74, e, e+.03)
    run(near, "White", [f.xy(x-1.8, e+.028), f.xy(x+1.8, e+.028)], [(0, 6.69), (.05, 6.71), (.05, 6.76), (0, 6.79)], caps=True)
    for i in range(5):
        c = x-1.75+.7*(i+.5)
        bump(near, "White", f, c, 6.58, .1, e+.03, .075, 6, .4)
        for y in (-1, 1):
            curl(near, "White", f, (c+y*.24, 6.6), .085, 1.2, .045, e+.03, .04, -pi/2, y, 5)
            stud(near, "White", f, c+y*.29, 6.33, .12, .24, e+.03, .045)
        for j in range(6):
            t = radians(-170+32*j)
            u, v = (c+.09*cos(t), 6.58+.09*sin(t)), (c+.29*cos(t), 6.58+.34*sin(t))
            w = -.08*sin(t), .08*cos(t)
            m = u[0]*.35+v[0]*.65, u[1]*.35+v[1]*.65
            top = f.xyz(m[0], e+.085, m[1])
            for g in ((u, (m[0]-w[0], m[1]-w[1])), ((m[0]-w[0], m[1]-w[1]), v), (v, (m[0]+w[0], m[1]+w[1])), ((m[0]+w[0], m[1]+w[1]), u)):
                near.face("White", f.xyz(g[0][0], e+.03, g[0][1]), f.xyz(g[1][0], e+.03, g[1][1]), top)
    # Stud frame.
    for i in range(10):
        for y in (-1, 1):
            stud(trim, "White", f, x+y*1.375, 8.2+.547*(i+.5), .5, .5, .02, .22)
        if 0 < i < 5:
            stud(trim, "White", f, x-1.375+.55*i, 8.2+.547*9.5, .5, .5, .02, .22)
    for y in (-1, 1):
        block(near, "White", f, x+y*1.375-.28, x+y*1.375+.28, 8.16, 13.68, 0, .03)
    block(near, "White", f, x-1.09, x+1.09, 13.13, 13.68, 0, .03)
    for y in (-1.71, -1.045, 1.045, 1.71):
        block(near, "White", f, x+y-.03, x+y+.03, 8.16, 13.72 if abs(y) > 1.5 else 13.1, 0, .07)
    block(near, "White", f, x-1.74, x+1.74, 13.68, 13.75, 0, .08)
    reveal(P.trim.mid("reveals"), "White", f, panel, .1)
    kit.quad(P.wall.far("aprons"), "White", f, x-2.6, x+2.6, 11.2, 12.8, -.1)
    for g in ((-.96, -.83, 11.27, 12.75), (.83, .96, 11.27, 12.75), (-.83, .83, 12.62, 12.75), (-.83, .83, 11.27, 11.4)):
        block(near, "White", f, x+g[0], x+g[1], *g[2:], 0, .06)
    reveal(P.trim.mid("reveals"), "White", f, sash, .35)
    casement(P.trim.mid("sashes"), P.trim.near("panes"), f, x, sash.w, sash.z, sash.spring, -.33)
    glass(P, f, [sash], -.35, 2.6)
    awning(P, f, x, 1.92, 10.92, .1, .95, 1.1)
    for i in range(18):
        for y in (-.92, .92):
            stud(near, "White", f, x+y, 8.3+.15*(i+.5), .16, .15, .012, .07)
    for i in range(13):
        stud(near, "White", f, x+.15*(i-6), 11.04, .15, .16, .012, .08)
    block(trim, "White", f, x-1.02, x+1.02, 8.13, 8.28, 0, .12)
    for i in range(11):
        rib(near, "White", f, x+.177*(i-5), .13, 7.45, 7.95, .012, .045, "White shade")
    coursing(P, f, 8.7, 16.3, a, b, [kit.Opening(x, 3.2, 8.2, 13.6, 0)])
    block(trim, "White", f, x-1.17, x+1.17, 16.9, 17.9, .0, .09)
    frieze(P, f, a+.05, b-.05, .05, (x-1.2, x+1.2))


def sides(P, ring):
    """Returns, side and rear walls. The rear one stands behind the raised walk."""
    m = corners(ring, True)
    for i in (1, 3, *range(5, 15)):
        path = kit.Line(ring[i], ring[(i+1) % 15])
        ext = lambda j: (m[j % 15][0]*path.u[0]+m[j % 15][1]*path.u[1])*W.proud
        floors, *cols = SIDES.get(i, ("",))
        row = lambda n, z: [kit.Opening(s, W.sash, *z, 0) for s in cols] if n in floors else []
        low, high = row("0", W.ground), row("1", W.first)+row("2", W.second)
        small = [kit.Opening(*o, 0) for o in SMALL.get(i, ())]
        wall, behind, seen = P.wall.far("sides"), 6 <= i <= 9, i in (1, 3, 5, 6, 13, 14)
        sills = [(o.s-o.w/2-.12, o.s+o.w/2+.12, o.z-.15, 1.4) for o in high+small+low]
        finish = limewash(90+i, -FOOT, 17.7, .4, sills, 7)
        if not behind:
            s0, s1 = 0 if i == 3 else ext(i), path.length if i == 1 else 1.5 if i == 5 else path.length+ext(i+1)
            skin(wall, plain(finish, 0, path.length, 0, 6), path, -FOOT, W.ledge, low, W.proud, s0, s1)
            if i == 10:
                wall.face("White", *[path.xyz(s0, d, z) for d, z in ((0, -FOOT), (W.proud, -FOOT), (W.proud, W.ledge), (0, W.ledge))])
            rustic(P, path, W.proud, s0, s1, low, size=1.08 if seen else 3.4, relief=weather.toner(*finish, i, .02) if seen and i != 6 else None)
            for o in low:
                window(P, path, o, W.proud, LOW, fine=i > 12)
                grille(P.awn.near("window bars"), path, o.s, o.w, o.z, o.spring, W.proud-.1, .2 if i == 14 else .35)
            glass(P, path, low, W.proud-.32)
        z0 = 7.2 if behind else W.ledge
        skin(wall, plain(finish, 0, path.length, 8, 17), path, z0, W.roof, high+small)
        if seen:
            coat(P, "side coat", path, z0, 16.7 if i in (1, 3, 5, 14) else 17.7, finish, high+small, cells=(3.2, 2.4), seed=i)
        else:
            weather.skin(P.wall.near("side coat"), path, z0, 17.7, *finish, high+small, cell=lambda s, z: 2.2 if z < 10 else 4., lift=.01, relief=.004, seed=i)
        glass(P, path, high+small, -.32)
        for o in high:
            window(P, path, o, rows=5 if i in (5, 6, 14) else 3, fine=i in (5, 6, 13, 14))
            for j in range(9) if o.z < 9 and i in (5, 14) else ():
                rib(P.trim.near("front relief"), "White", path, o.s+.18*(j-4), .13, 7.5, 7.93, .012, .045, "White shade")
        for o in small:
            window(P, path, o, hood=None, rows=2)
        if i in (5, 14):
            coursing(P, path, 8.7, 16.3, 0, path.length, high)


def crown(P, f, ring):
    """Mouldings, garlands and parapet round the tall block."""
    far, mid = P.wall.far("ledges"), P.trim.mid("mouldings")
    rest, front = ring[6:], [f.xy(W.pavilion, -W.recess), f.xy(f.length-W.pavilion, -W.recess)]
    ends = [ring[14], *ring[:3]], ring[3:7]
    base = ring[10:]+ring[:3], [*ring[3:6], kit.Line(ring[5], ring[6]).xy(1.5)]
    top, lid = GRIME(1.), GRIME(.55)
    run(P.wall.far("parapet"), top, ring, [(0, W.roof), (0, W.parapet), (-.35, W.parapet), (-.35, W.roof)], True)
    # Parapet under open sky, taller above the theatre. The rear walls get wider strips.
    rims(P, "parapet grime", ring[9:]+ring[:7], (.003, 18.9), (.003, W.parapet), 1., [.6, 3., 3., 2., .5, *[.3]*7], 300)
    rims(P, "parapet grime", ring[6:10], (.013, 18.9), (.013, W.parapet+.38), 1., .45, 330)
    for q in (rest, front):
        run(far, ["White", lid, lid, "White stain"], q, [(0, 17.86), (.47, 18.14), (.5, 18.68), (.58, 18.82), (0, 18.98)])
        run(mid, "White", q, [(0, 17.62), (.05, 17.64), (.07, 17.76), (0, 17.79)])
        rims(P, "cornice grime", q, (.47, 18.14), (.5, 18.68), .5, .4 if q is front else [.4, .4, .4, .4, 3., 3., 2., .6], 240)
        for a, b in zip(q, q[1:]):
            path = kit.Line(a, b)
            if a not in ring[10:12]:
                swags(P.trim.near("garlands"), path, .5, path.length-.4, .48, 5 if q is front else 4 if a in (ring[6], ring[13]) else 2)
    for q in ends:
        run(far, ["White", lid, "White stain"], q, [(.05, 17.86), (.52, 18.12), (.52, 18.7), (0, 18.78)])
        run(mid, "White", q, [(0, 16.46), (.08, 16.5), (.12, 16.62), (.2, 16.68), (.2, 16.78), (.05, 16.86), (.05, 17.92)])
        rims(P, "cornice grime", q, (.52, 18.12), (.52, 18.7), .7, .32, 260)
        run(P.trim.near("mouldings"), "White", q, [(.3, 18.0), (.36, 18.0), (.39, 18.05)])
    # The block above the theatre carries a taller parapet.
    run(far, top, ring[6:10], [(.01, 19.4), (.01, W.parapet+.38), (-.36, W.parapet+.38), (-.36, W.roof)], caps=True)
    for i, blocks in ((10, 5), (11, 4), (12, 6)):
        path = kit.Line(ring[i], ring[i+1])
        for j in range(blocks):
            c = path.length*(j+.5)/blocks
            block(P.wall.near("parapet blocks"), "White stain", path, c-.5, c+.5, 19.02, W.parapet+.1, -.3, .05)
    for i in (1, 3, 5, 14):
        path = kit.Line(ring[i], ring[(i+1) % 15])
        frieze(P, path, .1, path.length-.1, .05)
    for q in base:
        run(far, "White", q, [(.12, 6.82), (.5, 7.04), (.5, 7.18), (0, 7.36)])
        run(mid, "White", q, [(.12, 5.93), (.19, 5.97), (.2, 6.08), (.12, 6.12)])
        run(mid, "White", q, [(0, 7.96), (.07, 8.), (.07, 8.12), (0, 8.15)])
        run(mid, "White", q, [(.2, -FOOT), (.2, .6), (.12, .67)])
        run(P.trim.near("mouldings"), "White", q, [(.12, 6.72), (.17, 6.75), (.2, 6.86)])
        rims(P, "ledge grime", q, (.5, 7.04), (.5, 7.18), .7, 0, 280)
    # Plinth of the outer walls down to the brick. The one above the steps is clean.
    for i in (5, 14):
        a, b = ((ring[k % 15][0]+n[0]*.2, ring[k % 15][1]+n[1]*.2) for k, n in ((k, corners(ring, True)[k % 15]) for k in (i, i+1)))
        path, z = kit.Line(a, b), -RISE*STEPS
        weather.skin(P.wall.near("plinth coat"), path, z, .6, *limewash(320+i, z, .6, .3, (), -2), cell=.62, lift=.008, s1=1.6 if i == 5 else None, seed=i)
    for i in range(6, 10):
        run(mid, "White", ring[i:i+2], [(0, 7.96), (.07, 8.), (.07, 8.12), (0, 8.15)])


def court(P, ring):
    """Inner court, open to the sky. No photograph shows it, so it stays plain."""
    low = -RISE*STEPS
    P.step.far("court").face("Paving", *[(*p, low) for p in ring[::-1]])
    run(P.roof.mid("court curb"), "White shade", ring, [(0, W.roof), (0, 18.75), (-.3, 18.75), (-.3, W.roof)], True)
    for a, b in zip(ring, ring[1:]+ring[:1]):
        path = kit.Line(a, b)
        kit.quad(P.wall.far("court"), "White", path, 0, path.length, low, W.roof)
        n = round(path.length/3.3)
        for z0, z1 in (W.ground, W.first, W.second):
            for i in range(n):
                s = path.length*(i+.5)/n
                kit.quad(P.trim.mid("court windows"), DARK, path, s-.7, s+.7, z0, z1, .012)


def roofs(P, ring, yard, wing):
    """Flat roofs behind the parapets, the stair box and an aerial."""
    far, mid, near = P.roof.far("roof"), P.roof.mid("roof"), P.roof.near("roof")
    far.face("Roof grey", *[(*p, W.roof) for p in (*ring[13:], *ring[:11], yard[3], yard[4], yard[0])])
    far.face("Roof grey", *[(*p, W.roof) for p in (*ring[10:14], *yard[:4])])
    far.face("Roof grey", *[(*p, W.wing) for p in wing[::-1]])
    path = kit.Line(ring[12], ring[13])
    kit.slab(far, "White", path, 1.4, 7., W.roof, 22.9, -8.6, -4.5, "Roof grey", bottom=False)
    kit.slab(mid, "White shade", path, 1.25, 7.15, 22.9, 23.15, -8.75, -4.35)
    kit.quad(mid, "Soot", path, 5.1, 6.5, 20.9, 21.9, -4.49)
    for i in range(6):
        bar(near, "White", path, (5.1+.28*i, 20.9), (5.1+.28*i, 21.9), .09, -4.47)
        bar(near, "White", path, (5.1, 20.9+.2*i), (6.5, 20.9+.2*i), .07, -4.46)
    kit.quad(mid, WOOD, path, 2.2, 3.1, W.roof, 20.4, -4.49)
    kit.rod(near, STEEL, path.xyz(12.5, -5, W.roof), path.xyz(12.5, -5, 22.2), .03, 5)
    for i in range(4):
        kit.rod(near, STEEL, path.xyz(12.1+.05*i, -5, 21.2+.25*i), path.xyz(12.9-.05*i, -5, 21.2+.25*i), .012, 3)
    for s, d in ((9.5, -3), (17, -4), (22, -3.2)):
        kit.lathe(mid, "White shade", path.xy(s, d), W.roof, [(.16, 0), (.16, .7), (.26, .74), (.22, .9), (0, .98)], 8)


def theatre(P, wing):
    """Low wing with piers between sunk bays, a panelled parapet and a row of urns.

    The plaza side carries canvas on both floors. The south side, across the gap from the vaults, has hoods on the
    ground floor and one tall opening down to the brick."""
    far, trim, near = P.wall.far("wing"), P.trim.mid("wing trim"), P.trim.near("wing trim")
    brick = -RISE*STEPS
    walls = (([2.93+3.72*k for k in range(4)], 1.04, 1.72, ()), ([3.6+2.6*k for k in range(4)], .93, 1.4, (0, 1.1, 1.9, 13.1, 13.9, 15.)),
             ([2.3+3.9*k for k in range(5)], 1.04, 1.72, ()))
    urns = [1.04+3.72*k for k in range(5)], [2.3+2.6*k for k in range(5)], [.35+3.9*k for k in range(6)]
    for i, (a, b, (bays, half, wide, edge), tops) in enumerate(zip(wing, wing[1:], walls, urns)):
        path = kit.Line(a, b)
        n = path.length
        door = [kit.Opening(bays[0], 1.66, .19, 3.1, 0)] if i == 0 else [kit.Opening(bays[2], 1.4, brick+.14, 3.4, 0)] if i == 1 else []
        low = [kit.Opening(s, wide, 1.15, 3.4, 0) for s in bays if i < 2 and all(s != o.s for o in door)]
        high = [kit.Opening(s, min(wide, 1.53), 4.8, 5.92, 0) for s in bays]
        finish = limewash(120+i, brick-.35, 6.83, .2, [(o.s-o.w/2-.12, o.s+o.w/2+.12, o.z-.15, .3) for o in low+high])
        tone = weather.toner(*finish, 20+i, .025)
        skin(far, plain(finish, 0, n, 0, 6.8), path, -FOOT, W.wing, door+low+high)
        # The panes stop on each side of the door, which stands deeper than they do.
        before, after = ([o for o in low if (o.s > q.s) == k] for q in door or low[:1] for k in (False, True)) if low else ((), ())
        for ops, d, side, ends in (before, -.32, 1.1, ""), (after, -.32, 1.1, "b"), (high, -.32, 3., "b" if door else ""), (door, -.45, 2., "b"):
            glass(P, path, ops, d, side, ends)
        for o in low+high:
            window(P, path, o, hood=WING if i == 0 or i == 1 and o in low else None, rows=4 if o in low else 2)
            grille(P.awn.near("window bars"), path, o.s, o.w, o.z, o.spring, -.08, .18 if i < 2 else .3)
        breaks = [0, *[x for s in bays for x in (s-half, s+half)], n] if not edge else [*edge[:3], *[x for s in bays for x in (s-half, s+half)], *edge[3:-1], n]
        # Sunk bays between the piers, then one strip under the cornice.
        foot = brick-.02 if i < 2 else 4.2
        for s0, s1 in zip(breaks[1::2], breaks[2::2]):
            coat(P, "wing coat", path, foot, 6.0, finish, [o for o in door+low+high if s0 < o.s < s1], 0, s0-.02, s1+.02,
                 (2.6, 1. if i < 2 else 1.5), seed=round(10*s0)+i)
        coat(P, "wing coat", path, 5.98, 6.95, finish, (), 0, 0, n, (3.2, 1.3), seed=30+i)
        for s0, s1 in zip(breaks[::2], breaks[1::2]):
            s0, s1 = s0-(.1 if s0 == 0 and i else 0), s1+(.1 if s1 == n and i < 2 else 0)
            kit.slab(P.wall.mid("wing piers"), plain(finish, s0, s1, 0, 6), path, s0, s1, -FOOT, 5.95, -.02, .1, back=False, bottom=False)
            rustic(P, path, .1, s0, s1, z=(.7, 5.95, 10), size=2.2, relief=tone)
            kit.slab(trim, "White", path, s0-.04, s1+.04, -FOOT, .62, 0, .15, back=False, bottom=False)
            if i < 2:
                weather.skin(P.wall.near("plinth coat"), path, brick if i or s0 > 9 else -.2, .62, *limewash(140+i, brick-.25, .62, .25, (), -2),
                             cell=.42, lift=.006, d=.15, s0=s0-.04, s1=s1+.04, seed=round(10*s0+3)+i)
            # The string course and the band above it step out round each pier.
            if i > 1:
                continue
            block(near, tone((s0+s1)/2, 6.5), path, s0, s1, 6.2, 6.88, 0, .055)
            block(near, "White", path, s0, s1, 7.4, 8.13, 0, .06)
            q = [path.xy(s0, 0), path.xy(s0, .1), path.xy(s1, .1), path.xy(s1, 0)]
            run(near, "White", q, [(0, 5.94), (.13, 5.99), (.13, 6.08), (.17, 6.12), (.17, 6.2), (.05, 6.25)])
        for j, s in enumerate(bays):
            block(near, "White", path, s-.85, s+.85, 3.98, 4.06, 0, .035)
            pierced = i == 0 and j % 2
            for g in ((s-.63, s+.63, 8., 8.06), (s-.63, s+.63, 7.5, 7.56), (s-.63, s-.57, 7.56, 8.), (s+.57, s+.63, 7.56, 8.)):
                kit.slab(near, "White", path, *g, 0, .05, back=False, ends=False)
            kit.quad(trim, "Soot" if pierced else "White stain", path, s-.57, s+.57, 7.56, 8., .02)
            for x in range(7) if pierced else ():
                bar(near, "White stain", path, (s-.57+.19*x, 7.56), (s-.57+.19*x, 8.), .07, .03)
                bar(near, "White stain", path, (s-.57, 7.56+.073*x), (s+.57, 7.56+.073*x), .03, .036)
        for s in tops:
            block(near, "White stain", path, s-.32, s+.32, 7.4, W.rail+.02, .06, .115)
            kit.box(trim, "White", path.xy(s, -.17), degrees(atan2(path.u[1], path.u[0])), (.62, .56), W.rail, 8.84)
            if i < 2:
                kit.box(near, "White shade", path.xy(s, -.17), degrees(atan2(path.u[1], path.u[0])), (.7, .64), W.rail-.01, 8.74)
            urn(P, path.xy(s, -.17), 8.84, 10 if i > 1 else 18)
        streets(P, path, i)
    lip, cope, band = GRIME(.8), GRIME(1.), GRIME(.4)
    run(far, ["White", "White", lip, "White stain"], wing, [(0, 6.83), (.12, 6.9), (.42, 7.08), (.45, 7.3), (0, 7.42)])
    run(P.wall.far("wing parapet"), [band, cope, cope, "White stain", band], wing, [(0, W.wing), (0, 8.12), (.08, 8.2), (.08, W.rail), (-.42, W.rail), (-.42, W.wing)])
    run(trim, "White", wing, [(0, 5.95), (.13, 5.99), (.13, 6.08), (.17, 6.12), (.17, 6.2), (0, 6.24)])
    rims(P, "cornice grime", wing, (.42, 7.08), (.45, 7.3), .8, 0, 400)
    rims(P, "parapet grime", wing, (.08, 8.2), (.08, W.rail), 1., (.24, .24, .8), 420)
    rims(P, "wing coat", wing, (0, 7.42), (0, 8.12), .4, (.5, .5, 1.6), 440)
    entrance(P, kit.Line(*wing[:2]), walls[0][0][0])
    south(P, kit.Line(*wing[1:3]), walls[1][0][2])


def entrance(P, path, s):
    """Timber doors under a canvas tunnel on two posts."""
    trim, near = P.trim.mid("wing trim"), P.trim.near("wing trim")
    reveal(P.trim.mid("reveals"), "White", path, kit.Opening(s, 1.66, .19, 3.1, 0), .45, floor=False)
    leaves(trim, near, path, s, 1.66, .2, 3.08, -.43)
    for x in (-.1, .1):
        kit.rod(near, "Bronze", path.xyz(s+x, -.33, 1.2), path.xyz(s+x, -.33, 1.65), .016, 6)
        for z in (1.22, 1.63):
            kit.rod(near, "Bronze", path.xyz(s+x, -.37, z), path.xyz(s+x, -.33, z), .012, 4, caps=False)
    tunnel(P, path, s, 1.02, 2.95, 1.55)


def leaves(trim, near, path, s, w, z0, z1, d):
    """Pair of dark timber doors with raised panels and studs."""
    for y in (-1, 1):
        c, half = s+y*w/4, w/4-.015
        block(trim, WOOD, path, c-half, c+half, z0, z1, d, d+.05)
        k = [z0+.12, z0+(z1-z0)*.34, z0+(z1-z0)*.4, z1-.12]
        for a, b in (k[:2], k[2:]):
            for x in (-1, 1):
                u, v = sorted((c+x*.03, c+x*(half-.07)))
                block(near, "Timber black", path, u, v, a, b, d+.05, d+.06)
                stud(near, WOOD, path, (u+v)/2, (a+b)/2, v-u-.05, b-a-.08, d+.061, .025)
        for z in (z0+.06, z0+(z1-z0)*.37, z1-.06):
            for x in range(4):
                stud(near, "Iron", path, c-half+.07+(2*half-.14)*x/3, z, .035, .035, d+.05, .015)


def south(P, path, s):
    """Foot of the south wall in the gap beside the vaults: the tall opening, pipes, and weeds on the cornice."""
    trim, near, brick = P.trim.mid("wing trim"), P.trim.near("wing trim"), -RISE*STEPS
    hole = kit.Opening(s, 1.4, brick+.14, 3.4, 0)
    reveal(P.trim.mid("reveals"), "White", path, hole, .45, floor=False)
    block(P.step.far("steps"), RISER, path, s-.86, s+.86, brick-.02, brick+.14, -.45, .34)
    leaves(trim, near, path, s, 1.4, hole.z+.01, 2.5, -.43)
    block(trim, WOOD, path, s-.7, s+.7, 2.5, 2.62, -.44, -.34)
    grille(P.awn.near("window bars"), path, s, 1.34, 2.64, 3.38, -.38, .12)
    for q in ((s-.86, s-.7, hole.z, 3.4), (s+.7, s+.86, hole.z, 3.4), (s-.86, s+.86, 3.4, 3.56)):
        block(near, "White", path, *q, 0, .045)
    # Pipes run up the pier from the condensers that the vaults module stands in the gap.
    pipe, up = P.furn.near("pipes"), lambda s, *pts: [path.xyz(s+x, d, z) for x, d, z in pts]
    cable(pipe, "White", up(10.05, (-.3, .5, -.45), (0, .195, -.2), (0, .195, .68), (0, .15, .76), (0, .15, 5.85), (0, .3, 6.3), (0, .52, 7.), (0, .52, 7.6), (0, .16, 8.75), (0, -.6, 8.8)), .03)
    cable(pipe, "Iron light", up(10.16, (.2, .5, -.35), (0, .18, 0), (0, .18, .68), (0, .14, .75), (0, .14, 5.85), (0, .28, 6.3), (0, .49, 7.), (0, .49, 7.5)), .014)
    # Weeds root in the wet corner of the cornice.
    corner = path.xy(0)
    for k, (x, y, z, h) in enumerate(((-.24, -.2, 7.36, .3), (.1, -.36, 7.34, .22), (.5, -.3, 7.36, .26), (-.3, .5, 7.36, .24), (-.02, .12, W.rail, .3), (.3, .16, W.rail, .2))):
        kit.flora.tuft(P.furn.near("weeds"), (corner[0]+x, corner[1]+y), z, h, 40+k, 9)


def streets(P, path, i):
    """Small loose things on the wing walls: boards, a tap and vents."""
    mid = P.furn.mid("wall boards")
    for s, z, mat in ((.95, 2.25, "Plaque"), (.95, 1.65, "Marble")) if i == 0 else ():
        block(mid, mat, path, s-.16, s+.16, z, z+.42, .13, .15)
    for s in ((4.9,), (7.5,), (4.3, 12.1))[i]:
        block(mid, "White shade", path, s-.13, s+.13, 5.35, 5.6, .13, .17)


def tunnel(P, path, s, r, spring, out):
    """Barrel canopy with closed scalloped edges on thin posts."""
    n, hem = 8, spring-.14
    at = lambda i, d, k=0, n=n: path.xyz(s-(r-k)*cos(pi*i/n), d, spring+(r-k)*.95*sin(pi*i/n))
    for part, mat, k, turn in ((P.awn.far("canvas"), NAVY, 0, 1), (P.awn.mid("canvas lining"), LINING, .015, -1)):
        for i in range(n):
            part.face(mat, *[at(i, out, k), at(i+1, out, k), at(i+1, 0, k), at(i, 0, k)][::turn])
        for x, i in ((-1, 0), (1, n)):
            low = [path.xyz(s+x*(r-k), d, hem) for d in (0, out)]
            part.face(mat, *[low[0], low[1], at(i, out, k), at(i, 0, k)][::-x*-turn])
    P.awn.far("canvas").face(NAVY, path.xyz(s-r, out, hem), path.xyz(s+r, out, hem), *[at(i, out) for i in range(n, -1, -1)])
    P.awn.mid("canvas lining").face(LINING, *[at(i, out-.015) for i in range(n+1)], path.xyz(s+r, out-.015, hem), path.xyz(s-r, out-.015, hem))
    # Close up the cloth sags between three bows.
    near, bows, m = P.awn.near("canvas"), 3, 16
    cloth = lambda i, j: at(i, .012+(out+.004)*j/(2*bows), -.045+.028*(j % 2)*sin(pi*i/m), m)
    for j in range(2*bows):
        for i in range(m):
            near.face(NAVY, cloth(i, j+1), cloth(i+1, j+1), cloth(i+1, j), cloth(i, j))
    near.face(NAVY, *[path.xyz(s+x*(r+.045), out+.016, hem) for x in (-1, 1)], *[at(i, out+.016, -.045, m) for i in range(m, -1, -1)])
    for x in (-1, 1):
        low = [path.xyz(s+x*(r+.045), d, hem) for d in (.012, out+.016)]
        i = 0 if x < 0 else m
        near.face(NAVY, *[low[0], low[1], at(i, out+.016, -.045, m), at(i, .012, -.045, m)][::-x])
    r += .045
    scallops(P.awn.near("canvas hems"), path, [(s-r, .012, hem), (s-r, out+.016, hem), (s+r, out+.016, hem), (s+r, .012, hem)], .22)
    seams = P.awn.near("canvas seams")
    for d in (.35, .69, 1.01):
        for i in range(8):
            kit.rod(seams, PIPING, at(i, .012+out*d, -.05, 8), at(i+1, .012+out*d, -.05, 8), .009, 3, caps=False)
    for x in (-1, 1):
        kit.rod(seams, PIPING, path.xyz(s+x*r, .012, spring), path.xyz(s+x*r, out+.02, spring), .008, 3, caps=False)
    kit.rod(seams, PIPING, path.xyz(s-r, out+.018, spring), path.xyz(s+r, out+.018, spring), .008, 3, caps=False)
    for i in range(1, 4):
        kit.rod(seams, PIPING, path.xyz(s, out+.018, spring), at(i, out+.018, -.045, 4), .008, 3, caps=False)
    r -= .045
    for x in (-1, 1):
        kit.rod(P.awn.mid("canopy posts"), STEEL, path.xyz(s+x*(r-.03), out-.04, .17), path.xyz(s+x*(r-.03), out-.04, spring), .024, 6)
        kit.rod(P.awn.mid("canopy posts"), STEEL, path.xyz(s+x*(r-.03), 0, spring), path.xyz(s+x*(r-.03), out-.04, spring), .018, 5)
        kit.lathe(P.awn.near("canopy posts"), STEEL, path.xy(s+x*(r-.03), out-.04), .17, [(.07, 0), (.07, .02), (.03, .035)], 8)


def dome(P, f, ring):
    """Smooth ribbed dome with a crest of spikes, cut by the tall block."""
    s, d, r, z, h, e = W.dome
    at = lambda t, r: (s+r*cos(t), d-r*sin(t))
    local = lambda p, axis: (p[0]-f.a[0])*axis[0]+(p[1]-f.a[1])*axis[1]
    side, east = local(ring[7], f.u)-.05, local(ring[8], f.n)+.05
    hidden = lambda q: q[0] < side and q[1] > east
    form = lambda t: (r*cos(t)**e, z+h*sin(t)**e) if t < pi/2-1e-6 else (0, z+h)
    # Close up, the side towards the plaza gets finer faces than the one towards the sea.
    fine = [*(170+2.5*i for i in range(80)), *(370+10*i for i in range(16))]
    for part, turns, rows, out in ((P.roof.far("dome"), [360*i/14 for i in range(14)], (0, 20, 48, 72, 90), 0),
                                   (P.roof.mid("dome"), range(0, 360, 10), (0, 8, 20, 34, 48, 60, 72, 90), .05),
                                   (P.roof.near("dome"), fine, (0, 2, 4.5, 7.5, 11, 14.5, 18, 21.5, 25, 28.5, 32, 35.5, 39, 43, 47, 51.5, 56, 60), .1)):
        prof = [(r, W.wing), *[form(radians(t)) for t in rows]]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            for a, b in zip(turns, [*turns[1:], turns[0]+360]):
                quad = [(*at(radians(t), q+out*(q > 0)), y+out) for t, q, y in ((a, r0, z0), (b, r0, z0), (b, r1, z1), (a, r1, z1))]
                if not all(hidden(q) for q in quad):
                    part.face("White", *dict.fromkeys(f.xyz(*q) for q in quad))
    mid, near = P.roof.mid("dome ribs"), P.roof.near("dome ribs")
    for part, steps, wide, rise in ((mid, (0, 6, 14, 24, 36, 50, 66), .13, .2), (near, (0, 3, 6, 10, 14, 19, 24, 30, 36, 43, 50, 58, 66), .15, .24)):
        for k in range(8):
            t = radians(15+45*k)
            prof = [form(radians(x)) for x in steps]
            for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
                q = lambda r, z, w, o: f.xyz(*(lambda p: (p[0]-w*sin(t), p[1]-w*cos(t)))(at(t, r+o)), z+o)
                if not hidden(at(t, r0)):
                    for (w0, o0), (w1, o1) in zip(((-wide-.08, .08), (-wide, rise), (wide, rise)), ((-wide, rise), (wide, rise), (wide+.08, .08))):
                        part.face("White", q(r0, z0, w0, o0), q(r0, z0, w1, o1), q(r1, z1, w1, o1), q(r1, z1, w0, o0))
    t = next(radians(x/2) for x in range(180) if form(radians(x/2))[0] < 3.05)
    top = form(t)[1]
    kit.lathe(mid, "White shade", f.xy(s, d), top-.05, [(3.14, 0), (3.14, .24), (2.94, .24)], 24, cap=False)
    for i in range(22):
        p = f.xy(*at(tau*i/22, 3.04))
        kit.lathe(P.roof.mid("dome crest"), "White", p, top+.18, [(.12, 0), (.23, .2), (0, .66)], 4)
        kit.lathe(P.roof.near("dome crest"), "White", p, top+.18, [(.13, 0), (.25, .18), (.12, .46), (0, .72)], 5)


def forecourt(P, f, path):
    """Painted steps up to the doors, two ramps, two lamps and a bare flagpole."""
    far, mid, near = P.step.far("steps"), P.step.mid("steps"), P.step.near("steps")
    T, brick = f.length, -RISE*STEPS
    wide = T-W.pavilion-.05
    flights = (8.5, wide, 1.8, W.door, 4, W.door/4, .36, .36), (.4, 31.5, 4.7, 0, STEPS, RISE, .34, .36), (31.72, 36., 1.4, .17, 7, .157, .32, .3)
    for (s0, s1, d, z, n, h, t, g), back in zip(flights, (-W.recess-.75, .1, -2.)):
        flight(far, f, s0, s1, d, back, z, n, h, t, g, 1 if s0 < 31 else 2)
        footworn(near, f, s0 if s0 < 31 else 33.4, s1, d, z, n, h, t, g, random.Random(round(40+s0)))
    far.face(TREAD, *[f.xyz(s, d, W.door-.004) for s, d in ((7.7, .76), (8.52, .76), (8.52, -1.95), (7.7, -1.95))])
    kit.quad(far, RISER, f, 7.7, 8.5, 0, W.door-.004, .76)
    far.face(RISER, *[f.xyz(7.7, d, z) for d, z in ((0, 0), (.76, 0), (.76, W.door-.004), (0, W.door-.004))])
    # Clouded paint on the landings, and the cuts between their slabs.
    doors = [f.length/2+W.pitch*(i-2) for i in range(5)]
    for z, line, walk in ((0, ((.42, .21), (8.47, .21), (8.47, 2.91), (wide+1.1, 2.91), (wide+1.1, .21), (31.47, .21), (31.47, 4.66), (.42, 4.66)),
                           ((1., 3.8, 31., 3.8), (2.2, .9, 9.5, 3.4), (26., 3.4, 31., 2.))),
                          (W.door, ((8.55, -1.15), (wide-.05, -1.15), (wide-.05, 1.76), (8.55, 1.76)), [(s, -1.1, s+.9*(i-2), 1.7) for i, s in enumerate(doors)]),
                          (.17, ((32.7, -1.9), (35.95, -1.4), (35.95, 1.36), (32.7, 1.36)), ((34., -1.5, 34.6, 1.3),))):
        ring, seed = [f.xy(*q) for q in line], round(3+7*z)
        weather.ground(near, ring, z, *paintwork(seed, [(f.xy(*q[:2]), f.xy(*q[2:])) for q in walk]), cell=.27, lift=.008, seed=seed, tilt=8)
        a, b, d = min(q[0] for q in line), max(q[0] for q in line), max(q[1] for q in line)
        for i in range(1, round((b-a)/3.1)):
            s = a+(b-a)*i/round((b-a)/3.1)
            d0, d1 = (3., 4.62) if z == 0 and 8.4 < s < wide+1.2 else (line[0][1]+.04 if z != .17 else -1.3, d-.04)
            near.face(GREY.tone(1), *[f.xyz(x, e, z+.018) for x, e in ((s-.006, d1), (s+.006, d1), (s+.006, d0), (s-.006, d0))])
    # The last risers run on down so that the paving may meet them at any height.
    for s0, s1, d in ((.4, 33.3, 6.4), (31.72, 37.8, 3.32)):
        kit.quad(far, RISER, f, s0, s1, -FOOT, brick, d)
    far.face(RISER, *[f.xyz(.4, d, z) for d, z in ((.1, -FOOT), (6.4, -FOOT), (6.4, brick), (.1, brick))])
    # North ramp: down along the pavilion, a landing past the steps, then west to the paving.
    slope = lambda s: .64*max(0, s-.3)/8.2
    kit.slab(mid, STEEL, f, .3, 8.5, lambda s: slope(s)-.07, lambda s: slope(s)+.02, .75, 1.95)
    side = kit.Line(f.xy(.3, .75), f.xy(.3, 7))
    kit.slab(mid, STEEL, side, 0, 1.2, -.07, .006, 0, 1.25, back=False, ends=False)
    # It ends above the raised brick of the street, with a short plate down to that of the plaza.
    drop = lambda s: .006-.85*(s-1.2)/4. if s < 5.21 else -.922
    kit.slab(mid, STEEL, side, 1.2, 5.2, lambda s: drop(s)-.07, drop, 0, 1.25)
    mid.face(STEEL, *[side.xyz(s, d, drop(s)) for s, d in ((5.2, 1.25), (5.32, 1.25), (5.32, 0), (5.2, 0))])
    for i in range(26):
        x = 1.28+.15*i
        near.face("Iron light", *[side.xyz(a, d, drop(a)+.005) for a, d in ((x, 1.22), (x+.025, 1.22), (x+.025, .03), (x, .03))])
    for i in range(30):
        x = .5+.265*i
        near.face("Iron light", *[f.xyz(a, d, slope(a)+.026) for a, d in ((x, 1.92), (x+.025, 1.92), (x+.025, .78), (x, .78))])
    rail(P, f, [(10.1, 1.72, .65), (8.4, 1.88, .63), (.35, 1.88, .01), (.35, 5.9, -.92)])
    rail(P, f, [(8.4, .82, .63), (.35, .82, .01), (-.88, .82, .01), (-.88, 1.95, .01), (-.88, 5.9, -.92)])
    # South ramp: metal too. Two runs along the theatre, a landing, then a third run back to the paving.
    def deck(s0, s1, z0, z1, d0, d1):
        z = lambda s: z0+(z1-z0)*(s-s0)/(s1-s0)
        kit.slab(mid, STEEL, path, s0+.004, s1-.004, lambda s: z(s)-.07, z, d0, d1)
        for x in range(round((s1-s0)/.3)):
            a, b = s0+.1+.3*x, s0+.125+.3*x
            near.face("Iron light", path.xyz(a, d1-.03, z(a)+.005), path.xyz(b, d1-.03, z(b)+.005), path.xyz(b, d0+.03, z(b)+.005), path.xyz(a, d0+.03, z(a)+.005))
        for x in range(1+round((s1-s0)/1.6)):
            for d in (d0+.12, d1-.12):
                a = s0+.2+(s1-s0-.4)*x/max(1, round((s1-s0)/1.6))
                if z(a)-.08 > brick+.03:
                    kit.rod(near, STEEL, path.xyz(a, d, brick), path.xyz(a, d, z(a)-.05), .03, 5, caps=False)

    top, half, low, a, b, c = .172, -.26, -.6, .16, 1.41, 2.66
    for q in ((4.12, 8., top, half, a, b), (8., 9.5, half, half, a, b), (9.5, 14.1, half, low, a, b), (14.1, 15.7, low, low, a, c), (9.6, 14.1, brick+.02, low, b, c)):
        deck(*q)
    rail(P, path, [(4.2, a+.06, top), (8., a+.06, half), (9.5, a+.06, half), (14.1, a+.06, low), (15.6, a+.06, low), (15.6, c-.06, low), (14.1, c-.06, low), (9.7, c-.06, brick)])
    rail(P, path, [(4.2, b-.06, top), (8., b-.06, half), (9.5, b-.06, half), (14., b-.06, low)])
    rail(P, path, [(14., b+.06, low), (9.7, b+.06, brick)])
    for s, d, a in ((29.6, 3.9, 20), (2.6, 4.35, 35)):
        post(P, f.xy(s, d), a)
    kit.lathe(P.furn.mid("flagpole"), "White", f.xy(7, 3.2), 0, [(.24, 0), (.16, .3), (.05, .34), (.036, 5.8), (.06, 5.84), (0, 5.95)], 8)


def services(P, f, ring, wing):
    """Air conditioners, pipes and cables that show from the plaza and the raised walk."""
    west, north, rear, back = kit.Line(*wing[:2]), kit.Line(ring[14], ring[0]), kit.Line(ring[11], ring[12]), kit.Line(ring[12], ring[13])
    east, south = kit.Line(ring[10], ring[11]), kit.Line(ring[5], ring[6])
    pipe, near = P.furn.near("pipes"), P.furn.near("cables")
    for i, (s, w, h) in enumerate(((1.7, .75, .8), (2.6, .75, .85), (3.45, .7, .55), (5.5, .85, .7), (6.45, .85, .62), (7.4, .85, .62), (9.2, .9, .5))):
        cooler(P, west, s, -1.95-.12*(i % 3), 8.93, w, h)
        for x in (-w/2+.05, w/2-.05):
            kit.rod(P.furn.near("roof stands"), STEEL, west.xyz(s+x, -1.8, W.wing), west.xyz(s+x, -1.8, 8.93), .025, 3, caps=False)
    for path, units in ((north, ((1.2, .55, 7.4), (2.15, .55, 7.45))), (rear, ((4.6, .02, 7.35), (7.7, .02, 7.35), (11.6, .02, 7.35), (1., .02, 12.9))),
                        (back, ((4.6, .02, 12.4), (10.7, .02, 7.4), (14, .02, 12.9), (17.5, .02, 7.4), (24.4, .02, 12.6), (24.4, .14, 1.9), (10.5, .14, 4.4))),
                        (east, ((4.4, .02, 7.4), (12., .02, 7.4), (14.4, .02, 12.9), (21.2, .02, 7.4)))):
        for s, d, z in units:
            cooler(P, path, s, d if d > .1 else .02, z, legs=True)
    line = lambda path, *pts: [path.xyz(*q) for q in pts]
    cable(pipe, "White", line(west, (.25, .52, 6.1), (.25, .52, 7.5), (12.4, .52, 7.5), (12.4, .5, 6.7), (12.4, .16, 6.5), (12.4, .16, 1.)), .035)
    cable(pipe, "White", line(f, (31.95, -.55, 7.4), (31.95, -.45, 9.6), (31.95, -1.1, 10.2), (31.95, -1.6, 9.1)), .045)
    for path, s, z in ((rear, 7.75, -FOOT), (rear, .5, -FOOT), (back, 9.2, -FOOT), (back, 20.95, -FOOT), (east, 1., -FOOT), (east, 11.09, -FOOT), (east, 24.6, -FOOT)):
        cable(pipe, "White shade", line(path, (s, .09, 17.7), (s, .09, 7.5), (s, .58, 7.25), (s, .58, 7.), (s, .26, 6.6), (s, .26, z)), .055)
    for path, pts in ((south, ((.3, .06, 12.6), (.5, .1, 13.4), (1., .06, 12.9), (.9, .05, 11.2), (.6, .05, 9.))),
                      (south, ((4.4, .05, 19.4), (4.3, .08, 16.), (3.6, .05, 13.2), (3.2, .05, 11.4))),
                      (north, ((.35, .06, 19.5), (.55, .1, 17.), (.4, .06, 14.), (.45, .05, 8.2))),
                      (rear, ((4.2, .05, 18.), (4.3, .09, 13.2), (4.6, .05, 8.1))), (rear, ((11.4, .05, 18.), (11.3, .08, 12.), (11.6, .05, 8.))),
                      (f, ((8.1, -1.13, 8.19), (13, -1.1, 8.23), (18, -1.1, 8.17), (24, -1.12, 8.22)))):
        cable(near, "White stain" if path is f else "Iron", line(path, *pts), .014)
        cable(near, "Grey stain" if path is f else "Iron light", line(path, *((s+.07, d, z+.05*(-1)**i) for i, (s, d, z) in enumerate(pts))), .01)


# The building.
def build(parts=()):
    e = environment()
    m = {k: [tuple(p) for p in v["en"]] for k, v in e.map.items() if k.startswith("culture")}
    P = SimpleNamespace(**{n: kit.Parts(i, "Palace "+t) for i, (n, t) in enumerate((
        ("wall", "walls"), ("trim", "trim"), ("roof", "roofs"), ("step", "forecourt"), ("awn", "canvas and iron"), ("furn", "fittings"), ("lamp", "lamps")), 1)})
    outer, low = m["culture"], m["cultureLow"]
    f = kit.Line(outer[13], outer[8])
    T, p, r = f.length, W.pavilion, W.recess
    ring = [f.xy(0), f.xy(p), f.xy(p, -r), f.xy(T-p, -r), f.xy(T-p), f.xy(T), *low[1:6], *outer[3::-1]]
    wing = [low[0], low[7], low[6], low[5]]
    centre(P, f)
    pavilion(P, f, W.pav)
    pavilion(P, f, T-W.pav)
    sides(P, ring)
    crown(P, f, ring)
    court(P, m["cultureCourt"])
    roofs(P, ring, m["cultureCourt"], low)
    theatre(P, wing)
    dome(P, f, ring)
    forecourt(P, f, kit.Line(*wing[:2]))
    services(P, f, ring, wing)
    for group in vars(P).values():
        for part in group.made.values():
            lifted = {}
            index = [lifted.setdefault((round(x, 5), round(y, 5), round(z+FOOT, 5)), len(lifted)) for x, y, z in part.points]
            part.points, part.faces = lifted, [tuple(index[i] for i in f) for f in part.faces]
        group.finish()


if __name__ == "__main__":
    begin()
    build()
    kit.finish(LIMITS, AT)
