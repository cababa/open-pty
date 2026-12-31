"""Sea walls of the old bastion, low plaza wall with its sentry box, layered shore rock and the plants on it."""
# SPDX-License-Identifier: CC0-1.0
from functools import lru_cache
from math import acos, atan2, ceil, cos, degrees, dist, floor, hypot, pi, radians, sin, sqrt, tan, tau
from types import SimpleNamespace
import random

from bovedas_trees import leaf_cloud
import bovedas_skin as skin

# Our own estimates in metres. Levels and outlines come from the plan.
SIZE = dict(
    lip=.12, over=.06, broad=.82, fall=.22,               # coping of the parapet, thickness of the low wall, slope of its top
    ledge=1.2, flat=1., ramp=.95, arm=1.65,               # plaza side ledge, step beside the sentry box, notch on the sea side
    footing=.5, step=.3, drain=5.72,
    radius=.52, foot=1.3, shaft=2.3, cap=1.15,            # sentry box
    pitch=2.6, strike=-28., tree=(-9.7, -16.2),           # distance between the ledges of the shore, their direction from east
    bayside=((-66.4, 128.7), (-40.9, 84.1)),              # foot of the low wall by the embassy
    relief=((-77.6, 229.9), ((4.8, 1.5, 0., 0.), (1.7, .6, 0., 0.), (0., 0., 0., 0.))),  # terrain nodes, 50 m apart, from the north west
    land=((49.3, 137.8), (53.6, 179.3), (55.9, 192.6), (55.6, 212.9), (56.4, 220.2), (38.5, 221.), (-5.5, 220.4)),  # north of the mapped rock, from the city map: water's edge, then the foot of a building
    blocks=130, stones=400, pools=16,
    rubble=(("low", 34., 70., 54), ("wall", 26., 46., 50), ("wall", 60., 95., 40), ("leg", 3., 46., 80), ("leg", 60., 74., 26), ("leg", 98., 108., 20)),
    bank=(1.05, 5.4, 23.), stack=1.3)                               # soil north of the sentry box: height at the wall, width, length; red ledge
# Black holes in the render as (s, z, half width, half height): a crowd at the west corner, then few and far between.
# s counts from the stair foot, southwards and northwards.
SOUTH = ((27.1, 4.3, .25, 1.1), (29.4, 3.5, .8, 1.5), (31.4, 2.3, .3, .8), (32.2, 4.6, .4, .8), (35.6, 2., 1.1, .8), (37.3, 3.4, .2, .8), (43.6, 1.4, 1.5, .55), (45.9, 2.7, .25, .7),
         (52.6, 4.3, .35, 1.), (59.4, 1.7, .7, .7), (60.6, 3.1, .15, .5), (74.3, 2.4, .5, .5))
NORTH = ((4.9, .85, 1.3, .65), (7.3, 1.75, .18, .25), (8.2, .7, .35, .4), (15.4, 1.4, .3, .4), (28.5, .9, .3, .5), (45., .9, .4, .3), (47.1, .6, .12, .3))
# Tones of the shore from pale to dark: rust brown, brown, grey, weed and sand.
STONE = (("Bark 7", "Bark 6", "Bark 5", "Bark 4", "Bark 3", "Bark 2", "Bark 1", "Bark 0", "Shore rock 12"),
         ("Pale bark 5", "Pale bark 4", "Pale bark 3", "Pale bark 2", "Pale bark 1", "Pale bark 0", "Rock wet", "Shore rock 13"),
         ("Cane 1", "Sea wall 04", "Cane 0", "Sea wall 05", "Sea wall 06", "Sea wall 07", "Sea wall 08", "Sea wall 09", "Sea wall 10", "Sea wall 11", "Sea wall 12"),
         ("Plaster 12", "Plaster 13", "Plaster 14", "Sand joint 05", "Plaster 15", "Plaster 16"),
         ("Paving light", "Cane 5", "Sea wall 01", "Deck concrete 01", "Paving", "Cane 4", "Deck concrete 02", "Cane 3", "Deck concrete 03", "Cane 2", "Sea wall 03", "Cane 1", "Terrace", "Cane 0", "Pale bark 3", "Pale bark 2", "Pale bark 1"))
PEELED = 17.6, 23.4                                       # the one stretch of the low wall that keeps white paint
RUNS = "Whitewash 04", "Whitewash 05", "Whitewash 06", "Old marble 05"


def clip(x, low=0., high=1.):
    return min(high, max(low, x))


def through(*points):
    """Level that runs straight between (s, z) points."""
    def f(s):
        for (a, u), (b, v) in zip(points, points[1:]):
            if s <= b:
                return u+(v-u)*max(0., s-a)/(b-a)
        return points[-1][1]
    return f


def surface(path, at, back=False):
    """Kit path for a face that slopes, lies flat or looks inland. at(s, d, v) is a point d in front of the face and v up it."""
    n, k = path.length, getattr(path, "k", ())
    return SimpleNamespace(length=n, step=path.step, k=[n-q for q in reversed(k)] if back else k,
                           xyz=lambda s, d, v: at(n-s if back else s, d, v))


def lid(path, out, wide, rise):
    """Top of a wall as a surface: v runs inland from the offset out(s), over `wide` metres. rise(s, t) is the height."""
    return surface(path, lambda s, d, v: (*path.xy(s, out(s)-v), rise(s, v/wide)+d))


def inland(path, out):
    """Upright face that looks away from the sea at the offset out(s)."""
    return surface(path, lambda s, d, z: (*path.xy(s, out(s)-d), z), True)


def strip(part, mat, path, stations, *profile):
    """Moulding between (offset, height) pairs, each a function of s. Travel times profile points out of the wall."""
    for a, b in zip(stations, stations[1:]):
        for (o0, z0), (o1, z1) in zip(profile, profile[1:]):
            part.face(mat, path.xyz(a, o0(a), z0(a)), path.xyz(b, o0(b), z0(b)), path.xyz(b, o1(b), z1(b)), path.xyz(a, o1(a), z1(a)))


def moved(base, by):
    """The same field `by` metres farther along the wall."""
    return lambda s, z: base(s-by, z)


def closer(w, p, name, path, z0, z1, ramp, field, cells, **more):
    """`skins` for the middle and near levels only, where a plain turned shape stands in from afar."""
    sheet = w.skin(p.near(name), path, z0, z1, ramp, field, cell=cells[1], lift=.01, relief=.004, **more)
    w.skin(p.mid(name), path, z0, z1, ramp, field, cell=cells[0], lift=.005, calm=.45, grit=0., grain=.45, match=sheet, **more)


def build(e):
    k, w, m, z, sea = e.kit, e.kit.weather, e.map, e.level, e.plan["seawall"]
    outer, west = [[tuple(q) for q in r] for r in (m["wall"]["outer"], m["rock"]["west"])]
    high = k.Chain(outer+[tuple(e.plan["seams"]["deckNorth"][1])])
    low = k.Chain(west+[outer[1]])  # The last stretch only squares the end with the stair wall.
    bastion(k, w, high, sea, z)
    plaza_side(k, w, low, sea, z, e.plan["stair"]["notch"])
    sentry(k, w, low)
    top, inside, leg = shore(k, w, m, high, low)
    planting(k, high, low, leg, top, inside)


def bastion(k, w, path, sea, z):
    """High leaning wall from the end of the stair wall round the bastion and along the paseo to the seam."""
    p, S, lean = k.Parts(4, "Bastion wall"), SIZE, sea["batter"]
    a, b, crown, east = path.k[1], path.length, sea["copingSouth"], path.k[-2]
    under = crown-S["lip"]
    face, back = -lean*under, -lean*under-sea["thickness"]
    # The render of the stair wall turns into the cement that the paseo has beyond the seam.
    drains, rng = [], random.Random(41)
    while (s := drains[-1]+8.2+rng.uniform(-.4, .4) if drains else a+1.4) < b-1:
        drains.append(s)
    (tones, ours), (_, paseo) = skin.seaface(k, 17, under), skin.cement(k, under, b, drains)
    render = lambda s, h: w.mix(ours(s, h), paseo(s, h), w.clip((s-a-16)/30))
    for s0, s1, cells in ((a, 66., ((5., 8.), (.9, 2.6), (.23, 2.))), (66., b, ((13., 9.), (1.7, 3.2), (.2, 2.4)))):
        skin.seawall(k, p, "sea face", path, under, lean, origin=b, s0=s0, s1=s1, finish=(tones, render), cells=cells, seed=round(s1))
    skin.scars(p, "holes", path, SOUTH, 47, lean, wide=.1)
    rng = random.Random(45)
    at, run = lambda v: lambda s: v, k.cuts(path, a, b)
    o = S["over"]
    strip(p.far("coping"), "White", path, run, (at(face), at(under)), (at(face+o), at(under)), (at(face+o), at(crown)))
    strip(p.far("coping"), "White", path, run, (at(back-o), at(crown)), (at(back-o), at(under)), (at(back), at(under)))
    wide = 2*o+sea["thickness"]
    top, inner, L = lid(path, at(face+o), wide, lambda s, t: crown), inland(path, at(back)), path.length
    skin.plain(p, "coping top", top, 0., wide, skin.even(.06, .015, 61), (12., 5.), s0=a, s1=b, seed=6)
    skin.plain(p, "inner face", inner, z.deck-.05, under, skin.even(.05, .015, 71), (12., 5.), s0=L-b, s1=L-a, seed=7)
    stains = p.near("stains on white paint")
    skin.drips(stains, RUNS, top, wide, 60, rng, .011, a+.2, b-.2, (.1, .5), (.03, .12), tip=.5)
    skin.drips(stains, RUNS, inner, under, 70, rng, .011, L-b+.2, L-a-.2, (.1, .5), (.02, .07))
    skin.hem(stains, RUNS[1:3], inner, z.deck+.03, .15, .012, L-b, L-a, 73, (.7, .15))
    skin.chips(stains, RUNS[2:], path, a+.3, b-.3, crown, face+o+.004, .004, rng, 2.4)
    # Pale concrete footing, cracked and damp.
    big = w.mottle(81, 1.6, .5, 2)
    plinth = w.SEA, w.coats((w.SEA, lambda s, h: .3+.1*big(s, h)+.22*w.clip(1-h/.3)), (w.cover(w.lost(83, amount=.5, across=1.4, up=.4), .2, .8), w.SEA, .62))
    foot = at(S["step"])
    w.skins(p, "footing", path, 0., S["footing"], *plinth, cells=(14., 5., 1.8), s0=a, s1=east, d=S["step"], seed=8)
    strip(p.far("footing"), "Seawall light", path, [s for s in run if s < east+.01], (foot, at(S["footing"])), (at(-.06), at(S["footing"])))
    p.far("footing").face("Seawall", path.xyz(east, -.04, 0.), path.xyz(east, S["step"], 0.), path.xyz(east, S["step"], S["footing"]), path.xyz(east, -.04, S["footing"]))
    # Along the paseo a thin ledge and the joints of the pours, in line with the next wall.
    on = lambda out, h: ((lambda s: -lean*h+out), at(h))
    strip(p.mid("ledge"), "Seawall light", path, [east, b], on(0., under-.62), on(.09, under-.62), on(.09, under-.52), on(0., under-.52))
    for h in (2.6, 4.7):
        strip(p.near("pour joints"), "Seawall dark", path, [east, b], on(.034, h-.01), on(.034, h+.01))
    # Dark straps behind the joints with both neighbours, whose ends are square and leave a slit.
    for s in (a, b):
        strip(p.far("joints"), "Seawall brown", path, [s-.05, s+.05], (lambda s: -.012, at(0.)), (at(face-.012), at(under)))
        strip(p.far("joints"), "White", path, [s-.05, s+.05], (at(face+o-.012), at(under)), (at(face+o-.012), at(crown-.012)))
    for s in drains:
        d = -lean*S["drain"]
        k.slab(p.mid("scuppers"), "Seawall brown", path, s-.32, s+.32, S["drain"]-.13, S["drain"], d-.03, d+.3, back=False)
        k.quad(p.near("scupper holes"), "Riser", path, s-.22, s+.22, S["drain"]+.004, S["drain"]+.13, d+.034)
    p.finish()


def plaza_side(k, w, path, sea, z, notch):
    """Low wall between the plaza and the rocks: high with a ledge from the notch to the sentry box, then one step lower."""
    p, S, lean, wall = k.Parts(4, "Plaza wall"), SIZE, sea["batter"], sea["lowWall"]
    tip, end, tall, short = path.k[3], path.k[-2], wall["byStair"], wall["north"]
    r1 = tip-S["flat"]
    r0 = r1-S["ramp"]
    ends = notch["lowArm"], S["arm"]
    crest = through((0, short), (r0, short), (r1, tall), (end-ends[0], tall), (end, notch["plazaEdge"]))
    brow = through((0, short-.05), (r0, short-.05), (r1, tall-S["fall"]), (end-ends[1], tall-S["fall"]), (end, notch["seaEdge"]))
    bends = r0, r1, end-ends[1], end-ends[0]
    edge = lambda s: -lean*brow(s)
    rear = lambda s: edge(s)-S["broad"]
    (sooty, render), peel, crust = skin.seaface(k, 48, brow, .5), w.mottle(93, .2, 1.1, 2), w.mottle(94, 1.1, .9, 2)
    u, v = end-PEELED[1], end-PEELED[0]
    white = lambda s, h: 1.5-abs(s-(u+v)/2)/2.1+.8*peel(s, h)+.9*crust(s, h)-.3*h      # paint left on the peeled stretch
    torn = lambda s, h: w.mix(render(s, h), w.WHITE(.2), w.clip(2*white(s, h)))
    for i, (s0, s1, tones, field, cells) in enumerate(((0, tip, sooty, render, ((8., 4.), (1.6, 2.), (.4, 1.1))), (tip, u, sooty, render, ((6., 4.), (.8, 1.6), (.22, 1.2))),
                                                       (u, v, (sooty, w.WHITE), torn, ((3., 4.), (.4, .6))), (v, end, sooty, render, ((6., 4.), (.8, 1.6), (.18, 1.1))))):
        skin.streaked(p, "sea face", path, 0., brow, tones, field, cells, s0=s0, s1=s1, at=bends, lean=lean, seed=15+i)
    skin.upright(p.near("sea face"), path, 0., brow, sooty, render, (.2, 1.2), .016, lean, u, v, bends, 19, .02)
    skin.torn(p.near("peeling paint"), ("White", "Whitewash 01", "Whitewash 02", "Whitewash 02", "Whitewash 03"), path, lambda s, h: min(white(s, h), 9*(brow(s)-.02-h)),
              u, v, .05, brow(u), .09, random.Random(50), .0255, lean)
    skin.scars(p, "holes", path, [(end-s, h, a, b) for s, h, a, b in NORTH], 48, lean, 2, .09)
    skin.drips(p.near("black water"), ("Sea wall 11", "Sea wall 12", "Sea wall 04"), path, brow, 70, random.Random(49), .0205, .2, end-.2, (.4, 1.6), (.04, .14), lean)
    run = k.cuts(path, 0, end, bends)
    # The paint of the top turns over the edge.
    proud = lambda out, down: ((lambda s: edge(s)+out), (lambda s: brow(s)-down))
    strip(p.far("coping edge"), "White", path, run, proud(.03, .05), proud(.03, 0.))
    rng = random.Random(23)
    wide = S["broad"]+.03
    top = lid(path, lambda s: edge(s)+.03, wide, lambda s, t: brow(s)+(crest(s)-brow(s))*t)
    skin.plain(p, "top", top, 0., wide, skin.even(.07, .015, 62), (7., 3.), s1=end, at=bends, seed=16)
    # Plaza side: white face, ledge at sitting height for tall people, white riser below it.
    turn, L = [path.length-q for q in reversed(bends)], path.length
    low, deep, level = z.brick-.05, S["ledge"], wall["ledge"]
    head, riser = lambda s: crest(L-s), lambda s: rear(s)-deep
    inner, front = inland(path, rear), inland(path, riser)
    skin.plain(p, "inner face", inner, low, head, skin.even(.08, .02, 72), (8., 3.), s0=L-r1, s1=L, at=turn, seed=17)
    skin.plain(p, "inner face", inner, level-.02, head, skin.even(.08, .02, 73), (8., 3.), s0=L-end, s1=L-r1, at=turn, seed=18)
    skin.plain(p, "ledge", lid(path, rear, deep, lambda s, t: level), 0., deep, skin.flat(k, "Old marble 06"), (8., 3.), s0=r1, s1=end, seed=19)
    skin.plain(p, "ledge face", front, low, level, skin.even(.1, .02, 75), (8., 3.), s0=L-end, s1=L-r1, seed=20)
    # Water stains on the top, below the coping and below the ledge, soft dirt where a wall stands, worn edges.
    stains, dirt = p.near("stains"), ("Whitewash 05", "Whitewash 06", "Whitewash 07", "Whitewash 09")
    skin.drips(stains, RUNS, top, wide, 54, rng, .011, .2, end-.2, (.15, .8), (.04, .16), tip=.5)
    skin.drips(stains, RUNS+("Whitewash 08",), inner, head, 56, rng, .011, L-end+.1, L-r1, (.15, .9), (.02, .08))
    skin.drips(stains, RUNS, inner, head, 24, rng, .011, L-r1, L-.2, (.1, .5), (.02, .07))
    skin.drips(stains, RUNS+("Whitewash 08",), front, level, 56, rng, .011, L-end+.1, L-r1, (.1, .6), (.02, .09))
    skin.hem(stains, dirt[1:3], inner, level, .16, .013, L-end, L-r1, 76, (1.1, .08))
    skin.hem(stains, dirt[:3], front, z.brick, .3, .013, L-end, L-r1, 77, (.95, .1))
    skin.hem(stains, dirt[1:3], inner, z.brick, .24, .013, L-r1, L, 78, (1., .12))
    skin.skirt(stains, ("Deck concrete 06", "Deck concrete 07", "Moss 03"), inner, level+.011, .0, L-end, L-r1, 79, (.05, .22))
    skin.skirt(stains, ("Timber old", "Bark 5", "Sea wall 05"), front, z.brick+.026, 0., L-end, L-r1, 80)
    skin.chips(stains, dirt[1:], front, L-end+.1, L-r1-.2, level, .004, .009, rng, .7)
    skin.chips(stains, dirt[1:], inner, L-end+.9, L-.2, head, .004, .009, rng, 1.2)
    p.far("wall ends").face("White shade", *[path.xyz(r1, d, h) for d, h in ((riser(r1), low), (rear(r1), low), (rear(r1), level), (riser(r1), level))])
    p.far("wall ends").face("White shade", *[path.xyz(.01, d, h) for d, h in ((rear(0), 0.), (0., 0.), (edge(0), brow(0)), (rear(0), crest(0)))])
    s = end-.01
    p.far("wall ends").face("White shade", *[path.xyz(s, d, h) for d, h in ((0., 0.), (rear(s), 0.), (rear(s), crest(s)), (edge(s), brow(s)))])
    p.far("wall ends").face("White shade", *[path.xyz(s, d, h) for d, h in ((rear(s), low), (riser(s), low), (riser(s), level), (rear(s), level))])
    # Joints of the pours every three metres or so, and between them drains at the foot of the ledge with a black run below.
    s, near = r1+1.6, p.near("joints")
    while s < end-1.2:
        x = L-s
        k.quad(near, "Whitewash 07", inner, x-.006, x+.006, level, crest(s), .0175)
        k.quad(near, "Whitewash 07", front, x-.006, x+.006, low, level, .0175)
        lip = lid(path, rear, deep, lambda s, t: level)
        k.quad(near, "Whitewash 11", lip, s-.006, s+.006, 0., deep, .017)
        u = x+1.4
        if u < L-r1-.3:
            k.quad(p.near("drains"), "Timber black", front, u-.07, u+.07, level-.32, level-.2, .0175)
            skin.drip(stains, "Whitewash 09", front, u, level-.32, .2, .75, .0175, low=z.brick)
            k.quad(p.near("drains"), "Whitewash 07", front, u-.1, u+.1, level-.2, level-.17, .03)
        s += rng.uniform(2.9, 3.3)
    k.quad(near, "Whitewash 07", inner, L-end+.9, L-r1-.1, 2., 2.012, .0175)
    # Two white blocks serve as steps up to the ledge.
    for s0, h, d in ((end-14.9, .75, .62), (end-14.9, 1.1, .31)):
        k.slab(p.mid("steps to the ledge"), "White", path, s0, s0+1.1, low, h, riser(s0)-d, riser(s0)+.02, "Trim grey", bottom=False)
    p.finish()


def sentry(k, w, path):
    """Round sentry box with a pointed cap at the outer corner. It rides on the low wall and widens into a rubble buttress."""
    p, S = k.Parts(1, "Sentry box"), SIZE
    c, r, foot, top = path.k[3], S["radius"], S["foot"], S["foot"]+S["shaft"]
    q, n = path.xy(c, -.2), path.normal(c)
    drum = k.Arc(q, r, 0, 360, .28)
    (x0, y0), (x1, y1) = path.xy(c), path.xy(c+1)
    out, south = degrees(atan2(n[1], n[0])), degrees(atan2(y1-y0, x1-x0))
    on = lambda angle: (angle % 360)/360*drum.length
    slits = [[(s-.065, 2.62), (s-.065, 3.06), (s+.065, 3.06), (s+.065, 2.62)] for s in (on(out-28), on(out+62), on(out+180))]
    dark = on(south-30)
    # Old white paint gone grey, with dark water from the cap and a black wedge on the south side.
    wet, big = w.runs(31, top, 1.9, .14, .55), w.mottle(33, .6, 1.2, 2)
    wedge = lambda s, h: w.clip(3*min(.62*(1-(h-foot)/1.35)-abs(s-dark-.12*(h-foot)), .3)+.5)
    white = (w.WHITE, w.SEA), w.coats((w.WHITE, lambda s, h: .47+.08*big(s, h)+.1*w.clip(1-(h-foot)/.5)), (lambda s, h: .75*wet(s, h), w.SEA, .5), (lambda s, h: .8*wedge(s, h), w.SEA, .55))
    skin.drips(p.near("dark runs"), ("Sea wall 05", "Sea wall 06", "Sea wall 07"), drum, top-.05, 17, random.Random(9), .0205, 0, drum.length, (.5, 2.), (.03, .13))
    k.lathe(p.far("body"), "Whitewash 08", q, foot, [(r*.8, 0), (r*.8, S["shaft"])], 8, cap=False)
    closer(w, p, "drum", drum, foot, top, *white, cells=(.9, .45), openings=slits, seed=32)
    for hole in slits:
        a, b, lo, hi = hole[0][0], hole[2][0], hole[0][1], hole[1][1]
        at = lambda s, d, h: drum.xyz(s, d, h)
        for f in (((a, 0, lo), (a, -.09, lo), (a, -.09, hi), (a, 0, hi)), ((b, -.09, lo), (b, 0, lo), (b, 0, hi), (b, -.09, hi)), ((a, 0, lo), (b, 0, lo), (b, -.09, lo), (a, -.09, lo)),
                  ((a, -.09, hi), (b, -.09, hi), (b, 0, hi), (a, 0, hi))):
            p.near("slit reveals").face("White stain", *[at(*v) for v in f])
        p.mid("slits").face("Timber black", at(a, -.09, lo), at(b, -.09, lo), at(b, -.09, hi), at(a, -.09, hi))
    slope = hypot(r*1.12, S["cap"])
    cone = surface(drum, lambda s, d, v: (*drum.xy(s, r*1.12*(1-.93*v/slope)-r+d), top+.05+S["cap"]*v/slope))
    k.lathe(p.far("body"), "Whitewash 10", q, top, [(r*.78, -.02), (r*1.05, .03), (.03, S["cap"]*.96)], 8, cap=False)
    closer(w, p, "cap", cone, 0., slope, w.WHITE, w.coats((w.WHITE, lambda s, v: .66+.14*big(s*2, v*.7))), cells=(.9, .4), seed=34)
    k.lathe(p.mid("eaves"), "Whitewash 09", q, top-.06, [(r*.99, 0), (r*1.15, .05), (r*1.15, .11), (r*1.0, .125)], 12, cap=False)
    k.lathe(p.mid("collar"), "Whitewash 10", q, foot-.1, [(r*1.03, 0), (r*1.17, .05), (r*1.17, .13), (r*.99, .19)], 12, cap=False)
    k.lathe(p.mid("finial"), "Whitewash 10", q, top+S["cap"]+.02, [(.05, 0), (.1, .06), (.08, .14), (0, .2)], 6)
    # Below the collar the plaster gives way to rubble that spreads over the rock.
    flare = through((0., .58), (.4, .44), (.85, .16), (foot, .02))
    lean = lambda h: .3*w.clip(1-h/.9)
    body = surface(drum, lambda s, d, h: (*[a+b*lean(h) for a, b in zip(drum.xy(s, flare(h)+d), n)], h))
    big, broken = w.mottle(35, .5, .5, 2), w.mottle(36, .7, .35, 2)
    stone = (w.SEA, w.WHITE), w.coats((w.SEA, lambda s, h: .56+.12*big(s, h)), (w.cover(lambda s, h: h-.92+.2*broken(s, h), .2), w.WHITE, lambda s, h: .66+.16*big(s, h)))
    closer(w, p, "buttress", body, 0., foot, *stone, cells=(.9, .45), seed=37)
    k.lathe(p.far("body"), "Seawall", (q[0]+n[0]*.2, q[1]+n[1]*.2), 0., [(r+.45, 0), (r+.3, .5), (r, foot)], 8, cap=False)
    rng = random.Random(8)
    # Rough courses of grey-brown field stones.
    pick = lambda s, h: rng.choice(("Sea wall 05", "Sea wall 06", "Sea wall 06", "Sea wall 07", "Deck concrete 07", "Bark 4", "Pale bark 3", "Sea wall 08"))
    for h, tall in ((.02, .2), (.23, .19), (.43, .18), (.62, .17), (.8, .13)):
        s = rng.uniform(0, .2)
        while s < drum.length-.12:
            u, d = min(rng.uniform(.2, .34), drum.length-s), rng.uniform(.03, .08)
            f = [body.xyz(a, b, c) for a, b, c in ((s, d, h), (s+u-.02, d+rng.uniform(-.02, .02), h+rng.uniform(0, .02)), (s+u-.03, d-.01, h+tall*rng.uniform(.8, 1.)), (s+.01, d-.01, h+tall*rng.uniform(.8, 1.)))]
            lid0 = [body.xyz(s+u-.03, -.02, h+tall), body.xyz(s+.01, -.02, h+tall)]
            tone = pick(s, h)
            p.near("rubble").face(tone, *f)
            p.near("rubble").face(tone, f[3], f[2], *lid0)
            s += u
    # Two floodlights on a bracket, and the back of a small sign.
    arm, tip = path.xyz(c+.45, .32, 1.02), path.xyz(c+2.7, .72, 1.12)
    steel = p.near("floodlights")
    k.rod(steel, "Iron light", arm, tip, .025, 5)
    k.rod(steel, "Iron light", path.xyz(c+.6, .3, .62), k.mix(arm, tip, .5), .016, 4)
    for v, dz in (((-.3, .55), .3), ((.35, .5), -.24)):
        u = path.normal(c+2.7)
        a = tip[0], tip[1], tip[2]+dz
        b = a[0]+u[0]*.26+v[0]*.1, a[1]+u[1]*.26+v[1]*.1, a[2]-.1
        k.rod(steel, "Iron light", tip, a, .016, 4)
        k.rod(steel, "Iron light", a, b, .07, 7, .17)
        k.rod(steel, "Lantern", k.mix(a, b, .98), k.mix(a, b, 1.03), .15, 7)
    k.slab(p.near("sign"), "Timber old", path, c+.62, c+1.6, 1.42, 1.86, .02, .06)
    p.finish()


def rounded(a, b, c, r):
    """Five points of the arc of radius r that rounds the corner b of the line a-b-c."""
    u, v = [tuple((q-p)/dist(x, y) for p, q in zip(x, y)) for x, y in ((a, b), (b, c))]
    half = acos(u[0]*v[0]+u[1]*v[1])/2
    o = b[0]-r*tan(half)*u[0]-r*u[1], b[1]-r*tan(half)*u[1]+r*u[0]
    at = lambda f: (sin(2*half*(1-f))/sin(2*half), sin(2*half*f)/sin(2*half))
    return [(o[0]+r*(p*u[1]+q*v[1]), o[1]-r*(p*u[0]+q*v[0])) for p, q in map(at, (0, .25, .5, .75, 1))]


class Shore:
    """Plan and heights of the beds round the walls.

    u runs along the beds, v across them towards the north north east. Each bed rises gently towards its crest and breaks off there, so the
    broken edges form long parallel ledges. Bed j lies between the crests j-1 and j."""
    def __init__(self, k, w, m, wall, low, soil):
        S, self.w, self.soil = SIZE, w, soil
        line = [tuple(q) for q in m["eastWall"]["en"]]
        south, bend, self.end = line[7], line[6], line[5]
        self.c, self.s = cos(radians(S["strike"])), sin(radians(S["strike"]))
        self.way = tuple((b-a)/dist(bend, self.end) for a, b in zip(bend, self.end))
        self.bend, self.north = bend, k.Line(bend, self.end)
        self.feet = [*S["bayside"], *[low.xy(s, -.3) for s in low.k[:-1]], *[wall.xy(s, -.3) for s in wall.k[1:-1]], *rounded(south, bend, self.end, 8.), self.end]
        coast = [*[tuple(q) for q in m["rock"]["coast"]][:-1], *S["land"]]
        self.coast, self.ring = coast, coast+self.feet[::-1]
        self.grid = lru_cache(None)(self.measure)
        n = w.mottle
        self.wave, self.ragged, self.throw = n(61, 17., 8., 1), n(62, 3.6, 3., 2), n(63, 9., 1., 1)
        self.slow, self.patch, self.fine = n(51, 11., 4.5, 2), n(53, 13., 5., 2), n(64, 2.3, 1.7, 2)
        tree, box = S["tree"], low.k[3]
        # Mounds: centre, half length along the beds, half width, height.
        self.mounds = ((low.xy(box+4.2, 2.6), 3.4, 1.9, .6), (low.xy(low.k[-2]-4, 4.6), 6., 2.4, .45), ((tree[0]-3., tree[1]-2.), 9., 4., .35), (low.xy(box-6, 3.), 4., 1.8, .3))

    def turn(self, x, y):
        return self.c*x+self.s*y, self.c*y-self.s*x

    def back(self, u, v):
        return self.c*u-self.s*v, self.s*u+self.c*v

    def measure(self, i, j):
        q = i, j
        sea, walls = [min(self.w.away(q, a, b) for a, b in zip(line, line[1:])) for line in (self.coast, self.feet)]
        if self.w.inside(q, [self.ring]):
            return sea, walls
        return (-sea, walls) if sea < walls else (sea, -walls)

    def gaps(self, x, y):
        """Distance to the water and to the walls, read from a one metre grid. Negative in the water and behind the walls."""
        i, j = floor(x), floor(y)
        u, v = x-i, y-j
        return [(a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v for a, b, c, d in zip(self.grid(i, j), self.grid(i+1, j), self.grid(i, j+1), self.grid(i+1, j+1))]

    def along(self, x, y):
        """Metres past the bend of the paseo wall along its north leg, or 0 behind that leg and south of it."""
        a, b = x-self.bend[0], y-self.bend[1]
        return max(0., a*self.way[0]+b*self.way[1]) if a*self.way[1]-b*self.way[0] > -4 else 0.

    def fade(self, x, y):
        """1 on the shore, 0 where the bare land of the city map takes over: by the embassy, at a street and beside a building."""
        if not self.along(x, y):
            return clip((134.5-y)/9)
        (a, b, c), q = SIZE["land"][-3:], (x, y)
        return clip(min(self.w.away(q, a, b), self.w.away(q, c, self.end))/6)

    def land(self, x, y):
        """Terrain of the city map, which climbs towards the north west. Same triangles as `makeTerrain` in src/relief.js."""
        (x0, y0), rows = SIZE["relief"]
        u, v = clip((x-x0)/50, 0, 2.999), clip((y0-y)/50, 0, 1.999)
        i, j = int(u), int(v)
        a, b, (nw, ne), (sw, se) = u-i, v-j, rows[j][i:i+2], rows[j+1][i:i+2]
        return nw*(1-a-b)+ne*a+sw*b if a+b < 1 else se*(a+b-1)+ne*(1-b)+sw*(1-a)

    def beach(self, x, y):
        """1 on the beach below the paseo and north of it, 0 on the shelf of rock and where single ledges come out of the sand."""
        (sea, walls), q = self.gaps(x, y), self.turn(x, y)
        low, north = clip((x-34)/14)*clip((walls-7)/8)*clip((sea-1)/4), (self.along(x, y)+1.6*walls-42)/14
        return clip(3*max(.9*self.patch(*q)-.55+low, min(.95, north)+(.5+.7*(north > .95))*self.patch(q[0]+40, q[1])))

    def sandy(self, x, y):
        """0 on rock, 1 on sand: the beach and small damp pockets between the beds."""
        return max(self.beach(x, y), clip(3*(.9*self.patch(*self.turn(x, y))-.72-.5*clip(1-self.gaps(x, y)[1]/2.5))))

    def bare(self, x, y):
        """Height of the sand."""
        return self.land(x, y)+.05+.03*max(self.beach(x, y), clip(self.gaps(x, y)[0]/4))+.03*max(0., self.fine(x, y))

    def crest(self, j, u):
        """v of the broken edge of bed j."""
        v = SIZE["pitch"]*j
        return v+1.1*self.wave(u, v)+.35*self.ragged(u, v)

    def level(self, x, y, j=None, t=0.):
        """Height of the rock at a place t of the way up bed j. Under the sand and beyond the water's edge it is 0. Without a bed, its mean height."""
        sea, walls = self.gaps(x, y)
        u, v = self.turn(x, y)
        h = .2+.17*self.slow(u, v)+.12*clip(1-walls/11)
        for q, a, b, top in self.mounds:
            p, r = self.turn(x-q[0], y-q[1])
            h = max(h, .1+top*clip(1.6*(1-hypot(p/a, r/b))))
        break_ = .5*clip(.52+.62*self.throw(u, 7.7*j))*clip((sea+1.4)/4) if j is not None else 0.
        return max(0., h*clip((sea+1.4)/3.4)+break_*(t-.3))*(1-self.sandy(x, y))

    def top(self, x, y, j=None, t=0.):
        return max(self.level(x, y, j, t), self.bare(x, y))

    def on(self, x, y):
        """Whether the shore covers a point: from the foot of the walls to the water, and out to where it fades."""
        sea, walls = self.gaps(x, y)
        return sea > -1. and self.sown(x, y)

    def sown(self, x, y):
        """The same without the water's edge."""
        return self.gaps(x, y)[1] > -.4 and self.soil(x, y) < .3 and self.fade(x, y) > .05+.5*(self.fine(1.7*x, 1.7*y)+.8)/1.6


def shore(k, w, m, wall, low):
    """Layered rock, sand and stones from the foot of the walls to the water. Returns the height of its top, a test for its outline and the
    foot of the paseo north of the bend."""
    p, soil = k.Parts(4, "Shore"), bank(w, low)
    g = Shore(k, w, m, wall, low, soil)
    tones = [(w.painter(skin.pool(k, *names)), skin.blend(k, *names)) for names in STONE]
    n = w.mottle
    grain, cloud, weedy, seams = n(55, 5., .5, 2), n(56, 7., 3.5, 2), n(57, 3.5, 1.6, 2), n(59, 22., 1.3, 1)

    def rock(x, y, shade=1.):
        """Finish of the rock: rust brown on the west side, greyer on the east, weed near the water. Dry and paler high up, wet and dark below."""
        q, (sea, walls) = g.turn(x, y), g.gaps(x, y)
        t = .37+.1*grain(*q)+.07*cloud(x, y)+.34*clip(1-sea/6.)-.07*clip(1-walls/6)
        kind = 3 if weedy(x, y) > .3+abs(sea-3.)/7 else round(clip(1.1+(x-14)/32+1.1*seams(*q), 0, 2))
        return tones[kind][0]([shade*v for v in tones[kind][1](t)])[0]

    def sand(x, y, shade=1.):
        """Finish of the sand: nearly the tone of the city map far from the water, damp and brown at its edge and between the ledges."""
        t = .09+.06*cloud(x, y)+.04*grain(*g.turn(x, y))+.5*clip(1-g.gaps(x, y)[0]/5.)**1.3+.9*(1-g.beach(x, y))
        return tones[4][0]([shade*v for v in tones[4][1](clip(t)*g.fade(x, y)**.5)])[0]
    outline = w.plan([*(lambda c: [c.xy(s, .7) for s in c.k])(k.Chain(g.coast)), *g.feet[::-1]])
    beds(p.near("rock"), g, w, rock)
    strand(p.near("sand"), g, w, sand, outline)
    # Large plates take a share of the light of the small ones, because they stand for their dark edges too.
    coat = lambda share: lambda x, y: sand(x, y) if g.sandy(x, y) > .6 else rock(x, y, share)
    rough(p.mid("rock"), g, w, coat(.82), rock, outline)
    flat(p.far("rock"), g, w, coat(.75), outline)
    red_ledge(p, g, w)
    loose(p, g, wall, low, heights([p.near("rock"), p.near("sand")]), rock, sand)
    ground(p, w, low, soil)
    top = heights([p.near("rock"), p.near("sand"), p.near("ledge")])
    p.finish()
    return lambda x, y: max(top(x, y) or 0., soil(x, y)), lambda q: g.on(*q), g.north


def upright(part, mat, p, q, low):
    """Broken face between two points of an edge, down to the heights `low`. It looks to the right of the way from p to q."""
    part.face(mat, (*p[:2], low[0]), (*q[:2], low[1]), q, p)


def beds(part, g, w, rock):
    """Near level of the rock. Every bed is a stack of thin layers in long narrow rows, each set back behind the one below, up to its crest.
    There it breaks off in one or two dark faces. Rock that dips below the sand is left out."""
    rng, pitch, q = random.Random(3), SIZE["pitch"], [g.turn(*q) for q in g.ring]
    left, right = min(a for a, _ in q)-3, max(a for a, _ in q)+3
    hit = lambda *a: 2*w.spot(97*a[0]+a[1], a[2], 5)-1
    tone = lambda at, shade=1., spread=.015: rock(*at[:2], shade*(1+spread*rng.gauss(0, 1)))
    past = lambda q, far: g.back(*(lambda u, v: (u, v+far))(*g.turn(*q[:2])))
    for j in range(floor(min(b for _, b in q)/pitch)-2, ceil(max(b for _, b in q)/pitch)+3):
        # Joints across the bed, close together where a visitor comes near. One to four plates make a block with its own height, edge and layers.
        cuts, block = [left+rng.random()], []
        while cuts[-1] < right:
            u, long = cuts[-1], rng.uniform(.84, 1.)
            slant = max(abs(g.crest(e, u+1)-g.crest(e, u)) for e in (j-1, j))
            cuts.append(u+long*(2.4 if g.gaps(*g.back(u, g.crest(j, u)-1.3))[1] > 27 else 1.08)/hypot(1, slant))
            block.append(block[-1] if block and rng.random() < .55 else
                         (rng.uniform(-.045, .045), rng.choice((-.35, -.2, -.05, 0., .05, .15)), [rng.choice((0., 1.))*rng.uniform(.05, .13) for _ in range(8)]))

        def corner(i, r, n, lift, notch):
            """Point r of n on the joint i, from the foot of the bed to its crest."""
            u, inner = cuts[i], 0 < r < n
            a, b, t = g.crest(j-1, u)-.3, g.crest(j, u)+notch*(r == n), (r+.13*hit(j, r, n)*inner)/n
            x, y = g.back(u+.06*inner*hit(i, r+40, j), a+(b-a)*(t+.03*inner*hit(i, r, j)))
            h = g.level(x, y, j, t)
            return x, y, max(0., h+(lift+.03*hit(i, r+70, j))*clip(h/.15))
        last = None
        for i, (lift, notch, steps) in enumerate(block):
            u, before = (cuts[i]+cuts[i+1])/2, last
            wide, last = max(g.crest(j, c)-g.crest(j-1, c) for c in cuts[i:i+2])+.3, None
            sea, walls = g.gaps(*g.back(u, g.crest(j, u)-wide/2))
            if min(sea, walls) < -4:
                continue
            n = max(1, ceil((wide+max(0., notch))/(2.3 if walls > 27 else .93 if walls > 11 else .8)))
            a, b = [[corner(c, r, n, lift, notch) for r in range(n+1)] for c in (i, i+1)]
            drop = lambda r, q: (*q[:2], max(0., q[2]-sum(steps[r+1:n])*clip(q[2]/.15)))
            for r in range(n):
                ring = [drop(r, q) for q in (a[r], b[r], b[r+1], a[r+1])]
                m = w.middle(ring)
                if not g.on(*m) or max(q[2]-g.bare(*q[:2]) for q in ring) < 0:
                    continue
                part.face(tone(m, 1+.2*hit(j, r+9, 0)), *ring)
                if r and steps[r]:  # the face of the next layer looks towards the foot of the bed
                    c, d = drop(r, a[r]), drop(r, b[r])
                    if max(c[2]-g.bare(*c[:2]), d[2]-g.bare(*d[:2])) > 0:
                        upright(part, tone(m, .58, .12), c, d, [max(0., q[2]-.02) for q in (drop(r-1, a[r]), drop(r-1, b[r]))])
            # The broken face below the crest, down to the next bed.
            c, d = b[n], a[n]
            m = w.middle([c, d])
            if not g.on(*m) or max(c[2], d[2]) < g.bare(*m)+.02:
                continue
            low = [max(0., g.top(*past(q, .5), j+1, .15)-.05) if g.on(*past(q, .5)) else 0. for q in (c, d)]
            if min(c[2]-low[0], d[2]-low[1]) > .17 and walls < 20 and rng.random() < .6:
                f = rng.uniform(.35, .6)
                step = [(*q[:2], z+f*(q[2]-z)) for q, z in zip((c, d), low)]
                lip = [(*past(q, rng.uniform(.06, .3)), q[2]-.012) for q in step]
                upright(part, tone(m, .5, .12), c, d, [q[2] for q in step])
                part.face(tone(m, .8, .08), lip[1], lip[0], step[0], step[1])
                upright(part, tone(m, .36, .12), *lip, low)
            elif max(c[2]-low[0], d[2]-low[1]) > .055:
                upright(part, tone(m, .42, .14), c, d, low)
            # The side of a block that stands out from its neighbour.
            if before and abs(gap := g.turn(*d[:2])[1]-g.turn(*before[:2])[1]) > .08:
                upright(part, tone(m, .5, .1), *((d, before) if gap > 0 else (before, d)), [low[1]]*2)
            last = c


def strand(part, g, w, sand, outline, wide=3.):
    """Sheet of sand under the whole shore. The beds dip into it, so their outline on the sand is as ragged as they are."""
    q = [g.turn(*q) for q in outline]
    (u0, u1), (v0, v1) = [(min(p[i] for p in q)-2, max(p[i] for p in q)+2) for i in (0, 1)]
    at = lambda i, j: g.back(u0+wide*(i+.5*(j % 2)+.25*(2*w.spot(i, j, 7)-1)), v0+wide*(j+.25*(2*w.spot(i, j, 8)-1)))
    for j in range(ceil((v1-v0)/wide)):
        for i in range(-1, ceil((u1-u0)/wide)):
            a, b, c, d = at(i, j), at(i+1, j), at(i+1, j+1), at(i, j+1)
            for ring in ((a, b, d), (b, c, d)) if j % 2 == 0 else ((a, b, c), (a, c, d)):
                m = w.middle(ring)
                if g.gaps(*m)[0] < -3 or g.level(*m)-.2 > g.bare(*m) or not g.sown(*m):
                    continue
                for piece in carve(w, outline, ring):
                    part.face(sand(*w.middle(piece)), *((*q, g.bare(*q)) for q in piece))


def carve(w, region, ring):
    """The parts of a convex outline that lie inside the region, as outlines."""
    lo, hi = [min(p[i] for p in ring) for i in (0, 1)], [max(p[i] for p in ring) for i in (0, 1)]
    close = [(a, b) for a, b in zip(region, region[1:]+region[:1]) if all(max(a[i], b[i]) > lo[i] and min(a[i], b[i]) < hi[i] for i in (0, 1))]
    small = w.Region([region])
    small.bins = {(floor(x), floor(y)): close for x, y in ring}
    return small.cut(ring)


def rough(part, g, w, coat, rock, outline):
    """Middle level: the same beds with one large plate from crest to crest, a little lower than all the small ones."""
    pitch, q = SIZE["pitch"], [g.turn(*q) for q in g.ring]
    left, right = min(a for a, _ in q)-3, max(a for a, _ in q)+3
    under = lambda j, u, t: min(g.top(*g.back(u+d, g.crest(j-1, u+d)*(1-t)+g.crest(j, u+d)*t), j, t) for d in (-3., -1.5, 0., 1.5, 3.))-.09
    for j in range(floor(min(b for _, b in q)/pitch)-2, ceil(max(b for _, b in q)/pitch)+3):
        u = left+3*(j % 2)
        while u < right:
            u0 = u
            u += 5.4 if 0 < g.gaps(*g.back(u, g.crest(j, u)))[1] < 25 else 7.
            v = [g.crest(i, x)-.38 for x in (u0, u) for i in (j-1, j)]
            m = g.back((u0+u)/2, sum(v)/4)
            if min(g.gaps(*m)) < -5 or g.fade(*m) < .4:
                continue
            z = [max(.04+g.land(*m), under(j, x, t)) for x in (u0, u) for t in (.12, .95)]
            at = lambda s, t: ((z[0]*(1-t)+z[1]*t)*(1-s)+(z[2]*(1-t)+z[3]*t)*s)
            for piece in carve(w, outline, [g.back(u0, v[0]), g.back(u, v[2]), g.back(u, v[3]), g.back(u0, v[1])]):
                c, pts = w.middle(piece), []
                for q in piece:
                    a, b = g.turn(*q)
                    s = clip((a-u0)/(u-u0))
                    pts.append((*q, at(s, clip((b-v[0]*(1-s)-v[2]*s)/((v[1]-v[0])*(1-s)+(v[3]-v[2])*s)))))
                part.face(coat(*c), *pts)
            p, q = [(*g.back(x, y), h) for x, y, h in ((u, v[3], z[3]), (u0, v[1], z[1]))]
            c = w.middle([p, q])
            low = [max(0., g.top(*r[:2], j+1, .15)-.1) for r in (p, q)]
            if g.on(*c) and g.gaps(*c)[0] > 1 and min(p[2]-low[0], q[2]-low[1]) > .06:
                upright(part, rock(*c, .45), p, q, low)


def flat(part, g, w, coat, outline, long=26., wide=9.):
    """Far level: large plates close to the ground."""
    q = [g.turn(*q) for q in outline]
    u0, v0 = [min(p[i] for p in q) for i in (0, 1)]
    for i in range(-1, ceil((max(p[0] for p in q)-u0)/long)):
        for j in range(ceil((max(p[1] for p in q)-v0)/wide)):
            u, v = u0+(i+.5*(j % 2)-.25)*long, v0+j*wide
            for piece in carve(w, outline, [g.back(*c) for c in ((u, v), (u+long, v), (u+long, v+wide), (u, v+wide))]):
                c = w.middle(piece)
                if g.fade(*c) > .1:
                    part.face(coat(*c), *((*r, .03+g.land(*r)) for r in piece))


def red_ledge(p, g, w):
    """Stack of thin red beds below the corner of the bastion. Grass and the leaning tree stand on it."""
    o, wide, broad = (SIZE["tree"][0]-1.1, SIZE["tree"][1]-1.2), 4.2, 2.5
    a, b = g.turn(*o)
    tint = w.coats((w.ROCK, lambda x, y: .5), (lambda x, y: .55, w.BRICK, .72))
    for part, sides, count, k in ((p.near("ledge"), 17, 6, 1.), (p.mid("ledge"), 8, 3, .93)):
        rng, pick = random.Random(9), w.painter((w.ROCK, w.BRICK, w.MOSS))
        tone = lambda f: pick([v*f*(1+.09*rng.gauss(0, 1)) for v in tint(0, 0)])[0]
        high = SIZE["stack"]/count
        for i in range(count):
            size, shift = k*(1-.42*i/count), (.35*i/count+rng.uniform(-.08, .08), .3*i/count)
            rim = [(size*rng.uniform(.84, 1.06), tau*(n+rng.uniform(-.25, .25))/sides) for n in range(sides)]
            at = lambda f, h: [(*g.back(a+(shift[0]+f*r*cos(t))*wide, b+(shift[1]+f*r*sin(t))*broad), h) for r, t in rim]
            low, top = high*i, high*(i+1)*k+rng.uniform(-.02, .02)
            out, back, foot = at(1., top), at(.6 if i < count-1 else .45, top+.01), at(.97, max(.06, low-.03))
            hub = *g.back(a+shift[0]*wide, b+shift[1]*broad), top+.03
            for n in range(sides):
                m = (n+1) % sides
                part.face(tone(rng.uniform(.42, .75)), foot[n], foot[m], out[m], out[n])
                part.face(tone(1.05) if i < count-1 else pick(w.MOSS(rng.uniform(.3, .7)))[0], out[n], out[m], back[m], back[n])
                if i == count-1:
                    part.face(pick(w.MOSS(rng.uniform(.35, .75)))[0], back[n], back[m], hub)


def loose(p, g, wall, low, top, rock, sand):
    """What lies on the shore: blocks broken from the crests, rubble at the foot of the walls, stones on the sand and pools below the ledges."""
    rng = random.Random(1914)
    n = rng.uniform

    def slab(part, q, z, long, wide, tall, angle, tilt):
        """Broken flat block, darker at its sides."""
        c, s = cos(angle), sin(angle)
        at = lambda x, y, h: (q[0]+c*x-s*y, q[1]+s*x+c*y, max(0., z+h+tilt*x))
        foot = [(x*n(.42, .56)*long, y*n(.42, .56)*wide) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        lid = [at(x*n(.8, 1.), y*n(.8, 1.), tall*n(.85, 1.1)) for x, y in foot]
        foot = [at(*r, -.04) for r in foot]
        part.face(rock(*q, n(.92, 1.18)), *lid)
        for i in range(4):
            part.face(rock(*q, n(.38, .7)), foot[i], foot[(i+1) % 4], lid[(i+1) % 4], lid[i])

    def pebble(part, q, z, r, colour):
        """Low rounded stone."""
        a, long = n(0, tau), n(1., 1.8)
        count = 5 if r > .08 else 4
        ring = [(q[0]+r*n(.8, 1.2)*(long*cos(a)*cos(t)-sin(a)*sin(t)), q[1]+r*n(.8, 1.2)*(long*sin(a)*cos(t)+cos(a)*sin(t)), z-.01) for t in (tau*i/count for i in range(count))]
        for i in range(count):
            part.face(colour(*q, n(.6, 1.1)), ring[i], ring[(i+1) % count], (q[0]+n(-.02, .02)*r, q[1], z+r*.45))
    turn, blocks, rubble, small = radians(SIZE["strike"]), p.near("blocks"), p.near("rubble"), p.near("stones")
    # Blocks below the crests.
    left = SIZE["blocks"]
    while left:
        x, y = [n(min(q[i] for q in g.ring), max(q[i] for q in g.ring)) for i in (0, 1)]
        u, v = g.turn(x, y)
        j = round(v/SIZE["pitch"])
        q = g.back(u, g.crest(j, u)+n(.15, .7))
        sea, walls = g.gaps(*q)
        if g.on(*q) and sea > .5 and .5 < walls < 22 and g.sandy(*q) < .8 and (top(*q) or 0) > .05:
            long = .22+.95*rng.random()**2.2
            slab(blocks, q, top(*q), long, long*n(.4, .9), .06+.24*long*n(.4, 1.), turn+n(-.9, .9), n(-.2, .2))
            left -= 1
    # Rubble against the walls, in heaps.
    for path, s0, s1, count in SIZE["rubble"]:
        line = {"low": low, "wall": wall, "leg": g.north}[path]
        for i in range(count):
            q = line.xy(n(s0, s1), .25+1.7*rng.random()**1.6)
            if g.on(*q) and top(*q):
                long = .16+.75*rng.random()**2
                slab(rubble, q, top(*q)+.12*rng.random()*(i % 3 == 0), long, long*n(.45, .95), .05+.2*long, n(0, tau), n(-.35, .35))
    # Stones and pebbles strewn over the sand, some on the rock.
    left = SIZE["stones"]
    while left:
        x, y = [n(min(q[i] for q in g.ring), max(q[i] for q in g.ring)) for i in (0, 1)]
        if g.on(x, y) and (top(x, y) or 0) > .05 and (g.sandy(x, y) > .5 or left % 5 == 0) and g.gaps(x, y)[1] < 44:
            pebble(small, (x, y), top(x, y), .04+.15*rng.random()**2.5, rng.choice((rock, rock, sand)))
            left -= 1
    # Sea water that stays below the ledges.
    left = SIZE["pools"]
    while left:
        x, y = [n(min(q[i] for q in g.ring), max(q[i] for q in g.ring)) for i in (0, 1)]
        u, v = g.turn(x, y)
        j, (sea, walls) = round(v/SIZE["pitch"]), g.gaps(x, y)
        if 1. < sea < 14 and 1.5 < walls < 25 and g.sandy(x, y) < .7:
            long, i = n(1.2, 3.4), range(6)
            shore_ = [(u+long*(t/5-.5), g.crest(j, u+long*(t/5-.5))) for t in i]
            z = min(g.top(*g.back(a, b+.3), j+1, .1) for a, b in shore_)+.03
            p.near("pools").face("Glass dark", *[(*g.back(a, b-.15), z) for a, b in shore_[:0:-1]], *[(*g.back(a, b+n(.35, .9)*sin(pi*(t+.4)/5.8)), z) for t, (a, b) in enumerate(shore_)])
            left -= 1


def bank(w, low):
    """Height of the soil that slopes down from the wall north of the sentry box, as a function of (x, y)."""
    high, wide, long = SIZE["bank"]
    legs, wave = [(a, b, s) for a, b, s in zip(low.p[:3], low.p[1:4], low.k)], w.mottle(59, 3.5, 3.5, 2)

    @lru_cache(None)
    def soil(x, y):
        best = 0.
        for a, b, s in legs:
            m = dist(a, b)
            u, d = ((x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1]))/m, ((x-a[0])*(b[1]-a[1])-(y-a[1])*(b[0]-a[0]))/m
            if -.5 < u < m+.5 and -1 < d < wide*1.3:
                f = w.clip(1-max(0., d)/wide/(1+.25*wave(x, y)))
                best = max(best, high*f**1.3*(1+.12*wave(x, y))*w.clip((s+u)/2.5)*w.clip((long-s-u)/2.))
        return best
    return soil


def ground(p, w, low, soil):
    """The bank itself: dry earth and straw in uneven strips along the wall."""
    high, wide, long = SIZE["bank"]
    finish = w.toner((w.JOINT, w.ROCK, w.PLASTER), lambda x, y: w.mix(w.JOINT(.42), w.PLASTER(.62), .5+.5*w.noise(x*.7, y*.7, 61)), 7, .06)
    for part, along, across, up in ((p.far("bank"), 6., 2, -.12), (p.mid("bank"), 3., 3, -.05), (p.near("bank"), 1.3, 5, 0.)):
        n = ceil(long/along)
        at = lambda i, j: (lambda q: (*q, max(.04, soil(*q)+up)))(low.xy(long*i/n, -.1+(wide*1.1+.1)*j/across+(.25*sin(7.*i+j) if 0 < j < across else 0)))
        for i in range(n):
            for j in range(across):
                ring = [at(i, j), at(i, j+1), at(i+1, j+1), at(i+1, j)]
                m = w.middle(ring)
                part.face(finish(*m), *ring[:3])
                part.face(finish(m[0]+.4, m[1]), ring[0], ring[2], ring[3])


def heights(parts):
    """Height of the drawn rock at a point, or None outside it."""
    bins = {}
    for part in parts:
        pts = list(part.points)
        for a, b, c in ([pts[f[0]], pts[f[i]], pts[f[i+1]]] for f in part.faces for i in range(1, len(f)-1)):
            if (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]) > 1e-6:
                for i in range(floor(min(a[0], b[0], c[0])/2), floor(max(a[0], b[0], c[0])/2)+1):
                    for j in range(floor(min(a[1], b[1], c[1])/2), floor(max(a[1], b[1], c[1])/2)+1):
                        bins.setdefault((i, j), []).append((a, b, c))

    def top(x, y):
        best = None
        for a, b, c in bins.get((floor(x/2), floor(y/2)), ()):
            d = (b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            u, v = ((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1]))/d, ((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1]))/d
            if min(u, v, 1-u-v) > -1e-6:
                best = max(best or 0., u*a[2]+v*b[2]+(1-u-v)*c[2])
        return best
    return top


def leaning_tree(f, parts, p, z, h, r, lean, seed):
    """Wind-bent tree: stems that part near the ground and carry a wide uneven crown, pushed to one side."""
    rng, c, limbs, foot = random.Random(seed), f.Crop(*parts), [], (*p, z)
    for i in range(10):
        a, out = 2.4*i+rng.uniform(-.3, .3), sqrt((i+.4)/10)
        hub = p[0]+lean[0]*.3+rng.uniform(-.2, .2), p[1]+lean[1]*.3+rng.uniform(-.2, .2), z+h*rng.uniform(.18, .3)
        tip = p[0]+lean[0]+.75*r*out*cos(a), p[1]+lean[1]+.75*r*out*sin(a), z+h*(.9-.4*out**2)*rng.uniform(.88, 1.04)
        path = f.curve([foot, hub, f.add(f.mix(hub, tip, .5), (0, 0, -.06*h)), tip], 2)
        f.limb(c, 0 if i == 0 else 1 if i < 5 else 2, "Bark", path, h*.034*(1-.05*i), h*.006, 4 if i < 5 else 3, rng, .42)
        limbs.append((path, r*rng.uniform(.3, .42)))
    c.plant(z, z+h)
    leaf_cloud(parts, limbs, seed, flora=f, family="Hedge leaf", count=95, leaf=(.25, .125), along=.22, droop=.35, low=.0, high=.72)


def bush(f, parts, q, z, r, h, seed, family="Hedge leaf", count=380, leaf=(.17, .09), bloom=0):
    """Low shrub of small leaves on stems that fan out from one root, with `bloom` yellow flowers on it."""
    rng, limbs, n = random.Random(seed), [], max(3, round(3.8*r))
    for i in range(n):
        a, out = tau*(i+rng.uniform(-.25, .25))/n, r*rng.uniform(.35, .62)*(i > 0)
        limbs.append(([(*q, z), (q[0]+out*cos(a), q[1]+out*sin(a), z+h*(.68 if i == 0 else rng.uniform(.3, .55)))], .5*min(r, h)*rng.uniform(.8, 1.1)))
    above = lambda part: part and SimpleNamespace(face=lambda mat, *ring: max(v[2] for v in ring) > z+.03 and part.face(mat, *((x, y, max(z, v)) for x, y, v in ring)))
    leaf_cloud([above(part) for part in parts], limbs, seed, flora=f, family=family, count=count, leaf=leaf, along=.05, heart=.38, low=.12, high=.85)
    for i in range(bloom):
        (_, o), size = limbs[i % n]
        a, up = rng.uniform(0, tau), rng.uniform(.1, 1.)
        d = cos(a)*sqrt(1-up*up), sin(a)*sqrt(1-up*up), up
        m, s = f.add(o, d, size*1.05), (-sin(a)*.035, cos(a)*.035, 0)
        parts[2].face(f.tone("Yellow", rng.uniform(.3, .9)), f.add(m, s, -1), f.add(m, s), f.add(m, (0, 0, .06)))


def straw(p, f, low, lie, rng):
    """Tall grass on the bank: green blades below, dry stalks with loose heads above them. The middle level has a few broad ones."""
    high, wide, long = SIZE["bank"]
    n = rng.uniform
    for part, count, blades, thick in ((p.mid("straw"), 50, 3, .11), (p.near("straw"), 170, 6, .018)):
        for i in range(count):
            q = low.xy(long*(i+rng.random())/count, .12+(wide-.6)*rng.random()**1.2)
            z, dry = max(.03, lie(q)), rng.random()
            for j in range(blades):
                stalk = j < blades*(.15+.4*dry)
                a, tall, bend = n(0, tau), n(.95, 1.55) if stalk else n(.45, .95), n(.05, .3)
                o = q[0]+n(-.25, .25), q[1]+n(-.25, .25)
                u, tip = (cos(a)*thick, sin(a)*thick), (o[0]+bend*sin(a*3), o[1]+bend*cos(a*3), z+tall)
                part.face(f.tone("Grass", n(.6, 1.) if stalk else n(.05, .6)), (o[0]-u[0], o[1]-u[1], z-.03), (o[0]+u[0], o[1]+u[1], z-.03), tip)
                if stalk and thick < .1:
                    s = f.mix((*o, z), tip, n(.72, .82))
                    part.face(f.tone("Grass", n(.75, 1.)), f.add(s, (u[1], -u[0], 0)), f.add(s, (-u[1], u[0], n(.05, .12))), f.add(tip, (0, 0, .06)))


def planting(k, wall, low, leg, top, inside):
    """Leaning tree on the dark ledge, bushes in the lee of the walls and on the sand, and tall grass."""
    p, f, S = k.Parts(5, "Shore plants"), k.flora, SIZE
    rng = random.Random(77)
    n = rng.uniform
    lie = lambda q: (top(*q) or .03)-.03
    parts = lambda name, far=False: (p.far(name) if far else None, p.mid(name), p.near(name))
    leaning_tree(f, parts("leaning tree", True), S["tree"], lie(S["tree"]), 4.2, 2.3, (-1.1, -.55), 12)
    tip, end = low.k[3], low.k[-2]
    # Station and distance from the low wall, radius, height, leaf family, flowers.
    for i, (s, d, r, h, family, bloom) in enumerate(((tip-2.6, .62, 1.05, 2.3, "Vine leaf", 0), (tip+2.4, 1., 1., 1.9, "Hedge leaf", 0), (tip+4., 1.5, .7, .9, "Vine leaf", 0), (tip+16.8, 1.1, .8, 1.1, "Clipped leaf", 12),
                                                     (3.2, 1.1, .85, 1.1, "Clipped leaf", 26), (8.4, 1., .8, 1., "Vine leaf", 22), (13.8, 1.3, .9, 1.05, "Clipped leaf", 22), (19.2, 1., .8, 1.2, "Vine leaf", 16))):
        q = low.xy(s, d)
        bush(f, parts("bushes", i < 2), q, lie(q), r, h, 20+i, family, 310 if i > 3 else 165, (.17, .09) if i > 3 else (.21, .11), bloom)
    # Bushes that root in the plaster under the coping, and one sprig on it.
    for i, (s, z, r, h) in enumerate(((wall.k[3]+.2, 5.6, .8, 1.45), (wall.k[-2]+14, 5.3, .5, 1.))):
        bush(f, parts("wall bushes"), wall.xy(s, -.2), z, r, h, 40+i, count=280)
    q = wall.xy(wall.k[3]+.2, -.2)
    p.near("wall bushes").face(f.tone("Bark", .5), (q[0]-.03, q[1], 5.7), (q[0]+.03, q[1], 5.7), (q[0]+.1, q[1]-.2, 7.1))  # its longest shoot, the top of the scene
    bush(f, parts("bushes"), low.xy(tip+16.1, -.28), 2.36, .26, .42, 50, "Vine leaf", 700, (.09, .045), 5)
    # Low shrubs on the sand below the paseo.
    for i, (s, d, r) in enumerate(((53., 3., .7), (56., 1.6, .5), (72., 2.2, .8), (94., 2.6, .7))):
        q = leg.xy(s, d)
        bush(f, parts("bushes"), q, lie(q), r, .95*r, 60+i, "Vine leaf" if i % 2 else "Hedge leaf", 230, (.2, .1))
    straw(p, f, low, lie, rng)
    for i in range(7):
        q = low.xy(n(tip+5, end-9), n(.5, 2.4))
        if inside(q):
            f.tuft(p.near("grass"), q, lie(q), n(.35, .7), 100+i, 9, "Grass", .72 if i % 4 else .4)
    for i in range(4):
        q = S["tree"][0]+n(-2.2, 1.2), S["tree"][1]+n(-1.6, .8)
        f.tuft(p.near("grass"), q, lie(q), n(.25, .45), 160+i, 7, "Grass", .3)
    p.finish()
