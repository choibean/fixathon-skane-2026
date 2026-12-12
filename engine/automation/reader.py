"""Read whatever the customer sends: meter exports, energy bills, machine lists.

``read_file(name, data)`` classifies one file (meter / bill / machines) and extracts the fields
into our schema, with a confidence tag and "check this" flags. Nothing is used until the user
confirms it in the UI.

Readers:
* ``RuleReader`` (default, offline): header synonyms (Swedish + English), Swedish number format,
  regex on bill text.
* ``ClaudeReader``: only if ANTHROPIC_API_KEY is set. Same output schema (structured JSON).
  The anthropic package is imported lazily; it is not a dependency of the demo.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
import unicodedata

from .onboard import TARIFFS, TYPE_LABELS, clean_machine

# ------------------------------------------------------------------ helpers
def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def sv_number(s) -> float | None:
    """'1 234,50' / '1.234,50' / '1234.5' / '220 kW' -> float."""
    if s is None:
        return None
    if isinstance(s, (int, float)):
        return float(s)
    t = str(s).strip().replace(" ", " ")
    m = re.search(r"-?\d[\d \.]*(?:,\d+)?|-?\d+(?:\.\d+)?", t)
    if not m:
        return None
    t = m.group(0).replace(" ", "")
    if "," in t:
        t = t.replace(".", "").replace(",", ".")
    elif t.count(".") > 1 or re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")
    try:
        return float(t)
    except ValueError:
        return None


def rows_from(name: str, data: bytes) -> list[list[str]]:
    """CSV (; , or tab) or XLSX -> rows of strings."""
    if name.lower().endswith((".xlsx", ".xlsm")):
        import openpyxl
        wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        ws = wb.worksheets[0]
        rows = []
        for r in ws.iter_rows(values_only=True):
            if r and any(v not in (None, "") for v in r):
                rows.append(["" if v is None else (v.strftime("%Y-%m-%d %H:%M") if hasattr(v, "strftime") else str(v)) for v in r])
        return rows
    text = data.decode("utf-8-sig", errors="replace")
    first = text.splitlines()[0] if text else ""
    delim = max([";", "\t", ","], key=first.count)
    return [r for r in csv.reader(io.StringIO(text), delimiter=delim) if any(c.strip() for c in r)]


def pdf_text(data: bytes) -> str:
    from pypdf import PdfReader
    return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)


# ------------------------------------------------------------------ machine headers
SYNONYMS = {
    "name": ["name", "namn", "maskin", "machine", "utrustning", "equipment", "load", "last", "asset", "beskrivning", "benamning", "beteckning", "maskinnamn", "description"],
    "rated_kw": ["rated kw", "kw", "effekt", "markeffekt", "rated power", "power", "installerad effekt", "eleffekt", "w", "kva", "watt"],
    "type": ["type", "typ", "kind", "kategori", "category", "styrning"],
    "critical": ["critical", "kritisk", "never touch", "ror ej", "rör ej", "far ej rora", "must run"],
    "priority": ["priority", "prioritet", "prio", "rang"],
    "earliest_start": ["earliest start", "tidigast start", "start", "starttid", "start time", "fran", "from"],
    "usual_start": ["usual start", "normal start", "vanlig start", "startar normalt", "today start"],
    "latest_finish": ["latest finish", "senast klar", "klar senast", "slut", "end", "stopptid", "till", "to", "finish"],
    "run_hours": ["run hours", "drifttid", "drifttimmar", "timmar", "hours", "gangtid", "körtid", "kortid", "duration"],
    "max_shift_minutes": ["max shift", "max flytt", "flytt", "max shift minutes", "tolerans", "max forskjutning"],
}


def map_headers(headers: list[str]) -> tuple[dict[int, str], list[str], dict[int, float]]:
    """Header row -> {column index: field}, unknown headers, {column index: kW scale}."""
    mapping, scale, used = {}, {}, set()
    for i, h in enumerate(headers):
        n = _norm(h)
        best, score = None, 0
        for field, syns in SYNONYMS.items():
            if field in used:
                continue
            for syn in syns:
                sn = _norm(syn)
                s = 3 if n == sn else 2 if re.search(rf"\b{re.escape(sn)}\b", n) else 0
                if s > score:
                    best, score = field, s
        if best and score >= 2:
            mapping[i], _ = best, used.add(best)
            if best == "rated_kw":
                raw = str(h).lower()
                scale[i] = 0.9 if "kva" in n else 1.0 if "kw" in n else 0.001 if re.search(r"\(w\)|\bwatt\b|\bw$", raw) else 1.0
    unknown = [h for i, h in enumerate(headers) if i not in mapping and str(h).strip()]
    return mapping, unknown, scale


TYPE_WORDS = [("store_cold", ["kyl", "cold", "frys", "freez", "chill"]), ("store_heat", ["varm", "heat", "tork", "dry", "ugn", "oven", "boiler"]),
              ("store_air", ["luft", "air", "kompress", "compress"]), ("pause", ["paus", "pause", "flakt", "fan", "vent", "vsd"]),
              ("fixed", ["fast", "fixed", "belysning", "light", "kontor", "office"]), ("batch", ["batch", "sats", "start", "process", "maskin", "line", "linje", "press", "moulder", "gjut"])]


def guess_type(v: str, name: str) -> str:
    t = _norm(v)
    for k, lab in TYPE_LABELS.items():
        if t in (k.replace("_", " "), _norm(lab)):
            return k
    for k, words in TYPE_WORDS:
        if any(w in t for w in words):
            return k
    nm = _norm(name)
    for k, words in TYPE_WORDS:
        if any(w in nm for w in words):
            return k
    return "batch"


def read_machines(rows: list[list[str]]) -> dict:
    head = rows[0]
    mapping, unknown, scale = map_headers(head)
    flags, machines = [], []
    if "name" not in mapping.values() or "rated_kw" not in mapping.values():
        return {"kind": "machines", "confidence": "low", "machines": [], "unknown_columns": unknown,
                "flags": ["Could not find a name and a power column"]}
    for r in rows[1:]:
        raw = {f: (r[i] if i < len(r) else "") for i, f in mapping.items()}
        if not str(raw.get("name", "")).strip() or not any(str(v).strip() for f, v in raw.items() if f != "name"):
            continue                       # empty or a note line
        kw = sv_number(raw.get("rated_kw"))
        ci = next(i for i, f in mapping.items() if f == "rated_kw")
        kw = None if kw is None else round(kw * scale.get(ci, 1.0), 2)
        crit = _norm(raw.get("critical", "")) in ("ja", "yes", "x", "true", "1", "kritisk", "y")
        pr = sv_number(raw.get("priority"))
        m = {"name": str(raw["name"]).strip(), "rated_kw": kw, "type": guess_type(raw.get("type", ""), raw["name"]),
             "critical": crit, "priority": int(pr) if pr and 1 <= pr <= 5 else (1 if crit else 3)}
        for f in ("earliest_start", "usual_start", "latest_finish"):
            if raw.get(f):
                m[f] = str(raw[f]).strip()[:5].replace(".", ":")
        for f in ("run_hours", "max_shift_minutes"):
            v = sv_number(raw.get(f))
            if v is not None:
                m[f] = v
        if kw is None:
            flags.append(f"{m['name']}: no power value, check this")
            m["rated_kw"] = 0
        if "type" not in mapping.values():
            m["type_guessed"] = True
        machines.append(m)
    if "type" not in mapping.values():
        flags.append("Machine type guessed from the name, check this")
    if "priority" not in mapping.values():
        flags.append("No priority column: all set to 3 (normal), critical ones to 1")
    ok = 0
    for m in machines:
        try:
            clean_machine({**m, "rated_kw": m["rated_kw"] or 1})
            ok += 1
        except ValueError as exc:
            flags.append(f"{m['name']}: {exc}")
    conf = "high" if len(mapping) >= 4 and not flags else "medium" if ok else "low"
    return {"kind": "machines", "confidence": conf, "machines": machines, "columns": {head[i]: f for i, f in mapping.items()},
            "unknown_columns": unknown, "flags": flags}


# ------------------------------------------------------------------ meter
TIME_WORDS = ("tid", "time", "timestamp", "datum", "date", "period", "fran", "from", "starttid")
ENERGY_WORDS = ("forbrukning", "kwh", "energi", "energy", "consumption", "varde", "value", "uttag")


def looks_like_meter(rows: list[list[str]]) -> bool:
    if len(rows) < 48:
        return False
    h = [_norm(c) for c in rows[0]]
    return any(any(w in c for w in TIME_WORDS) for c in h) and any(any(w in c for w in ENERGY_WORDS) for c in h)


def read_meter(rows: list[list[str]]) -> dict:
    csv_text = "\n".join(";".join(c.replace(";", ",") for c in r) for r in rows) + "\n"
    import tempfile
    from pathlib import Path
    from .meter_data import CsvSource
    with tempfile.TemporaryDirectory() as d:
        Path(d, "m.csv").write_text(csv_text, encoding="utf-8")
        src = CsvSource(folder=Path(d))
        site = src.sites()[0]
        df = src.load(site)
    days = len(df) / 24
    flags = []
    if days < 60:
        flags.append(f"Only {days:.0f} days: the forecast needs 60+ days, the year's bill is extrapolated (estimate)")
    gaps = int(df["kw"].isna().sum())
    if gaps:
        flags.append(f"{gaps} missing hours, filled")
    return {"kind": "meter", "confidence": "high" if not flags else "medium", "csv": csv_text,
            "summary": {"site_id": str(site), "from": str(df.index.min()), "to": str(df.index.max()), "days": round(days),
                        "peak_kw": round(float(df["kw"].max()), 1), "kwh": round(float(df["kw"].sum()))}, "flags": flags}


# ------------------------------------------------------------------ bill
GRID = [("kraftringen", r"kraftringen"), ("oresundskraft", r"[öo]resundskraft"), ("eon", r"e\.?\s?on"),
        ("kalmar", r"kalmar\s+energi"), ("karlshamn", r"karlshamn\s+energi"), ("vaxjo", r"v[äa]xj[öo]\s+energi")]
NUM = r"(-?\d[\d  \.]*(?:,\d+)?)"
BILL_FIELDS = {
    "subscribed_kw": [rf"abonnerad\s+effekt[^\d\n]*{NUM}\s*kW", rf"subscribed\s+(?:power|capacity)[^\d\n]*{NUM}\s*kW", rf"avtalad\s+effekt[^\d\n]*{NUM}"],
    "peak_kw": [rf"(?:max(?:imal)?\s*effekt|uppm[äa]tt\s+effekt|h[öo]gsta\s+effekt)[^\d\n]*{NUM}\s*kW", rf"(?:peak|max(?:imum)?\s+demand)[^\d\n]*{NUM}\s*kW"],
    "kwh": [rf"(?:f[öo]rbrukning|energi|[öo]verf[öo]rd\s+energi)[^\d\n]*{NUM}\s*kWh", rf"(?:consumption|energy)[^\d\n]*{NUM}\s*kWh"],
    "power_fee_sek": [rf"effektavgift[^\d\n]*?{NUM}\s*(?:kr|SEK)", rf"(?:demand|power)\s+(?:fee|charge)[^\d\n]*?{NUM}\s*(?:kr|SEK)"],
    "total_sek": [rf"(?:att\s+betala|summa|totalt|total\s+amount|amount\s+due)[^\d\n]*{NUM}\s*(?:kr|SEK)"],
}


def read_bill_text(text: str) -> dict:
    t = text.replace(" ", " ")
    out, flags = {}, []
    for tid, pat in GRID:
        if re.search(pat, t, re.I):
            out["tariff_id"] = tid
            break
    for f, pats in BILL_FIELDS.items():
        for p in pats:
            m = re.search(p, t, re.I)
            if m:
                out[f] = sv_number(m.group(1))
                break
    m = re.search(r"(?:period|avser|perioden?)[^\d\n]*(\d{4}-\d{2}-\d{2})\s*(?:-|–|till|to)\s*(\d{4}-\d{2}-\d{2})", t, re.I)
    if m:
        out["period"] = [m.group(1), m.group(2)]
    for f in ("tariff_id", "subscribed_kw", "peak_kw", "total_sek"):
        if f not in out:
            flags.append(f"{f.replace('_', ' ')} not found, check this")
    conf = "high" if len(flags) == 0 else "medium" if len(flags) <= 2 else "low"
    return {"kind": "bill", "confidence": conf, "bill": {"tariff_id": out.pop("tariff_id", "kraftringen"), "contract": "spot", **out},
            "flags": flags}


def looks_like_bill(text: str) -> bool:
    return bool(re.search(r"faktura|invoice|abonnerad|effektavgift|att betala|n[äa]tavgift|elnät|grid fee", text, re.I))


# ------------------------------------------------------------------ readers
class RuleReader:
    name = "built-in reader"

    def read(self, filename: str, data: bytes) -> dict:
        low = filename.lower()
        if low.endswith(".pdf"):
            text = pdf_text(data)
            if not text.strip():
                return {"kind": "bill", "confidence": "low", "bill": {"tariff_id": "kraftringen", "contract": "spot"},
                        "flags": ["No text in this PDF (scanned?): fill in the form"]}
            return read_bill_text(text)
        rows = rows_from(filename, data)
        if not rows:
            raise ValueError("Empty file")
        if looks_like_meter(rows):
            return read_meter(rows)
        # exports from maintenance systems often have title lines above the real header: find it in the first 15 rows
        for i, r in enumerate(rows[:15]):
            if {"name", "rated_kw"} <= set(map_headers(r)[0].values()):
                rows = rows[i:]
                break
        head = " ".join(rows[0])
        mapping, _, _ = map_headers(rows[0])
        if {"name", "rated_kw"} <= set(mapping.values()):
            return read_machines(rows)
        flat = "\n".join(" ".join(r) for r in rows)
        if looks_like_bill(flat):
            return read_bill_text(flat)
        raise ValueError(f"Could not tell what this file is (columns: {head[:120]})")


class ClaudeReader(RuleReader):
    """Uses Claude for files the rule reader is unsure about. Only with ANTHROPIC_API_KEY set."""
    name = "AI reader (Claude)"
    MODEL = "claude-sonnet-5-5"

    def read(self, filename: str, data: bytes) -> dict:
        base = super().read(filename, data)
        if base.get("confidence") == "high":
            return base
        try:
            import anthropic    # lazy: not a dependency of the demo
            text = pdf_text(data) if filename.lower().endswith(".pdf") else data[:20000].decode("utf-8", "replace")
            schema = {"bill": "tariff_id (one of %s), subscribed_kw, peak_kw, kwh, power_fee_sek, total_sek, period" % ", ".join(TARIFFS),
                      "machines": "list of {name, rated_kw, type (%s), critical, priority 1-5, earliest_start, latest_finish, run_hours}" % ", ".join(TYPE_LABELS)}
            msg = anthropic.Anthropic().messages.create(
                model=self.MODEL, max_tokens=2000,
                messages=[{"role": "user", "content": f"Extract into JSON with key '{base['kind']}' ({schema.get(base['kind'], '')}). "
                           f"Swedish number format uses decimal comma. Reply with JSON only.\n\nFile {filename}:\n{text}"}])
            got = json.loads(re.search(r"\{.*\}", msg.content[0].text, re.S).group(0))
            if base["kind"] == "bill" and isinstance(got.get("bill"), dict):
                base["bill"] = {**base["bill"], **{k: v for k, v in got["bill"].items() if v not in (None, "")}}
            elif base["kind"] == "machines" and isinstance(got.get("machines"), list):
                base["machines"] = got["machines"]
            base["flags"] = base.get("flags", []) + ["Read with the AI reader: check the values"]
        except Exception as exc:
            base.setdefault("flags", []).append(f"AI reader not used ({type(exc).__name__})")
        return base


def get_reader():
    return ClaudeReader() if os.environ.get("ANTHROPIC_API_KEY") else RuleReader()


def read_file(filename: str, data: bytes) -> dict:
    reader = get_reader()
    try:
        out = reader.read(filename, data)
    except Exception as exc:
        out = {"kind": "unknown", "confidence": "low", "flags": [str(exc)[:200]]}
    out["file"] = filename
    out["read_by"] = reader.name if reader.name != "built-in reader" else "built-in reader (AI reader in pilot)"
    return out
