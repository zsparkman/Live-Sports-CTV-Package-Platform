"""
Rewrites the source index.html into the sanitized portfolio version:
  - Replaces the DATA blob (line 1362) with synthetic data.json
  - Replaces EMBEDDED_MASTER_TEMPLATE with the newly built master.pptx
  - Replaces EMBEDDED_TEMPLATES with empty {} (master fallback handles all sports)
  - Strips the Spectrum Reach logo data URI; injects new SVG wordmark
  - Sport names: NFL/MLB/NBA/etc → generic categories
  - Brand strings: HPO Stream Package Builder → Live Sports CTV Builder
  - "HPO" UI labels → "Package"
  - Updates revision-notes references and code comments

Inputs:
  $1  source index.html
  $2  data.json (from build_data.py)
  $3  master.pptx (from build_template.py)
  $4  output index.html
"""
import base64
import json
import re
import sys


def b64(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


# Sport-name mapping for the references that linger in non-DATA places
# (release notes text, default placeholder values, asset filenames).
SPORT_RENAMES = [
    ("College Football Playoffs - 2026-2027", "Collegiate Football Postseason - 2026-2027"),
    ("College Football - 2026-2027",           "Collegiate Football - 2026-2027"),
    ("Men's March Madness - 2026",             "Men's College Hoops Tournament - 2026"),
    ("Women's March Madness - 2026",           "Women's College Hoops Tournament - 2026"),
    ("MLB Playoffs - 2026",                    "Pro Baseball Postseason - 2026"),
    ("MLB Regular Season - 2026",              "Pro Baseball Regular Season - 2026"),
    ("NBA Playoffs - 2026",                    "Pro Basketball Postseason - 2026"),
    ("NBA Regular Season - 2025-2026",         "Pro Basketball Regular Season - 2025-2026"),
    ("NHL Playoffs - 2026",                    "Pro Hockey Postseason - 2026"),
    ("NFL - 2026-2027",                        "Pro Football - 2026-2027"),
    ("World Cup - 2026",                       "International Soccer - 2026"),
    ("Custom HPO",                             "Custom Package"),
    # Generic short forms used in copy
    ("College Football Playoffs", "Collegiate Football Postseason"),
    ("College Football",          "Collegiate Football"),
    ("Men's March Madness",       "Men's College Hoops Tournament"),
    ("Women's March Madness",     "Women's College Hoops Tournament"),
    ("March Madness",             "College Hoops Tournament"),
    ("MLB Playoffs",              "Pro Baseball Postseason"),
    ("MLB",                       "Pro Baseball"),
    ("NBA Playoffs",              "Pro Basketball Postseason"),
    ("NBA",                       "Pro Basketball"),
    ("NHL Playoffs",              "Pro Hockey Postseason"),
    ("NFL",                       "Pro Football"),
    ("World Cup",                 "International Soccer"),
]

# Brand / product strings.
BRAND_RENAMES = [
    ("HPO Stream Package Builder v9.4.0",        "Live Sports CTV Builder v1.0.0"),
    ("HPO Stream Package Builder",                "Live Sports CTV Builder"),
    ("HPO Live In-Telecast Package",              "Live In-Telecast Package"),
    ("Spectrum Reach Logo White +Alpha.png",      "wordmark-onDark.svg"),
    ("Spectrum_Reach_Logo_R_White_RGB_transparent.png", "wordmark-onDark.svg"),
    ("Spectrum_Reach_Logo_R_White_RGB.png",       "wordmark-onDark.svg"),
    ("Spectrum_Reach_Logo_R_Rev_RGB.png",         "wordmark-onDark.svg"),
    ("Spectrum Reach Logo",                       "Live Sports CTV Builder"),
    ("Spectrum Reach Design System",              "Live Sports CTV Design System"),
    ("Spectrum Reach",                            "Live Sports CTV Builder"),
    ("SPECTRUM REACH",                            "LIVE SPORTS CTV BUILDER"),
    ("Spectrum",                                  "Live Sports CTV Builder"),
    # User-facing 'HPO' labels → 'Package' / 'Sport'
    ("Select HPO...",                             "Select Package..."),
    ("Enter custom HPO name",                     "Enter custom package name"),
    ("HPO + Season",                              "Package"),
    ("HPO Package Builder Format",                "Live Sports CTV Format"),
    ("HPO Package Builder",                       "Live Sports CTV Builder"),
    ("hpo2026",                                   "demo2026"),
    # XLSX filenames (cosmetic — referenced for UNC-share fallback that we don't ship)
    ("HPOs.xlsx",                                 "Packages.xlsx"),
]

# CSS class & code-comment HPO references — keeping selectors stable inside CSS
# would require coordinated JS rename. Cleaner to leave .hpo-combo selectors
# intact and only retitle the user-facing copy. We touch only comments here.
COMMENT_RENAMES = [
    ("/* ── HPO Combo Box (select + text input overlay) ── */",
     "/* ── Package Combo Box (select + text input overlay) ── */"),
    ("/* Mobile order: Client Name → Rate Class → HPO → Budget → Geo Targeting */",
     "/* Mobile order: Client Name → Rate Class → Package → Budget → Geo Targeting */"),
    ("/* HPO + Season */", "/* Package */"),
    ("// ══════════ EMBEDDED TEMPLATES (per-HPO overrides, base64-encoded .pptx) ══════════",
     "// ══════════ EMBEDDED TEMPLATES (per-package overrides — empty in demo; master handles all) ══════════"),
    ("// Right-align the DMA title shape (off x=\"5781588\" y=\"2572446\") so long DMA names\n"
     "    // anchor to the right edge of the slide instead of overlapping the static\n"
     "    // \"HPO Live In-Telecast Package:\" title to its left.",
     "// Right-align the DMA title shape so long DMA names anchor to the right edge.\n"
     "    // (Carried over from the original layout fix; kept a no-op when the shape isn't present.)"),
    # Admin panel column header
    ('<thead><tr><th>HPO</th><th>Template</th><th>Status</th></tr></thead>',
     '<thead><tr><th>Package</th><th>Template</th><th>Status</th></tr></thead>'),
    # Admin panel data labels
    ("{ key: 'hpos', label: 'HPOs', count: DATA.hpos.length, unit: 'sports' },",
     "{ key: 'hpos', label: 'Packages', count: DATA.hpos.length, unit: 'sports' },"),
    ("{ key: 'live_cpm', label: 'Live CPMs', count: Object.keys(DATA.live_cpm).length, unit: 'HPOs' },",
     "{ key: 'live_cpm', label: 'Live CPMs', count: Object.keys(DATA.live_cpm).length, unit: 'rate classes' },"),
    # Default download filename if location is unavailable
    ("'HPO_Stream_Package_Builder_v9.3.0.html'", "'Live_Sports_CTV_Builder.html'"),
]


def collapse_release_notes(content: str) -> str:
    """Replace all original release-notes entries with one clean v1.0.0 entry.

    The original notes reference internal versions, deprecated features, and
    iterative bug fixes that aren't relevant to a portfolio demo viewer.
    """
    new_block = '''      <div class="release-entry">
        <span class="release-version">v1.0.0</span><span class="release-date">2026-05-07</span>
        <ul class="release-changes">
          <li>Initial portfolio release — all data and templates are synthetic.</li>
          <li>Single-file web app: pick a sport package, market, and budget; export a populated PowerPoint deck.</li>
          <li>Embedded master PPTX template with placeholder substitution via JSZip.</li>
          <li>Three support package types: Addressable, Custom Nets, Audience — with per-package eCPM calculation.</li>
          <li>Live impression cap validation per DMA × package, derived from a synthetic rate matrix.</li>
        </ul>
      </div>
'''
    pattern = re.compile(
        r'(<h4>Release Notes</h4>\s*).*?(\s*</div>\s*</div>\s*<div class="header-right">)',
        re.DOTALL,
    )
    new = pattern.sub(rf'\1\n{new_block}    \2', content, count=1)
    if new == content:
        # Soft-fail: don't crash the build if upstream layout shifted
        print("  warn: release-notes block not collapsed (pattern didn't match)")
    return new


def replace_data_blob(content: str, data: dict) -> str:
    """Replace the `let DATA = {...}` line on line 1362."""
    new_blob = json.dumps(data, separators=(",", ":"))
    pattern = re.compile(r'let DATA = \{.*?\};\s*$', re.MULTILINE | re.DOTALL)
    # Scoped: only replace the *first* DATA assignment (the one at line 1362).
    # The line is huge — find a more targeted pattern.
    pattern = re.compile(r'let DATA = \{"hpos":\[.+?\}\}\};', re.DOTALL)
    new = pattern.sub(f'let DATA = {new_blob};', content, count=1)
    if new == content:
        raise RuntimeError("DATA blob not replaced — pattern didn't match")
    return new


def replace_master_template(content: str, master_b64: str) -> str:
    """Replace EMBEDDED_MASTER_TEMPLATE = '...';"""
    pattern = re.compile(r"const EMBEDDED_MASTER_TEMPLATE = '[^']*';")
    new = pattern.sub(f"const EMBEDDED_MASTER_TEMPLATE = '{master_b64}';", content, count=1)
    if new == content:
        raise RuntimeError("EMBEDDED_MASTER_TEMPLATE not replaced")
    return new


def replace_embedded_templates(content: str) -> str:
    """Replace the EMBEDDED_TEMPLATES = { ... } object with an empty {}."""
    # The object spans multiple lines starting at `const EMBEDDED_TEMPLATES = {`
    # and ending at `};`.
    start_marker = "const EMBEDDED_TEMPLATES = {"
    start = content.find(start_marker)
    if start < 0:
        raise RuntimeError("EMBEDDED_TEMPLATES start not found")
    # Find the matching closing `};` — track brace depth.
    i = start + len(start_marker)
    depth = 1
    in_str = False
    str_ch = ""
    escape = False
    while i < len(content) and depth > 0:
        c = content[i]
        if in_str:
            if escape:
                escape = False
            elif c == "\\":
                escape = True
            elif c == str_ch:
                in_str = False
        else:
            if c in ('"', "'"):
                in_str = True
                str_ch = c
            elif c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
        i += 1
    # i now points just past the closing `}`
    # Expect `;` next.
    if content[i] != ";":
        raise RuntimeError(f"Expected ';' after EMBEDDED_TEMPLATES, got {content[i]!r}")
    end = i + 1
    return content[:start] + "const EMBEDDED_TEMPLATES = {};" + content[end:]


def replace_header_logo(content: str) -> str:
    """Strip the inline base64 PNG logo and inject the SVG wordmark.

    Original markup:
      <img src="data:image/png;base64,...." alt="Spectrum Reach" class="header-logo">

    New (still an <img> so we don't disturb CSS):
      <img src="data:image/svg+xml;base64,..." alt="Live Sports CTV Builder" class="header-logo">
    """
    with open(sys.argv[5], "r") as f:
        svg = f.read()
    svg_b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    pattern = re.compile(
        r'<img\s+src="data:image/png;base64,[^"]+"\s+alt="Spectrum Reach"\s+class="header-logo">'
    )
    new = pattern.sub(
        f'<img src="data:image/svg+xml;base64,{svg_b64}" alt="Live Sports CTV Builder" class="header-logo">',
        content,
    )
    if new == content:
        raise RuntimeError("Header logo not replaced")
    return new


def apply_simple_replacements(content: str, pairs: list[tuple[str, str]]) -> str:
    for old, new in pairs:
        content = content.replace(old, new)
    return content


def main():
    src_html, data_path, master_path, out_html, _logo_path = sys.argv[1:6]

    with open(src_html, "r") as f:
        content = f.read()

    with open(data_path, "r") as f:
        data = json.load(f)

    master_b64 = b64(master_path)

    # Order matters: do all string-substitutions BEFORE inserting fresh base64
    # blobs, otherwise short sport tokens (NFL, MLB, NBA) will accidentally match
    # inside the base64 of the new master template and corrupt the zip.

    # Order matters: do all string-substitutions BEFORE inserting fresh base64
    # blobs, otherwise short sport tokens (NFL, MLB, NBA) will accidentally match
    # inside the base64 of the new master template and corrupt the zip.

    print("[1/6] Replacing DATA blob (with already-sanitized data)...")
    content = replace_data_blob(content, data)

    print("[2/6] Emptying EMBEDDED_TEMPLATES (drops old branded templates)...")
    content = replace_embedded_templates(content)

    print("[3/6] Replacing header logo (still references 'Spectrum Reach' here)...")
    content = replace_header_logo(content)

    print("[4/6] Applying brand and sport renames + collapsing release notes...")
    # The OLD EMBEDDED_MASTER_TEMPLATE base64 is still here at this point — its
    # internal bytes may match some sport tokens, but we're about to overwrite
    # it wholesale, so any corruption inside it is irrelevant.
    content = apply_simple_replacements(content, SPORT_RENAMES)
    content = apply_simple_replacements(content, BRAND_RENAMES)
    content = apply_simple_replacements(content, COMMENT_RENAMES)
    content = collapse_release_notes(content)

    print("[5/6] Replacing EMBEDDED_MASTER_TEMPLATE with fresh base64...")
    # This is last so the inserted base64 string is never run through the
    # rename pass and stays byte-perfect.
    content = replace_master_template(content, master_b64)

    print("[6/6] Writing output...")
    with open(out_html, "w") as f:
        f.write(content)

    # Sanity report
    spec_count = content.lower().count("spectrum")
    hpo_count_user = sum(content.count(s) for s in (
        ">HPO<", "Select HPO", "Enter custom HPO", "HPO Stream Package",
    ))
    print(f"\nResidual 'spectrum' (case-insensitive): {spec_count}")
    print(f"User-facing 'HPO' label remnants: {hpo_count_user}")
    print(f"Output size: {len(content):,} chars")


if __name__ == "__main__":
    main()
