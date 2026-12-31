"""Streaked wall faces, ragged holes, runs of water and dirt lines, shared by the arcade, the stair and the sea walls."""
# SPDX-License-Identifier: CC0-1.0
from bovedas_kit import cuts, level, weather as w
from math import ceil, cos, sin, tau
from types import SimpleNamespace
import random


def pool(k, *names):
    """Finishes of the kit as one ramp for `weather.painter`. A name without its number stands for its whole ramp."""
    got = [n for n in k.PAINT if n in names or n.rstrip("0123456789").strip() in names]
    return SimpleNamespace(names=got, rgb=[w.linear(k.PAINT[n][1]) for n in got])


def blend(k, *names):
    """Function from 0 to 1 that runs through some finishes in equal steps. The result is a linear colour."""
    c = [w.lab(w.linear(k.PAINT[n][1])) for n in names]

    def f(t):
        t = w.clip(t)*(len(c)-1)
        i = min(int(t), len(c)-2)
        return w.unlab(w.mix(c[i], c[i+1], t-i))
    return f


def flat(k, name):
    """One finish as (ramp, field)."""
    c = w.linear(k.PAINT[name][1])
    return SimpleNamespace(names=[name], rgb=[c]), lambda s, z: c


def even(tone, spread, seed, across=3., up=2.):
    """White paint of nearly one tone, so that no face of the mesh shows its edges."""
    cloud = w.mottle(seed, across, up, 2)
    return w.WHITE, lambda s, z: w.WHITE(tone+spread*cloud(s, z))


def upright(part, path, z0, z1, tones, field, cell, d=0., lean=0., s0=0., s1=None, at=(), seed=1, grit=0., wander=.3):
    """Wall face of slender upright cells, about cell[0] wide and cell[1] tall. Returns its Sheet.

    The edges between columns wander and neighbours are half a cell out of step, so tones meet along long slanting lines, as runs
    of water do. A cell takes the tone nearest to the mean of field(s, z) inside it. Levels may be functions of s that bend at `at`.
    """
    rng, pick, (wide, tall), out = random.Random(seed), w.painter(tones), cell, w.Sheet()
    s1, owe, far = path.length if s1 is None else s1, [0., 0., 0.], cell[0] > .5
    stay = cuts(path, s0, s1, at)
    x = [stay[0]]
    for a, b in zip(stay, stay[1:]):
        n = max(1, round((b-a)/wide))
        x += [a+(b-a)*(i+1+(rng.uniform(-.3, .3) if i < n-1 else 0))/n for i in range(n)]
    fixed, rows = set(stay), []
    for j, s in enumerate(x):
        low, high = level(z0, s), level(z1, s)
        n = max(1, round((high-low)/tall))
        steps = [i+(.5 if j % 2 else 0)+rng.uniform(-.3, .3) for i in range(0 if j % 2 else 1, n)]
        inner = [(s+(0 if s in fixed else rng.uniform(-wander, wander)*wide), low+(high-low)*v/n) for v in steps]
        rows.append([(s, low), *inner, (s, high)] if high-low > 1e-3 else [(s, low)])

    def paint(ring):
        lo, hi = [min(p[i] for p in ring) for i in (0, 1)], [max(p[i] for p in ring) for i in (0, 1)]
        n, m = min(10, ceil((hi[0]-lo[0])/.4)), min(12, max(2, ceil((hi[1]-lo[1])/.45)))
        got = [field(lo[0]+(hi[0]-lo[0])*(i+.5)/n, lo[1]+(hi[1]-lo[1])*(j+.5)/m) for i in range(n) for j in range(m)]
        c, a = [sum(v)/len(got) for v in zip(*got)], w.area(ring)
        f = 1+grit*rng.gauss(0, 1)
        name, rgb = pick([max(0., v*f+(w.clip(o/max(a, .01), -.03, .03) if far else 0)) for v, o in zip(c, owe)])
        owe[:] = [o+a*(v-u) for o, v, u in zip(owe, c, rgb)]
        part.face(name, *(path.xyz(s, d-lean*z, z) for s, z in ring))
        out.append((ring, a, rgb, name))
    for left, right in zip(rows, rows[1:]):
        i = j = 0
        while i < len(left)-1 or j < len(right)-1:
            u, v = min(i+1, len(left)-1), min(j+1, len(right)-1)
            ring = [p for p in dict.fromkeys((left[i], right[j], right[v], left[u]))]
            if len(ring) > 2 and w.area(ring) > 1e-5:
                paint(ring)
            i, j = u, v
    return out


def streaked(parts, name, path, z0, z1, tones, field, cells, d=0., **more):
    """The same streaked face for the three levels, each just in front of the last."""
    return [upright(part, path, z0, z1, tones, field, cell, d=d+lift, grit=grit, **more)
            for part, cell, lift, grit in zip((parts.far(name), parts.mid(name), parts.near(name)), cells, (0., .006, .016), (0., 0., .02))]


CEMENT = ("Cane 1", "Terrace", "Sea wall 04", "Cane 0", "Deck concrete 06", "Sea wall 05", "Deck concrete 07", "Sea wall 06", "Deck concrete 08", "Sea wall 07",
          "Deck concrete 09", "Seawall brown", "Sea wall 08", "Stone dark", "Sea wall 09", "Sea wall 10", "Sea wall 11")


def cement(k, top, origin=0., wet=()):
    """Grey cement of the sea wall under the paseo as (ramp, field): dark below the coping, pale brown grey at the foot, soft upright streaks.

    The colour hangs only on the height and on s-origin, so walls that name one seam as `origin` meet there in one tone. `wet` are the stations
    of drains, with a dark run below each."""
    wide, thin, slow, damp = w.mottle(7, .9, 12., 2), w.mottle(11, .24, 9., 1), w.mottle(13, 7., 5., 2), w.mottle(17, 1.6, .8, 2)
    tone, long, tide = blend(k, *CEMENT), w.mottle(19, .6, 30., 1), w.mottle(23, 3.1, 1., 2)

    def f(s, z):
        x, under = s-origin, level(top, s)-z
        t = .42+.06*wide(x, z)+.08*thin(x, z)+.05*slow(x, z)+.11*w.clip(1-under/(4.5+2.*tide(x, 0)))-.2*w.clip(1-z/(2.4+tide(x, 9)))*(1+.35*damp(x, z))
        t += .1*w.clip(1-z/.35)
        for a in wet:
            if abs(s-a) < .5:
                t += .13*w.clip(1.3-abs(s-a)/.3)*w.clip(1.2-under/(4.6+1.5*long(x, 0)))
        return tone(t)
    return pool(k, *CEMENT), f


def seaface(k, seed, top, salt=1.):
    """Dark weathered cement of the bastion as (ramp, field), in the tones of `cement` so that both run into each other: blacker below the
    coping, paler where salt dries at the foot."""
    streak, slow, broad, tone = w.mottle(seed, .3, 9., 2), w.mottle(seed+3, 5., 6., 1), w.mottle(seed+5, 1.4, 10., 2), blend(k, *CEMENT)

    def f(s, z):
        under = level(top, s)-z
        return tone(.66+.08*streak(s, z)+.08*broad(s, z)+.05*slow(s, z)+.12*w.clip(1-under/3.)-.21*w.clip(1-z/salt/3.)*(1+.4*streak(s, 0)))
    return pool(k, *CEMENT), f


def seawall(k, parts, name, path, top, lean=0., d=0., origin=0., s0=0., s1=None, wet=(), finish=None, cells=((13., 9.), (1.7, 3.2), (.2, 2.4)), seed=41):
    """Face of the sea wall under the paseo on the three levels, one look for every scene that the wall runs through. Returns its three Sheets.

    Draw no other face there, or give it `d` of 12 mm or more in front of it. The joints, ledge, drains and coping stay with the caller, at 28 mm or
    more in front of `d`.

    path    kit path along the foot of the wall, with the sea on the right of travel. Heights start at 0.
    top     height at which the face ends below the coping, a number or a function of s.
    lean    metres that the face steps back for each metre of height, `seawall.batter` in the plan.
    origin  station of the seam `seams.deckNorth` on this path: 0 if the path starts there, path.length if it ends there.
    s0, s1  part of the path to draw.
    wet     stations of the drains.
    finish  (ramp, field) in place of cement(k, top, origin, wet), for a wall that changes its look on the way.
    cells   width and height of one face for the far, the middle and the near level. Leave them as they are within 15 m of the seam."""
    s1, rng = path.length if s1 is None else s1, random.Random(seed)
    tones, field = finish or cement(k, top, origin, wet)
    sheets = streaked(parts, name, path, 0., top, tones, field, cells, d=d, s0=s0, s1=s1, lean=lean, seed=seed)
    pick, runs = w.painter(tones), parts.near(name+" runs")
    for i in range(round((s1-s0)*1.5)):
        s = rng.uniform(s0+.1, s1-.1)
        high = level(top, s)-.02
        a = high-(high-.9)*rng.random()**2.2 if i % 4 else rng.uniform(.8, .5*high+.8)
        b, half, shade = max(.03, a-rng.uniform(.7, 3.4)), rng.uniform(.012, .04), rng.choice((.72, .8, .86, 1.16, 1.3))
        m, at = a-(a-b)*rng.uniform(.1, .4), lambda s, z: path.xyz(s, d+.021-lean*z, z)
        runs.face(pick([shade*v for v in field(s, (a+b)/2)])[0], at(s+rng.uniform(-.02, .02), b), at(s+half, m), at(s, a), at(s-half, m))
    return sheets


def scars(parts, name, path, spots, seed, lean, largest=5, wide=.15):
    """Ragged black holes where the render fell off, with pale scabs beside them, in upright slivers as on a wall that water runs down.
    `spots` are (station, height, half width, half height). Neighbours melt into one hole. `wide` is the breadth of a sliver. The middle level
    shows the black of the largest."""
    side = [random.Random(seed*50+i).choice((-1, 1)) for i in range(len(spots))]
    rough, coarse, flecks = w.mottle(seed, .22, 1.6, 2), w.mottle(seed+1, .6, 1.2, 2), w.mottle(seed+2, .17, 1.3, 2)

    def close(s, z, broad, tall, shift, only):
        """1 in the middle of a spot, 0 at its rim, which lies `broad` and `tall` times its half sizes away."""
        return max(1-((s-a-shift*k*half)/half/broad)**2-((z-b)/high/tall)**2 for (a, b, half, high), k in zip(spots, side) if (a, b, half, high) in only)
    big = sorted(spots, key=lambda q: -q[2]*q[3])[:largest]
    hole = lambda only: lambda s, z: (lambda c: min(5*c, .85*c-.42+.85*rough(s, z)+.4*coarse(s, z)))(close(s, z, 1.7, 1.35, 0., only))
    scab = lambda s, z: (lambda c: min(5*c, .5*c-.5+1.1*flecks(s, z)+.7*coarse(s+5, z)))(close(s, z, 2.6, 1.35, .7, spots))
    for part, mats, inside, broad, lift in ((parts.mid(name), ("Sea wall 13",), hole(big), .45, .011), (parts.near(name), ("Sea wall 02", "Sea wall 03", "Cane 1", "Sea wall 04"), scab, wide, .0255),
                                            (parts.near(name), ("Sea wall 13",), hole(spots), wide, .03)):
        ends = sorted((max(.05, s-3.3*half), min(path.length-.05, s+3.3*half)) for s, _, half, _ in spots)
        low, high = min(z-1.4*v for _, z, _, v in spots), max(z+1.4*v for _, z, _, v in spots)
        while ends:
            a, b = ends.pop(0)
            while ends and ends[0][0] < b:
                b = max(b, ends.pop(0)[1])
            torn(part, mats, path, inside, a, b, max(.04, low), high, broad, random.Random(seed), lift, lean)


def torn(part, mats, path, inside, s0, s1, z0, z1, wide, rng, d, lean=0.):
    """Upright slivers about `wide` metres broad that fill the places where inside(s, z) is above 0. Their ends step up and down like torn render."""
    n = max(2, round((s1-s0)/wide))
    x = [s0+(s1-s0)*(i+(rng.uniform(-.3, .3) if 0 < i < n else 0))/n for i in range(n+1)]
    rows = [z0+.1*i for i in range(ceil((z1-z0)/.1)+1)]

    def spans(s):
        """Heights between which the station s lies inside."""
        v, out = [inside(s, z) for z in rows], []
        for i, (a, b) in enumerate(zip([-1.]+v, v+[-1.])):
            if (a > 0) != (b > 0):
                z = rows[i]-.1*b/(b-a) if 0 < i < len(rows) else rows[min(i, len(rows)-1)]
                out.append(z)
        return list(zip(out[::2], out[1::2]))
    at, sides = lambda s, z: path.xyz(s, d-lean*z, z), [spans(s) for s in x]
    for a, b, left, right in zip(x, x[1:], sides, sides[1:]):
        got, mat = spans((a+b)/2), rng.choice(mats)
        for i, (lo, hi) in enumerate(got):
            tall, ring = hi-lo, []
            if tall < .12:
                continue
            if rng.random() < .6:  # a sliver that broke higher or lower than its neighbours
                lo, hi = lo+tall*rng.uniform(-.1, .22), hi-tall*rng.uniform(-.1, .22)
            under, over = (got[i-1][1]+lo)/2 if i else z0, (hi+got[i+1][0])/2 if i < len(got)-1 else z1
            for side in (left, right):
                foot, head = [min((q[k] for q in side), key=lambda z: abs(z-e), default=99.) for k, e in ((0, lo), (1, hi))]
                foot = foot if abs(foot-lo) < .15*tall+.04 else lo+tall*rng.uniform(-.04, .16)
                head = head if abs(head-hi) < .15*tall+.04 else hi-tall*rng.uniform(-.04, .16)
                ring.append((max(under, foot), min(over, head)))
            (p, q), (u, v) = ring
            part.face(mat, at(a, p), at(b, u), at(b, max(v, u+.02)), at(a, max(q, p+.02)))


def blot(part, mat, path, s, z, half, high, rng, d, lean=0., n=5):
    """Ragged upright patch round (s, z): slices with uneven heads that hang down in points."""
    k = [s-half+2*half*(i+(rng.uniform(-.25, .25) if 0 < i < n else 0))/n for i in range(n+1)]
    tops = [z+high*(1-abs(2*i/n-1)**3)*rng.uniform(.25, 1.05) for i in range(n+1)]
    feet = [max(.03, z-high*(1-abs(2*i/n-1)**3)*rng.uniform(.15, 1.25)) for i in range(n+1)]
    at = lambda s, z: path.xyz(s, d-lean*z, z)
    for i in range(n):
        f = dict.fromkeys((at(k[i], feet[i]), at(k[i+1], feet[i+1]), at(k[i+1], tops[i+1]), at(k[i], tops[i])))
        if len(f) > 2:
            part.face(mat, *f)


def drip(part, mat, path, s, top, wide, long, d, lean=0., low=0., tip=.22, slope=0.):
    """Thin run of water from the height `top` down, broad at its head. `tip` is the share of the width left at its foot, `slope` the rise of
    the edge above it."""
    foot = max(low, top-long)
    p = lambda s, z: path.xyz(s, d-lean*z, z)
    part.face(mat, p(s-wide*tip/2, foot), p(s+wide*tip/2, foot+.01), p(s+wide*.5, top+slope*wide/2), p(s-wide*.5, top-slope*wide/2))


def drips(part, mats, path, top, count, rng, d, s0, s1, long=(.15, .8), wide=(.015, .06), lean=0., low=0., free=lambda s: True, tip=.22):
    """Many thin runs below a coping, side by side and never on top of each other."""
    step = (s1-s0)/count
    for i in range(count):
        s = s0+step*(i+rng.uniform(.15, .85))
        if free(s):
            slope = (level(top, min(s1, s+.05))-level(top, max(s0, s-.05)))/.1
            drip(part, rng.choice(mats), path, s, level(top, s), min(step*.3, rng.uniform(*wide)), rng.uniform(*long)*rng.uniform(.4, 1), d, lean, low, tip, slope)


def hem(part, tones, path, z0, high, d, s0, s1, seed, cell=(.13, .2), lean=0.):
    """Soft dirt at the foot of a wall in bands with wavy edges that fade upwards. `tones` run from pale to dark."""
    rng = random.Random(seed)
    wave = w.mottle(seed, .9, 1., 2)
    k = cuts(path, s0, s1)
    x = [k[0]]
    for a, b in zip(k, k[1:]):
        n = max(1, round((b-a)/cell[0]))
        x += [a+(b-a)*(i+1)/n for i in range(n)]
    n = max(1, round(high/cell[1]))
    tall = [[level(z0, s)+(high*(i+rng.uniform(-.35, .35))/n*max(.25, 1+.7*wave(s, i)) if i else 0) for i in range(n+1)] for s in x]
    for a, b, p, q in zip(x, x[1:], tall, tall[1:]):
        for i in range(n):
            mat = tones[min(len(tones)-1, int((1-(i+.5)/n)*len(tones)))]
            part.face(mat, *(path.xyz(s, d-lean*z, z) for s, z in ((a, p[i]), (b, q[i]), (b, q[i+1]), (a, p[i+1]))))


def plain(parts, name, path, z0, z1, finish, cells, **more):
    """Even wall face for the far and the middle level. Close up it stays, and only joints, stones and stains join it."""
    w.skin(parts.far(name), path, z0, z1, *finish, cell=cells[0], adapt=0, grit=0, **more)
    w.skin(parts.mid(name), path, z0, z1, *finish, cell=cells[1], adapt=0, grit=0, lift=.005, grain=.45, **more)


def chips(part, mats, path, s0, s1, z, d, lift, rng, every=.8, wide=(.04, .12), deep=(.012, .035)):
    """Nicks in the worn front edge of a coping or a ledge: one small face below the edge at height z and one on its top."""
    s = s0+every*rng.random()
    while s < s1-.3:
        u, a, b, m = rng.uniform(*wide), rng.uniform(*deep), rng.uniform(*deep), rng.choice(mats)
        h = level(z, s)
        part.face(m, path.xyz(s, d, h+lift), path.xyz(s+u*.45, d, h-a), path.xyz(s+u, d, h+lift))
        part.face(m, path.xyz(s, d, h+lift), path.xyz(s+u, d, h+lift), path.xyz(s+u*.5, d-b-.02, h+lift))
        s += u+every*rng.uniform(.4, 1.6)


def skirt(part, tones, path, z, d, s0, s1, seed, wide=(.05, .13), step=.35):
    """Broken line of dirt on the floor along the foot of a wall, from offset `d` outwards."""
    rng, k = random.Random(seed), cuts(path, s0, s1)
    for a, b in zip(k, k[1:]):
        n = max(1, round((b-a)/step))
        out = [rng.uniform(*wide) for _ in range(n+1)]
        for i in range(n):
            if rng.random() < .88:
                u, v = a+(b-a)*i/n, a+(b-a)*(i+1)/n
                part.face(rng.choice(tones), path.xyz(u, d+out[i], z), path.xyz(v, d+out[i+1], z), path.xyz(v, d-.02, z), path.xyz(u, d-.02, z))


def contact(part, tones, path, s, d, half, z):
    """Dirt on the floor under a standing thing that is `half` = (along, across) wide: one sheet per tone, the darkest last, on top and smallest."""
    for i, mat in enumerate(tones):
        a, b = (h+.045*(len(tones)-i) for h in half)
        part.face(mat, *(path.xyz(s+a*u, d+b*v, z+.004*i) for u, v in ((-1, .8), (-.7, 1), (.8, 1), (1, .6), (1, -.9), (-.9, -1))))


# Neutral greys that lie close together, from pale to dark, for concrete whose cells must not show their edges.
GREYS = ("Grey stain", "Deck concrete 03", "Seawall light", "Whitewash 09", "Deck concrete 04", "Whitewash 10", "Deck concrete 05", "Whitewash 11", "Deck concrete 06",
         "Seawall", "Deck concrete 07", "Whitewash 12", "Deck concrete 08", "Deck concrete 09")


def stain(part, mat, q, r, z, rng, n=6, long=1.6):
    """Ragged spot of about radius `r` on a floor, up to `long` times as long as it is wide, turned any way."""
    a, k = rng.uniform(0, tau), rng.uniform(1, long)**.5
    ring = [(r*k*g*cos(b), r/k*g*sin(b)) for b, g in ((tau*(i+rng.uniform(-.3, .3))/n, rng.uniform(.62, 1.2)) for i in range(n))]
    part.face(mat, *((q[0]+x*cos(a)-y*sin(a), q[1]+x*sin(a)+y*cos(a), z) for x, y in ring))
