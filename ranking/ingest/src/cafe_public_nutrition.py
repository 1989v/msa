"""Replace cafe drink rows with the MFDS public nutrition dataset, one brand at a time."""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
import os
import re
import time
from urllib.parse import quote, unquote, urlencode
from urllib.request import Request, urlopen
import uuid
from zoneinfo import ZoneInfo

ENDPOINT = 'https://apis.data.go.kr/1471000/FoodNtrCpntDbInfo03/getFoodNtrCpntDbInq03'
SOURCE_URL = 'https://www.data.go.kr/data/15127578/openapi.do'
DRINKS = '음료 및 차류'
PAGE_SIZE = 100

# slug: (shown name, MAKER_NM, first survey year to publish, fewest drinks accepted before replacing).
# The year drops an older survey where a newer one covers the same brand with changed recipes.
BRANDS = {
    'starbucks': ('스타벅스', '스타벅스', 2022, 100),
    'banapresso': ('바나프레소', '바나프레소', 2023, 180),
    'dalkomm': ('달콤커피', '달콤', 2023, 145),
    'yogerpresso': ('요거프레소', '요거프레소', 2025, 105),
    'hollys': ('할리스', '할리스', 2024, 70),
    'angelinus': ('엔제리너스', '엔제리너스', 2022, 60),
    'coffeeni': ('커피니', '커피:니', 2023, 105),
    'theliter': ('더리터', '더리터', 2025, 65),
    'palgongtea': ('팔공티', '팔공티', 2025, 130),
    'droptop': ('드롭탑', '드롭탑', 2025, 90),
    'blushaak': ('블루샥', '블루샥', 2024, 70),
    'cafegate': ('카페게이트', '카페게이트', 2025, 70),
    'dessert39': ('디저트39', '디저트39', 2025, 60),
    'caffetiamo': ('카페띠아모', '카페띠아모', 2025, 50),
    'caffebene': ('카페베네', '카페베네', 2022, 125),
}

# Per-100 amounts and the scale they are shown at once converted to a serving.
FIELDS = {
    'kcal': ('AMT_NUM1', '1'), 'proteinG': ('AMT_NUM3', '0.1'), 'fatG': ('AMT_NUM4', '0.1'),
    'carbsG': ('AMT_NUM6', '0.1'), 'sugarG': ('AMT_NUM7', '0.1'), 'sodiumMg': ('AMT_NUM13', '1'),
    'satFatG': ('AMT_NUM24', '0.1'), 'caffeineMg': ('AMT_NUM100', '1'),
}
TEMPERATURE = re.compile(r'\s*(아이스\s*\(ICED\)|핫\s*\(HOT\))', re.IGNORECASE)
SIZE = re.compile(r'\s*\(((?:[^()]|\([^()]*\))+)\)\s*$')
AMOUNT = re.compile(r'^,?\s*(\d+(?:\.\d+)?)\s*(mL|g)$', re.IGNORECASE)


def today():
    return datetime.now(ZoneInfo('Asia/Seoul')).date().isoformat()


def number(value):
    try:
        return Decimal(str(value).strip()) if value not in (None, '') else None
    except InvalidOperation:
        return None


def parse_name(value):
    """'커피_카페 라떼 아이스(ICED) (Tall)' -> category, menu, temperature, size."""
    category, _, name = value.strip().rpartition('_')
    temperature = None
    found = TEMPERATURE.search(name)
    if found:
        temperature = 'ICE' if 'ICED' in found.group(1).upper() else 'HOT'
        name = name[:found.start()] + name[found.end():]
    size = SIZE.search(name)
    if size:
        name = name[:size.start()]
    return category or None, ' '.join(name.split()), temperature, size.group(1).strip() if size else None


def energy_mismatch(values):
    """The nutrients alone carry clearly more energy than the listed kcal, so a source figure is misplaced."""
    grams = {field: number(values[field]) or 0 for field in ('sugarG', 'proteinG', 'fatG', 'satFatG')}
    energy = 4 * (grams['sugarG'] + grams['proteinG']) + 9 * max(grams['fatG'], grams['satFatG'])
    return values['kcal'] is not None and energy > number(values['kcal']) * Decimal('1.25') + 20


def to_row(slug, brand_name, item, checked_at):
    """None when the item cannot be converted to one serving or its figures contradict each other."""
    basis, total = AMOUNT.match((item.get('SERVING_SIZE') or '').strip()), AMOUNT.match((item.get('Z10500') or '').strip())
    if not basis or not total or Decimal(basis.group(1)) != 100 or basis.group(2).lower() != total.group(2).lower() or not Decimal(total.group(1)):
        return None
    category, menu, temperature, size = parse_name(item['FOOD_NM_KR'])
    if not menu:
        return None
    ratio = Decimal(total.group(1)) / 100
    values = {}
    for field, (source, scale) in FIELDS.items():
        amount = number(item.get(source))
        values[field] = None if amount is None else str((amount * ratio).quantize(Decimal(scale), ROUND_HALF_UP))
    if (values['kcal'] is None and values['sugarG'] is None) or energy_mismatch(values):
        return None
    caffeine = values['caffeineMg']
    status = 'DECAF' if '디카페인' in menu else 'UNDISCLOSED' if caffeine is None else 'ZERO' if number(item['AMT_NUM100']) == 0 else 'DISCLOSED'
    amount = format(Decimal(total.group(1)).normalize(), 'f')
    in_ml = total.group(2).lower() == 'ml'
    return {
        'brandSlug': slug, 'brandName': brand_name, 'menuName': menu, 'sourceCategory': category,
        'temperature': temperature, 'sizeLabel': size, 'volumeMl': amount if in_ml else None,
        'servingBasis': amount + ('ml' if in_ml else 'g'), **values, 'caffeineStatus': status,
        'rawNutrition': {key: str(value) for key, value in item.items() if value not in (None, '')},
        'sourceUrl': SOURCE_URL, 'checkedAt': checked_at, 'notes': '자료 기준일 ' + item['RESEARCH_YMD'],
    }


def http_json(url, payload=None, timeout=60):
    body = None if payload is None else json.dumps(payload, ensure_ascii=False).encode()
    with urlopen(Request(url, data=body, headers={'Content-Type': 'application/json'}), timeout=timeout) as response:
        return json.load(response)


def fetch_brand(maker, key, get=http_json, pause=0.3):
    items, page = [], 1
    while True:
        query = urlencode({'pageNo': page, 'numOfRows': PAGE_SIZE, 'type': 'json', 'MAKER_NM': maker})
        try:
            body = get(f'{ENDPOINT}?serviceKey={quote(unquote(key), safe="")}&{query}')
        except Exception as error:
            # The request address carries the key, so only the error type may leave this function.
            raise RuntimeError(f'public nutrition request failed: {type(error).__name__} {getattr(error, "code", "")}'.strip()) from None
        if (body.get('header') or {}).get('resultCode') != '00':
            raise RuntimeError('public nutrition response rejected')
        batch, total = body['body'].get('items') or [], int(body['body']['totalCount'])
        items += batch
        if len(items) >= total:
            return items
        if not batch:
            raise RuntimeError(f'public nutrition pages incomplete: {len(items)}/{total}')
        page += 1
        time.sleep(pause)


def brand_rows(slug, items, checked_at):
    brand_name, maker, first_year, minimum = BRANDS[slug]
    # MAKER_NM matches partially ('달콤' also returns other companies), so compare the whole name.
    drinks = [item for item in items if item.get('MAKER_NM') == maker and item.get('FOOD_CAT1_NM') == DRINKS and int(item['RESEARCH_YMD'][:4]) >= first_year]
    menus = {}
    skipped = 0
    for item in drinks:
        row = to_row(slug, brand_name, item, checked_at)
        if row is None:
            skipped += 1
            continue
        menus.setdefault(re.sub(r'\s', '', row['menuName']).lower(), []).append((item['RESEARCH_YMD'], row))
    # Surveys label temperature differently, so the latest survey of a menu replaces all its older rows.
    newest = {}
    for surveyed in menus.values():
        latest = max(date for date, _ in surveyed)
        for date, row in surveyed:
            if date == latest:
                newest[tuple(row[key] for key in ('menuName', 'temperature', 'sizeLabel', 'caffeineStatus'))] = row
    if len(newest) < minimum:
        raise RuntimeError(f'{slug}: only {len(newest)} drinks, expected at least {minimum}; stored rows kept')
    return list(newest.values()), {'source': len(drinks), 'skipped': skipped, 'olderSurvey': len(drinks) - skipped - len(newest)}


def run(args, key, get=http_json):
    failed, parent = [], str(uuid.uuid4())
    for slug in args.brands.split(',') if args.brands else BRANDS:
        try:
            rows, counts = brand_rows(slug, fetch_brand(BRANDS[slug][1], key, get), today())
            if not args.dry_run:
                result = get(args.base_url.rstrip('/') + '/internal/ranking/cafe/drinks/bulk', {'drinks': rows, 'parentRunId': parent})
                if not result.get('success'):
                    raise RuntimeError('internal api rejected the brand')
            print(f"{slug}: {'dry_run' if args.dry_run else 'replaced'} {len(rows)} {counts} {dict(Counter(row['caffeineStatus'] for row in rows))}", flush=True)
        except Exception as error:
            failed.append(slug)
            print(f'{slug}: failed {type(error).__name__}: {error}', flush=True)
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', default=os.environ.get('RANKING_API', 'http://content:8097'))
    parser.add_argument('--brands', help='comma-separated slugs; default all')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    key = os.environ.get('SOHO_API_KEY')
    if not key:
        raise SystemExit('SOHO_API_KEY is required')
    if run(args, key):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
