"""Exact native-milk evidence from bounded, reviewed first-party product pages.

No nutrition writes and no name-based milk inference. Every positive requires a
product-local description and a freshly parsed serving matching the catalogue.
"""
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import re
from . import cafe_brands_a as a, cafe_brands_b as b

MANIFEST = Path(__file__).with_name('data') / 'cafe_native_sources.json'
FIELDS = ('temperature', 'sizeLabel', 'volumeMl', 'kcal', 'sugarG', 'caffeineMg', 'caffeineStatus')
NUMBERS = {'volumeMl', 'kcal', 'sugarG', 'caffeineMg'}


def _equal(field, left, right):
    if left is None or right is None:
        return left == right
    return Decimal(str(left)) == Decimal(str(right)) if field in NUMBERS else left == right


def _blocks(brand, root):
    if brand == 'mega':
        return [(n, b._first(n, cls='cont_text_title').text()) for n in root.find(cls='inner_modal')]
    if brand == 'paik':
        return [(n, b._first(n, 'h3').text()) for n in root.find(cls='hover')]
    if brand == 'theventi':
        return [(n, b._first(n, 'p', 'tit').text()) for n in root.find(cls='pop-menu')]
    if brand == 'coffeebean':
        return [(n, b._first(n, cls='kor').text()) for ul in root.find('ul', 'menu_list') for n in ul.children if isinstance(n, b.Node) and n.tag == 'li']
    if brand == 'coffeebanhada':
        return [(n, b._first(n, cls='menu_title').own()) for n in root.find(cls='menu_info_right')]
    return []


def parse_source(spec, html, previous, checked):
    brand, url = spec['brandSlug'], spec['sourceUrl']
    root = b.Tree(html).root
    blocks = [(n, title) for n, title in _blocks(brand, root) if title in spec['menus']]
    parsed = a._parse(brand, html, url) if brand in a.BRANDS else b.PARSERS[brand](brand, root, url)[0]
    if brand == 'coffeebean':
        for row in parsed:
            label = row['menuName'] + ' ' + re.sub(r'cold\s+brew', '', row.get('menuNameEn') or '', flags=re.I)
            row['temperature'] = b._temp(label)
    evidence = []
    for block, title in blocks:
        # Only description elements; the title or an adjacent product cannot prove milk ingredients.
        descriptions = block.find(cls='menu_sub') if brand == 'coffeebanhada' else block.find('dd') if brand == 'coffeebean' else block.find('div', 'txt') if brand == 'theventi' else block.find(cls='cont_text') if brand == 'mega' else block.find('p')
        quote = next((n.text() for n in descriptions if spec['descriptionContains'] in n.text() and len(n.text()) <= 1000), None)
        if not quote:
            continue
        for old in previous:
            if old.get('brandSlug') != brand or old.get('sourceUrl') != url or old.get('menuName') != title or not old.get('drinkKey'):
                continue
            if (old.get('milkOptions') or {}).get('status') == 'verified':
                continue
            matches = [r for r in parsed if r.get('menuName') == title and all(_equal(f, old.get(f), r.get(f)) for f in FIELDS)]
            if len(matches) != 1:
                continue
            evidence.append(dict(drinkKey=old['drinkKey'], sourceUrl=url, checkedAt=checked,
                                 status='native', options=[], nativeMilk=spec['nativeMilk'], quote=quote,
                                 scope='recipe', **{f: old.get(f) for f in FIELDS}))
    return evidence


def collect(brand, fetch, previous):
    checked = datetime.now(ZoneInfo('Asia/Seoul')).date().isoformat()
    milk, observations = [], []
    specs = [s for s in json.loads(MANIFEST.read_text()) if s['brandSlug'] == brand]
    for spec in specs:
        try:
            body = fetch(spec['sourceUrl'])
            html = b._decode(body)
            found = parse_source(spec, html, previous, checked)
            milk.extend(found)
            observations.append(dict(kind='native-product-check', sourceUrl=spec['sourceUrl'], checkedAt=checked,
                                     sha256=hashlib.sha256(body if isinstance(body, bytes) else body.encode()).hexdigest(),
                                     matchedRecipes=len(found)))
        except Exception as error:
            observations.append(dict(kind='native-product-check-failed', sourceUrl=spec['sourceUrl'], checkedAt=checked, error=type(error).__name__))
    return dict(rows=[], milk=list({e['drinkKey']: e for e in milk}.values()), observations=observations,
                status='partial' if specs else 'unknown', details=dict(menuStatus='unknown', milkStatus='partial' if specs else 'unknown', evidenceOnly=True))


def main():
    """Read-only scoped staging; output is reviewable incremental API bodies, never published."""
    import argparse
    from .cafe_refresh import Fetcher, collect_brand, normalize_result, registry, write_report
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalogue', required=True, help='JSON list of full recipe responses or query-to-list map')
    parser.add_argument('--report', required=True)
    parser.add_argument('--brands', default='theventi,mega,paik,coffeebean,coffeebanhada')
    args = parser.parse_args()
    data = json.loads(Path(args.catalogue).read_text())
    rows = [r for group in data.values() for r in group] if isinstance(data, dict) else data
    rows = list({r['drinkKey']: r for r in rows}.values())
    configs = registry()
    fetcher = Fetcher(max_requests=20)
    checked = datetime.now(ZoneInfo('Asia/Seoul')).strftime('%Y%m%dT%H%M%S')
    report = {}
    for brand in args.brands.split(','):
        result = collect_brand('src.cafe_native', brand, configs[brand][1], rows, fetcher, 120)
        report[brand] = normalize_result('native-' + checked, brand, result)
        write_report(args.report, report)
        print(brand, 'native recipes:', len(report[brand]['milk']), flush=True)


if __name__ == '__main__':
    main()
