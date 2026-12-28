import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from cafe_brands_a import _number, _parse, _merge_rows, _product_milk, _starbucks, collect
from cafe_brands_a import _starbucks_named_milk, STARBUCKS_SOY_ARTICLE, STARBUCKS_OAT_ARTICLE


class CafeBrandsATest(unittest.TestCase):
    def test_named_starbucks_soy_statement_never_promotes_recipe(self):
        html = '<span class="date">2026.01.28</span><td>제주 말차 라떼 + 말차 파우더 마음껏 추가. 여기에 우유를 두유나 오트밀크로 바꾼다면</td>'
        records = _starbucks_named_milk(html, STARBUCKS_SOY_ARTICLE, '2026-12-07', ['제주 말차 라떼'])
        record = records[0]
        self.assertEqual([r['observedOptions'] for r in records], [['soy'], ['oat']])
        self.assertEqual((record['scope'], record['menuName'], record['observedOptions']), ('product', '제주 말차 라떼', ['soy']))
        self.assertEqual(record['sourcePublishedAt'], '2026-01-28')
        self.assertTrue(record['currentMenuObserved'])
        self.assertEqual(record['options'], [])
        self.assertNotIn('drinkKey', record)
        self.assertNotIn('temperature', record)
        absent = _starbucks_named_milk(html, STARBUCKS_SOY_ARTICLE, '2026-12-07', [])[0]
        self.assertFalse(absent['currentMenuObserved'])
        self.assertEqual(_starbucks_named_milk(html.replace('제주 말차 라떼', '다른 라떼'), STARBUCKS_SOY_ARTICLE, '2026-12-07', []), [])

    def test_dated_named_oat_claim_excludes_native_and_keeps_literal_names(self):
        html = '<span class="date">2021.10.20</span><p>오트 밀크를 기본 우유로 하는 ‘콜드 브루 오트 라떼’</p><p>오트 밀크로 변경이 가능한 음료 중 가장 인기 있는 음료는 ‘카페 라떼’이며 이어서 ‘디카페인 라떼’, ‘블론드 라떼’, ‘스타벅스 돌체 라떼’ ‘카라멜 마키아또’ 순으로 나타났다.</p>'
        records = _starbucks_named_milk(html, STARBUCKS_OAT_ARTICLE, '2026-12-07', ['카페 라떼'])
        self.assertEqual(len(records), 5)
        self.assertTrue(all(r['sourcePublishedAt'] == '2021-10-20' and r['options'] == [] for r in records))
        self.assertEqual([r['menuName'] for r in records if r['currentMenuObserved']], ['카페 라떼'])
        self.assertNotIn('콜드 브루 오트 라떼', [r['menuName'] for r in records])

    def test_starbucks_detail_insertion_then_list_refresh_has_no_delta(self):
        url = 'https://www.starbucks.co.kr/menu/drink_view.do?product_cd=123'
        props = {'사이즈':'Tall', '용량':'355ml', '칼로리':'90kcal',
                 '포화지방':'1.8g', '당류':'14g', '단백질':'1g',
                 '나트륨':'20mg', '카페인':'230mg'}
        product = {'@graph':[{'@type':'Product', 'category':'음료', 'name':'샘플 라떼',
                              'additionalProperty':[{'name':k, 'value':v} for k,v in props.items()]}]}
        detail = ('<script type="application/ld+json">' + json.dumps(product) + '</script>'
                  '<select id="delegateSize"><option>Tall(톨) / 355ml</option></select>').encode()
        item = dict(product_CD='123', product_NM='샘플 라떼', kcal='90', sat_FAT='1.8',
                    sugars='14', protein='1', sodium='20', caffeine='230')
        requests = []
        def fetch(source, **kwargs):
            requests.append(source)
            return json.dumps({'list':[item]}).encode() if source.endswith('productListAjax.do') else detail
        rows, _, errors = _starbucks(fetch, [], 'result="W0001"', '2026-12-07')
        self.assertEqual(errors, [])
        inserted, = rows
        self.assertEqual(inserted['sourceUrl'], url)
        self.assertEqual(inserted['rawNutrition']['칼로리'], '90kcal')
        self.assertEqual(inserted['rawNutrition']['열량'], '90kcal')
        previous = dict(inserted, drinkKey='existing')
        requests.clear()
        rows, _, errors = _starbucks(fetch, [previous], 'result="W0001"', '2026-12-14')
        patch, = rows
        self.assertEqual(errors, [])
        self.assertEqual(len(requests), 1)
        self.assertEqual(patch['drinkKey'], previous['drinkKey'])
        for field, value in patch['fields'].items():
            if field == 'rawNutrition':
                self.assertEqual(dict(previous[field], **value), previous[field])
            else:
                self.assertEqual(value, previous[field])

    def test_units_are_not_invented(self):
        for raw in ['-', '10', '10cal', '1g미만', '10-20kcal']:
            self.assertIsNone(_number(raw, 'kcal'))
        self.assertEqual(_number('(12.5mg)', 'mg'), 12.5)

    def test_mega_explicit_temperature_and_source_values(self):
        html = '''<li><div class="cont_gallery_list_label">ICE</div><div class="inner_modal"><div class="cont_text_title">예시 라떼</div><div>컵용량 : 591ml</div><div>1회 제공량 300kcal</div><ul><li>당류 20g</li><li>카페인 -</li></ul></div></li>'''
        row, = _parse('mega', html, 'https://mega-mgccoffee.com/menu/menu.php')
        self.assertEqual(row['temperature'], 'ICE')
        self.assertEqual(row['volumeMl'], 591)
        self.assertEqual(row['sugarG'], 20)
        self.assertNotIn('caffeineMg', row)
        self.assertEqual(row['caffeineStatus'], 'UNDISCLOSED')

    def test_exact_product_option_can_become_verified(self):
        html = '<ul><li><div class="cont_gallery_list_label">ICE</div><div class="inner_modal"><div class="cont_text_title">라떼</div><p>우유 선택 일반우유 / 오트</p></div></li></ul>'
        row = dict(menuName='라떼', temperature='ICE', sizeLabel=None, caffeineStatus='DISCLOSED', caffeineMg=20)
        previous = dict(row, drinkKey='exact')
        evidence, = _product_milk('mega', html, 'https://mega-mgccoffee.com/menu/', [row], [previous])
        self.assertEqual(evidence['status'], 'verified')
        self.assertEqual(evidence['options'], ['oat'])
        self.assertEqual(evidence['drinkKey'], 'exact')
        self.assertEqual(evidence['quote'], '우유 선택 일반우유 / 오트')
        self.assertEqual(_product_milk('mega', html, 'https://mega-mgccoffee.com/menu/', [row], [dict(previous, sizeLabel='L')]), [])

    def test_product_blanket_negative_is_distinct(self):
        html = '<div class="product-info"><p>우유 변경 불가</p></div>'
        row = dict(menuName='라떼', temperature='HOT', sizeLabel=None, caffeineStatus='DISCLOSED')
        evidence, = _product_milk('parisbaguette', html, 'https://www.paris.co.kr/product/latte/', [row], [dict(row, drinkKey='exact')])
        self.assertEqual(evidence['status'], 'unavailable')
        self.assertEqual(evidence['options'], [])

    def test_ediya_hidden_example_template_is_not_a_menu(self):
        html = '<div class="pro_detail" id="new_pro_detail"><h2>카페 아메리카노</h2><dl><dt>카페인</dt><dd>(22mg)</dd></dl></div>'
        self.assertEqual(_parse('ediya', html, 'https://www.ediya.com/contents/drink.html'), [])

    def test_venti_representative_size_is_not_fanned_out(self):
        html = '<p class="tit"><span>녹차</span></p><div class="txt">영양성분 및 성분별 기준치 : 라지(600ml) 사이즈 아이스(ICED) 기준</div><table><tr>' + ''.join('<th>' + x + '</th>' for x in ['1회 제공량','열량(kcal)','당류(g)','단백질(g)','포화지방(g)','나트륨(mg)','카페인(mg)','알레르기']) + '</tr><tr>' + ''.join('<td>' + x + '</td>' for x in ['라지(600ml) 점보(960ml)','0','0 (0%)','0 (0%)','0.0 (0.0%)','0 (0%)','0','-']) + '</tr></table>'
        row, = _parse('theventi', html, 'https://www.theventi.co.kr/new2022/menu/all-view.new.html?uid=1')
        self.assertEqual((row['sizeLabel'], row['temperature'], row['volumeMl']), ('라지','ICE',600))
        self.assertEqual(row['caffeineMg'], 0)

    def venti(self, name, note, cells, uid='1'):
        heads = ['1회 제공량','열량(kcal)','당류(g)','단백질(g)','포화지방(g)','나트륨(mg)','카페인(mg)','알레르기']
        return '<p class="tit"><span>' + name + '</span></p><div class="txt">' + note + '</div><table><tr>' + ''.join('<th>' + x + '</th>' for x in heads) + '</tr><tr>' + ''.join('<td>' + x + '</td>' for x in cells) + '</tr></table>'

    def venti_rows(self, name, note, cells):
        return _parse('theventi', self.venti(name, note, cells), 'https://www.theventi.co.kr/new2022/menu/all-view.new.html?uid=1')

    def test_venti_temperature_comes_only_from_printed_wording(self):
        basis = '*영양성분 및 성분별 기준치 : 라지(600ml) 사이즈 기준 '
        cells = ['라지(600ml) 점보(960ml)','160','11 (11%)','8 (14%)','5.2 (34.7%)','113 (6%)','222 (고카페인)','우유']
        row, = self.venti_rows('카페라떼 (라지/점보)', basis + '**HOT 음료나 점보 사이즈(960ml) 영양성분은 공지사항 내 게시물 확인 부탁드립니다.', cells)
        self.assertEqual((row['temperature'], row['sizeLabel'], row['caffeineMg']), ('ICE', '라지', 222))
        row, = self.venti_rows('카페라떼 (라지/점보)', basis + '**점보 사이즈(960ml) 영양성분은 공지사항 내 게시물 확인 부탁드립니다.', cells)
        self.assertIsNone(row['temperature'])
        row, = self.venti_rows('디카페인 핫 아메리카노 (라지)', basis, cells)
        self.assertEqual(row['temperature'], 'HOT')
        row, = self.venti_rows('제로 매실 아이스티', '', ['라지 (600ml)'] + cells[1:])
        self.assertEqual(row['temperature'], 'ICE')

    def test_venti_labelled_cells_become_separate_variants(self):
        rows = self.venti_rows('공주 밤라떼', '*영양성분 및 성분별 기준치 : 라지(600ml) 사이즈 기준', ['라지 (600ml)','495) (Hot) / 446 (Iced','52 (52%) (Hot) / 48 (48%) (Iced)','10 (18%) (Hot) / 7 (13%) (Iced)','14 (94%) (Hot) / 12 (83%) (Iced)','177 (9%) (Hot) / 140 (7%) (Iced)','(고카페인) 144','우유'])
        self.assertEqual({(r['temperature'], r['kcal'], r['sugarG'], r['sodiumMg'], r['caffeineMg']) for r in rows}, {('HOT', 495, 52, 177, 144), ('ICE', 446, 48, 140, 144)})
        rows = self.venti_rows('스윗 망고요거라떼 (미디엄/라지)', '', ['미디엄 420 ml / 라지 600 ml','미디엄 214 / 라지 299','미디엄 34 (34%) / 라지 48 (48%)','미디엄 5 (9%) / 라지 7 (12%)','미디엄 3.6 (23.9%) / 라지 4.9 (32.4%)','미디엄 93 (5%) / 라지 128 (6%)','-','미디엄 우유 / 라지 우유'])
        self.assertEqual({(r['sizeLabel'], r['volumeMl'], r['kcal'], r['allergens']) for r in rows}, {('미디엄', 420, 214, '우유'), ('라지', 600, 299, '우유')})

    def test_venti_unlabelled_value_is_not_copied_to_each_temperature(self):
        rows = self.venti_rows('밤라떼', '', ['라지 (600ml)','495 (Hot) / 446 (Iced)','52 (52%)','10 (18%)','14 (94%)','177 (9%)','-','우유'])
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0]['temperature'])
        self.assertNotIn('kcal', rows[0])

    def test_venti_new_menu_tab_adds_drinks_but_not_food(self):
        base = 'https://www.theventi.co.kr/new2022/menu/'
        cells = ['라지 (600ml)','265','64 (64%)','1 (2%)','-','10 (1%)','-','-']
        names = {'581': '리얼 딸기 비타민 주스', '555': '별미 냉 초계국수', '559': '화이트치즈팝콘', '402': '쿠키앤크림프라페 (라지/점보)', '9': '초코 쿠키'}
        def fetch(url):
            if 'uid=' in url:
                return self.venti(names[url.split('uid=')[1]], '', cells).encode()
            if url.endswith('mode=1'):
                return ''.join('<a href="/new2022/menu/all-view.new.html?uid=' + u + '">x</a>' for u in names).encode()
            return b'<a href="?mode=1">new</a>'
        found = [r['menuName'] for r in collect('theventi', fetch, [])['rows']]
        self.assertEqual(sorted(found), ['리얼 딸기 비타민 주스', '쿠키앤크림프라페 (라지/점보)'])

    def test_uzi_official_name_does_not_invent_nutrition(self):
        row, = _parse('uzi', '<div id="caption_1"><h4>깻페라떼 (10oz)</h4><p>라떼</p></div>', 'https://oozycoffee.com/coffee')
        self.assertEqual(row['sizeLabel'], '10oz')
        self.assertEqual(row['caffeineStatus'], 'UNDISCLOSED')
        self.assertNotIn('kcal', row)
        self.assertNotIn('volumeMl', row)

    def test_paris_weight_never_becomes_ml(self):
        html = '<h1 class="product-name">아이스 라떼</h1><div class="product-nutrition">총 내용량: 465g · 칼로리(kcal): 315 · 당류(g): 31</div>'
        row, = _parse('parisbaguette', html, 'https://www.paris.co.kr/product/latte-iced/')
        self.assertEqual(row['kcal'], 315)
        self.assertNotIn('volumeMl', row)
        self.assertEqual(row['servingBasis'], '총 내용량: 465g')

    def test_delta_never_copies_effective_previous_fields(self):
        row = dict(brandSlug='mega', menuName='test', temperature='ICE', sizeLabel=None, caffeineStatus='ZERO', rawNutrition={'카페인':'0mg'}, sourceUrl='https://mega-mgccoffee.com/menu/', caffeineMg=0)
        prior = dict(row, drinkKey='key', sugarG=777, rawNutrition={'other':'old'})
        result, = _merge_rows([row], [prior], '2026-12-07')
        self.assertEqual(result['drinkKey'], 'key')
        self.assertNotIn('sugarG', result['fields'])
        self.assertEqual(result['fields']['rawNutrition'], {'카페인':'0mg'})

    def test_conflicting_variant_values_are_withheld(self):
        row = dict(brandSlug='ediya', menuName='test', temperature=None, sizeLabel=None, caffeineStatus='DISCLOSED', rawNutrition={'카페인':'20mg'}, sourceUrl='https://www.ediya.com/')
        self.assertEqual(_merge_rows([row, dict(row, rawNutrition={'카페인':'30mg'})], [], '2026-12-07'), [])

    def test_unmatched_previous_is_not_deleted(self):
        self.assertEqual(_merge_rows([], [{'drinkKey':'old'}], '2026-12-07'), [])

    def test_native_mention_is_never_substitution(self):
        result = collect('uzi', lambda url: '<h4>오트 라떼</h4><p>오트밀크를 더한 라떼</p>'.encode(), [])
        self.assertTrue(result['milk'])
        self.assertTrue(all(x['status'] == 'unknown' and x['options'] == [] for x in result['milk']))
        self.assertEqual(result['rows'], [])

    def test_one_failed_seed_does_not_stop_brand(self):
        def fetch(url):
            if 'coffee' in url:
                raise OSError('blocked')
            return b'<html></html>'
        result = collect('paik', fetch, [])
        self.assertEqual(len(result['details']['errors']), 1)
        self.assertEqual(len(result['observations']), 2)

    def test_new_row_contains_required_dto_fields(self):
        row = dict(brandSlug='mega', menuName='test', temperature=None, sizeLabel=None, caffeineStatus='UNDISCLOSED', rawNutrition={'열량':'10kcal'}, kcal=10, sourceUrl='https://mega-mgccoffee.com/menu/')
        new, = _merge_rows([row], [], '2026-12-07')
        self.assertEqual(new['checkedAt'], '2026-12-07')
        self.assertEqual(new['brandName'], '메가MGC커피')


if __name__ == '__main__':
    unittest.main()

class EdiyaNewsroomMilkTest(unittest.TestCase):
    primary = '<div class="board_view_title"><p>[뉴스1] 이디야커피, 봄 시즌 음료 2종 출시</p><p>2023-03-14</p></div><div class="board_view_con"><a href="https://www.news1.kr/articles/4980677">기사보기</a></div>'
    paragraph = '이디야커피는 이번 신제품과 함께 우유를 대체할 수 있는 오트(귀리) 옵션을 도입하며 고객 선택권을 한층 더 넓힌다. 전국 이디야커피 매장에서 카페라떼, 바닐라라떼, 토피넛라떼 등 우유가 들어가는 모든 음료를 오트(귀리)로 변경할 수 있으며 기존 음료에 500원을 추가하면 된다.'

    def report(self, text=None, ident=4980677, published='2023.03.14 오전 08:39'):
        return ('<script id="__NEXT_DATA__" type="application/json">' + json.dumps({'props': {'pageProps': {'id':str(ident), 'articleView': {'id':ident,'title':'이디야커피, 봄 시즌 음료 2종 출시', 'pubdate_at':published, 'contentArrange':[{'type':'text','content':text or self.paragraph}]}}}}) + '</script>').encode()

    def test_historical_named_drinks_require_exact_brand_selected_report(self):
        from src.cafe_brands_a import _ediya_linked_oat, EDIYA_OAT_REFERENCE, EDIYA_OAT_NEWSROOM
        fetched = []
        def fetch(url):
            fetched.append(url)
            return self.report()
        milk = _ediya_linked_oat(self.primary, fetch, '2026-12-07')
        self.assertEqual(fetched, [EDIYA_OAT_REFERENCE])
        self.assertEqual([r['menuName'] for r in milk], ['카페라떼','바닐라라떼','토피넛라떼'])
        self.assertTrue(all(r['sourceUrl'] == EDIYA_OAT_NEWSROOM and r['sourcePublishedAt']=='2023-03-14' and r['observedAvailability']=='historical-named-product' for r in milk))
        self.assertTrue(all(r['options']==[] and r['observedOptions']==['oat'] and 'drinkKey' not in r and '500원' not in r['quote'] for r in milk))

    def test_missing_or_changed_brand_anchor_date_and_identity_fail_closed(self):
        from src.cafe_brands_a import _ediya_linked_oat
        for primary in (self.primary.replace('href=', 'data-href='), self.primary.replace('https://','http://'),self.primary.replace('4980677','4980678'),self.primary.replace('2023-03-14','2026-03-14')):
            def forbidden(url): self.fail('No reference fetch without verified brand anchor')
            self.assertEqual(_ediya_linked_oat(primary, forbidden, '2026-12-07'), [])
        for report in (self.report(ident=4980678), self.report(published='2026.03.14 오전 08:39'), self.report(text='우유 알레르기 오트 카페라떼'), self.report(text=self.paragraph.replace('변경할 수 있으며','변경할 수 없으며')),self.report(text=self.paragraph.replace('토피넛라떼','토피넛 아이스크림'))):
            self.assertEqual(_ediya_linked_oat(self.primary, lambda url:report, '2026-12-07'), [])
