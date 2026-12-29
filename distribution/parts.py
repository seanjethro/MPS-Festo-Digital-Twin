"""Station parts drawn from Festo's published dimension tables (mm). Not Festo CAD files.

  python parts.py      writes parts/*.step

Letters follow the tables in Festo's catalogues DSR, DSNU, LFR, VAS and SME-10M (2025) and CPV (2026). Shapes the
tables do not dimension, such as grips and roundings, are read off the drawings.
"""
import math
from pathlib import Path

import build123d as b

MIN = (b.Align.CENTER, b.Align.CENTER, b.Align.MIN)


def cyl(d, p, axis, length):
    return b.Plane(origin=p, z_dir=axis).location * b.Cylinder(d / 2, length, align=MIN)


def box(x0, x1, y0, y1, z0, z1):
    return b.Box(x1 - x0, y1 - y0, z1 - z0).moved(b.Location(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))


def dsr_16():
    """DSR-16-180-P, part 11910. Shaft along -y through the origin, foot below, body front at y = 0."""
    B1, B2, B3, D1, D2, D3 = 30, 46, 78, 10, 17, 24
    H1, H2, H3, L1, L2, L5, L6, S1, S2 = 27, 20.5, 56.5, 75.8, 29, 22.5, 2.1, 5.5, 10
    R, foot = H3 - H1, 13.4
    f = box(-B3 / 2, B3 / 2, 0, L5, -H1, -H1 + foot)
    f = b.chamfer(f.edges().filter_by(b.Axis.Z), 6.8)
    dome = cyl(2 * R, (0, 0, 0), (0, 1, 0), L5)
    dome = b.fillet(dome.edges(), 3) - box(-60, 60, -5, 60, -60, -H1 + foot - 1)
    side = box(-37, 37, 2, L5 - 2, -H1 + foot - 1, -5)
    side = b.fillet(side.edges().filter_by(b.Axis.Y).group_by(b.Axis.Z)[-1], 7)
    body = f + side + dome
    for s in (-1, 1):
        body -= cyl(S1, (s * B2 / 2, -1, -H2), (0, 1, 0), L5 + 2)
        body -= cyl(S2, (s * B2 / 2, L5 - 5, -H2), (0, 1, 0), 6)
        body -= cyl(8.5, (s * 33, L5 / 2, -H1 - 1), (0, 0, 1), 6)         # screw seats in the ends of the foot
        body -= cyl(4.5, (s * 33, L5 / 2, -H1 - 1), (0, 0, 1), foot + 3)
        body -= cyl(4.2, (s * B1 / 2, L5 / 2 - 2, -H1 - 1), (0, 0, 1), 7)  # M5 air ports
    body -= cyl(2 * R + 4, (0, L5 / 2 - .4, 0), (0, 1, 0), .8) - cyl(2 * R - 1, (0, L5 / 2 - 1, 0), (0, 1, 0), 2) \
        - box(-60, 60, 0, L5, -60, -5)                                     # joint line round the dome
    shaft = cyl(D1, (0, 0, 0), (0, -1, 0), L2) + box(-1.5, 1.5, -26, -8, 0, 6.2)
    collar = cyl(D3, (0, 0, 0), (0, -1, 0), L6) + cyl(D2, (0, 0, 0), (0, -1, 0), 4)
    back = L1 - L2 - L5
    cover = cyl(49, (0, L5 + 3, 0), (0, 1, 0), back - 3)
    cover = b.fillet(cover.edges().group_by(b.Axis.Y)[-1], 3)
    for i in range(12):
        a = math.tau * i / 12
        cover -= cyl(8, (26.6 * math.cos(a), L5 + 12, 26.6 * math.sin(a)), (0, 1, 0), 30)
    return {"body": body, "shaft": shaft + collar, "cover": cover + cyl(44, (0, L5 - 1, 0), (0, 1, 0), 5)}


def dsnu_8_80():
    """DSNU-8-80-P-A, part 19181. Axis along y, rear face of the body at y = 0, rod retracted."""
    stroke = 80
    AM, BE, BF, CD, D, D4, E, EW, G, KV, KW, L2, PL, WF = 12, 12, 12, 4, 16, 9.3, 14, 8, 10, 19, 6, 46, 6, 16
    MM, XC, ZJ, L = 4, 64, 62, L2 + stroke
    body = cyl(D4, (0, 0, 0), (0, 1, 0), L)
    for y in (0, L - G):                                                   # round heads with four flats
        body += cyl(D, (0, y, 0), (0, 1, 0), G) & box(-E / 2, E / 2, y, y + G, -E / 2, E / 2)
    for y in (PL, L - PL):
        body -= cyl(4.2, (0, y, 3.5), (0, 0, 1), 8)                        # M5 ports
    body += b.chamfer(cyl(BE, (0, L, 0), (0, 1, 0), BF).edges().group_by(b.Axis.Y)[-1], .8)
    rear = b.chamfer(cyl(BE, (0, -BF, 0), (0, 1, 0), BF).edges().group_by(b.Axis.Y)[0], .8)
    rear &= box(-EW / 2, EW / 2, -BF, 0, -9, 9)
    body += rear - cyl(CD, (-9, ZJ - XC - 2, 0), (1, 0, 0), 18)      # swivel eye
    nut = b.extrude(b.Plane(origin=(0, L + 3, 0), z_dir=(0, 1, 0)) * b.RegularPolygon(KV / 2, 6, major_radius=False), KW)
    rod = cyl(MM, (0, L - stroke, 0), (0, 1, 0), stroke + WF + AM)
    return {"body": body, "nut": nut - cyl(BE, (0, L, 0), (0, 1, 0), 20), "rod": rod}


def lfr_mini():
    """LFR-1/8-D-MINI-A, part 159634. Axis along z, centre of the gauge at the origin, gauge towards -y."""
    B1, B2, B3, B4, B6 = 64, 20, 76, 52, 40
    D2, D5, D9, L1, L2, L3, L5, L6, L11 = 31, 39, 38, 192.9, 40, 15, 69, 20, 11
    base = L5 - L1
    knob = b.Cone(D2 / 2 + 1, D2 / 2 - .5, 34, align=MIN).moved(b.Location((0, 0, L5 - 34)))
    knob = b.fillet(knob.edges().group_by(b.Axis.Z)[-1], 2.6)
    for i in range(16):
        a = math.tau * i / 16
        knob -= cyl(2.6, (17 * math.cos(a), 17 * math.sin(a), L5 - 31), (0, 0, 1), 40)
    ring = cyl(36, (0, 0, L2 / 2 + 3), (0, 0, 1), L5 - 34 - L2 / 2 - 3)
    head = b.fillet(cyl(B6, (0, 0, -L2 / 2), (0, 0, 1), L2).edges(), 1.5) + cyl(35, (0, 0, L2 / 2 - 1), (0, 0, 1), 5)
    head += box(-B1 / 2, B1 / 2, -13, 13, -L6 / 2 - 2, L6 / 2 + 2)
    head -= cyl(8.6, (-40, 0, 0), (1, 0, 0), 80)                           # G1/8 through line
    for x in (-B4 / 2, B4 / 2):
        for z in (-L11 / 2, L11 / 2):
            head -= cyl(3.3, (x, -20, z), (0, 1, 0), 40)
    top = cyl(38, (0, 0, -57), (0, 0, 1), 58 - L2 / 2)
    low = b.fillet(cyl(D9 - 1.5, (0, 0, base), (0, 0, 1), -57 - base).edges().group_by(b.Axis.Z)[0], 4)
    guard = top + low
    for i in range(4):                                                     # slots in the metal bowl guard
        for z0, z1 in ((-52, -28), (-104, -72)):
            slot = b.Box(9, 5, z1 - z0).moved(b.Location((0, 19, (z0 + z1) / 2)))
            guard -= slot.rotate(b.Axis.Z, 45 + 90 * i)
    drain = cyl(20, (0, 0, base - 5), (0, 0, 1), 5) + cyl(5.6, (0, 0, base - L3), (0, 0, 1), L3)
    front = B2 - B3
    gauge = cyl(11, (0, -18, 0), (0, -1, 0), -18 - front - 22) + cyl(D5, (0, front + 22, 0), (0, -1, 0), 22)
    return {"knob": knob, "ring": ring, "head": head, "guard": guard, "drain": drain, "gauge": gauge}


def vas_8():
    """VAS-8-M5-PUR-B, part 1396086. Lip at z = 0. The exact model on the station is a guess from its blue colour."""
    D, D1, D2, L, L1, L2, L3, AF = 5, 2, 8, 19, 11.3, 2.85, 16.15, 8
    z = L - L1
    stem = b.extrude(b.Plane((0, 0, z + .6)) * b.RegularPolygon(AF / 2, 6, major_radius=False), L3 - z - 1.4)
    stem += cyl(7.4, (0, 0, L3 - .8), (0, 0, 1), .8) + cyl(D, (0, 0, L3), (0, 0, 1), L2)
    cup = b.Cone(D2 / 2, 2.6, 3.4, align=MIN) + cyl(6, (0, 0, 3), (0, 0, 1), z - 2.4)
    cup -= b.Cone(D2 / 2 - .5, D1 / 2, 2.6, align=MIN)
    bore = cyl(D1, (0, 0, -1), (0, 0, 1), L + 2)
    return {"cup": cup - bore, "stem": stem - bore}


def sme_10m():
    """SME-10M reed switch without cable, along x. The exact model on the station is a guess."""
    B1, D1, H1, L3 = 3, 2.15, 4.6, 26.6
    body = b.fillet(box(0, L3, -B1 / 2, B1 / 2, 0, H1).edges().filter_by(b.Axis.X), .6)
    body -= cyl(2.4, (6, 0, H1 - .8), (0, 0, 1), 2)
    return {"body": body, "cable": cyl(D1, (L3, 0, H1 / 2), (1, 0, 0), 12)}


def cpv10():
    """CPV10 valve terminal with three valves. Only the outside size is official; the faces are simplified."""
    L1, L4, L5 = 60, 71, 52.8
    out = {}
    for i, x in enumerate((0, L1 - 15)):
        out[f"end_plate_{i + 1}"] = b.fillet(box(x, x + 15, 0, L5, 0, L4).edges().filter_by(b.Axis.Z), 1)
    for i in range(3):
        x = 15 + 10 * i
        v = b.chamfer(box(x + .1, x + 9.9, .6, L5 - .6, 1, L4 - .5).edges().filter_by(b.Axis.Y), .5)
        for y in (15, 38):
            v -= cyl(3, (x + 5, y, L4 - 1.5), (0, 0, 1), 3)                # manual overrides
        v -= cyl(7, (x + 5, L5 - 6, 52), (0, 1, 0), 10)                    # air port
        out[f"valve_{i + 1}"] = v
    return out


PARTS = {"DSR-16-180-P_11910": dsr_16, "DSNU-8-80-P-A_19181": dsnu_8_80, "LFR-18-D-MINI-A_159634": lfr_mini,
         "VAS-8-M5-PUR-B_1396086": vas_8, "SME-10M": sme_10m, "CPV10-3-valves": cpv10}

if __name__ == "__main__":
    out = Path(__file__).parent / "parts"
    out.mkdir(exist_ok=True)
    for name, make in PARTS.items():
        solids = []
        for label, shape in make().items():
            for s in shape.solids():
                s.label = label
                solids.append(s)
        whole = b.Compound(label=name, children=solids)
        assert all(s.is_valid for s in solids), name
        b.export_step(whole, out / f"{name}.step")
        back = b.import_step(out / f"{name}.step").bounding_box().size
        print(name, [round(v, 1) for v in (back.X, back.Y, back.Z)])
