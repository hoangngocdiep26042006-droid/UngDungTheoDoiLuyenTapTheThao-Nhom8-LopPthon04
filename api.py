"""Fetch and normalize the public wger exercise catalog, without inventing data."""
import json
from urllib.request import urlopen, Request
from datetime import datetime
from config import API_URL
from storage import JsonStore


def field_names(items):
    if not isinstance(items, list):
        return '—'
    return ', '.join(str(x.get('name_en') or x.get('name')) for x in items
                     if isinstance(x, dict) and (x.get('name_en') or x.get('name'))) or '—'


def clean(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get('results'), list):
        raise ValueError('Dữ liệu thư viện không đúng định dạng.')
    rows, seen = [], set()
    for item in payload['results']:
        if not isinstance(item, dict):
            continue
        translations = item.get('translations') or []
        if not isinstance(translations, list):
            continue
        tr = next((t for t in translations if isinstance(t, dict) and t.get('language') == 2
                   and isinstance(t.get('name'), str) and t['name'].strip()), None)
        key = item.get('id')
        if tr is None or type(key) is not int or key in seen:
            continue
        rows.append({'id': key, 'name': tr['name'].strip(), 'muscles': field_names(item.get('muscles')),
                     'equipment': field_names(item.get('equipment')), 'source': 'wger',
                     'license': tr.get('license', item.get('license')), 'authors': tr.get('authors', []),
                     'url': f'https://wger.de/en/exercise/{key}/view/'})
        seen.add(key)
    if not rows:
        raise ValueError('Không có bài tập tiếng Anh hợp lệ trong phản hồi.')
    return rows


def fetch(folder):
    with urlopen(Request(API_URL, headers={'User-Agent': 'FITORA/1.0 (student project)', 'Accept': 'application/json'}), timeout=15) as response:
        payload = json.load(response)
    rows = clean(payload)
    JsonStore(folder/'exercises_api.json').write(rows)
    return rows
