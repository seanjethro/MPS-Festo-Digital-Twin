"""Builds station1.glb for the Festo distribution station simulation.

Units are mm, x right, y back, z up. Origin: centre of the table's top face.
Bought parts use published sizes, positions come from photo triangulation.
Every number's origin is recorded in dimensions.json.

  python build_model.py [texdir]   photo crops come from textures/ by default
"""
import math
import sys
from pathlib import Path

import build123d as b
import numpy as np
import trimesh
from PIL import Image, ImageDraw, ImageFont
from trimesh.visual.material import PBRMaterial

HERE = Path(__file__).parent
TEX = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "textures"

# ---- Published sizes -------------------------------------------------------
PLATE_W, PLATE_D, TROLLEY_H, SLOT = 350, 700, 750, 50
PIECE_D, PIECE_H = 40, {"red": 25, "silver": 25, "black": 22.5}
STROKE = 80                                        # DSNU-8-80
DSNU = dict(barrel=9.3, head=15, l2=46 + 80, g=10, rod=4, wf=16)
DSR = dict(b3=78, h1=27, h3=56.5, l5=22.5, l2=29, l1=75.8, d1=10, d3=24)
CPV = dict(w=60, d=71, h=52.8)                     # CPV10, three valves (L1, L4, L5)
FRL = dict(knob=31, body=39, w=76, block=40, total=193)
PLC = dict(w=150, d=86, h=90)                      # FX3U-32M, checked against v3/references STEP file

# ---- Positions from photos (estimates) -------------------------------------
MAG_X, STACK_Y, PICK_Y, FLOOR = -93, 85, 19, 36   # floor from video frames at 28 s and 30.3 s
BOSS = 6                                           # centre of a workpiece sits this far below its rim
PIVOT = (77, 48, 78)
RADIUS = PIVOT[0] - MAG_X
TIP_DROP = PIVOT[2] - (FLOOR + 25 - BOSS)
FRL_X, FRL_Y, FRL_TOP = 100, 188, 226


def mat(name, rgb, metal, rough, alpha=1.0, tex=None):
    kw = dict(name=name, metallicFactor=metal, roughnessFactor=rough)
    lin = [(c / 255 / 12.92 if c <= 10 else ((c / 255 + .055) / 1.055) ** 2.4) for c in rgb]
    kw["baseColorFactor"] = [*lin, alpha]           # glTF factors are linear, rgb is sRGB
    if alpha < 1:
        kw["alphaMode"] = "BLEND"
    if tex is not None:
        kw["baseColorTexture"] = tex
        kw["baseColorFactor"] = [1.0, 1.0, 1.0, 1.0]
    return PBRMaterial(**kw)


M = {
    "aluminium": mat("aluminium", (196, 199, 202), 0.75, 0.42),
    "steel": mat("steel", (170, 171, 170), 0.9, 0.34),
    "zinc": mat("zinc", (160, 157, 150), 0.72, 0.46),
    "plastic": mat("plastic", (46, 45, 48), 0.0, 0.62),
    "pcb": mat("pcb", (30, 88, 46), 0.0, 0.6),
    "terminal": mat("terminal", (66, 142, 72), 0.0, 0.5),
    "led": mat("led", (150, 235, 90), 0.0, 0.4),
    "cable": mat("cable", (150, 150, 152), 0.0, 0.6),
    "cup_blue": mat("cup_blue", (60, 140, 205), 0.0, 0.4),
    "black": mat("black", (24, 25, 27), 0.0, 0.55),
    "cap": mat("cap", (38, 39, 42), 0.0, 0.7),
    "cream": mat("cream", (222, 216, 198), 0.0, 0.6),
    "duct": mat("duct", (116, 116, 113), 0.0, 0.6),
    "rail": mat("rail", (196, 176, 118), 0.7, 0.42),
    "blue": mat("blue", (10, 124, 206), 0.0, 0.38),
    "red": mat("red", (204, 28, 32), 0.0, 0.36),
    "silver": mat("silver", (205, 208, 212), 0.85, 0.3),
    "piece_black": mat("piece_black", (30, 31, 34), 0.0, 0.4),
    "green": mat("green", (52, 142, 66), 0.0, 0.55),
    "sensor": mat("sensor", (196, 199, 201), 0.1, 0.5),
    "white": mat("white", (236, 236, 230), 0.0, 0.5),
    "glass": mat("glass", (214, 228, 224), 0.0, 0.34, 0.42),
}

scene = trimesh.Scene()
scene.graph.update(frame_to="station", frame_from="world",
                   matrix=np.array([[.001, 0, 0, 0], [0, 0, .001, 0],
                                    [0, -.001, 0, 0], [0, 0, 0, 1.]]))


def group(name, parent="station", at=(0, 0, 0)):
    m = np.eye(4)
    m[:3, 3] = at
    scene.graph.update(frame_to=name, frame_from=parent, matrix=m)


def to_mesh(shape, tol=0.12):
    """Tessellate face by face so CAD edges stay crisp and curves stay smooth."""
    V, F, N, off = [], [], [], 0
    size = max(shape.bounding_box().size)
    ang = (.2 if size > 60 else .28 if size > 25 else .42)
    shape.mesh(tol, ang)
    for face in shape.faces():
        v, f = face.tessellate(tol, ang)
        if not f:
            skipped.append(face.area)               # reported at the end
            continue
        v = np.array([tuple(p) for p in v])
        f = np.array(f)
        m = trimesh.Trimesh(v, f, process=False)
        n = np.zeros_like(v)
        for k in range(3):
            np.add.at(n, f[:, k], m.face_normals * m.area_faces[:, None])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        V.append(v); F.append(f + off); N.append(n)
        off += len(v)
    return trimesh.Trimesh(np.vstack(V), np.vstack(F),
                           vertex_normals=np.vstack(N), process=False)


pending = {}
skipped = []                                        # areas of faces that would not mesh


def add(shape, material, parent, at=(0, 0, 0)):
    """Queue a solid. Solids sharing parent and material become one draw call."""
    pending.setdefault((parent, material), []).append(
        to_mesh(shape.moved(b.Location(at))))


def flush():
    for (parent, material), ms in pending.items():
        off, V, F, N = 0, [], [], []
        for m in ms:
            V.append(m.vertices); F.append(m.faces + off); N.append(m.vertex_normals)
            off += len(m.vertices)
        mesh = trimesh.Trimesh(np.vstack(V), np.vstack(F),
                               vertex_normals=np.vstack(N), process=False)
        mesh.visual = trimesh.visual.TextureVisuals(material=M[material])
        name = f"{parent}__{material}"
        scene.add_geometry(mesh, node_name=name, geom_name=name, parent_node_name=parent)


def decal(name, corners, parent, img=None):
    """Picture on a quad. Corners: top-left, top-right, bottom-right, bottom-left."""
    if img is None:
        img = Image.open(TEX / f"{name}.png").convert("RGB")
    v = np.array(corners, float)
    mesh = trimesh.Trimesh(v, [[0, 3, 2], [0, 2, 1]], process=False)
    mesh.visual = trimesh.visual.TextureVisuals(
        uv=np.array([[0, 1], [1, 1], [1, 0], [0, 0]]),
        material=mat(f"photo_{name}", (255, 255, 255), 0.0, 0.6, tex=img))
    if img.mode == "RGBA":
        mesh.visual.material.alphaMode = "BLEND"
    scene.add_geometry(mesh, node_name=f"{parent}__photo_{name}",
                       geom_name=f"photo_{name}", parent_node_name=parent)


def box(x0, x1, y0, y1, z0, z1, r=0.0):
    s = b.Box(x1 - x0, y1 - y0, z1 - z0)
    if r:
        s = b.fillet(s.edges(), r)
    return s.moved(b.Location(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def cyl(d, p, axis, length, r=0.0):
    """Cylinder starting at p, running along axis."""
    s = b.Cylinder(d / 2, length, align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN))
    if r:                                           # small parts: a bevel is far lighter
        s = b.fillet(s.edges(), r) if d >= 30 else b.chamfer(s.edges(), r * .7)
    return b.Plane(origin=p, z_dir=axis).location * s


def screw(x, y, z, axis=(0, 0, 1), d=8.5):
    add(cyl(d, (x, y, z), axis, 4, .5), "steel", "frame")


# ==== Table, trolley and console ============================================
group("frame")
plate = box(-170, 170, -350, 350, -30, 0)
for i in range(14):
    y = 325 - SLOT * i
    plate -= box(-171, 171, y - 4, y + 4, -14, 1)
    plate -= box(-171, 171, y - 8, y + 8, -14, -5)
for y in range(-300, 301, SLOT):                    # shallow extrusion lines
    for dy in (-11, 11):
        plate -= box(-171, 171, y + dy - .5, y + dy + .5, -.7, 1)
add(plate, "aluminium", "frame")
for s in (-1, 1):
    add(box(*sorted((s * 170, s * 175)), -350, 350, -30, -.4), "cap", "frame")

logo = Image.new("RGBA", (256, 72), (0, 84, 160, 0))
ImageDraw.Draw(logo).text((128, 36), "FESTO", (0, 84, 160, 255), ImageFont.load_default(58), anchor="mm", stroke_width=3)
decal("logo", [(0, 257, .15), (46, 257, .15), (46, 244, .15), (0, 244, .15)], "frame", logo)

ZB = -TROLLEY_H                                     # floor, below the table's top
top, low = -30, ZB + 78
add(box(-172, -156, -318, 330, low, top, 1.2), "cream", "frame")
add(box(156, 172, -318, 330, low, top, 1.2), "cream", "frame")
add(box(-156, 156, 314, 330, low, top), "cream", "frame")
add(box(-156, 156, -318, 314, low, low + 16), "cream", "frame")
add(box(-156, 156, -318, -302, top - 38, top), "cream", "frame")
for x in (-140, 140):
    for y in (-275, 285):
        add(cyl(50, (x - 11, y, ZB + 25), (1, 0, 0), 22, 3), "cap", "frame")
        add(box(x - 15, x - 12, y - 14, y + 18, ZB + 22, low), "steel", "frame")
        add(box(x + 12, x + 15, y - 14, y + 18, ZB + 22, low), "steel", "frame")
        add(box(x - 22, x + 22, y - 22, y + 22, low - 4, low), "steel", "frame")

group("console")
tilt, ph = math.radians(16), 150
pt, pb = (-352, -66), (-352 + ph * math.sin(tilt), -66 - ph * math.cos(tilt))
prof = b.Polyline((0, pt[0], pt[1]), (0, pb[0], pb[1]), (0, -296, pb[1]),
                  (0, -296, pt[1]), close=True)
add(b.extrude(b.make_face(prof), 166, both=True), "cream", "console")
for s in (-1, 1):
    add(box(s * 169 - 2.5, s * 169 + 2.5, -358, -300, pb[1] - 3, pt[1] + 3, 1), "cream", "console")
n = np.array([0, -math.cos(tilt), -math.sin(tilt)]) * .5
P = lambda x, e: np.array([x, *e]) + n
decal("panel", [P(-166, pt), P(166, pt), P(166, pb), P(-166, pb)], "console")

# ==== Cable ducts, DIN rail and cable hole ===================================
for y0 in (-142, -341):
    add(box(-170, 175, y0 + 1.5, y0 + 28.5, 36, 40, 1), "duct", "frame")
    teeth = b.Part() + [box(x, x + 7, yy, yy + 1.6, 2, 36.4)
                        for x in range(-170, 172, 11) for yy in (y0 + 2, y0 + 26.4)]
    add(teeth, "duct", "frame")
    add(box(-170, 175, y0 + 2, y0 + 28, 0, 6), "duct", "frame")
rail = box(-165, 168, -257.5, -222.5, 0, 1.5) + box(-165, 168, -257.5, -252, 0, 7.5) \
    + box(-165, 168, -228, -222.5, 0, 7.5)
add(rail, "rail", "frame")
add(cyl(64, (-129, -175, 0), (0, 0, 1), 5, 1) - cyl(47, (-129, -175, -1), (0, 0, 1), 8), "black", "frame")
add(cyl(47, (-129, -175, .1), (0, 0, 1), .5), "cap", "frame")

# ==== Magazine ==============================================================
group("magazine")
x0, x1 = MAG_X - 27, MAG_X + 27
RIM = 48
body = box(x0, x1, -36, 132, 0, RIM, 1)
body -= box(MAG_X - 20.8, MAG_X + 20.8, PICK_Y, 140, FLOOR, 60) \
    + cyl(41.6, (MAG_X, PICK_Y, FLOOR), (0, 0, 1), 40)
# The front end is an open ribbed moulding: a pocket holding a ring and curved webs.
pocket = box(x0 + 2.4, x1 - 2.4, -33.6, -5, RIM - 16, RIM + 2)
webs = cyl(20, (MAG_X, -19.3, RIM - 17), (0, 0, 1), 16.4)
for a in (32, -32):
    webs += box(-30, 30, -1, 1, RIM - 17, RIM - .6).rotate(b.Axis.Z, a).moved(b.Location((MAG_X, -19.3, 0)))
webs += box(MAG_X - 1, MAG_X + 1, -34, -5, RIM - 17, RIM - .6)
webs -= cyl(15.5, (MAG_X, -19.3, 0), (0, 0, 1), 60)
body -= pocket - webs
body -= cyl(9, (MAG_X, -19.3, -1), (0, 0, 1), 60)
# The cylinder hides under the arm side of the base, so that side is cut away below.
CX, CZ, CY = MAG_X + 17, 14, -5
end = CY + DSNU["l2"]
body -= box(CX - 10, x1 + 1, -20, 140, -1, 27)
body -= box(MAG_X - 6, x1 + 1, 112, 140, 8, FLOOR + 1)   # path of the pusher link
add(body, "plastic", "magazine")
cheeks = b.Part()
for s in (-1, 1):                                  # raised guides in front of the tower
    cheeks += box(*sorted((MAG_X + s * 21, MAG_X + s * 27)), 42, 66, RIM - 2, 61, .5)
for y in (46, 53, 60):
    cheeks -= box(x0 + 2, x0 + 8, y - 2.6, y + 2.6, RIM, 62)
add(cheeks, "plastic", "magazine")
rear = box(x0, x1, 130, 249, 0, FLOOR, .5) + box(x0, x0 + 11, 130, 249, 0, RIM, .6) \
    + box(x1 - 3, x1, 130, 249, 0, RIM) + box(x0, x1, 246, 249, 0, RIM)
rear -= box(MAG_X - 6, x1 - 3, 128, 243, 4, FLOOR + 1)   # rod and link run in here
for y in (160, 190, 220):
    rear += box(x1 - 9, x1, y, y + 2.4, FLOOR + 1, RIM - 1)
add(rear, "plastic", "magazine")
housing = cyl(58, (MAG_X, STACK_Y, RIM - 1), (0, 0, 1), 119 - RIM, 1.2)
housing += box(x1 - 16, x1 + 3, STACK_Y - 11, STACK_Y + 12, 27, 104, 1)
housing += box(x0, x1, STACK_Y + 8, STACK_Y + 34, RIM - 2, 64, 1)
housing -= cyl(47.4, (MAG_X, STACK_Y, 84), (0, 0, 1), 60)
housing -= cyl(41.6, (MAG_X, STACK_Y, FLOOR), (0, 0, 1), 90)
housing -= box(MAG_X - 20.8, MAG_X + 20.8, 20, 140, FLOOR - 1, 62)
add(housing, "plastic", "magazine")
add(cyl(8, (x1 + 2, STACK_Y, 62), (1, 0, 0), 9, .6), "steel", "magazine")   # through-beam lens
add(cyl(11, (x1 + 3, STACK_Y, 62), (1, 0, 0), 4, .6), "steel", "magazine")
tube = cyl(47, (MAG_X, STACK_Y, 84), (0, 0, 1), 216, .4) - cyl(42, (MAG_X, STACK_Y, 80), (0, 0, 1), 240)
for lo, hi, a in ((140, 257, 40), (205, 280, 220)):  # viewing slots with round ends
    cut = box(-5, 5, -40, -10, lo, hi)
    for z in (lo, hi):
        cut += cyl(10, (0, -40, z), (0, 1, 0), 30)
    tube -= cut.rotate(b.Axis.Z, a).moved(b.Location((MAG_X, STACK_Y, 0)))
add(tube, "glass", "magazine")
add(box(x1 + 1, x1 + 11, 135, 243, 0, 9), "zinc", "magazine")
for y in (150, 189, 228):
    add(cyl(6.5, (x1 + 6, y, 9), (0, 0, 1), 4, .4), "steel", "magazine")

add(cyl(DSNU["barrel"], (CX, CY, CZ), (0, 1, 0), DSNU["l2"]), "steel", "magazine")
for y in (CY, end - DSNU["g"]):
    add(cyl(DSNU["head"], (CX, y, CZ), (0, 1, 0), DSNU["g"], .6), "aluminium", "magazine")
    add(cyl(8, (CX + 6, y + 5, CZ), (1, 0, 0), 7, .5), "steel", "magazine")
    add(cyl(8.6, (CX + 13, y + 5, CZ), (1, 0, 0), 4, .6), "blue", "magazine")
add(cyl(12, (CX, end, CZ), (0, 1, 0), 9), "steel", "magazine")
for y in (CY + 20, end - 36):                       # reed switches 1B1 and 1B2
    add(box(CX + 4, CX + 10, y, y + 22, CZ - 9, CZ - 3, 1), "black", "magazine")

group("pusher")                                     # shown at rest, cylinder extended
rest = PICK_Y + PIECE_D / 2 + STROKE
slab = box(MAG_X - 15.5, MAG_X + 4.5, rest + 4, 243, FLOOR + .6, FLOOR + 11, .8) \
    + box(MAG_X - 10, MAG_X + 10, rest - 8, rest + 10, FLOOR + .6, FLOOR + 17, .8)
slab -= cyl(PIECE_D + .6, (MAG_X, rest - PIECE_D / 2, FLOOR), (0, 0, 1), 40)
add(slab, "cap", "pusher")
tip = end + DSNU["wf"] + STROKE                     # end of the rod at rest
add(box(MAG_X - 5, CX + 6, tip - 9, tip, CZ - 5, CZ + 6, .6) + box(MAG_X - 5, MAG_X + 4, tip - 9, tip, CZ, FLOOR + 2),
    "cap", "pusher")
add(cyl(DSNU["rod"], (CX, end + 2, CZ), (0, 1, 0), tip - end - 4), "steel", "pusher")


# ==== Optical sensors B4 and IP_FI ==========================================
def sensor(name, x, y):
    """Black sensor behind a bent sheet bracket, as seen in the video at 9 s."""
    group(name)
    front = box(x - 15.5, x + 15.5, y - 14, y - 12, 0, 48)
    front = b.fillet(front.edges().filter_by(b.Axis.Y).group_by(b.Axis.Z)[-1], 4)
    front -= cyl(4, (x, y - 16, 30), (0, 1, 0), 6)
    add(front + box(x - 11, x + 11, y - 13, y, 46, 48) + box(x - 15.5, x + 15.5, y - 13, y + 8, 0, 2), "zinc", name)
    add(box(x - 9, x + 13, y - 12, y, 20, 45.5, 1), "black", name)
    add(cyl(7, (x + 13, y - 6, 27), (1, 0, 0), 12, 1), "black", name)
    add(cyl(8, (x + 9, y + 3, 2), (0, 0, 1), 3, .5), "steel", name)


sensor("sensor_b4", -86, -59)
sensor("sensor_ipfi", 152, -288)

# ==== Rotary drive (DSR-16-180) and stand ===================================
group("drive")
px, py, pz = PIVOT
f0 = py + 24                                        # front face of the drive body
foot = pz - DSR["h1"]
dr = box(px - DSR["b3"] / 2, px + DSR["b3"] / 2, f0, f0 + DSR["l5"], foot, foot + 13, 1.5)
dr += cyl(2 * (DSR["h3"] - DSR["h1"]), (px, f0, pz), (0, 1, 0), DSR["l5"], 1.2)
add(dr, "zinc", "drive")
add(cyl(48, (px, f0 + DSR["l5"], pz), (0, 1, 0), DSR["l1"] - DSR["l2"] - DSR["l5"], 2), "black", "drive")
add(cyl(DSR["d3"], (px, f0 - 3.5, pz), (0, 1, 0), 4), "steel", "drive")
for s in (-1, 1):
    add(cyl(9, (px + s * 15, f0 + 11, pz + 24), (s * .5, 0, .86), 14, .8), "steel", "drive")
    add(cyl(9, (px + s * 22.5, f0 + 11, pz + 37), (s * .5, 0, .86), 6, .8), "blue", "drive")
    add(box(*sorted((px + s * 22, px + s * 42)), f0 - 26, f0 + 40, 0, 3, .6), "zinc", "drive")
    add(cyl(8.5, (px + s * 34, f0 - 14, 3), (0, 0, 1), 4, .5), "steel", "drive")
add(box(px - 42, px + 42, f0 - 2, f0 + 1.2, 0, foot + 14, .5) + box(px - 40, px + 40, f0, f0 + 30, foot - 3, foot),
    "zinc", "drive")
bracket = b.Box(92, 24, 26).moved(b.Location((px, f0 + 33, 138)))
bracket = b.chamfer(bracket.edges().filter_by(b.Axis.X).group_by(b.Axis.Y)[0].group_by(b.Axis.Z)[-1], 8)
add(bracket, "zinc", "drive")
for s in (-1, 1):
    add(box(px + s * 20 - 6, px + s * 20 + 6, f0 + 21, f0 + 24, pz + 8, 130), "zinc", "drive")
    add(cyl(7, (px + s * 20, f0 + 18, 112), (0, 1, 0), 4, .5), "steel", "drive")
for dx in (-16, 6):                                 # sensor plugs, left of centre
    add(cyl(11, (px + dx, f0 + 36, 151), (0, 0, 1), 5, .5), "steel", "drive")
    add(cyl(10, (px + dx, f0 + 36, 156), (0, 0, 1), 18, 1.5), "black", "drive")

# ==== Swivel arm: rotates about y, cup stays level ==========================
group("arm", at=PIVOT)                              # local +z = arm direction
add(cyl(97, (0, 13, 0), (0, 1, 0), 3, .4), "zinc", "arm")
add(cyl(DSR["d1"], (0, -8, 0), (0, 1, 0), 32), "steel", "arm")
beam = box(-14, 14, -11, 11, -20, RADIUS + 17, 1.6) - box(-12, 12, -9, 13, -18, RADIUS + 15)
beam -= cyl(19, (0, -13, RADIUS), (0, 1, 0), 8)     # clearance hole around the turning joint
add(beam, "zinc", "arm")
beam_marks = b.Part() + [cyl(9, (0, -11, z), (0, -1, 0), .5) - cyl(5.5, (0, -10, z), (0, -1, 0), 3) for z in (55, 118)]
add(beam_marks, "steel", "arm")
for z in (0, 24):
    add(cyl(7.5, (0, -11, z), (0, -1, 0), 2.6, .5), "steel", "arm")

group("cup", parent="arm", at=(0, 0, RADIUS))       # local -z always points down
fy = PICK_Y - py
add(cyl(13, (0, 6, 0), (0, -1, 0), 6 - fy + 9, 1.4), "zinc", "cup")
hexa = b.extrude(b.RegularPolygon(6.8, 6), 15).moved(b.Location((0, fy, 5)))
add(hexa, "steel", "cup")
add(cyl(8, (0, fy, -TIP_DROP + 8), (0, 0, 1), TIP_DROP - 12, .6), "steel", "cup")
bell = b.Cone(5, 2.6, 5, align=(b.Align.CENTER, b.Align.CENTER, b.Align.MIN)).moved(b.Location((0, fy, -TIP_DROP)))
bell += cyl(7, (0, fy, -TIP_DROP + 4.6), (0, 0, 1), 4, .5)
add(bell, "cup_blue", "cup")
add(cyl(13, (0, fy, 20), (0, 0, 1), 13, 1.6), "black", "cup")
add(cyl(11, (0, fy, 27), (-1, 0, 0), 24, 1.6), "black", "cup")
add(cyl(12.4, (-14, fy, 27), (-1, 0, 0), 8, 1), "black", "cup")

# ==== Air regulator (LFR-1/8-D-MINI) ========================================
group("regulator")
fx, fy_, ft = FRL_X, FRL_Y, FRL_TOP
knob = cyl(FRL["knob"], (fx, fy_, ft - 38), (0, 0, 1), 38, 1.6)
for i in range(20):
    a = math.tau * i / 20
    knob -= cyl(2, (fx + 16 * math.cos(a), fy_ + 16 * math.sin(a), ft - 34), (0, 0, 1), 40)
add(knob, "blue", "regulator")
add(cyl(36, (fx, fy_, ft - 46), (0, 0, 1), 9, 1), "black", "regulator")
add(cyl(FRL["body"], (fx, fy_, ft - 100), (0, 0, 1), 56, 1.5), "zinc", "regulator")
add(cyl(34, (fx, fy_, ft - FRL["total"] + 10), (0, 0, 1), 86, 3), "zinc", "regulator")
add(cyl(12, (fx, fy_, ft - FRL["total"]), (0, 0, 1), 12, 1), "black", "regulator")
for s in (-1, 1):
    blk = box(*sorted((fx + s * 17, fx + s * FRL["w"] / 2)), fy_ - 20, fy_ + 20, ft - 84, ft - 45)
    outer = blk.faces().sort_by(b.Axis.X)[-1 if s > 0 else 0]
    add(b.chamfer(outer.edges(), 3), "black", "regulator")
add(box(fx + 20, fx + 34, fy_ - 12, fy_ + 12, ft - 45, ft - 44.6), "white", "regulator")
gy = fy_ - 19
add(cyl(39, (fx, gy, ft - 66), (0, -1, 0), 27, 1.5) - cyl(35.5, (fx, gy - 25, ft - 66), (0, -1, 0), 4), "zinc", "regulator")
dial = Image.new("RGB", (512, 512), (238, 238, 232))
dr_, C = ImageDraw.Draw(dial), 256
for i in range(33):
    a = math.radians(225 - 270 * i / 32)
    q = 175 if i % 4 else 158
    dr_.line([(C + q * math.cos(a), C - q * math.sin(a)), (C + 196 * math.cos(a), C - 196 * math.sin(a))], (25, 25, 25), 5)
    if i % 8 == 0:
        dr_.text((C + 128 * math.cos(a), C - 128 * math.sin(a)), str(i // 2), (25, 25, 25), ImageFont.load_default(44), anchor="mm")
dr_.text((C, 350), "bar", (25, 25, 25), ImageFont.load_default(36), anchor="mm")
a = math.radians(225 - 270 * 6 / 16)                # shown at 6 bar
dr_.line([(C - 45 * math.cos(a), C + 45 * math.sin(a)), (C + 165 * math.cos(a), C - 165 * math.sin(a))], (12, 90, 160), 12)
dr_.ellipse([C - 24, C - 24, C + 24, C + 24], (12, 90, 160))
mask = Image.new("L", dial.size, 0)
ImageDraw.Draw(mask).ellipse([0, 0, 511, 511], 255)
dial.putalpha(mask)                                 # round face, so no corners show past the bezel
gz, h = ft - 66, 17.7
decal("dial", [(fx - h, gy - 25.1, gz + h), (fx + h, gy - 25.1, gz + h), (fx + h, gy - 25.1, gz - h), (fx - h, gy - 25.1, gz - h)], "regulator", dial)
add(box(fx + 31, fx + 42, fy_ - 34, fy_ - 20, ft - 76, ft - 62, 2), "red", "regulator")
add(box(fx - 42, fx + 42, 124, 214, 0, 3, .6) + box(fx - 36, fx + 36, 211, 214, 0, ft - 42, .6), "zinc", "regulator")
for s in (-28, 28):
    add(cyl(8.5, (fx + s, 138, 3), (0, 0, 1), 4, .5), "steel", "regulator")

# ==== Simple clickable blocks, faced with crops of the real photo ===========
group("xma2")
IX = lambda iy: -66 + (iy - 1040) * .158            # pixels of the close-up photo to mm
IY = lambda ix: -265 + (ix - 1215) * .167
add(box(-66, 25, -265, -188, 8, 14, .8) - box(-64, 23, -263, -190, 12, 20), "terminal", "xma2")
add(box(-64, 23, -263, -190, 11, 12.6), "pcb", "xma2")
rows = ((1300, 1385, 1230, 1580, 34, 9), (1240, 1298, 1370, 1580, 25, 6), (1465, 1560, 1205, 1580, 34, 10),
        (1564, 1608, 1240, 1580, 25, 9), (1616, 1662, 1240, 1580, 21, 9))
for a0, a1, b0, b1, top, n_ in rows:                # stepped screw terminals
    t = box(IX(b0), IX(b1), IY(a0), IY(a1), 12, top)
    step = (IX(b1) - IX(b0)) / n_
    for i in range(1, n_):
        t -= box(IX(b0) + step * i - .3, IX(b0) + step * i + .3, IY(a0) - 1, IY(a1) + 1, top - 5, top + 1)
    add(t, "terminal", "xma2")
    for i in range(n_):
        c = (IX(b0) + step * (i + .5), (IY(a0) + IY(a1)) / 2, top - .2)
        add(cyl(4.4, c, (0, 0, 1), .7) - box(c[0] - 3, c[0] + 3, c[1] - .4, c[1] + .4, top, top + 2), "steel", "xma2")
for c in (1392, 1420, 1448):                        # status light strips
    add(box(IX(1310), IX(1550), IY(c - 8), IY(c + 8), 12, 18), "black", "xma2")
    for i in range(8):
        xx = IX(1310) + 1 + i * 4.6
        add(box(xx, xx + 3.2, IY(c - 5), IY(c + 5), 17.5, 18.3), "led" if c == 1448 and i in (0, 3) else "pcb", "xma2")
plug = box(IX(1050), IX(1195), IY(1300), IY(1600), 12, 34)
plug = b.fillet(plug.edges().filter_by(b.Axis.Z), 5)
add(plug, "zinc", "xma2")
add(box(IX(1185), IX(1205), IY(1290), IY(1610), 12, 18, .6), "steel", "xma2")
add(cyl(17, (IX(1120), IY(1450), 33), (-.55, 0, .84), 13, 1), "zinc", "xma2")

group("vacuum_switch")
add(box(26, 43.5, -262, -199, 8, 57, 1), "black", "vacuum_switch")
decal("vac", [(26.6, -199.6, 57.2), (43, -199.6, 57.2), (43, -261.4, 57.2), (26.6, -261.4, 57.2)], "vacuum_switch")
add(cyl(10, (35, -199, 45), (0, 1, 0), 22, 1.5), "black", "vacuum_switch")
group("valves")
# The face seen from above is L1 x L5 (60 x 52.8), so L4 = 71 stands off the table.
vx, vy, vt = 47, -265, 8 + CPV["d"]
vb = vy + CPV["h"]
add(box(vx, vx + 15, vy, vb, 8, vt, 1), "aluminium", "valves")
add(box(vx + 45, vx + 60, vy, vb, 8, vt, 1), "aluminium", "valves")
add(box(vx + 15, vx + 45, vy + .6, vb - .6, 10, vt - .5, .8), "black", "valves")
decal("cpv", [(vx + .8, vb - .8, vt + .2), (vx + 59.2, vb - .8, vt + .2), (vx + 59.2, vy + .8, vt + .2), (vx + .8, vy + .8, vt + .2)], "valves")
for i in range(3):
    add(cyl(9, (vx + 20 + i * 10, vb - 2, 60), (0, 1, 0), 13, .8), "steel", "valves")
    add(cyl(9.4, (vx + 20 + i * 10, vb + 11, 60), (0, 1, 0), 3, .5), "blue", "valves")
add(cyl(13, (vx + 60, vy + 30, 42), (1, 0, 0), 14, 1.5) + cyl(13, (vx + 74, vy + 25, 42), (0, 1, 0), 22, 1.5), "black", "valves")
add(cyl(13.5, (vx + 74, vy + 47, 42), (0, 1, 0), 3, .6), "blue", "valves")
group("plc")
pcx, pcz = 0, -330
add(box(-150, 150, 60, 64, pcz - 75, pcz + 75), "zinc", "plc")
add(box(pcx - 75, pcx + 75, 60 - PLC["d"], 60, pcz - 45, pcz + 45, 2), "cap", "plc")
yf = 60 - PLC["d"] - .4
decal("plc", [(-75, yf, pcz + 31), (75, yf, pcz + 31), (75, yf, pcz - 31), (-75, yf, pcz - 31)], "plc")


# ==== Workpieces: open side up, 40 mm across ================================
def piece(kind, material):
    h = PIECE_H[kind]
    name = f"piece_{kind}"
    group(name, at=(MAG_X, STACK_Y, FLOOR))
    s = cyl(PIECE_D - .4, (0, 0, 0), (0, 0, 1), h, 1)
    s -= cyl(32, (0, 0, h - 15), (0, 0, 1), 30) - cyl(21, (0, 0, 0), (0, 0, 1), h - BOSS)
    for i in range(3):
        s += box(9.5, 17, -1.2, 1.2, h - 15, h - BOSS).rotate(b.Axis.Z, 120 * i + 30)
    add(s, material, name)


piece("red", "red")
piece("black", "piece_black")
piece("silver", "silver")

flush()
out = HERE / "station1.raw.glb"              # compress.sh turns this into station1.glb
scene.export(out, include_normals=True)
tris = sum(len(g.faces) for g in scene.geometry.values())
print(f"{out.name}: {out.stat().st_size / 1e6:.2f} MB, {len(scene.geometry)} meshes, {tris} triangles")
assert not skipped, "a face failed to mesh and would leave a hole"
print("faces skipped (mm2):", [round(a, 4) for a in skipped])
