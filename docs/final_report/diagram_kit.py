"""Small SVG drawing kit for the report diagrams, styled like diagrams drawn in draw.io:
Liberation Sans (Arial metric-compatible) 11-13 px, light draw.io default fills, thin dark strokes,
plain block arrowheads. Text widths are measured with the real font so that a label that would not
fit its shape raises an error instead of overflowing.
"""
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import ImageFont

FONT_DIR = Path("/usr/share/fonts/truetype/liberation")
FAMILY = "font-family=\"'Liberation Sans', Arial, Helvetica, sans-serif\""
INK = "#222222"

# draw.io default colour pairs (fill, stroke)
WHITE = ("#ffffff", "#222222")
BLUE = ("#dae8fc", "#6c8ebf")
YELLOW = ("#fff2cc", "#d6b656")
GREEN = ("#d5e8d4", "#82b366")
GREY = ("#f5f5f5", "#666666")

_fonts = {}


def text_width(s, size, bold=False, italic=False):
    key = (size, bold, italic)
    if key not in _fonts:
        name = "LiberationSans-" + ("BoldItalic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular")
        _fonts[key] = ImageFont.truetype(str(FONT_DIR / f"{name}.ttf"), size=100)
    return _fonts[key].getlength(s) * size / 100


class Box:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

    left = property(lambda b: b.x)
    right = property(lambda b: b.x + b.w)
    top = property(lambda b: b.y)
    bottom = property(lambda b: b.y + b.h)
    cx = property(lambda b: b.x + b.w / 2)
    cy = property(lambda b: b.y + b.h / 2)


class Drawing:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.items = []
        self.labels = []   # (x0, y0, x1, y1) of every text, to detect overlaps

    def add(self, s):
        self.items.append(s)

    # ── text ──
    def text(self, x, y, s, size=12, anchor="middle", bold=False, italic=False, bg=False, color=INK, under=False):
        tw = text_width(s, size, bold, italic)
        x0 = x - tw / 2 if anchor == "middle" else (x if anchor == "start" else x - tw)
        if bg:
            self.add(f"<rect x='{x0 - 2:.1f}' y='{y - size + 1:.1f}' width='{tw + 4:.1f}' height='{size + 3:.1f}' fill='white'/>")
        deco = " text-decoration='underline'" if under else ""
        self.add(f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' text-anchor='{anchor}' "
                 f"font-weight='{'bold' if bold else 'normal'}' font-style='{'italic' if italic else 'normal'}'{deco} "
                 f"{FAMILY} fill='{color}'>{escape(s)}</text>")
        self.labels.append((x0, y - size * 0.78, x0 + tw, y + size * 0.22, s))
        return tw

    def lines(self, cx, cy, lines, size=12, bold_first=False, lh=None, anchor="middle", x=None):
        lh = lh or size + 3
        top = cy - (len(lines) - 1) * lh / 2 + size * 0.35
        for i, l in enumerate(lines):
            self.text(cx if x is None else x, top + i * lh, l, size, anchor=anchor, bold=bold_first and i == 0)

    # ── shapes ──
    def rect(self, x, y, w, h, fill=WHITE, r=6, sw=1.2, dash=False):
        f, s = fill
        d = " stroke-dasharray='6 4'" if dash else ""
        self.add(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' ry='{r}' fill='{f}' stroke='{s}' stroke-width='{sw}'{d}/>")
        return Box(x, y, w, h)

    def box(self, x, y, w, h, lines, fill=WHITE, size=12, bold_first=False, r=6, sw=1.2, dash=False, lh=None):
        b = self.rect(x, y, w, h, fill, r, sw, dash)
        for i, l in enumerate(lines):
            tw = text_width(l, size, bold_first and i == 0)
            if tw > w - 8:
                raise ValueError(f"label too wide ({tw:.0f} > {w - 8}): {l!r}")
        lh = lh or size + 3
        if len(lines) * lh > h + 2:
            raise ValueError(f"labels too tall for box: {lines}")
        self.lines(x + w / 2, y + h / 2, lines, size, bold_first, lh)
        return b

    def ellipse(self, cx, cy, rx, ry, lines, fill=WHITE, size=12):
        f, s = fill
        self.add(f"<ellipse cx='{cx}' cy='{cy}' rx='{rx}' ry='{ry}' fill='{f}' stroke='{s}' stroke-width='1.2'/>")
        for l in lines:
            if text_width(l, size) > 2 * rx * 0.86:
                raise ValueError(f"use-case label too wide: {l!r}")
        self.lines(cx, cy, lines, size, lh=size + 2)
        return Box(cx - rx, cy - ry, 2 * rx, 2 * ry)

    def diamond(self, cx, cy, w, h, lines=(), fill=WHITE, size=11):
        f, s = fill
        self.add(f"<polygon points='{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}' fill='{f}' stroke='{s}' stroke-width='1.2'/>")
        for l in lines:
            if text_width(l, size) > w * 0.72:
                raise ValueError(f"decision label too wide: {l!r}")
        if lines:
            self.lines(cx, cy, list(lines), size, lh=size + 2)
        return Box(cx - w / 2, cy - h / 2, w, h)

    def actor(self, x, y, name_lines, size=12):
        """Stick figure; (x, y) is the top of the head. Returns the shoulder point."""
        st = f"stroke='{INK}' stroke-width='1.3' fill='none'"
        self.add(f"<circle cx='{x}' cy='{y + 9}' r='9' fill='white' stroke='{INK}' stroke-width='1.3'/>"
                 f"<path d='M{x},{y + 18} V{y + 44} M{x - 15},{y + 27} H{x + 15} M{x},{y + 44} L{x - 13},{y + 62} "
                 f"M{x},{y + 44} L{x + 13},{y + 62}' {st}/>")
        for i, n in enumerate(name_lines):
            self.text(x, y + 78 + i * (size + 2), n, size)
        return x, y + 27

    def circle(self, cx, cy, r, fill="#000000", sw=0):
        self.add(f"<circle cx='{cx}' cy='{cy}' r='{r}' fill='{fill}' stroke='{INK}' stroke-width='{sw}'/>")

    # ── connectors ──
    def path(self, pts, end="block", start=None, dash=False, sw=1.2, color=INK):
        d = " stroke-dasharray='6 4'" if dash else ""
        m = (f" marker-end='url(#{end})'" if end else "") + (f" marker-start='url(#{start})'" if start else "")
        p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.add(f"<polyline points='{p}' fill='none' stroke='{color}' stroke-width='{sw}'{d}{m}/>")

    def line(self, x1, y1, x2, y2, **kw):
        self.path([(x1, y1), (x2, y2)], **kw)

    def label(self, x, y, s, size=11, anchor="middle", bg=True, italic=False):
        return self.text(x, y, s, size, anchor=anchor, bg=bg, italic=italic)

    # ── output ──
    def check_overlaps(self, name):
        bad = []
        L = self.labels
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                a, b = L[i], L[j]
                if a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1:
                    bad.append((a[4], b[4]))
        for a, b in bad:
            print(f"  [{name}] overlapping labels: {a!r} / {b!r}")
        out = [l for l in L if l[0] < 0 or l[2] > self.w or l[1] < 0 or l[3] > self.h]
        for l in out:
            print(f"  [{name}] label outside canvas: {l[4]!r}")
        return not bad and not out

    def save(self, path):
        defs = (
            "<defs>"
            f"<marker id='block' viewBox='0 0 10 10' refX='10' refY='5' markerWidth='9' markerHeight='9' markerUnits='userSpaceOnUse' orient='auto-start-reverse'>"
            f"<path d='M0,1 L10,5 L0,9 z' fill='{INK}'/></marker>"
            f"<marker id='open' viewBox='0 0 10 10' refX='10' refY='5' markerWidth='10' markerHeight='10' markerUnits='userSpaceOnUse' orient='auto-start-reverse'>"
            f"<path d='M0,0.5 L10,5 L0,9.5' fill='none' stroke='{INK}' stroke-width='1.2'/></marker>"
            f"<marker id='diamond' viewBox='0 0 16 10' refX='16' refY='5' markerWidth='16' markerHeight='10' markerUnits='userSpaceOnUse' orient='auto-start-reverse'>"
            f"<path d='M0,5 L8,0.5 L16,5 L8,9.5 z' fill='{INK}'/></marker>"
            f"<marker id='odiamond' viewBox='0 0 16 10' refX='16' refY='5' markerWidth='16' markerHeight='10' markerUnits='userSpaceOnUse' orient='auto-start-reverse'>"
            f"<path d='M0.5,5 L8,0.8 L15.5,5 L8,9.2 z' fill='white' stroke='{INK}' stroke-width='1.1'/></marker>"
            "</defs>")
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{self.w}' height='{self.h}' viewBox='0 0 {self.w} {self.h}'>"
               f"<rect width='100%' height='100%' fill='white'/>{defs}{''.join(self.items)}</svg>")
        Path(path).write_text(svg, encoding="utf-8")
        ok = self.check_overlaps(Path(path).stem)
        return ok
