# SPDX-License-Identifier: GPL-3.0-or-later
import os

import bpy
from bpy.props import EnumProperty, IntProperty, StringProperty
from bpy_extras.io_utils import ExportHelper

from . import build, live
from . import targets as T
from .core.svg import export_pages
from .textures import textures_for


class _NeedsModel:
    @classmethod
    def poll(cls, context):
        return T.target(context) is not None


class PAPERCRAFT_OT_unfold(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.unfold"
    bl_label = "Unfold"
    bl_description = "Unfold this model and lay its pieces out on pages beside it"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = T.target(context)
        obj.papercraft.role = T.ROLE_SOURCE
        entry = live.get_or_build(context, obj, force=True, full=True)
        if entry is None:
            self.report({"WARNING"}, obj.papercraft.info_message or "Nothing to unfold")
            return {"CANCELLED"}
        self.report(
            {"INFO"},
            f"{obj.name}: {len(entry.res.islands)} piece(s) on {entry.lay.page_count} "
            f"page(s), model {obj.papercraft.info_size_mm:.0f} mm",
        )
        return {"FINISHED"}


class PAPERCRAFT_OT_apply_cuts(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.apply_cuts"
    bl_label = "Apply Cuts"
    bl_description = (
        "Unfold again with the cuts and joins you have marked. Pieces you haven't "
        "touched keep their shape where they can, and extra cuts are added only "
        "where your own would leave pieces overlapping. (Unfold starts afresh instead)"
    )
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = T.target(context)
        obj.papercraft.role = T.ROLE_SOURCE
        entry = live.get_or_build(context, obj, force=True, full=True, stable=True)
        if entry is None:
            self.report({"WARNING"}, obj.papercraft.info_message or "Nothing to unfold")
            return {"CANCELLED"}
        extra = live.auto_cuts(entry)
        self.report(
            {"INFO"},
            f"{obj.name}: {len(entry.res.islands)} piece(s). "
            + (f"{extra} further cut(s) chosen for you so the pieces lie flat" if extra
               else "Your cuts were enough: none added"),
        )
        return {"FINISHED"}


class PAPERCRAFT_OT_mark_fold(bpy.types.Operator):
    bl_idname = "papercraft.mark_fold"
    bl_label = "Mark Fold"
    bl_description = (
        "Mark the selected edges as folds: never cut, and drawn as a crease even where "
        "the model is flat (a box modelled flat as its dieline)"
    )
    bl_options = {"REGISTER", "UNDO"}

    kind: EnumProperty(
        items=[("MOUNTAIN", "Mountain", "Fold away from you, printed side up"),
               ("VALLEY", "Valley", "Fold towards you, printed side up"),
               ("CLEAR", "Clear", "Remove the fold mark")],
        default="MOUNTAIN",
    )

    @classmethod
    def description(cls, context, properties):
        return {
            "MOUNTAIN": "Mark the selected edges as mountain folds (away from you, printed "
                        "side up): never cut, and drawn as creases even where the model is flat",
            "VALLEY": "Mark the selected edges as valley folds (towards you, printed side "
                      "up): never cut, and drawn as creases even where the model is flat",
            "CLEAR": "Remove the fold mark from the selected edges",
        }[properties.kind]

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj is not None and obj.type == "MESH" and context.mode == "EDIT_MESH"

    def execute(self, context):
        import bmesh

        from .mesh_io import FOLD_ATTR

        value = {"MOUNTAIN": 1, "VALLEY": 2, "CLEAR": 0}[self.kind]
        count = 0
        for obj in context.objects_in_mode_unique_data or [context.active_object]:
            bm = bmesh.from_edit_mesh(obj.data)
            layer = bm.edges.layers.int.get(FOLD_ATTR)
            if layer is None:
                if not value:
                    continue
                layer = bm.edges.layers.int.new(FOLD_ATTR)
            for e in bm.edges:
                if e.select:
                    e[layer] = value
                    if value:
                        e.seam = False  # a fold is never a cut
                    count += 1
            bmesh.update_edit_mesh(obj.data, loop_triangles=False, destructive=False)
        if not count:
            self.report({"WARNING"}, "Select some edges first")
            return {"CANCELLED"}
        self.report({"INFO"}, f"{count} edge(s): " + (
            "fold mark cleared" if not value else self.kind.lower() + " fold"))
        return {"FINISHED"}


class PAPERCRAFT_OT_clear(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.clear"
    bl_label = "Remove Papercraft"
    bl_description = "Delete this model's layout and fold rig (the model itself is untouched)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = T.target(context)
        saved = build.ensure_object_mode(context)
        build.remove_rig(obj)
        build.remove_layout(obj)
        obj.papercraft.role = T.ROLE_NONE
        obj.papercraft.live = False
        obj.papercraft.info_islands = 0
        obj.papercraft.info_pending = 0
        obj.papercraft.info_message = ""
        live.CACHE.pop(live._uid(obj), None)
        context.view_layer.objects.active = obj
        build.restore_mode(context, (obj.name, saved[1]))
        return {"FINISHED"}


class PAPERCRAFT_OT_frame_layout(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.frame_layout"
    bl_label = "Show Layout"
    bl_description = (
        "Look straight down at this model's paper layout in this viewport "
        "(switches to Material Preview so the art shows)"
    )

    @classmethod
    def poll(cls, context):
        obj = T.target(context)
        return (
            obj is not None
            and context.area is not None
            and context.area.type == "VIEW_3D"
            and T.output(obj, T.ROLE_LAYOUT) is not None
        )

    def execute(self, context):
        src = T.target(context)
        lay = T.output(src, T.ROLE_LAYOUT)
        saved = build.ensure_object_mode(context)
        for o in context.selected_objects:
            o.select_set(False)
        lay.hide_set(False)
        lay.select_set(True)
        context.view_layer.objects.active = lay
        bpy.ops.view3d.view_axis(type="TOP")
        bpy.ops.view3d.view_selected()
        shading = context.space_data.shading
        if shading.type in ("WIREFRAME", "SOLID"):
            # Solid mode can't show image/painted textures: the pieces would
            # look like blank grey shapes.
            shading.type = "MATERIAL"
        lay.select_set(False)
        src.select_set(True)
        context.view_layer.objects.active = src
        build.restore_mode(context, (src.name, saved[1]))
        return {"FINISHED"}


class PAPERCRAFT_OT_reset_layout(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.reset_layout"
    bl_label = "Reset Layout Position"
    bl_description = "Move the paper layout back beside the model"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = T.target(context)
        entry = live.get_or_build(context, obj)
        if entry is not None:
            build.reset_layout_position(obj, entry)
        return {"FINISHED"}


class PAPERCRAFT_OT_build_rig(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.build_rig"
    bl_label = "Build Fold Rig"
    bl_description = (
        "Create (or rebuild) an armature with a driven hinge on every fold, so the "
        "sheet can fold up and fly onto the model. Rebuilding keeps your keyframes"
    )
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj = T.target(context)
        entry = live.get_or_build(context, obj)
        if entry is None:
            return {"CANCELLED"}
        arm, _ = build.build_rig(context, obj, entry)
        self.report({"INFO"}, f"Rig built with {len(arm.data.bones)} hinges")
        return {"FINISHED"}


class PAPERCRAFT_OT_remove_rig(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.remove_rig"
    bl_label = "Remove Fold Rig"
    bl_description = "Delete this model's fold rig and folding mesh"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        obj = T.target(context)
        return obj is not None and T.output(obj, T.ROLE_RIG) is not None

    def execute(self, context):
        obj = T.target(context)
        saved = build.ensure_object_mode(context)
        build.remove_rig(obj)
        context.view_layer.objects.active = obj
        build.restore_mode(context, (obj.name, saved[1]))
        return {"FINISHED"}


class PAPERCRAFT_OT_animate(_NeedsModel, bpy.types.Operator):
    bl_idname = "papercraft.animate"
    bl_label = "Keyframe Fold Animation"
    bl_description = "Keyframe the rig: fold up from flat, then move onto the model"
    bl_options = {"REGISTER", "UNDO"}

    start: IntProperty(name="Start Frame", default=1)
    fold_frames: IntProperty(name="Fold Frames", default=72, min=1)
    assemble_frames: IntProperty(name="Assemble Frames", default=48, min=1)

    @classmethod
    def poll(cls, context):
        obj = T.target(context)
        return obj is not None and T.output(obj, T.ROLE_RIG) is not None

    def invoke(self, context, event):
        self.start = context.scene.frame_start
        return context.window_manager.invoke_props_dialog(self)

    def execute(self, context):
        arm = T.output(T.target(context), T.ROLE_RIG)
        fold_end = self.start + self.fold_frames
        end = fold_end + self.assemble_frames
        build.keyframe_animation(arm, self.start, fold_end, end)
        scene = context.scene
        scene.frame_start = min(scene.frame_start, self.start)
        scene.frame_end = max(scene.frame_end, end)
        return {"FINISHED"}


class _Export(_NeedsModel, ExportHelper):
    """Shared by the SVG and PDF exports: settings in the file dialog, and a
    file name suggested from the model."""

    def draw(self, context):
        from .ui import draw_export

        obj = T.target(context)
        if obj is not None:
            draw_export(self.layout, obj.papercraft)

    def invoke(self, context, event):
        src = T.target(context)
        if src is not None and not self.filepath:
            blend_dir = (
                os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.expanduser("~")
            )
            self.filepath = os.path.join(
                blend_dir, bpy.path.clean_name(src.name) + self.filename_ext)
        return super().invoke(context, event)


class PAPERCRAFT_OT_export_svg(_Export, bpy.types.Operator):
    bl_idname = "papercraft.export_svg"
    bl_label = "Export SVG Pages"
    bl_description = "Write one SVG per page (print, or send to a cutting machine)"

    filename_ext = ".svg"
    filter_glob: StringProperty(default="*.svg", options={"HIDDEN"})

    def execute(self, context):
        obj = T.target(context)
        entry = live.get_or_build(context, obj)
        if entry is None:
            return {"CANCELLED"}
        written = []
        docs = write_pages(context, obj, entry, self.filepath, self, written)
        if docs is None:
            return {"CANCELLED"}
        sets = len(export_contents(obj.papercraft))
        self.report({"INFO"}, f"Wrote {len(written)} file(s)"
                    + (f" ({sets} sets)" if sets > 1 else "")
                    + f" to {os.path.dirname(self.filepath)}")
        return {"FINISHED"}


class PAPERCRAFT_OT_export_pdf(_Export, bpy.types.Operator):
    bl_idname = "papercraft.export_pdf"
    bl_label = "Export PDF"
    bl_description = (
        "Write every page into one PDF at true size: vector lines, art at full "
        "resolution with its bleed (opens reliably in Photoshop, Krita and print shops)"
    )

    filename_ext = ".pdf"
    filter_glob: StringProperty(default="*.pdf", options={"HIDDEN"})

    def execute(self, context):
        obj = T.target(context)
        entry = live.get_or_build(context, obj)
        if entry is None:
            return {"CANCELLED"}
        written = []
        path = write_pdf(context, obj, entry, self.filepath, self, written)
        if path is None:
            return {"CANCELLED"}
        self.report({"INFO"}, "Wrote " + ", ".join(os.path.basename(p) for p in written))
        return {"FINISHED"}


CUTTER_COLORS = {"GREEN_BLUE": ("#00ff00", "#0000ff"), "BLACK_RED": ("#000000", "#ff0000"),
                 "RED_BLUE": ("#ff0000", "#0000ff")}


def _hex(rgb):
    return "#" + "".join(f"{round(max(0.0, min(1.0, c)) * 255):02x}" for c in rgb)


def cutter_colors(props):
    """(cut, crease) hex colours for the cutter files."""
    if props.cutter_colors == "CUSTOM":
        return _hex(props.cut_color), _hex(props.crease_color)
    return CUTTER_COLORS[props.cutter_colors]


def export_contents(props):
    """The main Content, then each Also Export choice not already written."""
    out = [props.export_content]
    out += [c for c in ALSO_ORDER if c in props.export_also and c not in out]
    return out


def _with_suffix(obj, filepath, default_ext, content=None):
    """(base, ext) with the content's suffix (_cut, _back ...) on the base."""
    base, ext = os.path.splitext(filepath)
    suffix = SUFFIX.get(content or obj.papercraft.export_content, "")
    if suffix and not base.endswith(suffix):
        base += suffix
    return base, ext or default_ext


def write_pdf(context, obj, entry, filepath, reporter=None, written=None):
    """One PDF per content (main, then Also Export). Returns the main
    content's path; `written` (a list) collects every path."""
    from .core.pdf import svgs_to_pdf
    from .textures import decode_data_uri

    first = None
    for content in export_contents(obj.papercraft):
        docs = svg_documents(context, obj, entry, reporter, content=content)
        if docs is None:
            return None
        base, ext = _with_suffix(obj, filepath, ".pdf", content)
        path = base + ext
        with open(path, "wb") as fh:
            fh.write(svgs_to_pdf(docs, decode_data_uri, title=obj.name))
        first = first or path
        if written is not None:
            written.append(path)
    return first


SUFFIX = {"PRINT": "", "ART_CUT": "_art", "BACK": "_back", "CUT": "_cut", "CREASE": "_crease", "LINES": "_lines"}
ALSO_ORDER = ("BACK", "CUT", "CREASE", "LINES")  # Also Export: line-only contents (no bake)


# Notices shown once per Blender session (cleared when Blender restarts).
_NOTICES = {}
TEXTURE_FIX_NOTICE = (
    "Colour incompatibility found and fixed: this Blender's Cycles doesn't decode sRGB "
    "image textures, so its bakes and renders come out paler than the viewport. "
    "Papercraft Pro corrected it for this export, so your print colours are right "
    "(Cycles renders outside the add-on are still affected). Shown once per session"
)


def svg_documents(context, obj, entry, reporter=None, content=None):
    """The SVG pages for one content (default: the main Content). The
    assembly page comes only with the main Content, so Also Export files
    don't repeat it."""
    props = obj.papercraft
    main = content is None or content == props.export_content
    content = content or props.export_content
    mode = props.texture_mode
    textures = uvs = page_images = None
    art_tabs = props.tab_texture or content == "ART_CUT"
    if content not in ("PRINT", "ART_CUT"):
        mode = "WHITE"  # lines only: nothing to bake or embed
    if mode == "IMAGE":
        textures = textures_for(entry.src.images, props.texture_max)
        uvs = [entry.src.uv_layers.get(name) for name in entry.src.image_uvs]
    elif mode == "BAKE":
        from .bake import bake_pages

        wm = context.window_manager
        wm.progress_begin(0, max(entry.lay.page_count, 1))
        try:
            margin = props.tab_height + 1.0 if art_tabs else props.bleed + 0.2
            from .core.svg import page_clip_polygons

            page_images = bake_pages(
                context, obj, entry,
                dpi=props.bake_dpi, bake_pass=props.bake_pass, margin_mm=margin,
                progress=wm.progress_update,
                clip=page_clip_polygons(entry.res, entry.lay, props.bleed, art_tabs),
            )
        except RuntimeError as exc:
            if reporter is not None:
                reporter.report({"ERROR"}, f"Bake failed: {exc}")
            return None
        finally:
            wm.progress_end()
        if (getattr(bake_pages, "textures_fixed", False) and reporter is not None
                and not _NOTICES.get("textures_fixed")):
            _NOTICES["textures_fixed"] = True  # once per Blender session
            reporter.report({"INFO"}, TEXTURE_FIX_NOTICE)
    return export_pages(
        entry.res,
        entry.lay,
        colors=entry.src.colors,
        fill_faces=mode != "WHITE",
        numbers=props.number_mode,
        title=obj.name,
        textures=textures,
        uvs=uvs,
        line_style=props.line_style,
        line_color=tuple(props.line_color),
        line_opacity=props.line_opacity,
        line_width=props.line_width,
        fold_min_angle=props.fold_min_angle,
        bleed=props.bleed,
        page_images=page_images,
        tab_texture=art_tabs and mode != "WHITE",
        content=content,
        dashed=props.dashed_folds,
        marked_folds=entry.src.folds,
        cut_color=cutter_colors(props)[0],
        crease_color=cutter_colors(props)[1],
        tab_fill=props.tab_fill,
        board=dict(thickness=props.board_thickness if props.board_thickness >= 1.0 else 0.0,
                   fold_style=props.fold_style, join_style=props.join_style,
                   flips=live._keys(entry.src.flips)),
        glue_guides=props.glue_guides,
        glue_front=props.glue_guides_front,
        piece_letters=props.piece_letters and (
            props.number_mode != "OFF" or content == "BACK"),
        assembly=props.assembly_page and main,
    )


def write_pages(context, obj, entry, filepath, reporter=None, written=None):
    """SVG pages for the main Content, then for each Also Export choice.
    Returns the main content's documents; `written` (a list) collects every
    path."""
    from .core.assembly import MARK

    first = None
    for content in export_contents(obj.papercraft):
        docs = svg_documents(context, obj, entry, reporter, content=content)
        if docs is None:
            return None
        base, ext = _with_suffix(obj, filepath, ".svg", content)
        single = base + ext
        sheets = [d for d in docs if MARK not in d[:200]]
        for n, doc in enumerate(docs, 1):
            if MARK in doc[:200]:
                path = f"{base}_assembly{ext}"
            else:
                path = single if len(sheets) == 1 else f"{base}_page{n:02d}{ext}"
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(doc)
            if written is not None:
                written.append(path)
        first = docs if first is None else first
    return first


classes = (
    PAPERCRAFT_OT_unfold,
    PAPERCRAFT_OT_apply_cuts,
    PAPERCRAFT_OT_mark_fold,
    PAPERCRAFT_OT_clear,
    PAPERCRAFT_OT_frame_layout,
    PAPERCRAFT_OT_reset_layout,
    PAPERCRAFT_OT_export_pdf,
    PAPERCRAFT_OT_build_rig,
    PAPERCRAFT_OT_remove_rig,
    PAPERCRAFT_OT_animate,
    PAPERCRAFT_OT_export_svg,
)


def register():
    for c in classes:
        bpy.utils.register_class(c)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
