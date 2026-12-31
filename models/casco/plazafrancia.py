"""Build in Blender from the root with .venv-blender/bin/python -B models/casco/plazafrancia.py."""
from collections import Counter
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tau
from pathlib import Path
import json
import random

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NAME = "Plaza de Francia"
PLAN = json.loads((HERE/"plazafrancia.plan.json").read_text())
LEVEL, HALF, FLOOR = PLAN["levels"], PLAN["halfWidths"], PLAN["floor"]
HEIGHT = LEVEL["top"]
BAND, COURT = LEVEL["band"], LEVEL["sunken"]
# The arcade scene shares this edge. Its plan holds the curve, the end arches and
# where the whole group stands. This scene is drawn upright and every object carries the turn.
AREA = json.loads((HERE/"bovedas.plan.json").read_text())
SPOT = AREA["monument"]
SPIN = Matrix.Rotation(radians(SPOT["turn"]), 3, "Z")


def upright(p):
    return tuple(SPIN.transposed() @ Vector((p[0]-SPOT["at"][0], p[1]-SPOT["at"][1], 0)))[:2]


ARCADE = {"radius": AREA["arcade"]["radius"], "centre": upright(AREA["arcade"]["centre"]),
          "ends": {side: [upright(p) for p in ends] for side, ends in AREA["arcade"]["ends"].items() if side in ("east", "west")}}
# Depth of the panels in the base.
RECESS = .05
# Sides of the round platform close up.
ROUND = 32
# sRGB finishes. Share surface properties across colour variations on export.
# Every scene uses these four group names. Glass holds the smooth plates here.
FINISHES = {
    "Concrete": (.84, 0, {"Stone":"6c6048", "Stone dark":"635841", "Stone light":"74684f", "Joint":"877d63", "Rust":"6a5138", "Shield":"87816f",
                          "Plinth":"98948c", "Court":"a8a39a", "Court pale":"aca79e", "Court dark":"a39e96", "Strip":"aca294",
                          "Seam":"8c8880", "Damp":"9c978d", "Damp dark":"88847b", "Grime":"6e6a63"}),
    "Paint": (.7, 0, {"White":"f1f0ea", "White shade":"e2dfd7", "White stain":"cbc7bb", "Marble":"d8d0c8", "Vein":"c2bab3"}),
    "Metal": (.45, .35, {"Bronze":"45524c", "Bronze worn":"5a6b62", "Verdigris":"8ba698", "Verdigris pale":"b4c3b7"}),
    "Glass": (.5, 0, {"Dark":"2c2f30", "Tan":"cdbf9f"}),
}
materials = {}


def paint(name, rgba, batch):
    rough, metallic, _ = FINISHES[batch]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.roughness = rough
    mat.metallic = metallic
    mat["finish"] = batch
    mat.use_backface_culling = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = rough
    shader.inputs["Metallic"].default_value = metallic
    return mat


def check_active():
    if (ROOT / ".cache/PAUSE").exists():
        raise RuntimeError("Open PTY paused")


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = "NONE"
    scene = bpy.context.scene
    scene.name = NAME
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.unit_settings.scale_length = 1
    scene["origin_lat_lon"] = [PLAN["origin"]["lat"]+SPOT["at"][1]/110601, PLAN["origin"]["lon"]+SPOT["at"][0]/109967]
    scene["survey"] = ("OSM contributors, ODbL 1.0. Placed against the newer mapped wall, 4.4 m from the mapped node. "
                       "See plazafrancia.plan.json and plazafrancia.sources.json for sources and estimates.")
    scene["datum"] = (f"Terrain sample at 0. X east, Y north, Z up. {HEIGHT} m estimated height. "
                      "Every height and width is an estimate. Plain markers stand in for the sculptures.")
    for batch, (_, _, palette) in FINISHES.items():
        for name, value in palette.items():
            rgb = [int(value[i:i+2], 16)/255 for i in (0, 2, 4)]
            materials[name] = paint(name, [((v+.055)/1.055)**2.4 for v in rgb] + [1.0], batch)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                view = area.spaces.active
                view.region_3d.view_distance = 38
                view.region_3d.view_location = (0, 2, 5)
                view.shading.color_type = "MATERIAL"
                view.overlay.show_floor = False


def collection(name):
    group = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(group)
    return group


class Part:
    def __init__(self, group, name, material):
        self.group, self.name, self.material = group, name, material
        self.verts, self.faces = [], []

    def loft(self, rings, loop=False):
        """Join equal rings into one closed solid. A single point closes to a tip."""
        starts = []
        for ring in rings:
            starts.append(len(self.verts))
            self.verts.extend(Vector(p) for p in ring)
        for k in range(len(rings) if loop else len(rings)-1):
            j = (k+1) % len(rings)
            a, b, m, n = starts[k], starts[j], len(rings[k]), len(rings[j])
            for i in range(max(m, n)):
                u = (i+1) % max(m, n)
                if m == 1:
                    self.faces.append((a, b+u, b+i))
                elif n == 1:
                    self.faces.append((a+i, a+u, b))
                else:
                    self.faces.append((a+i, a+u, b+u, b+i))
        if not loop:
            for start, ring in ((starts[0],rings[0]), (starts[-1],rings[-1])):
                if len(ring) > 1:
                    self.faces.append(tuple(range(start, start+len(ring))))

    def stack(self, shape, *sections):
        """Loft a plan shape through (size, height) sections."""
        self.loft([at(shape(size), z) for size, z in sections])

    def finish(self, smooth=0):
        mesh = bpy.data.meshes.new(self.name)
        centre = sum(self.verts, Vector((0,0,0))) / len(self.verts)
        mesh.from_pydata([v-centre for v in self.verts], [], self.faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        if smooth:
            # Shade round forms evenly. Corners above this angle stay crisp.
            mesh.shade_smooth()
            mesh.set_sharp_from_angle(angle=radians(smooth))
        mesh.update()
        mesh.materials.append(materials[self.material])
        obj = bpy.data.objects.new(self.name, mesh)
        self.group.objects.link(obj)
        obj.matrix_world = SPIN.to_4x4() @ Matrix.Translation(centre)


# Plan shapes. Pairs are east, north.
def at(points, z):
    return [(x, y, z) for x, y in points]


def ring(centre, radius, n, turn=0.):
    return [(centre[0]+radius*cos(turn+tau*i/n), centre[1]+radius*sin(turn+tau*i/n)) for i in range(n)]


def square(s):
    return [(-s,-s), (s,-s), (s,s), (-s,s)]


def octagon(size):
    a, k = size
    return [(a,-k), (a,k), (k,a), (-k,a), (-a,k), (-a,-k), (-k,-a), (k,-a)]


def between(a, b, t):
    return a+(b-a)*t


def blob(rng, centre, size, n=9, flat=1.):
    """Uneven patch for damp and wear."""
    x, y = centre
    turns = [(tau*i/n, size*rng.uniform(.6,1.1)) for i in range(n)]
    return [(x+r*cos(a), y+flat*r*sin(a)) for a, r in turns]


def mark(part, points, z, proud=.006, sink=.03):
    """Thin patch on a level surface. Its sides run back to one buried point."""
    n = len(points)
    part.loft([at(points,z+proud), [(sum(x for x, _ in points)/n, sum(y for _, y in points)/n, z-sink)]])


def line(part, points, width, proud=.006, sink=.03):
    """Thin joint or crack along points on a level or sloping surface."""
    sections = []
    for i, (x, y, z) in enumerate(points):
        a, b = points[max(i-1,0)], points[min(i+1,len(points)-1)]
        n = hypot(b[0]-a[0], b[1]-a[1])
        u, v = (a[1]-b[1])/n*width/2, (b[0]-a[0])/n*width/2
        sections.append([(x+u,y+v,z+proud), (x-u,y-v,z+proud), (x,y,z-sink)])
    part.loft(sections)


def wander(rng, a, b, z, steps=6, stray=.12):
    """Points of a crack that strays from the straight line between two spots."""
    points = []
    for i in range(steps+1):
        off = 0 if i in (0,steps) else stray
        points.append((between(a[0],b[0],i/steps)+rng.uniform(-off,off),
                       between(a[1],b[1],i/steps)+rng.uniform(-off,off), z))
    return points


# A vertical face seen from outside. t runs right, d outward, h up.
# Its reach follows the taper of the solid behind it.
def facade(centre, bearing, reach):
    a = radians(bearing)
    def place(t, d, h):
        out = reach(h)+d
        return (centre[0]+out*sin(a)-t*cos(a), centre[1]+out*cos(a)+t*sin(a), h)
    return place


def shape(part, F, points, depth, sink=.04):
    """Raised or let-in shape on a face, from (t, h) points."""
    part.loft([[F(t,d,h) for t, h in points] for d in (-sink,depth)])


def flake(part, F, points, depth=.004, sink=.02):
    """Thin patch on a face. Its sides run back to one buried point."""
    n = len(points)
    part.loft([[F(t,depth,h) for t, h in points], [F(sum(t for t, _ in points)/n,-sink,sum(h for _, h in points)/n)]])


def panel(part, F, t0, t1, h0, h1, depth, sink=.04):
    shape(part, F, ((t0,h0), (t1,h0), (t1,h1), (t0,h1)), depth, sink)


def border(part, F, loops, depth, sink=.04):
    """Raised frame between an outer and an inner outline of (t, h) points."""
    outer, inner = loops
    part.loft([[F(t,d,h) for t,h in line] for line, d in
               ((outer,-sink), (outer,depth), (inner,depth), (inner,-sink))], loop=True)


def frame(part, F, t, h0, h1, width, depth, sink=.02):
    border(part, F, [[(-t+w,h0+w), (t-w,h0+w), (t-w,h1-w), (-t+w,h1-w)] for w in (0,width)], depth, sink)


def runs(part, F, rng, spots, top, length, depth=.004, width=.05):
    """Damp streaks that narrow as they fall from a ledge."""
    for t in spots:
        w, fall, lean = rng.uniform(.4,1)*width, rng.uniform(.35,1)*length, rng.uniform(-.2,.2)*width
        flake(part, F, ((t-w/4+lean,top-fall), (t+w/4+lean,top-fall), (t+w/2,top), (t-w/2,top)), depth)


def chips(part, F, rng, spots, top, drop, depth=.004, width=.2):
    """Paint worn off below an edge, with a ragged lower line."""
    for t in spots:
        w = rng.uniform(.3,1)*width
        flake(part, F, [(t+w*(.5-i/4)*rng.uniform(.8,1.1),top-drop*(rng.uniform(.3,1) if 0 < i < 4 else .15)) for i in range(5)]+[(t-w*.55,top), (t+w*.55,top)], depth)


RIM, EDGE = FLOOR["inner"], FLOOR["outer"]
HUB, COURT_RADIUS = RIM["centre"], RIM["radius"]


def edge_line(steps, lean=0.):
    """North edge of the floor, anticlockwise between the two end arches."""
    r = EDGE["radius"]-lean
    ends = []
    for a, b in (ARCADE["ends"]["east"], ARCADE["ends"]["west"][::-1]):
        # Where the front of the end arch, from its outer corner, meets the edge.
        u, v = b[0]-a[0], b[1]-a[1]
        p, q, s = u*u+v*v, a[0]*u+a[1]*v, a[0]**2+a[1]**2-r*r
        t = (-q-sqrt(q*q-p*s))/p
        ends.append(atan2(a[1]+t*v, a[0]+t*u))
    # A vertex due north, once turned, gives every detail level the same bounds.
    north = pi/2-radians(SPOT["turn"])
    angles = [between(ends[0],north,i/steps) for i in range(steps)]+[between(north,ends[1],i/steps) for i in range(steps+1)]
    return [(r*cos(a), r*sin(a)) for a in angles]


def gallery(bearing, r):
    """Point on the arcade curve, by its angle from east."""
    return tuple(c+r*f(radians(bearing)) for c, f in zip(ARCADE["centre"],(cos,sin)))


def kerb_line(steps, out=0.):
    """Kerb between court and pedestals. Both ends run into the gallery floor."""
    ends = [gallery(a,ARCADE["radius"]-.02) for a in RIM["joints"]]
    arc = [(HUB[0]+COURT_RADIUS*cos(a), HUB[1]+COURT_RADIUS*sin(a)) for a in
           (radians(between(RIM["from"],RIM["to"],i/steps)) for i in range(steps+1))]
    line = [ends[0]]+arc+[ends[1]]
    return [(x+(x-HUB[0])*k, y+(y-HUB[1])*k) for x, y in line for k in (out/hypot(x-HUB[0],y-HUB[1]),)]


def floor():
    g = collection("01 | Raised floor")
    rng = random.Random(1903)
    slab = Part(g,"Pedestal strip slab","Strip")
    edge = [ARCADE["ends"]["east"][1]]+edge_line(9)+[ARCADE["ends"]["west"][0]]
    sections = []
    for i, (x,y) in enumerate(edge):
        u, v = x-HUB[0], y-HUB[1]
        out, last = hypot(u,v), i in (0,len(edge)-1)
        # The hidden edge ends under the kerb. The outer side leans in by 4 cm, so the kerb stands proud of it.
        k, lean = (1-.01/out, 1) if last else ((COURT_RADIUS+.1)/out, 1-.04/out)
        inner = (HUB[0]+k*u, HUB[1]+k*v)
        sections.append([(*inner,0), (x,y,0), (HUB[0]+lean*u,HUB[1]+lean*v,BAND), (*inner,BAND)])
    slab.loft(sections)
    slab.finish()
    court = Part(g,"Sunken round court","Court")
    # Runs under the kerb and under the gallery floor, which the arcade owns.
    first, last = RIM["joints"]
    around = (kerb_line(9,.12)[1:-1] +
              [gallery(between(last,first+360,i/14),ARCADE["radius"]+.1) for i in range(15)])
    court.loft([at(around,z) for z in (.1,COURT)])
    court.finish()

    kerb = Part(g,"Mid Outer kerb","White")
    # Only the top of the edge is painted, as thin as the real kerb looks.
    lines = [edge_line(16,w) for w in (0,EDGE["kerb"])]
    kerb.loft([[(*p,BAND-.09), (*p,BAND+.01), (*q,BAND+.01), (*q,BAND-.09)] for p, q in zip(*lines)])
    kerb.finish(40)
    rim = Part(g,"Mid Inner kerb ring","White")
    circles = [kerb_line(28,w) for w in (0,RIM["kerb"])]
    rim.loft([[(*p,.3), (*p,BAND+.014), (*q,BAND+.014), (*q,.3)] for p, q in zip(*circles)])
    rim.finish(40)

    # Thirty slabs fan from the obelisk, all in one grey that hardly varies.
    def reach(a):
        north = abs(a-pi/2) < radians(FLOOR["fan"])
        (x,y), r = (HUB,COURT_RADIUS) if north else (ARCADE["centre"],ARCADE["radius"])
        return x*cos(a)+y*sin(a)+sqrt(r*r-(x*sin(a)-y*cos(a))**2)
    def ray(a, r):
        return (r*cos(a), r*sin(a))
    count, start = FLOOR["slabs"], FLOOR["platform"]["radius"]-.05
    slabs = [Part(g,"Mid Court "+tone+" slabs","Court "+tone) for tone in ("pale","dark")]
    seams = Part(g,"Near Court radial joints","Seam")
    for i in range(count):
        a, b = (pi/2+tau*(k/count-.5) for k in (i,i+1))
        if i*7 % 10 < 6:
            sector = [ray(a,start), ray(a,reach(a)+.04), ray(b,reach(b)+.04), ray(b,start)]
            slabs[i*7 % 10 % 2].loft([at(sector,COURT-.03), at(sector,COURT+.01)])
        line(seams, [(*ray(a,r),COURT) for r in (start,reach(a)+.05)], .01, .022)
    for part in (*slabs,seams):
        part.finish()
    cracks = Part(g,"Near Floor cracks","Grime")
    for bearing, r0, r1, swing in ((-72,4.1,7.3,14), (-40,5.2,7.2,-12), (28,3.6,6.4,9), (118,4.4,7.2,-16), (171,3.7,6.9,11), (232,4.6,7.3,15)):
        a, b = (radians(90-v) for v in (bearing,bearing+swing))
        line(cracks, wander(rng,ray(a,r0),ray(b,r1),COURT,4,.13), .009, .026)
    for a, b in (((1.4,8.3),(1.1,10.6)), ((-5.4,7.4),(-6.6,8.5)), ((-1.9,8.2),(-2.6,10.6)), ((7.4,5.4),(8.6,6.3))):
        line(cracks, wander(rng,a,b,BAND,4,.07), .008, .008)
    cracks.finish()
    damp = Part(g,"Near Floor damp patches","Damp")
    for x, y, size in ((2.0,9.7,.34), (-2.1,10.0,.42), (5.2,8.6,.36), (-5.4,8.8,.4), (8.2,5.4,.45), (-8.5,5.3,.5), (3.9,9.6,.3)):
        mark(damp, blob(rng,(x,y),size,8,.55), BAND, .004)
    # Dirt lies in small clouds over the court, most of it along the platform and the kerb.
    soiled, foot = Part(g,"Near Floor dirt","Damp dark"), FLOOR["platform"]["radius"]
    for i in range(27):
        a = pi/2+tau*i*.618
        far = reach(a)-.2
        r = foot+.15+(far-foot-.15)*(rng.random()**2 if i % 3 else 1-rng.random()**2*.3)
        size = min(rng.uniform(.16,.42), far+.15-r)
        if size > .1:
            mark(damp, blob(rng,ray(a,r),size,8), COURT, .014)
            if size > .28:
                mark(soiled, blob(rng,ray(a+.02,r),size*.5,7), COURT, .018)
    lines = [kerb_line(14,w)[1:-1] for w in (.03,-.07,-.02)]
    soiled.loft([[(*p,COURT+.014), (*q,COURT+.014), (*m,COURT-.02)] for p, q, m in zip(*lines)])
    damp.finish()
    soiled.finish()
    worn = Part(g,"Near Kerb joints and worn paint","Strip")
    outer, inner = edge_line(16), edge_line(16,EDGE["kerb"])
    for i in range(1,31,2):
        t = rng.uniform(.1,.9)
        p, q = [(between(l[i][0],l[i+1][0],t), between(l[i][1],l[i+1][1],t)) for l in (outer,inner)]
        line(worn, [(*[between(a,b,v) for a, b in zip(q,p)],BAND+.01) for v in (.02,1.)], rng.choice((.012,.012,.05)), .005)
    for i in range(3,28,4):
        line(worn, [(*circles[k][i],BAND+.014) for k in (0,1)], rng.choice((.012,.012,.05)), .005)
    worn.finish()
    cover = Part(g,"Near Access cover","White stain")
    x, y = FLOOR["cover"]
    a = atan2(y, x)
    cover.loft([at([(x+u*cos(a)-v*sin(a), y+u*sin(a)+v*cos(a)) for u, v in ((-.2,-.32),(.2,-.32),(.2,.32),(-.2,.32))],z)
                for z in (BAND-.03,BAND+.012)])
    cover.finish()


def dado(h):
    return between(HALF["dado"], HALF["dadoTop"], (h-LEVEL["mouldTop"])/(LEVEL["friezeFoot"]-LEVEL["mouldTop"]))


def base():
    g = collection("02 | Platform and base")
    rng = random.Random(1923)
    radius, level = FLOOR["platform"]["radius"], LEVEL["platform"]
    a, k = FLOOR["plinth"]["half"], FLOOR["plinth"]["corner"]
    # The top rises a little toward the plinth and sheds the rain.
    crest, high = 1.95, LEVEL["platformTop"]
    def disc(n, drop):
        return lambda part: part.stack(lambda r: ring((0,0),r,n), (radius-.015-drop,.3), (radius-.015-drop,level-drop), (crest,high-drop))
    deck = Part(g,"Round platform","Plinth")
    disc(16,.01)(deck)
    deck.finish()
    # Fills the round edge that the 16-sided disc below leaves open.
    cover = Part(g,"Mid Platform top","Plinth")
    disc(ROUND,0)(cover)
    cover.finish()
    rim = Part(g,"Mid Platform rim","White")
    circles = [ring((0,0),r,ROUND) for r in (radius,radius-FLOOR["platform"]["rim"])]
    rim.loft([at(c,z) for c, z in ((circles[0],.3), (circles[0],level+.012), (circles[1],level+.012), (circles[1],.3))], loop=True)
    rim.finish(40)
    lip = Part(g,"Near Platform foot","Grime")
    circles = [ring((0,0),r,ROUND) for r in (radius+.07,radius-.03)]
    lip.loft([at(c,z) for c, z in ((circles[0],.3), (circles[0],COURT+.03), (circles[1],COURT+.05))], loop=True)
    lip.finish(40)
    step = Part(g,"Eight-sided plinth","White")
    step.stack(octagon, ((a,k),.45), ((a,k),LEVEL["plinthEdge"]))
    step.finish()
    slope = Part(g,"Plinth sloping top","Plinth")
    b = HALF["block"]-.01
    top, foot = octagon((b,b-.2)), octagon((a-.03,k-.012))
    slope.loft([at(foot,LEVEL["plinthEdge"]-.01), at(foot,LEVEL["plinthEdge"]+.01), at(top,LEVEL["baseFoot"])])
    slope.finish()

    seams = Part(g,"Near Platform joints","Grime")
    for p, q in zip(foot, top):
        line(seams, [(*p,LEVEL["plinthEdge"]+.01), (*q,LEVEL["baseFoot"])], .008, .005)
    def deck_point(bearing, r):
        t = radians(90-bearing)
        return (r*cos(t), r*sin(t), between(level,high,(radius-.015-r)/(radius-.015-crest)))
    for bearing in (6,51,97,142,186,231,277,322):
        line(seams, [deck_point(bearing,r) for r in (2.05,radius-.04)], .009, .006)
    line(seams, wander(rng,deck_point(20,2.2)[:2],deck_point(28,3.2)[:2],level+.015,4,.05), .008, .008, .05)
    seams.finish()
    dirt = Part(g,"Near Plinth foot dirt","Grime")
    turns, face = [tau*(i+.5)/24 for i in range(24)], lambda t: min(a/max(abs(cos(t)),abs(sin(t))), (a+k)/(abs(cos(t))+abs(sin(t))))
    dirt.loft([[(q[0],q[1],q[2]+h) for r, h in ((face(t)-.02,.006), (face(t)+rng.uniform(.05,.1),.006), (face(t),-.03)) for q in (deck_point(90-t*360/tau,r),)] for t in turns], loop=True)
    dirt.finish()
    damp = Part(g,"Near Platform damp","White stain")
    for bearing in sorted(rng.uniform(0,360) for _ in range(6)):
        chips(damp, facade((0,0),bearing,lambda h: radius*cos(pi/ROUND)), rng, [0], level+.012, .09, .004, .6)
    for bearing in (0,90,180,270):
        chips(damp, facade((0,0),bearing,lambda h: a), rng, [rng.uniform(-.8,.8)*k], LEVEL["plinthEdge"], .08, .004, .5)
    damp.finish()
    lamps = Part(g,"Near Ground lights","Dark")
    for bearing in FLOOR["lights"]:
        x, y, z = deck_point(bearing,2.85)
        t = radians(-bearing)
        lamps.loft([at([(x+u*cos(t)-v*sin(t), y+u*sin(t)+v*cos(t)) for u, v in ((-.2,-.07),(.2,-.07),(.2,.07),(-.2,.07))],h)
                    for h in (z-.05,z+.03)])
    lamps.finish()

    body = Part(g,"Base volumes","White")
    body.stack(square, (HALF["block"],LEVEL["plinthEdge"]+.03), (HALF["block"],LEVEL["blockTop"]))
    body.stack(square, (HALF["mould"]-.01,LEVEL["blockTop"]-.03), (HALF["dado"]+.01,LEVEL["mouldTop"]-.02))
    # The middle is set back. Four faces stand in front of it and leave the panels open.
    low, high = LEVEL["mouldTop"]-.03, LEVEL["friezeFoot"]+.02
    body.stack(square, (dado(low)-RECESS,low), (dado(high)-RECESS,high))
    body.stack(square, (HALF["frieze"],LEVEL["friezeFoot"]-.02), (HALF["frieze"],LEVEL["corniceFoot"]+.03))
    crown, z = HALF["cornice"], LEVEL["corniceFoot"]
    # Flat band, then a flared crown whose top slopes up to the seat block.
    body.stack(square, (crown-.1,z), (crown-.1,z+.1), (crown,LEVEL["corniceTop"]-.05),
               (crown,LEVEL["corniceTop"]), (HALF["seat"]-.02,LEVEL["corniceTop"]+.05))
    body.stack(square, (HALF["seat"],LEVEL["corniceTop"]), (HALF["seat"],LEVEL["shaftFoot"]))
    body.finish()

    trim = Part(g,"Mid Base mouldings","White")
    z, m, d, end = LEVEL["blockTop"], HALF["mould"], HALF["dado"], LEVEL["mouldTop"]
    trim.stack(square, (m+.075,z-.02), (m+.075,z+.03), (m+.05,z+.045), (m+.06,z+.075), (m,z+.09),
               (between(m,d,.55),z+.115), (between(m,d,.85),end-.035), (d+.025,end-.03), (d+.025,end))
    z = LEVEL["friezeFoot"]
    trim.stack(square, (HALF["frieze"]+.045,z-.03), (HALF["frieze"]+.045,z+.012))
    z = LEVEL["friezeTop"]
    trim.stack(square, (HALF["frieze"]+.02,z-.01), (HALF["frieze"]+.035,z+.03), (crown-.15,z+.085), (crown-.13,z+.12))
    z = LEVEL["corniceFoot"]
    trim.stack(square, (crown-.08,z+.09), (crown-.08,z+.12))
    trim.finish()

    faces = [facade((0,0),bearing,dado) for bearing in (0,90,180,270)]
    sill, head, half = LEVEL["panelSill"], LEVEL["panelHead"], HALF["panel"]
    skin = Part(g,"Mid Base faces","White")
    for i, F in enumerate(faces):
        # Neighbours butt together, so no two faces share a plane.
        gap = RECESS+.01 if i % 2 else 0
        edge = [(s*(dado(h)-gap),h) for s, h in ((-1,low+.01),(1,low+.01),(1,high-.01),(-1,high-.01))]
        border(skin, F, [edge, [(-half,sill), (half,sill), (half,head), (-half,head)]], 0, RECESS+.01)
    skin.finish()
    frames = Part(g,"Near Panel frames","White shade")
    for F in faces:
        frame(frames, F, half, sill, head, .036, -.016, RECESS+.01)
        frame(frames, F, half-.036, sill+.036, head-.036, .034, -.034, RECESS+.01)
        panel(frames, F, -half-.02, half+.02, sill-.035, sill, .022)
        panel(frames, F, -half-.012, half+.012, head, head+.028, .014)
    frames.finish()
    wide, tall = PLAN["plate"]
    middle = (sill+head)/2
    plates = Part(g,"Mid Dark plates","Dark")
    rims = Part(g,"Near Plate rims","Bronze")
    for F in faces:
        panel(plates, F, -wide/2, wide/2, middle-tall/2, middle+tall/2, -.016, RECESS+.01)
        frame(rims, F, wide/2+.004, middle-tall/2-.004, middle+tall/2+.004, .05, -.004, .03)
    plates.finish()
    rims.finish()
    # Its west edge lines up with the plate above.
    note = Part(g,"Mid Tan plate","Tan")
    size = PLAN["note"]
    panel(note, faces[0], wide/2-size[0], wide/2, sill-.04-size[1], sill-.04, .02)
    note.finish()

    z0, z1 = LEVEL["friezeFoot"]+.012, LEVEL["friezeTop"]
    roses = Part(g,"Near Frieze rosettes","White")
    flutes = Part(g,"Near Frieze fluted blocks","White")
    leaves = Part(g,"Near Cornice leaf band","White")
    dust = Part(g,"Near Cornice dust","White stain")
    ground = Part(g,"Near Frieze ground","White stain")
    flare = LEVEL["corniceFoot"]+.12, LEVEL["corniceTop"]-.05
    for bearing in (0,90,180,270):
        F = facade((0,0),bearing,lambda h: HALF["frieze"])
        for t in (-.57,0,.57):
            # A darker disc keeps the whole flower visible in the shadow of the cornice.
            flake(ground, F, ring((t,(z0+z1)/2),.174,8,pi/8), .004)
            rosette(roses, F, t, (z0+z1)/2, .156)
        under = facade((0,0),bearing,dado)
        for t in (-.855,-.285,.285,.855):
            pleats(flutes, F, t, .11, z0+.01, z1-.005, .008, .034)
            pleats(flutes, under, t, .1, z0-.1, z0-.04, .004, .03, 2)
        slant = facade((0,0),bearing,lambda h: between(crown-.08,crown,(h-flare[0])/(flare[1]-flare[0])))
        bed = facade((0,0),bearing,lambda h: between(HALF["frieze"]+.035,crown-.15,(h-z1-.03)/.055))
        # Dust stays between the leaves and draws the band from below.
        flake(dust, slant, ((.085-crown,flare[0]+.004), (crown-.085,flare[0]+.004), (crown-.01,flare[1]-.002), (.01-crown,flare[1]-.002)), .004)
        flake(dust, bed, ((-1.0,z1+.032), (1.0,z1+.032), (1.05,z1+.083), (-1.05,z1+.083)), .003)

        for i in range(-6,7):
            flake(leaves, slant, [(i*.178+t, h) for t, h in ((-.087,flare[0]+.008), (.087,flare[0]+.008), (.062,flare[1]-.012), (-.062,flare[1]-.012))], .013, .01)
        pleats(leaves, bed, 0, .99, z1+.036, z1+.078, .001, .018, 7)
    roses.finish(30)
    flutes.finish()
    leaves.finish()
    dust.finish()
    ground.finish()
    wear, soil = Part(g,"Near Base wear","White shade"), Part(g,"Near Base foot dirt","Damp")
    for i, F in enumerate(faces):
        block = facade((0,0),90*i,lambda h: HALF["block"])
        seat = facade((0,0),90*i,lambda h: HALF["seat"])
        runs(wear, block, rng, [rng.uniform(-1.1,1.1) for _ in range(2)], LEVEL["blockTop"], .4, .004, .06)
        runs(wear, seat, rng, [rng.uniform(-.85,.85) for _ in range(2)], LEVEL["shaftFoot"], .3, .004, .08)
        runs(wear, F, rng, [rng.choice((-1,1))*rng.uniform(half+.08,.95)], LEVEL["friezeFoot"]-.03, .9, .004, .05)
        foot, end = LEVEL["baseFoot"]+.002, HALF["block"]-.01
        flake(soil, block, [(-end,foot), (end,foot)]+[(end*(1-j/3),foot+rng.uniform(.02,.09)) for j in range(7)], .006)
    wear.finish()
    soil.finish()
    marks = Part(g,"Near Base joints","Strip")
    for i in range(4):
        F = facade((0,0),90*i,lambda h: HALF["block"])
        # One course joint and the odd hairline crack, as on the north side.
        for t0, t1 in ((-1.2,-.15), (.3,1.16)):
            h = 1.2+rng.uniform(-.01,.01)
            flake(marks, F, ((t0,h), (t1,h), (t1,h+.005), (t0,h+.005)), .009)
        t = rng.uniform(-.9,.9)
        flake(marks, F, ((t,.95), (t+.012,.95), (t+.05,1.1), (t+.043,1.1)), .009)
    marks.finish()


def pleats(part, F, t, half, h0, h1, low, high, count=4):
    """Upright flutes folded from one strip."""
    fold = [(t+half*(i/count-1), high if i%2 else low) for i in range(2*count+1)]
    part.loft([[F(u,d,h) for u, d in [(t-half,-.03)]+fold+[(t+half,-.03)]] for h in (h0,h1)])


def rosette(part, F, t, h, r):
    """Twelve plain petals round a button, on a pattern of our own."""
    def circle(size, d, lift=0.):
        return [F(t+size[i%2]*cos(tau*i/24), d+lift*(i%2), h+size[i%2]*sin(tau*i/24)) for i in range(24)]
    part.loft([circle((r*.92,r),.008,.02), [F(t,.034,h)]])
    part.loft([[F(t+s*cos(tau*i/6),d,h+s*sin(tau*i/6)) for i in range(6)] for s, d in ((r*.3,0), (r*.18,.05))])


def shaft(h):
    return between(HALF["shaftFoot"], HALF["shoulder"],
                   (h-LEVEL["shaftFoot"])/(LEVEL["shoulder"]-LEVEL["shaftFoot"]))


def obelisk():
    g = collection("03 | Shaft and finial")
    rng = random.Random(1914)
    body = Part(g,"Tapered shaft and tip","Stone")
    foot, neck = LEVEL["shaftFoot"]-.05, LEVEL["shoulder"]
    body.loft([at(square(shaft(foot)),foot), at(square(shaft(neck)),neck), [(0,0,LEVEL["apex"])]])
    body.finish()
    sides = [facade((0,0),bearing,shaft) for bearing in (0,90,180,270)]
    lines = Part(g,"Near Shaft joints","Joint")
    for z in PLAN["shaftJoints"]:
        lines.stack(square, (shaft(z-.006)+.005,z-.006), (shaft(z+.006)+.005,z+.006))
    lines.finish()
    # The stone is grained in level bands, thin and close in tone.
    dark = Part(g,"Near Shaft dark grain","Stone dark")
    pale = Part(g,"Near Shaft pale grain","Stone light")
    levels = [LEVEL["shaftFoot"]+.05,*PLAN["shaftJoints"],PLAN["medallion"]["foot"]-.3]
    for F in sides:
        for low, high in zip(levels,levels[1:]):
            h, i = low+rng.uniform(.06,.2), 0
            while h < high-.1:
                w, thick = shaft(h)-.012, rng.uniform(.015,.04)
                a, b = (-w, rng.uniform(-.2,1)*w) if i % 2 else (rng.uniform(-1,.2)*w, w)
                flake(pale if rng.random() < .4 else dark, F, ((a,h-thick*.4), (b,h-thick), (b,h+thick*.5), (a,h+thick)), .004)
                h, i = h+thick+rng.uniform(.15,.6), i+1

    spec = PLAN["medallion"]
    middle, tall, wide = spec["centre"], spec["halfHeight"], spec["halfWidth"]
    def oval(trim):
        return [((wide-trim)*cos(tau*i/16), middle+(tall-trim)*sin(tau*i/16)) for i in range(16)]
    medal = Part(g,"Mid Plain oval medallions","Stone")
    shield = Part(g,"Mid Medallion shields","Shield")
    rust = Part(g,"Near Shaft rust","Rust")
    bars = Part(g,"Near Medallion ribs and crest","Stone light")
    top, low, foot = neck-.29, middle-.33, spec["foot"]
    for face in spec["faces"]:
        F = sides[{"north":0,"south":2}[face]]
        # Shield behind the oval, drawn down to a point.
        shape(shield, F, ((0,foot), (.12,foot+.14), (.25,foot+.45), (.31,low), (.31,top), (.17,top+.06), (0,top+.09),
                         (-.17,top+.06), (-.31,top), (-.31,low), (-.25,foot+.45), (-.12,foot+.14)), .05)
        medal.loft([[F(t,d,h) for t, h in oval(trim)] for trim, d in ((-.01,.03), (.012,.095), (.05,.04))], loop=True)
        shape(medal, F, oval(.03), .066)
        # Lump over the oval. It rises just past the shoulder.
        shape(medal, F, ((-.24,top+.02), (.24,top+.02), (.2,top+.14), (.09,top+.24), (0,neck+.05), (-.09,top+.24), (-.2,top+.14)), .1)
        for s in (-1,1):
            panel(medal, F, *sorted((s*.31,s*.4)), low, top, .06)
            # Ribs wrap the bar like cord.
            folds = [(between(low,top,i/10),.09 if i%2 else .062-.0004*(i-5)**2/4) for i in range(11)]
            bars.loft([[F(t,d,h) for h, d in [(low,.03)]+folds+[(top,.03)]] for t in sorted((s*.305,s*.41))])
        shape(bars, F, ((-.1,top+.06), (.1,top+.06), (.06,top+.2), (-.06,top+.2)), .125)
        # Rain washes the stone below the point. On the south side it has left one long rusty run.
        if face == "north":
            flake(pale, F, ((-.16,foot-.07), (0,foot-.1), (.17,foot-.05), (.15,foot-.38), (.04,foot-.62), (-.11,foot-.45)), .0145)
        else:
            flake(rust, F, ((-.14,foot-.03), (0,foot-.02), (.13,foot-.04), (.18,foot-.6), (.13,foot-1.5), (.15,foot-2.2), (.05,foot-3.05), (-.02,foot-2.4), (-.1,foot-2.7), (-.17,foot-1.3), (-.12,foot-.7)), .0145)
    for part in (medal,):
        part.finish(40)
    for part in (shield,bars,rust,dark,pale):
        part.finish()
    # Two old repairs on the north side, paler than the stone round them.
    scars = Part(g,"Near Shaft repairs","Joint")
    for h, c, w in ((13.53,.03,.5), (10.37,.0,.42)):
        for i in range(4):
            flake(scars, sides[0], blob(rng,(c+(i-1.5)*w/4,h+rng.uniform(-.03,.03)),w/6,7,.6), .0145)
    scars.finish()
    cockerel(g)


def limb(part, spine, n=6, y=0.):
    """Rounded form along an upright path of (x, z, half height, half depth)."""
    rings = []
    for i, (x, z, a, b) in enumerate(spine):
        if not a:
            rings.append([(x,y,z)])
            continue
        p, q = spine[max(i-1,0)], spine[min(i+1,len(spine)-1)]
        u, v = q[0]-p[0], q[1]-p[1]
        m = hypot(u, v)
        rings.append([(x-v/m*a*cos(tau*k/n), y+b*sin(tau*k/n), z+u/m*a*cos(tau*k/n)) for k in range(n)])
    part.loft(rings)


def cockerel(g):
    """Our own cockerel shape. It faces west, with no feathers or face drawn."""
    apex, size = LEVEL["apex"], HEIGHT-LEVEL["apex"]
    def scaled(spine):
        return [(x*size, apex+z*size, a*size, b*size) for x, z, a, b in spine]
    bird = Part(g,"Plain cockerel finial","Bronze")
    limb(bird, scaled([(.25,.55,.045,.04), (.15,.5,.12,.09), (.02,.465,.165,.125), (-.1,.53,.15,.115), (-.115,.66,.1,.085),
                       (-.07,.78,.062,.055), (-.045,.865,.052,.046), (-.045,.925,.045,.04), (-.045,.955,0,0)]))
    limb(bird, scaled([(.19,.53,.07,.05), (.26,.67,.085,.05), (.36,.735,.085,.045), (.46,.7,.07,.04), (.53,.59,.05,.03), (.55,.44,0,0)]))
    for y in (-.05,.05):
        limb(bird, scaled([(-.005,-.09,.03,.03), (.015,.14,.026,.026), (.05,.36,.055,.045)]), 4, y*size)
    comb = [(-.1,.925), (-.02,.9), (.015,.95), (.01,1.), (-.03,.975), (-.06,.99), (-.095,.965)]
    bird.loft([[(x*size,y,apex+z*size) for x, z in comb] for y in (-.014,.014)])
    limb(bird, scaled([(-.075,.895,.024,.024), (-.155,.885,0,0)]), 4)
    bird.finish(50)
    plumes = Part(g,"Near Cockerel wings and tail","Bronze")
    limb(plumes, scaled([(.22,.56,.05,.035), (.32,.625,.05,.035), (.4,.56,.036,.025), (.385,.4,0,0)]))
    limb(plumes, scaled([(.2,.6,.05,.025), (.3,.8,.04,.03), (.42,.8,.04,.03), (.52,.7,.03,.02), (.565,.55,0,0)]))
    for s in (-1,1):
        wing = [(-.09,.6), (-.08,.49), (.04,.42), (.17,.45), (.25,.54), (.1,.59)]
        plumes.loft([[((x*k+.04*(1-k))*size, s*d*size, apex+(z*k+.52*(1-k))*size) for x, z in wing] for k, d in ((1,.06),(1,.122),(.6,.142))])
    plumes.finish(50)


def stand(centre, bearing):
    """Plan frame of one pedestal. x runs across its front, y toward its front."""
    a = radians(bearing)
    def turn(points):
        return [(centre[0]+x*cos(a)+y*sin(a), centre[1]-x*sin(a)+y*cos(a)) for x, y in points]
    return turn


# One plain bust stands on all five, in five different coats and without a face.
# Heights and widths are fractions of the marker size. The chest is a front
# outline carried back in rounded steps, with sloping shoulders.
CHEST = [(.13,.13), (.23,.18), (.35,.27), (.45,.36), (.5,.44), (.465,.51), (.35,.575), (.21,.63), (.1,.68)]
DEPTHS = [(-.24,.68), (-.13,1.), (.16,.97), (.27,.6)]
WAIST = .4
# Half width, half depth, height and how far forward it sits.
HEAD = [(.09,.1,.6,-.02), (.08,.095,.715,-.01), (.1,.14,.745,.03), (.13,.17,.82,.02), (.13,.18,.9,.0), (.09,.13,.965,-.01), (0,0,.99,0)]
# Four-sided core for the distant view, at least 1 cm inside the full form.
CORE = [(.13,.13,-.175,0), (.13,.13,.17,0), (.28,.17,.3,0), (.38,.16,.47,0), (.05,.06,.64,0), (.075,.1,.86,.01), (0,0,.965,0)]
# What each of the five wears, and how much of the marker width the shoulders take.
WORN = {"sosa": (("lapels",),1.), "boyer": (("lapels","cape","arm"),.8), "lesseps": (("lapels","buttons"),1.),
        "reclus": (("buttons","cloth"),.84), "wyse": (("tails",),1.)}


def upright(part, turn, z, size, profile, n):
    wide, tall = size
    part.loft([at(turn([(x*wide*cos(tau*(i+.5)/n)*k, (o+y*sin(tau*(i+.5)/n)*k)*wide) for i in range(n)] if x else [(0,o*wide)]),z+h*tall)
               for x, y, h, o in profile for k in (1 if n > 4 else sqrt(2),)])


def bust(part, turn, z, size, broad):
    wide, tall = size
    outline = [(-x,h) for x, h in CHEST[::-1]]+CHEST
    part.loft([[(*turn([(x*k*wide*broad,y*wide)])[0], z+(WAIST+(h-WAIST)*k)*tall) for x, h in outline] for y, k in DEPTHS])
    upright(part, turn, z, size, HEAD, 8)


def swell(x, h):
    """How far the chest stands forward at a point of its front."""
    u, v, k = abs(x), h-WAIST, 1.
    for (a,b), (c,d) in zip(CHEST,CHEST[1:]):
        b, d = b-WAIST, d-WAIST
        cross = u*(d-b)-v*(c-a)
        if cross > 1e-6 and u*b-v*a <= 1e-9 <= u*d-v*c+1e-6:
            k = cross/(a*(d-b)-b*(c-a))
    return between(.27, .16, min(1.,max(0.,k-.6)/.37))


def dress(cast, worn, turn, z, size, broad, wears):
    """Hair, nose, collar and coat of a bust. `worn` takes the faces that catch rain and light."""
    wide, tall = size
    def put(x, y, h):
        return (*turn([(x*wide,y*wide)])[0], z+h*tall)
    def patch(part, points, proud=.035):
        """Thin cloth on the chest, from (across, up) points."""
        n = len(points)
        part.loft([[put(x*broad,swell(x,h)+proud,h) for x, h in points],
                   [put(sum(x for x, _ in points)/n*broad, .1, sum(h for _, h in points)/n)]])
    def around(steps, a0, a1, rx, ry, h, lean=0.):
        return [(rx*cos(a), ry*sin(a), h-lean*sin(a)) for a in (radians(between(a0,a1,i/steps)) for i in range(steps+1))]
    # Hair lies over the back and the top of the head and leaves the brow free.
    turns = [tau*(i+.5)/8 for i in range(8)]
    worn.loft([[put(.142*cos(a),.19*sin(a)-.008,.92 if sin(a) > .3 else .83 if sin(a) > -.5 else .77) for a in turns],
               [put(.098*cos(a),.138*sin(a)-.012,.975) for a in turns], [put(0,-.01,1.002)]])
    cast.loft([[put(x,y,h) for x, h in ((-.026,.8),(.026,.8),(0,.885))] for y in (.14,.215)])
    # Standing collar, open at the throat.
    rims = [around(5,125,415,rx,ry,h,lean) for rx, ry, h, lean in ((.095,.11,.6,.0), (.09,.105,.7,.03), (.115,.13,.695,.03), (.15,.16,.6,.0))]
    cast.loft([[put(*r[i]) for r in rims] for i in range(6)])
    for s in (-1,1):
        def side(*points):
            return [(s*x,h) for x, h in points]
        worn.loft([[put(s*x*broad,y,h+d) for y, d in ((-.12,.012), (.13,.012), (0,-.03))] for x, h in CHEST[4:8]])
        if "lapels" in wears:
            patch(worn, side((.01,.27), (.05,.45), (.09,.64), (.17,.62), (.3,.49), (.21,.475), (.24,.44)))
        if "tails" in wears:
            patch(worn, side((.08,.64), (.17,.62), (.26,.47), (.2,.33), (.07,.2), (.11,.36), (.16,.47)))
        if "buttons" in wears:
            for h in (.24,.32,.4):
                patch(worn, side((.07,h-.012), (.1,h-.012), (.1,h+.012), (.07,h+.012)))
        if "cloth" in wears:
            # A short cape hangs open from the shoulders, under stiff shoulder straps.
            cast.loft([[put(s*x,y,h) for x, h in ((.2,.61), (.36,.57), (.48,.47), (.55,.24), (.4,.2), (.31,.42))] for y in (-.17,.21)])
            worn.loft([[put(s*x,y,h+d) for x, y, h in ((.2,-.08,.62), (.2,.09,.62), (.41,.1,.55), (.41,-.09,.55))] for d in (0,.03)])
    if "cape" in wears:
        half = [(.13,.655), (.3,.615), (.44,.54), (.51,.41), (.48,.27), (.33,.15)]
        cast.loft([[put(x,y,h) for x, h in half+[(-x,h) for x, h in half[::-1]]] for y in (-.2,-.02)])
    if "arm" in wears:
        # One forearm lies across the chest with the hand on the lapel.
        path = [(-.42,.02,.36,.1), (-.37,.26,.25,.1), (-.05,.35,.32,.075), (.08,.33,.385,.06)]
        cast.loft([[put(x,y+r*cos(t),h+r*sin(t)) for t in (tau*i/6 for i in range(6))] for x, y, h, r in path])
        worn.loft([[put(x,y+.045*cos(t),h+.05*sin(t)) for t in (tau*i/5 for i in range(5))] for x, y, h in ((.07,.345,.38), (.19,.32,.45))])


def notched(t, h0, h1, cut):
    """Frame outline with its corners cut in."""
    return [(-t+cut,h0), (t-cut,h0), (t,h0+cut), (t,h1-cut), (t-cut,h1), (-t+cut,h1), (-t,h1-cut), (-t,h0+cut)]


def pedestals():
    g = collection("04 | Pedestals and markers")
    rng, soot = random.Random(1880), random.Random(1881)
    for key, spec in PLAN["busts"].items():
        title, tall, centre = key.capitalize(), spec.get("tall"), spec["at"]
        turn = stand(centre, spec["bearing"])
        def block(s):
            return turn(square(s))
        def stain(s):
            return turn([(x*soot.uniform(.95,1.02), y*soot.uniform(.95,1.02)) for x, y in ((-s,-s),(0,-s),(s,-s),(s,0),(s,s),(0,s),(-s,s),(-s,0))])
        size = PLAN["tallPedestal" if tall else "pedestal"]
        foot, top, plate = size["foot"]/2, BAND+size["height"], size["plate"]/2
        body = Part(g,title+" pedestal","Marble")
        trim = Part(g,"Mid "+title+" mouldings and cap","Marble")
        cast = Part(g,"Mid "+title+" bronze plate","Verdigris")
        lines = Part(g,"Near "+title+" shaft frames","Marble")
        veins = Part(g,"Near "+title+" veins and joints","Vein")
        green = Part(g,"Near "+title+" bronze runs","Verdigris pale")
        z = BAND
        # Dirt fades out in three steps round the foot.
        for tier, tone, wide, proud in (("Near ","Damp",.12,.004), ("Mid ","Damp dark",.075,.01), ("Near ","Grime",.04,.016)):
            dirt = Part(g,tier+title+" foot "+tone.lower(),tone)
            mark(dirt, stain(foot+wide), z, proud)
            dirt.finish()
        cap = top-size["plateHigh"]
        cast.stack(block, (plate,cap-.02), (plate,top))
        if tall:
            low, high = size["shaftFoot"]/2, size["shaftTop"]/2
            slope = lambda h: between(low,high,(h-z-.17)/(cap-z-.17))
            body.stack(block, (foot,z-.04), (foot,z+.16), (low,z+.17), (high,cap))
            trim.stack(block, (foot+.012,z-.03), (foot+.012,z+.15), (foot-.01,z+.175), (low-.02,z+.185))
            grain = ((z+.5,z+1.1), (z+1.2,z+1.9), (z+1.5,z+2.2))
        else:
            half, step, lip = size["shaft"]/2, size["step"]/2, size["cap"]/2
            slope = lambda h: half
            body.stack(block, (foot,z-.04), (foot,z+.18))
            body.stack(block, (step-.012,z+.15), (step-.012,z+.4))
            body.stack(block, (half,z+.35), (half,cap-.05))
            trim.stack(block, (foot+.011,z-.03), (foot+.011,z+.16), (foot-.015,z+.195), (step,z+.2), (step,z+.4),
                       (step-.02,z+.425), (half+.03,z+.445), (half+.025,z+.47), (half-.02,z+.475))
            trim.stack(block, (half-.02,cap-.225), (half+.02,cap-.215), (half+.02,cap-.19), (half-.02,cap-.18))
            trim.stack(block, (half-.02,cap-.115), (half+.012,cap-.105), (half+.03,cap-.075), (lip-.015,cap-.04), (lip,cap-.03), (lip,cap))
            grain = ((z+.55,z+.95), (z+.8,z+1.3))
        for quarter in range(4):
            F = facade(centre, spec["bearing"]+90*quarter, slope)
            under = facade(centre, spec["bearing"]+90*quarter, lambda h: foot+.011)
            # No one looks closely at the side that faces the obelisk.
            if not tall and quarter != 2:
                lines.loft([[F(t,d,h) for t, h in notched(half-w,z+.48+w,cap-.22-w,.045)] for w, d in ((.028,-.02), (.036,.009), (.046,-.02))], loop=True)
            for a, b in grain[quarter%2:]:
                t = rng.uniform(-.6,.5)*slope(b)
                u = min(t+rng.uniform(.1,.3)*size["foot"], slope(b)-.03)
                flake(veins, F, ((t,a), (t+.006,a), ((t+u)/2+.05,(a+b)/2), (u,b), (u-.005,b), ((t+u)/2+.036,(a+b)/2)), .004)
            # Joint under the foot block.
            flake(veins, under, ((-foot,z-.01), (foot,z-.01), (foot,z+.012), (-foot,z+.012)), .004)
            runs(green, F if tall else facade(centre, spec["bearing"]+90*quarter, lambda h: size["cap"]/2), rng,
                 [rng.uniform(-.8,.8)*plate for _ in range(1+quarter%2)], cap-.002, .7 if tall else .035, .0085, .03)
        # The tall pedestal has no shaft frames.
        for part in (body,trim,cast,veins,green) if tall else (body,trim,cast,lines,veins,green):
            part.finish()
        core = Part(g,title+" marker core","Bronze")
        upright(core, turn, top, spec["marker"], CORE, 4)
        core.finish()
        form = Part(g,"Mid "+title+" plain marker","Bronze")
        # A square post carries the chest.
        n = spec["marker"][0]*.23
        form.stack(lambda s: turn(square(s)), (n,top-.02), (n,top+.17*spec["marker"][1]))
        wears, broad = WORN[key]
        bust(form, turn, top, spec["marker"], broad)
        form.finish(50)
        cast, worn = Part(g,"Near "+title+" coat","Bronze"), Part(g,"Near "+title+" worn edges","Bronze worn")
        dress(cast, worn, turn, top, spec["marker"], broad, wears)
        cast.finish(55)
        worn.finish(55)


def triangles(objects):
    # Account for the normal splits and vertex reordering of the GLB.
    result = Counter()
    for obj in objects:
        mesh = obj.data
        world = [tuple(round(c,4) for c in obj.matrix_world @ v.co) for v in mesh.vertices]
        mesh.calc_loop_triangles()
        for triangle in mesh.loop_triangles:
            result[tuple(sorted(world[i] for i in triangle.vertices))] += 1
    return result


def signature(objects):
    """World bounds and tessellated surface invariants after Blender load."""
    count, area = 0, 0.
    bounds = [Vector((1e6,)*3), Vector((-1e6,)*3)]
    for obj in objects:
        mesh = obj.data
        mesh.calc_loop_triangles()
        world = [obj.matrix_world @ v.co for v in mesh.vertices]
        for point in world:
            for axis in range(3):
                bounds[0][axis] = min(bounds[0][axis],point[axis])
                bounds[1][axis] = max(bounds[1][axis],point[axis])
        for tri in mesh.loop_triangles:
            a,b,c = [world[i] for i in tri.vertices]
            size = (b-a).cross(c-a).length/2
            assert size > 1e-7, (obj.name, size)
            area += size
            count += 1
    return count, area, tuple(bounds[0])+tuple(bounds[1])


def batch_mesh(objects, batch):
    # Bake only the viewer copy. The saved .blend retains editable objects,
    # their own local origins, named collections, materials and polygon faces.
    # Every object carries the same turn, so the local corner normals turn too.
    verts, faces, colors, normals = [], [], [], []
    for obj in objects:
        mesh = obj.data
        start = len(verts)
        mesh.calc_loop_triangles()
        normals.extend(tuple(SPIN @ mesh.corner_normals[i].vector) for tri in mesh.loop_triangles for i in tri.loops)
        verts.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        faces.extend(tuple(start+i for i in tri.vertices) for tri in mesh.loop_triangles)
        colors.extend([tuple(mesh.materials[0].diffuse_color)]*len(mesh.vertices))
    mesh = bpy.data.meshes.new(batch)
    mesh.from_pydata(verts, [], faces, shade_flat=False)
    mesh.normals_split_custom_set(normals)
    mesh.update()
    color = mesh.color_attributes.new(name="Finish",type="BYTE_COLOR",domain="POINT")
    for item, rgba in zip(color.data,colors):
        item.color = rgba
    mat = paint(NAME+" | "+batch, (1,1,1,1), batch)
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(batch,mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def export(objects, path):
    bpy.ops.object.select_all(action="DESELECT")
    for batch in FINISHES:
        batch_mesh([o for o in objects if o.data.materials[0]["finish"] == batch], batch)
    check_active()
    result = bpy.ops.export_scene.gltf(
        filepath=str(path), export_format="GLB", use_selection=True,
        export_yup=True, export_normals=True, export_texcoords=False,
        export_vertex_color="ACTIVE", export_animations=False, export_extras=False,
        export_copyright="Plan data © OpenStreetMap contributors, ODbL 1.0. Credits and licences in plazafrancia.sources.json.")
    assert result == {"FINISHED"}


def scrub(path):
    # Inactive UI spaces may retain a filename or account name outside
    # their currently visible string. Blank only the matching field bytes.
    data = path.read_bytes()
    cleaned = data
    for pattern in (bytes(Path.home()), Path.home().name.encode()):
        if len(pattern)>3:
            cleaned = cleaned.replace(pattern, b"_" * len(pattern))
    if data != cleaned:
        path.write_bytes(cleaned)


def main():
    check_active()
    print("Blender", bpy.app.version_string, "background", bpy.app.background)
    setup()
    floor()
    base()
    obelisk()
    pedestals()
    bpy.context.view_layer.update()
    blend = HERE/"plazafrancia.blend"
    glb = HERE/"plazafrancia.glb"
    check_active()
    bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=False)
    # Factory workspaces can serialize the home folder in a dormant file
    # browser. Clear only that exact, NUL-terminated default directory in
    # the uncompressed file, preserving the length of its fixed-size field.
    data = blend.read_bytes()
    home = bytes(Path.home()) + b"\0"
    if home in data:
        blend.write_bytes(data.replace(home, b"//".ljust(len(home), b"\0")))
    scrub(blend)
    bpy.ops.wm.open_mainfile(filepath=str(blend), load_ui=False, use_scripts=False)
    objects = list(bpy.context.scene.objects)
    assert len(bpy.data.collections)==4 and len(objects)>25
    assert bpy.context.scene.unit_settings.scale_length == 1
    assert not bpy.data.images
    for obj in objects:
        assert obj.type=="MESH" and len(obj.data.materials)==1
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        assert all(e.is_manifold for e in bm.edges), obj.name
        assert bm.calc_volume(signed=True) > 0, obj.name
        bm.free()
    for m in bpy.data.materials:
        color = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        assert not color.is_linked and tuple(color.default_value)==tuple(m.diffuse_color)
    far = [o for o in objects if not o.name.startswith(("Near ","Mid "))]
    mid = [o for o in objects if not o.name.startswith("Near ")]
    # native_lod.py stores the two lighter levels in whole centimetres.
    for corners in triangles(mid):
        assert len({tuple(round(c*100) for c in p) for p in corners}) == 3, corners
    levels = [signature(tier) for tier in (far,mid,objects)]
    counts = [count for count, _, _ in levels]
    print("Far / mid / full triangles", *counts)
    assert counts[0] < counts[1] < counts[2]
    assert all(n < most for n, most in zip(counts,(1300,5300,14000)))
    # The distant level keeps the full outline and the full height.
    original = levels[2]
    for _, _, box in levels:
        assert max(abs(a-b) for a,b in zip(box,original[2])) < .001
    expected = triangles(objects)
    palette = [tuple(m.diffuse_color) for m in bpy.data.materials]
    print("Native objects", len(objects), "materials", len(bpy.data.materials), original)
    assert abs(original[2][2]) < .0001 and abs(original[2][5]-HEIGHT)<.0001
    export(objects,glb)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    baked = [o for o in bpy.context.scene.objects if o.type=="MESH"]
    assert len(baked)==len(FINISHES)==4 and all(len(o.data.color_attributes)==1 for o in baked)
    final = signature(baked)
    print("GLB reimport",final)
    assert original[0]==final[0]
    assert expected==triangles(baked)
    swatches = {tuple(item.color) for o in baked for item in o.data.color_attributes[0].data}
    assert len(swatches)==len(palette)
    for color in palette:
        assert any(max(abs(a-b) for a,b in zip(color,s))<.005 for s in swatches)
    assert abs(original[1]-final[1]) < .01
    assert max(abs(a-b) for a,b in zip(original[2],final[2])) < .0001
    assert not (HERE/"plazafrancia.blend1").exists()
    for file in (blend,glb):
        data = file.read_bytes()
        for field in (b"/Users/",b"/home/",b"/private/tmp/",bytes(Path.home()),Path.home().name.encode()):
            assert field not in data, "Check native path metadata"
    print("Verified",NAME)


if __name__ == "__main__":
    main()
