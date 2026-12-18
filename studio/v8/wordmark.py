"""One vector master for the in-film mark and transparent exports."""

import avatar
from ink import *
from fontTools.pens.basePen import BasePen

WORD = "cucla.studio"


class Pen(BasePen):
    def __init__(self, g, ctx):
        super().__init__(g)
        self.ctx = ctx

    def _moveTo(self, p):
        self.ctx.move_to(*p)

    def _lineTo(self, p):
        self.ctx.line_to(*p)

    def _curveToOne(self, a, b, d):
        self.ctx.curve_to(*a, *b, *d)

    def _closePath(self):
        self.ctx.close_path()


@cache(1)
def master():
    font = TTFont(PATH / FONTS["black"][0])
    lookup = cmap("black")
    glyphs = font.getGlyphSet()
    rec = ca.RecordingSurface(ca.CONTENT_ALPHA, None)
    c = ca.Context(rec)
    c.scale(1, -1)
    p = Pen(glyphs, c)
    for ch in WORD:
        g = glyphs[lookup[ord(ch)]]
        g.draw(p)
        c.translate(g.width, 0)
    # Keep the shape of the original type, express it as paths for SVG.
    c.identity_matrix()
    x, y, r, b = c.path_extents()
    return c.copy_path(), (x, y, r - x, b - y)


def draw(c, x, y, width, dark=False, *, fixed_black=False):
    c.save()
    c.translate(x, y)
    c.scale(width / 1000, width / 1000)
    avatar.face(c, 0, 0, 228)
    path, (l, u, w, h) = master()
    sc = 760 / w
    c.translate(239 - l * sc, 116 - sc * (u + h * 0.5))
    c.scale(sc, sc)
    c.new_path()
    c.append_path(path)
    if fixed_black:
        c.set_line_join(ca.LINE_JOIN_ROUND)
        c.set_line_width(3.6/(sc*width/1000))
        src(c, "FFFFFF", .94)
        c.stroke_preserve()
        src(c, "000000")
    else:
        src(c, N if dark else W)
    c.fill()
    c.restore()
