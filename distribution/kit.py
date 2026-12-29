"""Materials and drawing helpers shared by the three build scripts. Units are mm."""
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
DSNU = dict(l2=46 + 80, g=10, rod=4, wf=16)
DSR = dict(b3=78, h1=27, h3=56.5, l5=22.5, l2=29, l1=75.8, d1=10, d3=24)
CPV = dict(w=60, d=71, h=52.8)                     # CPV10, three valves (L1, L4, L5)
FRL = dict(knob=31, body=39, w=76, block=40, total=193, drain=15, gauge=69, front=56)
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
    "aluminium": mat("aluminium", (206, 208, 210), 0.6, 0.42),
    "steel": mat("steel", (196, 197, 196), 0.85, 0.3),
    "zinc": mat("zinc", (178, 175, 169), 0.6, 0.44),
    "plastic": mat("plastic", (53, 53, 56), 0.0, 0.62),
    "pcb": mat("pcb", (30, 88, 46), 0.0, 0.6),
    "terminal": mat("terminal", (62, 140, 70), 0.0, 0.5),
    "led": mat("led", (150, 235, 90), 0.0, 0.4),
    "cable": mat("cable", (150, 150, 152), 0.0, 0.6),
    "cup_blue": mat("cup_blue", (60, 140, 205), 0.0, 0.4),
    "black": mat("black", (36, 36, 38), 0.0, 0.5),
    "cap": mat("cap", (38, 39, 42), 0.0, 0.7),
    "cream": mat("cream", (212, 201, 178), 0.0, 0.58),
    "duct": mat("duct", (150, 149, 145), 0.0, 0.55),
    "rail": mat("rail", (186, 172, 124), 0.6, 0.45),
    "blue": mat("blue", (16, 120, 200), 0.0, 0.38),
    "red": mat("red", (204, 28, 32), 0.0, 0.36),
    "silver": mat("silver", (234, 235, 237), 0.9, 0.18),
    "piece_black": mat("piece_black", (30, 31, 34), 0.0, 0.4),
    "green": mat("green", (52, 142, 66), 0.0, 0.55),
    "sensor": mat("sensor", (196, 199, 201), 0.1, 0.5),
    "white": mat("white", (236, 236, 230), 0.0, 0.5),
    "amber": mat("amber", (214, 150, 20), 0.0, 0.25, 0.8),
    "start": mat("start", (24, 112, 92), 0.0, 0.5),
    "grey": mat("grey", (150, 152, 156), 0.0, 0.5),
    "lamp": mat("lamp", (128, 121, 113), 0.0, 0.5),
    "red_matt": mat("red_matt", (190, 30, 34), 0.0, 0.5),
    "bezel": mat("bezel", (78, 78, 80), 0.35, 0.36),
    "navy": mat("navy", (36, 47, 74), 0.0, 0.45),
    "gunmetal": mat("gunmetal", (136, 133, 128), 0.45, 0.5),
    "table": mat("table", (214, 211, 206), 0.5, 0.33),
    "bracket": mat("bracket", (172, 156, 142), 0.4, 0.5),
    "bronze": mat("bronze", (182, 92, 58), 0.0, 0.5),
    "rubber": mat("rubber", (186, 182, 174), 0.0, 0.7),
    "kraft": mat("kraft", (148, 112, 84), 0.0, 0.85),
    "glass": mat("glass", (214, 228, 224), 0.0, 0.34, 0.2),
}



# ---- Surface wear: small tiling pictures so no surface is one flat colour ---
def noise(size, sx, sy, seed):
    """Tiling noise, blurred by sx and sy pixels, scaled to mean 0 and deviation 1."""
    fx, fy = np.fft.fftfreq(size), np.fft.fftfreq(size)
    g = np.exp(-2 * (math.pi * sx * fx[None, :]) ** 2 - 2 * (math.pi * sy * fy[:, None]) ** 2)
    n = np.fft.ifft2(np.fft.fft2(np.random.default_rng(seed).normal(size=(size, size))) * g).real
    return (n - n.mean()) / n.std()


def wear(name, tone, rough, tile):
    """tone and rough multiply the material's own colour and roughness."""
    m = M[name]
    m.baseColorTexture = Image.fromarray(np.uint8(np.clip(tone, 0, 1) * 255)).convert("RGB")
    k = np.clip(rough, 0, 1)
    m.metallicRoughnessTexture = Image.fromarray(np.uint8(np.dstack([np.ones_like(k), k, np.ones_like(k)]) * 255))
    m.roughnessFactor = min(1.0, m.roughnessFactor * 1.35)
    TILE[name] = tile


TILE, Z = {}, 512
brushed = .6 * noise(Z, 90, .7, 1) + .4 * noise(Z, 30, .5, 2)
blotch, stain, grain = noise(Z, 26, 26, 3), noise(Z, 9, 7, 4), noise(Z, .8, .8, 5)
wear("aluminium", .965 + .010 * brushed + .012 * blotch, .72 + .035 * brushed + .05 * blotch, 180)
spots = np.clip(stain - 1.7, 0, 1)
wear("zinc", .94 + .022 * blotch + .008 * grain - .07 * spots, .74 + .06 * blotch + .02 * grain + .1 * spots, 150)
wear("plastic", .90 + .05 * grain + .04 * blotch, .76 + .05 * grain + .06 * blotch, 90)
wear("cream", .965 + .003 * blotch + .008 * grain - .03 * np.clip(stain - 2, 0, 1), .8 + .02 * blotch, 260)
wear("duct", .965 + .012 * blotch + .010 * grain, .8 + .05 * blotch, 200)

wear("table", .965 + .014 * blotch + .006 * brushed, .74 + .07 * blotch + .02 * brushed, 340)


def box_uv(V, N, tile):
    """Project each corner along its main direction, so pictures keep their real size."""
    ax = np.abs(N).argmax(1)
    u = np.where(ax == 0, V[:, 1], V[:, 0])
    v = np.where(ax == 2, V[:, 1], V[:, 2])
    return np.column_stack([u, v]) / tile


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
        uv = box_uv(np.vstack(V), np.vstack(N), TILE[material]) if material in TILE else None
        mesh.visual = trimesh.visual.TextureVisuals(uv=uv, material=M[material])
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


def bolt(p, parent, axis=(0, 0, 1), d=8.5, h=5):
    """Socket-head cap screw with its hexagon recess."""
    hx = b.extrude(b.RegularPolygon(d * .29, 6), 4)
    add(cyl(d, p, axis, h, .5) - b.Plane(origin=np.array(p) + np.array(axis) * (h - 2.6), z_dir=axis).location * hx,
        "steel", parent)


def export(name, shared=False):
    """shared: leave the wear pictures out, because the page takes them from station1.glb."""
    if shared:
        for m in (v for k, v in M.items() if k != "table"):   # only station 3 has this surface
            m.baseColorTexture = m.metallicRoughnessTexture = None
    flush()
    out = HERE / f"{name}.raw.glb"                  # compress.sh turns this into {name}.glb
    scene.export(out, include_normals=True)
    tris = sum(len(g.faces) for g in scene.geometry.values())
    print(f"{out.name}: {out.stat().st_size / 1e6:.2f} MB, {len(scene.geometry)} meshes, {tris} triangles")
    assert not skipped, f"faces failed to mesh and would leave holes: {skipped}"
