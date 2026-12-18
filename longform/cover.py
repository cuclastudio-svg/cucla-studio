"""Landscape cover with the shared mascot, typography and wordmark."""
from pathlib import Path
import json
import sys

from .fullframe import ca, mask, L, wordmark
import cast41

WIDTH = 1920
HEIGHT = 1080

def paint_scene(c, path):
    background = ca.ImageSurface.create_from_png(str(path))
    scale = max(WIDTH / background.get_width(), HEIGHT / background.get_height())
    c.save()
    c.translate((WIDTH - background.get_width() * scale) / 2,
                (HEIGHT - background.get_height() * scale) / 2)
    c.scale(scale, scale)
    c.set_source_surface(background, 0, 0)
    c.paint()
    c.restore()

def paint_lit(c, draw, shadow):
    """Integrate a cel-shaded figure into blue hour and the amber light above it."""
    c.push_group()
    draw()
    light = ca.LinearGradient(0, 390, 0, HEIGHT)
    light.add_color_stop_rgba(0, .95, .55, .26, .12)
    light.add_color_stop_rgba(.35, .24, .36, .47, .08)
    light.add_color_stop_rgba(1, .045, .095, .16, shadow)
    c.save()
    c.set_operator(ca.OPERATOR_ATOP)
    c.set_source(light)
    c.paint()
    c.restore()
    c.pop_group_to_source()
    c.paint()

def paint_guest(c, figure):
    from .incursion.cast_v3 import guest
    role, x, y, scale = figure
    def draw():
        c.save()
        c.translate(x, y)
        if role == 0:
            c.scale(-1, 1)
        guest(c, role, 0, 0, scale, 1.13)
        c.restore()
    paint_lit(c, draw, .67)

def paint_titles(c, lines):
    """Fill the title area with two ink-shaded rows at thumbnail scale."""
    palettes = {
        'ivory': ((1, .99, .91), (.88, .79, .66)),
        'amber': ((1, .90, .64), (.95, .57, .25)),
    }
    for row in lines:
        ink, width, height, _ = mask(row['text'], row['size'], 'black', row['width'])
        x, y = row['x'], row['y']
        assert x >= 0 and y >= 0 and x + width <= WIDTH and y + height <= HEIGHT
        c.set_source_rgba(.02, .05, .085, .9)
        for dx, dy in [(0, 9), (-2, 2), (2, 2), (0, -2)]:
            c.mask_surface(ink, x + dx, y + dy)
        top, bottom = palettes[row['tone']]
        fill = ca.LinearGradient(0, y, 0, y + height)
        fill.add_color_stop_rgb(0, *top)
        fill.add_color_stop_rgb(.36, *top)
        fill.add_color_stop_rgb(1, *bottom)
        c.set_source(fill)
        c.mask_surface(ink, x, y)

def build(folder, out):
    from cover import surface_image
    spec = json.loads((folder / 'cover.json').read_text())
    canvas = ca.ImageSurface(ca.FORMAT_RGB24, WIDTH, HEIGHT)
    c = ca.Context(canvas)
    paint_scene(c, folder / spec['background'])
    for figure in spec.get('guests', []):
        paint_guest(c, figure)
    paint_lit(c, lambda: cast41.draw(c, spec['pose'], 2, .94, *spec['anchor'],
              spec['rig_height'], 0, .8, acting={'gaze_y': -.44}), .51)
    paint_titles(c, spec.get('titles', []))
    brand = L['brand']
    wordmark.draw(c, brand['x'], brand['y'], brand['width'], fixed_black=True)
    surface_image(canvas).save(out, quality=95, subsampling=0)
    assert 0 < out.stat().st_size < 2_000_000

if __name__ == '__main__':
    build(Path(sys.argv[1]), Path(sys.argv[2]))
