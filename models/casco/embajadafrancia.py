"""Embajada de Francia. See embajadafrancia.md. Rebuild with .venv-blender/bin/python -B models/casco/embajadafrancia.py"""
# SPDX-License-Identifier: CC0-1.0
from math import atan2, cos, degrees, dist, hypot, pi, sin, tan, tau
from pathlib import Path
from types import SimpleNamespace
import random
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bovedas import CREDIT, PLAN, environment, kit, load

NAME, TITLE, AT, LIMITS = "embajadafrancia", "Embajada de Francia", (-43, 114), (1900, 11500, 80000)
COLLECTIONS = ("Walls", "Openings and trim", "Roofs", "Steps and base", "Awnings and ironwork", "Furniture", "Lamps")

# Heights above the terrain and sizes in metres, read from the solved photo cameras. See the notes.
D = dict(walk=.55, plinth=1.53, slab=6.24, soffit=10.69, tile=10.98, pitch=.36, out=1.29, reveal=.24,
         spring=4.56, sill=2.4, head=10.07, fret=9.47, leaf=7.45, course=.36, rail=1.06, balcony=1.28,
         portico=(5.29, 9.72, 4.0), landing=(4.76, 10.24, 4.45), link=9.9, setback=1.2)
NORTH = dict(eave=10.62, soffit=10.36, pitch=.273, out=.95, wing=9.65, wingeave=11.05, wingout=1.65, wingpitch=.334,
             ridge=10.8, balcony=6.27, slab=1.1, streetout=.85, hip=.42)
# Corners the map puts 1.2 to 2.1 m off. Sight lines from the plaza (158827444) and the sea (28788908) cross here.
SURVEY = dict(nw=(-58.47, 126.98), sw=(-50.29, 115.53), ps=(-42.65, 105.5))
# Opening centres along each front, left to right as the viewer sees them.
FRONT, FRONTUP, DOOR = (3.41, 11.22), (3.39, 7.47, 11.24), 7.42
WEST, PAVILION = (1.42, 5.45, 9.85), (1.68, 3.7, 5.58)
EAST, EASTUP = (2., 4.75, 9.4, 14.1, 18.8), (4.75, 9.4, 14.1, 18.8)
WING, SQUARE, STREET = (1.25, 4.64, 8.02), 11.92, (7.4, 11.)
TILES, ODD = ("Clay orange", "Clay orange", "Clay orange", "Clay 5", "Clay 5", "Clay 4"), ("Orange 5", "Orange 6", "Old brick 01", "Clay 2", "Clay 3")
BLUE, IRON, TRIM = "Blue door", "Awning", "Trim grey"
weather, flora = kit.weather, kit.flora
KERB = "Kerb yellow", "Mustard", "Ochre dull", "Olive stain"
SPLASH = (.09, 1.), (.24, .67)  # height and tone of the dirt at the foot of the grey paint
# Brick streets of the old town round the embassy and before the two houses to the north: first point, end and half width of
# the mapped lines w45788352, w82106817 and w604648782. The city map draws them up to .465 m high, so the brick lies above.
BAYSIDE, SIDEWAY, NORTHWAY, LANE = (((-36.55, 85.48), (-69.05, 142.13), 3.65), ((-18.8, 88.64), (-40.52, 206.22), 3.65),
                              ((-21.66, 104.36), (19.37, 112.98), 2.65), ((19.37, 112.98), (13.74, 136.46), 2.65))
HOUSES = (-20.8, 109.5), (-3.3, 113.2), (14.5, 117.1), (11.7, 129.6)  # south fronts and east end
ROAD = dict(z=.47, brick=(.32, .16), wall=1.45, path=1.2)
FOOT = .592  # top of the stone footpaths


def ramp(*names):
    """Ramp for kit.weather from finishes that the kit already has."""
    r = object.__new__(weather.Ramp)
    r.names, r.rgb = names, [weather.linear(kit.PAINT[n][1]) for n in names]
    return r


QUIET = ramp("White", "Snow 4", "Whitewash 02", "Whitewash 03")
GREY = ramp(TRIM, "Whitewash 06", "Whitewash 07", "Whitewash 08")


def begin():
    at = kit.place(PLAN, AT)
    kit.start(TITLE, at["lat"], at["lon"], NAME, CREDIT.format(NAME),
              "City grid. Outline from the map, three corners moved to fit the photos. Heights and openings are estimates.", COLLECTIONS)


def arch(s, z=None, w=1.54, spring=None):
    return kit.Opening(s, w, D["sill"] if z is None else z, spring or D["spring"], w/2)


def tall(s, w=1.6, z=None, top=None):
    return kit.Opening(s, w, D["slab"]+.02 if z is None else z, top or D["head"], 0)


def flat(part, mat, path, d, *points):
    """Face on a wall from (s, z) points, anticlockwise for the viewer."""
    part.face(mat, *[path.xyz(s, d, z) for s, z in points])


def plate(part, mat, path, d0, d1, *points):
    """Raised plate with that outline, open at the back."""
    flat(part, mat, path, d1, *points)
    for p, q in zip(points, points[1:]+points[:1]):
        part.face(mat, path.xyz(p[0], d0, p[1]), path.xyz(q[0], d0, q[1]), path.xyz(q[0], d1, q[1]), path.xyz(p[0], d1, p[1]))


def block(part, mat, path, s0, s1, z0, z1, d1, d0=0.):
    plate(part, mat, path, d0, d1, (s0, z0), (s1, z0), (s1, z1), (s0, z1))


def outline(o):
    """Opening from its left foot. Arches take half an octagon outside the true curve, the hood hides the rest."""
    a, b, r, k = o.s-o.w/2, o.s+o.w/2, o.rise, o.rise*tan(pi/8)
    top = [(b, o.spring+k), (o.s+k, o.spring+r), (o.s-k, o.spring+r), (a, o.spring+k)] if r else [(b, o.spring), (a, o.spring)]
    return [(a, o.z), (b, o.z), *top]


def worn(part, path, z0, z1, s0, s1, d, paint, marks, openings=(), cell=4., cloudy=0.):
    """Close-up wall face of quiet old paint, with soft clouds if `cloudy`. `marks` holds (height, tone) of splashed dirt at
    the foot, lowest first. Each band is a skin of its own that ends in a wavy line, so no face crosses its edge."""
    seed = round(9*z0+7*s0+path.length)
    cloud, wave = weather.mottle(seed, 4.5, 3., 1), weather.mottle(seed+1, 1.9, 1., 2)
    levels = [z0, *[lambda s, h=h: z0+h*(1+.4*wave(s, h)) for h, _ in marks], z1]
    more = dict(d=d, adapt=0, grit=0, at=[1.1*i for i in range(int(s0/1.1)+1, int(s1/1.1)+1) if .1 < 1.1*i-s0 < s1-s0-.1])
    ends = [s0, *(h[i][0] for h in openings if h[0][1] < z0+.3 for i in (0, -1)), s1]
    for low, high, (_, tone) in zip(levels, levels[1:], marks):
        for a, b in zip(ends[::2], ends[1::2]):
            weather.skin(part, path, low, high, paint, weather.coats((paint, tone)), cell=1.2, s0=a, s1=b, **more)
    field = weather.coats((paint, lambda s, z: cloudy*(.45+.5*cloud(s, z))))
    weather.skin(part, path, levels[-2], z1, paint, field, openings, cell, s0=s0, s1=s1, **more)


def skin(p, path, z0, z1, ops=(), s0=0., s1=None):
    """White wall face cut round real openings, with its reveals. kit.wall would cost three times the far triangles.
    The foot of each opening waits for the middle level. Dust lies on the ledge of the plinth."""
    part, rings, s1 = p.far("walls"), [outline(o) for o in ops], s1 or path.length
    holes = [[r[0], *r[:0:-1]] for r in rings]
    weather.skin(part, path, z0, z1, weather.WHITE, weather.coats((weather.WHITE, .04)), holes, 1e4, s0=s0, s1=s1, adapt=0, grit=0)
    if z0 < 2:
        worn(p.near("walls"), path, z0, z1, s0, s1, .012, QUIET, ((.16, 1.),) if z0 else (), holes, 1.2, .7)
    for r in rings:
        for i, (a, b) in enumerate(zip(r, r[1:]+r[:1])):
            q = [path.xyz(s, d, z) for (s, z), d in ((a, 0), (b, 0), (b, -D["reveal"]), (a, -D["reveal"]))]
            (part if i else p.mid("thresholds")).face("White" if i else TRIM, *q)


def ring(part, mat, path, s, z, r0, r1, d0, d1, sides="fo", n=10):
    """Raised arch band: front, outer and inner faces."""
    at = lambda r, a, d: path.xyz(s+r*cos(a), d, z+r*sin(a))
    for i in range(n):
        a, b = pi*i/n, pi*(i+1)/n
        if "f" in sides:
            part.face(mat, at(r0, a, d1), at(r1, a, d1), at(r1, b, d1), at(r0, b, d1))
        if "o" in sides:
            part.face(mat, at(r1, a, d0), at(r1, b, d0), at(r1, b, d1), at(r1, a, d1))
        if "i" in sides:
            part.face(mat, at(r0, a, d1), at(r0, b, d1), at(r0, b, d0), at(r0, a, d0))


def bar(part, mat, a, b, r, face=None):
    """Thin rod without end caps, three-sided. With `face`, the way out from the wall, it has two sides and no back."""
    m = dist(a, b)
    u = [(q-p)/m for p, q in zip(a, b)]
    if face:
        x = -u[2]*face[1], u[2]*face[0], u[0]*face[1]-u[1]*face[0]
        rim = [[-r*c for c in x], [r*face[0], r*face[1], 0], [r*c for c in x]]
    else:
        k = hypot(u[0], u[1])
        x = (-u[1]/k, u[0]/k, 0) if k > .01 else (1, 0, 0)
        y = u[1]*x[2]-u[2]*x[1], u[2]*x[0]-u[0]*x[2], u[0]*x[1]-u[1]*x[0]
        rim = [[r*(cos(t)*p+sin(t)*q) for p, q in zip(x, y)] for t in (.5, .5+tau/3, .5+2*tau/3)]
    at = lambda c, e: tuple(p+q for p, q in zip(c, e))
    for e, g in zip(rim, rim[1:]+([] if face else rim[:1])):
        part.face(mat, at(a, e), at(a, g), at(b, g), at(b, e))


def ribbon(part, mat, path, d, points, w=.014):
    """Thin flat ironwork through (s, z) points, with closed bends. Near parts only."""
    side = [(-(y-z)/m, (b-a)/m) for (a, z), (b, y) in zip(points, points[1:]) for m in [dist((a, z), (b, y))]]
    rims = []
    for (a, z), (x, y), (u, v) in zip(points, [side[0], *side], [*side, side[-1]]):
        k = w/2/max(.6, 1+x*u+y*v)
        rims.append(((a-k*(x+u), z-k*(y+v)), (a+k*(x+u), z+k*(y+v))))
    for (a, b), (c, e) in zip(rims, rims[1:]):
        flat(part, mat, path, d, a, c, e, b)


CURL = {2: ((.05, 0.), (.17, .43), (.42, .28)), 3: ((.05, 0.), (.15, .4), (.38, .43), (.38, .2)),
        4: ((.05, 0.), (.13, .34), (.34, .45), (.45, .28), (.31, .2)), 6: ((.04, 0.), (.08, .24), (.2, .41), (.35, .46), (.45, .35), (.4, .22), (.28, .24))}


def scroll(part, mat, path, s, z, wide, high, n, d=0., w=.018, r=0.):
    """Two C scrolls back to back round (s, z), flat iron or, with `r`, a round bar. n is the steps in half of one."""
    for e in (-1, 1):
        line = [(s+e*wide*x, z+high*y*h) for h, row in ((-1, CURL[n][:0:-1]), (1, CURL[n])) for x, y in row]
        if r:
            kit.tube(part, mat, [path.xyz(a, d, b) for a, b in line], r, (*path.normal(s), 0), 3)
        else:
            ribbon(part, mat, path, d+.003*e, line, w)


def hood(p, path, o, trim=TRIM):
    """Moulded arch with impost blocks and keystone."""
    r, z = o.w/2, o.spring
    ring(p.mid("hoods"), trim, path, o.s, z, r-.005, r+.26, 0, .06, "f")
    ring(p.near("hood fillets"), trim, path, o.s, z, r-.005, r+.1, -D["reveal"], .06, "i")
    if trim == TRIM:
        ring(p.near("hood fillets"), trim, path, o.s, z, r+.17, r+.27, 0, .1)
    ring(p.near("hood shadows"), "Grey stain", path, o.s, z, r+.15, r+.17, .06, .064, "f")
    for e in (-1, 1):
        a, b = sorted((o.s+e*(r-.005), o.s+e*(r+.3)))
        block(p.mid("hoods"), trim, path, a, b, z-.16, z+.02, .1, -.06)
        block(p.near("hood fillets"), trim, path, a, b, z-.28, z-.165, .06)
        flat(p.near("hood shadows"), "Grey stain", path, .064, (a, z-.185), (b, z-.185), (b, z-.165), (a, z-.165))
    plate(p.mid("hoods"), trim, path, 0, .14, (o.s-.09, z+r-.03), (o.s+.09, z+r-.03), (o.s+.17, z+r+.32), (o.s-.17, z+r+.32))
    block(p.near("hood fillets"), trim, path, o.s-.2, o.s+.2, z+r+.325, z+r+.4, .17)


def fan(p, path, o, d=-.2, n=12):
    """Dark half-round light with thin radiating bars."""
    r, z = o.w/2, o.spring
    flat(p.far("glass"), "Glass dark", path, d, *outline(kit.Opening(o.s, o.w, z, z, r))[:6])
    block(p.near("glazing bars"), BLUE, path, o.s-r, o.s+r, z-.05, z+.05, d+.07, d)
    for i in range(1, n):
        a = pi*i/n
        ribbon(p.near("fanlights"), IRON, path, d+.05, [(o.s+.16*cos(a), z+.16*sin(a)), (o.s+r*cos(a), z+r*sin(a))], .022)
    for q, mat, w, k in ((.17, IRON, .024, 4), (r-.03, BLUE, .06, 8)):
        ribbon(p.near("fanlights"), mat, path, d+.055, [(o.s+q*cos(pi*i/k), z+q*sin(pi*i/k)) for i in range(k+1)], w)


def grille(p, path, o, n, d=.13):
    """Iron cage standing clear of a ground-floor window, with scrolls of n steps in the band at its foot. Above three steps
    they are round bars."""
    a, b, lo, hi = o.s-o.w/2-.12, o.s+o.w/2+.12, o.z-.02, o.spring
    rods, out = p.near("grilles"), path.normal()
    for i, z in enumerate((lo+.02, lo+.36, lo+.95, lo+1.55, hi)):
        bar(rods, IRON, path.xyz(a, d, z), path.xyz(b, d, z), .011, out)
        if i % 2 == 0:
            for s in (a, b):
                bar(rods, IRON, path.xyz(s, 0, z), path.xyz(s, d, z), .011, (*path.u,))
    k = round((b-a)/(.3 if n > 3 else .42))*2
    m = (b-a)/k
    for i in range(k+1):
        s = a+m*i
        bar(rods, IRON, path.xyz(s, d, lo if i % 2 == 0 else lo+.36), path.xyz(s, d, hi), .012 if 0 < i < k else .016, out)
        if i % 2:
            scroll(rods, IRON, path, s, lo+.19, 2*m, .3, n, d+.004, .016, .009 if n > 3 else 0.)


def casement(p, path, o, d=-.2, rows=3, glass="Glass blue", blinds=False):
    """Two blue leaves with dark panes in a rectangular opening. Pale slats show behind the upper panes."""
    a, b, hi = o.s-o.w/2, o.s+o.w/2, o.spring
    flat(p.far("leaves"), BLUE, path, d, (a, o.z), (b, o.z), (b, hi), (a, hi))
    for e in (0, 1):
        s0 = a+.1+e*(o.w/2-.03)
        s1 = s0+o.w/2-.17
        flat(p.mid("panes"), glass, path, d+.012, (s0, o.z+.14), (s1, o.z+.14), (s1, hi-.12), (s0, hi-.12))
        for i in range(1, rows):
            z = o.z+.14+(hi-o.z-.26)*i/rows
            flat(p.near("glazing bars"), BLUE, path, d+.022, (s0, z-.018), (s1, z-.018), (s1, z+.018), (s0, z+.018))
        for i in range(9 if blinds else 0):
            z = hi-.2-.11*i
            flat(p.near("blinds"), "Aqua metal", path, d+.017, (s0+.02, z), (s1-.02, z), (s1-.02, z+.05), (s0+.02, z+.05))
    flat(p.near("glazing bars"), BLUE, path, d+.05, (o.s-.035, o.z+.02), (o.s+.035, o.z+.02), (o.s+.035, hi-.02), (o.s-.035, hi-.02))


def sill(p, path, o, apron=True):
    a, b = o.s-o.w/2-.2, o.s+o.w/2+.2
    block(p.mid("sills"), TRIM, path, a, b, o.z-.12, o.z+.004, .13)
    block(p.near("hood fillets"), TRIM, path, a+.05, b-.05, o.z-.17, o.z-.125, .08)
    runs(p, path, o.z-.17, a, b, .04 if apron else 0.)
    if apron:
        flat(p.mid("aprons"), TRIM, path, .03, (a+.16, D["plinth"]), (b-.16, D["plinth"]), (b-.16, o.z-.12), (a+.16, o.z-.12))


def runs(p, path, z, a, b, inset):
    """Rain marks below a sill from a to b, a few close greys. They keep to its ends when a panel stands below."""
    rng = random.Random(round(97*path.xy(a)[0]))
    for i in range(4):
        s, w, h = (a if i % 2 else b-.1)+rng.uniform(0, .07)+(i//2-.5)*inset, rng.uniform(.012, .03), rng.uniform(.25, .8)
        streak(p.near("rain marks"), "Whitewash 04" if i < 2 else "Whitewash 03", path, .02+.004*(i//2), s, z, w, h)


def streak(part, mat, path, d, s, z, w, h):
    """One rain mark with uneven sides that thins out downwards."""
    flat(part, mat, path, d, (s+w*.4, z-h), (s+w*.8, z-h*.93), (s+w, z-h*.4), (s+w*1.1, z), (s, z), (s+w*.15, z-h*.55))


def arched(p, path, o, n):
    """Arched window: hood, fanlight, leaves, cage and sill. n sets how smooth the scrolls are."""
    hood(p, path, o)
    fan(p, path, o)
    casement(p, path, kit.Opening(o.s, o.w, o.z, o.spring, 0), blinds=True)
    grille(p, path, o, n)
    sill(p, path, o)


def fretwork(p, path, a, b, z0, z1, d, steps):
    """Pierced wooden head over a tall window: scrolls round small crosses. The pattern is ours."""
    block(p.mid("fret heads"), BLUE, path, a, b, z0, z1, d, d-.12)
    block(p.near("fretwork"), BLUE, path, a-.03, b+.03, z0-.05, z0+.03, d+.04, d-.1)
    x0, x1, y0, y1 = a+.12, b-.12, z0+.12, z1-.1
    flat(p.near("fretwork"), "Glass dark", path, d+.006, (x0, y0), (x1, y0), (x1, y1), (x0, y1))
    n, h, z = max(2, round((x1-x0)/.34)), y1-y0, (y0+y1)/2
    m = (x1-x0)/n
    for i in range(n):
        c = x0+m*(i+.5)
        scroll(p.near("fretwork"), BLUE, path, c, z, m, h, steps, d+.014, .036)
        ribbon(p.near("fretwork"), BLUE, path, d+.022, [(c, y0), (c, y1)], .03)
        ribbon(p.near("fretwork"), BLUE, path, d+.026, [(c-m/2, z), (c-m*.3, z+h*.14), (c, z), (c+m*.3, z-h*.14), (c+m/2, z)], .03)
        if i:
            ribbon(p.near("fretwork"), BLUE, path, d+.022, [(c-m/2, y0), (c-m/2, y1)], .04)


def french(p, path, o, shutters=(), frame=True):
    """Tall upper opening: fretwork head, glazed leaves behind bars, grey jambs and hinged shutters."""
    a, b, d = o.s-o.w/2, o.s+o.w/2, -.16
    top = min(o.spring, D["fret"])
    flat(p.far("leaves"), BLUE, path, d, (a, o.z), (b, o.z), (b, o.spring), (a, o.spring))
    fretwork(p, path, a+.005, b-.005, o.spring-.6, o.spring, .02, 3 if shutters else 4)
    hi, lo = o.spring-.72, o.z+.85
    # From afar the glass has the mean tone of pale curtains, dark folds and bars, which show close up.
    flat(p.far("panes"), "Step paint", path, d+.03, (a+.12, lo), (b-.12, lo), (b-.12, hi), (a+.12, hi))
    flat(p.mid("panes"), BLUE, path, d+.036, (o.s-.08, lo), (o.s+.08, lo), (o.s+.08, hi), (o.s-.08, hi))
    for e in (0, 1):
        s0 = a+.12+e*(o.w/2-.04)
        s1 = s0+o.w/2-.2
        flat(p.near("panes"), "Lime grey", path, d+.036, (s0, lo), (s1, lo), (s1, hi), (s0, hi))
        flat(p.near("glazing bars"), IRON, path, d+.02, (s0, o.z+.12), (s1, o.z+.12), (s1, lo-.1), (s0, lo-.1))
        flat(p.near("glazing bars"), BLUE, path, d+.03, (s0+.03, o.z+.15), (s1-.03, o.z+.15), (s1-.03, lo-.13), (s0+.03, lo-.13))
        for i in range(1, 4):
            z = lo+(hi-lo)*i/4
            flat(p.near("glazing bars"), BLUE, path, d+.05, (s0, z-.045), (s1, z-.045), (s1, z+.045), (s0, z+.045))
        for i in (1, 4):
            flat(p.near("panes"), "Glass blue", path, d+.043, (s0+(s1-s0)*(i-.3)/6, lo), (s0+(s1-s0)*(i+.5)/6, lo), (s0+(s1-s0)*(i+.5)/6, hi), (s0+(s1-s0)*(i-.3)/6, hi))
        for i in range(6):
            s = s0+(s1-s0)*(i+.5)/6
            flat(p.near("window bars"), IRON, path, d+.07, (s-.013, lo), (s+.013, lo), (s+.013, hi), (s-.013, hi))
    for z in (lo-.05, lo+(hi-lo)*.3, lo+(hi-lo)*.56, lo+(hi-lo)*.82, hi):
        flat(p.near("window bars"), IRON, path, -.05, (a, z), (b, z), (b, z+.022), (a, z+.022))
    block(p.near("glazing bars"), BLUE, path, o.s-.04, o.s+.04, o.z, hi+.1, d+.06, d)
    for e in (-1, 1):
        if frame:
            s0, s1 = sorted((o.s+e*(o.w/2+.005), o.s+e*(o.w/2+.24)))
            flat(p.mid("grey frames"), TRIM, path, .02, (s0, D["slab"]), (s1, D["slab"]), (s1, D["head"]+.02), (s0, D["head"]+.02))
        if e in shutters:
            s0, s1 = sorted((o.s+e*(o.w/2+.02), o.s+e*(o.w/2+.8)))
            block(p.mid("shutters"), BLUE, path, s0, s1, D["leaf"], top, .1, .035)
            for z0, z1 in ((D["leaf"]+.1, D["leaf"]+.95), (D["leaf"]+1.05, top-.1)):
                n = round((z1-z0)/.12)
                for i in range(n):
                    z = z0+(z1-z0)*i/n
                    flat(p.near("louvres"), IRON, path, .106, (s0+.07, z), (s1-.07, z), (s1-.07, z+.045), (s0+.07, z+.045))


def plain(p, path, o, guard=0., trim="White"):
    """Square window of the north block. `guard` is the height of the blue panel at its foot."""
    a, b, d = o.s-o.w/2, o.s+o.w/2, -.06
    casement(p, path, kit.Opening(o.s, o.w, o.z+guard, o.spring, 0), d)
    if guard:
        flat(p.far("leaves"), BLUE, path, d, (a, o.z), (b, o.z), (b, o.z+guard), (a, o.z+guard))
        block(p.mid("shutters"), BLUE, path, a, b, o.z, o.z+guard, .05, d)
        for i in range(8):
            flat(p.near("louvres"), IRON, path, .056, (s0 := a+.08+(o.w-.1)*i/8, o.z+.06), (s0+.1, o.z+.06), (s0+.1, o.z+guard-.06), (s0, o.z+guard-.06))
    for s0, s1, z0, z1 in ((a-.14, a, o.z, o.spring+.14), (b, b+.14, o.z, o.spring+.14), (a, b, o.spring, o.spring+.14)):
        block(p.mid("white frames"), trim, path, s0, s1, z0, z1, .04)
    block(p.mid("sills"), trim, path, a-.2, b+.2, o.z-.15, o.z, .14)


def quoins(p, a, b, z0, z1, wide=.56, narrow=.39, proud=.045):
    """Toothed corner stones where wall a turns into wall b: a plain strip, then every second course wider."""
    c, m = kit.Chain([a.a, a.b, b.b]), a.length
    for s0, s1 in ((m-narrow, m), (m, m+narrow)):
        flat(p.far("corner strips"), TRIM, c, .02, (s0, z0), (s1, z0), (s1, z1), (s0, z1))
    n = round((z1-z0)/D["course"])
    h = (z1-z0)/n
    for i in range(0, n, 2):
        lo, hi = z1-h*(i+1), z1-h*i
        for s0, s1 in ((m-wide, m), (m, m+wide)):
            flat(p.mid("quoins"), TRIM, c, proud, (s0, lo), (s1, lo), (s1, hi), (s0, hi))
            for z, e in ((hi, 1), (lo, -1)):
                if z0 < z-.01 and z < (3. if e > 0 else z1-.01):
                    f = [c.xyz(s0, proud, z), c.xyz(s1, proud, z), c.xyz(s1, 0, z), c.xyz(s0, 0, z)]
                    p.near("quoin ledges").face(TRIM if e > 0 else "Paving dark", *f[::e])
        for s, e in ((m-wide, 1), (m+wide, -1)):
            f = [c.xyz(s, 0, lo), c.xyz(s, proud, lo), c.xyz(s, proud, hi), c.xyz(s, 0, hi)]
            p.near("quoin ledges").face(TRIM, *f[::e])


def railing(p, points, z, fine=()):
    """Balcony iron: upright bars over a band of dense scrolls, a third of the height. The scrolls bend in more steps on the
    straight runs listed in `fine`."""
    h, path = D["rail"], kit.Chain(points)
    k = kit.cuts(path, 0, path.length)
    for j, (a, b) in enumerate(zip(k, k[1:])):
        line = kit.Line(path.xy(a+1e-6), path.xy(b-1e-6))
        for part, dz, r in ((p.near("balusters"), .05, .014), (p.mid("rails"), .36, .012), (p.mid("rails"), h, .022)):
            bar(part, IRON, path.xyz(a, 0, z+dz), path.xyz(b, 0, z+dz), r)
        plain = b-a > 15
        n = max(1, round((b-a)/(.6 if plain else .38 if j in fine else .42)))
        m = (b-a)/n
        for i in range(n+1):
            s = m*i
            post = i % 6 == 0 or i == n
            if i or not j:
                bar(p.mid("rails") if post else p.near("balusters"), IRON, line.xyz(s, 0, z), line.xyz(s, 0, z+h), .017 if post else .01, None if post else line.n)
            if i < n:
                for e in (1.5,) if plain else (1, 2):
                    bar(p.near("balusters"), IRON, line.xyz(s+m*e/3, 0, z+.36), line.xyz(s+m*e/3, 0, z+h), .01, line.n)
                scroll(p.near("scrolls"), IRON, line, s+m/2, z+.205, m, .31, 3 if j in fine else 2)


# Roofs. A plane is (edge line, eave height, rise per metre). Edges run anticlockwise, so the roof lies on the left.
def meet(a, b):
    """Plan crossing of two lines."""
    k = a.u[0]*b.u[1]-a.u[1]*b.u[0]
    t = ((b.a[0]-a.a[0])*b.u[1]-(b.a[1]-a.a[1])*b.u[0])/k
    return a.xy(t)


def offset(line, d):
    return kit.Line(line.xy(0, d), line.xy(line.length, d))


def climb(plane, q):
    line, z, rise = plane
    return z+rise*-((q[0]-line.a[0])*line.n[0]+(q[1]-line.a[1])*line.n[1])


def trim(poly, f):
    """Keep the part of a convex polygon where f is not negative."""
    out = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        x, y = f(a), f(b)
        if x >= -1e-9:
            out.append(a)
        if (x > 1e-9 and y < -1e-9) or (x < -1e-9 and y > 1e-9):
            out.append(kit.mix(a, b, x/(x-y)))
    return out


def faces(planes, outline):
    """Plan outline of every roof plane: each one shows where it is the lowest."""
    out = []
    for p in planes:
        poly = outline
        for q in planes:
            if q is not p:
                poly = trim(poly, lambda x: climb(q, x)-climb(p, x))
        out.append(poly)
    return out


def tiles(p, plane, poly, rng, skip=None, rich=True):
    """Clay barrel tiles: ribs down the slope over dark gaps, one in three from the middle distance on. Close up the eave
    ends in round tiles, and every rib breaks into runs of one to eight courses, each with its own tone and a shaded foot."""
    line, z, rise = plane
    st = [((q[0]-line.a[0])*line.u[0]+(q[1]-line.a[1])*line.u[1], -((q[0]-line.a[0])*line.n[0]+(q[1]-line.a[1])*line.n[1])) for q in poly]
    lo, hi = min(s for s, _ in st), max(s for s, _ in st)
    pitch = .27 if rich else .36
    n = int((hi-lo)/pitch)
    p.near("tile gaps").face("Old brick 11", *[(*q, climb(plane, q)+.006) for q in poly])
    for i in range(n):
        s = lo+(hi-lo)*(i+.5)/n
        t = sorted(a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0]) for a, b in zip(st, st[1:]+st[:1]) if (a[0] <= s) != (b[0] <= s))
        if len(t) < 2 or t[-1]-t[0] < .3:
            continue
        t0, t1 = t[0], t[-1]
        if skip:
            free = [t0+(t1-t0)*j/60 for j in range(61) if not skip(line.xy(s, -(t0+(t1-t0)*j/60)))]
            if len(free) < 3:
                continue
            t0, t1 = free[0], free[-1]
        at = lambda e, t, h: line.xyz(s+e*pitch*.43, -t, z+rise*t+h)
        eave, near = t0 < .01, p.near("tile ribs")

        def rib(part, mat, a, b, h, g, shape=((-1, .15), (0, 1), (1, .15)), end="Old brick 08"):
            """Rib from a up to b, h high at its foot and g at its head, closed at the foot."""
            foot, head = [[at(e, t, y*v) for e, v in shape] for t, y in ((a, h), (b, g))]
            for q, r, u, v in zip(foot, foot[1:], head[1:], head):
                part.face(mat, q, r, u, v)
            part.face(end, foot[0], *foot[:0:-1])

        if i % 3 == 0 or not rich:
            rib(near if i % 3 else p.mid("tile ribs"), rng.choice(TILES), t0-.05*eave, t1, .075, .075)
        else:
            a, course = t0-.05*eave, .42
            while a < t1-.1:
                first = eave and a < t0
                b = t0+course if first else a+course*rng.choice((1, 2, 4, 5, 6, 8))
                b = b if b < t1-.3 else t1
                shape = (((-1, .15), (-.55, .95), (.55, .95), (1, .15)), "Old brick 11") if first else ()
                rib(near, rng.choice(ODD if b-a < 1.5*course and not first else TILES), a, b, .105, .07, *shape)
                a = b


def cap(p, a, b, w=.17, lay=1.):
    """Ridge or hip tiles between two points."""
    m = hypot(b[0]-a[0], b[1]-a[1])
    x, y = -(b[1]-a[1])/m*w, (b[0]-a[0])/m*w

    def run(part, mat, a, b, h, k):
        for e in (-1, 1):
            f = [(a[0]+e*x*k, a[1]+e*y*k, a[2]+.02), (b[0]+e*x*k, b[1]+e*y*k, b[2]+.02), (b[0], b[1], b[2]+h), (a[0], a[1], a[2]+h)]
            part.face(mat, *(f if e < 0 else f[::-1]))
        part.face("Mortar", (a[0]+x*k, a[1]+y*k, a[2]+.02), (a[0]-x*k, a[1]-y*k, a[2]+.02), (a[0], a[1], a[2]+h))

    run(p.mid("ridge caps"), "Clay 5", a, b, .15, 1)
    n = int(dist(a, b)/lay)
    for i in range(n):
        run(p.near("ridge laps"), TILES[i*5 % len(TILES)], kit.mix(a, b, i/n), kit.mix(a, b, (i+.55)/n), .175, 1.1)


def hipped(p, planes, outline, drop, rng, rich=()):
    """Roof planes over a closed eave box, with tiles."""
    for i, (plane, poly) in enumerate(zip(planes, faces(planes, outline))):
        p.far("slopes").face("Clay 4", *[(*q, climb(plane, q)) for q in poly])
        tiles(p, plane, poly, rng, rich=i in rich)
    z = planes[0][1]
    for a, b in zip(outline, outline[1:]+outline[:1]):
        p.far("eaves").face(TRIM, (*a, z-drop), (*b, z-drop), (*b, z), (*a, z))
    p.far("eaves").face("White shade", *[(*q, z-drop) for q in outline[::-1]])


def boards(p, chain, z, out):
    """Joints of the boarded soffit, run with the wall."""
    for i in range(1, 7):
        d = .06+(out-.12)*i/7
        for a, b in zip(k := kit.cuts(chain, 0, chain.length), k[1:]):
            q = lambda s, e: chain.xyz(s, e, z-.005)
            p.near("soffit boards").face("Grey stain", q(a, d), q(b, d), q(b, d+.014), q(a, d+.014))


def palm(p, q, z, h, seed, full):
    """Feathery palm in a round glazed pot. h is the full height."""
    kit.lathe(p.mid("pots"), "White", q, z, [(.15, 0), (.23, .28), (.25, .38)], 6)
    near = p.near("palms")
    flora.palm(p.mid("palms"), near, near, q, z+.36, h-.36, seed, density=.5 if full else .36, kind="garden", length=.88, fronds=19 if full else 8)


def cooler(p, path, s, d, z):
    """Air conditioner outdoor unit."""
    block(p.mid("coolers"), "White shade", path, s-.4, s+.4, z, z+.58, d+.3, d)
    kit.quad(p.near("cooler fans"), "Iron light", path, s-.33, s-.31, z+.06, z+.52, d+.304)
    line = kit.Line(path.xy(s-.4, d+.31), path.xy(s+.4, d+.31))
    flat(p.near("cooler fans"), "Soot", line, 0, *[(.5+.21*cos(tau*i/10), z+.29+.21*sin(tau*i/10)) for i in range(10)])
    for i in range(5):
        ribbon(p.near("cooler fans"), "White stain", line, .008, [(.5+.2*cos(pi*i/5), z+.29+.2*sin(pi*i/5)), (.5-.2*cos(pi*i/5), z+.29-.2*sin(pi*i/5))], .012)


class Plan:
    """Mapped corners, wall lines and the longer bands that share them."""
    def __init__(self, ring):
        ne, _, _, _, h, pn, ps, p1, a, b, e1, e2 = map(tuple, ring)
        line, side = kit.Line, (p1[0]-ps[0], p1[1]-ps[1])
        nw, sw, ps = SURVEY["nw"], SURVEY["sw"], SURVEY["ps"]
        g, p1 = kit.mix(sw, e2, .46), meet(line(ps, (ps[0]+side[0], ps[1]+side[1])), line(p1, a))
        self.party, self.wing, self.south = line(ne, nw), line(nw, sw), line(sw, g)
        self.linkwest = line(g, h)
        self.pnorth, self.pavilion, self.psouth = line(h, pn), line(pn, ps), line(ps, p1)
        self.west, self.front, self.east = line(p1, a), line(a, b), line(b, e1)
        r1, r2 = kit.mix(e1, h, D["setback"]/dist(e1, h)), kit.mix(e2, g, D["setback"]/dist(e2, g))
        self.nook1, self.link, self.nook2, self.neast = line(e1, r1), line(r1, r2), line(r2, e2), line(e2, ne)
        self.main, self.pav = kit.Chain([p1, a, b, e1, r1]), kit.Chain([h, pn, ps, p1])
        self.north, self.northeast = kit.Chain([nw, sw, g]), kit.Chain([r2, e2, ne])
        self.back = line(e1, pn)
        # The gable wall of the wing runs through the north block, along the party wall.
        q = self.wing.xy(NORTH["wing"])
        self.gable = line(q, meet(line(q, (q[0]-self.party.u[0], q[1]-self.party.u[1])), self.neast))
        self.streetsplit = dist(e2, self.gable.b)


def shell(m):
    """Walls, plinth, corner stones and bands."""
    p, base, top = kit.Parts(1, "Embassy walls"), D["plinth"], D["soffit"]+.02
    mid, ns = D["slab"]-.3, NORTH["soffit"]+.02
    for path, ground, upper in ((m.front, [*map(arch, FRONT), arch(DOOR, base)], map(tall, FRONTUP)),
                                (m.west, map(arch, WEST), map(tall, WEST)), (m.east, map(arch, EAST), map(tall, EASTUP)),
                                (m.pavilion, map(arch, PAVILION), [tall(3.63, 3.35, 6.42)]), (m.psouth, (), ()), (m.pnorth, (), ()),
                                (m.nook1, (), ())):
        skin(p, path, base, mid, list(ground))
        skin(p, path, mid, top, list(upper))
    # North block: the gabled wing, then the strip beside it with its small square windows.
    split, high = NORTH["wing"], NORTH["wingeave"]-.2
    skin(p, m.wing, 0, 5.9, [arch(s, .62, 1.14, 4.66) for s in WING], 0, split)
    skin(p, m.wing, 5.9, high, [arch(s, NORTH["balcony"]+.02, 1.15, 8.98) for s in WING], 0, split)
    for z0, z1, o in ((base, 4.6, (2.15, 3.95)), (4.6, 7.8, (5.12, 6.98)), (7.8, ns, (8.3, 10.))):
        skin(p, m.wing, z0, z1, [tall(SQUARE, 1.95, *o)], split)
    skin(p, m.south, base, 7.1, [tall(2.85, 1.3, 4.5, 6.95)])
    skin(p, m.south, 7.1, ns, [tall(2.85, 1.3, 7.27, 9.5)])
    skin(p, m.neast, base, 6.2, [arch(s, base, 1.3, 4.2) for s in STREET])
    skin(p, m.neast, 6.2, ns, [tall(2.6, .95, 7.3, 9.4), *[tall(s, 1.2, 6.55, 9.5) for s in STREET]])
    skin(p, m.nook2, base, ns)
    skin(p, m.link, base, D["link"], [tall(1.3, 1.1, base, 4.1)])
    skin(p, m.linkwest, base, D["link"])
    # Plinth, with splashed dirt on it and dust above its ledge. The arched doors of the wing break it.
    for c in (m.main, m.pav, m.north, m.northeast, m.link):
        doors = WING if c is m.north else ()
        for s0, s1 in zip([0, *(s+.62 for s in doors)], [*(s-.62 for s in doors), c.length]):
            kit.quad(p.far("plinth"), TRIM, c, s0, s1, 0, base, .035)
            for a, b in zip(k := kit.cuts(c, s0, s1), k[1:]):
                p.mid("plinth ledge").face(TRIM, c.xyz(a, .035, base), c.xyz(b, .035, base), c.xyz(b, 0, base), c.xyz(a, 0, base))
            worn(p.near("plinth"), c, D["walk"], base, s0, s1, .04, GREY, SPLASH)
    for a, b in ((m.pnorth, m.pavilion), (m.pavilion, m.psouth), (m.west, m.front), (m.front, m.east), (m.east, m.nook1)):
        far = a in (m.pnorth, m.pavilion)
        quoins(p, a, b, base, mid if far else D["slab"]-.44)
        quoins(p, a, b, mid if far else D["slab"], D["head"]+.02)
    for a, b in ((m.wing, m.south), (m.nook2, m.neast)):
        quoins(p, a, b, base, 9.95)
    # Party-wall end and the strip between the two halves of the north block.
    h = D["course"]
    for i in range(0, 28, 2):
        flat(p.mid("quoins"), "White shade", m.wing, .03, (0, .62+h*i), (.42, .62+h*i), (.42, .62+h*(i+1)), (0, .62+h*(i+1)))
        for path, s in ((m.wing, split), (m.neast, m.streetsplit)):
            if i < 26 or path is m.wing:
                block(p.mid("quoins"), "White shade", path, s-.22, s+.22, .62+h*i, .62+h*(i+1), .045)
    # Upper cornice: grey frieze, two-step moulding, pale boards above.
    z = D["head"]
    for c in (m.main, m.pav):
        kit.quad(p.mid("frieze"), TRIM, c, 0, c.length, z+.02, z+.18, .022)
        kit.slab(p.mid("cornice"), "White shade", c, 0, c.length, z+.18, z+.27, 0, .07, back=False, ends=False)
        kit.slab(p.mid("cornice"), "White shade", c, 0, c.length, z+.27, z+.36, 0, .13, back=False, ends=False)
        kit.quad(p.mid("frieze"), "White shade", c, 0, c.length, z+.36, D["soffit"], .02)
    p.finish()


def wingcos(m):
    """The wing runs back along the party wall, slightly off square."""
    return abs(m.party.u[0]*m.wing.n[0]+m.party.u[1]*m.wing.n[1])


def openings(m):
    p = kit.Parts(2, "Embassy openings")
    for path, row in ((m.front, FRONT), (m.west, WEST), (m.east, EAST), (m.pavilion, PAVILION)):
        for s in row:
            arched(p, path, arch(s), 6 if path is m.front else 3)
    for s in FRONTUP:
        french(p, m.front, tall(s))
    for i, s in enumerate(WEST):
        french(p, m.west, tall(s), (1,) if i == 0 else (-1, 1))
    for s in EASTUP:
        french(p, m.east, tall(s), (-1, 1))
    # Wide window of the garden pavilion.
    o = tall(3.63, 3.35, 6.42)
    a, b = o.s-o.w/2, o.s+o.w/2
    flat(p.far("leaves"), BLUE, m.pavilion, -.16, (a, o.z), (b, o.z), (b, o.spring), (a, o.spring))
    flat(p.far("panes"), "Lime grey", m.pavilion, -.13, (a+.09, 7.4), (b-.09, 7.4), (b-.09, 9.97), (a+.09, 9.97))
    for s in (a+.81, a+1.62, a+2.43):
        flat(p.mid("panes"), BLUE, m.pavilion, -.124, (s, 7.4), (s+.09, 7.4), (s+.09, 9.97), (s, 9.97))
    for part, z, high in ((p.mid("panes"), 9.2, .12), (p.near("glazing bars"), 7.95, .04), (p.near("glazing bars"), 8.55, .04)):
        flat(part, BLUE, m.pavilion, -.118, (a+.09, z), (b-.09, z), (b-.09, z+high), (a+.09, z+high))
    for i in range(1, 26):
        s = a+o.w*i/26
        flat(p.near("window bars"), IRON, m.pavilion, -.08, (s-.01, o.z), (s+.01, o.z), (s+.01, 9.25), (s-.01, 9.25))
    for s0, s1, z0, z1 in ((a-.24, a, o.z, o.spring), (b, b+.24, o.z, o.spring), (a-.24, b+.24, o.spring, o.spring+.02)):
        block(p.mid("white frames"), "White", m.pavilion, s0, s1, z0, z1, .035)
    entrance(p, m.front)
    for s in WING:
        o = arch(s, .62, 1.14, 4.66)
        hood(p, m.wing, o, "White shade")
        fan(p, m.wing, o, -.06, 8)
        casement(p, m.wing, kit.Opening(s, 1.14, .62, 4.66, 0), -.06, 4)
        o = arch(s, NORTH["balcony"]+.02, 1.15, 8.98)
        fan(p, m.wing, o, -.06, 8)
        casement(p, m.wing, kit.Opening(s, 1.15, o.z, 8.98, 0), -.06, 4)
        ring(p.mid("white frames"), "White shade", m.wing, s, 8.98, .57, .72, 0, .04, "f", 8)
        for e in (-1, 1):
            s0, s1 = sorted((s+e*.57, s+e*.72))
            block(p.mid("white frames"), "White shade", m.wing, s0, s1, o.z, 8.98, .04)
        block(p.mid("ledges"), TRIM, m.wing, s-1., s+1., 9.95, 10.08, .24)
    for z0, z1 in ((8.3, 10.), (5.12, 6.98), (2.15, 3.95)):
        plain(p, m.wing, tall(SQUARE, 1.95, z0, z1), .55)
    for z0, z1 in ((4.5, 6.95), (7.27, 9.5)):
        plain(p, m.south, tall(2.85, 1.3, z0, z1))
    plain(p, m.neast, tall(2.6, .95, 7.3, 9.4))
    for s in STREET:
        plain(p, m.neast, tall(s, 1.2, 6.55, 9.5))
        o = arch(s, D["plinth"], 1.3, 4.2)
        hood(p, m.neast, o, "White shade")
        fan(p, m.neast, o, n=8)
        casement(p, m.neast, kit.Opening(o.s, o.w, o.z, 4.2, 0), rows=4)
    flat(p.far("leaves"), "Slat", m.link, -.16, (.75, D["plinth"]), (1.85, D["plinth"]), (1.85, 4.1), (.75, 4.1))
    p.finish()


def entrance(p, f):
    """Blue double door, plain disc over it, plaques and small fittings."""
    o, d = arch(DOOR, D["plinth"]), -.2
    hood(p, f, o)
    fan(p, f, o)
    a, b, z, hi = o.s-o.w/2, o.s+o.w/2, o.z, o.spring
    flat(p.far("leaves"), BLUE, f, d, (a, z), (b, z), (b, hi), (a, hi))
    for e in (0, 1):
        s0 = a+.1+e*(o.w/2-.02)
        s1 = s0+o.w/2-.18
        for z0, z1 in ((z+.42, z+1.02), (z+1.12, z+1.36), (z+1.46, hi-.14)):
            flat(p.mid("door panels"), IRON, f, d+.006, (s0-.016, z0-.016), (s1+.016, z0-.016), (s1+.016, z1+.016), (s0-.016, z1+.016))
            block(p.mid("door panels"), BLUE, f, s0, s1, z0, z1, d+.035, d)
            block(p.near("door mouldings"), BLUE, f, s0+.07, s1-.07, z0+.07, z1-.07, d+.06, d+.035)
        block(p.mid("kick plates"), "Paving light", f, s0-.03, s1+.03, z+.03, z+.32, d+.03, d)
    block(p.near("door mouldings"), "Awning", f, o.s-.012, o.s+.012, z, hi, d+.02, d)
    block(p.mid("kick plates"), "Paving light", f, o.s+.05, o.s+.13, z+.98, z+1.92, d+.11, d+.02)
    plate(p.mid("door disc"), "Ochre dull", f, d+.05, d+.16, *[(o.s+.31*cos(pi/8+tau*i/8), hi+.27+.33*sin(pi/8+tau*i/8)) for i in range(8)])
    plate(p.near("door disc rim"), "Bark light", f, d+.155, d+.175, *[(o.s+.22*cos(pi/8+tau*i/8), hi+.27+.24*sin(pi/8+tau*i/8)) for i in range(8)])
    for s0, s1 in ((a-.12, a), (b, b+.12)):
        block(p.mid("grey frames"), TRIM, f, s0, s1, z, hi-.28, .02)
    fit = p.near("fittings")
    for mat, s, h, w, t, out in (("Door dark", 6.13, 3.35, .37, .21, .03), ("Plaque dark", 6.07, 2.86, .15, .24, .06), ("White shade", 8.87, 4.74, .2, .24, .08),
                                 ("Plaque dark", 8.47, 4.1, .26, .13, .02), ("Door dark", 8.74, 3.6, .19, .18, .03), ("Door dark", 8.75, 3.37, .35, .2, .03),
                                 ("Marble", 13.13, 3.84, .47, .27, .02), ("White shade", 13.35, 5.6, .18, .24, .08), ("White shade", 1.34, 4.6, .26, .1, .16),
                                 ("White shade", 12.98, 4.63, .26, .1, .16), ("White shade", 5.42, 9.72, .24, .1, .16), ("White shade", 9.35, 9.7, .24, .1, .16)):
        block(fit, mat, f, s-w/2, s+w/2, h-t/2, h+t/2, out)
    flat(fit, "Plaque", f, .026, (12.94, 3.74), (13.32, 3.74), (13.32, 3.94), (12.94, 3.94))
    for s, h in ((.8, 5.62), (13.7, 5.5)):
        kit.lathe(fit, "Marble", f.xy(s, .16), h-.1, [(.03, 0), (.085, .05), (.085, .12), (.06, .16)], 8)
        kit.lathe(fit, "Soot", f.xy(s, .16), h-.15, [(0, 0), (.06, .02), (.07, .06)], 8)


def portico(m):
    """Balcony slabs, porch and steps."""
    p, f, z = kit.Parts(4, "Embassy porch"), m.front, D["slab"]
    c, split = m.main, NORTH["wing"]-.1

    def slab(part, trim, c, s0, s1, out, z, edge=.17, deep=.42):
        """Thin edge, underside that slopes back to the wall."""
        q = lambda s, d, h: c.xyz(s, d, z+h)
        for a, b in zip(k := kit.cuts(c, s0, s1), k[1:]):
            part.face("White", q(a, out, -edge), q(b, out, -edge), q(b, out, 0), q(a, out, 0))
            part.face("White stain", q(a, out, 0), q(b, out, 0), q(b, 0, 0), q(a, 0, 0))
            part.face("White shade", q(a, .1, -deep), q(b, .1, -deep), q(b, out, -edge), q(a, out, -edge))
            trim.face("White shade", q(a, .16, -deep-.07), q(b, .16, -deep-.07), q(b, .16, -deep+.03), q(a, .16, -deep+.03))
            trim.face("White", q(a, out+.04, -.07), q(b, out+.04, -.07), q(b, out+.04, .012), q(a, out+.04, .012))
            trim.face("White", q(a, out+.04, .012), q(b, out+.04, .012), q(b, out-.1, .012), q(a, out-.1, .012))
            trim.face("White shade", q(a, out-.01, -.07), q(b, out-.01, -.07), q(b, out+.04, -.07), q(a, out+.04, -.07))
        for s, e in ((s0, 1), (s1, -1)):
            f = [q(s, 0, -deep), q(s, .1, -deep), q(s, out, -edge), q(s, out, 0), q(s, 0, 0)]
            part.face("White", *f[::e])

    out = D["balcony"]
    s0, s1, d1 = D["landing"]
    west, east = m.west.length, m.west.length+f.length
    slab(p.far("balcony"), p.mid("balcony lip"), c, .02, west+s0, out, z)
    slab(p.far("balcony"), p.mid("balcony lip"), c, west+s1, east+17.4, out, z)
    slab(p.far("balcony"), p.mid("balcony lip"), m.pavilion, .85, 6.2, .85, 6.32)
    slab(p.far("balcony"), p.mid("balcony lip"), m.wing, .05, split, NORTH["slab"], NORTH["balcony"], .16, .3)
    slab(p.far("balcony"), p.mid("balcony lip"), m.neast, 6., 12.4, .85, 6.5, .14, .3)
    slab(p.mid("small balcony"), p.mid("balcony lip"), m.south, 1.6, 3.4, .5, 7.22, .14, .22)
    for s in (.5, 2.3, 3.8, 5.6, 7.1, 9.):
        # Scrolled brackets, drawn on a line that runs out from the wall.
        shape = (0, 5.2), (.22, 5.27), (.4, 5.58), (.78, 5.7), (.96, 6.08), (0, 6.08)
        for e in (-1, 1):
            q = [m.wing.xyz(s+.12*e, x, z) for x, z in shape]
            p.mid("brackets").face("White", *q[::-e])
        for (x, z), (y, h) in zip(shape[:5], shape[1:]):
            p.mid("brackets").face("White", m.wing.xyz(s-.12, x, z), m.wing.xyz(s+.12, x, z), m.wing.xyz(s+.12, y, h), m.wing.xyz(s-.12, y, h))
    # Porch: architrave in three steps, slab over it, pale ceiling.
    a, b, d = D["portico"]
    far, top, low = p.far("porch"), z-.18, 5.48
    face = kit.Chain([f.xy(a, 0), f.xy(a, d+.02), f.xy(b, d+.02), f.xy(b, 0)])
    inner = kit.Chain([f.xy(b-.44, 0), f.xy(b-.44, d-.42), f.xy(a+.44, d-.42), f.xy(a+.44, 0)])
    lip = kit.Chain([f.xy(s0, out), f.xy(s0, d1), f.xy(s1, d1), f.xy(s1, out)])
    kit.quad(far, "White", face, 0, face.length, low, top, 0)
    kit.quad(far, "White shade", inner, 0, inner.length, low, 5.9, 0)
    far.face("Ceiling", *[f.xyz(s, e, 5.9) for s, e in ((a+.44, 0), (b-.44, 0), (b-.44, d-.42), (a+.44, d-.42))])
    for q in (((a, 0), (a+.44, 0), (a+.44, d-.42), (a, d+.02)), ((b-.44, 0), (b, 0), (b, d+.02), (b-.44, d-.42)), ((a, d+.02), (a+.44, d-.42), (b-.44, d-.42), (b, d+.02))):
        far.face("White shade", *[f.xyz(s, e, low) for s, e in q])
    kit.quad(far, "White", lip, 0, lip.length, z-.16, z, 0)
    far.face("White stain", *[f.xyz(s, e, z) for s, e in ((s0, d1), (s1, d1), (s1, 0), (s0, 0))])
    far.face("White shade", *[f.xyz(s, e, z-.16) for s, e in ((s0, 0), (s1, 0), (s1, d1), (s0, d1))])
    steps = p.mid("porch mouldings")
    for z0, z1, e in ((5.62, 5.64, .02), (5.64, 5.98, .035), (5.98, 6.075, .3)):
        kit.slab(steps, "White", face, 0, face.length, z0, z1, 0, e, back=False, ends=False)
    for h in (5.6, 5.8, 5.97):
        kit.quad(p.near("porch lines"), "White stain", face, 0, face.length, h, h+.022, .039 if h > 5.6 else .004)
    kit.slab(steps, "White", lip, 0, lip.length, z-.05, z+.015, 0, .05, back=False, ends=False)
    for s in (a+.22, b-.22):
        column(p, f, s, d-.2, .22, .22)
        column(p, f, s, .02, .22, .12)
    for i in range(5):
        h, e, w = D["plinth"]+.005-.206*i, .7+.31*i, 1.04+.35*i
        lo = h-.206 if i < 4 else D["walk"]-.02
        kit.slab(p.far("steps"), "Grey stain", f, DOOR-w, DOOR+w, lo, h, 0, e, "Paving light", back=False, bottom=False)
        kit.slab(p.near("nosings"), "Paving dark", f, DOOR-w-.006, DOOR+w+.006, h-.05, h-.035, 0, e+.006, back=False, bottom=False)
        for x in (-.33, .33):
            s = DOOR+x*2*w+.1*(i % 2)
            kit.quad(p.near("nosings"), "Paving dark", f, s-.005, s+.005, lo, h, e+.005)
    # Iron on every balcony.
    r = kit.Parts(5, "Embassy balcony iron")
    k = .07
    railing(r, [c.xy(.05, out-k), c.xy(west, out-k), c.xy(west+s0+k, out-k), f.xy(s0+k, d1-k), f.xy(s1-k, d1-k),
                c.xy(west+s1-k, out-k), c.xy(east, out-k), c.xy(east+17.35, out-k), c.xy(east+17.35, .03)], z, range(1, 6))
    for path, x0, x1, e, h in ((m.pavilion, .9, 6.15, .8, 6.32), (m.wing, .1, split-.05, NORTH["slab"]-.06, NORTH["balcony"]), (m.south, 1.65, 3.35, .45, 7.22), (m.neast, 6.05, 12.35, .8, 6.5)):
        railing(r, [path.xy(x0, .03), path.xy(x0, e), path.xy(x1, e), path.xy(x1, .03)], h, (1,) if path is m.wing else ())
    flags(r, f, d1-.16)
    r.finish()
    p.finish()


def column(p, f, s, d, half, deep):
    """Square column with pedestal, base and capital, centred at (s, d)."""
    def ring(part, mat, grow, z0, z1, top=False):
        a, b, x, y = s-half-grow, s+half+grow, d-deep-grow, d+deep+grow
        c = kit.Chain([f.xy(a, max(0, x)), f.xy(a, y), f.xy(b, y), f.xy(b, max(0, x))])
        kit.quad(part, mat, c, 0, c.length, z0, z1)
        if x > 0:
            part.face(mat, f.xyz(b, x, z0), f.xyz(a, x, z0), f.xyz(a, x, z1), f.xyz(b, x, z1))
        if top:
            for z, e in ((z1, 1), (z0, -1)):
                part.face(mat, *[f.xyz(u, v, z) for u, v in ((a, y), (b, y), (b, max(0, x)), (a, max(0, x)))][::e])
    ring(p.far("porch columns"), "Coping", 0, D["plinth"], 5.48)
    ring(p.far("porch columns"), TRIM, .085, D["walk"]-.02, D["plinth"])
    for grow, z0, z1 in ((.06, 1.53, 1.9), (.085, 1.9, 1.96), (.03, 1.96, 2.03), (.03, 5.12, 5.17), (.045, 5.3, 5.38), (.085, 5.38, 5.475)):
        ring(p.mid("column mouldings") if grow > .04 else p.near("column beads"), "Coping", grow, z0, z1, True)


def flags(p, f, d):
    """Two poles on the porch with limp plain cloth: one in three bands, one blue. No emblems."""
    fold = .05, .15, .08
    cloth = (((-.02, 0), (.02, 0), (.06, -.05)), ((-.16, -.95), (0, -1.15), (.18, -1.5)), ((-.26, -2.05), (-.04, -2.1), (.2, -2.12)), ((-.23, -2.75), (-.07, -3.1), (.12, -2.75)))
    for s, bands, wide in ((7.43, (BLUE,)*3, .8), (7.9, (IRON, "White", "Flower red"), 1)):
        kit.rod(p.far("flag poles"), "White shade", f.xyz(s, d, D["slab"]), f.xyz(s, d, 13.35), .03, 4, .02, False)
        kit.lathe(p.near("pole tips"), "Ochre", f.xy(s, d), 13.35, [(.03, 0), (.05, .05), (0, .1)], 6)
        for e in (1, -1):
            rows = [[f.xyz(s+x*wide, d+w+.006*e, 12.95+z) for (x, z), w in zip(row, fold)] for row in cloth]
            for mat, hi, lo in zip(bands, rows, rows[1:]):
                for k in (0, 1):
                    p.far("flag cloth").face(mat, *[lo[k], lo[k+1], hi[k+1], hi[k]][::e])


def roofs(m):
    p, rng = kit.Parts(3, "Embassy roof"), random.Random(29)
    z, k, out = D["tile"], D["pitch"], D["out"]
    s, e, w, n = offset(m.front, out), offset(m.east, out), offset(m.west, out), offset(m.back, 1.)
    main = [meet(w, s), meet(s, e), meet(e, n), meet(n, w)]
    planes = [(s, z, k), (e, z, k), (n, z, k), (w, z, k)]
    hipped(p, planes, main, z-D["soffit"], rng, rich=(0, 3))
    # Ridge from the planes themselves.
    poly = faces(planes, main)
    ends = [max(poly[i], key=lambda q: climb(planes[i], q)) for i in (0, 2)]
    peak = [(*q, climb(planes[0 if i == 0 else 2], q)) for i, q in enumerate(ends)]
    cap(p, *peak)
    for q, i in ((main[0], 0), (main[1], 0), (main[2], 1)):
        cap(p, (*q, z), peak[i])
    # The garden pavilion runs up to the same ridge from an eave farther out, so its slope is lower.
    pw, ps = offset(m.pavilion, 1.1), offset(m.psouth, 1.1)
    line = kit.Line(ends[0], ends[1])
    run = -((ends[0][0]-pw.a[0])*pw.n[0]+(ends[0][1]-pw.a[1])*pw.n[1])
    low = [(pw, z, (peak[0][2]-z)/run), (ps, z, k), (n, z, k)]
    box = [meet(n, pw), meet(pw, ps), meet(ps, line), meet(line, n)]
    under = lambda q: climb(planes[3], q) > min(climb(x, q) for x in low)
    pick = faces(low, box)
    for plane, shape, rich in zip(low, pick, (True, True, False)):
        p.far("slopes").face("Clay 4", *[(*q, climb(plane, q)) for q in shape])
        tiles(p, plane, shape, rng, under, rich=rich)
    drop = z-D["soffit"]-.012
    for a, b in ((box[0], box[1]), (box[1], box[2]), (box[3], box[0])):
        p.far("eaves").face(TRIM, (*a, z-drop), (*b, z-drop), (*b, z), (*a, z))
    p.far("eaves").face("White shade", *[(*q, z-drop) for q in box[::-1]])
    cap(p, (*box[0], z), peak[1])
    for q in peak:
        kit.lathe(p.mid("finials"), "Clay 4", q[:2], q[2]+.1, [(.2, 0), (.16, .12), (.08, .2), (.1, .28), (0, .36)], 6)
    boards(p, kit.Chain([m.west.xy(1.5), m.west.b, m.front.b, m.east.b]), D["soffit"], out)
    boards(p, kit.Chain([m.pavilion.a, m.pavilion.b, m.psouth.b]), D["soffit"]+.012, 1.1)
    p.mid("link roof").face("Roof grey", *[(*q, D["link"]) for q in (m.linkwest.a, m.linkwest.b, m.link.a, m.link.b)])
    northroof(p, m, rng)
    p.finish()


def northroof(p, m, rng):
    """Big gable over the sea wing and, beside it, a lower hipped strip towards the plaza."""
    z, k, c, r, o = NORTH["eave"], NORTH["pitch"], wingcos(m), NORTH["ridge"], NORTH["wingout"]
    out, drop, high = NORTH["out"], z-NORTH["soffit"], NORTH["wingeave"]
    w, s, e, g = offset(m.wing, out), offset(kit.Line(m.south.a, m.nook2.b), .95), offset(m.neast, out), m.gable
    ring = [meet(w, s), meet(s, e), meet(e, g), meet(g, w)]
    planes = [(s, z, k), (e, z, k), (w, z, k)]
    hipped(p, planes, ring, drop, rng, rich=(0, 2))
    shape = faces(planes, ring)
    for i, q in ((2, ring[0]), (1, ring[1])):
        top = max(shape[i], key=lambda x: climb(planes[i], x))
        cap(p, (*q, z), (*top, climb(planes[i], top)))
    # Wing. Distances run back along the party wall from the sea front.
    v = -m.party.u[0], -m.party.u[1]
    at = lambda s, q: (m.wing.a[0]+m.wing.u[0]*s+v[0]*q, m.wing.a[1]+m.wing.u[1]*s+v[1]*q)
    n, k, low = NORTH["wing"], NORTH["wingpitch"], NORTH["soffit"]+.4
    peak = high+k*c*(r+o)
    # The street wall runs at a slant, so the rear slope turns over a hip to a level eave that follows it.
    street = offset(m.neast, NORTH["streetout"])
    eave = [meet(kit.Line(at(x, 0), at(x, 1)), street) for x in (0, n)]
    end, near = dist(at(0, 0), eave[0]), dist(at(n, 0), eave[1])
    fall, turn = (peak-low)/((end-r)*c), (street, low, NORTH["hip"])
    front, rear = offset(m.wing, o*c), (kit.Line(at(n, end), eave[0]), low, fall)
    down, side = faces((rear, turn), [eave[1], eave[0], at(0, r), at(n, r)])
    hip = max(side, key=lambda q: climb(turn, q))
    knee, mid = dist(at(n, 0), hip), climb(turn, hip)
    for plane, box, rich in (((front, high, k), [at(0, -o), at(n, -o), at(n, r), at(0, r)], True), (rear, down, False), (turn, side, True)):
        p.far("slopes").face("Clay 4", *[(*q, climb(plane, q)) for q in box])
        tiles(p, plane, box, rng, rich=rich)
    cap(p, (*eave[0], low), (*hip, mid))
    back, wall, tip = m.gable.length, m.party.length, high-.22
    # The bare party wall to the neighbour, and the gable that shows over the lower strip.
    p.far("gables").face("White stain", *[(*at(0, q), h) for q, h in ((wall, 0), (0, 0), (0, tip), (-o, tip), (-o, high), (r, peak), (end, low), (end, low-.41), (wall, low-.41))])
    worn(p.near("party wall"), m.party, 0, tip, 0, wall, .012, ramp("White stain", "Whitewash 06", "Whitewash 07", "Whitewash 08"), ((.3, 1.), (.9, .67)))
    crest = lambda q: min(high+(peak-high)*(q+o)/(r+o), peak+(low-peak)*(q-r)/(end-r))
    for i in range(16):
        q = 1.4+(wall-1.8)*(i+rng.random())/16
        streak(p.near("splashes"), "Whitewash 06" if i % 3 else "Whitewash 07", m.party, .02+.004*(i % 2), wall-q, crest(q)-.04,
               rng.uniform(.06, .22), rng.uniform(.8, 3.2))
    p.far("gables").face("White", *[(*at(n, q), h) for q, h in ((-o, tip), (0, tip), (0, 10.35), (back, 10.35), (back, low-.41), (near, low-.41), (near, low), (knee, mid), (r, peak), (-o, high))])
    for a, b, x, y, h, t in ((at(0, -o), at(n, -o), at(0, 0), at(n, 0), high, .22), (*eave[::-1], g.b, m.neast.b, low, .41)):
        p.far("eaves").face(TRIM, (*a, h-t), (*b, h-t), (*b, h), (*a, h))
        p.far("eaves").face("White shade", (*x, h-t), (*y, h-t), (*b, h-t), (*a, h-t))
    cap(p, (*at(0, r), peak), (*at(n, r), peak))
    boards(p, kit.Line(at(0, 0), at(n, 0)), high-.22, o*c)
    # White copings on both gables.
    for x0, x1, line in ((-.12, .14, ((-o-.02, high), (r, peak), (end+.02, low))), (n-.06, n+.22, ((-o-.02, high), (r, peak), (knee, mid), (near+.02, low)))):
        part, rims = p.far("copings"), [[(*at(x, q), z+h) for x, h in ((x0, -.06), (x1, -.06), (x1, .32), (x0, .32))] for q, z in line]
        for f, g in zip(rims, rims[1:]):
            for i in (1, 2, 3):
                part.face("Coping", f[i], g[i], g[(i+1) % 4], f[(i+1) % 4])
            y, x = ((*at(0 if x0 < 0 else n, q), z-.06) for q, z in line[rims.index(f):][:2])
            p.mid("coping undersides").face("White shade", *((y, f[0], g[0], x) if x0 < 0 else (y, x, g[1], f[1])))
        part.face("Coping", *rims[0])
        part.face("Coping", *rims[-1][::-1])
    kit.box(p.mid("roof box"), "White shade", at(2.4, r+1.2), 11, (1.1, .9), peak-.5, peak+.8)


class Repaint:
    """Passes faces on to a part with another finish."""
    def __init__(self, part, finish):
        self.part, self.finish = part, finish

    def face(self, mat, *points):
        self.part.face(self.finish(mat), *points)


class Within:
    """Passes on the faces whose corners all satisfy a test."""
    def __init__(self, part, test):
        self.part, self.test = part, test

    def face(self, mat, *points):
        if all(self.test(*q) for q in points):
            self.part.face(mat, *points)


def bricks(mid, near, ring, angle, rng, away=lambda x, y: 0.):
    """Small street brick in running bond inside a plan outline, its courses along `angle` degrees. Every other course shows its joints
    through strips that cross the whole street, the courses between carry theirs one by one. `away` gives the metres from (x, y) to the
    nearest spot that people look at from close by. Further off there are fewer joints."""
    long, wide, z = *ROAD["brick"], ROAD["z"]+.006
    c, s = cos(angle*pi/180), sin(angle*pi/180)
    turned = [(c*x+s*y, c*y-s*x) for x, y in ring]
    put = lambda q, h: [(c*x-s*y, s*x+c*y, z+h) for x, y in q]
    box = lambda x0, x1, y0, y1, h: put([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h)

    def spans(v, k):
        """Stretches of the line where coordinate k has the value v that lie inside the outline."""
        cut = sorted(a[1-k]+(v-a[k])*(b[1-k]-a[1-k])/(b[k]-a[k]) for a, b in zip(turned, turned[1:]+turned[:1]) if (a[k] > v) != (b[k] > v))
        return [(a, b) for a, b in zip(cut[::2], cut[1::2]) if b-a > .3]

    (x0, y0), (x1, y1) = ([int(f(q[k] for q in turned)/size) for k, size in enumerate((long, wide))] for f in (min, max))
    used = set()
    for _ in range(30):
        # Stretches of a few courses in another tone. These also show at the middle distance.
        j, x = rng.randrange(y0, y1), rng.uniform(0, 1)
        count, tone = rng.choice((1, 3, 3, 5)), rng.choice(("Old brick 05", "Old brick 07", "Old brick 07"))
        both = [spans((j+k+.5)*wide, 1) for k in (0, count-1)]
        if all(both) and not used & {*range(j, j+count)}:
            used |= {*range(j, j+count)}
            a, b = max(both[0][0][0], both[1][0][0]), min(both[0][0][1], both[1][0][1])
            reach = min(b-a, rng.uniform(2., 7.))
            if reach > 1:
                a += (b-a-reach)*x
                mid.face(tone, *box(a, a+reach, j*wide, (j+count)*wide, .004))
    for i in range(x0-1, x1+2):
        for a, b in spans(i*long, 0):
            near.face("Sand joint 04", *box(i*long-.006, i*long+.006, a, b, .008))
    for j in range(y0-1, y1+2):
        y = j*wide
        for a, b in spans(y+wide/2, 1):
            if j % 2:
                x = a
                while x < b:
                    e = min(b, x+long*rng.randrange(7, 22))
                    near.face(rng.choice(("Old brick 05", "Old brick 06", "Old brick 06", "Old brick 07")), *box(x, e, y, y+wide, .012))
                    x = e
            near.face("Sand joint 04", *box(a, b, y-.005, y+.005, .016))
            for i in range(int(a/long)-1, int(b/long)+2):
                x = (i+.5*(j % 2))*long
                if not a+.02 < x < b-long:
                    continue
                far = away(*put([(x+long/2, y+wide/2)], 0)[0][:2])
                if j % 2 and rng.random() < 1.2-far/6.5:
                    near.face("Sand joint 04", *put([(x-.009, y+.005), (x+.009, y+.005), (x, y+wide-.005)], .016))
                if rng.random() < .04-far/400:
                    near.face(rng.choice(("Old brick 04", "Old brick 05", "Old brick 07", "Old brick 08", "Old brick 09", "Rock light")), *box(x+.007, x+long-.007, y+.007, y+wide-.007, .02))


def rounded(a, q, b, r=.5):
    """Points of the quarter circle that rounds the corner q between a and b."""
    u, v = (((p[0]-q[0])/dist(p, q), (p[1]-q[1])/dist(p, q)) for p in (a, b))
    return [tuple(q[i]+r*(u[i]*(1-sin(t))+v[i]*(1-cos(t))) for i in (0, 1)) for t in (pi/8*k for k in range(5))]


def pavement(p, curb, area, angle, seed):
    """Footpath: stone kerb along the chain `curb`, with worn yellow paint on its edge, and square slabs over the plan outline `area`."""
    kit.slab(p.mid("kerb"), "Old marble 08", curb, 0, curb.length, ROAD["z"], FOOT+.004, -.2, 0, back=False, bottom=False)
    p.mid("slabs").face("Old marble 07", *[(*q, FOOT-.013) for q in area])
    slow = weather.mottle(seed, 3., 3., 2)
    weather.brick(p.near("slabs"), area, FOOT-.017, "running", weather.DECK, weather.coats((weather.DECK, lambda x, y: .16+.08*slow(x, y))),
                  size=(.62, .45), joint=.014, angle=angle, seed=seed+1, odd=0., vary=.05)
    rng, s, near = random.Random(seed+2), .7, p.near("kerb wear")
    while s < curb.length-.3:
        # Joints between the stones, then the paint that is left on their edge.
        near.face("Paving dark", *[curb.xyz(x, d, FOOT+.008) for x, d in ((s, 0), (s+.014, 0), (s+.014, -.2), (s, -.2))])
        kit.quad(near, "Stone grey", curb, s, s+.014, ROAD["z"]+.02, FOOT+.004, .006)
        e = s+rng.uniform(.7, 1.2)
        if rng.random() < .8:
            a, b, tone = s+rng.uniform(.02, .12), e-rng.uniform(0, .12), rng.choice(("Ochre dull", "Ochre dull", "Ochre grey"))
            low, lip = [FOOT-rng.uniform(.02, .1) for _ in range(3)], rng.uniform(.03, .09)
            near.face(tone, *[curb.xyz(x, .005, h) for x, h in ((a, low[0]), ((a+b)/2, low[1]), (b, low[2]), (b, FOOT+.004), (a, FOOT+.004))])
            near.face(tone, *[curb.xyz(x, d, FOOT+.008) for x, d in ((a, 0), (b, 0), (b, -lip), (a, -lip*.6))])
        s = e


def border(p, line, seed):
    """Header course that slopes from the street down to the plaza brick, on the right of travel."""
    path, low, rng = kit.Chain(line), PLAN["levels"]["brick"]+.002, random.Random(seed)
    q = lambda s, d, h=0.: path.xyz(s, d, ROAD["z"]+(low-ROAD["z"])*d/.3+h)
    for a, b in zip(path.k, path.k[1:]):
        p.far("street border").face("Old brick 06", q(a, 0), q(a, .3), q(b, .3), q(b, 0))
    for i in range(int(path.length/.15)):
        s, tone = .15*i+.006, rng.choice((4, 5, 5, 6, 6, 7))
        if tone != 6:  # the bed shows that one
            p.near("street border").face(f"Old brick {tone:02}", q(s, .01, .022), q(s, .29, .022), q(s+.138, .29, .022), q(s+.138, .01, .022))


def edge(p, line, up=0.):
    """Side of the brick down to the terrain, on the right of travel. With `up` a stone kerb stands that much higher."""
    path, z = kit.Chain(line), ROAD["z"]
    kit.quad(p.far("street edge"), "Paving dark" if up else "Brick dark", path, 0, path.length, 0, z+(up or .022))
    if up:
        kit.slab(p.mid("street kerb"), "Paving", path, 0, path.length, z-.02, z+up+.006, -.17, .01, bottom=False)


def streets(p, kerb):
    """The three brick streets and the court behind the palace, the low wall on the sea side, and the footpath along the north wall of the
    palace. The houses scene lays the finish of the lane and of the north street, so here they get their bed only."""
    z, path, way = ROAD["z"], kit.Chain(kerb), lambda w, s, d: kit.Line(*w[:2]).xy(s, d*w[2])
    under, k = [path.xy(s, -.15) for s in path.k], path.k
    line = lambda w, side: kit.Line(way(w, 0, side), way(w, 9, side))
    c = [tuple(q) for q in PLAN["map"]["culture"]["en"]]
    foot, wall, last = tuple(PLAN["map"]["rock"]["west"][0]), kit.Line(c[2], c[1]), 52.3  # the terrain of the city map rises from there
    # The city map draws its streets .6 m past their first point, so the brick starts .75 m before it.
    a, b = (foot[0]+.45, foot[1]+.4), way(BAYSIDE, last, -1.03)
    south = [a, way(BAYSIDE, -.75, 1), path.xy(k[5]+.6, -.15)]
    sea = [*south, *under[5::-1], (-58.4, 126.75), (-57.2, 127.05), way(BAYSIDE, 48.6, 1), way(BAYSIDE, last, 1), b, way(BAYSIDE, 1., -1.03)]
    front = [path.xy(k[6]+.3, -.15), way(SIDEWAY, -.75, -1), way(SIDEWAY, -.75, 1), meet(line(SIDEWAY, 1), line(NORTHWAY, 1))]
    corner = meet(line(SIDEWAY, 1), kit.Line(*HOUSES[:2]))
    yard = [*front, corner, HOUSES[0], (-23.45, 122.1), (-25.25, 130.2), (-25.95, 133.2), way(SIDEWAY, 45.6, -1.), (-30.2, 131.6), *under[:6:-1]]
    plaza = [front[-1], way(NORTHWAY, 30.2, 1), (c[13][0]-.1, c[13][1]-.15)]
    back = [wall.xy(wall.length-6.4, -.15), way(LANE, .6, 1), way(LANE, 24.8, 1), way(LANE, 24.8, -1), HOUSES[3]]
    north = [*plaza, (c[0][0]+.15, c[0][1]-.15), wall.xy(wall.length-.15, -.15), *back, HOUSES[2], HOUSES[1], corner]
    paseo = load("bovedas_pergola")
    paseo.F = flora  # its own build does the same
    screen, crest = backwall(paseo)
    lot = paseo.D["lot"]
    court = [back[1], back[0], wall.xy(.4, -.15), *(screen.xy(s, .33) for s in (screen.length, 0)), lot[0], lot[3], back[2]]
    for ring in (sea, yard, north, court):
        p.far("street").face("Old brick 06", *[(*q, z) for q in weather.plan(ring)])
    for ring, angle, seed in ((sea, 119.9, 78), (court, 11.9, 79)):
        bricks(p.mid("street"), p.near("street"), ring, angle, random.Random(seed))
    for i, q in enumerate((south, front, plaza)):
        border(p, q, i)
    edge(p, back[3:], .06)
    for q in (back[2:4], [way(BAYSIDE, 48.6, 1), way(BAYSIDE, last, 1)], [way(BAYSIDE, last, 1), b], yard[8:10]):
        edge(p, q)
    # The low wall runs on .3 m into the end of the one round the plaza.
    west = kit.Line(*(tuple(q) for q in PLAN["map"]["rock"]["west"][:2]))
    side = kit.Chain([way(BAYSIDE, last+.05, -1.214), way(BAYSIDE, 1., -1.214), foot, west.xy(.3, .02)])
    kit.seawall(*(Repaint(part("sea wall"), lambda m: "White shade" if m == "Coping" else m) for part in (p.far, p.mid, p.near)), side, 0, side.length, ROAD["wall"], z, 5)
    inner = kit.Chain([side.xy(s, -.733) for s in side.k[-2::-1]])
    weather.skin(p.near("sea wall coat"), inner, z, ROAD["wall"]-.12, *weather.whitewash(6, z-.1, ROAD["wall"]-.12, .5), cell=1.25, lift=.006, seed=6)
    rng, s = random.Random(9), .1
    while s < side.length-.5:
        # Coping stones, each with its own dirt, and the joints between them.
        e = min(s+rng.uniform(1., 1.7), side.length-.35)
        for a, b, h, tone in ((s, e, .005, weather.WHITE.tone(rng.uniform(.12, .34))), (e-.012, e, .01, "Whitewash 09")):
            p.near("sea wall coping").face(tone, *[side.xyz(x, d, ROAD["wall"]+h) for x, d in ((a, -.08), (b, -.08), (b, -.785), (a, -.785))])
        s = e
    # Footpaths along the palace and along the two houses, whose walls stand up to .9 m behind the mapped line. The houses scene
    # brings the slabs and the kerb of the second one.
    long, out = wall.length, ROAD["path"]
    for path, s0, s1, inner, wide in ((wall, .4, long-.16, -.05, out-.16), (houses := kit.Chain([(-23.45, 122.1), *HOUSES]), 0, houses.length, -1., .9)):
        kit.slab(p.far("footpaths"), "Paving dark", path, s0, s1, 0, FOOT-.022, inner, wide, "Paving", back=False, bottom=False)
    curb = kit.Chain([wall.xy(.9, out), *rounded(wall.xy(0, out), wall.xy(long, out), wall.xy(long, 0)), wall.xy(long, -.05)])
    pavement(p, curb, [*(curb.xy(s, -.19) for s in curb.k), wall.xy(.4, -.05)], 10.5, 71)
    masonry(screen, crest)
    growth(paseo, screen, crest)


def backwall(paseo):
    """Town side of the white wall north of the palace, which belongs to the paseo scene: its line going south and the height just under
    its coping."""
    line, top, _ = list(paseo.landlines(paseo.Site(environment())))[1]
    path = kit.Line(line.p[-1], line.p[0])
    return path, lambda s: top(path.length-s)-.1


def masonry(path, crest):
    """Brown stone and brick before that wall, whose own face stands .31 m from the line."""
    p, rng, long = kit.Parts(1, "Paseo back wall"), random.Random(81), path.length
    lid = lambda s: crest(s)-.17
    kit.quad(p.far("masonry"), "Shore rock 08", path, 0, long, 0, crest, .37)
    kit.slab(p.far("ledge"), "Shore rock 07", path, 0, long, lid, crest, .3, .47, back=False)
    kit.quad(p.near("mortar"), "Shore rock 10", path, 0, long, 0, lid, .377)
    slow, damp, pick = weather.mottle(82, 3.5, 1.2, 2), weather.mottle(83, .8, .5, 2), weather.painter((weather.ROCK, weather.SEA))
    tone = weather.coats((weather.ROCK, lambda s, z: .56+.12*slow(s, z)+.05*damp(s, z)+.12*weather.clip(1-(z-.45)/.9)+.1*weather.clip(1-(lid(s)-z)/.6)),
                         (lambda s, z: .45, weather.SEA, .4))
    z, i = ROAD["z"], 0
    while z < lid(long):
        # Uneven courses of stone, with a thin levelling course of brick after every fourth.
        brick, s, i = i % 5 == 4, rng.uniform(-.3, 0), i+1
        high = .075 if brick else rng.uniform(.17, .32)
        while s < long:
            e = s+(.26 if brick else rng.uniform(.8, 2.1)*high)
            a, b, h = max(s, 0)+.008, min(e, long)-.008, rng.uniform(.386, .392) if brick else rng.uniform(.388, .408)
            tops = [min(z+high-.014-rng.uniform(0, .012), lid(x)-.003) for x in (a, b)]
            if b-a > .05 and min(tops) > z+.02:
                name = rng.choice(("Old brick 07", "Old brick 08", "Old brick 09")) if brick else pick(weather.mix(tone(s, z), weather.ROCK(rng.uniform(.25, .85)), rng.uniform(0, .4)))[0]
                p.near("stones").face(name, *[path.xyz(x, h, y) for x, y in ((a, z+rng.uniform(0, .01)), (b, z+rng.uniform(0, .01)), (b, tops[1]), (a, tops[0]))])
            s = e
        z += high
    s = .6
    while s < long:
        kit.quad(p.near("mortar"), "Shore rock 10", path, s, s+.014, lid, crest, .474)
        s += rng.uniform(.5, .95)
    p.finish()


def growth(paseo, path, crest):
    """Bougainvillea that hangs over that wall from the walk above: the loose masses of the pergola, in strands of uneven length. All of
    it stays on the town side."""
    p, rng, long, noise = kit.Parts(6, "Paseo back wall growth"), random.Random(84), path.length, weather.noise
    spot = lambda x, y: ((x-path.a[0])*path.u[0]+(y-path.a[1])*path.u[1], (x-path.a[0])*path.n[0]+(y-path.a[1])*path.n[1])

    def outside(x, y, z):
        s, d = spot(x, y)
        return -.3 < s < long+.1 and d > (.08 if z > crest(s)+.12 else .42)
    parts = SimpleNamespace(**{level: lambda name, get=getattr(p, level): Within(get(name), outside) for level in ("far", "mid", "near")})
    count, out = 25, (.75*path.n[0], .75*path.n[1], .5)
    for i in range(count):
        s = .7+(long-1.4)*(i+rng.uniform(-.3, .3))/(count-1)
        family = ("Magenta", "Magenta", "Flame", "Magenta", "Snow", "Magenta")[int(6*weather.clip(noise(s*.45, 1., 87)*1.5-.25, 0, .99))]
        h, r, down = rng.uniform(-.1, .3), rng.uniform(.75, 1.), .5+3.6*noise(s*.42, 5., 85)
        while h > -down:
            green = .45*noise(s*.9, h, 88)

            def paint(k, up):
                t = .16+.4*k+.2*up+rng.uniform(-.14, .14)
                bright = rng.random() < (.75-green if k > .5 else .3)
                return flora.tone(family if bright and k > .5 else family+" haze" if bright else "Vine leaf", t+.1*bright)
            c = path.xyz(s+rng.uniform(-.3, .3), .45+.55*r, crest(s)+h)
            paseo.mass(parts, "bougainvillea", rng, c, (r, r, .85*r), out, paint, round(66*r), .25, .5, core=8, mid=10, far=1, blossoms=(family, round(13*r), .075), broad=.6)
            a = c[0]+.7*r*path.n[0], c[1]+.7*r*path.n[1], c[2]-.3*r
            paseo.trail(parts.near("shoots"), a, (.4*path.n[0]+rng.uniform(-.5, .5), .4*path.n[1]+rng.uniform(-.5, .5), -1.), rng.uniform(.6, 1.2), rng, family, .5)
            h, r = h-.8*r, max(.5, r*rng.uniform(.72, .95))
    for i in range(9):
        flora.fallen(p.near("petals"), path.xy(1.5+2.9*i, 1.2+.4*(i % 3)), ROAD["z"]+.02, 1.3, 26, 90+i, "Magenta")
    p.finish()


def grounds(m):
    """Raised footpath with its yellow kerb, the brick beside it, garden wall, blue fence, side gate, bollards."""
    p, f, z = kit.Parts(4, "Embassy footpath"), m.front, D["walk"]
    g = kit.Line(m.wing.b, m.pavilion.b)
    kerb = [m.wing.xy(-.4, 1.9), (-52.1, 116.5), (-42.2, 99.4), f.xy(.28, 3.1), f.xy(1., 4.9), f.xy(2.2, 5.65), f.xy(12., 5.75), f.xy(13.4, 4.75),
            f.xy(14.6, 2.8), f.xy(15.25, .4), m.east.xy(2.9, 1.28), m.east.xy(m.east.length, 1.4), m.neast.xy(m.neast.length, 1.4)]
    path = kit.Chain(kerb)
    p.far("footpath").face("Paving", *[(*q, z) for q in (*kerb, m.neast.b, m.wing.a)])
    kit.quad(p.far("footpath"), "Paving dark", path, 0, path.length, 0, .36)
    kit.quad(p.far("footpath"), KERB[0], path, 0, path.length, .36, z)
    for a, b in ((kerb[-1], m.neast.b), (m.wing.a, kerb[0])):
        p.far("footpath").face("Paving dark", (*a, 0), (*b, 0), (*b, z), (*a, z))
    kit.slab(p.mid("kerb"), KERB[0], path, 0, path.length, .38, z+.028, -.17, .012, bottom=False)
    rng = random.Random(8)
    for i in range(0, int(path.length)*4, 7):
        # Joints between the kerb stones, scuffs on the edge and dirt in the corner of the street.
        a, lip, low = .25*i+.5, z+.028, PLAN["levels"]["brick"]
        kit.quad(p.near("kerb wear"), KERB[3], path, a, a+.012, low, lip, .017)
        b, e, h = a+rng.uniform(.05, .4), rng.uniform(.15, .6), rng.uniform(.012, .03)
        flat(p.near("kerb wear"), KERB[rng.choice((1, 2, 3))], path, .018, (b, lip-h*.4), (b+e*.4, lip-h), (b+e, lip-h*.7), (b+e*.9, lip), (b+e*.1, lip))
    # Small slabs on end against the front, larger ones elsewhere.
    house = [m.neast.b, m.neast.a, m.link.b, m.link.a, m.east.b, m.east.a, m.west.b, m.west.a, m.psouth.a, m.pavilion.a, m.linkwest.b, m.linkwest.a, m.wing.b, m.wing.a]
    slow, damp = weather.mottle(31, 5., 5., 2), weather.mottle(35, 1.3, 1.3, 2)
    tone = weather.coats((weather.DECK, lambda x, y: .1+.07*slow(x, y)+.05*damp(x, y)))
    weather.brick(p.near("paving"), [*kerb, *house], z, "running", weather.DECK, tone, size=(.9, .45), joint=.014, angle=degrees(atan2(f.u[1], f.u[0]))+90,
                  seed=12, odd=0., vary=.035, scale=1.8, where=lambda x, y: (x-f.a[0])*f.n[0]+(y-f.a[1])*f.n[1] > 0)
    streets(p, kerb)
    # Garden wall between the pavilion corner and the north block.
    w, piers = kit.Parts(1, "Embassy garden wall"), (1.2, 3.95, 6., 7.55, 11.85)
    for s in piers:
        q = g.xy(s, -.05)
        ang = 127
        kit.box(w.far("piers"), TRIM, q, ang, (.44, .44), z-.1, 3.95)
        kit.box(w.mid("pier caps"), "White shade", q, ang, (.62, .62), 3.8, 3.955)
        kit.box(w.mid("pier caps"), "White shade", q, ang, (.52, .52), 3.95, 4.05)
        kit.lathe(w.mid("pier caps"), "White shade", q, 4.05, [(.3, 0), (.22, .1), (0, .17)], 4, pi/4+ang*pi/180)
        kit.box(w.mid("pier caps"), "White shade", q, ang, (.5, .5), 3.62, 3.69)
        kit.box(w.mid("pier caps"), TRIM, q, ang, (.52, .52), z-.05, .95)
    for s0, s1 in ((4.15, 5.8), (7.75, 11.65), (12.05, g.length)):
        kit.quad(w.far("dado"), TRIM, g, s0, s1, z-.05, 2.15, .1)
        kit.quad(w.far("dado"), "White", g, s0, s1, 2.15, 3.27, .02)
        worn(w.near("dado paint"), g, z, 2.15, s0, s1, .11, GREY, SPLASH)
        kit.quad(w.far("dado"), "White", kit.Line(g.xy(s1, -.2), g.xy(s0, -.2)), 0, s1-s0, z-.05, 3.27)
        kit.slab(w.mid("dado mouldings"), "White", g, s0, s1, 3.12, 3.275, -.22, .14)
        for z0, z1, e in ((2.15, 2.24, .16), (2.24, 2.32, .1), (3.02, 3.07, .06), (3.07, 3.12, .1)):
            kit.slab(w.mid("dado mouldings"), "White", g, s0, s1, z0, z1, -.05, e, back=False)
        n = max(1, round((s1-s0)/1.5))
        for i in range(n):
            a = s0+(s1-s0)*i/n
            block(w.mid("dado mouldings"), "White", g, a+.14, a+(s1-s0)/n-.14, 2.45, 2.92, .045, .02)
    w.finish()
    i = kit.Parts(5, "Embassy fence")
    guard(i, g, 3.95, g.length, 3.3, 5.25)
    for s0, s1 in ((1.42, 3.73), (6.22, 7.33)):
        # Side gates: blue sheet below, bars above.
        top = 2.9 if s0 < 2 else 2.2
        block(i.mid("gates"), BLUE, g, s0, s1, z+.05, top, .03, -.03)
        for j in range(1, n := round((s1-s0)/.4)):
            x = s0+(s1-s0)*j/n
            flat(i.near("gate seams"), IRON, g, .042, (x-.012, z+.2), (x+.012, z+.2), (x+.012, top-.12), (x-.012, top-.12))
        for x in (z+.2, top-.12):
            flat(i.near("gate seams"), IRON, g, .046, (s0+.04, x-.012), (s1-.04, x-.012), (s1-.04, x+.012), (s0+.04, x+.012))
        block(i.mid("gates"), BLUE, kit.Line(g.xy(s1, -.03), g.xy(s0, -.03)), 0, s1-s0, z+.05, top, .005, 0)
        guard(i, g, s0-.1, s1+.1, top, 5.15 if s0 < 2 else 3.7, False)
    q = g.xy(4.95, 0)
    kit.rod(i.mid("fence"), "White", (*q, 4.1), (*q, 5.3), .035, 5)
    i.finish()
    b = kit.Parts(6, "Embassy furniture")
    # Six bollards stand on the street a metre outside the kerb, two on the footpath. Their feet run down to the terrain.
    row, step = kit.Line((-37.5, 89.2), (-48.3, 108.)), 4.3
    for q, h in [(row.xy(step*i), ROAD["z"]) for i in range(6)]+[(g.xy(s, 1.2), z) for s in (5.9, 7.7)]:
        post(b, q, h)
    furnish(b, m)
    b.finish()
    p.finish()


def guard(p, path, s0, s1, z0, z1, spikes=True):
    """Close blue bars with mesh bands and spikes that lean outwards."""
    for z in (z0+.05, (z0+z1)/2, z1):
        bar(p.mid("fence"), IRON, path.xyz(s0, 0, z), path.xyz(s1, 0, z), .025)
    n = round((s1-s0)/.12)
    for i in range(n+1):
        s = s0+(s1-s0)*i/n
        if i % 6 == 0:
            bar(p.mid("fence"), IRON, path.xyz(s, 0, z0), path.xyz(s, 0, z1), .016)
        else:
            bar(p.near("fence bars"), IRON, path.xyz(s, 0, z0), path.xyz(s, 0, z1), .01, path.n)
        if spikes and i % 2 == 0:
            bar(p.near("spikes"), "Iron light", path.xyz(s, 0, z1), path.xyz(s, .4, z1+.38), .01)
    if spikes:
        for j in range(8):
            z = z0+.5+(z1-z0-.6)*j/8
            flat(p.near("fence mesh"), IRON, path, .03, (s0, z), (s1, z), (s1, z+.045), (s0, z+.045))
        bar(p.mid("fence"), IRON, path.xyz(s0, .3, z1+.28), path.xyz(s1, .3, z1+.28), .01)


def post(p, q, z):
    """Cast-iron bollard with a round head."""
    kit.lathe(p.mid("bollards"), "Iron", q, z, [(.1, -.4), (.08, .72), (.11, .77), (.055, .82), (.09, .87), (.085, .95), (0, 1.)], 6)
    kit.lathe(p.near("bollard rings"), "Iron", q, z, [(.14, 0), (.12, .1)], 6)


def furnish(p, m):
    """Pots, coolers and the porch lantern."""
    f, c, z = m.front, m.main, D["slab"]
    west, east = m.west.length, m.west.length+m.front.length
    s0, s1, d1 = D["landing"]
    for i, (q, h, y) in enumerate(((f.xy(s0+.5, d1-.55), 1.4, z), (f.xy(s1-.5, d1-.55), 1.35, z), (c.xy(west-.1, .8), 1.35, z), (c.xy(east+.2, .8), 1.3, z),
                                   (m.wing.xy(9., .72), 1.2, NORTH["balcony"]), (m.wing.xy(6.4, .72), 1.1, NORTH["balcony"]), (m.wing.xy(.45, .72), 1., NORTH["balcony"]),
                                   (m.south.xy(1.95, .27), 1., 7.22))):
        palm(p, q, y, h, 40+i, i < 2)
    for i, (path, s, d) in enumerate(((f, 1.6, .9), (f, 12.4, .9), (m.pavilion, 5.8, .5))):
        q, y = path.xy(s, d), 6.32 if path is m.pavilion else z
        kit.lathe(p.mid("pots"), "Clay 3" if i % 2 else "White shade", q, y, [(.13, 0), (.21, .32)], 6)
        flora.shrub(p.mid("shrubs"), p.near("shrubs"), p.near("shrubs"), q, y+.26, .28, .6, 60+i, flowers=("Flame",)*(i % 3 == 1))
    for path, s, d, y in ((m.west, 3.5, .1, z+1.4), (m.west, 3.4, .32, z+.05), (m.west, 4.5, .78, z+.05), (m.west, 5.8, .78, z+.05), (m.west, 7.65, .1, z+1.4), (m.west, 12.9, .5, z+.05), (m.east, 1.8, .4, z), (m.east, 10.7, .32, z), (m.nook2, .6, .05, 6.7), (m.nook2, .6, .05, 7.5)):
        cooler(p, path, s, d, y)
    # Clay canopy over the side door on the street.
    a = kit.Line(m.link.xy(.2), m.link.xy(2.2))
    kit.slab(p.mid("side canopy"), "Terracotta", a, 0, 2., 4.55, 4.62, 0, .02)
    p.mid("side canopy").face("Terracotta", a.xyz(0, 1., 4.35), a.xyz(2., 1., 4.35), a.xyz(2., 0, 4.75), a.xyz(0, 0, 4.75))
    p.mid("side canopy").face("White shade", a.xyz(0, 0, 4.73), a.xyz(2., 0, 4.73), a.xyz(2., 1., 4.33), a.xyz(0, 1., 4.33))
    for i in range(8):
        s = .125+.25*i
        for e in (-1, 1):
            q = [a.xyz(s+e*.1, 1.03, 4.345), a.xyz(s, 1.03, 4.43), a.xyz(s, 0, 4.84), a.xyz(s+e*.1, 0, 4.76)]
            p.near("canopy tiles").face(TILES[i % 4], *q[::-e])
    lamp = kit.Parts(7, "Embassy porch lantern")
    q, y = f.xy(DOOR+.02, 2.1), 4.72
    kit.rod(lamp.near("chain"), "Iron", (*q, y+.5), (*q, 5.9), .012, 4, caps=False)
    kit.lantern(lamp.mid("lantern"), lamp.near("lantern"), q, y, .74)
    lamp.finish()


def trees():
    """Dark trees in the yard behind the party wall, which hide most of its gable from the bay (28788908).

    No near leaves: the plaza never shows them, and the lower levels are enough for the far shore."""
    p, unused = kit.Parts(6, "Embassy yard"), kit.Parts(6, "unused").near()
    dark = lambda m: re.sub(r"(?<=leaf )\d+", lambda k: str(max(0, int(k[0])-3)), m)  # three tones down
    far, mid = Repaint(p.far("trees"), dark), Repaint(p.mid("trees"), dark)
    flora.great_fig(far, mid, unused, (-53.9, 133.5), 0, 14.8, 5.6, 7, .46)
    flora.small_tree(None, mid, unused, (-57.2, 132.1), 0, 8.6, 2.9, 9, .4, "Fig leaf")
    for q, r, h, seed in (((-57.6, 129.6), 1., 2.2, 3), ((-54.2, 130.2), 1.2, 2.6, 4)):
        flora.shrub(None, mid, unused, q, 0, r, h, seed, .5)
    p.finish()


def build(parts=()):
    m = Plan(environment().map["embassy"]["en"])
    shell(m)
    openings(m)
    portico(m)
    roofs(m)
    grounds(m)
    trees()


if __name__ == "__main__":
    begin()
    build()
    kit.finish(LIMITS, AT)
