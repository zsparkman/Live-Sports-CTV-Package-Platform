"""Write Assets/*.xlsx files matching the schema the original app reads."""
import json
import sys
from openpyxl import Workbook


def main():
    data_path, out_dir = sys.argv[1], sys.argv[2]
    with open(data_path) as f:
        data = json.load(f)

    # Packages.xlsx — list of package names + sport
    wb = Workbook()
    ws = wb.active
    ws.title = "Packages"
    ws.append(["Package Name", "Sport Category"])
    for h in data["hpos"]:
        ws.append([h["name"], h["sport"]])
    wb.save(f"{out_dir}/Packages.xlsx")

    # DMAs.xlsx — flat list
    wb = Workbook()
    ws = wb.active
    ws.title = "DMAs"
    ws.append(["DMA"])
    for d in data["dmas"]:
        if d != "Grand Total":
            ws.append([d])
    wb.save(f"{out_dir}/DMAs.xlsx")

    # Live CPM.xlsx — rate-class × audience matrix
    wb = Workbook()
    ws = wb.active
    ws.title = "Live CPM"
    audiences = list(next(iter(data["live_cpm"].values())).keys())
    ws.append(["Audience"] + list(data["live_cpm"].keys()))
    for aud in audiences:
        row = [aud]
        for rc in data["live_cpm"]:
            row.append(data["live_cpm"][rc].get(aud, ""))
        ws.append(row)
    wb.save(f"{out_dir}/Live CPM.xlsx")

    # Max Live Imps.xlsx — DMA rows × Package columns
    wb = Workbook()
    ws = wb.active
    ws.title = "Max Live Imps"
    pkg_cols = [h["name"] for h in data["hpos"] if h["name"] != "Custom Package"]
    ws.append(["DMA"] + pkg_cols)
    for dma in data["dmas"]:
        if dma == "Grand Total":
            continue
        row = [dma]
        for pkg in pkg_cols:
            row.append(data["max_live_imps"].get(f"{dma}|{pkg}", 0))
        ws.append(row)
    wb.save(f"{out_dir}/Max Live Imps.xlsx")

    # Dates.xlsx
    wb = Workbook()
    ws = wb.active
    ws.title = "Dates"
    ws.append(["Package", "Live Range", "Support Range"])
    for pkg, dr in data["dates"].items():
        ws.append([pkg, dr["live_range"], dr["support_range"]])
    wb.save(f"{out_dir}/Dates.xlsx")

    print("Wrote Packages.xlsx, DMAs.xlsx, Live CPM.xlsx, Max Live Imps.xlsx, Dates.xlsx")


if __name__ == "__main__":
    main()
