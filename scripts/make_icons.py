"""Draw the Material panel's cross-section guides (needs Pillow; run once,
the PNGs are shipped in papercraft_pro/icons):

    python scripts/make_icons.py

Each image shows the board end-on: on top, flat with its back marked and
cut, printed liner underneath; below, folded or joined into a square
corner. Colours match the Back Marks pages: blue V-groove, orange mitre
bevel, purple butt rebate. Liner = the printed surface (gold).
"""
import os

from PIL import Image, ImageDraw

SS = 4  # supersampling
SIZE = 256
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "papercraft_pro", "icons")

BOARD = (176, 176, 176, 255)
EDGE = (60, 60, 60, 255)
LINER = (240, 176, 48, 255)
CUT = {"vgroove": (31, 111, 191, 255), "mitre": (217, 113, 28, 255),
       "butt": (142, 68, 173, 255)}
T = 30  # board thickness, px
L = 132  # leg length of the folded corner


def S(points):
    return [(x * SS, y * SS) for x, y in points]


def poly(d, pts, fill=BOARD):
    d.polygon(S(pts), fill=fill, outline=EDGE, width=SS * 2)


def removed(d, pts, colour):
    """The part cut away: a light wash with a coloured outline."""
    d.polygon(S(pts), fill=colour[:3] + (60,), outline=colour, width=SS * 3)


def liner(d, pts):
    d.line(S(pts), fill=LINER, width=SS * 5, joint="curve")


def tick(d, x, y, colour):
    """Where the liner folds: a small mark below the flat sheet."""
    for k in range(4):
        y0 = y + 6 + k * 7
        d.line(S([(x, y0), (x, y0 + 4)]), fill=colour, width=SS * 2)


def flat_fold(d, kind):
    """Top half: the flat sheet, back up, liner underneath."""
    x0, x1, yb = 8, 248, 50  # yb = liner (bottom of board)
    xf = (x0 + x1) / 2
    yt = yb - T
    if kind == "vgroove":
        w = T  # half width of a 90 degree V
        poly(d, [(x0, yb), (xf, yb), (xf - w, yt), (x0, yt)])
        poly(d, [(xf, yb), (x1, yb), (x1, yt), (xf + w, yt)])
        removed(d, [(xf - w, yt), (xf + w, yt), (xf, yb)], CUT[kind])
    else:  # butt: square rebate to one side of the fold
        poly(d, [(x0, yb), (xf, yb), (xf, yt), (x0, yt)])
        poly(d, [(xf + T, yb), (x1, yb), (x1, yt), (xf + T, yt)])
        removed(d, [(xf, yt), (xf + T, yt), (xf + T, yb), (xf, yb)], CUT[kind])
    liner(d, [(x0, yb), (x1, yb)])
    tick(d, xf, yb, CUT[kind])


def flat_join(d, kind):
    """Top half: the two pieces' ends, back up, liner underneath."""
    yb = 50
    yt = yb - T
    a0, a1 = 8, 116  # left piece
    b0, b1 = 140, 248  # right piece
    if kind == "mitre":
        poly(d, [(a0, yb), (a1, yb), (a1 - T, yt), (a0, yt)])
        removed(d, [(a1 - T, yt), (a1, yt), (a1, yb)], CUT[kind])
        poly(d, [(b0, yb), (b1, yb), (b1, yt), (b0 + T, yt)])
        removed(d, [(b0, yt), (b0 + T, yt), (b0, yb)], CUT[kind])
        liner(d, [(a0, yb), (a1, yb)])
        liner(d, [(b0, yb), (b1, yb)])
    else:  # butt: left runs through (square end), right is rebated
        poly(d, [(a0, yb), (a1, yb), (a1, yt), (a0, yt)])
        poly(d, [(b0 + T, yb), (b1, yb), (b1, yt), (b0 + T, yt)])
        removed(d, [(b0, yt), (b0 + T, yt), (b0 + T, yb), (b0, yb)], CUT[kind])
        liner(d, [(a0, yb), (a1, yb)])
        liner(d, [(b0, yb), (b1, yb)])


def corner(d, kind, joined):
    """Bottom half: the square corner, printed outside bottom-left."""
    x0, y0 = 62, 248  # outside corner
    if kind in ("vgroove", "mitre"):
        poly(d, [(x0, y0), (x0 + L, y0), (x0 + L, y0 - T), (x0 + T, y0 - T)])
        poly(d, [(x0, y0), (x0, y0 - L), (x0 + T, y0 - L), (x0 + T, y0 - T)])
    else:  # butt: the bottom board runs through, the upright one sits on it
        poly(d, [(x0, y0), (x0 + L, y0), (x0 + L, y0 - T), (x0, y0 - T)])
        poly(d, [(x0, y0 - T), (x0, y0 - L), (x0 + T, y0 - L), (x0 + T, y0 - T)])
    if joined:  # one liner round the corner
        liner(d, [(x0 + L, y0), (x0, y0), (x0, y0 - L)])
    elif kind == "mitre":  # two pieces, each with its own liner
        liner(d, [(x0 + L, y0), (x0, y0)])
        liner(d, [(x0, y0), (x0, y0 - L)])
    else:  # butt join: the rebated piece's liner laps over the other's end
        liner(d, [(x0 + L, y0), (x0 + 1, y0)])
        liner(d, [(x0, y0), (x0, y0 - L)])


def draw(name, kind, fold):
    img = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if fold:
        flat_fold(d, kind)
    else:
        flat_join(d, kind)
    # A small arrow from the flat sheet to the corner.
    d.line(S([(222, 92), (222, 140)]), fill=(150, 150, 150, 200), width=SS * 4)
    d.polygon(S([(211, 134), (233, 134), (222, 152)]), fill=(150, 150, 150, 200))
    corner(d, kind, fold)
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".png")
    img.save(path, optimize=True)
    print(path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    draw("fold_vgroove", "vgroove", True)
    draw("fold_butt", "butt", True)
    draw("join_mitre", "mitre", False)
    draw("join_butt", "butt", False)
