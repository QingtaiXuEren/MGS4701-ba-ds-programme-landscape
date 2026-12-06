"""Audit a deck for text that collides with other content, and for small fonts.

Measures every run with real Calibri metrics (PIL), wraps the text at the frame
width to count lines, then compares the bottom of the rendered text with the
first obstacle below it: another shape in the same horizontal band, or the
footer band. That separates the harmless case (a 54pt number whose box is
shorter than its line height) from the real defect (text running into the
footer).

Usage: python scripts/audit_deck.py "C:/path/to/deck.pptx"
"""

import sys
from pathlib import Path

from PIL import ImageFont
from pptx import Presentation

EMU = 914400.0
FONT_DIR = Path("C:/Windows/Fonts")
FONTS = {(False, False): "calibri.ttf", (True, False): "calibrib.ttf",
         (False, True): "calibrii.ttf", (True, True): "calibriz.ttf"}
_cache = {}
SCALE = 4


def font_for(size_pt, bold, italic):
    key = (round(size_pt * SCALE), bold, italic)
    if key not in _cache:
        path = FONT_DIR / FONTS.get((bold, italic), "calibri.ttf")
        if not path.exists():
            path = FONT_DIR / "calibri.ttf"
        _cache[key] = ImageFont.truetype(str(path), int(size_pt * SCALE))
    return _cache[key]


def width_of(text, size, bold, italic):
    return font_for(size, bold, italic).getlength(text) / SCALE


def layout_text(frame, width_in):
    """Return (needed_height_in, small_runs)."""
    width_pt = max(width_in * 72, 12)
    total = 0.0
    small = []
    for paragraph in frame.paragraphs:
        runs = [(r.text, r.font.size.pt if r.font.size else 18,
                 bool(r.font.bold), bool(r.font.italic)) for r in paragraph.runs if r.text]
        if not runs:
            continue
        for text, size, bold, italic in runs:
            if size < 16:
                small.append((size, text[:40]))
        words = []
        for text, size, bold, italic in runs:
            parts = text.split(" ")
            for i, part in enumerate(parts):
                if part:
                    words.append((part, size, bold, italic))
                if i < len(parts) - 1:
                    words.append((" ", size, bold, italic))
        lines = 1
        current = 0.0
        max_size = 0
        for word, size, bold, italic in words:
            if word == " ":
                continue
            w = width_of(word, size, bold, italic)
            space = width_of(" ", size, bold, italic)
            if current == 0:
                current = w
            elif current + space + w <= width_pt:
                current += space + w
            else:
                lines += 1
                current = w
            max_size = max(max_size, size)
        spacing = paragraph.line_spacing if isinstance(paragraph.line_spacing, float) else 1.0
        # A single line's glyphs occupy roughly 0.95em, not the full 1.22em line box,
        # so use the line pitch only for the extra lines.
        total += ((lines - 1) * max(max_size, 12) * 1.22 + max(max_size, 12) * 0.95) * spacing
        if paragraph.space_before:
            total += paragraph.space_before.pt
        if paragraph.space_after:
            total += paragraph.space_after.pt
    return total / 72, small


def bounds(shape):
    left = shape.left / EMU if shape.left is not None else 0
    top = shape.top / EMU if shape.top is not None else 0
    width = shape.width / EMU if shape.width is not None else 0
    height = shape.height / EMU if shape.height is not None else 0
    return left, top, width, height


def overlap_x(a_left, a_width, b_left, b_width, tolerance=0.08):
    return min(a_left + a_width, b_left + b_width) - max(a_left, b_left) > tolerance


def main(path, footer=6.88):
    prs = Presentation(path)
    problems = []
    for index, slide in enumerate(prs.slides, start=1):
        shapes = [s for s in slide.shapes if bounds(s)[2] > 0.2 and bounds(s)[3] > 0.2]
        for shape in shapes:
            left, top, width, height = bounds(shape)

            if shape.has_table:
                table = shape.table
                row_tops = []
                cursor = top
                for r, row in enumerate(table.rows):
                    row_need = row.height / EMU
                    for c, cell in enumerate(row.cells):
                        cell_width = table.columns[c].width / EMU - 0.18
                        need, small = layout_text(cell.text_frame, cell_width)
                        for size, text in small:
                            problems.append((index, "SMALL_FONT", f"table {size}pt '{text}'"))
                        row_need = max(row_need, need + 0.04)
                    row_tops.append((r, cursor, row_need))
                    cursor += row_need
                if cursor > footer + 0.02:
                    problems.append((index, "TABLE_OVERFLOW",
                                     f"table spans {top:.2f}->{cursor:.2f}, past footer {footer:.2f}"))
                for other in shapes:
                    if other is shape:
                        continue
                    o_left, o_top, o_width, _ = bounds(other)
                    if overlap_x(left, width, o_left, o_width) and top + 0.15 < o_top < cursor - 0.02:
                        problems.append((index, "TABLE_COLLISION",
                                         f"row content reaches {cursor:.2f}, overlapping shape at {o_top:.2f}"))
                        break
                continue

            if not shape.has_text_frame or not shape.text_frame.text.strip():
                continue
            if top > footer + 0.02:
                continue  # the footer line itself
            needed, small = layout_text(shape.text_frame, width - 0.05)
            for size, text in small:
                problems.append((index, "SMALL_FONT", f"{size}pt '{text}'"))
            if needed <= 0.05:
                continue
            # Text escaping its own card is a visual defect. Display numbers
            # (>= 40pt) are exempt: their glyphs sit at the top of a taller line box.
            sizes = [r.font.size.pt for para in shape.text_frame.paragraphs
                     for r in para.runs if r.font.size]
            is_display = bool(sizes) and max(sizes) >= 40
            if not is_display and needed > height + 0.12:
                problems.append((index, "SPILL",
                                 f"[{left:.2f},{top:.2f}] text needs {needed:.2f}in, box {height:.2f}in"))
            bottom = top + needed
            obstacles = []
            for other in shapes:
                if other is shape:
                    continue
                o_left, o_top, o_width, _ = bounds(other)
                if overlap_x(left, width, o_left, o_width) and o_top >= top + 0.18:
                    obstacles.append(o_top)
            limit = min(min(obstacles) if obstacles else footer, footer)
            if bottom > limit + 0.03:
                problems.append(
                    (index, "COLLISION",
                     f"[{left:.2f},{top:.2f} w{width:.2f}] needs {needed:.2f} -> bottom "
                     f"{bottom:.2f} vs obstacle {limit:.2f}")
                )
    print(f"slides: {len(prs.slides)}   problems: {len(problems)}")
    for index, kind, detail in problems:
        print(f"  slide {index:2d}  {kind:15s} {detail}")
    return len(problems)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else str(
        Path.home() / "Desktop" / "MGS4701_presentation.pptx")
    main(target)
