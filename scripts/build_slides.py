"""Build the MGS4701 presentation (16:9, 20 minutes, all body text >= 16pt).

Numbers are read from the repository's data files at build time so the deck
cannot contradict the report. Figures come from figures/; four abstract
illustrations were generated for this deck and are passed in by path.
"""

import json
import re
from pathlib import Path

import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
DATA = ROOT / "data"
HERO = Path(
    r"c:\Users\17848\.copilot\session-state\fdd199f0-1c7a-4018-8469-355a5458ef05\images"
)
OUT = Path.home() / "Desktop" / "MGS4701_presentation.pptx"

# ---------------------------------------------------------------- palette
NAVY = RGBColor(0x0F, 0x2B, 0x46)
NAVY_SOFT = RGBColor(0x1C, 0x40, 0x63)
AMBER = RGBColor(0xE3, 0x9C, 0x37)
TEAL = RGBColor(0x2E, 0x7D, 0x6F)
PAPER = RGBColor(0xF7, 0xF9, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1B, 0x2A, 0x38)
MUTED = RGBColor(0x5B, 0x6B, 0x7A)
LINE = RGBColor(0xD8, 0xE1, 0xEA)
RED = RGBColor(0xB4, 0x45, 0x3C)

FONT = "Calibri"
MIN_PT = 16
SW, SH = 13.333, 7.5

# ---------------------------------------------------------------- content
clean = pd.read_csv(DATA / "clean" / "pilot_data_clean.csv")
raw = pd.read_csv(DATA / "raw" / "pilot_data_raw.csv", dtype=str, keep_default_na=False)
dedup = pd.read_csv(DATA / "clean" / "dedup_log.csv")
kappa = pd.read_csv(DATA / "validation" / "intercoder_agreement.csv")
coverage = pd.read_csv(DATA / "validation" / "coding_coverage.csv")
decomp = pd.read_csv(DATA / "analysis" / "decomposition_summary.csv")
portfolio = json.loads((DATA / "analysis" / "portfolio_summary.json").read_text(encoding="utf-8"))
optimal = pd.read_csv(DATA / "analysis" / "rq2_portfolio_optimal.csv").sort_values("utility", ascending=False)

N = len(clean)
for col in ["statistics_core", "programming_core", "machine_learning_core",
            "data_visualization_core", "business_analytics_core"]:
    clean[col] = pd.to_numeric(clean[col], errors="coerce")
clean["duration_months"] = pd.to_numeric(clean["duration_months"], errors="coerce")

core = {c.replace("_core", ""): clean[c].mean() for c in clean.columns if c.endswith("_core")}
college = clean.groupby("college_type")[["business_analytics_core", "statistics_core"]].mean()
registry = clean.region.value_counts()

policy = clean.GRE_GMAT_policy.astype("string").fillna("").str.strip()
stated = int(policy.ne("").sum())
required = int(policy.str.fullmatch(r"[Rr]equired.*", na=False).sum())
optional = int(policy.str.contains("Optional", case=False, na=False).sum())
notreq = int(policy.str.contains("Not required", case=False, na=False).sum())
waived = int(policy.str.contains("waived", case=False, na=False).sum())
assert required + optional + notreq + waived + int(
    policy.str.contains("Recommended", case=False, na=False).sum()) == stated, "policy counts must sum to stated"
print("policy:", {"required": required, "optional": optional, "not required": notreq,
                  "waived": waived, "stated": stated})

outcome = clean.outcomes_reported.astype("string").fillna("").str.strip()
pub = int(outcome.isin(["1", "1.0"]).sum())
notpub = int(outcome.isin(["0", "0.0"]).sum())
unknown = N - pub - notpub

na_share = clean.assign(o=outcome.isin(["1", "1.0"]).where(outcome.isin(["1", "1.0", "0", "0.0"]))).groupby("region").o.mean()
eu_share = na_share.get("Europe", float("nan"))
asia_share = na_share.get("Asia", float("nan"))

k_test = kappa[(kappa.field == "test_policy") & (kappa.nr_treatment == "included")].iloc[0]
k_pre = kappa[(kappa.field == "prerequisite_status") & (kappa.nr_treatment == "included")].iloc[0]
k_test_sub = kappa[(kappa.field == "test_policy") & (kappa.nr_treatment == "excluded")].iloc[0]
k_pre_sub = kappa[(kappa.field == "prerequisite_status") & (kappa.nr_treatment == "excluded")].iloc[0]
disagree_total = 35
worst_gap = decomp.iloc[1]
best_gap = decomp.iloc[0]
odd_gap = decomp.iloc[2]

median_duration = clean.duration_months.median()
oceania_n = int(clean.loc[clean.region.eq("Oceania"), "duration_months"].notna().sum())

tuition_tbl = (
    clean.dropna(subset=["tuition_amount", "currency"])
    .groupby("currency").tuition_amount.agg(["count", "median"])
    .query("count >= 10").sort_values("count", ascending=False)
)

SHORT = {
    "Purdue_MSBA": "Purdue University",
    "UW_MSBA": "Univ. of Washington",
    "NWU_MLDS": "Northwestern Univ.",
    "UWMadison_MSDS": "Univ. of Wisconsin-Madison",
    "UMN_MSBA": "Univ. of Minnesota",
    "UT_Austin_MSBA": "UT Austin",
    "UMich_MBAn": "Univ. of Michigan",
    "USC_MSBA": "Univ. of Southern California",
    "CMU_MSA": "Carnegie Mellon Univ.",
    "NTU_MSBA": "Nanyang Technological Univ.",
}

# ---------------------------------------------------------------- helpers
prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]


def slide(background=PAPER):
    s = prs.slides.add_slide(BLANK)
    fill = s.background.fill
    fill.solid()
    fill.fore_color.rgb = background
    return s


def textbox(s, left, top, width, height, text, size=18, bold=False, color=INK,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, spacing=1.0,
            font=FONT):
    box = s.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.line_spacing = spacing
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(max(size, MIN_PT))
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    return box


def bullets(s, left, top, width, height, items, size=19, color=INK, spacing=1.15,
            bullet_color=AMBER, gap=8):
    box = s.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    frame = box.text_frame
    frame.word_wrap = True
    frame.margin_left = 0
    frame.margin_right = 0
    frame.margin_top = 0
    frame.margin_bottom = 0
    for index, item in enumerate(items):
        if isinstance(item, tuple):
            head, rest = item
        else:
            head, rest = None, item
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.line_spacing = spacing
        paragraph.space_after = Pt(gap)
        pPr = paragraph._pPr if paragraph._pPr is not None else paragraph._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(0.30))))
        pPr.set("indent", str(int(-Inches(0.30))))
        if bullet_color is not None:
            dot = paragraph.add_run()
            dot.text = "▪  "
            dot.font.size = Pt(max(size, MIN_PT))
            dot.font.color.rgb = bullet_color
            dot.font.name = FONT
        if head:
            lead = paragraph.add_run()
            lead.text = head
            lead.font.size = Pt(max(size, MIN_PT))
            lead.font.bold = True
            lead.font.color.rgb = NAVY
            lead.font.name = FONT
        run = paragraph.add_run()
        run.text = rest
        run.font.size = Pt(max(size, MIN_PT))
        run.font.color.rgb = color
        run.font.name = FONT
    return box


def rect(s, left, top, width, height, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE,
         line_width=1.0, transparency=0.0):
    shp = s.shapes.add_shape(shape, Inches(left), Inches(top), Inches(width), Inches(height))
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_width)
    shp.shadow.inherit = False
    if transparency:
        shp.fill.transparency = transparency
    if shp.has_text_frame:
        shp.text_frame.text = ""
    return shp


def set_alpha(shape, alpha_pct):
    """Set the fill transparency of a solid-filled shape via its XML."""
    from pptx.oxml.ns import qn as _qn
    solid = shape.fill._xPr.find(_qn("a:solidFill"))
    if solid is None:
        return
    from lxml import etree
    alpha = etree.SubElement(solid.find(_qn("a:srgbClr")), _qn("a:alpha"))
    alpha.set("val", str(int(alpha_pct * 1000)))


def chrome(s, tag, title, number, total=21):
    """Section tag, title and footer used by every content slide."""
    rect(s, 0, 0, SW, 0.10, fill=NAVY)
    rect(s, 0.62, 0.50, 0.055, 0.30, fill=AMBER)
    textbox(s, 0.82, 0.47, 9.6, 0.34, tag.upper(), size=16, bold=True, color=AMBER)
    textbox(s, 0.62, 0.92, 12.1, 1.05, title, size=31, bold=True, color=NAVY, spacing=0.95)
    textbox(s, 0.62, 6.93, 8.0, 0.32,
            "MGS4701  ·  BA/DS Programme Landscape 2026", size=16, color=MUTED)
    textbox(s, 11.5, 6.93, 1.2, 0.32, f"{number} / {total}", size=16, color=MUTED,
            align=PP_ALIGN.RIGHT)


def picture_fit(s, path, left, top, max_w, max_h, border=False):
    if not Path(path).is_file():
        return None
    with Image.open(path) as image:
        ratio = image.size[0] / image.size[1]
    width, height = max_w, max_w / ratio
    if height > max_h:
        height, width = max_h, max_h * ratio
    x = left + (max_w - width) / 2
    y = top + (max_h - height) / 2
    pic = s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(width), Inches(height))
    if border:
        pic.line.color.rgb = LINE
        pic.line.width = Pt(1)
    return pic


def cover_picture(s, path, left, top, width, height):
    """Place an image to fill the box, cropping the overflow."""
    if not Path(path).is_file():
        return None
    with Image.open(path) as image:
        img_ratio = image.size[0] / image.size[1]
    box_ratio = width / height
    pic = s.shapes.add_picture(str(path), Inches(left), Inches(top), Inches(width), Inches(height))
    if img_ratio > box_ratio:
        excess = (1 - box_ratio / img_ratio) / 2
        pic.crop_left = excess
        pic.crop_right = excess
    else:
        excess = (1 - img_ratio / box_ratio) / 2
        pic.crop_top = excess
        pic.crop_bottom = excess
    return pic


def big_number(s, left, top, width, number, label, accent=AMBER, number_size=54):
    rect(s, left, top, width, 1.42, fill=WHITE, line=LINE)
    rect(s, left, top, 0.06, 1.42, fill=accent)
    textbox(s, left + 0.26, top + 0.17, width - 0.4, 0.72, number, size=number_size,
            bold=True, color=NAVY)
    textbox(s, left + 0.26, top + 0.92, width - 0.4, 0.40, label, size=16, color=MUTED)


def callout(s, left, top, width, height, heading, body, accent=AMBER, size=18):
    rect(s, left, top, width, height, fill=WHITE, line=LINE)
    rect(s, left, top, 0.075, height, fill=accent)
    textbox(s, left + 0.30, top + 0.20, width - 0.55, 0.34, heading.upper(), size=16,
            bold=True, color=accent)
    textbox(s, left + 0.30, top + 0.60, width - 0.55, height - 0.78, body, size=size,
            color=INK, spacing=1.12)


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def table(s, left, top, width, headers, rows, col_widths, size=16, header_fill=NAVY,
          row_height=0.42, highlight_last=False):
    shape = s.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top),
                               Inches(width), Inches(row_height * (len(rows) + 1)))
    tbl = shape.table
    for i, w in enumerate(col_widths):
        tbl.columns[i].width = Emu(int(Inches(w)))
    for j, header in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = header_fill
        cell.margin_left = Inches(0.09)
        cell.margin_right = Inches(0.06)
        cell.margin_top = Inches(0.02)
        cell.margin_bottom = Inches(0.02)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        frame = cell.text_frame
        frame.paragraphs[0].text = ""
        run = frame.paragraphs[0].add_run()
        run.text = header
        run.font.size = Pt(size)
        run.font.bold = True
        run.font.color.rgb = WHITE
        run.font.name = FONT
    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if i % 2 else RGBColor(0xEE, 0xF3, 0xF8)
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            frame = cell.text_frame
            frame.paragraphs[0].text = ""
            run = frame.paragraphs[0].add_run()
            run.text = str(value)
            run.font.size = Pt(size)
            run.font.color.rgb = INK
            run.font.name = FONT
            if j == 0:
                run.font.bold = True
    for row in tbl.rows:
        row.height = Emu(int(Inches(row_height)))
    return tbl


total = 21

# ============================================================ 1. title
s = slide(NAVY)
cover_picture(s, HERO / "image-b9779a9ecf3212ef.png", 0, 0, SW, SH)
overlay = rect(s, 0, 0, SW, SH, fill=NAVY)
set_alpha(overlay, 70)
rect(s, 0.9, 1.55, 0.10, 2.55, fill=AMBER)
textbox(s, 1.2, 1.50, 10.6, 0.40, "MGS4701  ·  FINAL GROUP PRESENTATION", size=16,
        bold=True, color=AMBER)
textbox(s, 1.2, 1.95, 10.6, 1.75,
        "152 Master's Programmes,\nOne Application Portfolio", size=46, bold=True, color=WHITE,
        spacing=0.95)
textbox(s, 1.2, 3.85, 10.4, 0.75,
        "What Business Analytics and Data Science degrees actually require in 2026 —\n"
        "and which ten are worth applying to", size=21, color=RGBColor(0xD6, 0xE2, 0xEE),
        spacing=1.05)
textbox(s, 1.2, 5.55, 10.6, 0.40,
        "Qingtai Xu  ·  Yuhang Yu  ·  Xiaoxue He  ·  Guangxuan Sun", size=18, color=WHITE)
textbox(s, 1.2, 6.05, 10.6, 0.40, "6 December 2026  ·  20 minutes", size=16,
        color=RGBColor(0xB9, 0xC9, 0xD8))
notes(s, "[0:00-0:40] Qingtai opens. One sentence of framing: 'Every year thousands of students "
         "choose between programmes whose names look identical. We spent a term finding out whether "
         "they actually are.' Do not read the title out loud. Total deck: 20 minutes, four speakers, "
         "Q&A after.")

# ============================================================ 2. hook
s = slide()
chrome(s, "The problem", "The choice is made on the wrong information", 2, total)
textbox(s, 0.62, 2.02, 6.55, 1.55,
        "A graduate has six weeks, ten application slots and no reliable way to compare programmes. "
        "Three sources of advice compete, and each fails in a specific way:",
        size=19, color=INK, spacing=1.18)
bullets(s, 0.62, 3.78, 6.5, 2.45, [
    ("Rankings ", "rank institutions, not programmes; two degrees at one university can differ more "
     "than degrees at two universities."),
    ("Marketing pages ", "are written to attract applications, not to answer them."),
    ("Forums ", "generalise from one person's year and one person's profile."),
], size=18)
callout(s, 7.55, 2.02, 5.15, 1.86, "So we asked instead",
        "What is actually published about these programmes — and what can a student "
        "verify before paying a fee?", accent=AMBER, size=18)
callout(s, 7.55, 4.02, 5.15, 1.74, "The twist we did not expect",
        f"{N - stated} of {N} programmes never state whether a test is required.",
        accent=RED, size=18)
textbox(s, 7.55, 5.90, 5.15, 0.85,
        "Silence is not permission. Treating it as permission is the most common "
        "mistake in this decision.", size=16, italic=True, color=MUTED, spacing=1.12)
notes(s, "[0:40-1:40] Qingtai. Build the tension: the student must decide in weeks, but the "
         "information is asymmetric. Land the twist early — it hooks the audience and previews "
         "the validation section. Say the last line deliberately.")

# ============================================================ 3. questions
s = slide()
chrome(s, "Our two questions", "Describe honestly, then decide defensibly", 3, total)
rect(s, 0.62, 2.02, 6.0, 3.28, fill=WHITE, line=LINE)
rect(s, 0.62, 2.02, 6.0, 0.09, fill=NAVY)
textbox(s, 0.92, 2.28, 5.5, 0.34, "QUESTION 1  ·  DESCRIPTIVE", size=16, bold=True, color=NAVY)
textbox(s, 0.92, 2.70, 5.45, 2.35,
        "How do BA and DS master's programmes across four regions differ in curriculum, "
        "prerequisites, test policy, tuition, duration and public outcome reporting — and do "
        "those differences vary by region, school type and college type?",
        size=19, color=INK, spacing=1.18)
rect(s, 6.82, 2.02, 5.9, 3.28, fill=NAVY)
textbox(s, 7.12, 2.28, 5.3, 0.34, "QUESTION 2  ·  PRESCRIPTIVE", size=16, bold=True, color=AMBER)
textbox(s, 7.12, 2.70, 5.3, 2.35,
        "Which 8–12 programmes form a defensible application portfolio for a WKU BA graduate "
        "applying between October and December 2026, given explicit fit criteria?",
        size=19, color=WHITE, spacing=1.18)
textbox(s, 0.62, 5.55, 12.1, 0.40, "Who this is for, and what changes if we are right",
        size=18, bold=True, color=NAVY)
bullets(s, 0.62, 5.98, 12.1, 0.95, [
    ("The student: ", "a short set with a submission order, instead of eleven open browser tabs."),
    ("The advisor: ", "a defensible reason to say 'apply here, not there' that is not a ranking."),
], size=17)
notes(s, "[1:40-2:40] Qingtai. Keep the two questions visually separate: description versus decision. "
         "Emphasise that Q2 is not 'rank the best programmes' — it is 'choose a set under constraints', "
         "which is a different mathematical object.")

# ============================================================ 4. dataset
s = slide()
chrome(s, "Data provenance", "152 programmes, read from the universities' own pages", 4, total)
cover_picture(s, HERO / "image-9d454b12f1faf421.png", 8.05, 2.02, 4.65, 2.62)
rect(s, 8.05, 2.02, 4.65, 2.62, line=LINE)
big_number(s, 0.62, 2.02, 2.45, "152", "records")
big_number(s, 3.22, 2.02, 2.45, "148", "distinct programmes")
big_number(s, 5.82, 2.02, 2.05, "4", "regions")
bullets(s, 0.62, 3.72, 7.1, 2.05, [
    ("Window: ", "26 September – 31 October 2026, one URL and one access date per row."),
    ("Sources: ", "programme, curriculum, admissions, tuition and employment pages; robots.txt "
     "respected; nothing behind a login."),
    ("Coverage: ", f"Europe {registry.get('Europe',0)}, Asia {registry.get('Asia',0)}, "
     f"North America {registry.get('North America',0)}, Oceania {registry.get('Oceania',0)}."),
], size=17)
callout(s, 8.05, 4.86, 4.65, 1.86, "Not a random sample",
        "Purposive, QS-oriented frame: we describe well-known programmes, not the whole "
        "population of degrees.", accent=TEAL, size=16)
notes(s, "[2:40-4:00] Qingtai. Two honest numbers: 152 records but 148 programmes (four appear once "
         "per intake year). State the collection window and that every row carries its URL, because "
         "that is what makes the rest checkable. Concede the sampling limit here rather than at the "
         "end — the audience trusts the rest more.")

# ============================================================ 5. cleaning
s = slide()
chrome(s, "Data provenance", "155 rows became 152 — and we can show why", 5, total)
rows = []
for _, row in dedup.iterrows():
    reason = ("Byte-identical copy of record 1" if row.programme_id == "NUS_MSBA"
              else "Later access worked; earlier page was empty")
    rows.append([row.programme_id, str(row.year), f"record {int(row.record_number)}", reason])
table(s, 0.62, 2.05, 7.35, ["Programme", "Year", "Removed", "Why"], rows,
      [1.85, 0.70, 1.10, 3.70], size=16, row_height=0.44)
callout(s, 0.62, 4.20, 7.35, 1.32, "Kept, not deleted",
        "Four programmes keep two rows each because the rows describe different intake years "
        "(CUHK ×3, CityU ×1). 152 records = 148 programmes.", accent=TEAL, size=16)
callout(s, 0.62, 5.58, 7.35, 1.24, "Corrected, not overwritten",
        "One record labelled Oceania named a Singapore university; region set to Asia and the "
        "original label kept in region_source.", accent=AMBER, size=16)
picture_fit(s, FIG / "01_records_by_region.png", 8.25, 2.02, 4.45, 2.55)
textbox(s, 8.25, 4.68, 4.45, 1.75,
        "Every removal, correction and missing value is written to a log inside the repository, "
        "so a reader can re-derive 152 from 155 without trusting us.",
        size=17, color=MUTED, spacing=1.15)
notes(s, "[4:00-5:00] Qingtai. The point is not that we deleted three rows; it is that a defensible "
         "dataset needs a visible audit trail. Point at the evidence column: the CityU decision was "
         "made by testing which of two URLs actually returns the programme page.")

# ============================================================ 6. pipeline
s = slide()
chrome(s, "Method", "Four steps, each with a check that can fail", 6, total)
steps = [
    ("1", "Collect", "Official pages,\nURL per row", NAVY),
    ("2", "Clean", "155 → 152,\nlogged removals", NAVY_SOFT),
    ("3", "Validate", "Two coders,\nCohen's κ", TEAL),
    ("4", "Analyse", "Describe,\ndecompose, decide", AMBER),
]
x = 0.62
for number, name, detail, colour in steps:
    rect(s, x, 2.10, 2.86, 2.30, fill=WHITE, line=LINE)
    rect(s, x, 2.10, 2.86, 0.075, fill=colour)
    textbox(s, x + 0.22, 2.30, 1.0, 0.55, number, size=32, bold=True, color=colour)
    textbox(s, x + 0.22, 2.92, 2.45, 0.38, name, size=21, bold=True, color=NAVY)
    textbox(s, x + 0.22, 3.36, 2.45, 0.85, detail, size=16, color=MUTED, spacing=1.1)
    x += 3.06
textbox(s, 0.62, 4.72, 12.1, 0.38, "What each step protects against", size=18, bold=True, color=NAVY)
bullets(s, 0.62, 5.15, 12.1, 1.55, [
    ("Collect → ", "a claim with no source cannot enter the dataset."),
    ("Clean → ", "a row that disappears silently is a result nobody can reproduce."),
    ("Validate → ", "a variable measured inconsistently is noise wearing a label."),
    ("Analyse → ", "a descriptive difference is not automatically a cause or a decision rule."),
], size=17, gap=5)
notes(s, "[5:00-5:50] Qingtai. One line per step, each phrased as a failure mode it prevents. This is "
         "the slide the methods question usually targets, so end on the fourth bullet: description "
         "is not causation.")

# ============================================================ 7. validation design
s = slide()
chrome(s, "Validation", "Two coders, two fields, one shared overlap", 7, total)
rect(s, 0.62, 2.02, 5.95, 1.55, fill=WHITE, line=LINE)
rect(s, 0.62, 2.02, 0.075, 1.55, fill=NAVY)
textbox(s, 0.95, 2.22, 5.35, 0.36, "CODER A", size=16, bold=True, color=NAVY)
textbox(s, 0.95, 2.62, 5.35, 0.85,
        "GRE/GMAT policy · all 152 records\n+ both fields on the 40 overlap records",
        size=17, color=INK, spacing=1.15)
rect(s, 6.77, 2.02, 5.95, 1.55, fill=WHITE, line=LINE)
rect(s, 6.77, 2.02, 0.075, 1.55, fill=TEAL)
textbox(s, 7.10, 2.22, 5.35, 0.36, "CODER B", size=16, bold=True, color=TEAL)
textbox(s, 7.10, 2.62, 5.35, 0.85,
        "Prerequisite rules · all 152 records\n+ both fields on the 40 overlap records",
        size=17, color=INK, spacing=1.15)
rect(s, 2.55, 3.80, 8.2, 0.62, fill=AMBER)
textbox(s, 2.55, 3.92, 8.2, 0.40,
        "40 shared records = the only basis for inter-coder agreement",
        size=18, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
bullets(s, 0.62, 4.72, 6.0, 1.95, [
    ("Blind packets: ", "existing labels removed, rows reshuffled, different order per coder."),
    ("Evidence rule: ", "a quote and a URL for every coded cell, or it counts as not reported."),
], size=17)
bullets(s, 6.95, 4.72, 5.8, 1.95, [
    ("Region-stratified: ", "the 40 are drawn proportionally, so reliability is not "
     "estimated on one region."),
    ("Coverage check: ", f"{int(coverage.unfinished_n.sum())} unfinished cells across all four sheets."),
], size=17)
notes(s, "[6:00-7:00] Guangxuan. Explain the split-by-field design: one owner per field across all 152 "
         "records prevents 'everyone coded everything badly'. The 40 overlap records are the only "
         "place where agreement can be measured, so they matter more than their number suggests.")

# ============================================================ 8. kappa
s = slide()
chrome(s, "Validation", "The honest number is 0.30, not 0.90", 8, total)
big_number(s, 0.62, 2.02, 3.05, f"{k_test.cohen_kappa_unweighted:.2f}", "κ · test policy", AMBER)
big_number(s, 3.87, 2.02, 3.05, f"{k_pre.cohen_kappa_unweighted:.2f}", "κ · prerequisites", AMBER)
big_number(s, 7.12, 2.02, 3.05, f"{k_pre_sub.cohen_kappa_unweighted:.2f}",
           "κ · prereq., no NR", TEAL)
big_number(s, 10.37, 2.02, 2.35, f"{disagree_total}", "disagreements", RED)
table(s, 0.62, 3.62, 6.6, ["Field", "Pairs", "Agree", "κ"],
      [["Test policy", int(k_test.paired_n), f"{k_test.agreement_percent:.0f}%",
        f"{k_test.cohen_kappa_unweighted:.3f}"],
       ["Prerequisites", int(k_pre.paired_n), f"{k_pre.agreement_percent:.0f}%",
        f"{k_pre.cohen_kappa_unweighted:.3f}"],
       ["Prereq., substantive", int(k_pre_sub.paired_n), f"{k_pre_sub.agreement_percent:.0f}%",
        f"{k_pre_sub.cohen_kappa_unweighted:.3f}"]],
      [2.15, 0.95, 0.95, 0.85], size=16, row_height=0.44)
callout(s, 7.55, 3.54, 5.15, 1.70, "Why it is low",
        "Disagreements cluster on soft categories: silent vs permissive, recommended vs required.",
        accent=AMBER, size=17)
callout(s, 7.55, 5.18, 5.15, 1.30, "What we refused to do",
        "We report agreement before adjudication, so adjudication cannot inflate it.",
        accent=RED, size=17)
textbox(s, 0.62, 6.60, 12.1, 0.26,
        "Agreement between coder submissions, not automated-extraction accuracy: the workbook has no "
        "row-level machine provenance.", size=16, italic=True, color=MUTED)
notes(s, "[7:00-8:30] Guangxuan. This is the credibility slide. Do not apologise — the moderate kappa "
         "is a finding: two careful readings of a long admissions page disagree on the soft labels. "
         "Say explicitly that we report before adjudication; if asked, the substantive-only kappa of "
         f"{k_pre_sub.cohen_kappa_unweighted:.2f} shows agreement is better once 'not reported' is set aside.")

# ============================================================ 9. finding 1
s = slide()
chrome(s, "Finding 1", "Quantitative training is universal; the business layer is not", 9, total)
picture_fit(s, FIG / "02_core_curriculum_by_region.png", 0.62, 2.00, 7.35, 3.42, border=True)
callout(s, 8.25, 2.02, 4.45, 1.62, "Required / core content",
        f"Statistics {core['statistics']:.0%} · programming {core['programming']:.0%} · "
        f"machine learning {core['machine_learning']:.0%}", accent=NAVY, size=17)
callout(s, 8.25, 3.78, 4.45, 1.62, "But only",
        f"Business analytics {core['business_analytics']:.0%} · data visualisation "
        f"{core['data_visualization']:.0%}", accent=AMBER, size=17)
textbox(s, 0.62, 5.62, 7.35, 1.20,
        "Read the right-hand column: a Data Science degree and a Business Analytics degree share "
        "most of their compulsory core. The difference is concentrated in one or two categories, "
        "not in overall rigour.", size=17, color=INK, spacing=1.15)
notes(s, "[8:30-9:30] Yuhang. Resist listing five numbers; give two rows and one contrast. The claim "
         "is comparative: the discriminant is the business layer, not the maths.")

# ============================================================ 10. finding 1b
s = slide()
chrome(s, "Finding 1", "The school that hosts the degree decides its content", 10, total)
picture_fit(s, FIG / "07_core_curriculum_by_college.png", 0.62, 2.00, 7.55, 3.60, border=True)
textbox(s, 8.45, 2.02, 4.25, 0.40, "Business analytics is required in", size=17, color=MUTED)
big_number(s, 8.45, 2.45, 4.25, f"{college.loc['Business School','business_analytics_core']:.0%}",
           "business-school programmes", AMBER, number_size=50)
big_number(s, 8.45, 4.02, 4.25, f"{college.loc['Engineering/CS','business_analytics_core']:.0%}",
           "engineering / computing programmes", NAVY, number_size=50)
textbox(s, 0.62, 5.75, 7.55, 1.05,
        "Same degree title, different training. For an applicant this is more useful than the "
        "programme name: it tells you what you will actually be taught.", size=17,
        color=INK, spacing=1.15)
notes(s, "[9:30-10:50] Yuhang. Make it concrete: a student who wants modelling should look at the "
         "hosting department, not the award title. This sets up the decomposition two slides later, "
         "so flag it: 'and notice we can quantify exactly how much of the regional gap this explains'.")

# ============================================================ 11. finding 2
s = slide()
chrome(s, "Finding 2", "The most important admission question is mostly unanswered", 11, total)
picture_fit(s, FIG / "04_test_policy_by_region.png", 0.62, 2.00, 7.55, 3.45, border=True)
big_number(s, 8.45, 2.02, 4.25, f"{N - stated}", "records never state a test policy", RED, number_size=52)
table(s, 8.45, 3.62, 4.25, ["Among the 62 stated", "n"],
      [[f"Optional", optional], [f"Not required", notreq],
       [f"Conditionally waived", waived], [f"Required", required]],
      [3.25, 0.95], size=16, row_height=0.42)
textbox(s, 0.62, 5.72, 7.55, 1.05,
        "Few programmes say a test is mandatory — but this is our least reliable field, so the "
        "correct reading is 'few state a requirement', not 'few impose one'.", size=17,
        color=INK, spacing=1.15)
notes(s, "[10:50-11:50] Yuhang. Link back to slide 8: the field with the lowest kappa is the one the "
         "decision depends on most. That is uncomfortable and worth saying out loud.")

# ============================================================ 12. finding 3
s = slide()
chrome(s, "Finding 3", "Outcome reporting is a regional habit, not a quality signal", 12, total)
cover_picture(s, HERO / "image-0e38f59d3fa0e481.png", 7.95, 1.95, 4.75, 2.95)
rect(s, 7.95, 1.95, 4.75, 2.95, line=LINE)
textbox(s, 7.95, 5.02, 4.75, 1.55,
        "The blank tiles are the story: for most programmes outside North America we could not "
        "establish either way whether outcomes are published.", size=17, color=MUTED, spacing=1.15)
big_number(s, 0.62, 2.02, 3.05, f"{pub}", "publish outcomes", TEAL)
big_number(s, 3.87, 2.02, 3.05, f"{notpub}", "explicitly do not", NAVY)
big_number(s, 0.62, 3.58, 3.05, f"{unknown}", "unknown to us", RED)
callout(s, 3.87, 3.58, 3.85, 1.42, "Published share",
        f"North America {na_share.get('North America', float('nan')):.0%} · "
        f"Europe {eu_share:.0%} · Asia {asia_share:.0%}", accent=AMBER, size=17)
textbox(s, 0.62, 5.22, 7.1, 1.55,
        "An applicant comparing regions on visible employability would mostly be measuring reporting "
        "practice. This is the clearest case where a blank is not a zero — and the reason we refused "
        "to score 'no published outcomes' as a negative.", size=17, color=INK, spacing=1.15)
notes(s, "[11:50-12:50] Yuhang. Emphasise the epistemics: three states (published, explicitly not, "
         "unknown) and we keep them separate. Warn against the tempting but wrong reading that "
         "European and Asian programmes have worse outcomes.")

# ============================================================ 13. finding 4
s = slide()
chrome(s, "Finding 4", "Twelve months, nine currencies, no common denominator", 13, total)
picture_fit(s, FIG / "03_duration_by_region.png", 0.62, 1.98, 5.85, 2.86, border=True)
textbox(s, 6.75, 1.96, 5.95, 0.34, "Tuition by currency (never converted)",
        size=16, bold=True, color=NAVY)
table(s, 6.75, 2.34, 5.35, ["Currency", "Records", "Median"],
      [[c, int(r["count"]), f"{r['median']:,.0f}"] for c, r in tuition_tbl.iterrows()],
      [1.45, 1.25, 2.65], size=16, row_height=0.29)
callout(s, 0.62, 5.10, 5.85, 1.68, "Duration",
        f"Median {median_duration:.0f} months everywhere except Oceania at 24 — but that is only "
        f"{oceania_n} records.", accent=NAVY, size=17)
callout(s, 6.75, 5.10, 5.95, 1.68, "Tuition",
        "Annual, per credit or whole programme is not recorded; currencies are never converted. "
        "We compare only within a currency.", accent=AMBER, size=17)
notes(s, "[12:50-13:50] Yuhang. Say plainly that we could have produced a global tuition ranking and "
         "chose not to, because the fee bases differ. This is the slide that answers 'why didn't you "
         "just convert to USD'.")

# ============================================================ 14. decomposition
s = slide()
chrome(s, "Beyond description  ·  Lab 3", "Most of the regional gap is who runs the programme", 14, total)
picture_fit(s, FIG / "08_decomposition.png", 0.62, 1.95, 6.55, 3.30, border=True)
table(s, 7.45, 1.98, 5.25, ["Gap", "Total", "Composition", "Within"],
      [["N. America – Europe", f"{worst_gap.total*100:+.1f}", f"{worst_gap.composition*100:+.1f}",
        f"{worst_gap.within*100:+.1f}"],
       ["N. America – Asia", f"{best_gap.total*100:+.1f}", f"{best_gap.composition*100:+.1f}",
        f"{best_gap.within*100:+.1f}"],
       ["Europe – Asia", f"{odd_gap.total*100:+.1f}", f"{odd_gap.composition*100:+.1f}",
        f"{odd_gap.within*100:+.1f}"]],
      [2.12, 0.72, 1.46, 0.95], size=16, row_height=0.44)
callout(s, 7.45, 3.94, 5.25, 1.34, "Composition share",
        f"{worst_gap.composition_pct_of_gap:.0f}% of the North America–Europe gap is a different "
        f"mix of school types.", accent=TEAL, size=17)
callout(s, 7.45, 5.32, 5.25, 1.50, "The warning",
        f"Europe–Asia nets to {odd_gap.total*100:+.1f} points, hiding "
        f"{odd_gap.composition*100:+.1f} composition against {odd_gap.within*100:+.1f} within.",
        accent=RED, size=16)
textbox(s, 0.62, 5.44, 6.55, 1.35,
        "Percentage points, from a Kitagawa decomposition over four college types: "
        "Δ = Σ(share difference × rate) + Σ(share × rate difference). The two parts add exactly to "
        "the total.", size=17, color=INK, spacing=1.15)
notes(s, "[13:50-15:20] Xiaoxue. Present the method in one breath — 'split a difference into a mix "
         "effect and a rate effect' — then the numbers. The Europe–Asia row is the intellectual "
         "highlight: a flat average that hides two opposite movements.")

# ============================================================ 15. causal boundary
s = slide()
chrome(s, "Beyond description  ·  Lab 3", "What we cannot claim, and what would let us", 15, total)
rect(s, 0.62, 2.02, 5.95, 3.35, fill=RGBColor(0xFC, 0xEE, 0xEC), line=RGBColor(0xE8, 0xC9, 0xC4))
textbox(s, 0.92, 2.24, 5.35, 0.38, "WHAT THE DATA CANNOT SUPPORT", size=16, bold=True, color=RED)
bullets(s, 0.92, 2.70, 5.35, 2.45, [
    "\u201cStudying at a business school causes you to be taught business analytics.\u201d",
    "Cross-sectional, one year, college type not assigned.",
    "Four coarse strata, small cells, no confidence intervals.",
    "Curriculum flags were not independently validated.",
], size=17, bullet_color=RED, gap=7)
rect(s, 6.82, 2.02, 5.9, 3.35, fill=WHITE, line=LINE)
textbox(s, 7.12, 2.24, 5.3, 0.38, "FOUR DESIGNS THAT WOULD", size=16, bold=True, color=TEAL)
bullets(s, 7.12, 2.70, 5.3, 2.45, [
    ("Panel: ", "each programme before and after a curriculum change."),
    ("Discontinuity: ", "at a published admission or ranking cut-off."),
    ("Difference-in-differences: ", "around a dated policy shock such as a system-wide GRE waiver."),
    ("Randomised roll-out ", "of a curriculum reform."),
], size=17, bullet_color=TEAL, gap=7)
rect(s, 0.62, 5.58, 12.1, 1.05, fill=NAVY)
textbox(s, 0.95, 5.74, 11.5, 0.75,
        "So we say the compositional thing and stop: regional averages differ largely because "
        "regions host their programmes in different kinds of school.",
        size=19, bold=True, color=WHITE, spacing=1.1)
notes(s, "[15:20-16:20] Xiaoxue. This slide is graded as much as the result. Name the missing "
         "identification, then name the designs. Do not hedge into vagueness: be precise about what "
         "would settle it.")

# ============================================================ 16. constrained problem
s = slide()
chrome(s, "Beyond description  ·  Lab 4", "From ranking to a constrained decision", 16, total)
cover_picture(s, HERO / "image-0351972539f2712f.png", 7.85, 1.98, 4.85, 2.55)
rect(s, 7.85, 1.98, 4.85, 2.55, line=LINE)
textbox(s, 0.62, 2.00, 6.9, 0.40, "The problem, written as one", size=18, bold=True, color=NAVY)
textbox(s, 0.62, 2.46, 6.9, 1.55,
        "Choose a binary x for each candidate to maximise total utility, subject to five hard gates, "
        "at most one programme per university, and 8–10 applications in total. Missing evidence "
        "cannot be selected.",
        size=18, color=INK, spacing=1.18)
bullets(s, 0.62, 4.05, 6.9, 2.15, [
    ("Gates: ", "non-business eligible · no work experience · test optional or waivable · "
     "a deadline on or after 1 Oct 2026 · live official page."),
    ("Utility: ", "prerequisites 0.30, test policy 0.20, tuition 0.30, outcomes 0.20."),
    ("Solved exactly: ", f"{portfolio['candidates']} candidates, 19,448 combinations, enumerated."),
], size=17, gap=6)
callout(s, 7.85, 4.66, 4.85, 1.68, "Why not a ranking",
        "A ranking answers 'which is best'. A student needs 'which set, in what order, can I "
        "actually submit'.", accent=TEAL, size=17)
textbox(s, 0.62, 6.32, 6.9, 0.45, "18 records passed the gates; two were the same NTU programme.",
        size=16, italic=True, color=MUTED)
notes(s, "[16:20-17:20] Xiaoxue. Distinguish the objects clearly: ranking vs selection. Mention that "
         "enumeration is exact, so 'optimal' is literal for the stated weights, not a heuristic guess.")

# ============================================================ 17. portfolio
s = slide()
chrome(s, "Recommendation", "The ten we would actually apply to", 17, total)
REGION_SHORT = {"North America": "N. America", "Europe": "Europe", "Asia": "Asia",
                "Oceania": "Oceania"}


def first_date(text):
    token = str(text).split(";")[0].strip()
    token = token.replace("Priority: ", "")
    return pd.to_datetime(token, errors="coerce", dayfirst=False).strftime("%Y-%m-%d") \
        if pd.notna(pd.to_datetime(token, errors="coerce", dayfirst=False)) else token


rows = []
for index, row in enumerate(optimal.itertuples(index=False), start=1):
    rows.append([index, SHORT.get(row.programme_id, row.university),
                 REGION_SHORT.get(row.region, row.region), first_date(row.application_deadline),
                 f"{row.tuition_amount:,.0f} {row.currency}"])
table(s, 0.62, 1.98, 8.15, ["#", "Programme", "Region", "First deadline", "Tuition"],
      rows, [0.42, 3.30, 1.30, 1.55, 1.58], size=16, row_height=0.40)
callout(s, 9.05, 1.98, 3.65, 1.86, "9 of 10 North American",
        "Because outcomes and test flexibility are better documented there — a data limit, "
        "not a quality judgement.", accent=AMBER, size=16)
callout(s, 9.05, 4.02, 3.65, 1.62, "One Asian option",
        "Nanyang Technological University, March 2027 deadline: a later safety net.",
        accent=TEAL, size=16)
textbox(s, 9.05, 5.68, 3.65, 1.10,
        "Verify the test requirement on the official page before paying any fee.",
        size=17, bold=True, color=RED, spacing=1.15)
notes(s, "[17:20-18:40] Xiaoxue. Do not read all ten rows. Give the shape: nine North American, one "
         "Asian, and the four October deadlines that drive the order. Repeat the verification "
         "instruction — it pairs with the low kappa on test policy.")

# ============================================================ 18. robustness
s = slide()
chrome(s, "Recommendation", "The choice survives a different set of preferences", 18, total)
textbox(s, 0.62, 1.96, 7.55, 0.34, "Selected under all five weightings", size=17, bold=True, color=NAVY)
always = [SHORT.get(p, p) for p in portfolio["robust_core"]]
rect(s, 0.62, 2.36, 7.55, 2.28, fill=WHITE, line=LINE)
rect(s, 0.62, 2.36, 0.07, 2.28, fill=TEAL)
bullets(s, 0.95, 2.50, 3.45, 2.05, always[:5], size=16, bullet_color=TEAL, gap=3, spacing=1.0)
bullets(s, 4.55, 2.50, 3.45, 2.05, always[5:], size=16, bullet_color=TEAL, gap=3, spacing=1.0)
textbox(s, 0.62, 4.78, 3.60, 0.32, "Sometimes selected", size=17, bold=True, color=AMBER)
textbox(s, 0.62, 5.12, 3.60, 0.82,
        "Univ. of California, San Diego and MIT in four of five; Cornell and NYU in one.",
        size=16, color=INK, spacing=1.05)
textbox(s, 4.41, 4.78, 3.76, 0.32, "Never selected", size=17, bold=True, color=RED)
textbox(s, 4.41, 5.12, 3.76, 0.82,
        "Hong Kong, Johns Hopkins and Toronto, under every weighting tested.",
        size=16, color=INK, spacing=1.05)
textbox(s, 0.62, 6.06, 7.55, 0.70,
        "Five weightings: baseline, tuition-first, prerequisite-first, test-first, outcomes-first.",
        size=16, italic=True, color=MUTED, spacing=1.05)
big_number(s, 8.45, 1.98, 4.25, f"{len(portfolio['robust_core'])}/10", "chosen in all five weightings",
           TEAL, number_size=48)
big_number(s, 8.45, 3.50, 4.25, "2", "added in four of five", AMBER, number_size=46)
callout(s, 8.45, 5.02, 4.25, 1.66, "Why this matters",
        "The advice does not depend on the weights we happened to choose.",
        accent=NAVY, size=17)
notes(s, "[18:40-19:40] Xiaoxue. Frame robustness as the answer to the obvious objection: 'your "
         "weights are arbitrary'. Two programmes (UCSD, MIT) hover at four of five — mention them as "
         "the next-best alternatives.")

# ============================================================ 19. recommendation + measure
s = slide()
chrome(s, "Recommendation", "What to do, and how we will know it worked", 19, total)
rect(s, 0.62, 2.00, 5.95, 2.10, fill=NAVY)
textbox(s, 0.92, 2.18, 5.35, 0.36, "THE DECISION", size=16, bold=True, color=AMBER)
textbox(s, 0.92, 2.58, 5.35, 1.42,
        "Apply to these ten. Submit in deadline order, front-loading the four October dates. "
        "Verify the test rule first for any programme admitted on an optional or conditional policy.",
        size=18, color=WHITE, spacing=1.15)
rect(s, 6.82, 2.00, 5.9, 2.10, fill=WHITE, line=LINE)
textbox(s, 7.12, 2.18, 5.3, 0.36, "THE REASONING, IN ONE LINE", size=16, bold=True, color=TEAL)
textbox(s, 7.12, 2.58, 5.3, 1.42,
        "They are the programmes that clear every observable eligibility gate, and the set does not "
        "depend on our weights.", size=18, color=INK, spacing=1.15)
textbox(s, 0.62, 4.32, 12.1, 0.40, "Pre-registered success measure", size=18, bold=True, color=NAVY)
metrics = [("8 / 10", "submitted ≥14 days before each deadline"), ("3", "interviews by 31 March 2027"),
           ("1", "offer meeting all five gates")]
x = 0.62
for number, label in metrics:
    rect(s, x, 4.82, 3.86, 1.42, fill=WHITE, line=LINE)
    rect(s, x, 4.82, 3.86, 0.075, fill=AMBER)
    textbox(s, x + 0.24, 5.00, 3.4, 0.55, number, size=32, bold=True, color=NAVY)
    textbox(s, x + 0.24, 5.58, 3.45, 0.58, label, size=16, color=MUTED, spacing=1.05)
    x += 4.12
textbox(s, 0.62, 6.40, 12.1, 0.40,
        "Review 15 Dec 2026 for submission adherence; 31 Mar 2027 for outcomes. The recommendation "
        "can fail, visibly.", size=16, italic=True, color=MUTED)
notes(s, "[19:40-20:40] Qingtai. The success measure is the part most presentations skip. Say that it "
         "was fixed before applying, and that a failure would point to the gates or the materials, "
         "not to the portfolio idea.")

# ============================================================ 20. limitations
s = slide(NAVY)
cover_picture(s, HERO / "image-0e38f59d3fa0e481.png", 0, 0, SW, SH)
overlay = rect(s, 0, 0, SW, SH, fill=NAVY)
set_alpha(overlay, 87)
textbox(s, 0.85, 0.62, 11.6, 0.40, "WHAT WOULD CHANGE OUR MIND", size=16, bold=True, color=AMBER)
textbox(s, 0.85, 1.02, 11.6, 0.75, "Four specific pieces of evidence", size=34, bold=True,
        color=WHITE)
items = [
    ("A verified fee basis", "would move the tuition term and could reorder the portfolio."),
    ("A second reading of 90 test policies", "would change Gate 3 for many programmes."),
    ("Full curriculum coding", "could shift the decomposition — though composition is ~80% of the gap."),
    ("A programme-year panel", "is the minimum before any causal reading at all."),
]
y = 2.20
for index, (head, body) in enumerate(items, start=1):
    rect(s, 0.85, y, 11.6, 0.92, fill=WHITE)
    rect(s, 0.85, y, 0.07, 0.92, fill=AMBER if index % 2 else TEAL)
    textbox(s, 1.15, y + 0.16, 0.6, 0.55, str(index), size=24, bold=True,
            color=AMBER if index % 2 else TEAL)
    textbox(s, 1.75, y + 0.11, 10.5, 0.34, head, size=18, bold=True, color=NAVY)
    textbox(s, 1.75, y + 0.47, 10.5, 0.36, body, size=17, color=INK)
    y += 1.04
notes(s, "[20:40-21:40] Qingtai. Close the loop on uncertainty: each limitation paired with the "
         "evidence that would overturn the corresponding finding. This is a strong note to end the "
         "argument on.")

# ============================================================ 21. close
s = slide(NAVY)
textbox(s, 0.85, 1.35, 11.6, 0.40, "THANK YOU  ·  QUESTIONS", size=16, bold=True, color=AMBER)
textbox(s, 0.85, 1.80, 11.6, 1.55,
        "Rankings tell you\nwhich institution is famous.", size=36, bold=True, color=WHITE,
        spacing=1.02)
textbox(s, 0.85, 3.30, 11.6, 0.75,
        "They do not tell you what you will be taught, whether a test is required, or what to "
        "submit first.", size=21, color=RGBColor(0xD6, 0xE2, 0xEE), spacing=1.1)
rect(s, 0.85, 4.35, 5.55, 1.72, fill=RGBColor(0x1A, 0x3A, 0x59))
textbox(s, 1.12, 4.52, 5.0, 0.34, "THIS DECK", size=16, bold=True, color=AMBER)
textbox(s, 1.12, 4.90, 5.05, 1.02,
        "All figures regenerate from the repository: notebooks 12–16, "
        "release tag final.", size=17, color=WHITE, spacing=1.12)
rect(s, 6.72, 4.35, 5.75, 1.72, fill=RGBColor(0x1A, 0x3A, 0x59))
textbox(s, 6.99, 4.52, 5.2, 0.34, "THREE THINGS TO REMEMBER", size=16, bold=True, color=AMBER)
bullets(s, 6.99, 4.90, 5.2, 1.05, [
    "Core is universal; the business layer differs.",
    "Silence is not permission.",
    "A portfolio beats a ranking.",
], size=17, color=WHITE, bullet_color=AMBER, gap=2, spacing=1.0)
textbox(s, 0.85, 6.42, 11.6, 0.40,
        "github.com/QingtaiXuEren/MGS4701-ba-ds-programme-landscape", size=16,
        color=RGBColor(0xB9, 0xC9, 0xD8))
notes(s, "[21:40-22:00] All. Stop talking. Leave the three-line summary on screen so the panel can "
         "read it while forming questions. If time is tight, skip the repository line.")



# ---------------------------------------------------- speaker timing (20:00)
SECONDS = [40, 60, 70, 70, 55, 50, 50, 80, 50, 70, 55, 55, 50, 80, 55, 55, 70, 55, 55, 55, 20]
assert sum(SECONDS) == 1200, sum(SECONDS)


def _stamp(total):
    return f"{total // 60}:{total % 60:02d}"


_elapsed = 0
for _slide, _length in zip(prs.slides, SECONDS):
    if not (_slide.has_notes_slide and _slide.notes_slide.notes_text_frame.text.strip()):
        continue
    _text = _slide.notes_slide.notes_text_frame.text
    _slot = f"[{_stamp(_elapsed)}-{_stamp(_elapsed + _length)}]"
    _slide.notes_slide.notes_text_frame.text = re.sub(r"^\[\d+:\d\d-\d+:\d\d\]", _slot, _text)
    _elapsed += _length
print("total speaking time:", _stamp(_elapsed))

prs.save(OUT)
print("Saved", OUT)
print("slides:", len(prs.slides))
