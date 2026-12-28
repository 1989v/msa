"""Conservative public-source adapters; absence never deletes a recipe.

Only fields with explicit source units are normalised. Unsupported detail formats
are reported for review rather than fed through a heuristic nutrition parser.
"""
import hashlib
import json
import re
from datetime import date
from html import unescape, escape
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse, urlencode

BRAND_NAMES = dict(starbucks='스타벅스', ediya='이디야', mega='메가MGC커피', compose='컴포즈커피', paik='빽다방', theventi='더벤티', dunkin='던킨(한국)', parisbaguette='파리바게뜨', twosome='투썸플레이스', uzi='우지커피')
STARBUCKS_SOY_ARTICLE = 'https://www.shinsegaegroupnewsroom.com/starbucks-tea-trend/'
STARBUCKS_OAT_ARTICLE = 'https://www.shinsegaegroupnewsroom.com/starbucks-oat-milk-20k-chosen/'

EDIYA_OAT_NEWSROOM = 'https://www.ediya.com/C/contents/media.html?tb_name=media&bbs_section=view&idx=569'
EDIYA_OAT_REFERENCE = 'https://www.news1.kr/articles/4980677'

BRANDS = {
    'starbucks': {'seeds': ['https://www.starbucks.co.kr/menu/drink_list.do'], 'hosts': ['www.starbucks.co.kr', 'www.shinsegaegroupnewsroom.com'], 'milkSources': ['https://www.shinsegaegroupnewsroom.com/starbucks-oat-milk-mz-generation/', STARBUCKS_SOY_ARTICLE, STARBUCKS_OAT_ARTICLE]},
    'ediya': {'seeds': ['https://www.ediya.com/contents/drink.html?chked_val=12,13,14,15,16,83,155,'], 'hosts': ['www.ediya.com', 'www.news1.kr'], 'restrictedPaths': {'www.news1.kr': ['/articles/4980677', '/redirect/articles/4980677', '/industry/distribution/4980677']}, 'milkSources': [EDIYA_OAT_NEWSROOM]},
    'mega': {'seeds': ['https://mega-mgccoffee.com/menu/menu.php?page=1&menu_category1=1&menu_category2=1&category=&list_checkbox_all=all'], 'hosts': ['mega-mgccoffee.com']},
    'compose': {'seeds': ['https://composecoffee.com/'], 'hosts': ['composecoffee.com']},
    'paik': {'seeds': ['https://paikdabang.com/menu/menu_coffee/', 'https://paikdabang.com/menu/menu_drink/', 'https://paikdabang.com/menu/menu_ccino/'], 'hosts': ['paikdabang.com']},
    'theventi': {'seeds': ['https://www.theventi.co.kr/new2022/menu/all.html'], 'hosts': ['www.theventi.co.kr']},
    'dunkin': {'seeds': ['https://www.dunkindonuts.co.kr/menu?cat=6', 'https://www.dunkindonuts.co.kr/menu?cat=3'], 'hosts': ['www.dunkindonuts.co.kr']},
    'parisbaguette': {'seeds': ['https://www.paris.co.kr/products/?cat1=%EC%BB%A4%ED%94%BC-%EC%9D%8C%EB%A3%8C'], 'hosts': ['www.paris.co.kr']},
    'twosome': {'seeds': ['https://www.twosome.co.kr/co/annoList.do'], 'hosts': ['www.twosome.co.kr', 'mcdn.twosome.co.kr']},
    'uzi': {'seeds': ['https://oozycoffee.com/coffee', 'https://oozycoffee.com/27', 'https://oozycoffee.com/28', 'https://oozycoffee.com/29', 'https://oozycoffee.com/30', 'https://oozycoffee.com/31'], 'hosts': ['oozycoffee.com', 'www.oozycoffee.com']},
}


class Node:
    def __init__(self, tag='', attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []

    def text(self):
        return re.sub(r'\s+', ' ', ' '.join(c.text() if isinstance(c, Node) else c for c in self.children)).strip()

    def find(self, tag=None, cls=None):
        out = []
        for c in self.children:
            if isinstance(c, Node):
                if (tag is None or c.tag == tag) and (cls is None or cls in c.attrs.get('class', '').split()):
                    out.append(c)
                out.extend(c.find(tag, cls))
        return out


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.root = Node()
        self.stack = [self.root]
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs)
        self.stack[-1].children.append(n)
        if tag not in {'br', 'hr', 'img', 'input', 'meta', 'link', 'source', 'wbr', 'area', 'embed'}:
            self.stack.append(n)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                break

    def handle_data(self, text):
        if self.stack[-1].tag not in {'script', 'style'}:
            self.stack[-1].children.append(text)


def _number(value, unit):
    # Do not turn ranges, inequalities, missing units, cal, or '-' into numbers.
    m = re.fullmatch(r'\(?\s*([0-9]+(?:\.[0-9]+)?)\s*' + re.escape(unit) + r'\s*\)?', value, re.I)
    return float(m[1]) if m else None


def _identity(name):
    temperature = 'ICE' if re.search(r'\b(?:ICE|ICED)\b|아이스(?!크림|티)', name, re.I) else ('HOT' if re.search(r'\bHOT\b', name, re.I) else None)
    size = re.search(r'\((L|EX|병)\)', name)
    return temperature, size[1] if size else None


def _recipe(brand, name, raw, url, text, english=None):
    temperature, size = _identity(name)
    if brand == 'paik' and '빽사이즈' in name:
        size = '빽사이즈'
    if brand == 'parisbaguette' and '빅 ' in name:
        size = '빅'
    fields = {}
    for label, field, unit in [('열량', 'kcal', 'kcal'), ('칼로리', 'kcal', 'kcal'), ('당류', 'sugarG', 'g'), ('단백질', 'proteinG', 'g'), ('포화지방', 'satFatG', 'g'), ('나트륨', 'sodiumMg', 'mg'), ('카페인', 'caffeineMg', 'mg')]:
        if label in raw:
            value = _number(raw[label], unit)
            if value is not None:
                fields[field] = value
    caffeine = fields.get('caffeineMg')
    status = 'DECAF' if re.search('디카페인|decaf', name, re.I) else ('ZERO' if caffeine == 0 else 'DISCLOSED' if re.search(r'[0-9]', raw.get('카페인', '')) else 'UNDISCLOSED')
    volume = re.search(r'컵용량\s*:?\s*(\d+(?:\.\d+)?)\s*ml\b', text, re.I)
    if volume:
        fields['volumeMl'] = float(volume[1])
    return dict(brandSlug=brand, menuName=name, menuNameEn=english, temperature=temperature, sizeLabel=size, caffeineStatus=status, rawNutrition=raw, sourceUrl=url, **fields)


VENTI_SIZES = '미디엄|라지|점보|벤티'
VENTI_DRINK = re.compile(r'(?:라떼|주스|에이드|스무디|티|차|아메리카노|콜드브루|슈페너|요아떼|프라페|쉐이크|쉐이키|부스트|뱅쇼|리프레시|모카|마끼아또)\s*(?:\([^)]*\))?$')


def _venti_cell(text):
    """Split one nutrition cell by the variant labels printed inside it."""
    text = re.sub(r'\(\s*HOT\s*/\s*ICED?\s*\)', '', text, flags=re.I).strip()
    parts = {}
    for part in text.split('/'):
        size = re.match(r'\s*(' + VENTI_SIZES + r')\s+(.+)$', part)
        # The site sometimes misplaces the bracket: "495) (Hot) / 446 (Iced".
        temp = re.match(r'(.*?)\)?\s*\(\s*(HOT|ICED?)\s*\)?\s*$', part, re.I) if not size else None
        if temp and temp[1].count('(') > temp[1].count(')'):
            temp = re.match(r'(.*\))\s*\(\s*(HOT|ICED?)\s*\)?\s*$', part, re.I)
        if size:
            key, value = size[1], size[2]
        elif temp:
            key, value = ('HOT' if temp[2].upper() == 'HOT' else 'ICE'), temp[1]
        else:
            return {None: text}
        if key in parts:
            return {None: text}
        parts[key] = value.strip()
    return parts


def _venti_columns(cells):
    """One entry per labelled variant; an unlabelled value is never assigned to a variant."""
    split = [_venti_cell(text) for text in cells]
    variants = list(dict.fromkeys(key for parts in split for key in parts if key))
    if not variants:
        return [(None, cells)]
    for parts, text in zip(split[:5], cells):
        if set(parts) != set(variants) and text != '-' and len(variants) > 1:
            return [(None, cells)]
    # Caffeine alone may be printed once for all temperatures of the drink.
    if None not in split[5] and set(split[5]) != set(variants):
        return [(None, cells)]
    return [(v, [parts.get(v, parts.get(None)) for parts in split]) for v in variants]


def _venti_row(name, url, description, basis, basis_text, cells, variant, values):
    serving = cells[0]
    printed = dict(re.findall(r'(' + VENTI_SIZES + r')\s*\(?\s*([0-9.]+)\s*ml', serving))
    stated = re.findall(r'(' + VENTI_SIZES + r')\s*\(([0-9.]+)ml\)', basis_text)
    if variant in printed:
        size = (variant, printed[variant])
    elif len(printed) == 1:
        size = next(iter(printed.items()))
    elif len(stated) == 1:
        size = stated[0]
    elif printed or stated:
        return None
    else:
        size = None
    raw = {}
    for value, label, unit in zip(values, ['열량','당류','단백질','포화지방','나트륨','카페인'], ['kcal','g','g','g','mg','mg']):
        raw[label + ' 원문'] = value
        plain = re.sub(r'\(?고카페인\)?', '', value).strip()
        numeric = re.fullmatch(r'([0-9]+(?:\.[0-9]+)?)(?:\s*\((?:[0-9.]+%|\1g)\))?', plain)
        raw[label] = numeric[1] + unit if numeric else value
    row = _recipe('theventi', name, raw, url, description)
    if variant in {'HOT', 'ICE'}:
        row['temperature'] = variant
    elif re.search(r'아이스|ICED|ICE', serving + ' ' + basis_text, re.I):
        row['temperature'] = 'ICE'
    elif re.search(r'HOT|핫', serving + ' ' + basis_text, re.I):
        row['temperature'] = 'HOT'
    elif re.search(r'(?:^|\s)핫\s', name):
        row['temperature'] = 'HOT'
    elif re.search(r'아이스티', name) or re.search(r'HOT\s*음료[^*※]*영양성분은\s*공지사항', description):
        # A notice that HOT values are published elsewhere means this table is the iced one.
        row['temperature'] = 'ICE'
    if size:
        row['sizeLabel'], row['volumeMl'] = size[0], float(size[1])
    row['servingBasis'] = basis.group(0) if basis else serving
    allergens = {m[1]: m[2].strip() for m in re.finditer(r'(' + VENTI_SIZES + r')\s+([^/]+)', cells[7])}.get(variant, cells[7])
    row['allergens'] = allergens if allergens != '-' else None
    return row


def _parse(brand, html, url):
    root = Document(html).root
    out = []
    if brand == 'mega':
        for li in root.find('li'):
            modal = li.find(cls='inner_modal')
            if not modal:
                continue
            m = modal[0]
            titles = m.find(cls='cont_text_title')
            if not titles:
                continue
            raw = {}
            for n in m.find('li'):
                hit = re.fullmatch(r'(포화지방|당류|나트륨|단백질|카페인)\s+(.+)', n.text())
                if hit:
                    raw[hit[1]] = hit[2]
            kcal = re.search(r'1회 제공량\s+([^ ]+)', m.text())
            if kcal:
                raw['열량'] = kcal[1]
            title = titles[0].text()
            labels = li.find(cls='cont_gallery_list_label')
            temp = next((n.text() for n in labels if n.text() in {'HOT', 'ICE'}), None)
            row = _recipe(brand, title, raw, url, m.text())
            row['temperature'] = temp
            out.append(row)
    elif brand == 'paik':
        for panel in root.find(cls='hover'):
            titles = panel.find('h3')
            table = panel.find(cls='ingredient_table')
            if not titles or not table:
                continue
            raw = {}
            for li in table[0].find('li'):
                cells = li.find('div')
                if len(cells) != 2:
                    continue
                hit = re.fullmatch(r'(.+?)\s*\((kcal|mg|g)\)', cells[0].text())
                if hit:
                    raw[hit[1].strip()] = cells[1].text() + hit[2]
            out.append(_recipe(brand, titles[0].text(), raw, url, panel.text()))
    elif brand == 'ediya':
        for panel in root.find(cls='pro_detail'):
            if not re.fullmatch(r'nutri_[0-9]+', panel.attrs.get('id', '')):
                continue
            titles = panel.find('h2')
            if not titles:
                continue
            title = titles[0]
            name = ' '.join(c for c in title.children if isinstance(c, str)).strip()
            if re.search('아포가토|아포카토', name):
                continue  # Ice-cream dessert, retained as source discovery below.
            raw = {}
            for dl in panel.find('dl'):
                dt, dd = dl.find('dt'), dl.find('dd')
                if dt and dd:
                    raw[dt[0].text()] = dd[0].text()
            row = _recipe(brand, name, raw, url, panel.text(), title.find('span')[0].text() if title.find('span') else None)
            row['_officialId'] = panel.attrs.get('id')
            row['sourceUrl'] = url + '#' + panel.attrs['id']
            allergies = panel.find(cls='pro_allergy')
            if allergies:
                row['allergens'] = allergies[0].text()
            servings = panel.find(cls='pro_size')
            if servings:
                row['servingBasis'] = servings[0].text()
            if 'chked_val=155,' in url:
                row['caffeineStatus'] = 'DECAF'
            out.append(row)
    elif brand == 'uzi':
        for caption in root.find('div'):
            if not caption.attrs.get('id', '').startswith('caption_'):
                continue
            title = caption.find('h4')
            if not title:
                continue
            name = title[0].text()
            if re.search('아포카토|아포가토', name):
                continue
            row = _recipe(brand, name, {}, url, caption.text())
            size = re.search(r'\(([0-9]+(?:\.[0-9]+)?oz)\)', name, re.I)
            if size:
                row['sizeLabel'] = size[1]
            row['notes'] = 'Official menu name and description only; nutrition not disclosed on this source.'
            out.append(row)
    elif brand == 'parisbaguette':
        titles = root.find('h1', 'product-name')
        nutrition = root.find(cls='product-nutrition')
        if titles and nutrition and '빙수' not in titles[0].text():
            name, text = titles[0].text(), nutrition[0].text()
            raw = {}
            for label, unit, value in re.findall(r'(칼로리|나트륨|당류|포화지방|단백질|카페인)\((kcal|mg|g)\)\s*:\s*([0-9.]+)', text):
                raw[label] = value + unit
            row = _recipe(brand, name, raw, url, text)
            token = re.search(r'(?:^|[-/])(hot|ice|iced)(?:[-/]|$)', urlparse(url).path, re.I)
            if row['temperature'] is None and token:
                row['temperature'] = 'HOT' if token[1].lower() == 'hot' else 'ICE'
            serving = re.search(r'총 내용량\s*:\s*([0-9.]+\s*(?:g|ml))', text)
            if serving:
                row['servingBasis'] = '총 내용량: ' + serving[1]
                if serving[1].endswith('ml'):
                    row['volumeMl'] = float(serving[1][:-2])
            allergies = root.find(cls='product-allergy')
            if allergies:
                descriptions = allergies[0].find(cls='product-info-group-description')
                if descriptions:
                    row['allergens'] = descriptions[0].text()
            out.append(row)
    elif brand == 'theventi':
        title = root.find('p', 'tit')
        if not title:
            return []
        name = title[0].text()
        if re.search('빙수|아이스크림|원액|드립백|커피백|머핀|케이크|베이글|샌드위치|크로플|스콘', name) or re.search(r'쿠키\s*(?:\([^)]*\))?$', name):
            return []
        descriptions = root.find('div', 'txt')
        description = descriptions[0].text() if descriptions else ''
        basis = re.search(r'영양성분 및 성분별 기준치\s*:\s*([^*]+?)(?:기준)', description)
        basis_text = basis[1] if basis else ''
        for table in root.find('table'):
            headers = table.find('th')
            if len(headers) != 8 or '카페인' not in ' '.join(n.text() for n in headers):
                continue
            for tr in table.find('tr'):
                cells = [n.text() for n in tr.find('td')]
                if len(cells) != 8:
                    continue
                for variant, values in _venti_columns(cells[1:7]):
                    row = _venti_row(name, url, description, basis, basis_text, cells, variant, values)
                    if row:
                        out.append(row)
    elif brand == 'dunkin':
        page = _inertia(html)
        detail = page.get('productCategory', {}).get('data', {})
        for item in detail.get('PRODUCTS', []):
            raw = {}
            for key, label, unit in [('KCAL', '열량', 'kcal'), ('SUGARS', '당류', 'g'), ('PROTEIN', '단백질', 'g'), ('FAT', '포화지방', 'g'), ('NATRIUM', '나트륨', 'mg'), ('CAFFEINE', '카페인', 'mg')]:
                value = item.get('NUTRITION_' + key)
                if value is not None:
                    raw[label] = str(value) + unit
            # Asterisk denotes the official high-caffeine footnote, not a digit.
            if raw.get('카페인', '').endswith('*mg'):
                raw['카페인 원문'] = raw['카페인']
                raw['카페인'] = raw['카페인'].replace('*mg', 'mg')
            row = _recipe(brand, item['TITLE'], raw, url, item.get('EXPLAIN', ''), item.get('E_TITLE'))
            size = re.search(r'\((S|R|L|K)\)', item['TITLE'])
            row['sizeLabel'] = size[1] if size else None
            row['allergens'] = item.get('ALLERGY')
            row['_milkText'] = item.get('EXPLAIN') or ''
            serving = item.get('NUTRITION_SERVING')
            if serving:
                row['servingBasis'] = str(serving) + 'g'
            out.append(row)
    return out


def _inertia(html):
    hit = re.search(r'data-page="([^"]+)"', html)
    return json.loads(unescape(hit[1])).get('props', {}) if hit else {}


def _merge_rows(rows, previous, checked):
    """Match exact public identity; never fan out one nutrition table to sizes."""
    output, seen = [], set()
    # Conflicting source rows need review; never keep an arbitrary first value.
    variants = {}
    for r in rows:
        ident = tuple(r.get(k) for k in ('menuName', 'temperature', 'sizeLabel', 'caffeineStatus'))
        variants.setdefault(ident, set()).add(json.dumps(r.get('rawNutrition'), sort_keys=True))
    identity = lambda r: tuple(r.get(k) for k in ('menuName', 'temperature', 'sizeLabel', 'caffeineStatus'))
    index = {}
    for p in previous:
        index.setdefault(identity(p), []).append(p)
    for row in rows:
        key = identity(row)
        if len(variants[key]) > 1:
            continue
        row = {k: v for k, v in row.items() if not k.startswith('_')}
        if key in seen:
            continue
        seen.add(key)
        candidates = index.get(key, [])
        if not candidates:
            normalized = re.sub(r'\s+', '', row['menuName']).casefold()
            candidates = [p for p in previous if re.sub(r'\s+', '', p.get('menuName','')).casefold() == normalized and all(p.get(k) == row.get(k) for k in ('temperature','sizeLabel','caffeineStatus'))]
        if not candidates and row.get('brandSlug') in {'parisbaguette', 'theventi'}:
            candidates = [p for p in previous if p.get('sourceUrl') == row['sourceUrl'] and all(p.get(k) == row.get(k) for k in ('temperature','sizeLabel')) and (p.get('caffeineStatus') == row.get('caffeineStatus') or row.get('caffeineStatus') == 'UNDISCLOSED')]
        if len(candidates) == 1 and candidates[0].get('drinkKey'):
            fields = {k: v for k, v in row.items() if k not in {'brandSlug', 'brandName', 'checkedAt', 'menuName', 'temperature', 'sizeLabel', 'caffeineStatus', 'sourceUrl'} and v is not None}
            output.append({'drinkKey': candidates[0]['drinkKey'], 'fields': fields, 'sourceUrl': row['sourceUrl'], 'checkedAt': checked})
        elif not candidates:
            if row.get('brandSlug') in {'parisbaguette','theventi'} and any(p.get('sourceUrl') == row['sourceUrl'] for p in previous):
                continue  # An identity change at one product URL needs review, not a duplicate.
            if not any(row.get(k) is not None for k in ('kcal','sugarG','proteinG','fatG','satFatG','carbsG','sodiumMg','caffeineMg')):
                continue
            same_name = [p for p in previous if re.sub(r'\s+', '', p.get('menuName','')).casefold() == re.sub(r'\s+', '', row['menuName']).casefold()]
            if row.get('caffeineStatus') != 'DECAF' and any(all(p.get(k) == row.get(k) for k in ('temperature','sizeLabel')) for p in same_name):
                continue  # Changed disclosure/zero identity is a review, not a second recipe.
            if any((row.get('temperature') is None and p.get('temperature') is not None) or (row.get('sizeLabel') is None and p.get('sizeLabel') is not None) for p in same_name):
                continue  # Partial identity must not create a duplicate of an existing variant.
            # Every DTO field is explicit; null means not publicly established.
            defaults = dict.fromkeys(['menuNameEn', 'sizeLabel', 'temperature', 'servingBasis', 'volumeMl', 'kcal', 'sugarG', 'proteinG', 'fatG', 'satFatG', 'carbsG', 'sodiumMg', 'caffeineMg', 'allergens', 'priceKrw', 'sourceCategory', 'notes'])
            complete = dict(defaults, **row)
            complete.update(brandName=BRAND_NAMES[row['brandSlug']], checkedAt=checked)
            complete.setdefault('priceNote', '공식 미표시')
            output.append(complete)
    return output


def _product_milk(brand, html, url, variants, previous):
    """Share B's conservative grammar while keeping A product boundaries exact."""
    if __package__:
        from .cafe_brands_b import Tree, _milk_evidence
    else:
        from cafe_brands_b import Tree, _milk_evidence
    tree = Tree(html).root
    groups = []
    if brand == 'mega':
        for block in tree.find('li'):
            if not block.find(cls='inner_modal'):
                continue
            titles = block.find(cls='cont_text_title')
            labels = [n.text() for n in block.find(cls='cont_gallery_list_label')]
            if titles:
                groups.append((block, [r for r in variants if r['menuName'] == titles[0].text() and (r.get('temperature') is None or r.get('temperature') in labels)]))
    elif brand == 'paik':
        for block in tree.find(cls='hover'):
            names = [n.text() for n in block.find('h3')]
            groups.append((block, [r for r in variants if r['menuName'] in names]))
    elif brand == 'ediya':
        for block in tree.find(cls='pro_detail'):
            groups.append((block, [r for r in variants if r.get('_officialId') == block.attrs.get('id')]))
    elif brand in {'parisbaguette', 'theventi'}:
        blocks = tree.find(cls='product-info' if brand == 'parisbaguette' else 'pop-menu')
        groups.extend((block, variants) for block in blocks)
    elif brand == 'dunkin':
        for row in variants:
            local = Tree('<div><p>' + escape(row.get('_milkText', '')) + '</p></div>').root.find('div')[0]
            groups.append((local, [row]))
    output = []
    for block, local_rows in groups:
        if not local_rows:
            continue
        output.extend(_milk_evidence(block, url, local_rows, previous))
        # Only a blanket, product-local prohibition can prove unavailability.
        for node in block.walk():
            quote = node.text()
            if node.tag not in {'p','dd','li','span'} or len(quote) > 160:
                continue
            if not re.fullmatch(r'(?:본 제품은\s*)?(?:우유|밀크)\s*(?:변경|대체)(?:이|가|은)?\s*(?:불가|불가능)(?:합니다|한 제품입니다)?[.!]?', quote):
                continue
            for row in local_rows:
                matches = [p for p in previous if tuple(p.get(k) for k in ('menuName','temperature','sizeLabel','caffeineStatus')) == tuple(row.get(k) for k in ('menuName','temperature','sizeLabel','caffeineStatus'))]
                for old in matches:
                    if old.get('drinkKey'):
                        output.append(dict(drinkKey=old['drinkKey'], sourceUrl=url, checkedAt=date.today().isoformat(), status='unavailable', options=[], quote=quote, scope='recipe', **{k: row.get(k) for k in ('temperature','sizeLabel','volumeMl','kcal','sugarG','caffeineMg','caffeineStatus')}))
    dedup = {}
    for record in output:
        dedup[(record['drinkKey'], record['status'], tuple(record['options']), record['quote'])] = record
    return list(dedup.values())


def _ordered(fetch, urls):
    return fetch.order_urls(urls) if hasattr(fetch, 'order_urls') else urls


def _ediya_linked_oat(html, fetch, checked):
    """Historical News1 report explicitly selected by Ediya's own newsroom."""
    root = Document(html).root
    title = root.find(cls='board_view_title')
    content = root.find(cls='board_view_con')
    if len(title) != 1 or len(content) != 1:
        return []
    if not any(n.text() == '2023-03-14' for n in title[0].find('p')):
        return []
    if not all(word in title[0].text() for word in ('[뉴스1]', '이디야커피', '봄 시즌 음료 2종 출시')):
        return []
    if not any(a.attrs.get('href') == EDIYA_OAT_REFERENCE for a in content[0].find('a')):
        return []
    article_html = fetch(EDIYA_OAT_REFERENCE).decode('utf-8')
    matches = re.findall(r'<script\b[^>]*\bid=["\x27]__NEXT_DATA__["\x27][^>]*>(.*?)</script>', article_html, re.S)
    if len(matches) != 1:
        return []
    props = json.loads(matches[0]).get('props', {}).get('pageProps', {})
    article = props.get('articleView', {})
    if str(props.get('id')) != '4980677' or article.get('id') != 4980677:
        return []
    if not re.fullmatch(r'2023\.03\.14 (?:오전|오후) \d{2}:\d{2}', article.get('pubdate_at', '')):
        return []
    if not all(word in article.get('title', '') for word in ('이디야커피', '봄 시즌 음료 2종 출시')):
        return []
    expected = ('이디야커피는 이번 신제품과 함께 우유를 대체할 수 있는 오트(귀리) 옵션을 도입하며 고객 선택권을 한층 더 넓힌다. '
                '전국 이디야커피 매장에서 카페라떼, 바닐라라떼, 토피넛라떼 등 우유가 들어가는 모든 음료를 오트(귀리)로 변경할 수 있으며')
    # Require the exact affirmative sentence in the identified report body.
    # Metadata, recommendations, ingredients and negated variants cannot qualify.
    paragraphs = [re.sub(r'\s+', ' ', n.get('content', '')).strip() for n in article.get('contentArrange', []) if n.get('type') == 'text']
    if not any(p.startswith(expected + ' 기존 음료에 ') and p.endswith('추가하면 된다.') for p in paragraphs):
        return []
    return [dict(sourceUrl=EDIYA_OAT_NEWSROOM, sourceReferenceUrl=EDIYA_OAT_REFERENCE, checkedAt=checked,
                 scope='product', status='unknown', options=[], observedOptions=['oat'], menuName=name,
                 subjectBrandSlug='ediya', sourcePublishedAt='2023-03-14', observedAvailability='historical-named-product',
                 coverage='brand-newsroom-linked-report', quote=expected,
                 details='Ediya newsroom links this dated News1 report. Current recipe eligibility, fees, stock and changed nutrition are unknown.')
            for name in ('카페라떼', '바닐라라떼', '토피넛라떼')]


def _starbucks_named_milk(html, url, checked, current_names):
    """Dated named-drink statements never establish size/temperature eligibility."""
    root = Document(html).root
    dates = [n.text() for n in root.find(cls='date') if re.fullmatch(r'20\d{2}\.\d{2}\.\d{2}', n.text())]
    if not dates:
        return []
    paragraphs = [n.text() for n in root.find('p')]
    claims = []
    if url == STARBUCKS_SOY_ARTICLE:
        # The named drink and both substitutions are in the same custom-tip
        # cell. Do not copy the article's weight/health marketing language.
        tip = next((n.text() for n in root.find('td') if '제주 말차 라떼' in n.text()
                    and '우유를 두유나 오트밀크로 바꾼다면' in n.text()), '')
        if tip:
            claims = [('제주 말차 라떼', milk, '제주 말차 라떼 / 우유를 두유나 오트밀크로 바꾼다면')
                      for milk in ('soy', 'oat')]
    elif url == STARBUCKS_OAT_ARTICLE:
        quote = next((q for q in paragraphs if q.startswith('오트 밀크로 변경이 가능한 음료')), '')
        if quote:
            claims = [(name, 'oat', quote.split('상위 인기')[0].strip())
                      for name in ('카페 라떼', '디카페인 라떼', '블론드 라떼', '스타벅스 돌체 라떼', '카라멜 마키아또')
                      if '‘' + name + '’' in quote]
    # A name match only establishes that the named drink is listed today. It
    # does not refresh the dated substitution statement or expand its scope.
    normalized = {re.sub(r'\s+', '', name) for name in current_names}
    return [dict(sourceUrl=url, checkedAt=checked, scope='product', status='unknown', options=[],
                 menuName=name, subjectBrandSlug='starbucks', observedOptions=[milk], quote=quote,
                 sourcePublishedAt=dates[0].replace('.', '-'), observedAvailability='historical-named-product' if url == STARBUCKS_OAT_ARTICLE else 'named-product-statement',
                 currentMenuObserved=re.sub(r'\s+', '', name) in normalized,
                 coverage='named-drink-size-temperature-unspecified',
                 details='Dated official article names this drink and milk option; current size and temperature eligibility remain unconfirmed.')
            for name, milk, quote in claims]


def _starbucks_detail(html, url):
    """Read official JSON-LD and cross-check its size against the live selector."""
    for text in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S | re.I):
        data = json.loads(text)
        for product in data.get('@graph', []):
            if product.get('@type') != 'Product' or product.get('category') != '음료':
                continue
            props = {p['name']: str(p['value']) for p in product.get('additionalProperty', [])}
            size, volume = props.get('사이즈'), props.get('용량')
            if not size or not volume or _number(volume, 'ml') is None:
                return []
            selectors = Document(html).root.find('select')
            options = {n.text() for selector in selectors if selector.attrs.get('id') == 'delegateSize' for n in selector.find('option') if n.text().startswith(size) and volume in n.text()}
            if len(options) == 1:
                basis = next(iter(options))
            else:
                # The live page builds the representative label from this explicit
                # official size table. Match both metadata size AND ml; no oz conversion.
                mappings = re.findall(r"size_en_nm\s*:\s*'([^']+)'\s*,\s*size_ko_nm\s*:\s*'([^']+)'\s*,\s*oz_standard\s*:\s*[0-9.]+\s*,\s*ml_standard\s*:\s*([0-9.]+)", html)
                matched = {(en, ko, ml) for en, ko, ml in mappings if en == size and float(ml) == _number(volume,'ml')}
                if len(matched) != 1:
                    return []
                en, ko, ml = next(iter(matched))
                basis = en + '(' + ko + ') / ' + volume
            row = _recipe('starbucks', product['name'], {k: v for k, v in props.items() if k in {'칼로리','나트륨','포화지방','당류','단백질','카페인'}}, url, '', props.get('영문명'))
            # Preserve the detail's literal label and seed the equivalent list
            # label, so switching discovery paths does not create a false delta.
            if '칼로리' in row['rawNutrition']:
                row['rawNutrition']['열량'] = row['rawNutrition']['칼로리']
            row.update(sizeLabel=basis.split('/')[0].strip(), volumeMl=_number(volume,'ml'), servingBasis=basis, allergens=props.get('알레르기 유발요인'))
            row['temperature'] = _identity(product['name'] + ' ' + props.get('영문명',''))[0]
            return [row]
    return []


def _starbucks(fetch, previous, html, checked):
    codes = list(dict.fromkeys(re.findall(r'result\s*=\s*"(W[0-9]+)"', html)))
    old_by_url = {p.get('sourceUrl'): p for p in previous}
    rows, observations, errors, new_items = [], [], [], {}
    for code in codes:
        api = 'https://www.starbucks.co.kr/menu/productListAjax.do'
        try:
            data = fetch(api, data=urlencode(dict(CATE_CD=code, SOLD_OUT='1')).encode(), headers={'Content-Type': 'application/x-www-form-urlencoded'})
            items = json.loads(data)['list']
            discoveries = []
            for item in items:
                product_url = 'https://www.starbucks.co.kr/menu/drink_view.do?product_cd=' + str(item['product_CD'])
                old = old_by_url.get(product_url)
                if not old or item['product_NM'] != old.get('menuName'):
                    discoveries.append(dict(menuName=item['product_NM'], sourceUrl=product_url, reason='Representative size needs detail review before adding a recipe'))
                    if not old and not any(p.get('menuName') == item['product_NM'] for p in previous):
                        new_items[product_url] = item['product_NM']
                    continue
                raw, fields = {}, {}
                for key, label, unit, field in [('kcal','열량','kcal','kcal'), ('sat_FAT','포화지방','g','satFatG'), ('sugars','당류','g','sugarG'), ('protein','단백질','g','proteinG'), ('sodium','나트륨','mg','sodiumMg'), ('caffeine','카페인','mg','caffeineMg')]:
                    value = str(item.get(key, '')).strip()
                    raw[label] = value + unit if re.fullmatch(r'[0-9]+(?:\.[0-9]+)?', value) else value
                    parsed = _number(raw[label], unit)
                    if parsed is not None:
                        fields[field] = parsed
                # A changed caffeine identity must be reviewed, never silently moved.
                if old.get('caffeineStatus') == 'ZERO' and fields.get('caffeineMg', 0) != 0:
                    discoveries.append(dict(menuName=item['product_NM'], sourceUrl=product_url, reason='Caffeine identity changed'))
                    continue
                fields['rawNutrition'] = raw
                rows.append(dict(drinkKey=old['drinkKey'], fields=fields, sourceUrl=product_url, checkedAt=checked))
            observations.append(dict(sourceUrl=api, checkedAt=checked, kind='menu-api', requestCategory=code, sha256=hashlib.sha256(data).hexdigest(), discovered=len(items), menuNames=[item['product_NM'] for item in items], review=discoveries))
        except Exception as exc:
            errors.append(dict(sourceUrl=api, category=code, error=str(exc)[:300]))
    for url in _ordered(fetch, list(new_items)):
        try:
            data = fetch(url)
            html = data.decode('utf-8', errors='replace')
            fresh = _starbucks_detail(html, url)
            rows.extend(_merge_rows(fresh, previous, checked))
            observations.append(dict(sourceUrl=url, checkedAt=checked, kind='new-product-detail', parsedRecipes=len(fresh), menuName=new_items[url], sha256=hashlib.sha256(data).hexdigest(), reason='Verified JSON-LD and representative size selector' if fresh else 'Unsupported representative size; not published'))
        except Exception as exc:
            errors.append(dict(sourceUrl=url, error=str(exc)[:300]))
            if 'budget' in str(exc).lower():
                break
    return rows, observations, errors


def collect(brand, fetch, previous):
    if brand not in BRANDS:
        raise ValueError('Unsupported brand: ' + brand)
    checked = date.today().isoformat()
    observations, parsed, errors, visited, pending = [], [], [], set(), list(BRANDS[brand]['seeds']) + list(BRANDS[brand].get('milkSources', []))
    if brand == 'ediya':
        pending.append('https://www.ediya.com/contents/drink.html?chked_val=155,')
    count = 0
    direct, recipe_milk, milk_pages, scoped_milk = [], [], [], []
    venti_new, known_sources = set(), {p.get('sourceUrl') for p in previous}
    while pending:
        url = pending.pop(0)
        if url in visited:
            continue
        visited.add(url)
        try:
            if urlparse(url).hostname not in BRANDS[brand]['hosts']:
                raise ValueError('Source outside brand allowlist')
            data = fetch(url)
            text = data.decode('utf-8', errors='replace')
            if any(x in text.lower() for x in ('verify you are human', 'cf-chl-', 'captcha challenge')):
                raise ValueError('Public source presents a human verification challenge')
            root = Document(text).root
            if brand == 'ediya' and url == EDIYA_OAT_NEWSROOM:
                linked = _ediya_linked_oat(text, fetch, checked)
                scoped_milk.extend(linked)
                observations.append(dict(kind='brand-linked-report', sourceUrl=url, checkedAt=checked, parsedStatements=len(linked), sha256=hashlib.sha256(data).hexdigest()))
                continue
            extracted = _parse(brand, text, url)
            if url in venti_new and url not in known_sources:
                # The new-menu tab mixes food with drinks and carries no category.
                extracted = [r for r in extracted if VENTI_DRINK.search(r['menuName'])]
            milk_pages.append((text, url, extracted))
            if brand != 'uzi':
                parsed.extend(extracted)
            count += len(extracted)
            links = sorted({urljoin(url, n.attrs['href']) for n in root.find('a') if n.attrs.get('href') and urlparse(urljoin(url, n.attrs['href'])).hostname in BRANDS[brand]['hosts']})
            menu_links = [u for u in links if re.search(r'/product/|all-view|/menu/\d+|annoDetail|/notice/\d+', u)]
            observations.append(dict(sourceUrl=url, checkedAt=checked, kind='menu-source', sha256=hashlib.sha256(data).hexdigest(), menuLinks=menu_links, mediaLinks=sorted({urljoin(url, n.attrs['src']) for n in root.find('img') if n.attrs.get('src')}), parsedRecipes=len(extracted)))
            if brand == 'ediya':
                excluded = sorted({n.text() for n in root.find('h2') if re.search('아포가토|아포카토', n.text())})
                if excluded:
                    observations[-1]['excludedDessertNames'] = excluded
            if brand == 'uzi':
                observations[-1]['kind'] = 'review-required'
                observations[-1]['menuNames'] = sorted({r['menuName'] for r in extracted})
                observations[-1]['reason'] = 'Official menu names without nutrition are discovery only, not publishable recipes'
            if brand == 'starbucks' and '/menu/drink_list.do' in url:
                updates, evidence, failures = _starbucks(fetch, previous, text, checked)
                direct.extend(updates)
                observations.extend(evidence)
                errors.extend(failures)
            if url in BRANDS[brand].get('milkSources', []) and url not in {STARBUCKS_SOY_ARTICLE, STARBUCKS_OAT_ARTICLE}:
                quotes = [n.text() for n in root.find('p') if '선택' in n.text() and ('오트' in n.text() or '두유' in n.text())]
                dates = [n.text() for n in root.find(cls='date') if re.fullmatch(r'20[0-9]{2}\.[0-9]{2}\.[0-9]{2}', n.text())]
                observations.append(dict(kind='brand-policy', scope='brand', sourceUrl=url, checkedAt=checked, sourcePublishedAt=dates[0].replace('.', '-') if dates else None, temporalScope='historical', status='verified' if quotes else 'unknown', options=['oat','soy'] if brand == 'starbucks' and any('오트' in q for q in quotes) and any('두유' in q for q in quotes) else [], quote=' '.join(quotes[:2]), currentAvailability='unknown'))
            for link in root.find('a'):
                href = link.attrs.get('href', '')
                candidate = urljoin(url, href)
                if re.search(r'faq', href, re.I) and urlparse(candidate).hostname in BRANDS[brand]['hosts']:
                    if candidate not in pending and candidate not in visited:
                        pending.append(candidate)
            if brand == 'mega':
                pages = [int(n.attrs['data-page']) for n in root.find('a') if n.attrs.get('data-page', '').isdigit()]
                for p in range(2, max(pages, default=1) + 1):
                    candidate = re.sub(r'page=\d+', 'page=' + str(p), BRANDS[brand]['seeds'][0])
                    if candidate not in visited and candidate not in pending:
                        pending.append(candidate)
            if brand == 'ediya':
                # The official 'more' control increments menu_page; never guess IDs.
                if 'contents/drink.html' in url:
                    m = re.search(r'id=[\"\x27]menu_page[\"\x27][^>]*value=[\"\x27](\d+)', text)
                    next_page = int(m[1]) if m else None
                else:
                    next_page = int(re.search(r'page=(\d+)', url)[1]) + 1 if extracted else None
                if next_page is not None and next_page <= 100:
                    filter_value = '155,' if 'chked_val=155,' in url else '12,13,14,15,16,83,155,'
                    pending.append('https://www.ediya.com/inc/ajax_brand.php?gubun=menu_more&product_cate=7&chked_val=' + filter_value + '&skeyword=&page=' + str(next_page))
            if brand == 'parisbaguette':
                if 'products/?' in url and 'pb_get_product_list' in text:
                    pending.append('https://www.paris.co.kr/wp-admin/admin-ajax.php?' + urlencode(dict(action='pb_get_product_list', cat1='커피-음료', per_page=12, paged=1)))
                if 'pb_get_product_list' in url:
                    match = re.search(r'data-total-count=[\"\'](\d+)', text)
                    page_no = int(re.search(r'paged=(\d+)', url)[1])
                    if match and page_no * 12 < int(match[1]):
                        pending.append(re.sub(r'paged=\d+', 'paged=' + str(page_no + 1), url))
                    pending.extend(_ordered(fetch, [u for u in menu_links if '/product/' in u]))
            if brand == 'theventi' and '/all.html' in url:
                pending.extend(u for u in links if re.search(r'all\.html\?mode=[1-7]$', u))
                if re.search(r'mode=1$', url):
                    venti_new.update(u for u in links if '/all-view.' in u)
                if re.search(r'mode=[1-7]$', url):
                    pending.extend(_ordered(fetch, [u for u in links if '/all-view.' in u]))
            if brand == 'dunkin':
                page = _inertia(text)
                catalog = page.get('productCats', {})
                if '/viewProductCat' not in url:
                    details = ['https://www.dunkindonuts.co.kr/menu/viewProductCat?cat=' + str(item['dd_product_cat1_id']) + '&sub=' + str(item['dd_product_cat2_id']) + '&id=' + str(item['id']) for item in catalog.get('data', [])]
                    pending.extend(_ordered(fetch, details))
                    next_url = catalog.get('links', {}).get('next')
                    if next_url:
                        pending.append(next_url)
            if brand not in {'mega', 'ediya', 'paik', 'dunkin', 'parisbaguette', 'theventi', 'starbucks', 'uzi'}:
                # Source/list revisions remain reviewable; no stale image OCR reused.
                observations[-1]['kind'] = 'review-required'
                observations[-1]['reason'] = 'Current menu discovered; nutrition format requires a source-specific reviewed parser'
                for n in root.find('h4'):
                    if n.text():
                        observations[-1].setdefault('menuNames', []).append(n.text())
            quotes = [n.text() for n in root.find('p') if re.search('오트|귀리|두유|아몬드|락토프리|저지방', n.text()) and len(n.text()) < 400]
            if quotes:
                observations[-1]['milkMentions'] = sorted(set(quotes))
        except Exception as exc:
            errors.append({'sourceUrl': url, 'error': str(exc)[:300]})
            if 'budget' in str(exc).lower():
                break
    if brand == 'ediya':
        decaf_ids = {r.get('_officialId') for r in parsed if r['caffeineStatus'] == 'DECAF'}
        for row in parsed:
            if row.get('_officialId') in decaf_ids:
                row['caffeineStatus'] = 'DECAF'
    for html, source, variants in milk_pages:
        recipe_milk.extend(_product_milk(brand, html, source, variants, previous))
    identities = {}
    for row in parsed:
        key = tuple(row.get(k) for k in ('menuName', 'temperature', 'sizeLabel', 'caffeineStatus'))
        identities.setdefault(key, set()).add(json.dumps(row['rawNutrition'], sort_keys=True))
    conflicts = [dict(menuName=k[0], temperature=k[1], sizeLabel=k[2], caffeineStatus=k[3], reason='Conflicting official rows share the same public identity; all withheld') for k, values in identities.items() if len(values) > 1]
    rows = direct + _merge_rows(parsed, previous, checked)
    old_by_key = {p.get('drinkKey'): p for p in previous}
    identity = lambda r: tuple(r.get(k) for k in ('menuName','temperature','sizeLabel','caffeineStatus'))
    published = {identity(old_by_key.get(r.get('drinkKey'), r)) for r in rows}
    withheld = {}
    for row in parsed:
        if identity(row) not in published:
            withheld[identity(row)] = dict(sourceUrl=row['sourceUrl'], checkedAt=checked, kind='identity-review', menuName=row['menuName'], temperature=row.get('temperature'), sizeLabel=row.get('sizeLabel'), reason='Incomplete or conflicting recipe identity; not published')
    observations.extend(withheld.values())
    milk = recipe_milk + scoped_milk + [{'sourceUrl': o['sourceUrl'], 'checkedAt': checked, 'status': 'unknown', 'options': [], 'quote': quote, 'scope': 'brand'} for o in observations for quote in o.get('milkMentions', [])]
    if brand == 'starbucks':
        current_names = [name for o in observations if o.get('kind') == 'menu-api' for name in o.get('menuNames', [])]
        for html, source, _ in milk_pages:
            if source in {STARBUCKS_SOY_ARTICLE, STARBUCKS_OAT_ARTICLE}:
                milk.extend(_starbucks_named_milk(html, source, checked, current_names))
    menu_pages = [o for o in observations if o.get('kind') in {'menu-source','review-required'} and o['sourceUrl'] not in BRANDS[brand].get('milkSources', [])]
    menu_status = 'partial' if rows else 'review' if menu_pages else 'failed'
    milk_status = next((s for s in ('verified','unavailable','native') if any(m['status'] == s for m in recipe_milk)), 'brand-evidence' if any(o.get('kind') == 'brand-policy' for o in observations) else 'unknown')
    return dict(rows=rows, milk=milk, observations=observations, status=menu_status, details=dict(menuStatus=menu_status, milkStatus='partial' if scoped_milk else milk_status, parsedRecipes=count, publishedRows=len(rows), conflicts=conflicts, errors=errors, retainsUnmatchedPrevious=True))
