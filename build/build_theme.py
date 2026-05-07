"""
Light-theme conversion + header redesign.

Run AFTER build_html.py. This script:
  1. Injects a light-theme CSS override block before </style> that
     redefines the :root color tokens, neutralizes the neon-glow shadows,
     and adds RSN-style hairlines + indigo accents.
  2. Rewrites the .header markup: drops the <h1> text and places a
     large SVG wordmark in its position (matching the red-box size
     from the user's reference).

Inputs:
  $1  index.html (already sport-renamed and template-embedded)
  $2  Assets/Logos/wordmark.svg (light-theme variant)
"""
import base64
import re
import sys


LIGHT_THEME_CSS = """
/* ════════════════════════════════════════════════════════════════════════════
   LIGHT THEME OVERRIDE — RSN-style refinement
   Redefines :root tokens; the rest of the cascade flips automatically.
   ═══════════════════════════════════════════════════════════════════════════ */
:root {
  --bg-deep:    #0F172A;             /* top accent stripe */
  --bg:         #F4F6F9;             /* page background */
  --bg-panel:   #FFFFFF;             /* card surface */
  --bg-raised:  #FAFBFD;             /* slightly elevated */
  --bg-input:   #FFFFFF;             /* form inputs */
  --glow:       #4F46E5;             /* indigo accent (replaces teal glow) */
  --glow-bright:#6366F1;
  --glow-soft:  rgba(79,70,229,0.06);
  --glow-med:   rgba(79,70,229,0.16);
  --glow-line:  #E5E7EB;             /* hairlines */
  --accent:     #4F46E5;
  --accent-hi:  #6366F1;
  --blue:       #4F46E5;
  --blue-bright:#6366F1;
  --white:      #0F172A;             /* primary heading text on light */
  --text:       #334155;             /* body */
  --text-dim:   #64748B;             /* secondary */
  --text-muted: #94A3B8;             /* muted/captions */
  --green:      #10B981;
  --green-bg:   rgba(16,185,129,0.10);
  --red:        #EF4444;
  --red-bg:     rgba(239,68,68,0.10);
  --yellow:     #F59E0B;
  --yellow-bg:  rgba(245,158,11,0.10);
  --cyan:       #0EA5E9;
  --radius:     12px;
  --radius-sm:  8px;
  --glow-shadow: 0 1px 3px rgba(15,23,42,0.06), 0 1px 2px rgba(15,23,42,0.04);
}

html, body {
  background: #F4F6F9 !important;
  color-scheme: light;
  color: var(--text);
}
body {
  background: #F4F6F9 !important;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* RSN-style top accent stripe */
body::before {
  content: '';
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 3px;
  background: var(--bg-deep);
  z-index: 1000;
}

.app { padding-top: 28px; }

/* ── Header — drop h1, scale logo to fill ── */
.header {
  border-bottom: 1px solid var(--glow-line) !important;
  padding-bottom: 22px;
  margin-bottom: 32px;
  align-items: center !important;
}
.header-left h1 { display: none !important; }
.header-left {
  display: flex;
  align-items: center;
  flex: 1;
}
.header-logo-large {
  height: 52px;
  width: auto;
  display: block;
}
.header-right {
  align-items: center;
}
.header-right .header-logo {
  display: none !important;  /* the small wordmark is redundant now */
}
.btn.btn-ghost {
  color: var(--text-dim);
  background: transparent;
  border: 1px solid var(--glow-line);
  border-radius: var(--radius-sm);
  padding: 7px 14px;
  font-weight: 500;
}
.btn.btn-ghost:hover {
  color: var(--white);
  border-color: var(--accent);
  background: var(--glow-soft);
}

/* ── Cards / sections ── */
.section {
  background: var(--bg-panel) !important;
  border: 1px solid var(--glow-line) !important;
  border-radius: var(--radius) !important;
  box-shadow: 0 1px 2px rgba(15,23,42,0.03) !important;
  animation: none !important;
}
.section-header {
  border-bottom: 1px solid var(--glow-line) !important;
}
.section-header h2,
.section-header h3 {
  color: var(--white) !important;
  font-weight: 700;
  letter-spacing: -0.2px;
}
.step-num {
  background: var(--glow-soft) !important;
  color: var(--accent) !important;
  border: 1.5px solid var(--accent) !important;
}

/* ── Form fields ── */
label, .field-label {
  color: var(--text-dim) !important;
  font-weight: 600;
  letter-spacing: 0.5px;
}
input[type="text"],
input[type="number"],
select,
textarea,
.field input,
.field select,
.field textarea {
  background: var(--bg-input) !important;
  border: 1px solid var(--glow-line) !important;
  color: var(--white) !important;
  border-radius: var(--radius-sm) !important;
  padding: 10px 12px !important;
  transition: border-color 0.15s, box-shadow 0.15s;
}
input:focus, select:focus, textarea:focus {
  outline: none !important;
  border-color: var(--accent) !important;
  box-shadow: 0 0 0 3px var(--glow-soft) !important;
}
input::placeholder, textarea::placeholder { color: var(--text-muted) !important; }

/* ── Buttons ── */
.btn-primary, .btn-confirm {
  background: var(--accent) !important;
  color: #FFFFFF !important;
  border: none !important;
  border-radius: var(--radius-sm) !important;
  font-weight: 600 !important;
  padding: 10px 20px !important;
  box-shadow: 0 1px 2px rgba(79,70,229,0.20) !important;
  transition: background 0.15s, transform 0.05s;
}
.btn-primary:hover, .btn-confirm:hover {
  background: var(--accent-hi) !important;
}
.btn-primary:active, .btn-confirm:active { transform: translateY(1px); }

/* ── Toggle / pill controls (rate class, geo, etc.) ── */
.rate-toggle, .geo-toggle, .toggle-btn {
  background: var(--bg-panel) !important;
  color: var(--text-dim) !important;
  border: 1px solid var(--glow-line) !important;
  border-radius: var(--radius-sm) !important;
  font-weight: 500 !important;
  transition: all 0.15s;
}
.rate-toggle.active, .geo-toggle.active, .toggle-btn.active {
  background: var(--accent) !important;
  color: #FFFFFF !important;
  border-color: var(--accent) !important;
}

/* ── Tables ── */
table, .config-table {
  background: var(--bg-panel) !important;
  border-radius: var(--radius-sm);
  overflow: hidden;
}
th {
  background: var(--bg-raised) !important;
  color: var(--text-dim) !important;
  font-weight: 600 !important;
  letter-spacing: 0.3px;
  border-bottom: 1px solid var(--glow-line) !important;
}
td {
  border-bottom: 1px solid #F1F5F9 !important;
  color: var(--text) !important;
}

/* ── Badges ── */
.badge {
  background: var(--bg-raised) !important;
  color: var(--text-dim) !important;
  border: 1px solid var(--glow-line) !important;
  font-weight: 600 !important;
  letter-spacing: 0.5px;
  /* Generic badge sizing — the original CSS only sized .section-header .badge,
     so badges used in body content (e.g. the Loaded indicator) ballooned to
     inherited font-size with no padding. Lock all badges to a pill shape. */
  font-size: 11px !important;
  padding: 3px 10px !important;
  border-radius: 999px !important;
  text-transform: uppercase;
  display: inline-flex !important;
  align-items: center;
  line-height: 1.4;
}
.badge-ok {
  background: var(--green-bg) !important;
  color: var(--green) !important;
  border-color: rgba(16,185,129,0.30) !important;
}
.badge-warn {
  background: var(--yellow-bg) !important;
  color: #B45309 !important;
  border-color: rgba(245,158,11,0.30) !important;
}
.badge-err {
  background: var(--red-bg) !important;
  color: var(--red) !important;
  border-color: rgba(239,68,68,0.30) !important;
}

/* ── Tags (DMA chips) ── */
.tag, .dma-tag {
  background: var(--glow-soft) !important;
  color: var(--accent) !important;
  border: 1px solid rgba(79,70,229,0.20) !important;
}

/* ── KPI value cards ── */
.kpi, .kpi-card, .stat-card {
  background: var(--bg-panel) !important;
  border: 1px solid var(--glow-line) !important;
  border-radius: var(--radius-sm) !important;
}
.kpi-label, .stat-label {
  color: var(--text-dim) !important;
  font-weight: 600;
  letter-spacing: 0.6px;
}
.kpi-value, .stat-value {
  color: var(--white) !important;
  font-weight: 700;
}

/* ── Misc readability ── */
.muted, .text-muted, small { color: var(--text-muted) !important; }
.subtle { color: var(--text-dim) !important; }
hr { border-color: var(--glow-line) !important; }

/* ── Disable neon glow animations and gradient bgs ── */
@keyframes glow-pulse-section { 0%,100%{box-shadow:none} }
@keyframes glow-flicker { 0%,100%{box-shadow:none} }
@keyframes pulse { 0%,100%{box-shadow:none} }
.section, .panel, .card {
  animation: none !important;
}

/* Override any inline gradient backgrounds */
[style*="linear-gradient"] {
  background: var(--bg-panel) !important;
}

/* ── Log panel / status output ── */
#log, .log-panel, pre {
  background: #0F172A !important;
  color: #E2E8F0 !important;
  border-radius: var(--radius-sm);
  border: 1px solid #1E293B !important;
}

/* ── Release notes panel ── */
.release-notes-panel {
  background: var(--bg-panel) !important;
  border: 1px solid var(--glow-line) !important;
  border-radius: var(--radius-sm);
  box-shadow: var(--glow-shadow);
}
.release-version {
  background: var(--glow-soft);
  color: var(--accent);
  font-weight: 600;
  border-radius: 4px;
  padding: 1px 6px;
}
.release-date { color: var(--text-muted); }

/* ── Loaded-template bar ── */
.loaded-bar {
  background: var(--bg-raised) !important;
  border: 1px solid var(--glow-line) !important;
  border-radius: var(--radius-sm) !important;
  padding: 10px 14px !important;
}
.loaded-bar #loaded-name {
  color: var(--text) !important;
  font-size: 13px !important;
}

/* ── DMA list & chips ── */
.dma-list-box {
  background: var(--bg-input) !important;
  border: 1px solid var(--glow-line) !important;
}
.dma-chip {
  background: var(--glow-soft) !important;
  color: var(--accent) !important;
  border: 1px solid rgba(79,70,229,0.20) !important;
}
.dma-chip-remove, .chip-x {
  color: var(--accent) !important;
  opacity: 0.7;
}
.dma-chip-remove:hover, .chip-x:hover { opacity: 1; }

/* ── HPO/Package combo box ── */
.hpo-combo select, .hpo-combo input[type="text"] {
  background: var(--bg-input) !important;
  border: 1px solid var(--glow-line) !important;
  color: var(--white) !important;
}
.hpo-combo-arrow { color: var(--text-dim) !important; }
.hpo-combo-arrow:hover { color: var(--accent) !important; }

/* ── Generic borders that hardcoded teal ── */
[style*="rgba(46,236"], [style*="rgba(27,200"] {
  border-color: var(--glow-line) !important;
}

/* ── File drop / upload zones ── */
.file-drop, .drop-zone, [class*="drop"] {
  background: var(--bg-raised) !important;
  border: 2px dashed var(--glow-line) !important;
  color: var(--text-dim) !important;
  border-radius: var(--radius);
}
.file-drop:hover, .drop-zone:hover, [class*="drop"]:hover {
  border-color: var(--accent) !important;
  background: var(--glow-soft) !important;
}
.file-drop.dragover { border-color: var(--accent) !important; background: var(--glow-soft) !important; }
"""


def main():
    src, logo_path = sys.argv[1], sys.argv[2]
    with open(src, "r") as f:
        content = f.read()

    # 1. Inject the new logo into the header — read the SVG, base64-encode it
    with open(logo_path, "r") as f:
        svg = f.read()
    svg_b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    big_logo_img = (
        f'<img src="data:image/svg+xml;base64,{svg_b64}" '
        f'alt="Live Sports CTV Builder" class="header-logo-large">'
    )

    # 2. Drop the h1 text + insert the big logo in .header-left
    pattern = re.compile(
        r'(<div class="header-left">)\s*<h1>[^<]*</h1>',
        re.DOTALL,
    )
    new = pattern.sub(rf'\1\n    {big_logo_img}', content, count=1)
    if new == content:
        raise RuntimeError("Could not find header-left/h1 to replace")
    content = new

    # 3. Inject the light-theme override CSS just before </style>
    if "</style>" not in content:
        raise RuntimeError("</style> not found")
    # Find the FIRST </style> (the main app <style> block, not inline SVG)
    idx = content.find("</style>")
    content = content[:idx] + LIGHT_THEME_CSS + content[idx:]

    with open(src, "w") as f:
        f.write(content)
    print(f"Theme converted; logo inserted ({len(svg)} bytes svg). Output: {src}")


if __name__ == "__main__":
    main()
