"""Generate a sample populated deck (mirrors what the browser produces) so the
repo includes a static `Sample Deck.pptx` next to the live demo.
"""
import base64
import io
import re
import sys
import zipfile
from pathlib import Path


def replace_nth(s, find, repl, n):
    count = 0
    def sub(_):
        nonlocal count
        count += 1
        return repl if count == n else find
    return re.sub(re.escape(find), sub, s, count=n)


def fmt(n):
    return f"{int(n):,}"


def main():
    master_path, out_path = sys.argv[1], sys.argv[2]

    # Demo plan — same shape as state.packages in the JS app
    client = "Acme Corp"
    dma = "Los Angeles"
    sport = "Pro Football"
    live_cpm = 38
    live_imps = 657_894
    live_dates = "09/10/26 – 02/08/27"
    sup_dates = "09/10/26 – 02/08/27"
    pkgs = [
        ("Addressable",  {"cpm": 25, "supportImps": 333_333, "totalImps": 991_227, "totalInvestment": 33_333, "eCpm": 33.63}),
        ("Custom Nets",  {"cpm": 30, "supportImps": 200_000, "totalImps": 857_894, "totalInvestment": 31_000, "eCpm": 36.13}),
        ("Audience",     {"cpm": 28, "supportImps": 250_000, "totalImps": 907_894, "totalInvestment": 32_000, "eCpm": 35.25}),
    ]

    globals_ = [
        ("[Client Name]", client),
        ("XXX DMA", f"{dma} DMA"),
        ("XXX broadcasts", f"{sport} broadcasts"),
        ("XXX viewers", f"{sport} viewers"),
    ]
    singles = [("XXX,XXX Impressions", f"{fmt(live_imps)} Impressions")]
    pos_cpm = [f"${live_cpm} CPM"] + [f"${p['cpm']} CPM" for _, p in pkgs]
    pos_dates = [live_dates, sup_dates, sup_dates, sup_dates]
    pos_imps = [f"{fmt(p['supportImps'])} Imps" for _, p in pkgs]
    pos_total_imps = [f"Package Total Imps: {fmt(p['totalImps'])}" for _, p in pkgs]
    pos_invest = [f"Package Total Investment: ${fmt(p['totalInvestment'])}" for _, p in pkgs]
    ecpm_vals = [f": ${p['eCpm']:.2f}" for _, p in pkgs]

    with zipfile.ZipFile(master_path, "r") as zin:
        names = zin.namelist()
        slides = sorted(n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n))

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
            for name in names:
                data = zin.read(name)
                if name in slides:
                    xml = data.decode("utf-8")
                    for find, repl in globals_:
                        xml = xml.replace(find, repl)
                    for find, repl in singles:
                        xml = xml.replace(find, repl, 1)
                    for i, v in enumerate(pos_cpm, 1):
                        xml = replace_nth(xml, "$XX CPM", v, i)
                    for i, v in enumerate(pos_dates, 1):
                        xml = replace_nth(xml, "X/XX/XX – X/XX/XX", v, i)
                    for i, v in enumerate(pos_imps, 1):
                        xml = replace_nth(xml, "XXX,XXX Imps", v, i)
                    for i, v in enumerate(pos_total_imps, 1):
                        xml = replace_nth(xml, "Package Total Imps: XXX,XXX", v, i)
                    for i, v in enumerate(pos_invest, 1):
                        xml = replace_nth(xml, "Package Total Investment: $XX,XXX", v, i)
                    for i, v in enumerate(ecpm_vals, 1):
                        xml = replace_nth(xml, ": $XX", v, i)
                    data = xml.encode("utf-8")
                zout.writestr(name, data)

    Path(out_path).write_bytes(buf.getvalue())
    print(f"Wrote {out_path} ({len(buf.getvalue())} bytes)")


if __name__ == "__main__":
    main()
