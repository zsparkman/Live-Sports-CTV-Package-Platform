"""
Builds the clean-minimal-light master PPTX template for Live Sports CTV Builder.

The master is the *content layer* — it holds every placeholder string the JS
substitutes at generation time. Per-sport templates (if present) provide a
visual wrapper; without them the app falls back to outputting this master alone.

Placeholders (must match exactly the find strings in the app's getReplacementPlan):
  Global  — replaced everywhere they appear:
    [Client Name], XXX DMA, XXX broadcasts, XXX viewers
  Single  — first match only:
    XXX,XXX Impressions
  Positional (4x):
    $XX CPM        # Live, Addressable, Custom Nets, Audience
    X/XX/XX – X/XX/XX
  Positional (3x):
    XXX,XXX Imps
    Package Total Imps: XXX,XXX
    Package Total Investment: $XX,XXX
  eCPM positional (3x): ": $XX"
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import sys

ACCENT = RGBColor(0x2C, 0x6E, 0xF5)      # cobalt blue
INK = RGBColor(0x10, 0x14, 0x1F)         # near-black
SUBTLE = RGBColor(0x6B, 0x72, 0x80)      # cool gray
HAIRLINE = RGBColor(0xE5, 0xE7, 0xEB)    # very light gray
PAPER = RGBColor(0xFF, 0xFF, 0xFF)


def style_run(run, *, size=12, bold=False, color=INK, font="Inter"):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_text(slide, x, y, w, h, text, *, size=12, bold=False, color=INK,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, font="Inter"):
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
    return tb


def add_rect(slide, x, y, w, h, *, fill=None, line=None, line_w=0.75):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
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


def add_hairline(slide, x, y, w, h=0.01):
    return add_rect(slide, x, y, w, h, fill=HAIRLINE)


def header(slide, eyebrow_text):
    # Brand mark (small accent square + wordmark)
    add_rect(slide, 0.5, 0.4, 0.18, 0.18, fill=ACCENT)
    add_text(slide, 0.74, 0.36, 4.5, 0.3,
             "LIVE SPORTS CTV BUILDER", size=10, bold=True, color=INK,
             font="Inter")
    add_text(slide, 0.74, 0.55, 4.5, 0.22,
             eyebrow_text, size=8, color=SUBTLE)
    # Top hairline
    add_hairline(slide, 0.5, 0.95, 12.33)


def footer(slide):
    add_hairline(slide, 0.5, 6.95, 12.33)
    add_text(slide, 0.5, 7.05, 8, 0.25,
             "Synthetic portfolio demo — figures shown are illustrative.",
             size=8, color=SUBTLE)
    add_text(slide, 8.5, 7.05, 4.33, 0.25,
             "Live Sports CTV Builder", size=8, color=SUBTLE,
             align=PP_ALIGN.RIGHT)


def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # ── Slide 1: Cover / Title ──
    s1 = prs.slides.add_slide(blank)
    # Background paper (light)
    add_rect(s1, 0, 0, 13.333, 7.5, fill=PAPER)
    header(s1, "Live In-Telecast Package")

    # Big eyebrow accent stripe
    add_rect(s1, 0.5, 1.4, 0.6, 0.06, fill=ACCENT)
    add_text(s1, 0.5, 1.55, 12, 0.4,
             "PROPOSAL FOR", size=10, bold=True, color=SUBTLE)
    add_text(s1, 0.5, 1.85, 12, 0.9,
             "[Client Name]", size=44, bold=True, color=INK)
    add_text(s1, 0.5, 2.85, 12, 0.5,
             "XXX broadcasts in XXX DMA", size=20, color=SUBTLE)

    # Spec block (left)
    add_text(s1, 0.5, 4.0, 6, 0.3,
             "FLIGHT", size=9, bold=True, color=SUBTLE)
    add_text(s1, 0.5, 4.28, 6, 0.45,
             "X/XX/XX – X/XX/XX", size=18, bold=True, color=INK)

    add_text(s1, 0.5, 4.95, 6, 0.3,
             "TOTAL IMPRESSIONS", size=9, bold=True, color=SUBTLE)
    add_text(s1, 0.5, 5.23, 6, 0.45,
             "XXX,XXX Impressions", size=18, bold=True, color=INK)

    # Spec block (right)
    add_text(s1, 7, 4.0, 6, 0.3,
             "EFFECTIVE CPM (LIVE)", size=9, bold=True, color=SUBTLE)
    add_text(s1, 7, 4.28, 6, 0.45,
             "$XX CPM", size=18, bold=True, color=ACCENT)

    add_text(s1, 7, 4.95, 6, 0.3,
             "AUDIENCE", size=9, bold=True, color=SUBTLE)
    add_text(s1, 7, 5.23, 6, 0.45,
             "XXX viewers", size=18, bold=True, color=INK)

    footer(s1)

    # ── Slide 2: Addressable Package ──
    s2 = prs.slides.add_slide(blank)
    add_rect(s2, 0, 0, 13.333, 7.5, fill=PAPER)
    header(s2, "Package Detail — Addressable")
    add_text(s2, 0.5, 1.3, 12, 0.6,
             "Addressable", size=32, bold=True, color=INK)
    add_text(s2, 0.5, 1.95, 12, 0.4,
             "Targeted households on connected TV — X/XX/XX – X/XX/XX",
             size=14, color=SUBTLE)
    # KPI row
    _kpi_row(s2, y=2.9, items=[
        ("RATE",  "$XX CPM"),
        ("FLIGHT IMPRESSIONS", "XXX,XXX Imps"),
        ("PACKAGE TOTAL", "Package Total Imps: XXX,XXX"),
    ])
    _kpi_row(s2, y=4.4, items=[
        ("EFFECTIVE", ": $XX"),
        ("INVESTMENT", "Package Total Investment: $XX,XXX"),
        ("DELIVERY", "Connected TV — OTT/CTV"),
    ])
    footer(s2)

    # ── Slide 3: Custom Nets Package ──
    s3 = prs.slides.add_slide(blank)
    add_rect(s3, 0, 0, 13.333, 7.5, fill=PAPER)
    header(s3, "Package Detail — Custom Nets")
    add_text(s3, 0.5, 1.3, 12, 0.6,
             "Custom Nets", size=32, bold=True, color=INK)
    add_text(s3, 0.5, 1.95, 12, 0.4,
             "Curated network bundle — X/XX/XX – X/XX/XX",
             size=14, color=SUBTLE)
    _kpi_row(s3, y=2.9, items=[
        ("RATE",  "$XX CPM"),
        ("FLIGHT IMPRESSIONS", "XXX,XXX Imps"),
        ("PACKAGE TOTAL", "Package Total Imps: XXX,XXX"),
    ])
    _kpi_row(s3, y=4.4, items=[
        ("EFFECTIVE", ": $XX"),
        ("INVESTMENT", "Package Total Investment: $XX,XXX"),
        ("DELIVERY", "Connected TV — OTT/CTV"),
    ])
    footer(s3)

    # ── Slide 4: Audience Package ──
    s4 = prs.slides.add_slide(blank)
    add_rect(s4, 0, 0, 13.333, 7.5, fill=PAPER)
    header(s4, "Package Detail — Audience")
    add_text(s4, 0.5, 1.3, 12, 0.6,
             "Audience", size=32, bold=True, color=INK)
    add_text(s4, 0.5, 1.95, 12, 0.4,
             "Indexed audience targeting — X/XX/XX – X/XX/XX",
             size=14, color=SUBTLE)
    _kpi_row(s4, y=2.9, items=[
        ("RATE",  "$XX CPM"),
        ("FLIGHT IMPRESSIONS", "XXX,XXX Imps"),
        ("PACKAGE TOTAL", "Package Total Imps: XXX,XXX"),
    ])
    _kpi_row(s4, y=4.4, items=[
        ("EFFECTIVE", ": $XX"),
        ("INVESTMENT", "Package Total Investment: $XX,XXX"),
        ("DELIVERY", "Connected TV — OTT/CTV"),
    ])
    footer(s4)

    # ── Slide 5: Terms / Notes ──
    s5 = prs.slides.add_slide(blank)
    add_rect(s5, 0, 0, 13.333, 7.5, fill=PAPER)
    header(s5, "Notes")
    add_text(s5, 0.5, 1.3, 12, 0.6,
             "Terms & Delivery", size=32, bold=True, color=INK)
    bullets = [
        "Live in-telecast inventory delivered against premium sports broadcasts on connected TV.",
        "Impressions guaranteed against measured CTV households in the selected DMAs.",
        "Buyer to confirm creative specs (15s/30s) and trafficking instructions 7 business days prior to flight.",
        "Live CPM reflects in-game premium placements; package CPMs reflect blended delivery.",
        "All figures shown are illustrative — this is a sanitized portfolio demonstration.",
    ]
    y = 2.0
    for b in bullets:
        add_rect(s5, 0.55, y + 0.1, 0.06, 0.06, fill=ACCENT)
        add_text(s5, 0.85, y, 11.8, 0.4, b, size=12, color=INK)
        y += 0.5
    footer(s5)

    out = sys.argv[1] if len(sys.argv) > 1 else "master.pptx"
    prs.save(out)
    print(f"Wrote {out}")


def _kpi_row(slide, *, y, items):
    """Three-up KPI block — eyebrow label + bold value, separated by hairlines."""
    cols = 3
    gap = 0.3
    total_w = 13.333 - 1.0  # 0.5 margin each side
    col_w = (total_w - gap * (cols - 1)) / cols
    x = 0.5
    for i, (label, value) in enumerate(items):
        add_text(slide, x, y, col_w, 0.3, label, size=9, bold=True, color=SUBTLE)
        add_text(slide, x, y + 0.32, col_w, 0.5, value, size=18, bold=True, color=INK)
        if i < cols - 1:
            add_hairline(slide, x + col_w + gap / 2 - 0.005, y + 0.05, 0.01, h=0.7)
        x += col_w + gap


if __name__ == "__main__":
    build()
