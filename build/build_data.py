"""
Generates synthetic Live CPM and Max Live Imps data for the portfolio demo.

Approach:
- Live CPMs: realistic ranges for premium live sports CTV ($28-$72 by tier).
  Deterministic via seeded RNG so the demo is stable across rebuilds.
- Max Live Imps: scale by DMA market tier × sport tier. Numbers in millions
  for top markets, dropping to thousands for the smallest.

Sport tier (impression cap multiplier):
  Tier A (largest audience):  Pro Football, College Hoops Tournament, World Cup
  Tier B:                     Pro Baseball Postseason, Pro Basketball Postseason,
                              Collegiate Football Postseason
  Tier C:                     Pro Hockey Postseason, Pro Basketball Regular, Pro Baseball Regular
  Tier D (smaller):           Collegiate Football Regular Season

DMA tier is derived from the Nielsen rank approximation in DMA_TIER below.
"""
import json
import random
import sys
from datetime import date

# Generic sport categories (replacing real-league trademarks)
SPORTS = [
    {"name": "Collegiate Football - 2026-2027", "sport": "Collegiate Football"},
    {"name": "Collegiate Football Postseason - 2026-2027", "sport": "Collegiate Football Postseason"},
    {"name": "Men's College Hoops Tournament - 2026", "sport": "Men's College Hoops Tournament"},
    {"name": "Pro Baseball Postseason - 2026", "sport": "Pro Baseball Postseason"},
    {"name": "Pro Baseball Regular Season - 2026", "sport": "Pro Baseball"},
    {"name": "Pro Basketball Postseason - 2026", "sport": "Pro Basketball Postseason"},
    {"name": "Pro Football - 2026-2027", "sport": "Pro Football"},
    {"name": "Pro Hockey Postseason - 2026", "sport": "Pro Hockey Postseason"},
    {"name": "Women's College Hoops Tournament - 2026", "sport": "Women's College Hoops Tournament"},
    {"name": "International Soccer - 2026", "sport": "International Soccer"},
    {"name": "Custom Package", "sport": "Custom Package"},
]

# Flight & support windows per package (illustrative)
DATES = {
    "Collegiate Football - 2026-2027":             {"live_range": "08/29/2026 - 12/12/2026", "support_range": "08/29/2026 - 12/12/2026"},
    "Collegiate Football Postseason - 2026-2027":  {"live_range": "12/19/2026 - 01/12/2027", "support_range": "12/19/2026 - 01/12/2027"},
    "Men's College Hoops Tournament - 2026":       {"live_range": "03/17/2026 - 04/06/2026", "support_range": "03/17/2026 - 04/06/2026"},
    "Pro Baseball Postseason - 2026":              {"live_range": "10/02/2026 - 11/04/2026", "support_range": "10/02/2026 - 11/04/2026"},
    "Pro Baseball Regular Season - 2026":          {"live_range": "03/26/2026 - 09/27/2026", "support_range": "03/26/2026 - 09/27/2026"},
    "Pro Basketball Postseason - 2026":            {"live_range": "04/18/2026 - 06/21/2026", "support_range": "04/18/2026 - 06/21/2026"},
    "Pro Football - 2026-2027":                    {"live_range": "09/10/2026 - 02/08/2027", "support_range": "09/10/2026 - 02/08/2027"},
    "Pro Hockey Postseason - 2026":                {"live_range": "04/19/2026 - 06/19/2026", "support_range": "04/19/2026 - 06/19/2026"},
    "Women's College Hoops Tournament - 2026":     {"live_range": "03/19/2026 - 04/05/2026", "support_range": "03/19/2026 - 04/05/2026"},
    "International Soccer - 2026":                 {"live_range": "06/11/2026 - 07/19/2026", "support_range": "06/11/2026 - 07/19/2026"},
}

# Live CPMs are sourced from Assets/Live CPM.xlsx so the user can edit rates
# in the spreadsheet and have the rebuild pick them up. Schema:
#   sheet "Live CPM": columns Package | Rate Class | LiveCPM
# Loaded structure: { package_name: { rate_class: cpm, ... } }
LIVE_CPM_XLSX = "../Assets/Live CPM.xlsx"


def load_live_cpm_from_xlsx(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        raise RuntimeError(f"{path} is empty")
    # Aliases: the JS app uses short internal keys for support packages
    # (cpmKey: 'Custom Nets'). The XLSX may use the user-facing label
    # ('Custom Networks'). Normalize on read so either spelling works.
    aliases = {
        "Custom Networks": "Custom Nets",
    }
    out = {}
    for r in rows[1:]:
        if not r or r[0] is None or r[1] is None:
            continue
        pkg = aliases.get(str(r[0]).strip(), str(r[0]).strip())
        rc = str(r[1]).strip()
        cpm = float(r[2]) if r[2] is not None else 0.0
        out.setdefault(pkg, {})[rc] = cpm
    return out

# Sport impression-cap multipliers
SPORT_TIER = {
    "Pro Football - 2026-2027": 1.00,
    "Men's College Hoops Tournament - 2026": 0.85,
    "International Soccer - 2026": 0.78,
    "Collegiate Football Postseason - 2026-2027": 0.62,
    "Pro Baseball Postseason - 2026": 0.55,
    "Pro Basketball Postseason - 2026": 0.55,
    "Collegiate Football - 2026-2027": 0.42,
    "Pro Hockey Postseason - 2026": 0.32,
    "Women's College Hoops Tournament - 2026": 0.28,
    "Pro Baseball Regular Season - 2026": 0.22,
}


def main():
    random.seed(20260507)

    # Live CPMs from spreadsheet (authoritative source — edit the XLSX to change rates)
    import os
    xlsx_path = os.path.join(os.path.dirname(__file__), LIVE_CPM_XLSX)
    live_cpm = load_live_cpm_from_xlsx(xlsx_path)
    print(f"Loaded live_cpm: {len(live_cpm)} packages, "
          f"rate classes: {sorted({rc for v in live_cpm.values() for rc in v})}")

    # Read DMAs from original file (preserve real DMA names, sanitize impressions)
    src = sys.argv[1]
    with open(src, "r") as f:
        content = f.read()

    # Extract DMA list from original DATA
    import re
    m = re.search(r'"dmas":\[((?:"[^"]+",?)+)\]', content)
    dma_blob = m.group(1)
    dmas = re.findall(r'"([^"]+)"', dma_blob)
    print(f"Loaded {len(dmas)} DMAs from source")

    # DMA market-size tiers — Nielsen-style: top 10 markets are tier 1,
    # next 30 are tier 2, next 60 are tier 3, remainder tier 4.
    # We derive tier alphabetically *only* for non-real markets; real top
    # markets get bumped up by name match.
    TOP_10 = {
        "New York", "Los Angeles", "Chicago", "Philadelphia", "Dallas-Ft. Worth",
        "San Francisco-Oak-San Jose", "Atlanta", "Houston", "Washington, DC (Hagrstwn)",
        "Boston (Manchester)",
    }
    TIER_2 = {
        "Detroit", "Phoenix (Prescott)", "Tampa-St. Pete (Sarasota)", "Seattle-Tacoma",
        "Minneapolis-St. Paul", "Miami-Ft. Lauderdale", "Denver", "Orlando-Daytona Bch-Melbrn",
        "Cleveland-Akron (Canton)", "Sacramnto-Stkton-Modesto", "St. Louis", "Pittsburgh",
        "Portland, OR", "Charlotte", "Raleigh-Durham (Fayetvlle)", "Indianapolis",
        "Baltimore", "San Diego", "Nashville", "Hartford & New Haven",
        "Salt Lake City", "Kansas City", "Columbus, OH", "Milwaukee",
        "Cincinnati", "Greenvll-Spart-Ashevll-And", "Austin", "San Antonio",
        "Las Vegas", "West Palm Beach-Ft. Pierce",
    }

    def dma_tier(name):
        if name in TOP_10: return 1
        if name in TIER_2: return 2
        # Heuristic: tier 3 if a few well-known mid-markets, else tier 4
        if any(k in name for k in ("Buffalo", "Albuquerque", "Birmingham", "Memphis",
                                    "Louisville", "New Orleans", "Oklahoma City",
                                    "Norfolk", "Greensboro", "Jacksonville", "Richmond")):
            return 3
        if any(k in name for k in ("Albany", "Mobile", "Madison", "Tucson", "Fresno",
                                    "Knoxville", "Lexington", "Little Rock", "Wichita",
                                    "Roanoke", "Tulsa", "Spokane", "Omaha", "Toledo",
                                    "Syracuse", "Rochester", "Des Moines", "Harrisburg")):
            return 3
        return 4

    # Caps expressed in raw impressions (not thousands). Top-10 markets cap
    # ~400K live imps for premier sports; smallest markets ~9K. These are
    # synthetic but sized to the volumes a real CTV planner would expect.
    TIER_BASE = {1: 400_000, 2: 160_000, 3: 47_500, 4: 9_000}

    max_live_imps = {}
    for dma in dmas:
        if dma == "Grand Total":
            continue
        tier = dma_tier(dma)
        base = TIER_BASE[tier]
        for sport in SPORTS:
            sport_name = sport["name"]
            if sport_name == "Custom Package":
                continue  # custom has no fixed cap
            mult = SPORT_TIER.get(sport_name, 0.5)
            # Add small variability — ±18% — but reproducibly per (dma, sport)
            jitter = 1 + random.uniform(-0.18, 0.18)
            v = max(0, round(base * mult * jitter))
            # Express as a count in thousands (the original data was in K)
            max_live_imps[f"{dma}|{sport_name}"] = v

    data = {
        "hpos": SPORTS,
        "dmas": dmas,
        "live_cpm": live_cpm,
        "max_live_imps": max_live_imps,
        "dates": DATES,
    }

    out = sys.argv[2]
    with open(out, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"Wrote {out}: {len(dmas)} DMAs × {len(SPORTS)-1} sports = {len(max_live_imps)} entries")


if __name__ == "__main__":
    main()
