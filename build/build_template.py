"""
Builds the master PPTX template for Live Sports CTV Builder.

Aesthetic: clean minimal light theme, RSN-inspired:
  - White paper background, indigo accent (#4F46E5)
  - Inter typography, dark navy headings, slate body
  - Hairline rules instead of heavy borders
  - KPI/comparison tables built from positioned rectangles + textboxes

Structure (8 slides):
  1. Cover                  — client name + flight headline
  2. Executive Summary      — three-package KPI grid + flight summary
  3. Live In-Telecast       — addressable package detail
  4. Custom Nets            — custom networks package detail
  5. Audience               — audience-targeted package detail
  6. Package Comparison     — side-by-side table (rate, imps, total, eCPM)
  7. Methodology            — definitions of CPM, eCPM, support package
  8. Terms & Notes          — delivery + disclaimers

Every placeholder the JS replaces remains intact:
  Global  : [Client Name], XXX DMA, XXX broadcasts, XXX viewers
  Single  : XXX,XXX Impressions
  Pos. 4× : $XX CPM, X/XX/XX – X/XX/XX
  Pos. 3× : XXX,XXX Imps, Package Total Imps: XXX,XXX,
            Package Total Investment: $XX,XXX
  Pos. 3× eCPM: ": $XX"
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import sys

# ── Design tokens (mirror the index.html light theme) ─────────────────────
ACCENT      = RGBColor(0x4F, 0x46, 0xE5)   # indigo-600
ACCENT_LIGHT= RGBColor(0xEE, 0xEC, 0xFF)   # indigo-50 fill
INK         = RGBColor(0x0F, 0x17, 0x2A)   # slate-900 — primary text
SLATE       = RGBColor(0x33, 0x41, 0x55)   # slate-700 — body
SUBTLE      = RGBColor(0x64, 0x74, 0x8B)   # slate-500 — muted
HAIRLINE    = RGBColor(0xE5, 0xE7, 0xEB)   # gray-200
HAIRLINE_2  = RGBColor(0xF1, 0xF5, 0xF9)   # slate-100 (table rules)
PAPER       = RGBColor(0xFF, 0xFF, 0xFF)
BG          = RGBColor(0xF4, 0xF6, 0xF9)   # page bg (matches index)
GREEN       = RGBColor(0x10, 0xB9, 0x81)   # emerald
AMBER       = RGBColor(0xF5, 0x9E, 0x0B)


# ── Low-level helpers ─────────────────────────────────────────────────────
def style_run(run, *, size=12, bold=False, color=INK, font="Inter"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_text(slide, x, y, w, h, text, *, size=12, bold=False, color=INK,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Inter",
             italic=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    style_run(run, size=size, bold=bold, color=color, font=font)
    if italic:
        run.font.italic = True
    return tb


def add_rect(slide, x, y, w, h, *, fill=None, line=None, line_w=0.75):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
                                  Inches(w), Inches(h))
    shp.shadow.inherit = False
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    return shp


def add_hairline(slide, x, y, w, h=0.01, color=HAIRLINE):
    return add_rect(slide, x, y, w, h, fill=color)


# ── Page chrome ──────────────────────────────────────────────────────────
BRAND = "LIVE SPORTS CTV BUILDER"


def page_chrome(slide, eyebrow_text, slide_num, total=8):
    """Top accent stripe + brand wordmark + eyebrow + page number + footer."""
    # Top dark accent stripe (mirrors index.html ::before)
    add_rect(slide, 0, 0, 13.333, 0.05, fill=INK)

    # Indigo brand square
    add_rect(slide, 0.5, 0.36, 0.22, 0.22, fill=ACCENT)

    # Brand wordmark
    add_text(slide, 0.78, 0.32, 6, 0.28,
             BRAND, size=10, bold=True, color=INK, font="Inter")
    # Eyebrow
    add_text(slide, 0.78, 0.55, 6, 0.22,
             eyebrow_text, size=8, color=SUBTLE, font="Inter")

    # Page number (right side, top)
    add_text(slide, 11.5, 0.36, 1.33, 0.22,
             f"{slide_num:02d} / {total:02d}", size=8, bold=True,
             color=SUBTLE, align=PP_ALIGN.RIGHT)

    # Top hairline
    add_hairline(slide, 0.5, 0.92, 12.33)

    # Footer hairline + text
    add_hairline(slide, 0.5, 6.95, 12.33)
    add_text(slide, 0.5, 7.05, 8, 0.22,
             "Synthetic portfolio demo — figures shown are illustrative.",
             size=8, color=SUBTLE)
    add_text(slide, 8.5, 7.05, 4.33, 0.22,
             "Live Sports CTV Builder", size=8, color=SUBTLE,
             align=PP_ALIGN.RIGHT)


def section_title(slide, *, eyebrow, title, subtitle=None, y=1.2):
    """Bigger eyebrow + heading + optional subtitle, with accent rule."""
    # Tiny accent square as a leading mark
    add_rect(slide, 0.5, y - 0.01, 0.10, 0.10, fill=ACCENT)
    add_text(slide, 0.7, y - 0.04, 6, 0.22,
             eyebrow, size=10, bold=True, color=ACCENT, font="Inter")
    add_text(slide, 0.5, y + 0.25, 12.3, 0.7,
             title, size=32, bold=True, color=INK)
    if subtitle:
        add_text(slide, 0.5, y + 0.95, 12.3, 0.4,
                 subtitle, size=14, color=SUBTLE)
        return y + 1.5
    return y + 1.1


# ── Reusable composed components ─────────────────────────────────────────
def kpi_card(slide, x, y, w, label, value, *, accent=False, h=1.0):
    """KPI tile: small label, bigger value, hairline border, optional accent."""
    add_rect(slide, x, y, w, h, fill=PAPER, line=HAIRLINE, line_w=0.75)
    if accent:
        add_rect(slide, x, y, 0.08, h, fill=ACCENT)
    add_text(slide, x + 0.25, y + 0.18, w - 0.4, 0.28,
             label, size=9, bold=True, color=SUBTLE)
    add_text(slide, x + 0.25, y + 0.46, w - 0.4, 0.5,
             value, size=20, bold=True, color=INK)


def kpi_row(slide, *, y, items, accent_first=False):
    """Three-up KPI row spanning the content area."""
    cols = len(items)
    gap = 0.2
    total_w = 13.333 - 1.0
    col_w = (total_w - gap * (cols - 1)) / cols
    x = 0.5
    for i, (label, value) in enumerate(items):
        kpi_card(slide, x, y, col_w, label, value,
                 accent=(accent_first and i == 0))
        x += col_w + gap


def comparison_table(slide, *, y, columns, rows):
    """Light table with header row + body rows, hairline ruled.

    columns: list of column header strings
    rows: list of (row_label, [cell_values...])
    """
    n_cols = 1 + len(columns)
    margin = 0.5
    table_w = 13.333 - 2 * margin
    label_w = 2.6
    cell_w = (table_w - label_w) / len(columns)
    header_h = 0.42
    row_h = 0.5

    # Header row background
    add_rect(slide, margin, y, table_w, header_h, fill=BG)
    # Column headers
    add_text(slide, margin + 0.18, y + 0.10, label_w - 0.2, 0.25,
             "", size=9, bold=True, color=SUBTLE)
    for i, c in enumerate(columns):
        x = margin + label_w + i * cell_w
        add_text(slide, x + 0.15, y + 0.10, cell_w - 0.2, 0.25,
                 c, size=9, bold=True, color=SUBTLE,
                 align=PP_ALIGN.CENTER)
    add_hairline(slide, margin, y + header_h, table_w, color=HAIRLINE)

    # Body rows
    yy = y + header_h
    for ri, (rlabel, cells) in enumerate(rows):
        if ri % 2 == 1:
            add_rect(slide, margin, yy, table_w, row_h, fill=BG)
        add_text(slide, margin + 0.18, yy + 0.14, label_w - 0.2, 0.3,
                 rlabel, size=11, bold=True, color=INK)
        for ci, c in enumerate(cells):
            x = margin + label_w + ci * cell_w
            add_text(slide, x + 0.15, yy + 0.14, cell_w - 0.2, 0.3,
                     c, size=11, color=SLATE, align=PP_ALIGN.CENTER)
        yy += row_h
        add_hairline(slide, margin, yy, table_w, color=HAIRLINE_2)


# ── Slides ────────────────────────────────────────────────────────────────
def slide_cover(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 13.333, 7.5, fill=PAPER)
    page_chrome(s, "Live In-Telecast Package · Cover", 1)

    # Big indigo accent block (left third)
    add_rect(s, 0.5, 1.3, 0.5, 4.5, fill=ACCENT)

    add_text(s, 1.2, 1.4, 11, 0.3,
             "PROPOSAL FOR", size=11, bold=True, color=ACCENT)
    add_text(s, 1.2, 1.75, 11.5, 1.2,
             "[Client Name]", size=52, bold=True, color=INK)
    add_text(s, 1.2, 3.0, 11.5, 0.5,
             "XXX broadcasts in XXX DMA", size=22, color=SLATE)

    # Spec ribbon
    add_hairline(s, 1.2, 3.85, 11)
    add_text(s, 1.2, 4.05, 4, 0.3,
             "FLIGHT WINDOW", size=9, bold=True, color=SUBTLE)
    add_text(s, 1.2, 4.32, 4, 0.45,
             "X/XX/XX – X/XX/XX", size=18, bold=True, color=INK)

    add_text(s, 5.4, 4.05, 4, 0.3,
             "TOTAL IMPRESSIONS", size=9, bold=True, color=SUBTLE)
    add_text(s, 5.4, 4.32, 4, 0.45,
             "XXX,XXX Impressions", size=18, bold=True, color=INK)

    add_text(s, 9.6, 4.05, 4, 0.3,
             "EFFECTIVE LIVE CPM", size=9, bold=True, color=SUBTLE)
    add_text(s, 9.6, 4.32, 4, 0.45,
             "$XX CPM", size=18, bold=True, color=ACCENT)

    add_hairline(s, 1.2, 4.95, 11)
    add_text(s, 1.2, 5.15, 11, 0.3,
             "AUDIENCE", size=9, bold=True, color=SUBTLE)
    add_text(s, 1.2, 5.42, 11, 0.4,
             "XXX viewers", size=16, color=INK)


def slide_summary(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 13.333, 7.5, fill=PAPER)
    page_chrome(s, "Executive Summary", 2)
    section_title(s, eyebrow="OVERVIEW", title="Executive Summary",
                  subtitle="Three-package buy across XXX DMA — XXX broadcasts.")

    # Top KPI row: live spec
    kpi_row(s, y=2.85, items=[
        ("FLIGHT", "X/XX/XX – X/XX/XX"),
        ("LIVE IMPRESSIONS", "XXX,XXX Impressions"),
        ("LIVE CPM",  "$XX CPM"),
    ], accent_first=True)

    # Mid section header
    add_text(s, 0.5, 4.1, 8, 0.3,
             "SUPPORT PACKAGES", size=10, bold=True, color=SUBTLE)
    add_hairline(s, 0.5, 4.38, 12.33)

    # Three package KPI cards
    cols = 3
    gap = 0.2
    total_w = 13.333 - 1.0
    col_w = (total_w - gap * (cols - 1)) / cols
    x = 0.5
    for label in ("ADDRESSABLE", "CUSTOM NETS", "AUDIENCE"):
        # Card with wider footprint
        add_rect(s, x, 4.55, col_w, 1.95, fill=PAPER, line=HAIRLINE, line_w=0.75)
        add_rect(s, x, 4.55, col_w, 0.32, fill=ACCENT_LIGHT)
        add_text(s, x + 0.2, 4.61, col_w - 0.4, 0.22,
                 label, size=9, bold=True, color=ACCENT)
        add_text(s, x + 0.2, 5.00, col_w - 0.4, 0.32,
                 "$XX CPM", size=18, bold=True, color=INK)
        add_text(s, x + 0.2, 5.42, col_w - 0.4, 0.22,
                 "FLIGHT IMPRESSIONS", size=8, bold=True, color=SUBTLE)
        add_text(s, x + 0.2, 5.62, col_w - 0.4, 0.28,
                 "XXX,XXX Imps", size=14, bold=True, color=INK)
        add_text(s, x + 0.2, 5.93, col_w - 0.4, 0.22,
                 "INVESTMENT", size=8, bold=True, color=SUBTLE)
        add_text(s, x + 0.2, 6.13, col_w - 0.4, 0.28,
                 "Package Total Investment: $XX,XXX",
                 size=11, bold=True, color=INK)
        x += col_w + gap


def slide_package(prs, *, title, eyebrow, page, bullets, sidebar_kicker):
    """Descriptive 'what is this package' slide.

    Important: this slide intentionally has NO dynamic number placeholders.
    The app's positional substitution (`$XX CPM`, `XXX,XXX Imps`, etc.) only
    fills the first occurrence per slide with the LIVE/ADDRESSABLE values —
    on a Custom Nets or Audience detail slide that would render the wrong
    package's numbers. Numerical comparison lives on the comparison slide
    (slide 6) where all four placeholders coexist and fill correctly.
    """
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 13.333, 7.5, fill=PAPER)
    page_chrome(s, eyebrow, page)
    section_title(s, eyebrow=eyebrow.upper(), title=title,
                  subtitle="Support package · delivers around XXX broadcasts.")

    # Two-column body: bullet list on the left, accented stat panel on the right
    # Left: bullets
    yy = 2.95
    add_text(s, 0.5, yy, 8, 0.28, "WHAT'S INCLUDED",
             size=9, bold=True, color=SUBTLE)
    add_hairline(s, 0.5, yy + 0.28, 7.8)
    yy += 0.55
    for b in bullets:
        add_rect(s, 0.55, yy + 0.12, 0.06, 0.06, fill=ACCENT)
        add_text(s, 0.85, yy, 7.4, 0.6, b, size=11.5, color=SLATE)
        yy += 0.55

    # Right: indigo-tinted callout panel pointing to the comparison slide
    panel_x, panel_y, panel_w, panel_h = 8.7, 2.95, 4.13, 3.4
    add_rect(s, panel_x, panel_y, panel_w, panel_h,
             fill=ACCENT_LIGHT, line=HAIRLINE)
    add_rect(s, panel_x, panel_y, 0.08, panel_h, fill=ACCENT)
    add_text(s, panel_x + 0.30, panel_y + 0.25, panel_w - 0.5, 0.28,
             "AT A GLANCE", size=9, bold=True, color=ACCENT)
    add_text(s, panel_x + 0.30, panel_y + 0.55, panel_w - 0.5, 0.5,
             title, size=18, bold=True, color=INK)
    add_text(s, panel_x + 0.30, panel_y + 1.1, panel_w - 0.5, 1.6,
             sidebar_kicker, size=11, color=SLATE)
    add_hairline(s, panel_x + 0.30, panel_y + panel_h - 0.85, panel_w - 0.6)
    add_text(s, panel_x + 0.30, panel_y + panel_h - 0.72, panel_w - 0.5, 0.25,
             "RATES & DELIVERY", size=9, bold=True, color=SUBTLE)
    add_text(s, panel_x + 0.30, panel_y + panel_h - 0.45, panel_w - 0.5, 0.32,
             "See package comparison →", size=12, bold=True, color=ACCENT)


def slide_comparison(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 13.333, 7.5, fill=PAPER)
    page_chrome(s, "Package Comparison", 6)
    section_title(s, eyebrow="COMPARISON",
                  title="Package Comparison",
                  subtitle="Side-by-side delivery economics across the three support packages.")

    comparison_table(s, y=2.95,
        columns=["Live", "Addressable", "Custom Nets", "Audience"],
        rows=[
            ("Rate",               ["$XX CPM",                  "$XX CPM",                  "$XX CPM",                  "$XX CPM"]),
            ("Flight Imps",        ["XXX,XXX Impressions",      "XXX,XXX Imps",             "XXX,XXX Imps",             "XXX,XXX Imps"]),
            ("Package Total Imps", ["—",                         "Package Total Imps: XXX,XXX",
                                                                 "Package Total Imps: XXX,XXX",
                                                                 "Package Total Imps: XXX,XXX"]),
            # Live's "effective" CPM is just its rate, so we leave the live
            # cell as a dash; the 3 support cells fill positionally with the
            # eCPM ":$XX" placeholder for [Addressable, Custom Nets, Audience].
            ("Effective CPM",      ["—",                         ": $XX",                    ": $XX",                    ": $XX"]),
            ("Investment",         ["—",                         "Package Total Investment: $XX,XXX",
                                                                 "Package Total Investment: $XX,XXX",
                                                                 "Package Total Investment: $XX,XXX"]),
            ("Window",             ["X/XX/XX – X/XX/XX",         "X/XX/XX – X/XX/XX",
                                                                 "X/XX/XX – X/XX/XX",
                                                                 "X/XX/XX – X/XX/XX"]),
        ]
    )


def slide_methodology(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 13.333, 7.5, fill=PAPER)
    page_chrome(s, "Methodology", 7)
    section_title(s, eyebrow="REFERENCE", title="Methodology",
                  subtitle="Definitions and assumptions backing the figures in this proposal.")

    defs = [
        ("CPM",
         "Cost per thousand impressions. Live CPMs reflect in-game premium "
         "placements during XXX broadcasts; package CPMs reflect blended "
         "delivery across the support package's network bundle."),
        ("eCPM (Effective CPM)",
         "Total package investment ÷ delivered impressions × 1,000. "
         "Used to compare package efficiency net of mix, makegoods, and "
         "audience overlays."),
        ("Live In-Telecast",
         "Inventory delivered during the live game window — premium "
         "placements with the highest attention and recall."),
        ("Support Package",
         "Pre/post-game and shoulder programming designed to extend reach "
         "around the live moment. Three flavors: Addressable (HH-level), "
         "Custom Nets (curated bundle), Audience (index-targeted)."),
        ("DMA",
         "Designated Market Area — Nielsen-defined geographic boundary used "
         "for inventory caps and targeting."),
    ]
    yy = 2.85
    for term, desc in defs:
        add_rect(s, 0.55, yy + 0.10, 0.06, 0.06, fill=ACCENT)
        add_text(s, 0.85, yy, 2.6, 0.3, term, size=12, bold=True, color=INK)
        add_text(s, 3.5, yy, 9.3, 0.6, desc, size=11, color=SLATE)
        yy += 0.65


def slide_terms(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 13.333, 7.5, fill=PAPER)
    page_chrome(s, "Terms & Notes", 8)
    section_title(s, eyebrow="DELIVERY", title="Terms & Notes",
                  subtitle="Conditions for the buy described in this proposal.")
    bullets = [
        "Live in-telecast inventory delivered against premium sports broadcasts on connected TV.",
        "Impressions guaranteed against measured CTV households in the selected DMAs.",
        "Buyer to confirm creative specs (15s/30s) and trafficking instructions 7 business days prior to flight.",
        "Live CPM reflects in-game premium placements; package CPMs reflect blended delivery.",
        "Reporting cadence: impressions, reach, frequency, eCPM at flight midpoint and completion.",
        "Makegoods at like-quality inventory; cancellation per IAB standard terms unless otherwise agreed.",
        "All figures shown are illustrative — this is a sanitized portfolio demonstration.",
    ]
    yy = 2.95
    for b in bullets:
        add_rect(s, 0.55, yy + 0.10, 0.06, 0.06, fill=ACCENT)
        add_text(s, 0.85, yy, 11.8, 0.4, b, size=12, color=SLATE)
        yy += 0.5


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide_cover(prs)                                                    # 1
    slide_summary(prs)                                                  # 2
    slide_package(prs,
        title="Addressable",
        eyebrow="Package Detail · Addressable",
        page=3,
        sidebar_kicker=("Household-level addressable inventory on "
                        "connected TV. First-party and third-party audience "
                        "overlays available."),
        bullets=[
            "HH-level addressable delivery on premium CTV inventory.",
            "Audience overlays (1P + 3P) available at no incremental cost.",
            "Frequency capping and creative rotation managed at the household.",
            "Reporting: impressions, unique HHs, reach, frequency, eCPM.",
        ],
    )                                                                   # 3
    slide_package(prs,
        title="Custom Networks",
        eyebrow="Package Detail · Custom Nets",
        page=4,
        sidebar_kicker=("Curated bundle of premium sports-adjacent networks "
                        "delivering cross-network reach against the live "
                        "broadcast moment."),
        bullets=[
            "Curated network bundle: live sports + sports-adjacent programming.",
            "Cross-network frequency management to control duplication.",
            "Brand-safe context aligned to the package sport.",
            "Reporting: impressions, network mix, reach, frequency.",
        ],
    )                                                                   # 4
    slide_package(prs,
        title="Audience Targeting",
        eyebrow="Package Detail · Audience",
        page=5,
        sidebar_kicker=("Indexed audience targeting against demo, behavior, "
                        "and category-propensity segments — delivered against "
                        "measured CTV impressions."),
        bullets=[
            "Index-targeted segments: demo, behavior, category propensity.",
            "Optional retargeting and lookalike layering.",
            "Inventory mix optimized to deliver against the audience KPI.",
            "Reporting: impressions, on-target %, reach, frequency, eCPM.",
        ],
    )                                                                   # 5
    slide_comparison(prs)                                               # 6
    slide_methodology(prs)                                              # 7
    slide_terms(prs)                                                    # 8

    out = sys.argv[1] if len(sys.argv) > 1 else "master.pptx"
    prs.save(out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    build()
