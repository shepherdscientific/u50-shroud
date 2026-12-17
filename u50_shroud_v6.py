"""
Alveo U50 tail-end cooling shroud — parametric (CadQuery).

Coordinates (card frame):
  X : along card length. X=0 is the card's TAIL end (far from the I/O bracket).
      +X points away from the card (toward the case front). Sleeve sits at X<0.
  Y : card height. Y=0 = bottom of the gold fingers. Card top edge at CARD_H.
  Z : card thickness. Z=0 = secondary (back) face, Z=CARD_T = primary face
      (red heatsink cover). In a tower case +Z points DOWN (toward PSU shroud).

Airflow: fans PUSH air into the duct -> through heatsink -> out the I/O bracket
(the U50's only supported direction is front-to-back).

Run:  python3 u50_shroud_v6.py      -> writes STL + STEP next to this file
"""
import cadquery as cq
from pathlib import Path

# ---------------- Card envelope (DS965 / PCIe CEM low-profile) ----------------
PCB_T      = 1.57
PRIMARY_H  = 14.47      # component/heatsink side max height above PCB
SECONDARY_H= 2.67       # back side max height
CARD_T     = 19.0   # measured (datasheet envelope 18.71)
CARD_H     = 68.33      # measured (datasheet 68.90)
TAIL_TOP   = 66.05       # measured: top edge at the tail is recessed ~3.9 mm for the last ~24 mm
TAIL_PCB_BOTTOM = 11.35  # measured: PCB bottom edge at the tail, above the bottom of the gold fingers

# ---------------- Measure-and-tweak parameters ----------------
CLR        = 0.5    # per-side clearance; includes ~0.27/side printer undersize (fit test v2 printed 52.0 vs 52.55 modelled)
WALL       = 2.0
SLEEVE_LEN = 12.0   # how far the sleeve slides over the card tail (latch tab starts ~17 mm from tail)
CLR_BOTTOM = 0.8    # extra room under the PCB edge (maintenance header sits at the bottom edge)
TRANS_LEN  = 40.0   # rectangle -> round transition length

# ---------------- Fans ----------------
FAN        = 40.0
FAN_BORE   = 38.0
FAN_HOLE_PITCH = 32.0
SCREW_D    = 2.8    # 2.8 = self-tap M3 ; set 4.0 for M3 heat-set inserts
FLANGE_T   = 8.0    # thicker flange: screw holes stay inside it, clear of the duct walls
FAN_CY     = 40.0                      # fan centre height (Y)
FAN_CZ     = CARD_T + CLR - FAN / 2    # fan face flush with primary side -> extends UP (toward GPU), not down

STOP_RIB   = 1.5    # card-stop ribs at X=0
CRUSH_H    = 0.4    # crush-rib height (interference ~0.15-0.2 mm after printer undersize)
CRUSH_W    = 1.5
LEAD_IN    = 1.0    # entry chamfer on the sleeve opening

out = Path(__file__).parent

def yz(x):
    """Workplane parallel to the card's tail face at position x, local coords = (Y, Z)."""
    return cq.Workplane(cq.Plane(origin=(x, 0, 0), xDir=(0, 1, 0), normal=(1, 0, 0)))

# Inner rectangle at the tail face
in_y0, in_y1 = TAIL_PCB_BOTTOM - CLR_BOTTOM, TAIL_TOP + CLR
in_z0, in_z1 = -CLR, CARD_T + CLR
in_cy, in_cz = (in_y0 + in_y1) / 2, (in_z0 + in_z1) / 2
in_w, in_t   = in_y1 - in_y0, in_z1 - in_z0

# ---------- sleeve (closed box: top, bottom and both faces) ----------
sleeve_outer = (yz(-SLEEVE_LEN)
    .center(in_cy, in_cz)
    .rect(in_w + 2 * WALL, in_t + 2 * WALL)
    .extrude(SLEEVE_LEN))
sleeve_inner = (yz(-SLEEVE_LEN - 1)
    .center(in_cy, in_cz)
    .rect(in_w, in_t)
    .extrude(SLEEVE_LEN + 1.01))
sleeve = sleeve_outer.cut(sleeve_inner)

# ---------- transition duct (loft rect -> square outside, rect -> circle inside) ----------
out_rect = (in_w + 2 * WALL, in_t + 2 * WALL, in_cy, in_cz)
flange_sq = FAN + 4

outer = (yz(0).center(out_rect[2], out_rect[3]).rect(out_rect[0], out_rect[1])
         .workplane(offset=TRANS_LEN).center(FAN_CY - out_rect[2], FAN_CZ - out_rect[3])
         .rect(flange_sq, flange_sq).loft(ruled=False))
inner = (yz(-0.01).center(in_cy, in_cz).rect(in_w, in_t)
         .workplane(offset=TRANS_LEN + 0.02).center(FAN_CY - in_cy, FAN_CZ - in_cz)
         .circle(FAN_BORE / 2).loft(ruled=False))
duct = outer.cut(inner)

# ---------- fan flange ----------
pts = [(sx * FAN_HOLE_PITCH / 2, sz * FAN_HOLE_PITCH / 2) for sx in (-1, 1) for sz in (-1, 1)]
flange = (yz(TRANS_LEN - 0.5).center(FAN_CY, FAN_CZ)
          .rect(flange_sq, flange_sq).circle(FAN_BORE / 2 + 0.25).extrude(FLANGE_T + 0.5))
SCREW_DEPTH = FLANGE_T       # blind, flange only. Use M3x35 (30 mm of fans + 5 mm bite)
screw_holes = (yz(TRANS_LEN + FLANGE_T - SCREW_DEPTH).center(FAN_CY, FAN_CZ)
               .pushPoints(pts).circle(SCREW_D / 2).extrude(SCREW_DEPTH + 0.1))

# ---------- card-stop ribs at X=-2..0 inside the sleeve (top edge + both faces) ----------
ribs = (cq.Workplane("XY")
    .add(cq.Workplane("XY").box(2, in_w * 0.6, STOP_RIB, centered=(False, True, False))
         .translate((-2, in_cy + in_w * 0.15, in_z0)))          # rib on secondary face side
    .add(cq.Workplane("XY").box(2, in_w * 0.6, STOP_RIB, centered=(False, True, False))
         .translate((-2, in_cy + in_w * 0.15, in_z1 - STOP_RIB)))  # rib on primary face side
    .add(cq.Workplane("XY").box(2, STOP_RIB, in_t, centered=(False, False, True))
         .translate((-2, in_y1 - STOP_RIB, in_cz))))             # rib under the top wall
rib_solid = None
for o in ribs.vals():
    s = cq.Workplane("XY").add(o)
    rib_solid = s if rib_solid is None else rib_solid.union(s)

# ---------- crush ribs (friction grip) on both faces + top edge ----------
rx0, rx1 = -SLEEVE_LEN + LEAD_IN + 0.5, -2.0
crush = None
for yc in (in_cy - in_w * 0.3, in_cy + in_w * 0.3):
    for z0 in (in_z0, in_z1 - CRUSH_H):
        b = cq.Workplane("XY").box(rx1 - rx0, CRUSH_W, CRUSH_H + 0.01, centered=(False, True, False)).translate((rx0, yc, z0 - (0.01 if z0 == in_z0 else 0)))
        crush = b if crush is None else crush.union(b)
crush = crush.union(cq.Workplane("XY").box(rx1 - rx0, CRUSH_H + 0.01, CRUSH_W, centered=(False, False, True)).translate((rx0, in_y1 - CRUSH_H, in_cz)))

# ---------- lead-in chamfer at the sleeve entry ----------
lead = (yz(-SLEEVE_LEN - 0.01).center(in_cy, in_cz).rect(in_w + 2 * LEAD_IN, in_t + 2 * LEAD_IN)
        .workplane(offset=LEAD_IN).rect(in_w, in_t).loft())

shroud = sleeve.union(duct).union(flange).union(rib_solid).union(crush).cut(screw_holes).cut(lead).clean()

# ---------- fit-test ring: first 8 mm of the sleeve only ----------
fit = sleeve.union(crush).cut(lead).intersect(yz(-SLEEVE_LEN).center(in_cy, in_cz).rect(200, 200).extrude(8))

# Print orientation: fan flange flat on the bed, sleeve pointing up (no supports).
def to_print(w):
    return w.rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, TRANS_LEN + FLANGE_T))

cq.exporters.export(to_print(shroud), str(out / "u50_shroud.stl"), tolerance=0.01, angularTolerance=0.05)
cq.exporters.export(shroud, str(out / "u50_shroud.step"))
cq.exporters.export(fit.rotate((0, 0, 0), (0, 1, 0), -90), str(out / "u50_fit_test.stl"))

bb = shroud.val().BoundingBox()
print(f"card T={CARD_T:.2f}  sleeve inner {in_w:.2f} x {in_t:.2f} mm")
print(f"bbox X {bb.xmin:.1f}..{bb.xmax:.1f}  Y {bb.ymin:.1f}..{bb.ymax:.1f}  Z {bb.zmin:.1f}..{bb.zmax:.1f}")
print(f"inlet area rect {in_w*in_t:.0f} mm2, fan bore {3.1416*(FAN_BORE/2)**2:.0f} mm2")
print("solids:", len(shroud.solids().vals()), "valid:", shroud.val().isValid(), " volume cm3:", round(shroud.val().Volume() / 1000, 1))
