"""Site model for the automation loop: which loads are critical, how each one is
controlled, and the owner's rules.

A site file (``engine/automation/sites/<site_id>.json``) sits on top of one of
Rasmus's templates (``engine/config/templates``). The template describes the
physics; the site file describes what the owner allows. Keeping them separate
means nobody edits the same file, and a real customer only needs a new site file.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field, model_validator

from engine import data_loader

SITES_DIR = Path(__file__).resolve().parent / "sites"

Control = Literal["bms", "cold_store_controller", "timer", "abb_drive", "manual"]
Group = Literal["process", "heating", "cooling", "compressed_air", "ventilation",
                "charging", "storage", "lighting", "other"]


def slot_of(hhmm: str) -> int:
    h, m = hhmm.split(":")
    h, m = int(h), int(m)
    if not (0 <= h <= 24 and m in (0, 15, 30, 45)) or (h == 24 and m):
        raise ValueError(f"Time must be HH:MM on a quarter hour: {hhmm}")
    return h * 4 + m // 15


class Load(BaseModel):
    critical: bool = False
    control: Control
    group: Group = "other"
    note: str = ""


class NeverTouch(BaseModel):
    kind: Literal["never_touch"]
    asset_id: str
    text: str = ""


class StateBand(BaseModel):
    """Keep a store inside a band, e.g. cold room 2–4 °C."""
    kind: Literal["state_band"]
    asset_id: str
    min: float
    max: float
    unit: str
    text: str = ""

    @model_validator(mode="after")
    def ordered(self):
        if self.min > self.max:
            raise ValueError("state_band min must be <= max")
        return self


class ReadyBy(BaseModel):
    """A store must reach a level by a time, e.g. building warm by 06:00."""
    kind: Literal["ready_by"]
    asset_id: str
    time: str
    min_state: float
    text: str = ""

    @model_validator(mode="after")
    def valid_time(self):
        slot_of(self.time)
        return self


class MaxPause(BaseModel):
    """Longest single pause of a pausable load, e.g. ventilation max 30 min."""
    kind: Literal["max_pause_minutes"]
    asset_id: str
    minutes: int = Field(ge=15)
    text: str = ""


Rule = Annotated[Union[NeverTouch, StateBand, ReadyBy, MaxPause], Field(discriminator="kind")]


class ApprovalPolicy(BaseModel):
    """Used in step 4. Defaults are conservative."""
    max_shift_minutes: int = Field(default=120, ge=0)
    min_saving_sek_to_ask: float = Field(default=0, ge=0)
    contact: str = "owner"


class Site(BaseModel):
    id: str
    name: str
    template_id: str
    tariff_id: str = "kraftringen"
    loads: dict[str, Load]
    rules: list[Rule] = []
    approval: ApprovalPolicy = ApprovalPolicy()
    routine: dict[str, str] = {}   # today's start times without us (the counterfactual), "HH:MM"
    location: str = "lund"          # weather (SMHI) for this site
    meter: dict | None = None       # real meter day: {"source", "site", "day", "label"}; fills asset "other"


class SiteModel:
    """A validated site: template physics + owner rules, ready to plan."""

    def __init__(self, site: Site, template: dict):
        self.site = site
        self.template = template
        self.assets = {a["id"]: a for a in template["assets"]}
        self._validate()

    # ----- validation -------------------------------------------------
    def _validate(self):
        ids, known = set(self.assets), set(self.site.loads)
        if ids - known:
            raise ValueError(f"Site {self.site.id}: no load entry for {sorted(ids - known)} "
                             "(every load must be marked critical or not)")
        if known - ids:
            raise ValueError(f"Site {self.site.id}: unknown loads {sorted(known - ids)}")
        for r in self.site.rules:
            if r.asset_id not in self.assets:
                raise ValueError(f"Rule {r.kind} refers to unknown load {r.asset_id}")
            a = self.assets[r.asset_id]
            if isinstance(r, (StateBand, ReadyBy)):
                if a["flex_class"] != "storable":
                    raise ValueError(f"{r.kind} needs a storable load, {r.asset_id} is {a['flex_class']}")
                st = a["storable"]
                if isinstance(r, StateBand):
                    if r.unit != st["unit"]:
                        raise ValueError(f"{r.asset_id}: rule unit {r.unit} != load unit {st['unit']}")
                    if r.max < st["state_min"] or r.min > st["state_max"]:
                        raise ValueError(f"{r.asset_id}: band {r.min}–{r.max} outside physical range")
                elif not st["state_min"] <= r.min_state <= st["state_max"]:
                    raise ValueError(f"{r.asset_id}: ready_by level {r.min_state} outside physical range")
            if isinstance(r, MaxPause) and a["flex_class"] != "interruptible":
                raise ValueError(f"max_pause_minutes needs a pausable load, {r.asset_id} is {a['flex_class']}")

        for aid, hhmm in self.site.routine.items():
            if aid not in self.assets or self.assets[aid]["flex_class"] not in ("shiftable", "storable"):
                raise ValueError(f"routine: {aid} must be a shiftable or storable load")
            slot_of(hhmm)

    # ----- queries ----------------------------------------------------
    def untouchable(self) -> set[str]:
        """Loads the plan must leave exactly as today: critical, or 'never touch'."""
        out = {aid for aid, l in self.site.loads.items() if l.critical}
        out |= {r.asset_id for r in self.site.rules if r.kind == "never_touch"}
        return out

    def advice_only(self) -> set[str]:
        """Loads with no connectable control: we tell a person instead of writing a setpoint."""
        return {aid for aid, l in self.site.loads.items() if l.control == "manual"} - self.untouchable()

    def controllable(self) -> set[str]:
        return set(self.assets) - self.untouchable() - self.advice_only()

    def rules_for(self, asset_id: str) -> list:
        return [r for r in self.site.rules if r.asset_id == asset_id]

    def planning_template(self) -> dict:
        """The template the optimizer sees: owner bands and pause limits tightened in.

        Untouchable loads are not removed here; the planner pins them to today's
        routine (step 3). ``ready_by`` is checked on the plan, not built in (the
        optimizer has no time-indexed state constraint).
        """
        t = copy.deepcopy(self.template)
        assets = {a["id"]: a for a in t["assets"]}
        for r in self.site.rules:
            a = assets[r.asset_id]
            if r.kind == "state_band":
                st = a["storable"]
                st["state_min"] = max(st["state_min"], r.min)
                st["state_max"] = min(st["state_max"], r.max)
                for key in ("state_init", "state_target_end"):
                    st[key] = min(max(st[key], st["state_min"]), st["state_max"])
            elif r.kind == "max_pause_minutes":
                c = a["interruptible"]
                c["max_pause_slots"] = min(c["max_pause_slots"], max(1, r.minutes // 15))
        return t

    def describe(self) -> list[dict]:
        """One row per load, for the API/UI."""
        untouch, advice = self.untouchable(), self.advice_only()
        rows = []
        for a in self.template["assets"]:
            aid, l = a["id"], self.site.loads[a["id"]]
            rows.append({"id": aid, "name": a["name"], "flex_class": a["flex_class"], "rated_kw": a["rated_kw"],
                         "critical": l.critical, "control": l.control, "group": l.group,
                         "mode": "never touched" if aid in untouch else "advice" if aid in advice else "automatic",
                         "rules": [r.text or r.kind for r in self.rules_for(aid)]})
        return rows


def list_sites() -> list[str]:
    return sorted(p.stem for p in SITES_DIR.glob("*.json"))


def load_site(site_id: str) -> SiteModel:
    if site_id.startswith("onboard:"):   # a company uploaded in Get started
        from .onboard import company_site
        return company_site(site_id.split(":", 1)[1])
    if not site_id.replace("_", "").isalnum():
        raise ValueError("Invalid site id")
    path = SITES_DIR / f"{site_id}.json"
    if not path.is_file():
        raise ValueError(f"Unknown site: {site_id}")
    site = Site.model_validate(json.loads(path.read_text()))
    return SiteModel(site, data_loader.load_template(site.template_id))
