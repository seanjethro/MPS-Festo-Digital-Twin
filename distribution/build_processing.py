"""Builds processing.glb: rotary table, hole check, drill, clamp and ejector of the processing station.

Same axes and origin as station1.glb, so its table runs from x 525 to 875. The page copies the table,
trolley, panel, controller and terminal from station1.glb. Positions come from six frames of the line
video, solved together (175.7, 182, 191.5, 200.9, 234.5 and 101.8 s); expect 5 to 10 mm of error.
Every number's origin is recorded in dimensions.json. processing.js moves the named groups.
"""
from kit import *

CX, CY, TOP = 708, 20, 126                          # centre and top of the rotary table
R_PIECE, FLOOR3 = 154, 119                          # workpiece centre from the middle; bottom of a pocket
spot = lambda deg, r=R_PIECE: (CX + r * math.cos(math.radians(deg)), CY + r * math.sin(math.radians(deg)))
turned = lambda s, x, y, deg, z=0: s.rotate(b.Axis.Z, deg).moved(b.Location((x, y, z)))


def column(x, y, z1, deg, foot=True):
    """20 x 40 aluminium post on a round foot with two curved slots; deg is where its wide side points."""
    s = box(-20, 20, -10, 10, 8, z1)
    for m in (1, -1):
        for u in (-10, 10):
            s -= box(u - 2.6, u + 2.6, *sorted((m * 8, m * 11)), 0, z1 + 1) + box(u - 5, u + 5, *sorted((m * 4.6, m * 8)), 0, z1 + 1)
        s -= box(*sorted((m * 18, m * 21)), -2.6, 2.6, 0, z1 + 1)
    add(turned(s, x, y, deg), "aluminium", "processing")
    add(turned(box(-20.4, 20.4, -10.4, 10.4, z1, z1 + 3.5, .8), x, y, deg), "cap", "processing")
    if not foot:
        return
    base = cyl(78, (0, 0, 0), (0, 0, 1), 8, .8)
    arc = cyl(64, (0, 0, -1), (0, 0, 1), 10) - cyl(54, (0, 0, -1), (0, 0, 1), 10)
    base -= arc & (box(-40, 40, 14, 40, -1, 9) + box(-40, 40, -40, -14, -1, 9))
    add(turned(base, x, y, deg), "aluminium", "processing")
    for a in (60, 240):
        q = math.radians(a + deg)
        bolt((x + 29.5 * math.cos(q), y + 29.5 * math.sin(q), 8), "processing", h=6)


def sensor(x, y, z0, z1, d, head):
    """Threaded proximity switch standing upright, with two nuts, lamp and plug."""
    add(cyl(d, (x, y, z0), (0, 0, 1), z1 - z0, .8), "steel" if head == "steel" else "zinc", "processing")
    if head != "steel":
        add(cyl(d - .6, (x, y, z1), (0, 0, 1), 2, .4), head, "processing")
    add(cyl(d - 1.5, (x, y, z0 - 26), (0, 0, 1), 26, 1), "black", "processing")


group("processing")
# ==== Rotary table ===========================================================
group("table", at=(CX, CY, TOP))
half, tip, notch = 38, 172, 95                      # half the width of an arm, its reach, depth between arms
arm = box(0, tip, -half, half, -11, 0)
arm = b.fillet(arm.edges().filter_by(b.Axis.Z).group_by(b.Axis.X)[-1], 9)
star = b.extrude(b.RegularPolygon(notch, 6, major_radius=False), -11).rotate(b.Axis.Z, 30)
star += [arm.rotate(b.Axis.Z, 60 * i) for i in range(6)]
pocket = cyl(40.8, (R_PIECE, 0, FLOOR3 - TOP), (0, 0, 1), 12) + box(R_PIECE, 200, -20.4, 20.4, FLOOR3 - TOP, 12)
for m in (1, -1):                                   # rounded lips at the mouth
    y0, y1 = sorted((m * 20.3, m * 26.4))
    pocket += box(tip - 6, 200, y0, y1, FLOOR3 - TOP, 12) - cyl(12, (tip - 6, m * 26.4, -20), (0, 0, 1), 40)
cut = pocket + cyl(21, (R_PIECE, 0, -20), (0, 0, 1), 40) + cyl(4.4, (109, 0, -20), (0, 0, 1), 40)
for i in range(6):
    star -= cut.rotate(b.Axis.Z, 60 * i)
    q = math.radians(60 * i)
    star -= cyl(8, (24.5 * math.cos(q), 24.5 * math.sin(q), -3), (0, 0, 1), 5)
star -= cyl(20.6, (0, 0, -.5), (0, 0, 1), 2) - cyl(19.8, (0, 0, -1), (0, 0, 1), 3)
add(star, "table", "table")
for i in range(6):
    q = math.radians(60 * i)
    bolt((24.5 * math.cos(q), 24.5 * math.sin(q), -3.2), "table", d=7, h=2.8)
add(cyl(46, (0, 0, -19), (0, 0, 1), 8, .8) + cyl(18, (0, 0, -42), (0, 0, 1), 30), "steel", "table")

# geared motor below it
MY, MZ = CY - 52, 44
add(box(CX - 25, CX + 25, MY - 22, CY + 26, 28, 80, 4), "plastic", "processing")
add(cyl(44, (CX, CY, 80), (0, 0, 1), 3, .8), "black", "processing")
add(box(CX - 22, CX + 84, CY - 18, CY + 18, 80.2, 83.4, 1), "gunmetal", "processing")
for x, y in ((CX - 14, CY + 12), (CX + 18, CY - 12), (CX + 74, CY + 10), (CX + 74, CY - 10)):
    bolt((x, y, 83.4), "processing")
add(box(CX + 66, CX + 82, CY - 14, CY + 14, 0, 80.2, 1), "gunmetal", "processing")
add(box(CX - 22, CX + 22, CY - 34, CY + 22, 0, 28, 1), "gunmetal", "processing")
add(cyl(46, (CX + 25, MY, MZ), (1, 0, 0), 12, 1), "plastic", "processing")
add(cyl(61, (CX + 36, MY, MZ), (1, 0, 0), 72, 2.5), "plastic", "processing")
end = cyl(47, (CX + 108, MY, MZ), (1, 0, 0), 5, .8)
for i in range(20):
    q = math.radians(18 * i)
    end -= cyl(2.6, (CX + 111, MY + 20 * math.cos(q), MZ + 20 * math.sin(q)), (1, 0, 0), 4)
add(end + cyl(30, (CX + 113, MY, MZ), (1, 0, 0), 4, .8) + cyl(14, (CX + 117, MY, MZ), (1, 0, 0), 5, .8), "gunmetal", "processing")

# ==== Switches under the table ===============================================
for deg, w in ((180, 37), (60, 36)):                # is there a workpiece on the slide's place; under the drill
    x, y = spot(deg)
    out = 1 if deg == 60 else -1
    bx = x + (0 if out > 0 else -3)
    u = box(bx - w / 2, bx + w / 2, y - 17, y + 17, 0, 80, 1) - box(bx - w / 2 + 2, bx + w / 2 - 2, y - 15, y + 18, 2, 78)
    u -= cyl(18.6, (x, y, 70), (0, 0, 1), 20)
    add(u, "gunmetal", "processing")
    sensor(x, y, 62, 106, 18, "plastic")
    for z in (76, 80):
        add(b.extrude(b.RegularPolygon(14, 6), 3.6).moved(b.Location((x, y, z + (-1.8 if z < 80 else 0)))), "steel", "processing")
sx, sy = spot(240, 109)                             # finds the small hole of an arm: the table is in place
add(box(sx - 4, sx + 33, sy + 16, sy + 46, 0, 96, 1) + box(sx - 14, sx + 33, sy - 14, sy + 46, 96, 99, .6) - cyl(12.4, (sx, sy, 90), (0, 0, 1), 20), "gunmetal", "processing")
sensor(sx, sy, 66, 110, 12, "steel")
for z in (92, 99):
    add(b.extrude(b.RegularPolygon(10, 6), 4).moved(b.Location((sx, sy, z))), "steel", "processing")
add(box(sx - .9, sx + .9, sy - 6.4, sy - 5.6, 70, 73), "amber", "processing")
plate = box(856, 859, CY - 16, CY + 16, 0, 104, .6) + box(826, 859, CY - 16, CY + 16, 0, 3, .6)   # sheet bracket at the exit
add(plate, "zinc", "processing")
bolt((859, CY, 84), "processing", (1, 0, 0), h=4)
bolt((840, CY, 3), "processing")

# ==== Hole check =============================================================
hx, hy = spot(120)
column(584, 188, 230, 106)
add(turned(box(-4, 12, -26, 14, 156, 178, 1), 606, 176, 0) + box(hx - 26, hx + 24, hy - 14, hy + 14, 169, 172, .6), "zinc", "processing")
bolt((610, 150, 167), "processing", (0, -1, 0), 10, 5)
side = box(hx + 21, hx + 24, hy - 14, hy + 14, 169, 243, .8) - box(hx + 20, hx + 25, hy - 2.5, hy + 2.5, 214, 238)
add(side, "zinc", "processing")
add(cyl(32, (hx, hy, 172), (0, 0, 1), 40, 1), "steel", "processing")
add(cyl(18, (hx, hy, 212), (0, 0, 1), 11, .8), "steel", "processing")
for z, x0, l in ((227, 13, 40), (190, 24, 14)):     # switch at the top of the stroke; plug of the magnet
    add(cyl(8, (hx + x0, hy, z), (1, 0, 0), l, .6), "steel", "processing")
    add(cyl(11, (hx + x0 + l, hy, z), (1, 0, 0), 11, 1) + cyl(10, (hx + x0 + l + 6, hy, z), (0, 0, -1), 17, 1), "black", "processing")
add(b.Plane(origin=(hx + 24, hy, 227), z_dir=(1, 0, 0)).location * b.extrude(b.RegularPolygon(7, 6), 3.5), "steel", "processing")
group("probe")
add(cyl(5, (hx, hy, 160), (0, 0, 1), 74, .4), "steel", "probe")
add(cyl(20, (hx, hy, 231), (0, 0, 1), 8, 1) + cyl(12, (hx, hy, 148), (0, 0, 1), 18, .8), "steel", "probe")

# ==== Drill ==================================================================
dx, dy = spot(60)
rx = 755                                            # middle of the upright and its guide rail
post = box(rx - 20, rx + 20, 214, 234, 0, 352)
for u in (-10, 10):
    post -= box(rx + u - 2.6, rx + u + 2.6, 211, 216, -1, 353) + box(rx + u - 2.6, rx + u + 2.6, 232, 236, -1, 353)
for m in (1, -1):
    post -= box(*sorted((rx + m * 18, rx + m * 21)), 221.4, 226.6, -1, 353)
add(post, "aluminium", "processing")
add(box(rx - 20.4, rx + 20.4, 213.6, 234.4, 352, 355, .8), "white", "processing")
rail = box(rx - 12, rx + 13, 202, 214, 22, 350, .6)
for i in range(13):
    rail -= cyl(6, (rx + .5, 204, 36 + 25 * i), (0, -1, 0), 4)
add(rail, "gunmetal", "processing")
back = box(778, 798, 212, 232, 0, 330)              # plain second upright
for u, v in ((788, 211), (788, 233)):
    back -= box(u - 2.6, u + 2.6, v - 2.5, v + 2.5, -1, 331)
back -= box(796, 799, 219.4, 224.6, -1, 331)
add(back, "aluminium", "processing")
add(box(777.6, 798.4, 211.6, 232.4, 330, 333.5, .8), "cap", "processing")
add(box(rx - 26, 806, 204, 242, 0, 8, 1), "zinc", "processing")
for x in (rx - 14, 792):
    bolt((x, 209, 8), "processing", h=4)
group("drill")                                      # shown raised
car = box(rx - 17, rx + 21, 191, 203, 219, 330, 1)
for z in (232, 316):
    car -= cyl(6, (rx + 13, 193, z), (0, -1, 0), 4)
add(car, "zinc", "drill")
add(box(rx - 8, dx + 14, 180, 191.5, 236, 322, 1), "zinc", "drill")
body = box(dx - 19, dx + 19, dy - 25, dy + 27, 268, 334, 3)
add(body, "navy", "drill")
cap = box(dx - 19.6, dx + 19.6, dy - 25.6, dy + 27.6, 334, 348, 2)
for i in range(4):
    for j in range(3):
        cap -= cyl(2.4, (dx - 12 + 5 * i, dy - 16 + 5 * j, 346), (0, 0, 1), 4)
add(cap, "black", "drill")
add(cyl(7, (dx - 9, dy + 8, 348), (0, 0, 1), 14, 1), "black", "drill")
nose = b.loft([b.Plane.XY.offset(268) * b.Pos(dx, dy + 1) * b.Rectangle(37, 50), b.Plane.XY.offset(252) * b.Pos(dx, dy) * b.Rectangle(22, 24)])
add(nose, "black", "drill")
group("spindle", parent="drill", at=(dx, dy, 0))
add(cyl(12, (0, 0, 244), (0, 0, 1), 9, .5), "steel", "spindle")
grip = cyl(25, (0, 0, 236), (0, 0, 1), 10, .8)
for i in range(24):
    grip -= cyl(1.8, (12.7 * math.cos(i * math.pi / 12), 12.7 * math.sin(i * math.pi / 12), 235), (0, 0, 1), 12)
add(grip, "gunmetal", "spindle")
add(cyl(23, (0, 0, 226), (0, 0, 1), 10, .5) + b.loft([b.Plane.XY.offset(226) * b.Circle(11), b.Plane.XY.offset(213) * b.Circle(6)]), "zinc", "spindle")
add(cyl(5, (0, 0, 198), (0, 0, 1), 18), "steel", "spindle")
tool = cyl(11, (0, 0, 187), (0, 0, 1), 14, .8) - box(-1, 1, -6, 6, 186, 190)
add(tool, "bronze", "spindle")

# ==== Clamp: a magnet that holds the workpiece while it is drilled ===========
column(850, 192, 230, 70)
way = np.array([.61, .79, 0]) / math.hypot(.61, .79)
turn = math.degrees(math.atan2(way[1], way[0]))
from_piece = lambda d, side=0, z=134: tuple(np.array([dx, dy, z]) + way * d + np.array([-way[1], way[0], 0]) * side)
px, py = 850 - 21.5 * math.cos(math.radians(70)), 192 - 21.5 * math.sin(math.radians(70))   # on the post's front edge
sheet = box(-12, 44, -1.5, 1.5, -29, 14) - cyl(9, (33.5, -5, 0), (0, 1, 0), 10)
sheet = b.fillet(sheet.edges().filter_by(b.Axis.Y), 5)
add(turned(sheet, px, py, 160, 134), "gunmetal", "processing")
add(turned(box(-8, 14, 1.5, 1.9, -14, -3), px, py, 160, 134), "cream", "processing")
out = (-math.cos(math.radians(70)), -math.sin(math.radians(70)), 0)
for z in (6, -22):
    bolt((px + out[0] * 1.5, py + out[1] * 1.5, 134 + z), "processing", out, 8, 4)
add(cyl(23, from_piece(46), tuple(way), 46, 1), "zinc", "processing")
add(b.Plane(origin=from_piece(37.5), z_dir=tuple(way)).location * b.extrude(b.RegularPolygon(6, 6), 3), "steel", "processing")
group("clamp")
add(cyl(3.4, from_piece(36), tuple(way), 78), "steel", "clamp")
add(cyl(14, from_piece(26), tuple(way), 11.5, 1.2), "rubber", "clamp")
add(cyl(20, from_piece(111), tuple(way), 9, 1), "steel", "clamp")

# ==== Ejector: turning magnet with a lever ===================================
ex, ey = 854, -78
stand = box(-1.5, 1.5, -25, 25, 0, 170) + box(-9, 1.5, -25, 25, 168, 170)
for i in range(12):
    stand -= cyl(5, (-5, 19, 14 + 13 * i), (1, 0, 0), 10)
add(turned(stand, ex + 19, ey - 7, -30), "bracket", "processing")
add(cyl(37, (ex, ey, 146), (0, 0, 1), 20, 1), "navy", "processing")
add(cyl(39, (ex, ey, 165), (0, 0, 1), 6, 1), "black", "processing")
add(cyl(6, (ex, ey, 171), (0, 0, 1), 8, .6), "steel", "processing")
for q in (.5, 2.6, 4.7):
    add(cyl(5, (ex + 12 * math.cos(q), ey + 12 * math.sin(q), 171), (0, 0, 1), 1.6, .4), "zinc", "processing")
add(turned(box(-22, 16, -20, 20, 143, 146, .8), ex, ey, -30), "zinc", "processing")
add(turned(cyl(9, (-16, 0, 154), (-1, 0, 0), 16, .8), ex, ey, 0), "steel", "processing")
add(cyl(10, (ex - 32, ey, 154), (-1, 0, 0), 9, .8) + cyl(9, (ex - 37, ey, 154), (0, 0, 1), 20, .8), "black", "processing")
group("ejector_arm", at=(ex, ey, 0))                # shown at rest, along its own x axis
add(cyl(22, (0, 0, 136), (0, 0, 1), 7, .8), "black", "ejector_arm")
add(cyl(8, (0, 0, 131), (0, 0, 1), 5), "steel", "ejector_arm")
add(box(-10, 92, -5, 5, 131.5, 134.5, .6) + box(66, 92, -5, -2, 131.5, 142, .6), "aluminium", "ejector_arm")

# ==== Terminals and relays at the front ======================================
add(box(664, 872, -248, -213, 0, 8, .6), "rail", "processing")
for i in range(12):
    x = 668 + 6.7 * i
    add(box(x, x + 6.4, -258, -203, 8, 44, .5) - cyl(4, (x + 3.2, -252, 38), (0, 0, 1), 10) - cyl(4, (x + 3.2, -209, 38), (0, 0, 1), 10), "cream", "processing")
    add(box(x + 1.2, x + 5.2, -238, -223, 44, 47), "white" if i % 4 else "blue", "processing")
add(box(753, 760, -260, -200, 8, 62, 1), "duct", "processing")
for i in range(5):
    x = 764 + 16 * i
    add(box(x, x + 15.4, -260, -195, 8, 34, 1) + box(x, x + 15.4, -211, -193, 30, 54, 1), "cream", "processing")
    add(box(x + 1.2, x + 14.2, -250, -213, 34, 58, 1.2), "cream", "processing")
    add(box(x + 3.5, x + 12, -246, -226, 58, 58.5), "white", "processing")
    for u in (3.2, 7.7, 12.2):
        add(cyl(3.2, (x + u, -200, 54), (0, 0, 1), .4) + cyl(3.2, (x + u, -255, 34), (0, 0, 1), .4), "black", "processing")
add(box(845, 851, -262, -193, 8, 40, 1), "amber", "processing")

# ==== Carton that catches finished workpieces ================================
wall = box(884, 1144, -150, 90, -748, -130) - box(888, 1140, -146, 86, -744, -100)
add(wall, "kraft", "processing")

export("processing", shared=True)
