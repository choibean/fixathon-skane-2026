"""Writes the 3 SAMPLE files for the onboarding demo into web/public/samples/ (synthetic data)."""
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "web" / "public" / "samples"


def meter():
    idx = pd.date_range("2026-08-01", "2026-12-08 23:45", freq="15min")
    rng = np.random.default_rng(7)
    h = idx.hour + idx.minute / 60
    wd = idx.day_of_week < 5
    kw = 35 + np.where(wd & (h >= 5) & (h < 22), 115 + 25 * np.sin((h - 5) / 17 * np.pi), 0) + rng.normal(0, 5, len(idx))
    kw += np.where(wd & (h >= 7.5) & (h < 9), rng.uniform(0, 45, len(idx)), 0)
    lines = ["# SAMPLE (synthetic) grid-portal export", "Tid;Anläggning;Förbrukning"] if False else ["Tid;Anläggning;Förbrukning"]
    lines += [f"{t:%Y-%m-%d %H:%M};735999100000SAMPLE;{str(round(k / 4, 3)).replace('.', ',')}" for t, k in zip(idx, kw)]
    (OUT / "SAMPLE_matardata_kraftringen.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")


def bill():
    lines = ["Kraftringen Nät (SAMPLE) - FAKTURA (exempel, syntetisk)", "Kund: Exempel Plast AB (SAMPLE)",
             "Period: 2026-11-01 - 2026-11-30", "Abonnerad effekt: 220 kW", "Max effekt under perioden: 217,4 kW",
             "Överförd energi: 61 250 kWh", "Effektavgift: 13 044,00 kr", "Abonnemangsavgift: 24 200,00 kr",
             "Energiöverföring: 4 287,50 kr", "Att betala: 52 914,38 kr", "Detta är en SAMPLE-faktura för demo."]
    # minimal one-page text PDF (Helvetica, WinAnsi), written by hand: no extra dependency
    def esc(s):
        return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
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
    (OUT / "SAMPLE_faktura_kraftringen.pdf").write_bytes(bytes(out))


def machines():
    import openpyxl
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Maskiner (SAMPLE)"
    ws.append(["Maskin", "Märkeffekt (kW)", "Typ", "Kritisk", "Prioritet", "Tidigast start", "Startar normalt", "Senast klar", "Drifttid (h)", "Avdelning"])
    for r in [["Formspruta 1", 40, "batch", "nej", 2, "05:00", "06:00", "23:00", 14, "Produktion"],
              ["Formspruta 2", 40, "batch", "nej", 3, "05:00", "06:00", "23:00", 14, "Produktion"],
              ["Linje 3 (kundorder)", 35, "batch", "ja", 1, "06:00", "06:00", "22:00", 14, "Produktion"],
              ["Kompressor", "30,0", "luft", "nej", 3, "04:30", "05:45", "23:00", 15, "Teknik"],
              ["Granulattork", 15, "värme", "nej", 5, "00:00", "07:00", "23:59", 8, "Produktion"],
              ["Ventilation FTX", 18, "kan pausa", "nej", 4, "06:00", "06:00", "22:00", 16, "Fastighet"],
              ["Belysning kontor", 6, "fast", "ja", 1, "06:00", "06:00", "22:00", 16, "Fastighet"]]:
        ws.append(r)
    ws.append([])
    ws.append(["SAMPLE: syntetisk maskinlista för demo"])
    wb.save(OUT / "SAMPLE_maskinlista.xlsx")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    meter(); bill(); machines()
    print(sorted(p.name for p in OUT.iterdir()))
