"""Sample files for the Get started demo journey: one heat treatment company, end to end.

Meter: the real KIT plant LG18 (KIT 50 industrial plants, CC BY 4.0), hourly, Swedish export format.
Machine list: the heat treatment niche list (scripts/make_machine_lists.py).
Bill: a SAMPLE Kraftringen invoice computed from LG18's own November (rates as in our tariff file).
"""
import csv
import shutil
import subprocess
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "public" / "samples"

SUB_KR, POWER_KR, TRANSFER_KR = 110.0, 60.0, 0.07


def main(meter_src: Path):
    OUT.mkdir(parents=True, exist_ok=True)
    meter_dst = OUT / "SAMPLE_matardata_harderi_KIT_LG18.csv"
    # end the export on Tue 6 Dec (tomorrow is a working day; (machines drive that day's peak, so the plan has something to move) so "tomorrow" is a normal working day
    with meter_src.open(encoding="utf-8") as f:
        rows = [l for l in f if not l[:4].isdigit() or l[:10] <= "2016-12-06"]
    meter_dst.write_text("".join(rows), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts/make_machine_lists.py"), str(OUT / "_ml")], check=True,
                   capture_output=True)
    import openpyxl
    wb = openpyxl.load_workbook(OUT / "_ml" / "machine_list_heat_treatment.xlsx")
    ws = wb.active
    for r in range(ws.max_row, 1, -1):  # a customer lists machines, not "the rest of the meter"
        if str(ws.cell(r, 1).value).startswith("Other loads"):
            ws.delete_rows(r)
    wb.save(OUT / "SAMPLE_maskinlista_harderi.xlsx")
    shutil.rmtree(OUT / "_ml")

    kw = {}
    with meter_src.open(encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter=";"):
            kw[datetime.strptime(r["Tid"], "%Y-%m-%d %H:%M")] = float(r["Förbrukning"].replace(",", "."))
    year = max(kw).year
    nov = {t: v for t, v in kw.items() if t.month == 11 and t.year == year}
    peak, kwh = max(nov.values()), sum(nov.values())
    daily = defaultdict(float)
    for t, v in nov.items():
        if t.weekday() < 5 and 7 <= t.hour < 21:
            daily[t.date()] = max(daily[t.date()], v)
    top3 = sum(sorted(daily.values())[-3:]) / 3
    subscribed = int(round(max(kw.values()) / 10) * 10)
    sub, power, transfer = subscribed * SUB_KR, top3 * POWER_KR, kwh * TRANSFER_KR
    total = (sub + power + transfer) * 1.25
    sv = lambda v, d=2: f"{v:,.{d}f}".replace(",", " ").replace(".", ",")  # noqa: E731
    lines = ["Kraftringen Nät (SAMPLE) - FAKTURA (exempel)", "Kund: Exempel Härderi AB (SAMPLE)",
             f"Period: {year}-11-01 - {year}-11-30", f"Abonnerad effekt: {subscribed} kW",
             f"Max effekt under perioden: {sv(peak, 1)} kW", f"Överförd energi: {sv(kwh, 0)} kWh",
             f"Effektavgift: {sv(power)} kr", f"Abonnemangsavgift: {sv(sub)} kr",
             f"Energiöverföring: {sv(transfer)} kr", f"Att betala: {sv(total)} kr",
             "SAMPLE-faktura för demo. Mätdata: verklig anläggning (KIT LG18)."]
    write_pdf(lines, OUT / "SAMPLE_faktura_harderi.pdf")
    print(meter_dst.name, "SAMPLE_maskinlista_harderi.xlsx", "SAMPLE_faktura_harderi.pdf",
          f"peak {peak:.1f} kW, {kwh:.0f} kWh, subscribed {subscribed} kW, total {total:.0f} kr")


def write_pdf(lines, path):
    esc = lambda s: s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")  # noqa: E731
    body = "BT /F1 12 Tf 50 790 Td 16 TL " + " ".join(f"({esc(l)}) Tj T*" for l in lines) + " ET"
    stream = body.encode("cp1252")
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
            b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"]
    out, offs = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objs, 1):
        offs.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    x = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offs)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, x)
    path.write_bytes(bytes(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Desktop/Peakwise_demo/extra/other_real_meters/REAL_KIT_LG18_heat_treatment.csv")
