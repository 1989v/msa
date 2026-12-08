"""Exact native-milk evidence from bounded, reviewed first-party product pages.

No nutrition writes and no name-based milk inference. Every positive requires a
product-local description and a freshly parsed serving matching the catalogue.
"""
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit, parse_qs
from html import escape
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


def _structured_claims(spec, html):
    """Bind descriptions to the same structured product as the parsed nutrition."""
    url, brand = spec['sourceUrl'], spec['brandSlug']
    query = parse_qs(urlsplit(url).query)
    if brand == 'starbucks':
        graphs = []
        for text in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S | re.I):
            graphs.extend(json.loads(text).get('@graph', []))
        if len(graphs) > 50:
            return []
        code = query.get('product_cd', [None])[0]
        products = [p for p in graphs if p.get('@type') == 'Product' and p.get('category') == '음료' and p.get('sku') == code and p.get('url') == url and p.get('@id') == url + '#product' and p.get('name') in spec['menus']]
        if len(products) != 1:
            return []
        product = products[0]
        descriptions = [product.get('description', '')] + [p.get('description', '') for p in graphs if p.get('@type') == 'WebPage' and p.get('url') == url and p.get('mainEntity', {}).get('@id') == product['@id']]
        quote = next((q for q in descriptions if spec['descriptionContains'] in q and len(q) <= 1000), None)
        if not quote:
            return []
        # Restrict the nutrition parser to this exact product, retaining the page's size selector/table.
        scoped = re.sub(r'<script[^>]*type="application/ld\+json"[^>]*>.*?</script>', '', html, flags=re.S | re.I)
        scoped += '<script type="application/ld+json">' + json.dumps({'@graph': [product]}) + '</script>'
        return [(r, quote) for r in a._starbucks_detail(scoped, url)]
    if brand == 'dunkin':
        detail = a._inertia(html).get('productCategory', {}).get('data', {})
        if str(detail.get('id')) != query.get('id', [None])[0] or str(detail.get('dd_product_cat1_id')) != query.get('cat', [None])[0] or str(detail.get('dd_product_cat2_id')) != query.get('sub', [None])[0]:
            return []
        if len(detail.get('PRODUCTS', [])) > 50:
            return []
        claims = []
        for item in detail.get('PRODUCTS', []):
            quote = item.get('EXPLAIN') or ''
            title = item.get('TITLE')
            if title not in spec['menus'] or spec['descriptionContains'] not in quote or len(quote) > 1000:
                continue
            # Parse each variant independently; a sibling's oat description grants nothing.
            scoped = '<div data-page="' + escape(json.dumps({'props': {'productCategory': {'data': {'PRODUCTS': [item]}}}}), quote=True) + '"></div>'
            claims.extend((r, quote) for r in a._parse(brand, scoped, url))
        return claims
    return []


def _serving_mass(value):
    value = value or ''
    hit = re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)g', value) or re.fullmatch(r'1회\s*제공량\(g\)\s*([0-9]+(?:\.[0-9]+)?)', value)
    return Decimal(hit[1]) if hit else None


def _venti_variants(html, url):
    rows = a._parse('theventi', html, url)
    root = b.Tree(html).root
    panels = root.find(cls='pop-menu')
    tables = root.find('table')
    if len(panels) != 1 or len(tables) != 1 or tables[0] not in panels[0].find('table'):
        return []
    if len([tr for tr in tables[0].find('tr') if tr.find('td')]) != 1:
        return []
    for row in rows:
        for tr in [tr for table in tables for tr in table.find('tr')]:
            cells = tr.find('td')
            if len(cells) != 8:
                continue
            sugar = re.fullmatch(r'([0-9.]+)\s*\(\1g\)', cells[2].text())
            if sugar:
                row['sugarG'] = float(sugar[1])
            if 'Hot' not in cells[1].text() or 'Iced' not in cells[1].text():
                continue
            variants = []
            for temp, token in [('HOT', 'HOT'), ('ICE', 'ICED')]:
                fresh = dict(row, temperature=temp)
                for field, index in [('kcal', 1), ('sugarG', 2), ('caffeineMg', 6)]:
                    text = cells[index].text()
                    match = re.search(r'(?:^|/\s*)([0-9.]+)(?:\s*\([0-9.]+%\))?\s*\(' + token + r'\)', text, re.I)
                    shared = re.fullmatch(r'([0-9.]+)\s*\(HOT / ICED\)(?:\s*\(고카페인\))?', text)
                    if not match and not shared:
                        break
                    fresh[field] = float((match or shared)[1])
                else:
                    fresh['caffeineStatus'] = 'DISCLOSED' if fresh['caffeineMg'] > 0 else 'ZERO'
                    variants.append(fresh)
            if len(variants) == 2:
                return variants
    return rows


def parse_source(spec, html, previous, checked):
    brand, url = spec['brandSlug'], spec['sourceUrl']
    root = b.Tree(html).root
    blocks = [(n, title) for n, title in _blocks(brand, root) if title in spec['menus']]
    structured = _structured_claims(spec, html) if brand in ('starbucks', 'dunkin') else []
    if brand in ('starbucks', 'dunkin'):
        parsed = [r for r, _ in structured]
    elif brand == 'theventi':
        parsed = _venti_variants(html, url)
    elif brand in a.BRANDS:
        parsed = a._parse(brand, html, url)
    else:
        parsed = b.PARSERS[brand](brand, root, url)[0]
    if brand == 'coffeebean':
        for row in parsed:
            label = row['menuName'] + ' ' + re.sub(r'cold\s+brew', '', row.get('menuNameEn') or '', flags=re.I)
            row['temperature'] = b._temp(label)
    if structured:
        blocks = [(b.Tree('<div><p>' + escape(quote) + '</p></div>').root.find('div')[0], row['menuName']) for row, quote in structured]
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
            if brand == 'dunkin':
                mass = _serving_mass(old.get('servingBasis'))
                matches = [r for r in matches if mass is not None and _serving_mass(r.get('servingBasis')) == mass]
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
    parser.add_argument('--brands', default='theventi,mega,paik,coffeebean,coffeebanhada,starbucks,dunkin')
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
