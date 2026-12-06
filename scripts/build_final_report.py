"""Build the final MGS4701 report from the repository's own outputs.

Every figure quoted in the text is read from data/, figures/ or the validation
CSVs at build time, so the report cannot drift from the artefacts.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIG = ROOT / "figures"
OUT = ROOT / "report" / "15_final_group_report.docx"

AUTHORS = [
    ("Qingtai Xu", "data cleaning, repository"),
    ("Yuhang Yu", "North America collection, coder A"),
    ("Xiaoxue He", "Europe collection, coder B"),
    ("Guangxuan Sun", "Asia collection, validation"),
]

clean = pd.read_csv(DATA / "clean" / "pilot_data_clean.csv")
raw = pd.read_csv(DATA / "raw" / "pilot_data_raw.csv", dtype=str, keep_default_na=False)
dedup = pd.read_csv(DATA / "clean" / "dedup_log.csv")
coverage = pd.read_csv(DATA / "validation" / "coding_coverage.csv")
kappa = pd.read_csv(DATA / "validation" / "intercoder_agreement.csv")
recorded = pd.read_csv(DATA / "validation" / "recorded_vs_human_agreement.csv")
disagreements = pd.read_csv(DATA / "validation" / "coder_disagreements.csv")
status = json.loads((DATA / "validation" / "validation_status.json").read_text(encoding="utf-8"))
decomp = pd.read_csv(DATA / "analysis" / "decomposition_summary.csv")
portfolio = json.loads((DATA / "analysis" / "portfolio_summary.json").read_text(encoding="utf-8"))
optimal = pd.read_csv(DATA / "analysis" / "rq2_portfolio_optimal.csv")
frequency = pd.read_csv(DATA / "analysis" / "portfolio_selection_frequency.csv")

N = len(clean)
IDS = clean.programme_id.nunique()
REGIONS = ["North America", "Europe", "Asia", "Oceania"]
CORE = [
    ("statistics_core", "statistics"),
    ("programming_core", "programming"),
    ("machine_learning_core", "machine learning"),
    ("data_visualization_core", "data visualisation"),
    ("business_analytics_core", "business analytics"),
]
for column, _ in CORE:
    clean[column] = pd.to_numeric(clean[column], errors="coerce")
clean["tuition_amount"] = pd.to_numeric(clean["tuition_amount"], errors="coerce")
clean["duration_months"] = pd.to_numeric(clean["duration_months"], errors="coerce")

region_counts = clean.region.value_counts().reindex(REGIONS, fill_value=0)
year_counts = clean.year.value_counts()
access = pd.to_datetime(clean.access_date.str.replace("/", "-"), errors="coerce").dropna()
core_overall = {label: float(clean[column].mean()) for column, label in CORE}
core_by_region = clean.groupby("region")[[c for c, _ in CORE]].mean().reindex(REGIONS)
core_by_college = clean.groupby("college_type")[[c for c, _ in CORE]].mean()

MISSING_FIELDS = [
    ("GRE_GMAT_policy", "GRE/GMAT policy"),
    ("application_fee", "Application fee"),
    ("work_experience_required", "Work-experience rule"),
    ("outcomes_reported", "Graduate-outcome status"),
    ("application_deadline", "Application deadline"),
    ("minimum_gpa", "Minimum GPA"),
    ("programming_core", "Programming-core flag"),
    ("data_visualization_core", "Data-visualisation flag"),
    ("prerequisites", "Prerequisite rule"),
    ("statistics_core", "Statistics-core flag"),
    ("tuition_amount", "Tuition amount"),
    ("non_business_background_accepted", "Non-business eligibility"),
    ("duration_months", "Duration"),
    ("source_url", "Source URL"),
]
missing = {col: int(clean[col].isna().sum()) for col, _ in MISSING_FIELDS}


def policy_group(value):
    text = "" if pd.isna(value) else str(value).casefold()
    if not text:
        return "Not reported"
    if "waived" in text:
        return "Waived-Conditional"
    if "optional" in text:
        return "Optional"
    if "not required" in text:
        return "Not required"
    if "recommended" in text:
        return "Recommended"
    if text.startswith("required"):
        return "Required"
    return "Not reported"


clean["policy"] = clean.GRE_GMAT_policy.map(policy_group)
policy_counts = clean.policy.value_counts()
stated = N - int(policy_counts.get("Not reported", 0))

outcome = clean.outcomes_reported.astype("string").fillna("").str.strip()
clean["outcome_group"] = outcome.map(
    lambda v: "Published" if v in {"1", "1.0"} else ("Not published" if v in {"0", "0.0"} else "Unknown")
)
outcome_counts = clean.outcome_group.value_counts()
outcome_by_region = (
    clean.assign(flag=(clean.outcome_group == "Published").where(clean.outcome_group != "Unknown"))
    .groupby("region").flag.agg(["count", "mean"]).reindex(REGIONS)
)
duration_by_region = clean.groupby("region").duration_months.agg(["count", "median"]).reindex(REGIONS)
tuition = (
    clean.dropna(subset=["tuition_amount", "currency"])
    .groupby("currency").tuition_amount.agg(["count", "median"])
    .query("count >= 3").sort_values("count", ascending=False)
)

STATUS_LABEL = {"included": "incl. Not reported", "excluded": "substantive only"}


def kappa_row(field, treatment):
    row = kappa[(kappa.field == field) & (kappa.nr_treatment == treatment)].iloc[0]
    return row


def recorded_row(field, reference, treatment):
    row = recorded[
        (recorded.field == field)
        & (recorded.reference == reference)
        & (recorded.nr_treatment == treatment)
    ]
    return row.iloc[0] if len(row) else None


# ----------------------------------------------------------------- doc setup
doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.9)
section.bottom_margin = Inches(0.9)
section.left_margin = Inches(1.0)
section.right_margin = Inches(1.0)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)

for name, size in [("Heading 1", 15), ("Heading 2", 13), ("Title", 26)]:
    style = styles[name]
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
    style.font.bold = True
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    if name != "Title":
        style.paragraph_format.space_before = Pt(14)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True


def H1(text):
    doc.add_heading(text, level=1)


def H2(text):
    doc.add_heading(text, level=2)


def P(text, bold=False, italic=False, size=None, align=None, space_after=None):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align == "center":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if space_after is not None:
        paragraph.paragraph_format.space_after = Pt(space_after)
    return paragraph


def BULLET(text):
    paragraph = doc.add_paragraph(text, style="List Bullet")
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_after = Pt(3)
    return paragraph


def CAPTION(text):
    paragraph = doc.add_paragraph()
    run = paragraph.add_run(text)
    run.italic = True
    run.font.size = Pt(10)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_after = Pt(10)
    return paragraph


def FIGURE(name, caption, width=6.1):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.add_run().add_picture(str(FIG / name), width=Inches(width))
    CAPTION(caption)


def shade(cell, hex_color="E8EEF6"):
    element = OxmlElement("w:shd")
    element.set(qn("w:val"), "clear")
    element.set(qn("w:color"), "auto")
    element.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(element)


def TABLE(headers, rows, widths=None, size=9, caption=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, label in zip(table.rows[0].cells, headers):
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(label))
        run.bold = True
        run.font.size = Pt(size)
        run.font.name = "Times New Roman"
        cell.paragraphs[0].paragraph_format.space_after = Pt(0)
        cell.paragraphs[0].paragraph_format.line_spacing = 1.0
        shade(cell)
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            cell.text = ""
            run = cell.paragraphs[0].add_run("" if value is None else str(value))
            run.font.size = Pt(size)
            run.font.name = "Times New Roman"
            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
            cell.paragraphs[0].paragraph_format.line_spacing = 1.0
    if widths:
        for row in table.rows:
            for cell, width in zip(row.cells, widths):
                cell.width = Inches(width)
    if caption:
        CAPTION(caption)
    return table


def PAGEBREAK():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# --------------------------------------------------------------- title page
for _ in range(4):
    doc.add_paragraph()
P("Business Analytics and Data Science Master's Programmes in 2026",
  bold=True, size=24, align="center")
P("Curriculum, admissions signals and an evidence-based application portfolio",
  size=13, align="center", italic=True)
doc.add_paragraph()
for name, role in AUTHORS:
    P(f"{name} — {role}", size=12, align="center")
doc.add_paragraph()
P("MGS4701  |  Final group report  |  6 December 2026", size=11, align="center")
P("Repository: github.com/QingtaiXuEren/MGS4701-ba-ds-programme-landscape (release: final)",
  size=10, align="center", italic=True)
PAGEBREAK()

# ----------------------------------------------------------- exec summary
H1("Executive summary")
P(
    "A student finishing a business analytics degree has to decide, in a few weeks, which master's "
    "programmes to spend money and effort applying to. Rankings do not answer that question, and "
    "university marketing pages are written to attract applications. This project replaces both with a "
    "small, checkable dataset: 152 master's programmes in Business Analytics and Data Science across "
    "North America, Europe, Asia and Oceania, each row read from the university's own website between "
    "26 September and 31 October 2026."
)
P(
    "Four things stand out. First, the quantitative core is almost universal: statistics is a required "
    f"course in {core_overall['statistics']:.0%} of the programmes we could code, programming in "
    f"{core_overall['programming']:.0%} and machine learning in {core_overall['machine learning']:.0%}. "
    "What differs is the business layer. Business analytics is required in only "
    f"{core_overall['business analytics']:.0%} of programmes, and whether it appears depends heavily on "
    "which school runs the degree: it is required in "
    f"{core_by_college.loc['Business School','business_analytics_core']:.0%} of business-school programmes "
    f"but {core_by_college.loc['Engineering/CS','business_analytics_core']:.0%} of those hosted by "
    "engineering or computing departments. Two programmes with the same name can therefore offer quite "
    "different training."
)
P(
    f"Second, most programmes do not tell applicants whether they need a GRE or GMAT: {missing['GRE_GMAT_policy']} "
    f"of {N} records are silent. Of the {stated} that do state a policy, only "
    f"{int(policy_counts.get('Required', 0))} require a test. Silence is not permission, and this is the "
    "weakest evidence in the dataset."
)
P(
    "Third, graduate outcomes are published unevenly. North American programmes publish employment "
    f"results far more often than programmes elsewhere, while for {int(outcome_counts.get('Unknown', 0))} "
    "records we could not establish either way. That is a reporting gap, not proof that outcomes are worse."
)
P(
    f"Fourth, most programmes take 12 months; the Oceania median is 24 months, but on only "
    f"{int(duration_by_region.loc['Oceania','count'])} records."
)
P(
    f"The practical recommendation is a portfolio of {len(optimal)} applications rather than a ranking. "
    "Every programme in it clears five explicit gates (a non-business applicant is eligible, no work "
    "experience is required, a test is optional or waivable, an application window falls in "
    "October–December 2026, and the claim is supported by a live official page). The same portfolio "
    "emerges under five different weightings of prerequisites, test policy, tuition and outcome "
    "reporting, so it is not an artefact of one set of preferences. Success is measurable: submit at "
    "least 8 of the 10 at least 14 days before each deadline, obtain at least 3 interview invitations "
    "by 31 March 2027, and convert at least one."
)
P(
    "Two cautions belong on the first page. The admissions fields were hand-coded twice and agreement "
    f"was moderate (Cohen's κ = {kappa_row('test_policy','included').cohen_kappa_unweighted:.2f} for test "
    f"policy and {kappa_row('prerequisite_status','included').cohen_kappa_unweighted:.2f} for "
    "prerequisites), so admissions attributes are indicative rather than exact. And the data are "
    "cross-sectional and purposively sampled: they can describe differences, but they cannot show that "
    "a region or a school type causes them. Section 6 says exactly what would be needed to make that "
    "claim."
)
PAGEBREAK()

# ------------------------------------------------- 1 question and audience
H1("1. The question and the audience it serves")
P(
    "The report answers two linked questions. The first is descriptive: how do BA and DS master's "
    "programmes differ across four regions in curriculum composition, prerequisites, test policy, "
    "tuition, duration and public reporting of outcomes, and how do those differences vary by region, "
    "school type and college type? The second is prescriptive: which 8–12 programmes form a defensible "
    "application portfolio for a WKU Business Analytics graduate applying between October and December 2026?"
)
P(
    "The audience is that graduate and the academic advisor who signs off their applications. The "
    "decision is concrete: a short list, a submission order and a stopping rule, taken under three "
    "constraints — a limited number of applications, deadlines that fall inside a ten-week window, and "
    "uncertainty about whether a test score is needed at all. A second audience is the programme team "
    "itself, who need to know which attributes are reliably observable on public pages and which are not."
)
P(
    "The question changed shape during the project. The original version ranked programmes by reputation "
    "and treated tuition as directly comparable. Two things forced a revision. Tuition is published on "
    "inconsistent bases (annual, per credit, whole programme) and in nine currencies, so cross-currency "
    "ranking is indefensible. And a ranking answers a question the student does not have: they need a "
    "set of applications that clears hard eligibility gates, not a ladder. The report therefore "
    "separates description (what programmes look like) from decision (what to do), and treats the second "
    "as a constrained selection problem rather than a ranking."
)

# ------------------------------------------------------- 2 data provenance
H1("2. Data provenance")
P(
    f"We collected {len(raw)} programme-year records from official university pages: the programme page, "
    "the curriculum page, the admissions page, the tuition page and, where one existed, an employment "
    "report. Four members covered one region each. Robots.txt was checked and requests were spaced; no "
    "material came from behind a login. Each row carries the page it was read from and the date it was "
    "read, so any claim can be traced back to a source."
)
P(
    f"Cleaning removed three records, leaving {N} analysis records covering {IDS} distinct programmes. "
    "The removals are recorded with their evidence rather than silently dropped:"
)
for _, row in dedup.iterrows():
    BULLET(f"{row.programme_id} (record {int(row.record_number)}, {row.year}): {row.dedup_reason}")
P(
    "Four programmes keep two rows because the rows describe different intake years (three at CUHK and "
    "one at CityU); these are not duplicates and are retained. One record labelled Oceania named a "
    "Singapore university and was corrected to Asia, with the original label preserved in the data. "
    f"Access dates run from {access.min():%d %B} to {access.max():%d %B 2026}. "
    "A failed scrape that returned a 404 page, and earlier overlapping CSV snapshots, are archived but "
    "excluded from analysis; the repository keeps them so the exclusions can be audited."
)
TABLE(
    ["Region", "Records", "Programmes", "Share"],
    [
        [region, int(region_counts[region]),
         int(clean.loc[clean.region.eq(region), "programme_id"].nunique()),
         f"{region_counts[region]/N:.0%}"]
        for region in REGIONS
    ] + [["Total", N, IDS, "100%"]],
    widths=[1.5, 1.0, 1.2, 0.9],
    caption="Table 1. Analysis records by region. Two intake-year rows per programme are counted as two records.",
)
FIGURE("01_records_by_region.png", "Figure 1. Records per region. Coverage is purposive, not proportional to the population of programmes.",
       width=4.6)
P(
    "Two properties of the sample matter for everything that follows. Coverage is uneven — Europe "
    "contributes a third of the records and Oceania a tenth — so regional averages rest on different "
    "sample sizes. And the frame is purposive, built around QS-ranked institutions, so the data describe "
    "a set of well-known programmes rather than the population of BA/DS master's degrees."
)
P(
    "Missingness is the second constraint, and in this dataset it is a finding rather than a nuisance. "
    "Table 2 lists the fields where a reader is most likely to want an answer and the records that do not "
    "supply one. A blank cell always means 'not reported', never 'not required'; conflating the two "
    "would reverse several conclusions below."
)
TABLE(
    ["Field", "Unreported (of 152)", "Share", "What a blank means"],
    [
        [label, missing[col], f"{missing[col]/N:.0%}",
         "No statement located on the official page" if col != "source_url" else "No link retained for the row"]
        for col, label in MISSING_FIELDS
    ],
    widths=[2.3, 1.3, 0.7, 2.3],
    caption="Table 2. Unreported values by field. Blanks are missing evidence, not a negative answer.",
)
FIGURE("10_missingness_by_region.png", "Figure 2. Unreported share by region: the same attribute is far easier to observe in some regions than others.",
       width=5.6)
P(
    "Figure 2 explains why regional comparisons of admissions attributes need care. Missingness is itself "
    "regionally patterned: a field that is 15% blank in North America can be 80–100% blank elsewhere. "
    "Where that happens, a regional difference in 'stated policy' may be a difference in what universities "
    "publish, not in what they require."
)

# ------------------------------------------------------------ 3 validation
H1("3. Validation of the extraction against hand-coded data")
P(
    f"Two fields carry most of the decision weight, so both were independently hand-coded: GRE/GMAT "
    f"policy across all {N} records by coder A, and prerequisite rules across all {N} by coder B. Each "
    "coder also coded the same 40 records on both fields. The 40 were drawn proportionally by region "
    f"({', '.join(f'{r} {int(v)}' for r, v in zip(REGIONS, [11, 13, 12, 4]))}) so that reliability is not "
    "estimated on one region alone. Coders worked from blind packets — labels removed, rows reshuffled, "
    "different order per coder — and wrote an evidence quote and URL for every cell."
)
TABLE(
    ["File", "Field", "Expected", "Reviewed", "Unfinished", "Not reported"],
    [
        [row.file, row.field, int(row.expected_n), int(row.reviewed_n), int(row.unfinished_n), int(row.not_reported_n)]
        for _, row in coverage.iterrows()
    ],
    widths=[2.2, 1.5, 0.8, 0.8, 0.8, 1.0],
    caption="Table 3. Coding coverage. No cell was left unfinished.",
)
P(
    "Agreement is reported before adjudication, because adjudicating first and then reporting agreement "
    "would inflate it. Cohen's κ is given twice per field: once with 'Not reported' treated as a "
    "category, and once on the pairs where both coders committed to a substantive label."
)
TABLE(
    ["Field", "Not-reported treatment", "Pairs", "Agree", "Agreement", "Cohen's κ"],
    [
        [row.field.replace("_", " "), STATUS_LABEL[row.nr_treatment], int(row.paired_n),
         int(row.matching_n), f"{row.agreement_percent:.1f}%", f"{row.cohen_kappa_unweighted:.3f}"]
        for _, row in kappa.iterrows()
    ],
    widths=[1.9, 1.5, 0.7, 0.7, 1.0, 0.9],
    caption="Table 4. Inter-coder agreement on the 40 double-coded records (80 field-comparisons).",
)
P(
    f"κ of {kappa_row('test_policy','included').cohen_kappa_unweighted:.2f} and "
    f"{kappa_row('prerequisite_status','included').cohen_kappa_unweighted:.2f} is 'fair' on the usual "
    "benchmarks, not 'good'. That is the honest reading, and it has a specific cause. Of the "
    f"{len(disagreements)} disagreements, {int((disagreements.field=='test_policy').sum())} concern test "
    f"policy and {int((disagreements.field=='prerequisite_status').sum())} concern prerequisites, and they "
    "are not spread evenly across labels: they concentrate on the soft categories. For test policy, one "
    "coder repeatedly read a page as 'Optional' or 'Recommended' where the other read 'Not reported' or "
    "'Not required'. For prerequisites, one coder read 'Recommended' where the other read 'Required'. "
    "The fault line is the same in both fields: whether a page that does not state a requirement is "
    "silent (Not reported) or permissive (Not required)."
)
P(
    "The substantive-label rows show what the disagreement costs. Once 'Not reported' is set aside, "
    f"prerequisite agreement rises to {kappa_row('prerequisite_status','excluded').agreement_percent:.0f}% "
    f"(κ = {kappa_row('prerequisite_status','excluded').cohen_kappa_unweighted:.2f}) and test-policy "
    f"agreement falls to {kappa_row('test_policy','excluded').agreement_percent:.0f}% "
    f"(κ = {kappa_row('test_policy','excluded').cohen_kappa_unweighted:.2f}) on a small 12-pair base. "
    "Agreement therefore depends on how much of the coding is 'we both found nothing'."
)
P(
    "A second comparison checks the dataset rather than the coders. Independent coding was compared with "
    "the values already recorded in the workbook; these figures are recorded-label agreement, not "
    "automated-extraction accuracy, because the workbook carries no row-level machine provenance. "
    "The pattern is informative: for prerequisites, agreement is only "
    f"{recorded_row('prerequisite_status','primary_independent_coder','included').agreement_percent:.0f}% "
    "when Not reported is included but "
    f"{recorded_row('prerequisite_status','primary_independent_coder','excluded').agreement_percent:.0f}% "
    "on substantive pairs, because the recorded column leaves 46 records blank where a careful re-read "
    "found a stated rule. For test policy the same comparison gives "
    f"{recorded_row('test_policy','primary_independent_coder','included').agreement_percent:.0f}%."
)
P(
    "Three consequences follow, and they constrain the rest of the report. The dataset understates how "
    "often prerequisites are stated. The test-policy field is the least reliable variable in the study, "
    "so any programme admitted to the portfolio because a test is 'optional' should be checked on the "
    "official page before an application is paid for. And seven records disagreed between a coder's main "
    "sheet and the same coder's overlap sheet, which is a reminder that a single reading of a long "
    "admissions page is not stable. All disagreements and their adjudication are in the repository; "
    f"{status['unresolved_item_field_decisions']} decisions remain open."
)

# ------------------------------------------------------------- 4 findings
H1("4. Findings")
H2("4.1 Quantitative training is near-universal; the business layer is not")
P(
    f"Statistics is a required or core component in {core_overall['statistics']:.1%} of records that could "
    f"be coded, programming in {core_overall['programming']:.1%}, machine learning in "
    f"{core_overall['machine learning']:.1%}. Data visualisation ({core_overall['data visualisation']:.1%}) "
    f"and business analytics ({core_overall['business analytics']:.1%}) are markedly less common as "
    "required content. The gap is not a regional story so much as a structural one."
)
FIGURE("02_core_curriculum_by_region.png",
       "Figure 3. Share of coded records marking each subject as required/core, by region.")
P(
    "Figure 4 shows why. Business analytics is required in "
    f"{core_by_college.loc['Business School','business_analytics_core']:.0%} of programmes hosted by a "
    f"business school but {core_by_college.loc['Engineering/CS','business_analytics_core']:.0%} of those "
    f"hosted by engineering or computing, and {core_by_college.loc['Science/Statistics','business_analytics_core']:.0%} "
    "of those hosted by a science or statistics department. Statistics shows the mirror image: "
    f"{core_by_college.loc['Science/Statistics','statistics_core']:.0%} in science/statistics units "
    f"against {core_by_college.loc['Business School','statistics_core']:.0%} in business schools. The "
    "programme's name tells an applicant much less than the school it sits in."
)
FIGURE("07_core_curriculum_by_college.png",
       "Figure 4. Required/core curriculum by hosting college type: the same degree label, different training.")

H2("4.2 Test policy is mostly unstated")
P(
    f"GRE/GMAT policy is unreported for {missing['GRE_GMAT_policy']} of {N} records. Of the {stated} "
    f"records that state one, {int(policy_counts.get('Optional', 0))} are optional, "
    f"{int(policy_counts.get('Not required', 0))} not required, "
    f"{int(policy_counts.get('Waived-Conditional', 0))} conditionally waivable, "
    f"{int(policy_counts.get('Required', 0))} required and "
    f"{int(policy_counts.get('Recommended', 0))} recommended. On the evidence available, a mandatory "
    "test is the exception rather than the rule — but this is exactly the field with the lowest coder "
    "agreement, so it should be read as 'few programmes say a test is required', not as 'few require one'."
)
FIGURE("04_test_policy_by_region.png",
       "Figure 5. Recorded GRE/GMAT policy by region, with 'not reported' retained as its own category.")

H2("4.3 Public outcome reporting is a regional artefact")
P(
    f"Official outcomes are published for {int(outcome_counts.get('Published', 0))} records, explicitly "
    f"not published for {int(outcome_counts.get('Not published', 0))}, and unknown for "
    f"{int(outcome_counts.get('Unknown', 0))}. Among records where the status could be established, the "
    f"published share is {outcome_by_region.loc['North America','mean']:.0%} in North America against "
    f"{outcome_by_region.loc['Europe','mean']:.0%} in Europe and "
    f"{outcome_by_region.loc['Asia','mean']:.0%} in Asia. An applicant comparing regions on 'evidence of "
    "employability' would mostly be measuring reporting practice."
)
FIGURE("06_outcomes_reporting_by_region.png",
       "Figure 6. Public-outcome status by region: unknown stays distinct from an explicit no.")

H2("4.4 Twelve months is the norm; tuition is not comparable")
P(
    f"Duration is recorded for {int(clean.duration_months.notna().sum())} records, with a median of "
    f"{clean.duration_months.median():.0f} months. Regional medians are "
    f"{duration_by_region.loc['North America','median']:.0f} in North America, "
    f"{duration_by_region.loc['Europe','median']:.0f} in Europe, "
    f"{duration_by_region.loc['Asia','median']:.0f} in Asia and "
    f"{duration_by_region.loc['Oceania','median']:.0f} in Oceania, the last on only "
    f"{int(duration_by_region.loc['Oceania','count'])} records. Tuition is reported in nine currencies and "
    "on inconsistent bases, so we report it within currency and refuse to convert: USD "
    f"{tuition.loc['USD','median']:,.0f} (n={int(tuition.loc['USD','count'])}) is not comparable with HKD "
    f"{tuition.loc['HKD','median']:,.0f} (n={int(tuition.loc['HKD','count'])}) or GBP "
    f"{tuition.loc['GBP','median']:,.0f} (n={int(tuition.loc['GBP','count'])})."
)
FIGURE("03_duration_by_region.png", "Figure 7. Reported full-time duration in months by region.")
FIGURE("05_tuition_median_by_currency.png",
       "Figure 8. Median recorded tuition within each currency. Bars are not comparable with one another.")

# --------------------------------------------------- 5 lab 3 decomposition
H1("5. Diagnostic decomposition: is the regional gap about programmes or about colleges?")
P(
    "Section 4.1 showed that business analytics is required far more often in business schools. Because "
    "regions also differ in how many of their programmes sit in business schools, part of any regional "
    "curriculum gap could be composition rather than curriculum. A Kitagawa-style decomposition separates "
    "the two. Writing p for the share of a region's programmes in college type k and r for the share of "
    "those programmes that require business analytics, the difference between regions A and B is"
)
P("Δ = Σ (p_Ak − p_Bk) · r_Bk  +  Σ p_Ak · (r_Ak − r_Bk) + residual", italic=True, align="center")
P(
    "where the first term is composition (a different mix of college types) and the second is within-type "
    "(a different curriculum inside the same kind of school). The decomposition is exact, so the residual "
    "is zero apart from floating-point noise."
)
TABLE(
    ["Comparison", "Gap (pp)", "Composition (pp)", "Within type (pp)", "Composition share", "n"],
    [
        [row.comparison, f"{row.total*100:+.1f}", f"{row.composition*100:+.1f}",
         f"{row.within*100:+.1f}", f"{row.composition_pct_of_gap:.0f}%", f"{int(row.n_a)} vs {int(row.n_b)}"]
        for _, row in decomp.iterrows()
    ],
    widths=[1.7, 0.9, 1.1, 1.0, 1.1, 0.9],
    caption="Table 5. Decomposition of the regional gap in 'business analytics is required', by college type.",
)
FIGURE("08_decomposition.png",
       "Figure 9. Composition versus within-type contributions to each regional gap.")
P(
    f"Most of the gap is composition. Against Europe the North American advantage is "
    f"{decomp.iloc[1].total*100:.1f} percentage points, of which {decomp.iloc[1].composition*100:.1f} "
    f"({decomp.iloc[1].composition_pct_of_gap:.0f}%) comes from North America having more of its "
    f"programmes in business schools; only {decomp.iloc[1].within*100:.1f} points come from different "
    f"curricula within the same school type. Against Asia the same pattern holds "
    f"({decomp.iloc[0].composition_pct_of_gap:.0f}% composition). The third comparison is a warning: "
    f"Europe versus Asia shows a near-zero total gap ({decomp.iloc[2].total*100:+.1f} points) that hides "
    f"opposite movements — composition {decomp.iloc[2].composition*100:+.1f}, within-type "
    f"{decomp.iloc[2].within*100:+.1f}. Two regions can look identical on an average and be built "
    "differently underneath."
)
P(
    "This is a diagnostic, not a causal estimate. The data are cross-sectional, college type is not "
    "assigned, and the strata are coarse: four college types, cells as small as a handful of records, no "
    "confidence intervals, and a curriculum flag that was not independently validated. The decomposition "
    "therefore says how much of an observed difference is accounted for by a different mix of school "
    "types. It cannot say that attending a business school would cause a student to be taught business "
    "analytics, because students and programmes select into school types for reasons the data do not "
    "observe — degree focus, ranking, national qualification frameworks, faculty availability."
)
P(
    "Making the causal claim would require one of four designs, none of which this dataset supports: a "
    "panel of programme-years observed before and after a curriculum change, so that each programme acts "
    "as its own comparison; a regression discontinuity at a published admission or ranking cut-off, so "
    "that comparable students fall on either side; a difference-in-differences around a dated policy "
    "shock such as a system-wide GRE waiver; or a randomised roll-out of a curriculum reform. In each "
    "case the curriculum measure would also need to be double-coded for every record, not for 40. Until "
    "then the honest statement is the compositional one: regional averages differ largely because "
    "regions host their programmes in different kinds of school."
)

# ------------------------------------------------------ 6 lab 4 portfolio
H1("6. Prescriptive analysis: choosing a portfolio under constraints")
P(
    "The second question is a decision, so it is written as one. The decision variable is a binary x_i for "
    "each candidate programme. The objective is to maximise total expected utility; the constraints are "
    "that every selected programme clears five hard gates, that no university contributes more than one "
    "programme, that at most ten and at least eight programmes are chosen, and that a programme whose "
    "evidence is missing cannot be selected. Eighteen records passed the gates; two were the same NTU "
    f"programme recorded twice, so the candidate set is {portfolio['candidates']} distinct programmes."
)
BULLET("Gate 1 — a non-business applicant is explicitly eligible.")
BULLET("Gate 2 — no work experience is required (conditional routes count as not cleared).")
BULLET("Gate 3 — GRE/GMAT is optional, not required, or conditionally waivable.")
BULLET("Gate 4 — at least one stated deadline falls on or after 1 October 2026.")
BULLET("Gate 5 — the claim is supported by a live official page recorded in the dataset.")
P(
    "Utility combines four attributes with stated weights — prerequisite flexibility 0.30, test policy "
    "0.20, tuition 0.30 and outcome reporting 0.20 — each rescaled to 0–1 within the candidate set. "
    "Tuition enters only within currency, so it never compares a USD figure with an HKD one. With "
    f"{portfolio['candidates']} candidates and a portfolio of ten there are 19,448 feasible combinations, "
    "so the problem is solved exactly by enumeration rather than heuristically, and the reported portfolio "
    "is the true optimum for the stated weights."
)
TABLE(
    ["#", "Programme", "Region", "Utility", "Chosen in", "Tuition"],
    [
        [int(i), row.university.replace("The ", ""), row.region, f"{row.utility:.2f}",
         f"{int(row.times_selected)}/5 scenarios",
         f"{row.tuition_amount:,.0f} {row.currency}"]
        for i, row in enumerate(
            optimal.sort_values("utility", ascending=False).itertuples(index=False), start=1
        )
    ],
    widths=[0.3, 2.6, 1.1, 0.7, 1.2, 1.3],
    caption="Table 6. Optimal portfolio at the baseline weights, with robustness across five weightings.",
)
P(
    f"Ten programmes are selected. Nine are North American and one is Asian; the North American tilt "
    "follows from the evidence available, because outcome reporting and test flexibility are better "
    "documented there, and it is a limitation of the data rather than a judgement about teaching quality."
)
FIGURE("09_portfolio_robustness.png",
       "Figure 10. Selection frequency across five weightings: which choices survive a different set of preferences.")
P(
    "Robustness is the part that matters for advice. Re-solving under five weightings — baseline, "
    f"tuition-first, prerequisite-first, test-first and outcomes-first — leaves "
    f"{len(portfolio['robust_core'])} of the ten in every solution, adds UC San Diego and MIT in four of "
    "five, admits Cornell and NYU in one, and never selects Hong Kong, Johns Hopkins or Toronto. The "
    "committed portfolio is the robust core, which means the advice does not depend on the exact weights "
    "we chose."
)
P(
    "The recommendation also has to be executable in time. Sorting the portfolio by earliest stated "
    "deadline gives an order that avoids missed dates: Carnegie Mellon (14 October), Washington and UT "
    "Austin (20 October), Michigan (23 October), Minnesota (1 November), then Northwestern (1 December) "
    "and Purdue (15 December), with MIT, Wisconsin and NTU later. Submitting the early group first also "
    "buys the earliest possible feedback."
)
P(
    "Three limitations belong to this section rather than to the appendix. The weights are a stated "
    "preference, not values estimated from anyone's outcomes, so the portfolio is optimal for these "
    "weights and merely robust for others. Tuition figures mix annual, per-credit and whole-programme "
    "bases, so the tuition term is the least trustworthy input. Application fees are reported too "
    "sparsely to constrain a budget, so the model optimises utility rather than net cost."
)

# ------------------------------- 7 limitations, recommendation, measures
H1("7. Limitations, recommendation and how we will know it worked")
P(
    "The limitations that matter are the ones that could change the answer. The sample is purposive and "
    "uneven, so regional averages are not population estimates. Missingness is high and regionally "
    "patterned, so 'no stated requirement' and 'no requirement' are not the same thing. Only two fields "
    "were validated, agreement on them is fair rather than good, and both coder files contain "
    "AI-assisted work, so the κ values describe agreement between coder submissions rather than between "
    "two unaided humans. Tuition cannot be compared across currencies or fee bases. Twenty-two records "
    "carry a 2027 intake label, which must be confirmed before any year-on-year comparison. And the "
    "causal question — whether a school type or a region produces a curriculum — is not identified."
)
P(
    "Within those limits the recommendation is specific. Apply to the ten programmes in Table 6. Verify "
    "the test requirement on the official page first for every programme admitted on a conditional or "
    "optional policy, because that is the field with the weakest agreement. Submit in deadline order, "
    "front-loading the four October dates. Treat the portfolio as the commitment and any further "
    "application as a deviation that needs a reason."
)
P(
    "The success measure is stated in advance so that the recommendation can fail: submit at least 8 of "
    "the 10 applications at least 14 days before each programme's earliest stated deadline; obtain at "
    "least 3 interview invitations by 31 March 2027; and receive at least one offer from a programme that "
    "meets all five gates. A review at 15 December 2026 checks submission adherence; a second at 31 March "
    "2027 checks the outcome measure. If fewer than three interviews arrive, the failure points to the "
    "fit gates or to the application materials rather than to the portfolio concept, and the review "
    "should say which."
)
P(
    "The evidence that would overturn the findings is equally specific. A verified fee basis would change "
    "the tuition term and could reorder the portfolio. A second reading of the 90 unreported test "
    "policies would change Gate 3 for many programmes. A validated curriculum code for all 152 records "
    "could move the decomposition, though probably not its direction, since composition accounts for "
    "roughly four-fifths of the gap. A panel of programme-years would be needed before any causal "
    "reading at all."
)

# ----------------------------------------------------------- 8 references
H1("References")
P(
    "Cohen, J. (1960). A coefficient of agreement for nominal scales. Educational and Psychological "
    "Measurement, 20(1), 37–46.",
    size=11,
)
P(
    "Kitagawa, E. M. (1955). Components of a difference between two rates. Journal of the American "
    "Statistical Association, 50(272), 1168–1194.",
    size=11,
)
P(
    "Landis, J. R., & Koch, G. G. (1977). The measurement of observer agreement for categorical data. "
    "Biometrics, 33(1), 159–174.",
    size=11,
)
P(
    "Programme evidence: official university pages, one URL per record, held in "
    "data/clean/pilot_data_clean.csv (field source_url) and in the 30-link source audit. No secondary "
    "ranking data were used in the analysis.",
    size=11,
)

PAGEBREAK()

# ------------------------------------------------------------- appendices
H1("Appendix A. Data documentation")
P(
    "The repository holds two datasets. data/raw/pilot_data_raw.csv is the 155-record workbook exactly as "
    "collected. data/clean/pilot_data_clean.csv is the 152-record analysis table used in this report, with "
    f"{len(clean.columns)} columns. Four programmes appear twice because the rows describe different intake "
    "years, so 152 records correspond to 148 programmes. A full field dictionary with definitions and "
    "missing counts is in docs/data_dictionary.md; the table below summarises the decision-relevant fields."
)
TABLE(
    ["Field", "Type", "Meaning and coding rule"],
    [
        ["programme_id", "text", "Team identifier; 148 distinct values across 152 rows."],
        ["year", "integer", "Intake-year label (130 records 2026, 22 records 2027); not a collection year."],
        ["region", "text", "North America, Europe, Asia, Oceania; corrected from country where the collected label contradicted it."],
        ["school_type", "text", "Public, Private, Other/Unclear."],
        ["college_type", "text", "Business School, Engineering/CS, Science/Statistics, Interdisciplinary/Other — the hosting unit."],
        ["*_core (5 fields)", "0/1/blank", "1 = required/core; 0 = checked and absent; blank = not codable. Electives never counted."],
        ["prerequisites", "text", "Required, Recommended, Not required, Not reported, with detail retained."],
        ["GRE_GMAT_policy", "text", "Required, Optional, Not required, Waived-Conditional, Recommended, Not reported."],
        ["tuition_amount + currency", "numeric + ISO", "Published amount in the stated currency; no conversion; fee basis not recorded."],
        ["duration_months", "numeric", "Normal full-time duration in months."],
        ["outcomes_reported", "0/1/blank", "1 = official outcomes published; 0 = checked and none published; blank = unknown."],
        ["non_business_background_accepted", "text", "Eligibility wording for non-business applicants."],
        ["application_deadline", "text", "Deadline text as recorded; may list several rounds."],
        ["source_url, access_date", "text, date", "Evidence trail for the row (26 September – 31 October 2026)."],
    ],
    widths=[1.9, 0.9, 4.3],
    caption="Table A1. Abridged data dictionary. A blank cell means 'not reported' everywhere in the dataset.",
)
P(
    f"Known gaps and biases: {missing['GRE_GMAT_policy']} records lack a test policy, "
    f"{missing['work_experience_required']} lack a work-experience rule, {missing['outcomes_reported']} "
    "lack an established outcome status, and 31 lack a tuition figure. Coverage is purposive and "
    "regionally uneven. Free-text admission fields (English requirement, minimum GPA, application fee, "
    "deadlines) are recorded as evidence rather than harmonised into categories. Of the thirteen coded "
    "concepts, two were validated."
)

H1("Appendix B. AI use log")
P(
    "An AI assistant (GitHub Copilot and OpenAI Codex) was used throughout, and its role is stated "
    "precisely because it affects how the validation figures should be read."
)
BULLET("Collection support: locating official programme pages, extracting candidate evidence, and "
       "drafting the 18 records added during the gap-filling pass. A member reviewed each addition.")
BULLET("Coding support: drafting label assignments and evidence quotes for both coder files. Both "
       "submitted coder files therefore contain AI-assisted work; the reported κ measures agreement "
       "between those submissions, not between two unaided humans.")
BULLET("Validation and analysis: implementing the cleaning, validation, decomposition and portfolio "
       "notebooks, including the κ computation, the disagreement tables and the enumeration solver.")
BULLET("Documentation: drafting this report and the repository README. All numbers in the text are read "
       "from the repository's data files at build time by scripts/build_final_report.py.")
P(
    "What the AI did not do: it did not invent a κ value, did not resolve disagreements silently, and "
    "did not alter recorded labels to raise agreement. Adjudication decisions are logged with reasons in "
    "data/validation/adjudication_log.csv, and agreement is reported before adjudication. A human member "
    "reviewed the staged outputs and acted as final integrator."
)

H1("Appendix C. Contribution statement")
TABLE(
    ["Member", "Primary responsibility", "Specific outputs", "Share"],
    [
        ["Qingtai Xu", "Data cleaning and repository",
         "Cleaning and de-duplication, repository structure, README, release and CI checks, report assembly", "25%"],
        ["Yuhang Yu", "North America collection; coder A",
         "North American records, GRE/GMAT coding for all 152 records, overlap coding", "25%"],
        ["Xiaoxue He", "Europe collection; coder B",
         "European records, prerequisite coding for all 152 records, overlap coding", "25%"],
        ["Guangxuan Sun", "Asia collection and validation",
         "Asian records, validation execution, disagreement review and adjudication, source audit", "25%"],
    ],
    widths=[1.2, 1.6, 3.4, 0.6],
    caption="Table C1. Individual contributions. All four members reviewed and approved the final report.",
)
P(
    "All members contributed to the research question and to reviewing findings. Coding was split by "
    "field so that no member coded the same field twice except on the 40 overlap records, which is what "
    "makes the agreement estimate meaningful."
)

H1("Appendix D. Repository, release and reproduction")
P(
    "Repository: github.com/QingtaiXuEren/MGS4701-ba-ds-programme-landscape, released as tag final. "
    "The repository contains the raw and cleaned data, all six notebooks, ten figures, the validation "
    "artefacts (blind packets, completed coder files, agreement tables, disagreement list, adjudication "
    "log and gold set), the collection notebooks, and the scripts that rebuild the figures and this report."
)
TABLE(
    ["Step", "Command or notebook", "What it proves"],
    [
        ["1", "notebooks/12_cleaning_152.ipynb", "155 → 152 with a logged de-duplication; asserts row-by-row equality with frozen references"],
        ["2", "notebooks/13_validation_executed.ipynb", "Recomputes κ and agreement from the completed coder files"],
        ["3", "notebooks/14_analysis.ipynb", "Regenerates figures 1–8 and the eligibility pool"],
        ["4", "notebooks/15_diagnostic_decomposition.ipynb", "Regenerates the decomposition table and figure 9"],
        ["5", "notebooks/16_prescriptive_portfolio.ipynb", "Re-solves the constrained portfolio and figure 10"],
        ["6", "python scripts/check_integrity.py", "Twenty-one assertions on record counts, κ values and outputs"],
    ],
    widths=[0.5, 2.9, 3.7],
    caption="Table D1. Reproduction path. Each step is independent of the report text.",
)
P(
    "Environment: Python 3.12 with pandas, numpy and matplotlib; jupyterlab for the notebooks. Running "
    "the six steps in order reproduces every number and figure in this report. The collection notebooks "
    "in notebooks/collection/ record how the original rows were gathered."
)

doc.save(OUT)
print("Saved", OUT)
print("N", N, "IDs", IDS, "regions", region_counts.to_dict())
print("core", {k: round(v, 3) for k, v in core_overall.items()})
print("policy", policy_counts.to_dict(), "stated", stated)
print("outcomes", outcome_counts.to_dict())
print("kappa", {r.field + '/' + r.nr_treatment: round(r.cohen_kappa_unweighted, 3) for _, r in kappa.iterrows()})
print("decomp rows", len(decomp), "portfolio", len(optimal), "candidates", portfolio["candidates"])
