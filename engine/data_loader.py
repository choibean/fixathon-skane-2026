"""Read local ENTSO-E/Rebase data; never silently fill missing observations."""
import json
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
EUR_SEK = 11.0

@lru_cache(maxsize=2)
def _series(path):
    points = json.loads((ROOT / path).read_text())['points']
    result = {}
    for p in points:
        if p['value'] is None:
            continue
        dt = datetime.fromisoformat(p['valid_time'].replace('Z', '+00:00')).astimezone(ZoneInfo('Europe/Stockholm'))
        result[(dt.date().isoformat(), dt.hour * 4 + dt.minute // 15)] = p['value'] * EUR_SEK / 1000
    return result

def load_day(date):
    date = str(date)
    spot = _series('data/raw/prices/SE-SE4.json')
    imbalance = _series('data/raw/grid_stress/SE4_insufficient_balance_entsoe.json')
    try:
        s = [spot[(date, q)] for q in range(96)]
        i = [imbalance[(date, q)] for q in range(96)]
    except KeyError as e:
        raise ValueError(f'Missing market observation for {e.args[0]}') from e
    # Stress percentile is computed over the available 1–11 December demo window.
    window_values = [value for (d, _), value in imbalance.items() if '2026-12-01' <= d <= '2026-12-11']
    threshold = float(np.percentile(window_values, 90))
    return {'spot': s, 'imbalance': i, 'stress': [bool(b-a >= .4 or b >= threshold) for a,b in zip(s,i)], 'date': date}

def load_template(template_id):
    from .models import Template
    if not template_id.replace('_', '').isalnum():
        raise ValueError('Invalid template id')
    path = ROOT / 'engine/config/templates' / (template_id + '.json')
    if not path.is_file():
        raise ValueError('Unknown template: ' + template_id)
    return Template.model_validate_json(path.read_text()).model_dump()

def load_tariff(tariff_id):
    from .models import Tariff
    records = json.loads((ROOT / 'engine/config/tariffs.json').read_text())
    for record in records:
        if record['id'] == tariff_id:
            return Tariff.model_validate(record).model_dump()
    raise ValueError('Unknown tariff: ' + tariff_id)
