"""v0.19: Mark Fold (folds on a model made flat, as its dieline) and
Cutter Colours for the cut / crease files."""
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import papercraft_pro as addon  # noqa: E402
from papercraft_pro import editor, live  # noqa: E402
from papercraft_pro.core.unfold import KIND_CUT, KIND_FOLD  # noqa: E402
from papercraft_pro.ops import cutter_colors, svg_documents  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
addon.register()
ctx = bpy.context

# A flat strip of four panels, 1 x 4 units: a box side wall laid flat.
verts = [(x, y, 0.0) for y in (0, 1) for x in range(5)]
faces = [(i, i + 1, i + 6, i + 5) for i in range(4)]
mesh = bpy.data.meshes.new("Strip")
mesh.from_pydata(verts, [], faces)
strip = bpy.data.objects.new("Strip", mesh)
ctx.collection.objects.link(strip)
ctx.view_layer.objects.active = strip
strip.select_set(True)
props = strip.papercraft
props.texture_mode = "WHITE"
assert len(mesh.polygons) == 4
inner = [e.index for e in mesh.edges
         if len({p.index for p in mesh.polygons if e.key in p.edge_keys}) == 2]
assert len(inner) == 3


def crease_paths(doc):
    return sum(doc.split(f'<g id="{layer}"')[1].split("</g>")[0].count("<path")
               for layer in ("mountain", "valley") if f'<g id="{layer}"' in doc)


assert bpy.ops.papercraft.unfold() == {"FINISHED"}
entry = live.cached(strip)
props.export_content = "LINES"
assert crease_paths(svg_documents(ctx, strip, entry)[0]) == 0, "flat: no folds to draw yet"

# ------------------------------------------------ mark them in Edit Mode
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_mode(type="EDGE")
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
for i in inner[:2]:
    mesh.edges[i].select = True
bpy.ops.object.mode_set(mode="EDIT")
assert bpy.ops.papercraft.mark_fold(kind="MOUNTAIN") == {"FINISHED"}
bpy.ops.mesh.select_all(action="DESELECT")
bpy.ops.object.mode_set(mode="OBJECT")
mesh.edges[inner[2]].select = True
mesh.edges[inner[2]].use_seam = True  # even a seam: the fold mark wins
bpy.ops.object.mode_set(mode="EDIT")
assert bpy.ops.papercraft.mark_fold(kind="VALLEY") == {"FINISHED"}
bpy.ops.object.mode_set(mode="OBJECT")
assert not mesh.edges[inner[2]].use_seam, "marking a fold clears its seam"

assert bpy.ops.papercraft.unfold() == {"FINISHED"}
entry = live.cached(strip)
assert len(entry.src.folds) == 3
assert sorted(entry.src.folds.values()) == ["mountain", "mountain", "valley"]
assert len(entry.res.islands) == 1
for k in entry.src.folds:
    assert entry.res.edges[k].kind == KIND_FOLD
print("Mark Fold: 2 mountain + 1 valley on a flat strip, one piece, nothing cut")

# ------------------------------------------------ drawn, in the marked direction
lines = svg_documents(ctx, strip, entry)[0]
assert crease_paths(lines) == 3
props.export_content = "PRINT"
props.fold_min_angle = 5.0  # however flat, marked folds are drawn
doc = svg_documents(ctx, strip, entry)[0]
mountain = doc.split('<g id="mountain"')[1].split("</g>")[0].count("<path")
valley = doc.split('<g id="valley"')[1].split("</g>")[0].count("<path")
assert (mountain, valley) == (2, 1), (mountain, valley)
print("drawn as creases however flat: print shows 2 mountain, 1 valley")

# ------------------------------------------------ cutter colours
props.export_content = "LINES"
assert props.cutter_colors == "GREEN_BLUE" and cutter_colors(props) == ("#00ff00", "#0000ff")
assert "stroke:#00ff00" in lines and "stroke:#0000ff" in lines
assert "#ff0000" not in lines and "stroke:#000000" not in lines
for preset, (cut, crease) in (("BLACK_RED", ("#000000", "#ff0000")),
                              ("RED_BLUE", ("#ff0000", "#0000ff"))):
    props.cutter_colors = preset
    doc = svg_documents(ctx, strip, entry)[0]
    assert f"stroke:{cut}" in doc and f"stroke:{crease}" in doc, preset
props.cutter_colors = "CUSTOM"
props.cut_color = (1.0, 0.5, 0.0)
props.crease_color = (0.0, 0.5, 1.0)
doc = svg_documents(ctx, strip, entry)[0]
assert "stroke:#ff8000" in doc and "stroke:#0080ff" in doc
props.export_content = "CUT"
assert "stroke:#ff8000" in svg_documents(ctx, strip, entry)[0]
props.export_content = "CREASE"
assert "stroke:#0080ff" in svg_documents(ctx, strip, entry)[0]
props.export_content = "BACK"
back = svg_documents(ctx, strip, entry)[0]
assert "#ff8000" not in back, "Back Marks stay black"
props.cutter_colors = "GREEN_BLUE"
print("Cutter Colours: Green / Blue default, presets and custom, in Cut, Crease and Cut + Crease")

# ------------------------------------------------ Edit Cuts: cutting a marked fold
props.export_content = "LINES"
key = next(iter(entry.src.folds))
assert editor.apply_pick(strip, editor.Pick("cut", key), entry)
assert bpy.ops.papercraft.unfold() == {"FINISHED"}
entry = live.cached(strip)
assert key not in entry.src.folds and entry.res.edges[key].kind == KIND_CUT
assert len(entry.res.islands) == 2
print("Edit Cuts: cutting a marked fold takes the mark off")

# ------------------------------------------------ Clear
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
assert bpy.ops.papercraft.mark_fold(kind="CLEAR") == {"FINISHED"}
bpy.ops.object.mode_set(mode="OBJECT")
assert bpy.ops.papercraft.unfold() == {"FINISHED"}
assert live.cached(strip).src.folds == {}
print("Clear removes the marks")

addon.unregister()
print("V19 OK")
