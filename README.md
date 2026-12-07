# Papercraft Pro

**Unfold Blender models into printable papercraft: glue tabs, live page
layout, cutter-ready SVGs and an animated fold rig.**

![Papercraft Pro: a model half unfolded onto printer paper](docs/images/Hero%20with%20text1.png)

A Blender extension (4.2+) that unfolds a mesh into papercraft pieces with
glue tabs, lays them out live on standard pages beside the model, exports
print- and cut-ready SVG pages (including Cricut cut/score files), and
builds a hinge rig that animates the sheet folding up into the model.


## Features

* **One-click unfold** with automatic cut placement: fewest pieces, seams
  tucked into valley creases, no overlapping pieces.
* **Edit Cuts**: hover and click edges on the model *or* the paper to cut and
  join, Pepakura style. Click tabs to swap sides; Shift+click for outside tabs.
  Click an open edge to add a flap, for joining big parts made separately.
* **Apply Cuts**: mark as many cuts and joins as you like while the pieces
  stay put, then apply them in one go. Pieces you didn't touch keep their
  shape, and extra cuts are added only where yours leave pieces overlapping.
* **Cut rules**: seams, material boundaries, painted colour regions, sharp edges.
* **Live layout** on A4, Letter and other page sizes, updating as you edit.
* **Prints what you see**: Cycles bakes any material (image textures, Paint
  System layers, procedurals, vertex colour) onto the pages, with bleed.
* **Cutting machines**: export cut lines, crease lines, or both, for Cricut
  and similar.
* **Fold animation**: a hinge rig folds the printed sheet up and assembles it
  onto the model, ready to keyframe.

![An example low poly model unfold](docs/images/donutscaledsmlr.gif)

*Specifying cuts and tab direction yields much cleaner part layouts as above, than the automatic unwrap especially on complex models as below.*

![The fold rig folding a sheet up into the model](docs/images/SuzanneFlatten720p.gif)

## Install

1. Download the latest `papercraft_pro-x.y.z.zip` from
   [Releases](../../releases), or build it with `scripts/build.sh`.
2. In Blender: **Edit → Preferences → Get Extensions → ⌄ → Install from Disk**.
3. Or just drag and drop the zip into Blender.
4. Open the sidebar (**N**) in the 3D view and pick the **Papercraft** tab.

## Use

Everything is per model: select a mesh and the **Papercraft** tab shows
*its* settings, layout and rig. Unfold as many models in one scene as you
like; selecting a layout or rig jumps to its model.

1. Select the model and press **Unfold**. Its pages appear beside it; move
   the layout object anywhere (it stays put; **Reset Layout Position**
   brings it back).
2. **Show Layout** looks straight down on the pages and switches that view
   to Material Preview (Solid mode can't show textures, so pieces would look
   like blank grey shapes). Split the viewport
   (View → Area → Vertical Split) to see model and layout side by side.
3. Mark seams in Edit Mode (**Cut Here / Join**) to control where the model
   is cut, then press **Apply Cuts**. Or turn on **Live Layout** (the round
   arrows beside Unfold) and the pages update as you work.
4. **Edit Cuts** (Pepakura style): hover an edge on the model *or* the
   paper layout and it lights up in both places; click to cut a fold or join
   a cut. Click a tab to move it to the other side of its seam;
   **Shift+click** a tab to glue it on the *outside*: an outside tab is
   printed with the art of the face it covers (in every print mode, the
   layout preview and the fold rig) and carries no glue number. Works across
   split viewports. Finish with Right-click, Esc or the **Done Editing**
   button; clicks on the sidebar and other editors work normally meanwhile.
   Going into Edit Mode or hitting an error also ends the tool cleanly.
   With Live Layout off, cut and join clicks only *mark* the edge (pink: will
   be cut, green: will be joined; click a marked edge again to take it back)
   and the pieces don't move, so the add-on isn't re-choosing its own cuts
   while you work. The big **Apply Cuts** button turns red and counts what is
   waiting; press it to unfold with your cuts. It keeps the pieces you didn't
   touch and adds cuts of its own only where yours would leave pieces
   overlapping, and tells you how many. **Unfold** starts afresh instead.
   Tab and flap clicks always update straight away.
   **Open edges** (the rim of a part with nothing glued to it) take a
   **flap**: click one (Ctrl+click or Alt+click work too) to add or remove
   it; flapped edges show yellow on the model. If another open edge in the
   same model sits exactly on it, as where two halves of a big model were
   made separately, the flap is fitted to that face and both edges get the
   same glue number, with a glue guide and a fold in the rig like any tab.
   Shift+click such a flap to glue it on the outside.
5. **Fold Animation → Build Fold Rig**: a copy of the sheet appears in front
   of the layout, printed side down like paper on a table. **Fold** folds the
   pieces up off the table, each resting on its root piece; **Assemble**
   slides them onto the model. **Keyframe Fold Animation** animates both.
   Tick **One at a Time** to fold hinge by hinge from the extremities
   inwards (glue tabs first, then the tips, the root piece last); **Overlap**
   sets how much each fold overlaps the next (0 = strictly one after
   another, 1 = all together). **Paper Thickness** (mm) gives the sheet real
   thickness for renders: glue tabs end up one thickness behind the wall
   they glue to (outside tabs in front) instead of z-fighting and showing
   through it. Modifiers you add to the folding mesh survive Rebuild Rig. If you change cuts or tabs later
   the panel shows *Rig is out of date*; **Rebuild Rig** keeps your
   keyframes (Edit Cuts rebuilds it for you when you finish). The bin icon
   removes the rig; **Remove Papercraft** (bin by the model name) removes
   everything generated for that model.
   Paper thickness (Fold Animation): gives the folding sheet real thickness for renders. Glue tabs sit one paper thickness behind the wall they glue to (outside tabs in front), 
   so they no longer show through the walls in renders. Modifiers you add to the folding mesh are kept when you rebuild the rig.
6. **Export PDF** writes every page into one PDF at true size (vector
   lines, real text numbers, art at full resolution with its bleed): the
   most reliable way into Photoshop, Krita or a print shop, and it opens at
   whatever resolution you need for PNGs. **Export SVG Pages** writes one SVG per page. **Content** chooses what
   goes in: *Print* (art, tabs, lines, numbers); *Art + Cut Lines* (art on
   the pieces and carried onto the tabs, with only the cut outlines drawn:
   no fold lines over the art; saved with an `_art` suffix); or, for a cutting machine,
   *Cut Lines Only*, *Crease Lines Only* or *Cut + Crease*: plain solid
   strokes with no art or text, saved with a `_cut`, `_crease` or `_lines`
   suffix. **Also Export** writes more of these in the same export, each
   as its own file(s): tick *Back*, *Cut*, *Crease* or *Cut + Crease* (Shift+click
   for several) and one press gives you, say, the print pages, the back
   marks and the cutter file together. For a Cricut, turn off **Dashed Folds**
   (it scores each dash separately), upload the cut and crease files, set
   the crease file to *Score* and attach them. In *Cut + Crease* cuts and
   creases are different colours so they import as separate layers.
   **Cutter Colours** picks them: *Green / Blue* (default), *Black / Red*
   (common on packaging dielines), *Red / Blue* (common for laser cutters)
   or *Custom*. Machines and print shops differ, so use whatever yours
   expects. Back Marks stay black.

### Cut along

* **Seams**: Blender seams (Edit Mode: *Cut Here / Join*, or Edit Cuts).
* **Marked folds**: in Edit Mode, select edges and press *Mountain* or
  *Valley* under *Folds*. A marked fold is never cut and is always drawn as
  a crease in the direction you chose, even where the model is flat. So a
  box can be modelled flat, as its dieline: model the outline as one flat
  mesh, mark the fold lines, and export. (Cutting a marked fold in Edit
  Cuts takes the mark off; the X button clears it.)
* **Material Boundaries**: each material becomes its own piece.
* **Colour Boundaries**: paint regions in Vertex Paint mode (or any colour
  attribute) and every colour change becomes a cut.
* **Sharp Edges**: edges marked Sharp.

A *Join* made with Edit Cuts overrides a material/colour/sharp cut.

### Printing

* **Print: Baked Material** (default): Cycles bakes what the material shows
  onto each page, so anything prints: image textures on any UV map, layered
  paint setups (layers in node groups, on their own UV maps), procedurals
  and vertex colours. *Auto* (default) bakes the base
  colour and falls back to *Emission* for materials that colour through an
  emission path (layered paint setups often do), or pick *Base Colour*,
  *Emission* or *Full Render* yourself (scene lighting, matte: faces turned
  away from your lights print darker); *Bake DPI* defaults to 300. Baking
  runs on temporary copies of your materials, so they are never changed, and
  hides the model itself while baking so it can't shadow its own copy.
  Each bake also bakes a small known grey alongside and reads it back, so
  colours come out true whichever way your Blender build stores the result.
  It also checks that Cycles decodes sRGB image textures: some Blender
  builds skip that (Cycles renders look paler than the viewport), and the
  add-on then decodes your paint itself for the bake, so prints match what
  you painted.
* **Image Textures**: fast; prints the image feeding Base Color (found
  inside node groups too) through the UV map that image uses.
* **Flat Colours** / **Lines Only** for quick tests and cutting machines.
* **Texture on Tabs** (Baked, Image Textures or Flat Colours) carries each
  face's art on across its tabs, so tiny gaps at glued seams don't show tab
  colour. **Grey Tabs** off leaves plain tabs paper white.
* **Bleed**: colour runs a little past each edge (tabs included) so
  imperfect cuts don't show white. Baked pages are trimmed to the pieces
  plus bleed in the image itself, so every program shows the same edge.
* **Numbers**: *On Faces* (inside both glued edges), *Tabs & Scrap* (on
  the tab, and on the scrap just outside the other edge, so nothing prints
  on the art), or *Off*.
* **Lines**: *Custom Colour* (default: black at 10% opacity, 0.25 mm; one
  colour and opacity for every line, e.g. white at 40% over dark art),
  *Default* (black cut, red mountain, blue valley), or *No Lines* (hidden layers,
  still there for a cutting machine). *Line Width* and *Hide Folds Under N°*
  fine-tune it.
* Art + Cut Lines export: art on the pieces and carried onto the tabs, with only the cut outlines drawn and no fold lines over the art. Saved with an _art suffix.
  Texture on Tabs now works with Image Textures and Flat Colours, not just Baked.
  Grey Tabs option: turn it off to leave plain tabs paper white.
  True bake colours: each bake checks itself against a known grey, fixing washed-out prints on some Blender builds.
  Fold rig starts printed side down: pieces fold up off the table like real paper, with no flip.
  One at a Time fold: hinges fold in turn from the extremities inwards (glue tabs, then tips, root last), with an Overlap control.

The layout and folding meshes carry copies of all the model's UV maps and
colour layers, so the model's materials preview correctly on the pages.

### Assembly page
![Autocut Suzanne assembly page](docs/images/suzzane_assembly_guide.png)

**Assembly Page** (on by default) adds a page after the sheets showing where
every piece goes: the model from the front, back, top and bottom, each piece
filled in its own colour and lettered where it shows, seams drawn darker
than folds, and a key giving the page each piece is printed on. With
**Piece Letters**, the same letters are printed on the pieces: inside each
piece with Numbers *On Faces* (and on Back Marks pages), on the scrap below
it with *Tabs & Scrap*. In the PDF it's the last page; as SVG it's saved
beside the sheets with an `_assembly` suffix.

### Glue guides

**Glue Guides** (on by default) outline where each tab lands on the face it
glues to. Inside tabs glue to the back of that face, so their guides print
on the **Back Marks** pages, mirrored to line up when printed on the reverse
of the sheet. Outside tabs glue on top, so their guides print on the front, kept
1 mm inside the tab on every side (less on very small tabs) so the tab and
its art hide them completely once glued. **Inside Guides on Front** puts every
guide on the front: handy for plain models you paint after building (on
printed art they would show on the finished model).

### Scene & Render

**Set Up Scene** (ported from Pop-Up Pro) gets the scene ready for renders
in one go: Material Preview lit by Blender's dawn light, a sun for crisp
shadows in the folds, faint fold lines, soft shading in the creases, and a
camera framing the model (or the fold rig, or everything), close enough to
fill the frame. **Render Look** sets how finished renders are lit:

* *Clean*: even white light, no sun.
* *Showcase*: white light and a sun's shadows, so every fold reads.
* *Dawn*: Blender's sunrise light, warm and cool, with the sun's shadows.
* *Studio*: a photo studio's light with real reflections.
* *Your Own*: your own world and lights (put back as they were).

**True Colours While Painting** (on by default): in Texture Paint the
scene switches to the Standard view transform and paint fed straight from
a Principled BSDF shows unlit, so the eyedropper picks the colour you
painted, not a shaded or AgX-dulled one. Everything is put back when you
leave Texture Paint; materials built from layer stacks keep their own
nodes and just get the Standard view.

Each look shows the camera a soft grey background, so white paper doesn't
vanish against white. **Paper Texture** adds a fine paper grain, sized to
the print scale, as a bump only, so colours and prints are untouched
(materials with their own bump are left alone). **Show in Renders** turns
the model, the layout and the fold rig on or off in renders. Materials that
feed their colour straight into the output (some layered paint setups) glow
evenly, so lights and shadows don't show on them: route the colour into a
Principled BSDF's Base Color for shaded renders.

### Scale options

* **Fit to Pages**: largest model that fits on N pages.
* **Model Size**: largest dimension in millimetres.
* **Fixed Ratio**: millimetres of paper per Blender unit.

### Arrange

How the pieces are spread over the pages (Paper & Scale → **Arrange**):

* **Fewest Pages**: packed tightly, biggest first (the default).
* **Spread Evenly**: the same number of pages, with the pieces shared out
  so each page holds a similar amount, centred, with room to cut round them.
* **Neighbours Together**: pieces that glue to each other sit side by side,
  in assembly order across the pages, so the piece letters follow it too.

Page, scale, tab and arrangement changes re-pack the pieces already
unfolded (they keep their shapes), even with Live Layout off. Changing
the cuts or **Cut For** unfolds again with Live Layout on, and waits for
**Apply Cuts** with it off; **Unfold** always unfolds afresh.

### Materials

The **Material** panel sets what you're building in. The model is the
printed outside surface; the board's thickness sits behind it.

* **Cardstock** (0.3 mm): creased folds, glue tabs, exactly as before.
* **Cardboard** (greyboard, 1.5 mm): creased folds bend round a
  **Fold Radius**, which takes up length, so each piece is shortened at
  every fold to suit (0.64 mm per 90 degree fold at 1.5 mm).
* **Corrugated 3 / 5 / 10 mm**: **V-Groove** folds. The printed liner folds
  sharp on the line and a V is carved out of the back (10 mm wide for a 90
  degree fold in 5 mm board). Seams are **Mitre** joins: no tabs, and at
  outside corners the back is bevelled away (5 mm for a 90 degree corner in
  5 mm board) so the boards meet flush. Inside corners need no carving.
  Inward (valley) folds can't be grooved in thick board, so **Cut Valley
  Folds** cuts them; Edit Cuts joins still win, and the panel says how many
  inward folds are left.
* **Butt** folds and joins, the alternative to V-grooves and mitres: the
  cut on the back sits to *one side* of the line instead of centred on it.
  One board runs straight through to the corner; the other is rebated (its
  back and core cut away to the liner, 5 mm for a square corner in 5 mm
  board) so its end butts against the first and its printed liner wraps
  over the first one's end. Square cuts, so easier than a V. At a fold the
  rebate goes on the face further from the middle of the piece, and along a
  seam on one piece for the whole seam; **Shift+click** a fold or seam in
  Edit Cuts to rebate the other side (the rebates show in purple on the
  layout while you edit). At corners sharper than square the through board
  is also bevelled a little at the back.

The Material panel shows small end-on pictures of V-Groove vs Butt folds
and Mitre vs Butt joins, with your choice highlighted.

Every setting can be adjusted after picking a material. Export **Back
Marks** for the back of the board: the outline, V-grooves (with the fold
line dashed), mitre lines and butt rebates (purple), mirrored so they line
up when printed on the reverse of the sheet or traced.

## How it works

* **Cut For** (Pieces & Tabs): *Auto* (default) unfolds twice, folding
  the longest edges first (*Fewest Pieces*) and the flattest first (*Seams
  on Creases*), and keeps the better result: fewest pieces, while avoiding
  comb-shaped pieces whose seams sit tight together (fiddly to cut and
  assemble). The panel shows which it chose; live edits reuse that choice.
* Faces are joined greedily in that order; a join is refused if pieces would
  overlap, and that edge becomes a cut. Faces left stranded in tiny pieces
  (3 faces or fewer) get their edges tried first in up to five extra passes,
  keeping the result with the fewest pieces.
* **Prefer Valley Cuts** (default 0.5) nudges cuts onto inward (valley)
  edges, where seams hide in the creases; it settles close calls rather
  than forcing every valley open.
* Faces bent out of plane are split into triangles (paper cannot bend).
* Each piece keeps a hinge tree (parent face, hinge edge, fold angle). The
  rig turns each hinge into a bone whose Y axis lies on the fold, driven by a
  simple driver expression (no Python auto-run needed).
* Tabs along a seam (a run of cut edges between the same two pieces) all go
  on the same side, so a seam is glued in one direction; a tab only
  switches side where that side has no room.
* Every tab is trimmed to the shape of the face it glues onto, so it never
  sticks out past that face, and folds the same way that face does
  (mountain or valley). Tab sides lean to fit the free space at each
  corner and tabs shorten rather than run into neighbouring pieces.

## Development

The geometry core (`papercraft_pro/core`) is pure Python and runs
outside Blender:

```bash
python tests/test_core.py          # unfold, refold and layout checks
python tests/test_blender.py       # end-to-end, needs `pip install bpy`
python tests/test_v02.py           # textures, line styles, cut rules, editor
python tests/test_v03.py           # several models, rig rebuilds, baking
python tests/test_v04.py           # cutting order, tab rules
python tests/test_v05.py           # outside tabs, tab fold direction
python tests/test_v06.py           # cutter exports, clean Full Render bakes
python tests/test_v07.py           # Edit Cuts always exits cleanly
python tests/test_v08.py           # art + cut export, colour check, fold order
python tests/test_v09.py           # paper thickness, tabs clear their walls
python tests/test_v10.py           # PDF export, trimmed baked pages
python tests/test_v11.py           # pale-texture check and fix
python tests/test_v12.py           # thick materials: grooves, mitres, creases
python tests/test_v13.py           # scene setup, render looks, glue guides
python tests/test_v14.py           # assembly page, piece letters, true colours
python tests/test_v15.py           # flaps on open edges, page arrangements
python tests/test_v16.py           # Apply Cuts: cuts wait, untouched pieces kept
python tests/test_v17.py           # Also Export: back, cut, crease files in one go
python tests/test_v18.py           # butt folds and joins, Material panel pictures
python tests/test_v19.py           # Mark Fold on flat models, Cutter Colours
scripts/test.sh                    # all of the above
```


* Drag pieces around the page
* Pop-up mechanism design add-on built on the same hinge rig
* Joining parts of separate models with a bridge mode
* Improving animation options

## Roadmap

* **Mitre folds** for thick board: inward (valley) folds that keep the
  pieces joined. A mitred V is carved from the printed side and the pieces
  are spaced apart by the groove width so the faces close up exactly when
  folded. Where several inward folds meet at a corner and can't lie flat,
  that fold is cut instead and the panel says so.
* **Large sheets**: A2, A1 and A0 page sizes and common cardboard sheet
  sizes for board builds, plus saving your own Custom sizes as named
  presets that are kept between files.
* **Editable sizes in the main panel**: type the model size (or the
  page size) straight into the summary, which is read-only today, instead
  of switching Scale mode first. The layout updates to match.
* Drag pieces around the page.

## Thanks

Thanks to the [Paint System](https://extensions.blender.org/add-ons/paint-system/)
add-on, whose layered materials shaped how baking handles painted models.
Papercraft Pro doesn't need it or any other add-on.

## Licence
Made by [Kim Lang](https://kim-lang.com/) [@Liatach](https://github.com/Liatach) with LLM assistance 2026
GPL-3.0-or-later, see [LICENSE](LICENSE). 
Blender is a trademark of the Blender Foundation; this add-on is not affiliated with or endorsed by it.
