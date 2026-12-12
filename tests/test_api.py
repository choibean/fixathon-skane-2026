from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_meta_and_input_validation():
    meta = client.get('/api/meta')
    assert meta.status_code == 200
    assert len(meta.json()['templates']) == 3
    assert client.post('/api/optimize', json={'date': '2026-01-01'}).status_code == 422
    assert client.post('/api/disaggregate', json={'meter_kw': [1] * 96, 'submetered_ids': ['imm5']}).status_code == 422


def test_optimize_and_evaluate_preserves_other_asset_curves():
    payload = {'template_id': 'commercial_bakery', 'tariff_id': 'kalmar', 'date': '2026-12-01', 'subscribed_kw': 220}
    response = client.post('/api/optimize', json=payload)
    assert response.status_code == 200, response.text
    result = response.json()
    asset = next(a for a in result['smart']['assets'] if a['flex_class'] == 'shiftable')
    moved = max(0, asset['start_slot'] - 1)
    response = client.post('/api/evaluate-overrides', json={**payload, 'schedule': result['smart'], 'overrides': {asset['id']: moved}})
    assert response.status_code == 200, response.text
    new_assets = {a['id']: a for a in response.json()['smart']['assets']}
    for previous in result['smart']['assets']:
        if previous['id'] != asset['id']:
            assert new_assets[previous['id']]['power_kw'] == previous['power_kw']
    month = client.post('/api/simulate-month', json=payload)
    assert month.status_code == 200
    assert len(month.json()['days']) == 9
