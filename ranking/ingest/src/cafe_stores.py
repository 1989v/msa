"""Nationwide SOHO public-store batch. Never called by nearby requests.

Official contract: https://www.data.go.kr/data/15012005/openapi.do
All raw fields remain in raw; mapping is a separately versioned projection.
No fixture fallback and no partial write, including an exhausted call budget.
"""
from __future__ import annotations
import argparse
from datetime import date, datetime, timezone
import json
import math
import os
from pathlib import Path
import re
import time
import unicodedata
from urllib.parse import urlencode, quote, unquote
from urllib.error import HTTPError
from urllib.request import urlopen
from src import ranking_client

RULE_VERSION = 'cafe-alias-v6'
BASE = 'https://apis.data.go.kr/B553077/api/open/sdsc2'
# Nationwide category pagination includes bakery/donut stores. Official KSIC retail classes.
CATEGORIES = ('I21201', 'I21001')  # coffee shops / bakeries (2023 classification)
BRANDS = {
 'starbucks': ('스타벅스', ('스타벅스', 'starbucks')),
 'twosome': ('투썸플레이스', ('투썸플레이스', '투섬플레이스', '투썸', 'atwosomeplace', 'twosomeplace')),
 'ediya': ('이디야', ('이디야커피', '이디야', '이디아커피', '이디아', 'ediya')),
 'mega': ('메가MGC커피', ('메가mgc커피', '메가엠지씨커피', '메가엠지시커피', '메가엠지씨', '메가커피', 'megacoffee', 'megamgccoffee')),
 'compose': ('컴포즈커피', ('컴포즈커피', '컴포즈', 'composecoffee')),
 'paik': ('빽다방', ('빽다방', 'paikdabang')),
 'theventi': ('더벤티', ('더벤티', '더밴티', 'theventi')),
 'dunkin': ('던킨', ('던킨도너츠', '던킨', 'dunkindonuts', 'dunkin')),
 'parisbaguette': ('파리바게뜨', ('파리바게뜨', '파리바게트', '파리바게드', '파리바케뜨', '파리바케트', 'parisbaguette')),
 'gongcha': ('공차', ('공차', 'gongcha')),
 'paulbassett': ('폴바셋', ('폴바셋', '바리스타폴바셋', 'paulbassett')),
 'hollys': ('할리스', ('할리스커피', '할리스', 'hollyscoffee', 'hollys')),
 'pascucci': ('파스쿠찌', ('카페파스쿠찌', '파스쿠찌', 'caffepascucci', 'pascucci')),
 'uzi': ('우지커피', ('우지커피', 'oozycoffee')),
 'mammoth': ('매머드커피', ('매머드커피', '메머드커피', 'mammothcoffee')),
 'mammothexpress': ('매머드익스프레스', ('매머드익스프레스', '메머드익스프레스', '매머드커피익스프레스', '메머드커피익스프레스', 'mammothexpress')),
 'coffeebean': ('커피빈', ('커피빈', 'coffeebean')),
 'dalkomm': ('달콤커피', ('달콤커피', 'dalkommcoffee', 'dalkomm')),
 'coffeebanhada': ('커피에반하다', ('커피에반하다', 'coffeebanhada')),
 'yogerpresso': ('요거프레소', ('요거프레소', 'yogerpresso')),
 'coffeebay': ('커피베이', ('커피베이', 'coffeebay')),
 'banapresso': ('바나프레소', ('바나프레소', '바나커피', 'banapresso')),
 'coffeenine': ('커피나인', ('커피나인', 'coffeenine')),
 'tenpercent': ('텐퍼센트커피', ('텐퍼센트스페셜티커피', '텐퍼센트커피', '텐퍼센트', 'tenpercentcoffee')),
 'tomntoms': ('탐앤탐스', ('탐앤탐스커피', '탐앤탐스', '탐엔탐스커피', '탐엔탐스', 'tomntoms')),
 'customcoffee': ('커스텀커피', ('커스텀커피', 'customcoffee')),
 'touslesjours': ('뚜레쥬르', ('뚜레쥬르', '뚜레주르', 'touslesjours')),
 'coffeeni': ('커피니', ('커피니', 'coffeeni')),
 'baekeok': ('백억커피', ('백억커피',)),
 'angelinus': ('엔제리너스', ('엔제리너스커피', '엔제리너스', '엔젤리너스커피', '엔젤리너스', 'angelinus')),
 'hasamdong': ('하삼동커피', ('하삼동커피', '하삼동')),
 'theliter': ('더리터', ('더리터', 'theliter')),
 'palgongtea': ('팔공티', ('팔공티', 'palgongtea')),
 'droptop': ('드롭탑', ('카페드롭탑', '드롭탑', 'droptop')),
 'blushaak': ('블루샥', ('블루샥', 'blushaak')),
 'cafegate': ('카페게이트', ('카페게이트', 'cafegate')),
 'dessert39': ('디저트39', ('디저트39', '디저트삼구', 'dessert39')),
 'caffetiamo': ('카페띠아모', ('카페띠아모', '까페띠아모', '띠아모', 'caffetiamo')),
 'caffebene': ('카페베네', ('카페베네', '까페베네', 'caffebene')),
}
# Explicit collisions, affiliates and businesses that are not the target brand.
EXCLUDE = ('스타벅스인테리어', '메가커피머신', '메가커피아카데미', '이디야커피랩교육', '파리바게뜨물류', '던킨물류', '커피니쉬', '커피니스', '커피니어바이', '커피니즈', '쁘띠아모', '띠아모플라워', '띠아모베이커리', '카페베네치아', '까페베네치아', '카페베네딕트', '커피빈스', '커피베이크', '커피베이커', '커피베이킹', '커피빈본사', '할리스에프앤비', '배송비')
# Short or ordinary-word aliases: only a trade name that begins with them counts (하바나커피숍, 하이디아웃).
PREFIX_ONLY = ('컴포즈', '이디아', '투썸', '바나커피', '커피니', '하삼동')
# Operating-company names registered next to the trade name (엠즈씨드폴바셋MBC몰파크점).
OPERATORS = ('엠즈씨드', '파리크라상')
# Never a store even with a branch-like ending / place-name words that are fine inside a branch name.
NOT_STORE = ('풍카페', '컨셉', '머신', '인테리어', '용품', '아카데미')
AMBIGUOUS = ('스타일', '물류', '학원', '교육', '유통')
PLACE_WORDS = re.compile('유통(?:단지|상가|센터|지구|복합)|학원(?:가|사거리)|교육(?:청|지원청|센터|도시)|물류(?:단지|센터|터미널)')

RATE_LIMIT_WAITS = (4, 8, 16)

def normalize(value):
 return re.sub(r'[\s·._()\-]', '', unicodedata.normalize('NFKC', str(value or '')).casefold())

def mapping(row, categories=CATEGORIES):
 name = normalize(row.get('bizesNm'))
 if any(normalize(value) in name for value in EXCLUDE): return None, 'UNMAPPED'
 for operator in OPERATORS: name = name.replace(normalize(operator), '')
 prefix_only = {normalize(alias) for alias in PREFIX_ONLY}
 found = {}
 for slug, (_, aliases) in BRANDS.items():
  hits = [alias for alias in map(normalize, aliases) if (name.startswith(alias) if alias in prefix_only else alias in name)]
  if hits: found[slug] = max(hits, key=len)
 # A longer brand name wins over a brand whose name it contains (매머드커피익스프레스 is not 매머드커피).
 mentions = [slug for slug, alias in found.items() if not any(other != alias and alias in other for other in found.values())]
 if len(mentions) != 1: return None, 'REVIEW' if mentions else 'UNMAPPED'
 slug = mentions[0]; alias = found[slug]
 before, _, suffix = name.partition(alias)
 # 상가정보는 가맹본부 이름(비알코리아·커피빈코리아)의 뒷부분을 지점명 칸에 넣기도 한다.
 branch = normalize(row.get('brchNm'))
 if branch == '코리아': branch = ''
 local = suffix + branch
 ambiguous = not suffix.endswith('점') and any(word in suffix and word in PLACE_WORDS.sub('', local) for word in AMBIGUOUS)
 suspicious = ambiguous or suffix == '풍' or any(word in name for word in NOT_STORE)
 # 업종이 카페·제과인 상호가 브랜드명으로 시작하면 지점명이 빠져 있어도 매장이다.
 # 앞에 운영사·지역명이 붙은 상호는 지점 표기가 있을 때만 확정한다.
 approved = not before or local.endswith('점')
 code = str(row.get('indsSclsCd') or '')
 return slug, 'CONFIRMED' if code in categories and approved and not suspicious else 'REVIEW'

def project(row, categories=CATEGORIES):
 slug, status = mapping(row, categories)
 if slug is None and status != 'REVIEW': return None
 lat, lng = float(row['lat']), float(row['lon'])
 if not (math.isfinite(lat) and math.isfinite(lng) and 33 <= lat <= 39 and 124 <= lng <= 132):
  raise ValueError('Source store coordinates invalid')
 sid = str(row.get('bizesId') or '')
 if not sid or sid.startswith('SAMPLE'): raise ValueError('Source store key invalid')
 district = str(row.get('signguCd') or '')
 return dict(storeKey=sid, brandSlug=slug, brandName=BRANDS[slug][0] if slug else None, storeName=row.get('bizesNm') or '',
  branchName=row.get('brchNm') or None, address=row.get('rdnmAdr') or row.get('lnoAdr') or '',
  latitude=lat, longitude=lng, areaCode=district+'00000' if len(district)==5 else None,
  mappingStatus=status, raw=dict(row))

def http_page(key, category, page):
 # Accept either portal encoding or decoding key exactly once. Never log URL/key/error body.
 params = urlencode(dict(divId='indsSclsCd', key=category, numOfRows=1000, pageNo=page, type='json'))
 url = f'{BASE}/storeListInUpjong?serviceKey={quote(unquote(key), safe="")}&{params}'
 for wait in (*RATE_LIMIT_WAITS, None):
  try:
   with urlopen(url, timeout=45) as response: payload = json.load(response)
   break
  except Exception as error:
   # The portal answers bursts with 429; anything else is a real failure.
   if wait is None or not isinstance(error, HTTPError) or error.code != 429:
    raise RuntimeError('SOHO transport/auth/quota failure; no snapshot published') from None
  time.sleep(wait)
 envelope = payload.get('response', payload)
 header = envelope.get('header', {})
 if str(header.get('resultCode', '')) not in ('00', '0', '0000'):
  raise RuntimeError('SOHO response rejected; no snapshot published')
 body = envelope.get('body', {})
 raw = body.get('items', [])
 if isinstance(raw, dict): raw = raw.get('item', [])
 if isinstance(raw, dict): raw = [raw]
 return int(body['totalCount']), raw or []

def discover_categories(key):
 params = urlencode(dict(indsLclsCd='I2',type='json'))
 url = f'{BASE}/smallUpjongList?serviceKey={quote(unquote(key), safe="")}&{params}'
 try:
  with urlopen(url,timeout=45) as response: payload=json.load(response)
  envelope=payload.get('response',payload)
  if str(envelope.get('header',{}).get('resultCode','')) not in ('00','0','0000'): raise ValueError()
  rows=envelope['body']['items']
  if isinstance(rows,dict): rows=rows.get('item',[])
  if isinstance(rows,dict): rows=[rows]
  coffee=[str(r['indsSclsCd']) for r in rows if re.search('커피|카페',str(r.get('indsSclsNm','')))]
  bakery=[str(r['indsSclsCd']) for r in rows if re.search('제과|빵|도넛|베이커',str(r.get('indsSclsNm','')))]
  if not coffee or not bakery: raise ValueError()
  return tuple(sorted(set(coffee+bakery)))
 except Exception: raise RuntimeError('SOHO taxonomy unavailable; no snapshot published') from None

def collect(fetch, budget=1000, categories=CATEGORIES):
 calls = 0; records = {}; totals = 0
 for category in categories:
  page = 1; expected = None; category_rows = set()
  while True:
   calls += 1
   if calls > budget: raise RuntimeError('SOHO batch call budget exhausted; no snapshot published')
   total, rows = fetch(category, page)
   if total <= 0 or (expected is not None and total != expected): raise ValueError('Empty or changing source count')
   expected = total
   expected_size = min(1000, total - (page-1)*1000)
   if len(rows) != expected_size: raise ValueError('Incomplete source page')
   for row in rows:
    sid = str(row.get('bizesId') or '')
    if not sid or sid in category_rows: raise ValueError('Missing or duplicate source key')
    category_rows.add(sid)
    projected = project(row, categories)
    if projected is not None: records[sid] = projected
   if page*1000 >= total: break
   page += 1
  if len(category_rows) != expected: raise ValueError('Source total mismatch')
  totals += expected
 projected = list(records.values())
 if not projected: raise ValueError('No target stores; preserving previous snapshot')
 return projected, totals

def _store(path, body):
 # A nationwide replace or reindex is one request; it takes minutes, not seconds.
 return ranking_client._post(path, body, timeout=900)

def index_only():
 """Rebuild the nearby index from the stored snapshot, without calling the public source again."""
 _store('/internal/ranking/cafe/stores/index', {})
 print('[RANKING] Cafe store index rebuilt from the stored snapshot')
 return 0

def run(fetch=None, send=None, areas=None, source_as_of=None):
 key = os.environ.get('SOHO_API_KEY') or os.environ.get('DATA_GO_KR_KEY')
 if not key and fetch is None:
  print('[RANKING] Cafe stores not enabled: SOHO_API_KEY required; apply https://www.data.go.kr/data/15012005/openapi.do')
  return 0
 step = 'source date'
 try:
  # SOHO storeListInUpjong exposes no dataset-as-of field in its published schema.
  # Accept the operator's verified source release date explicitly; never use fetchedAt
  # or the area's unrelated center-source date as a substitute.
  source_date = date.fromisoformat(source_as_of) if source_as_of else None
  if source_date and source_date > datetime.now(timezone.utc).date():
   raise ValueError('Future source date')
  step = 'category list'
  categories = CATEGORIES if fetch else discover_categories(key)
  step = 'store pages'
  stores, total = collect(fetch or (lambda category,page: http_page(key,category,page)), budget=999, categories=categories)
  step = 'area list'
  if areas is None:
   areas = json.loads((Path(__file__).parent / 'data' / 'cafe_areas.json').read_text())
  # Only show regions whose code actually occurs in this SOHO snapshot. Source vintages may differ.
  covered = {store['areaCode'] for store in stores}
  districts = [a for a in areas if a['level'] == 'DISTRICT' and a['code'] in covered]
  parents = {a['parentCode'] for a in districts}
  areas = [a for a in areas if a['level'] == 'PROVINCE' and a['code'] in parents] + districts
  now = datetime.now(timezone.utc).isoformat()
  snapshot = dict(version=now.replace(':','-').replace('+','-'), complete=True, sourceAsOf=source_date.isoformat() if source_date else None,
   fetchedAt=now, mappingRuleVersion=RULE_VERSION, sourceTotal=total, receivedTotal=total,
   stores=stores, areas=areas or [])
  send = send or _store
  step = 'publish'
  send('/internal/ranking/cafe/stores/bulk', snapshot)
  step = 'index'
  send('/internal/ranking/cafe/stores/index', {})
 except Exception as error:
  # urllib exceptions can include authentication URL: log the step, the exception type and an HTTP status, never the message.
  status = f' {error.code}' if isinstance(error, HTTPError) else ''
  kept = 'snapshot saved, previous index retained; rerun with --index-only' if step == 'index' else 'previous complete snapshot retained'
  print(f'[RANKING] Cafe store batch rejected at {step} ({type(error).__name__}{status}); {kept}')
  return 1
 print(f'[RANKING] Cafe store snapshot published: {len(stores)} candidates, {total} source rows')
 return 0

def main(argv=None):
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--areas', type=Path, help='Reviewed official legal-area codes and center-source manifest, never inferred store centroid')
 parser.add_argument('--source-as-of', help='Verified SOHO dataset release date (YYYY-MM-DD), never the collection date')
 parser.add_argument('--index-only', action='store_true', help='Rebuild the nearby index from the stored snapshot only')
 args=parser.parse_args(argv)
 if args.index_only: return index_only()
 return run(areas=json.loads(args.areas.read_text()) if args.areas else None, source_as_of=args.source_as_of or os.environ.get('SOHO_SOURCE_AS_OF'))

if __name__ == '__main__':
 raise SystemExit(main())
