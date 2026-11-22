"""v0.18: butt folds and butt joins for thick board. The cut on the back
sits to one side of the line (a full-depth rebate, liner kept); the other
board runs through."""
import math
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import papercraft_pro as addon  # noqa: E402
from papercraft_pro import editor, live, ui  # noqa: E402
from papercraft_pro.core import board as B  # noqa: E402
from papercraft_pro.core import geom as G  # noqa: E402
from papercraft_pro.core.unfold import KIND_CUT, KIND_FOLD  # noqa: E402
from papercraft_pro.ops import svg_documents, write_pdf  # noqa: E402

OUT = os.path.join(ROOT, "tests", "out")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
addon.register()
ctx = bpy.context


def near(a, b, tol=1e-6):
    return abs(a - b) < tol


# ------------------------------------------------------------ formulas
r = math.radians
assert near(B.butt_rebate(5, r(90)), 5.0) and near(B.butt_trim(5, r(90)), 0.0)
assert near(B.butt_rebate(5, r(30)), 2.5), "shallow: t*sin(a)"
assert near(B.butt_rebate(5, r(120)), 5 * math.tan(r(60))), "sharp: t*tan(a/2)"
assert near(B.butt_trim(5, r(120)), 5 / math.tan(r(60))), "sharp: the through board is bevelled"
assert near(B.butt_rebate(5, 0), 0.0)


def overlap(angle, t=1.0, length=20.0):
    """Cross-section check: after the cuts, do the two boards still collide?
    Board A lies along +x (outside face y=0, back y=t); B is folded up by
    `angle` about the outside corner."""
    w, trim = B.butt_rebate(t, angle), B.butt_trim(t, angle)
    a_poly = [(0, 0), (length, 0), (length, t), (trim, t)]  # trimmed back
    u = (-math.cos(angle), math.sin(angle))  # along B, away from the corner
    n = (math.sin(angle), math.cos(angle))  # B's back side
    b_poly = [G.add2(G.mul2(u, s), G.mul2(n, h)) for s, h in
              ((w, 0), (length, 0), (length, t), (w, t))]
    return G.polygons_overlap(a_poly, b_poly, 1e-6), G.polygons_overlap(
        a_poly, [G.add2(G.mul2(u, s), G.mul2(n, h)) for s, h in
                 ((w * 0.9, 0), (length, 0), (length, t), (w * 0.9, t))], 1e-6)


for deg in (20, 45, 60, 90, 110, 135, 160):
    clear, tighter = overlap(r(deg))
    assert not clear, f"{deg} deg: boards collide"
    assert tighter, f"{deg} deg: the rebate is wider than it needs to be"
print("formulas: 90 deg in 5 mm -> 5 mm rebate, no trim; 20-160 deg clear and as tight as can be")

# ------------------------------------------------------------ a box in 5 mm board
bpy.ops.mesh.primitive_cube_add()
cube = ctx.active_object
props = cube.papercraft
props.texture_mode = "WHITE"
props.scale_mode = "RATIO"
props.ratio = 40.0  # 80 mm cube
props.board = "FLUTE5"
props.fold_style = "BUTT"
props.join_style = "BUTT"
assert bpy.ops.papercraft.unfold() == {"FINISHED"}
entry = live.cached(cube)
res, lay = entry.res, entry.lay
assert lay.tabs == [], "butt-joined board has no glue tabs"
side = 80.0
folds = [k for k, i in res.edges.items() if i.kind == KIND_FOLD]
seams = [k for k, i in res.edges.items() if i.kind == KIND_CUT and len(i.uses) == 2]
m = B.board_marks(res, lay, 5.0, "BUTT", "BUTT")[0]
assert len(m["rebate_fold"]) == len(folds), "the fold line is marked once per fold"
assert len(m["rebate_line"]) == len(folds) + len(seams), "one rebate per fold and per seam"
assert m["bevel_back"] == [] and m["groove_back"] == [], "square corners: nothing else"
for poly in m["rebate_back"]:
    assert near(abs(G.polygon_area(poly)), 5.0 * side, 1e-4), "a 5 mm strip, full length"


def dist(p, a, b):
    d = G.sub2(b, a)
    return abs(d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])) / G.len2(d)


for a, b in m["rebate_line"]:
    assert near(G.len2(G.sub2(b, a)), side, 1e-4)
for a, b in m["rebate_fold"]:  # each fold has its rebate 5 mm to one side
    hits = [s for s in m["rebate_line"] if near(dist(s[0], a, b), 5.0, 1e-4)
            and near(dist(s[1], a, b), 5.0, 1e-4)]
    assert len(hits) >= 1
sides = B.butt_sides(res, sorted(seams))
assert set(sides) == set(seams)
print(f"box: {len(folds)} folds and {len(seams)} seams, each rebated 5 mm on one side only")

# Shift+click in Edit Cuts swaps the side.
key = folds[0]
before = list(m["rebate_line"])
assert editor._butt_edge(props, res.edges[key])
assert editor.apply_pick(cube, editor.Pick("butt", key), entry)
entry = live.get_or_build(ctx, cube, force=True)
m2 = B.board_marks(entry.res, entry.lay, 5.0, "BUTT", "BUTT", 0.0, live._keys(entry.src.flips))[0]
moved = [s for s in m2["rebate_line"] if s not in before]
assert len(moved) == 1, "one rebate moved to the other side of its fold"
seam = seams[0]
assert editor._butt_edge(props, entry.res.edges[seam])
assert editor.apply_pick(cube, editor.Pick("butt", seam), entry)
entry = live.get_or_build(ctx, cube, force=True)
flipped = B.butt_sides(entry.res, sorted(seams), live._keys(entry.src.flips))
assert flipped[seam] != sides[seam] and all(flipped[k] == sides[k] for k in seams if k != seam)
print("Shift+click: swaps the rebate to the other side, for folds and seams")
# Plain Mitre/V-groove edges aren't butt edges.
props.fold_style, props.join_style = "VGROOVE", "MITRE"
assert not editor._butt_edge(props, entry.res.edges[key])
props.fold_style, props.join_style = "BUTT", "BUTT"

# ------------------------------------------------------------ back page and PDF
props.export_content = "BACK"
entry = live.get_or_build(ctx, cube, force=True)
back = svg_documents(ctx, cube, entry)[0]
assert '<g id="rebate"' in back and "purple: butt rebate" in back
assert "orange" not in back and "blue: V-grooves" not in back, "legend lists only what's there"
body = back.split('<g id="rebate"')[1].split("</g>")[0]
assert body.count("<polygon") == len(folds) + len(seams)
with open(os.path.join(OUT, "v18_cube_back.svg"), "w") as fh:
    fh.write(back)
path = write_pdf(ctx, cube, entry, os.path.join(OUT, "v18_cube.pdf"))
assert path.endswith("_back.pdf") and open(path, "rb").read().startswith(b"%PDF")
print("Back Marks: purple rebates with their fold lines, legend, PDF")

# ------------------------------------------------------------ a house: sharper corners
bpy.ops.mesh.primitive_cube_add(location=(4, 0, 0))
house = ctx.active_object
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for v in house.data.vertices:
    if v.co.z > 0 and v.co.y > 0:
        v.co.y = 0.0  # pull the top back edge over: a lean-to roof
house.data.update()
hp = house.papercraft
hp.texture_mode = "WHITE"
hp.scale_mode = "RATIO"
hp.ratio = 40.0
hp.board = "FLUTE5"
hp.fold_style = "BUTT"
hp.join_style = "BUTT"
ctx.view_layer.objects.active = house
assert bpy.ops.papercraft.unfold() == {"FINISHED"}
he = live.cached(house)
sharp = [i for i in he.res.edges.values() if len(i.uses) == 2 and i.angle > r(91)]
assert sharp, "the roof meets a wall at a corner sharper than square"
hm = B.board_marks(he.res, he.lay, 5.0, "BUTT", "BUTT")[0]
assert len(hm["bevel_back"]) == len(sharp), "each sharp corner's through board is trimmed"
print(f"house: {len(sharp)} corner(s) sharper than square trim the through board")

# ------------------------------------------------------------ the panel guide
assert os.path.exists(os.path.join(ROOT, "papercraft_pro", "icons", "fold_butt.png"))
calls = []


class Stub:
    def __getattr__(self, name):
        def f(*a, **k):
            calls.append((name, a, k))
            return Stub()
        return f

    def __setattr__(self, name, value):
        calls.append(("set", name, value))


panel = type("P", (), {"layout": Stub()})()
context = type("C", (), {"active_object": cube, "scene": ctx.scene, "mode": "OBJECT"})()
ui.PAPERCRAFT_PT_material.draw(panel, context)
labels = [c[2].get("text", c[1][0] if c[1] else "") for c in calls if c[0] == "label"]
assert any("one piece rebated 5.0 mm" in t for t in labels)
assert any("rebate 5.0 mm on one side" in t for t in labels)
if ui._previews is not None:
    icons = [c for c in calls if c[0] == "template_icon"]
    assert len(icons) == 4, "two folds, two joins"
    # Icon numbers are only handed out with a window; the images must load.
    assert all(tuple(ui._previews[n].image_size) == (256, 256) for n in ui._GUIDES)
print("Material panel: butt sizes, Shift+click hint"
      + (", the four pictures" if ui._previews is not None else " (no previews headless)"))

addon.unregister()
print("V18 OK")
