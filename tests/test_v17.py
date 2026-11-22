"""v0.17: Also Export writes Back Marks, cut and crease files in the same
export as the main Content, each as its own file(s)."""
import os
import sys

import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import papercraft_pro as addon  # noqa: E402
from papercraft_pro import live  # noqa: E402
from papercraft_pro.core.assembly import MARK  # noqa: E402
from papercraft_pro.ops import export_contents, svg_documents, write_pages, write_pdf  # noqa: E402

OUT = os.path.join(ROOT, "tests", "out", "v17")
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))

bpy.ops.wm.read_factory_settings(use_empty=True)
addon.register()
ctx = bpy.context
bpy.ops.mesh.primitive_monkey_add()
monkey = ctx.active_object
props = monkey.papercraft
assert bpy.ops.papercraft.unfold() == {"FINISHED"}
entry = live.cached(monkey)
props.texture_mode = "COLOR"  # no bake in the test
props.assembly_page = True

# Nothing extra by default: exports exactly as before.
assert props.export_also == set() and export_contents(props) == ["PRINT"]
written = []
write_pages(ctx, monkey, entry, os.path.join(OUT, "solo.svg"), written=written)
assert all(os.path.basename(p).startswith("solo") for p in written)
assert not any("_back" in p or "_cut" in p for p in written)

# Print + Back + Cut + Crease in one go.
props.export_also = {"BACK", "CUT", "CREASE"}
assert export_contents(props) == ["PRINT", "BACK", "CUT", "CREASE"]
written = []
docs = write_pages(ctx, monkey, entry, os.path.join(OUT, "Suzanne.svg"), written=written)
names = sorted(os.path.basename(p) for p in written)
print(names)
pages = entry.lay.page_count
for suffix in ("", "_back", "_cut", "_crease"):
    mine = [n for n in names if n.startswith("Suzanne" + suffix + (".svg" if pages == 1 else "_"))
            and "_assembly" not in n]
    assert len(mine) == pages, (suffix, mine)
assert names.count("Suzanne_assembly.svg") == 1, "assembly page once, with the main Content"
assert docs == svg_documents(ctx, monkey, entry), "returns the main content's pages"

# Each file matches a single-content export of the same thing.
for content in ("BACK", "CUT", "CREASE"):
    alone = svg_documents(ctx, monkey, entry, content=content)
    path = os.path.join(OUT, "Suzanne_" + content.lower() + ".svg")
    if os.path.exists(path):
        assert open(path, encoding="utf-8").read() == alone[0]
    assert not any(MARK in d[:200] for d in alone)
back = svg_documents(ctx, monkey, entry, content="BACK")[0]
cut = svg_documents(ctx, monkey, entry, content="CUT")[0]
assert back != cut and "<image" not in cut
print("SVG: print, back, cut and crease written in one export")

# The main Content isn't written twice when it's also ticked.
props.export_content = "BACK"
props.export_also = {"BACK", "LINES"}
assert export_contents(props) == ["BACK", "LINES"]

# PDF: one file per content.
props.export_content = "PRINT"
props.export_also = {"BACK", "LINES"}
written = []
path = write_pdf(ctx, monkey, entry, os.path.join(OUT, "Suzanne.pdf"), written=written)
assert [os.path.basename(p) for p in written] == ["Suzanne.pdf", "Suzanne_back.pdf", "Suzanne_lines.pdf"]
assert path == written[0]
for p in written:
    with open(p, "rb") as fh:
        assert fh.read(5) == b"%PDF-"
print("PDF:", [os.path.basename(p) for p in written])

# Through the operators.
props.export_also = {"CUT"}
assert bpy.ops.papercraft.export_svg(filepath=os.path.join(OUT, "op.svg")) == {"FINISHED"}
assert os.path.exists(os.path.join(OUT, "op_cut.svg" if pages == 1 else "op_cut_page01.svg"))
assert bpy.ops.papercraft.export_pdf(filepath=os.path.join(OUT, "op.pdf")) == {"FINISHED"}
assert os.path.exists(os.path.join(OUT, "op_cut.pdf"))

addon.unregister()
print("V17 OK")
