"""Deterministic bilingual operator instructions with optional, checked polishing."""
from __future__ import annotations

import os
import re


def _time(slot: int) -> str:
    return f"{slot // 4:02d}:{slot % 4 * 15:02d}"


def _polish(message: str, language: str) -> str:
    # Never allow a rewrite to silently change a schedule time or numeric claim.
    import httpx
    key = os.getenv("OPENAI_API_KEY")
    gemini = os.getenv("GEMINI_API_KEY")
    prompt = ("Rewrite this operator plan as concise " + language + " SMS prose. "
              "Keep every time, number and instruction exactly, add no facts.\n" + message)
    try:
        if key:
            response = httpx.post("https://api.openai.com/v1/chat/completions", headers={"Authorization": f"Bearer {key}"},
                                  json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "temperature": 0}, timeout=3.0)
            response.raise_for_status(); result = response.json()["choices"][0]["message"]["content"].strip()
        elif gemini:
            response = httpx.post("https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
                                  headers={"x-goog-api-key": gemini},
                                  json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=3.0)
            response.raise_for_status(); result = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        else:
            return message
        numbers = lambda text: sorted(re.findall(r"\d+(?::\d+)?(?:[.,]\d+)?", text))
        # Numeric preservation is necessary but cannot establish instruction fidelity;
        # retain deterministic text unless the rewrite also contains every original line.
        if numbers(result) != numbers(message) or not all(line in result for line in message.splitlines() if line):
            return message
        return result
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        return message


def generate_operator_plan(template: dict, baseline: dict, smart: dict, savings: dict,
                           lang: str = "en", use_llm: bool = False, risk: dict | None = None) -> dict:
    today = savings.get("today", {})
    month = savings.get("month", {})
    cut = float(today.get("peak_cut_kw", 0))
    saved = float(month.get("total_saved_sek", month.get("total_sek_saved", 0)))
    hour = int((risk or {}).get("highest_risk_hour", 0))
    headers = {
        "en": f"Peak reduction {cut:.1f} kW; simulated period saving {saved:.0f} SEK. Highest risk at {hour:02d}:00.",
        "sv": f"Toppen minskar {cut:.1f} kW; besparing för simulerad period {saved:.0f} kr. Högst risk kl {hour:02d}:00.",
    }
    lines = {"en": [headers["en"]], "sv": [headers["sv"]]}
    assets = {asset["id"]: asset for asset in template["assets"]}
    changes = sorted(((s, aid) for aid, s in smart.get("starts", {}).items()
                      if s != baseline.get("starts", {}).get(aid)), key=lambda item: (item[0], item[1]))
    for slot, aid in changes:
        asset = assets[aid]; name = asset["name"]
        timer = (asset.get("shiftable") or {}).get("timer_capable", False)
        suffix_en = " (timer)" if timer else ""
        suffix_sv = " (timer)" if timer else ""
        lines["en"].append(f"{_time(slot)} — Start {name}{suffix_en}.")
        lines["sv"].append(f"{_time(slot)} — Starta {name}{suffix_sv}.")
    if not changes:
        lines["en"].append("No changes to shiftable start times.")
        lines["sv"].append("Inga ändringar av starttider för flyttbara laster.")
    # The optimizer also adjusts continuous loads. Do not imply that changing
    # start times alone implements a plan containing those adjustments.
    for asset in template["assets"]:
        aid = asset["id"]
        if asset.get("flex_class") not in ("storable", "interruptible"):
            continue
        before = baseline.get("asset_curves", {}).get(aid)
        after = smart.get("asset_curves", {}).get(aid)
        if before is None or after is None:
            continue
        count = sum(abs(float(a) - float(b)) > .1 for a, b in zip(before, after))
        if count:
            name = asset["name"]
            lines["en"].append(f"{name}: apply the 15-minute load schedule ({count} intervals changed).")
            lines["sv"].append(f"{name}: följ effektplanen per kvart ({count} intervall ändrade).")
    messages = {key: "\n".join(value) for key, value in lines.items()}
    if use_llm and lang in messages:
        messages[lang] = _polish(messages[lang], "Swedish" if lang == "sv" else "English")
    return messages
