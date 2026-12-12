"""Validated domain and request contracts for the peak-management demo."""
from typing import Literal
from pydantic import BaseModel, Field, model_validator

class Shiftable(BaseModel):
    earliest_start_slot: int = Field(ge=0, le=95)
    latest_start_slot: int = Field(ge=0, le=95)
    run_slots: int = Field(gt=0, le=96)
    must_finish_by_slot: int = Field(default=96, ge=1, le=96)
    timer_capable: bool = True
    baseline_start_slot: int | None = None

    @model_validator(mode='after')
    def valid_window(self):
        if self.earliest_start_slot > self.latest_start_slot or self.earliest_start_slot + self.run_slots > self.must_finish_by_slot:
            raise ValueError('No feasible shiftable start window')
        return self

class Storable(BaseModel):
    unit: str
    capacity_kwh: float = Field(gt=0)
    state_min: float
    state_max: float
    state_init: float
    state_target_end: float
    charge_rate_per_slot: float
    loss_rate_per_slot: float
    ambient_sensitivity: float = 0
    allowed_slots: tuple[int, int]
    charge_direction: Literal['cooling', 'heating', 'energy']
    daily_energy_kwh: float | None = Field(default=None, ge=0)
    ambient_reference: float = 20

    @model_validator(mode='after')
    def valid_state(self):
        lo, hi = self.allowed_slots
        if not (0 <= lo <= hi < 96 and self.state_min <= self.state_init <= self.state_max and self.state_min <= self.state_target_end <= self.state_max):
            raise ValueError('Invalid storage bounds or allowed slots')
        return self

class Interruptible(BaseModel):
    active_window: tuple[int, int]
    curtailed_kw: float = Field(ge=0)
    max_pause_slots: int = Field(ge=1)
    min_uptime_slots: int = Field(ge=0)
    max_curtailments_per_day: int = Field(ge=0)

    @model_validator(mode='after')
    def valid_window(self):
        if not 0 <= self.active_window[0] < self.active_window[1] <= 96:
            raise ValueError('Invalid interruptible active window')
        return self

class Fixed(BaseModel):
    active_window: tuple[int, int]
    idle_kw: float = Field(ge=0)

    @model_validator(mode='after')
    def valid_window(self):
        if not 0 <= self.active_window[0] < self.active_window[1] <= 96:
            raise ValueError('Invalid fixed active window')
        return self

class Asset(BaseModel):
    id: str
    name: str
    category: str = ''
    flex_class: Literal['shiftable','storable','interruptible','fixed']
    rated_kw: float = Field(ge=0)
    startup_kw: float = Field(ge=0)
    startup_slots: int = Field(ge=0)
    duty_cycle: float = Field(default=1, ge=0, le=1)
    has_submeter: bool = False
    shiftable: Shiftable | None = None
    storable: Storable | None = None
    interruptible: Interruptible | None = None
    fixed: Fixed | None = None

    @model_validator(mode='after')
    def class_config(self):
        if getattr(self, self.flex_class) is None:
            raise ValueError('Missing configuration for flexibility class')
        if self.flex_class == 'interruptible' and self.interruptible.curtailed_kw > self.rated_kw:
            raise ValueError('Curtailed load cannot exceed rated load')
        if self.flex_class == 'storable' and self.rated_kw <= 0:
            raise ValueError('Storable rated load must be positive')
        return self

class Precedence(BaseModel):
    predecessor_id: str
    successor_id: str
    min_lead_slots: int = Field(ge=0)
    kind: Literal['lead', 'non_overlap'] = 'lead'
    description: str = ''
    required_state: float | None = None

class Template(BaseModel):
    id: str
    name: str
    assets: list[Asset]
    precedence: list[Precedence] = []
    default_submeters: list[str] = []
    default_subscribed_kw: float = Field(ge=0)
    baseline_start_slot: int = 0

class Tariff(BaseModel):
    id: str
    name: str
    subscription_per_kw_month: float = Field(ge=0)
    power_fee: float = Field(ge=0)
    window: tuple[int, int]
    top_k: int = Field(ge=1)
    winter_months: list[int]
    transfer_base: float
    transfer_spot: float
    overuse_per_kw_year: float = 0
    winter_addon_per_kw_year: float = 0
    subscription_model: str = 'none'

class BillingState(BaseModel):
    subscribed_kw: float = Field(default=220, ge=0)
    mtd_top_peaks: list[float] = []
    mtd_max_hour: float = Field(default=0, ge=0)

class OptimizeRequest(BaseModel):
    template_id: str = 'plastics_factory'
    tariff_id: str = 'kraftringen'
    date: str = '2026-12-01'
    subscribed_kw: float = Field(default=220, ge=0)
    mtd_top_peaks: list[float] = []
    mtd_max_hour: float = Field(default=0, ge=0)
    overrides: dict[str, int] = {}
    lang: Literal['en','sv'] = 'en'
    use_llm: bool = False

class DisaggregateRequest(BaseModel):
    template_id: str = 'plastics_factory'
    date: str = '2026-12-01'
    submetered_ids: list[str] = []
    meter_kw: list[float] | None = Field(default=None, min_length=96, max_length=96)
