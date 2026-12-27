"""Conservative official HTML collectors for the remaining cafe brands.

No menu IDs are guessed. Unknown layouts produce dated review observations;
absence of milk wording never means substitution is unavailable.
"""
from datetime import date
import base64
from hashlib import sha256
from html.parser import HTMLParser
import json
import re
import unicodedata
from urllib.parse import urljoin, urlsplit, urlencode


def _config(host, paths, name):
    return {'hosts': [host], 'seeds': ['https://' + host + p for p in paths], 'name': name}


BRANDS = {
    'gongcha': _config('www.gong-cha.co.kr', ['/brand/menu/product_nutrition?category=001001'], '공차'),
    'paulbassett': _config('www.baristapaulbassett.co.kr', ['/menu/List.pb?cid1=A', '/menu/List.pb?cid1=B'], '폴바셋'),
    'hollys': _config('www.hollys.co.kr', ['/menu/' + p + '.do' for p in ('espresso', 'signature', 'hollyccino', 'juice', 'tea')], '할리스'),
    'pascucci': _config('www.pascucci.co.kr', ['/product/productList.asp?typeCode=' + c for c in ('00100010', '00100020', '00100030', '00100040', '00200010', '00200020', '00200030', '00200050')], '파스쿠찌'),
    'mammoth': _config('www.mmthcoffee.com', ['/sub/menu/list_coffee.php'], '매머드커피'),
    'mammothexpress': _config('www.mmthcoffee.com', ['/sub/menu/list.html'], '매머드익스프레스'),
    'coffeebean': _config('www.coffeebeankorea.com', ['/menu/list.asp?category=' + c for c in ('32', '13', '14', '18', '17', '12', '11', '24')], '커피빈'),
    'dalkomm': _config('www.dalkomm.com', ['/menu?dalMenu=' + c for c in ('3', '10', '2', '5', '4', '11', '6')], '달콤커피'),
    'coffeebanhada': _config('coffeebanhada.com', ['/main/menu/list.php?page_type=' + c for c in ('1', '3', '2', '6', '4')], '커피에반하다'),
    'yogerpresso': _config('www.yogerpresso.co.kr', ['/menu/menu.html?cateno=' + c for c in ('1', '34', '2', '36', '35')], '요거프레소'),
    'coffeebay': _config('www.coffeebay.com', ['/menu/coffeebay'], '커피베이'),
    'tomntoms': _config('www.tomntoms.com', ['/menu/drink'], '탐앤탐스'),
    'baekeok': _config('10billioncoffee.co.kr', ['/menu/ajax/list?menu_category=' + c + '&page=1' for c in ('coffee', 'decaf', 'latte', 'juice_ade', 'smoothie', 'tea')], '백억커피'),
}
# The API origin is followed only when the current official menu bundles still
# advertise it. Listing it here permits the transport's origin/robots checks.
BRANDS['coffeebay']['hosts'].append('brain.stg.togi.sh')
for _slug in ('mammoth', 'mammothexpress'):
    BRANDS[_slug]['hosts'].append('mmthcoffee.com')
    BRANDS[_slug]['milkSources'] = ['https://mmthcoffee.com/sub/event/view.html?gallerySeq=147']
BRANDS['paulbassett']['milkSources'] = ['https://www.baristapaulbassett.co.kr/contactus/FaqView.pb?referType=L&seq=341']


class Node:
    def __init__(self, tag='', attrs=(), parent=None):
        self.tag, self.attrs, self.parent, self.children = tag, dict(attrs), parent, []

    def text(self):
        if self.tag in ('script', 'style'):
            return ''
        return re.sub(r'\s+', ' ', ''.join(c.text() if isinstance(c, Node) else c for c in self.children)).strip()

    def own(self):
        return re.sub(r'\s+', ' ', ''.join(c for c in self.children if isinstance(c, str))).strip()

    def find(self, tag=None, cls=None, ident=None):
        return [n for n in self.walk() if (tag is None or n.tag == tag) and (cls is None or cls in n.attrs.get('class', '').split()) and (ident is None or n.attrs.get('id') == ident)]

    def walk(self):
        for c in self.children:
            if isinstance(c, Node):
                yield c
                yield from c.walk()


class Tree(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = Node()
        self.current = self.root
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.current)
        self.current.children.append(n)
        if tag in ('br', 'hr'):
            self.current.children.append(' ')
        elif tag not in ('img', 'meta', 'link', 'input', 'source', 'wbr', 'area', 'base', 'embed', 'param', 'col'):
            self.current = n

    def handle_endtag(self, tag):
        n = self.current
        while n.parent:
            if n.tag == tag:
                self.current = n.parent
                return
            n = n.parent

    def handle_data(self, data):
        self.current.children.append(data)


def _first(root, tag=None, cls=None, ident=None):
    return next(iter(root.find(tag, cls, ident)), Node())


def _decode(body):
    if isinstance(body, str):
        return body
    try:
        return body.decode('utf-8-sig')
    except UnicodeDecodeError:
        return body.decode('cp949', errors='replace')


def _number(value):
    """Only an exact scalar, optionally followed by its unit/% annotation."""
    s = re.sub(r'\([^)]*%[^)]*\)', '', value).strip()
    s = re.sub(r'/\s*\d+(?:\.\d+)?\s*%\s*$', '', s)
    m = re.fullmatch(r'([\d,]+(?:\.\d+)?)\s*(?:kcal|Kcal|KCAL|mg|g|ml)?', s)
    return float(m[1].replace(',', '')) if m else None


def _temp(text):
    if re.search(r'\b(?:ICED?|COLD)\b|아이스', text, re.I):
        return 'ICE'
    if re.search(r'\bHOT\b|\bHot Only\b', text, re.I):
        return 'HOT'
    return None


FIELDS = [('카페인', 'caffeineMg', 'mg'), ('포화지방', 'satFatG', 'g'), ('탄수화물', 'carbsG', 'g'), ('단백질', 'proteinG', 'g'), ('나트륨', 'sodiumMg', 'mg'), ('당류', 'sugarG', 'g'), ('당', 'sugarG', 'g'), ('열량', 'kcal', 'kcal'), ('칼로리', 'kcal', 'kcal'), ('kcal', 'kcal', 'kcal')]


def _row(brand, name, raw, url, temp=None, size=None, volume=None, basis=None, english=None, category=None, allergens=None):
    if not name or not any(any(label in k.lower() for label, _, _ in FIELDS) for k in raw):
        return None
    fields = {}
    for key, value in raw.items():
        for label, target, unit in FIELDS:
            if label in key.lower():
                # A unit must be present in header/value, except exact zero.
                normalized = (key + value).lower()
                number = _number(value)
                if number == 0 or unit in normalized:
                    fields[target] = number
                else:
                    fields[target] = None
                break
    caffeine = fields.get('caffeineMg')
    caffeine_raw = next((v for k, v in raw.items() if '카페인' in k), '')
    status = 'DECAF' if re.search(r'디카페인|decaf', name + ' ' + (category or ''), re.I) else ('ZERO' if caffeine == 0 else 'DISCLOSED' if re.search(r'\d', caffeine_raw) else 'UNDISCLOSED')
    return dict(brandSlug=brand, brandName=BRANDS[brand]['name'], menuName=name, menuNameEn=english,
                sourceCategory=category, temperature=temp, sizeLabel=size, volumeMl=volume,
                servingBasis=basis, caffeineStatus=status, rawNutrition=raw,
                sourceUrl=url, checkedAt=date.today().isoformat(), allergens=allergens, **fields)


def _pairs(root):
    pairs = {}
    for n in root.find('li') + root.find('dl'):
        titles = n.find('span', 'tit') or n.find('dt')
        values = n.find('span', 'num') or n.find('dd')
        if titles and values:
            pairs[titles[0].text()] = values[0].text()
    return pairs


def _matrix(table):
    """Expand real HTML row/colspans, retaining source column alignment."""
    grid, spans = [], {}
    for tr in table.find('tr'):
        cells = [c for c in tr.children if isinstance(c, Node) and c.tag in ('td', 'th')]
        row, col = [], 0
        for cell in cells:
            while col in spans:
                value, left = spans.pop(col)
                row.append(value)
                if left > 1:
                    spans[col] = (value, left - 1)
                col += 1
            for _ in range(int(cell.attrs.get('colspan', 1))):
                value = cell.text()
                row.append(value)
                if int(cell.attrs.get('rowspan', 1)) > 1:
                    spans[col] = (value, int(cell.attrs['rowspan']) - 1)
                col += 1
        while col in spans:
            value, left = spans.pop(col)
            row.append(value)
            if left > 1:
                spans[col] = (value, left - 1)
            col += 1
        if row:
            grid.append(row)
    return grid


def _parse_paul(brand, root, url):
    title = _first(_first(root, cls='menuTit'), 'dt')
    name = title.own()
    english = _first(title, 'span').text() or None
    info = _first(root, 'ul', 'info').text()
    options = {o.attrs.get('value'): o.text() for o in _first(root, ident='pSize').find('option')}
    rows = []
    for value, size in options.items():
        block = _first(root, ident='pSize_' + value)
        raw = _pairs(block)
        serving = _first(block, cls='sizeMl')
        vol = _first(serving, 'span').text()
        if serving.text():
            raw[serving.own()] = vol
        row = _row(brand, name, raw, url, _temp(info), size, _number(vol) if '(ml)' in serving.own() else None, serving.text(), english)
        if row:
            rows.append(row)
    return rows, _first(root, cls='menuInfo')


def _paul_scope_review(root):
    title = _first(root, cls='menuTit')
    name = _first(title, 'dt').own()
    description = _first(title, 'dd').text()
    if re.search(r'아이스크림\s*디저트', description) and not re.search(r'라떼|음료|프라페|쉐이크', name + description):
        return dict(kind='non-beverage-excluded', quote=description, menuName=name,
                    details='Official product-local description explicitly identifies an ice-cream dessert.')
    return None


def _parse_gong(brand, root, url):
    rows = []
    for table in root.find('table'):
        grid = _matrix(table)
        if not grid or grid[0][:3] != ['메뉴명', '구분', '사이즈']:
            continue
        headers = grid[0]
        for cells in grid[1:]:
            if len(cells) != len(headers):
                continue
            raw = dict(zip(headers[3:], cells[3:]))
            row = _row(brand, cells[0], raw, url, _temp(cells[1]), cells[2], _number(cells[3]), cells[3])
            if row:
                rows.append(row)
    return rows, root


def _parse_hollys(brand, root, url):
    rows = []
    for block in root.find('div', 'menu_info02'):
        grid = _matrix(_first(block, 'table'))
        if not grid:
            continue
        name = _first(block, 'caption').text()
        if re.search(r'빙수|아포가토', name):
            continue
        basis = _first(block, cls='ft16B').text()
        # Parenthetical alternative sizes are not additional nutrition variants.
        primary = basis.split('기준')[0]
        size = re.search(r'\b(Regular|Grande|Venti|Solo)\b', primary)
        vol = re.search(r'([\d.]+)\s*ml', primary)
        for cells in grid[1:]:
            if len(cells) != len(grid[0]):
                continue
            row = _row(brand, name, dict(zip(grid[0][1:], cells[1:])), url, _temp(cells[0]), size[1] if size else None, float(vol[1]) if vol else None, basis, allergens=_first(block, cls='allergy_item').text() or None)
            if row:
                rows.append(row)
    return rows, root


def _parse_columns(brand, root, url):
    """Mammoth and Banhada publish one nutrition column per real variant."""
    banhada = brand == 'coffeebanhada'
    title = _first(root, cls='menu_title') if banhada else _first(_first(root, cls='i_tit'), 'strong')
    name = title.own() if banhada else title.text()
    english = _first(title, 'span').text() if banhada else _first(root, 'li', 'eng').text()
    rows = []
    for table in root.find('table'):
        grid = _matrix(table)
        if not grid or not any('카페인' in r[0] or '열량' in r[0] or '칼로리' in r[0] for r in grid[1:]):
            continue
        for i, head in enumerate(grid[0][1:], 1):
            raw = {r[0]: r[i] for r in grid[1:] if len(r) > i}
            if not head or all(v in ('', '-') for v in raw.values()):
                continue
            if banhada:
                size_match = re.match(r'([^\d]+?)\s*(\d+(?:\.\d+)?)ml', head)
                size = size_match[1].strip() if size_match else None
                vol = float(size_match[2]) if size_match else None
                temp = _temp(grid[0][0])
            else:
                size_match = re.search(r'(\d+(?:\.\d+)?oz)', head)
                size, vol, temp = size_match[1] if size_match else None, None, _temp(head)
            row = _row(brand, name, raw, url, temp, size, vol, head, english or None)
            if row:
                rows.append(row)
    return rows, _first(root, cls='menu_info_right') if banhada else _first(root, cls='info_wrap')


def _banhada_scope_review(root):
    """Ice-cream names inside the milk-base category need product evidence."""
    title = _first(root, cls='menu_title')
    name = title.own()
    english = _first(title, 'span').text()
    description = _first(root, cls='menu_sub').text()
    if not (name.endswith('아이스크림') and re.search(r'\bIce Cream$', english, re.I)):
        return None
    # The broad milk-base category also contains standalone soft-serve. Only
    # explicit dessert wording proves exclusion; shake wording is a conflict
    # with the title and is retained for human review, not called a dessert.
    if '디저트' in description and not re.search(r'쉐이크|라떼|음료', description):
        return dict(kind='non-beverage-excluded', quote=description,
                    details='Official milk-base listing includes an explicitly described soft-serve dessert.')
    if re.search(r'쉐이크|라떼|음료', description):
        return dict(kind='beverage-scope-review', quote=description,
                    details='Official Ice Cream title conflicts with beverage description; withheld pending classification review.')
    return None


def _parse_bean(brand, root, url):
    rows = []
    for card in _first(root, 'ul', 'menu_list').find('li'):
        name = _first(card, cls='kor').text()
        raw = {}
        for dl in _first(card, cls='info').find('dl'):
            raw[_first(dl, 'dd').text()] = _first(dl, 'dt').text()
        row = _row(brand, name, raw, url, _temp(name + ' ' + _first(card, cls='eng').text()), english=_first(card, cls='eng').text() or None)
        if row:
            rows.append(row)
    return rows, root


def _parse_yoger(brand, root, url):
    block = _first(root, cls='txt-bx')
    name = _first(block, cls='tit').text()
    raw = {_first(dl, 'dt').text(): _first(dl, 'dd').text() for dl in _first(block, cls='noti-des').find('dl')}
    basis = raw.get('1회 제공량', '')
    vol = _number(basis) if 'ml' in basis else None
    size = re.search(r'\((R|L)\)', name)
    row = _row(brand, name, raw, url, _temp(name), size[1] if size else None, vol, basis or None)
    return [row] if row else [], block


def _nutrition_text(text):
    raw = {}
    pattern = r'((?:1회\s*)?제공량(?:\s*\(ml\))?|열량|칼로리|당류|단백질|포화지방|나트륨|카페인|탄수화물)\s*[:：]?\s*([\d,.]+(?:\s*\([^)]*%\))?\s*(?:kcal|Kcal|mg|ml|g))'
    for m in re.finditer(pattern, text, re.I):
        raw[m[1]] = m[2]
    header_units = r'((?:1회\s*)?제공량|열량|칼로리|당류|단백질|포화지방|나트륨|카페인|탄수화물)\s*\((ml|g|mg|kcal)\)\s*[:：]?\s*([\d.,-]+(?:\([^)]*%\))?)'
    for m in re.finditer(header_units, text, re.I):
        raw[m[1] + '(' + m[2] + ')'] = m[3]
    if not any(k.startswith(('열량', '칼로리')) for k in raw):
        kcal = re.search(r'([\d,.]+\s*kcal)', text, re.I)
        if kcal:
            raw['kcal'] = kcal[1]
    return raw


def _parse_dalkomm(brand, root, url):
    rows = []
    for block in root.find(cls='hover-info'):
        name = _first(block.parent, cls='title').text() if block.parent else ''
        if re.search(r'빙수', name):
            continue
        for spec in block.find('ul', 'spec'):
            text = spec.text()
            parts = re.split(r'\[Size\s*:\s*([^]]+)\]', text, flags=re.I)
            variants = [(None, text)] if len(parts) == 1 else list(zip(parts[1::2], parts[2::2]))
            for size, segment in variants:
                raw = _nutrition_text(segment)
                raw['영양 원문'] = segment
                serving = next((v for k, v in raw.items() if '제공량' in k), None)
                row = _row(brand, name, raw, url, _temp(_first(block.parent, cls='option').text()), size, _number(serving) if serving and 'ml' in serving else None, serving,
                           english=_first(block, cls='en-title').text() or None)
                if row:
                    rows.append(row)
    return rows, root


def _parse_pascucci(brand, root, url, html):
    name = _first(_first(root, 'h1'), 'strong').text()
    if '아포가' in name:
        return [], root
    options = _first(root, ident='sizeGubun').find('option')
    groups = []
    if options:
        for option in options:
            code = option.attrs.get('value', '')
            # Extract literal HTML fragments from the matching public JS branch;
            # never execute JavaScript and never read commented volume examples.
            m = re.search(r'val\(\)\s*==\s*["\']' + re.escape(code) + r'["\']\)\s*\{(.*?)(?=\}\s*(?:else|\))|$)', html, re.S)
            if not m:
                continue
            fragments = re.findall(r'"([^"\n]*)"', m[1])
            groups.append((option.text(), Tree(''.join(fragments)).root))
    else:
        groups = [(None, _first(root, cls='nutri'))]
    prices = {}
    for span in _first(root, cls='sizeInfo').find('span'):
        m = re.fullmatch(r'(.+?)\s+([\d,]+)원', span.text())
        if m:
            prices[m[1]] = int(m[2].replace(',', ''))
    rows = []
    for size, group in groups:
        raw = {_first(li, 'span').text(): _first(li, 'p').text() for li in group.find('li') if li.find('p') and li.find('span')}
        basis = raw.get('총 내용량')
        row = _row(brand, name, raw, url, 'HOT' if 'typeCode=00100020' in url else 'ICE' if 'typeCode=00100030' in url else _temp(name), size, None, basis,
                   allergens=raw.get('알러지 유발성분'))
        if row:
            if size in prices:
                row['priceKrw'] = prices[size]
            rows.append(row)
    return rows, _first(root, cls='productDetail')


def _bay_nonbeverage(item):
    """The coffee category contains an explicitly eaten ice-cream affogato."""
    return bool(re.fullmatch(r'아포가[토또]', item.get('name', ''))
                and re.search(r'아이스크림에\s*에스프레소를\s*부어\s*먹', item.get('description', '')))


def _parse_bay(brand, body, url):
    payload = json.loads(body)
    rows = []
    for item in payload.get('content', []):
        if item.get('subcategory') in ('디저트', '베이커리', 'MD') or _bay_nonbeverage(item) or not item.get('nutrition'):
            continue
        name, text = item.get('name', ''), item['nutrition']
        raw = _nutrition_text(text)
        raw['nutrition (원문)'] = text
        serving_item = next(((k, v) for k, v in raw.items() if '제공량' in k), None)
        serving = (' '.join(serving_item) if '(' in serving_item[0] else serving_item[1]) if serving_item else None
        volume = _number(serving_item[1]) if serving_item and 'ml' in ''.join(serving_item) else None
        temps = ['HOT', 'ICE'] if re.search(r'HOT/ICE', name, re.I) else [_temp(name)]
        for temp in temps:
            row = _row(brand, name, raw, url, temp, None, volume, serving,
                       item.get('englishName'), item.get('subcategory'))
            if row:
                rows.append(row)
    return rows, Tree('').root


def _tomntoms_raw(item):
    """Keep the labels as published, adding a unit only where a sibling label states it."""
    units = {'1회 제공량': 'ml', '열량': 'kcal', '탄수화물': 'g', '당류': 'g', '단백질': 'g', '지방': 'g', '카페인': 'mg',
             '포화지방산': 'g', '트랜스지방산': 'g', '콜레스테롤': 'mg', '나트륨': 'mg'}
    raw = {}
    for entry in item.get('nutritional_ingredients') or []:
        label = re.sub(r'\[.*', '', entry.get('name') or '').strip()
        # Rest-area stores have their own recipe in parentheses; the leading value is the regular menu.
        value = re.sub(r'\(휴게소[^)]*\)', '', entry.get('amount') or '').strip()
        if label in units:
            raw[label] = value if not value or re.search(r'[a-z]$', value, re.I) or value == '-' else value + units[label]
    return raw


def _consistent(row):
    """Reject published rows whose own numbers contradict each other."""
    kcal, sugar, carbs, protein, fat = (row.get(k) for k in ('kcal', 'sugarG', 'carbsG', 'proteinG', 'fatG'))
    if sugar is not None and carbs is not None and sugar > carbs + 1:
        return False
    if kcal is not None and sugar is not None and sugar * 4 > kcal * 1.15 + 5:
        return False
    if None in (kcal, carbs) or kcal < 50:
        return True
    return kcal <= 2 * (carbs * 4 + (protein or 0) * 4 + (fat or 0) * 9)


def _parse_tomntoms(brand, items, url):
    """One recipe per item. Same-named items differ only by volume, so volume becomes their size."""
    rows = []
    for item in items:
        name, raw = re.sub(r'\s+', ' ', item.get('title') or '').strip(), _tomntoms_raw(item)
        serving = raw.get('1회 제공량') or None
        row = _row(brand, name, raw, url, _temp(name) or ('HOT' if name.startswith('핫 ') else None), None,
                   _number(serving) if serving and serving.endswith('ml') else None, serving,
                   (item.get('titleEn') or '').strip() or None, (item.get('category') or {}).get('name'),
                   item.get('allergy') or None)
        if row and any(row.get(k) is not None for k in ('kcal', 'sugarG', 'caffeineMg')):
            rows.append(dict(row, fatG=_number(raw.get('지방', ''))))
    for row in rows:
        volumes = {r['volumeMl'] for r in rows if r['menuName'] == row['menuName'] and r['temperature'] == row['temperature']}
        if len(volumes) > 1 and row['volumeMl']:
            row['sizeLabel'] = f"{row['volumeMl']:g}ml"
    return rows


def _tomntoms_items(fetch):
    """The public drink page loads this list; an empty page marks its end."""
    items = {}
    for page in range(1, 41):
        batch = json.loads(_decode(fetch(f'https://www.tomntoms.com/api/v1/menu/drink?page={page}&category=&search=')))['data']['elements']
        if not batch or all(item['id'] in items for item in batch):
            return list(items.values())
        items.update((item['id'], item) for item in batch)
    raise ValueError('Drink list did not end')


def _parse_baekeok(brand, root, url):
    modal = _first(root, cls='menu-modal-content')
    name = _first(modal, cls='title-ko').text()
    if not name:
        return [], root
    overview = {_first(n, 'dt').text(): _first(n, 'dd').text() for n in _first(modal, cls='menu-modal-overview-list').find(cls='list-item')}
    tabs = [n.text() for n in modal.find('button', 'slide-btn')]
    servings = [_first(n, 'dd').text() for n in modal.find('dl', 'detail-title')]
    tables = modal.find('dl', 'detail-list')
    if len(servings) != len(tables) or tabs and len(tabs) != len(tables):
        raise ValueError('Serving and nutrition tables do not match')
    rows = []
    for index, table in enumerate(tables):
        raw = {_first(n, 'dt').text(): _first(n, 'dd').text() for n in table.find(cls='list-item')}
        label = tabs[index] if tabs else overview.get('음료 및 사이즈 옵션', '')
        row = _row(brand, name, raw, 'https://10billioncoffee.co.kr/menu', _temp(label), None,
                   _number(servings[index]) if servings[index].endswith('ml') else None, servings[index] if servings[index] != '-' else None,
                   allergens=overview.get('알레르기 유발 성분'))
        if row and any(row.get(k) is not None for k in ('kcal', 'sugarG', 'caffeineMg')):
            rows.append(dict(row, fatG=_number(raw.get('지방 (g)', ''))))
    return rows, root


PARSERS = {'gongcha': _parse_gong, 'paulbassett': _parse_paul, 'hollys': _parse_hollys,
           'mammoth': _parse_columns, 'mammothexpress': _parse_columns, 'coffeebanhada': _parse_columns,
           'coffeebean': _parse_bean, 'yogerpresso': _parse_yoger, 'dalkomm': _parse_dalkomm, 'baekeok': _parse_baekeok}


def _links(brand, root, html, url):
    links = []
    if brand == 'baekeok':
        links += [urljoin(url, '/menu/ajax/detail/' + n.attrs['data-menu-idx']) for n in root.find('button', 'menu-post-btn')
                  if n.attrs.get('data-menu-idx', '').isdigit()]
        page = re.search(r'&page=(\d+)$', url)
        if page and root.find('button', 'menu-more-btn'):
            links.append(url[:page.start(1)] + str(int(page[1]) + 1))
    elif brand == 'paulbassett':
        links += [urljoin(url, '/menu/View.pb?dpid=' + i) for i in re.findall(r"goView\(['\"](PB\d+)['\"]\)", html)]
    elif brand in ('mammoth', 'mammothexpress'):
        # Only sections with beverage categories; whole menu also contains food.
        for block in root.find('ul'):
            parent_text = block.parent.text()[:100] if block.parent else ''
            if any(x in parent_text for x in ('푸드', 'RTD', 'MD')):
                continue
            for a in block.find('a'):
                m = re.search(r'goViewB\((\d+)\)', a.attrs.get('href', ''))
                if m and not re.search(r'원액|스틱커피|소금빵|아이스크림|쿠키|케이크|샌드위치|도넛|스콘|베이글|크로슈|빵|파운드|마카롱|병\)|텀블러|핫 컵', a.text()):
                    links.append(urljoin(url, '/sub/menu/list_coffee_view.php?menuSeq=' + m[1]))
    for a in root.find('a'):
        href = a.attrs.get('href', '')
        if brand == 'coffeebanhada' and re.search(r'view\.php\?m_idx=\d+', href):
            links.append(urljoin(url, href))
        elif brand == 'yogerpresso' and 'manu-pop.html?uid=' in href:
            links.append(urljoin(url, href))
        elif brand == 'coffeebean' and re.search(r'(?:list\.asp)?\?[^#]*page=\d+', href):
            links.append(urljoin(url, href))
    return list(dict.fromkeys(links))


MILKS = [('저지방', 'low-fat'), ('락토프리', 'lactose-free'), ('락토 프리', 'lactose-free'), ('두유', 'soy'), ('소이', 'soy'), ('아몬드', 'almond'), ('오트', 'oat'), ('귀리', 'oat')]


def _drink_key(row):
    """Match CafeDrinkKey.of: Java writeUTF (modified UTF-8), not UTF-8.

    Null temperature/size encode as empty strings. Supplementary characters
    encode as two UTF-16 surrogate code units, and NUL uses the two-byte form.
    """
    keys = ('brandSlug', 'menuName', 'temperature', 'sizeLabel', 'caffeineStatus')
    if not all(key in row for key in keys):
        raise ValueError('Incomplete cafe drink identity')
    if not row['brandSlug'] or not row['menuName'] or row['caffeineStatus'] not in ('DISCLOSED', 'UNDISCLOSED', 'ZERO', 'DECAF'):
        raise ValueError('Invalid cafe drink identity')
    payload = bytearray()
    for key in keys:
        value = row[key] if row[key] is not None else ''
        if not isinstance(value, str):
            raise ValueError('Cafe drink identity fields must be strings')
        utf16 = value.encode('utf-16-be', errors='surrogatepass')
        encoded = bytearray()
        for i in range(0, len(utf16), 2):
            code = int.from_bytes(utf16[i:i + 2], 'big')
            if 1 <= code <= 127:
                encoded.append(code)
            elif code <= 2047:
                encoded.extend((192 | (code >> 6), 128 | (code & 63)))
            else:
                encoded.extend((224 | (code >> 12), 128 | ((code >> 6) & 63), 128 | (code & 63)))
        if len(encoded) > 65535:
            raise ValueError('Cafe drink identity field exceeds writeUTF limit')
        payload.extend(len(encoded).to_bytes(2, 'big'))
        payload.extend(encoded)
    return 'v1_' + base64.urlsafe_b64encode(payload).decode('ascii').rstrip('=')


def _milk_evidence(block, url, variants, previous):
    records = []
    # The caller must supply a product-local subtree, never the document root.
    if block.parent is None:
        return records
    option_word = r'(?:저지방|락토\s?프리|두유|소이|아몬드|오트|귀리)'
    for n in sorted(block.walk(), key=lambda node: len(node.text())):
        if n.tag not in ('p', 'li', 'dd', 'div', 'span'):
            continue
        quote = n.text()
        unavailable = bool(re.fullmatch(r'(?:우유|밀크)\s*(?:선택\s*)?(?:변경|대체)\s*(?:불가|불가능)(?:합니다|입니다)?[.!]?', quote))
        if not quote or len(quote) > 300 or not (unavailable or any(k in quote for k, _ in MILKS)):
            continue
        # Any mixed/conditional restriction needs human interpretation. An oat
        # restriction cannot prove that all milk replacement is unavailable.
        if not unavailable and re.search(r'불가|불가능|안 됨|제외|일부|경우|한해|매장에 따라|휘핑|크림', quote):
            continue
        selected = ''
        choice = re.fullmatch(r'(?:우유|밀크)\s*선택\s*[:：]?\s*(.+)', quote)
        if choice:
            selected = choice[1]
        else:
            clauses = re.findall('(' + option_word + r'\s*(?:우유|밀크)?)(?:로|으로)\s*(?:변경|대체)(?:\s*가능)?', quote)
            selected = ' / '.join(clauses)
        options = list(dict.fromkeys(v for k, v in MILKS if k in selected))
        native = bool(choice and len(options) == 1 and not re.search(r'오리지널|일반|전지|저지방.*[/,]|[/,].*저지방', selected))
        if not options and not unavailable:
            continue
        emitted = set()
        for fresh in variants:
            old = next((p for p in previous if _identity(p) == _identity(fresh)
                        and (not p.get('brandSlug') or not fresh.get('brandSlug') or p['brandSlug'] == fresh['brandSlug'])), None)
            key = old.get('drinkKey') if old else None
            if not key:
                try:
                    key = _drink_key(fresh)
                except ValueError:
                    continue
            if key in emitted:
                continue
            emitted.add(key)
            records.append(dict(drinkKey=key, sourceUrl=url, checkedAt=date.today().isoformat(),
                                status='unavailable' if unavailable else 'native' if native else 'verified', options=[] if native or unavailable else options, nativeMilk=options[0] if native else None, quote=quote, scope='recipe',
                                temperature=fresh.get('temperature'), sizeLabel=fresh.get('sizeLabel'),
                                volumeMl=fresh.get('volumeMl'), kcal=fresh.get('kcal'), sugarG=fresh.get('sugarG'),
                                caffeineMg=fresh.get('caffeineMg'), caffeineStatus=fresh.get('caffeineStatus')))
        if records:
            break
    return records


def _brand_milk_evidence(brand, root, url):
    """Preserve stated scope and publication time without recipe promotion."""
    common = dict(sourceUrl=url, checkedAt=date.today().isoformat(), status='unknown', options=[])
    if brand == 'paulbassett':
        faq = _first(root, cls='faqView')
        question = _first(faq, cls='question').text()
        answer = _first(faq, cls='answer').text()
        # This FAQ deliberately limits its claim to selected Crown Order drinks.
        # Keep its descriptive milk name verbatim; do not infer lactose content.
        stated = ['오리지널우유', '저지방우유', '소화잘되는우유', '오트']
        if ('크라운오더' in question and '음료 옵션 변경' in question
                and all(word in answer for word in stated)
                and '일부음료에 한함' in answer and '변경이 가능합니다' in answer):
            return [dict(common, scope='brand', observedOptions=['low-fat', 'oat'],
                         sourceStatedMilkTypes=stated, sourcePublishedAt=None,
                         quote=answer.split('추가 문의')[0].removeprefix('A').strip(),
                         observedAvailability='brand-option-statement', coverage='crown-order-selected-drinks',
                         subjectBrandSlug='paulbassett',
                         details='The current official FAQ lists Crown Order milk choices for selected drinks only; recipe eligibility is not specified.')]
    if brand in ('mammoth', 'mammothexpress'):
        content = _first(root, cls='v_con')
        statements = [p.text() for p in content.find('p')]
        option_quote = next((q for q in statements if all(k in q for k in ('저지방', '두유', '아몬드', '오트'))), '')
        policy_quote = next((q for q in statements if '우유 변경 옵션' in q), '')
        published = next((li.text() for li in _first(root, cls='v_tit').find('li') if re.fullmatch(r'\d{4}-\d{2}-\d{2}', li.text())), None)
        if option_quote and policy_quote:
            return [dict(common, scope='brand', observedOptions=['low-fat', 'soy', 'almond', 'oat'],
                         quote=option_quote + ' ' + policy_quote, sourcePublishedAt=published,
                         observedAvailability='historical-campaign-statement', coverage='original-mammoth-brand-only',
                         subjectBrandSlug='mammoth', appliesToRequestedBrand=brand == 'mammoth',
                         details='A dated campaign states these brand options; current recipe eligibility and Express coverage remain unknown.')]
    return []


def _official_literal_rows(text):
    """Parse the locator's array of string-valued objects, never execute JS.

    Unknown syntax, duplicate keys, trailing code and malformed strings fail
    closed. The HTTP transport independently caps response bytes.
    """
    import ast
    token = re.compile(r"\s*(\[|\]|\{|\}|:|,|[A-Za-z_][A-Za-z_0-9]*|'(?:[^'\\\r\n]|\\(?:['\\/bfnrt]|u[0-9a-fA-F]{4}))*')")
    tokens, position = [], 0
    while position < len(text.rstrip()):
        match = token.match(text, position)
        if not match:
            raise ValueError('Unsupported official locator syntax')
        tokens.append(match[1])
        position = match.end()
    index = 0
    def consume(expected=None):
        nonlocal index
        if index >= len(tokens) or (expected is not None and tokens[index] != expected):
            raise ValueError('Malformed official locator response')
        value = tokens[index]
        index += 1
        return value
    consume('[')
    rows = []
    while index < len(tokens) and tokens[index] != ']':
        consume('{')
        row = {}
        while index < len(tokens) and tokens[index] != '}':
            key = consume()
            if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', key) or key in row:
                raise ValueError('Invalid official locator key')
            consume(':')
            value = consume()
            if not value.startswith("'"):
                raise ValueError('Non-string official locator value')
            row[key] = ast.literal_eval(value)
            if index < len(tokens) and tokens[index] == '}':
                break
            consume(',')
            if index < len(tokens) and tokens[index] == '}':
                raise ValueError('Trailing official locator field')
        consume('}')
        rows.append(row)
        if len(rows) > 1000:
            raise ValueError('Official locator row limit')
        if index < len(tokens) and tokens[index] == ']':
            break
        consume(',')
        if index < len(tokens) and tokens[index] == ']':
            raise ValueError('Trailing official locator row')
    consume(']')
    if index != len(tokens):
        raise ValueError('Trailing official locator code')
    return rows


def _collect_bean_stores(fetch):
    """Discover actual region/district lists rather than guessing store IDs.

    The locator caps broad queries at 70 rows and supplies no global total.
    Even all discovered district queries cannot establish national completeness.
    """
    origin = 'https://www.coffeebeankorea.com'
    locator = origin + '/store/app.asp'
    observations, positives, examined, without_soy = [], {}, set(), set()
    failures = 0
    pending = []
    store_cursor = None
    def read(url):
        body = fetch(url)
        html = _decode(body)
        observations.append(dict(kind='official-store-page', sourceUrl=url, checkedAt=date.today().isoformat(),
                                 sha256=sha256(body if isinstance(body, bytes) else body.encode()).hexdigest()))
        return html
    try:
        locator_html = read(locator)
        root = Tree(locator_html).root
        if not re.search(r"var\s+urlScript\s*=\s*['\"]https?://www\.coffeebeankorea\.com/store/store\.asp\?sNo=['\"]", locator_html):
            raise ValueError('Official per-store link template missing')
        if not any(urljoin(locator, n.attrs.get('src', '')) == origin + '/js/pages/store_pc.js' for n in root.find('script')):
            raise ValueError('Official locator script missing')
        script = read(origin + '/js/pages/store_pc.js')
        if not all(term in script for term in ('store_local_data.asp', 'store_data2.asp', 'StoreLocal2', 'StoreSoymilk', '두유')):
            raise ValueError('Official locator contract changed')
        regions_url = origin + '/store/store_local_data.asp'
        regions = _official_literal_rows(read(regions_url))
        # Discover every district list before rotating the leaf requests. This
        # preserves fair cursor coverage even when a run ends in a later region.
        for region in regions:
            name = region.get('StoreLocal', '')
            if not name or len(name) > 50:
                continue
            district_url = regions_url + '?' + urlencode({'storeLocal': name})
            districts = _official_literal_rows(read(district_url))
            for district in districts:
                local = district.get('StoreLocal', '')
                if local and len(local) <= 50:
                    pending.append(origin + '/store/store_data2.asp?' + urlencode({'StoreLocal': name, 'StoreLocal2': local}))
        pending = list(dict.fromkeys(pending))
        if not pending:
            raise ValueError('No official locator districts discovered')
        if hasattr(fetch, 'order_store_urls'):
            pending = fetch.order_store_urls(pending)
        elif hasattr(fetch, 'order_urls'):
            pending = fetch.order_urls(pending)
        while pending:
            url = pending.pop(0)
            store_cursor = url
            try:
                stores = _official_literal_rows(read(url))
            except Exception as exc:
                failures += 1
                observations.append(dict(kind='store-source-unavailable', sourceUrl=url, checkedAt=date.today().isoformat(),
                                         details=type(exc).__name__ + ': ' + str(exc)[:200]))
                if any(limit in str(exc).lower() for limit in ('budget_exhausted', 'bytes_exhausted', 'host_rate_deadline', 'host_wait_deadline')):
                    break
                continue
            valid = 0
            for store in stores:
                ident, name = store.get('StoreNo', ''), store.get('StoreName', '')
                if not re.fullmatch(r'\d{1,10}', ident) or not (1 <= len(name) <= 100) or any(ord(c) < 32 for c in name):
                    continue
                valid += 1
                examined.add(ident)
                if store.get('StoreSoymilk') == '0':
                    without_soy.add(ident)
                    positives.pop(ident, None)
                if store.get('StoreSoymilk') == '1' and ident not in without_soy:
                    positives.setdefault(ident, dict(sourceUrl=url, sourceListingUrl=url, checkedAt=date.today().isoformat(),
                        storeUrl=origin + '/store/store.asp?' + urlencode({'sNo': ident}),
                        status='unknown', options=[], scope='store', observedOptions=['soy'], quote='StoreSoymilk: 1 (두유)',
                        storeId=ident, storeName=name, subjectBrandSlug='coffeebean',
                        observedAvailability='listed-at-store', coverage='discovered-official-store-listings',
                        details='The official locator lists soy service at this store; recipe eligibility and national completeness are unknown.'))
            observations.append(dict(kind='official-store-listing', sourceUrl=url, checkedAt=date.today().isoformat(),
                                     listedStores=len(stores), validStores=valid, coverage='partial-official-listings'))
    except Exception as exc:
        failures += 1
        observations.append(dict(kind='store-source-unavailable', sourceUrl=locals().get('url', locator), checkedAt=date.today().isoformat(),
                                 details=type(exc).__name__ + ': ' + str(exc)[:200]))
    summary = dict(storeListingsExamined=sum(o['kind'] == 'official-store-listing' for o in observations),
                   storesExamined=len(examined), storesConfirmed=len(positives), storePendingPages=len(pending),
                   storeSourceFailures=failures, storeCursor=store_cursor, storeCoverage='partial-official-listings', storesWithoutSoy=sorted(without_soy))
    observations.append(dict(kind='official-store-coverage', sourceUrl=locator, checkedAt=date.today().isoformat(), **summary))
    return list(positives.values()), observations, summary


def _normalized_name(name):
    return re.sub(r'\s+', '', unicodedata.normalize('NFC', name or '')).casefold()


def _identity(row):
    return tuple(row.get(k) for k in ('menuName', 'temperature', 'sizeLabel', 'caffeineStatus'))


def collect(brand, fetch, previous):
    """Return fresh rows plus separate, auditable menu/milk observations."""
    config = BRANDS[brand]
    pending = [(u, None, None) for u in config['seeds']] + [(u, None, 'brand-milk') for u in config.get('milkSources', [])]
    seen, rows, milk, observations = set(), [], [], []
    prior = {_identity(p): p for p in previous if p.get('brandSlug') == brand}
    failed = 0
    store_details = {}
    if brand == 'coffeebean':
        store_milk, store_observations, store_details = _collect_bean_stores(fetch)
        milk.extend(store_milk)
        observations.extend(store_observations)
    while pending:
        url, post_data, purpose = pending.pop(0)
        request_key = (url, post_data)
        if request_key in seen:
            continue
        seen.add(request_key)
        try:
            if brand == 'tomntoms':
                items = _tomntoms_items(fetch)
                body = json.dumps(items, ensure_ascii=False)
            else:
                body = fetch(url, data=post_data, headers={'Content-Type': 'application/x-www-form-urlencoded'}) if post_data else fetch(url)
            html = _decode(body)
            root = Tree('' if brand == 'tomntoms' or purpose == 'public-menu-script' or '/homepage-menus?' in url else html).root
            parser = PARSERS.get(brand)
            parsed, block = parser(brand, root, url) if parser else ([], root)
            if brand == 'pascucci' and post_data:
                parsed, block = _parse_pascucci(brand, root, purpose, html)
                for variant in parsed:
                    variant['notes'] = post_data.decode('ascii')
            elif brand == 'coffeebay' and '/homepage-menus?' in url:
                parsed, block = _parse_bay(brand, html, config['seeds'][0])
                for item in json.loads(html).get('content', []):
                    if _bay_nonbeverage(item):
                        observations.append(dict(kind='non-beverage-excluded', sourceUrl=url, checkedAt=date.today().isoformat(), menuName=item['name'], productId=item.get('id'), sourceCategory=item.get('subcategory'), quote=item['description'], details='Official affogato description identifies ice cream eaten with poured espresso.'))
            elif brand == 'tomntoms':
                parsed = _parse_tomntoms(brand, items, url)
            if brand in ('tomntoms', 'baekeok'):
                for row in (r for r in parsed if not _consistent(r)):
                    observations.append(dict(kind='nutrition-inconsistent', sourceUrl=url, checkedAt=date.today().isoformat(), menuName=row['menuName'],
                                             details='Published values contradict each other; withheld.'))
                parsed = [r for r in parsed if _consistent(r)]
            digest = sha256(body if isinstance(body, bytes) else body.encode()).hexdigest()
            if brand in ('coffeebanhada', 'paulbassett') and parsed:
                scope_review = _banhada_scope_review(root) if brand == 'coffeebanhada' else _paul_scope_review(root)
                if scope_review:
                    observations.append(dict(scope_review, sourceUrl=url, sourceListingUrl=purpose, checkedAt=date.today().isoformat(), sha256=digest))
                    parsed = []
            for row in parsed:
                old = prior.get(_identity(row))
                if old and old.get('drinkKey'):
                    fields = {k: v for k, v in row.items() if k not in ('brandSlug', 'brandName', 'menuName', 'temperature', 'sizeLabel', 'caffeineStatus', 'sourceUrl', 'checkedAt') and (v is not None or k in ('kcal', 'sugarG', 'sodiumMg', 'carbsG', 'fatG', 'satFatG', 'proteinG', 'caffeineMg'))}
                    rows.append(dict(drinkKey=old['drinkKey'], fields=fields, sourceUrl=row['sourceUrl'], checkedAt=row['checkedAt']))
                else:
                    known_name = any(_normalized_name(p.get('menuName')) == _normalized_name(row['menuName']) for p in prior.values())
                    known_detail = any(p.get('sourceUrl') == row['sourceUrl'] for p in prior.values()) and bool(re.search(r'View\.pb|view\.php|manu-pop', row['sourceUrl']))
                    if known_name or known_detail:
                        observations.append(dict(kind='identity-conflict', sourceUrl=row['sourceUrl'], checkedAt=row['checkedAt'], details='Fresh variant conflicts with an existing name/source; withheld for review.', proposedIdentity=list(_identity(row))))
                    else:
                        rows.append(row)
            product_milk = _milk_evidence(block, url, parsed, previous)
            milk.extend(product_milk)
            if not product_milk and block.parent is not None and parsed:
                for local in block.walk():
                    quote = local.text()
                    if local.tag in ('p', 'li') and 0 < len(quote) < 300 and any(k in quote for k, _ in MILKS) and re.search(r'선택|변경|대체|불가', quote):
                        observations.append(dict(kind='milk-option-review', sourceUrl=url, checkedAt=date.today().isoformat(), quote=quote, status='unknown', details='Product wording is incomplete or restricted; no recipe suitability inferred.'))
            if purpose == 'brand-milk':
                milk.extend(_brand_milk_evidence(brand, root, url))
            observations.append(dict(kind='official-menu-page', sourceUrl=url, checkedAt=date.today().isoformat(), sha256=digest,
                                     parsedRows=len(parsed), discoveredLinks=len(_links(brand, root, html, url))))
            discovered = _links(brand, root, html, url)
            if hasattr(fetch, 'order_urls'):
                discovered = fetch.order_urls(discovered)
            pending.extend((u, None, url if brand == 'coffeebanhada' else None) for u in discovered if (u, None) not in seen and urlsplit(u).hostname in config['hosts'])
            if brand == 'pascucci' and not post_data:
                detail_requests = []
                for product in root.find('a'):
                    product_id = product.attrs.get('data-productseq')
                    if product_id and product_id.isdigit():
                        detail_requests.append((urljoin(url, '/product/ajax/productDetail.asp'), ('productSeq=' + product_id).encode()))
                if hasattr(fetch, 'order_requests'):
                    detail_requests = fetch.order_requests(detail_requests)
                pending.extend((detail_url, detail_data, url) for detail_url, detail_data in detail_requests)
            if brand == 'coffeebay' and '/menu/coffeebay' in url:
                for script in root.find('script'):
                    src = script.attrs.get('src', '')
                    if '/_next/static/chunks/' in src:
                        pending.append((urljoin(url, src), None, 'public-menu-script'))
            if brand == 'coffeebay' and purpose == 'public-menu-script' and 'https://brain.stg.togi.sh' in html and 'brandId:27' in html:
                pending.append(('https://brain.stg.togi.sh/homepage-menus?brandId=27&page=0&size=1000&sort=sortOrder%2Casc&category=%EC%BB%A4%ED%94%BC%EB%B2%A0%EC%9D%B4&status=VISIBLE', None, None))
            if not parsed and (post_data or '/homepage-menus?' in url):
                observations.append(dict(kind='layout-review-required', sourceUrl=url, checkedAt=date.today().isoformat(),
                                         details='No supported nutrition variants parsed from public product response; manual review required.'))
        except Exception as exc:
            failed += 1
            observations.append(dict(kind='source-unavailable', sourceUrl=url, checkedAt=date.today().isoformat(), details=type(exc).__name__ + ': ' + str(exc)[:200]))
            # Transport budget exhaustion is a legitimate partial run, not a
            # reason to retry each queued URL and flood review observations.
            if 'budget' in str(exc).lower():
                break
    milk.append(dict(sourceUrl=config['seeds'][0], checkedAt=date.today().isoformat(), scope='brand', status='unknown', options=[],
                     quote='', details='Only product-local explicit replacement wording qualifies; missing evidence is unknown.'))
    # Identical rows can occur in NEW and regular categories; preserve distinct
    # official variants but do not submit the same identity twice.
    unique = {}
    for row in rows:
        key = ('existing', row['drinkKey']) if 'drinkKey' in row else ('new',) + _identity(row)
        if key in unique and unique[key] is None:
            continue
        if key in unique and unique[key] != row:
            # Ignore harmless category/source differences, but never choose a
            # numeric conflict by fetch order. Withhold both and request review.
            before = unique[key].get('fields', unique[key])
            after = row.get('fields', row)
            numeric = [target for _, target, _ in FIELDS] + ['volumeMl', 'rawNutrition']
            if any(before.get(k) != after.get(k) for k in numeric):
                observations.append(dict(kind='duplicate-conflict', sourceUrl=row['sourceUrl'], checkedAt=date.today().isoformat(), details='Different official values for one identity; withheld.'))
                unique[key] = None
        else:
            unique.setdefault(key, row)
    review_count = sum(o['kind'] in ('identity-conflict', 'duplicate-conflict', 'layout-review-required', 'beverage-scope-review') for o in observations)
    status = 'partial' if (failed or review_count or pending) and rows else 'failed' if failed and not rows else 'ok' if rows else 'review'
    return dict(rows=[r for r in unique.values() if r is not None], milk=milk, observations=observations, status=status,
                details=dict(menuStatus=status, milkStatus='ok' if any(m.get('scope') == 'recipe' for m in milk) else 'partial' if any(m.get('observedOptions') for m in milk) else 'unknown',
                             pagesAttempted=len(seen), sourceFailures=failed, reviewObservations=review_count, pendingPages=len(pending), **store_details))
