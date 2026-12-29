"""Builds testing.glb: what the Festo testing station has and the distribution station has not.

Same axes and origin as station1.glb, so its table runs from x 175 to 525. The page copies the table,
trolley, panel, regulator, terminal and valves from station1.glb. Positions come from matching five
frames of the line video to the known sizes of the distribution station; expect 5 to 10 mm of error.
Every number's origin is recorded in dimensions.json. testing.js moves the named groups.
"""
from kit import *

ACROSS = 19                                         # y of a workpiece on its whole way through
BASE = 50                                           # workpiece on the lowered lift
DECK = BASE + 91                                    # and on the raised lift, level with the slide
GAUGE = 162.5                                       # underside of the measuring plate at rest


def profile(x, y, z1, w=35, z0=0):
    """Square aluminium post with a T-slot in each side and a black cap."""
    s = box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1)
    for a in range(4):
        slot = box(-4, 4, w / 2 - 2.5, w / 2 + 1, z0 - 1, z1 + 1) + box(-8, 8, w / 2 - 9, w / 2 - 2.5, z0 - 1, z1 + 1)
        s -= slot.rotate(b.Axis.Z, 90 * a).moved(b.Location((x, y, 0)))
    add(s, "aluminium", "tester")
    add(box(x - w / 2 - .3, x + w / 2 + .3, y - w / 2 - .3, y + w / 2 + .3, z1, z1 + 3.5, .8), "cap", "tester")


group("tester")
# ==== Lift: column, polished tube and guide rod ==============================
COL, TUBE, GUIDE = (207, -48), (168, -42), (149, -58)
profile(*COL, 415)
add(box(150, 190, -65, -20, 0, 20, 1), "aluminium", "tester")
add(cyl(20, (*TUBE, 20), (0, 0, 1), 340), "steel", "tester")
add(cyl(26, (*TUBE, 20), (0, 0, 1), 9, .8), "zinc", "tester")
add(cyl(6, (*GUIDE, 20), (0, 0, 1), 372), "steel", "tester")
add(box(141, 190, -67, -18, 360, 366, .8) + box(184, 189.5, -67, -29, 326, 366, .8), "zinc", "tester")
for p, w, h in (((*TUBE, 366), 17, 9), ((*GUIDE, 366), 10, 6), ((*GUIDE, 354), 10, 6)):
    add(cyl(w * 1.35, p, (0, 0, 1), 1.6), "steel", "tester")
    add(b.extrude(b.RegularPolygon(w / 1.732, 6), h - 1.6).moved(b.Location((p[0], p[1], p[2] + 1.6))), "steel", "tester")
bolt((184, -48, 336), "tester", (-1, 0, 0), 8.5, 4)
for z in (62, 236):                                 # end switches on the guide rod
    add(box(139, 154, -76, -52, z, z + 34, 1.5) - cyl(6.4, (*GUIDE, z - 1), (0, 0, 1), 40), "black", "tester")
    add(cyl(7, (146, -70, z - 9), (0, 0, 1), 10, .8), "black", "tester")

group("lift")                                       # shown lowered
block = box(149, 186, -62, -21, BASE - 2, BASE + 46, 1.5) - cyl(20.6, (*TUBE, 0), (0, 0, 1), 200)
add(block, "aluminium", "lift")
add(cyl(30, (*TUBE, BASE + 46), (0, 0, 1), 2, .5) - cyl(21, (*TUBE, 0), (0, 0, 1), 200), "cap", "lift")
back = box(128, 268, -21, -17, BASE - 14, BASE + 42) - box(191, 300, -30, 0, BASE + 24, BASE + 60)
add(back + box(236, 268, -31, -17, BASE + 20, BASE + 24), "zinc", "lift")
for x in (157, 179):
    for z in (BASE + 9, BASE + 33):
        bolt((x, -17, z), "lift", (0, 1, 0), 8.5, 4)
add(box(100, 222, -21, 36, BASE - 6, BASE - 3), "zinc", "lift")                  # carries the ejector
tray = box(222, 308, -5, 43, BASE - 3, BASE - .2)
for y in (-5, 40.5):                                # low sides keep the workpiece on course
    tray += box(262, 308, y, y + 2.5, BASE - 3, BASE + 9)
add(tray, "zinc", "lift")
gusset = b.extrude(b.make_face(b.Polyline((0, -17, BASE - 3), (0, 6, BASE - 3), (0, -17, BASE + 24), close=True)), 1.5, both=True)
add(gusset.moved(b.Location((221, 0, 0))) + box(216, 268, -21, -4, BASE - 6, BASE - 3), "zinc", "lift")
end = box(234, 270, -34, -31, BASE + 20, BASE + 78, .6)                            # chain end plate
add(end, "zinc", "lift")
for x, z in ((243, 30), (261, 30), (261, 48)):
    bolt((x, -31, BASE + z), "lift", (0, 1, 0), 6.5, 2)
for x0 in (95, 203):                                # ejecting cylinder, its two heads
    add(box(x0, x0 + 12, 6, 33, BASE - 3, BASE + 19, 1.5), "zinc", "lift")
    add(cyl(8, (x0 + 6, 27, BASE + 19), (0, 0, 1), 6, .6), "steel", "lift")
    add(cyl(9, (x0 + 6, 27, BASE + 25), (0, 0, 1), 5, .6), "blue", "lift")
body = box(107, 203, 7, 32, BASE - 2, BASE + 18, 3)
for z in (BASE + 3, BASE + 13):
    body -= box(100, 210, 30.5, 34, z - 1.6, z + 1.6)
add(body, "aluminium", "lift")
add(cyl(12, (215, ACROSS, BASE + 9), (1, 0, 0), 1.5, .4), "steel", "lift")

group("ejector", parent="lift")
add(cyl(8, (150, ACROSS, BASE + 9), (1, 0, 0), 71), "steel", "ejector")
nose = box(219, 227, ACROSS - 11, ACROSS + 11, BASE + 1, BASE + 17, 1) - cyl(40.4, (247, ACROSS, 0), (0, 0, 1), 200)
add(nose, "cap", "ejector")

# one chain link, running up from its joint; testing.js lays the whole chain
group("chain_link")
side = box(0, 3, -13, 13, 0, 35)
side += cyl(26, (0, 0, 0), (1, 0, 0), 3) + cyl(26, (0, 0, 35), (1, 0, 0), 3)
hub = cyl(19, (3, 0, 0), (1, 0, 0), 1.6, .5) - cyl(13, (4, 0, 0), (1, 0, 0), 2) + cyl(9, (3, 0, 0), (1, 0, 0), 1.8) - cyl(4.4, (4, 0, 0), (1, 0, 0), 2)
for x, m in ((17, 1), (-17, -1)):
    s = side + hub
    s = s if m > 0 else s.mirror(b.Plane.YZ)
    add(s.moved(b.Location((x, 0, 0))), "plastic", "chain_link")
for y in (-13, 10.5):
    add(box(-17.5, 17.5, y, y + 2.5, 11, 24, .5), "plastic", "chain_link")
group("chain_foot")
add(box(230, 276, -120, -117, 2, 62, .6) + box(230, 276, -117, -92, 40.5, 43), "zinc", "chain_foot")

# ==== Height measurement =====================================================
add(box(186, 241, -30.4, -27.4, 189, 277, .8) + box(238, 241, -30.4, 2, 205, 277, .8), "zinc", "tester")
plate = box(238, 302, -1, 2, 205, 290, .8)
for x, z in ((286, 222), (286, 238), (246, 282)):
    plate -= box(x - 7, x + 7, -3, 4, z - 2, z + 2)
add(plate, "zinc", "tester")
for z in (212, 250):
    bolt((207, -27.4, z), "tester", (0, 1, 0), 12, 6)
add(b.Plane(origin=(286, 2, 268), z_dir=(0, 1, 0)).location * b.extrude(b.RegularPolygon(8, 6), 6), "white", "tester")
add(box(249, 274, 2, 34, 214, 262, 1.5), "black", "tester")
add(box(251, 263, 34, 34.4, 224, 256), "white", "tester")
add(cyl(20, (262, 20, 262), (0, 0, 1), 26, 1.5) + cyl(23, (262, 20, 268), (0, 0, 1), 7, .8), "zinc", "tester")
add(cyl(11, (262, 20, 288), (0, 0, 1), 16, 1.5), "black", "tester")
group("gauge")
add(box(248, 302, -4, 46, GAUGE, GAUGE + 9, .8), "aluminium", "gauge")
add(cyl(5, (262, 22, GAUGE + 9), (0, 0, 1), 62, .4), "steel", "gauge")

# ==== Slides =================================================================
def tilted(s, angle, z):
    """Drawn with its floor at z 0 from x 0; laid so the floor starts at x 312, height z."""
    return b.Location((312, 0, z)) * s.rotate(b.Axis.Y, angle)


A, L = 5.5, 225                                     # ends at the edge of station 3's rotary table
rail = box(0, L, -10, 50, -18, 9)
rail -= box(-1, L + 1, -2, 42, 0, 20)
for y in (-10, 50):
    s = 1 if y < 0 else -1
    rail -= box(-1, L + 1, *sorted((y - s, y + s * 2)), -7, -1) + box(-1, L + 1, *sorted((y + s * 2, y + s * 5)), -9.5, 1.5)
rail -= box(-1, L + 1, 0, 40, -19, -4)              # hollow air channel
add(tilted(rail, A, DECK), "aluminium", "tester")
add(tilted(box(2, L - 2, 0, 40, -18, -15), A, DECK), "aluminium", "tester")
holes = b.Part() + [cyl(1.5, (8 + 11 * i, y, 0), (0, 0, 1), .12) for i in range(20) for y in (12, 28)]
add(tilted(holes, A, DECK), "cap", "tester")
for x in (-1.6, L):
    for lo, hi in ((-10, -2), (42, 50)):
        add(tilted(box(x, x + 1.6, lo, hi, -18, 9.2, .3), A, DECK), "cap", "tester")
for x in (10, L - 22):
    add(tilted(box(x, x + 13, -12.5, -10, -24, 5, .8) + box(x, x + 13, 50, 52.5, -24, 5, .8), A, DECK), "zinc", "tester")
    add(tilted(cyl(7, (x + 6.5, -12.5, -4), (0, -1, 0), 2.5, .5), A, DECK), "steel", "tester")
add(tilted(cyl(9, (48, 14, -28), (0, 0, 1), 11, .6) + cyl(8, (48, 14, -23), (0, -1, 0), 18, .6), A, DECK), "steel", "tester")
add(tilted(cyl(9.4, (48, -4, -23), (0, -1, 0), 4, .6), A, DECK), "blue", "tester")
profile(441, -30.5, 166)                            # stands in front of the slide and holds it
bolt((432, -48, 28), "tester", (0, -1, 0), 12, 5)
add(cyl(17, (432, -48, 28), (0, -1, 0), 1.5), "steel", "tester")

A2, L2, Z2 = 4.5, 216, 46                           # slide for rejected workpieces
tray = box(0, L2, -8.5, 46.5, -9, 19, 1) - box(-1, L2 - 2, -3, 41, 0, 30) - box(L2 - 3, L2 + 1, -3, 41, 6, 30)
tray -= box(-1, L2 + 1, 4, 34, -10, -6)
add(tilted(tray, A2, Z2), "white", "tester")
for x0, x1 in ((341, 375), (480, 506)):
    top = Z2 - 8 - math.tan(math.radians(A2)) * (x1 - 312)
    add(box(x0, x1, -5, 43, 0, top, .8), "white", "tester")

# ==== Sensors around the lowered lift ========================================
stand = box(236, 305, 77, 81, 0, 94) + box(236, 305, 77, 112, 0, 4)
stand -= cyl(20, (252, 70, BASE + 12), (0, 1, 0), 20) + cyl(20, (286, 70, BASE + 12), (0, 1, 0), 20)
stand -= box(248, 292, 92, 98, -1, 5)
add(stand, "white", "tester")
bolt((270, 95, 4), "tester")
add(cyl(18, (252, 45, BASE + 12), (0, 1, 0), 74, 1), "blue", "tester")               # capacitive
add(cyl(14, (252, 119, BASE + 12), (0, 1, 0), 6, 1), "cap", "tester")
nut = b.extrude(b.RegularPolygon(14, 6), 4)
for y in (73, 81):
    add(b.Plane(origin=(252, y, BASE + 12), z_dir=(0, 1, 0)).location * nut, "cap", "tester")
way = np.array([.74, -.67, 0]) / np.linalg.norm([.74, -.67, 0])                      # inductive, on the slant
tip = np.array([228, 47, BASE + 4])
add(cyl(12, tip - way * 58, way, 58, .8) + cyl(10, tip - way * 63, way, 5, .8), "steel", "tester")
nut2 = b.extrude(b.RegularPolygon(9.8, 6), 4)
for d in (22, 29):
    add(b.Plane(origin=tuple(tip - way * d), z_dir=tuple(way)).location * nut2, "steel", "tester")
c = tip - way * 24
plate = b.Box(30, 3, 66).rotate(b.Axis.Z, math.degrees(math.atan2(way[1], way[0])) + 90).moved(b.Location((c[0], c[1], 33)))
add(plate - cyl(12.4, tip - way * 40, way, 40), "zinc", "tester")
# reflex light barrier across the lift, slanting from the front right to the back left
beam = np.array([207 - 297, 128 + 62, 0]) / math.hypot(90, 190)
turn = math.degrees(math.atan2(beam[1], beam[0])) - 90
at = lambda s, x, y: s.rotate(b.Axis.Z, turn).moved(b.Location((x, y, 0)))
mirror = box(-15, 15, 0, 3, 0, 158) + box(-15, 15, 0, 34, 0, 3)
add(at(mirror, 207, 128), "zinc", "tester")
add(at(box(-12, 12, -1.4, 0, 42, 156), 207, 128), "sensor", "tester")
post = box(-3, 0, -20, 14, 0, 148) + box(-3, 30, -20, 14, 0, 3)
for z in (12, 26, 104, 118, 132):
    post -= cyl(6, (-5, -3, z), (1, 0, 0), 10)
add(at(post, 290, -62), "zinc", "tester")
add(at(box(0, 13, -14, 10, 51, 86, 1), 290, -62), "sensor", "tester")
add(at(cyl(9, (6.5, -4, 41), (0, 0, 1), 11, .6), 290, -62), "steel", "tester")
add(at(cyl(9, (6.5, -4, 18), (0, 0, 1), 24, 1), 290, -62), "black", "tester")
add(at(cyl(2.6, (10, -14, 57), (0, -1, 0), .4), 290, -62), "led", "tester")
bolt((311, -67, 3), "tester")

# ==== Relays on the rail =====================================================
for i in range(6):
    x = 340 + i * 20.6
    add(box(x, x + 20, -262, -193, 8, 30, 1) + box(x + 1, x + 19, -249, -207, 30, 38), "black", "tester")
    add(box(x + 1.5, x + 18.5, -245, -211, 38, 66, 1), "glass", "tester")
    add(box(x + 5.5, x + 14.5, -238, -222, 38, 53, 1), "cream", "tester")
    add(box(x + 7, x + 13, -218, -214, 50, 56), "led" if i in (1, 4) else "green", "tester")
    for y in (-256, -199):
        for dx in (5.5, 14.5):
            add(cyl(5, (x + dx, y, 30), (0, 0, 1), .6), "steel", "tester")

export("testing", shared=True)
