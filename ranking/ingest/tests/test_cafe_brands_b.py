"""Small authored examples exercise source layouts, not a saved menu corpus."""
import unittest
from src import cafe_brands_b as b


class BrandCollectorTest(unittest.TestCase):
    def parse(self, slug, html, url='https://example.test/menu'):
        return b.PARSERS[slug](slug, b.Tree(html).root, url)[0]

    def test_13_brands_have_official_seed_hosts(self):
        self.assertEqual(len(b.BRANDS), 13)
        for config in b.BRANDS.values():
            self.assertTrue(config['seeds'])
            for url in config['seeds']:
                self.assertIn(b.urlsplit(url).hostname, config['hosts'])

    def test_scalar_ranges_and_limits_are_not_estimates(self):
        for text in ('-', '', '불검출', '10mg이하', '1g 미만', '1~2', '3cal'):
            self.assertIsNone(b._number(text), text)
        self.assertEqual(b._number('1,068.79 mg'), 1068.79)
        self.assertEqual(b._number('0.50(0.9%) g'), .5)

    def test_paul_real_size_mapping_and_no_comment_volume(self):
        html = '<div class="menuInfo"><div class="menuTit"><dt><span>Ice Latte</span>아이스 라떼</dt></div><ul class="info"><li>구분 Iced</li></ul><select id="pSize"><option value="S">Standard</option></select><div id="pSize_S"><span class="sizeMl">제공량(ml)<span>360</span></span><li><span class="tit">카페인(mg)</span><span class="num">10mg이하</span></li><li><span class="tit">열량(kcal)</span><span class="num">100</span></li></div></div>'
        row = self.parse('paulbassett', html)[0]
        self.assertEqual((row['menuName'], row['temperature'], row['sizeLabel'], row['volumeMl']), ('아이스 라떼', 'ICE', 'Standard', 360))
        self.assertIsNone(row['caffeineMg'])
        self.assertEqual(row['rawNutrition']['카페인(mg)'], '10mg이하')

    def test_rowspan_keeps_gong_nutrition_aligned(self):
        html = '<table><tr><th>메뉴명</th><th>구분</th><th>사이즈</th><th>컵 용량(ml)</th><th>열량(kcal)</th><th>카페인(mg)</th></tr><tr><td rowspan="2">티</td><td>COLD</td><td>L</td><td>473</td><td>10</td><td>0</td></tr><tr><td>HOT</td><td>L</td><td>414</td><td>20</td><td>2</td></tr></table>'
        rows = self.parse('gongcha', html)
        self.assertEqual([(r['menuName'], r['temperature'], r['caffeineMg']) for r in rows], [('티', 'ICE', 0), ('티', 'HOT', 2)])

    def test_mammoth_columns_do_not_convert_oz_or_blanks(self):
        html = '<div class="i_tit"><strong>라떼</strong></div><table><tr><th>구분</th><th>HOT(16oz)</th><th>ICE(22oz)</th></tr><tr><td>칼로리 (Kcal)</td><td>100</td><td>-</td></tr><tr><td>카페인 (mg)</td><td>20</td><td></td></tr></table>'
        rows = self.parse('mammoth', html)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['sizeLabel'], '16oz')
        self.assertIsNone(rows[0]['volumeMl'])

    def test_banhada_real_header_size_and_temperature(self):
        html = '<p class="menu_title">티<br><span>Tea</span></p><table><tr><th>ICED</th><th>톨<br><span>360ml(12oz)</span></th></tr><tr><td>열량(Kcal)</td><td>50</td></tr><tr><td>카페인(mg)</td><td>-</td></tr></table>'
        row = self.parse('coffeebanhada', html)[0]
        self.assertEqual((row['temperature'], row['sizeLabel'], row['volumeMl']), ('ICE', '톨', 360))
        self.assertIsNone(row['caffeineMg'])

    def test_banhada_scope_uses_detail_description_not_icecream_word(self):
        def root(name, english, description):
            return b.Tree('<p class="menu_title">' + name + '<span>' + english + '</span></p><p class="menu_sub">' + description + '</p>').root
        dessert = b._banhada_scope_review(root('망고젤리 바닐라 아이스크림', 'Mango Jelly Vanilla Ice Cream', '소프트에 망고 젤리가 어우러진 디저트'))
        self.assertEqual(dessert['kind'], 'non-beverage-excluded')
        conflict = b._banhada_scope_review(root('커피젤리 바닐라 아이스크림', 'Coffee Jelly Vanilla Ice Cream', '밀크쉐이크에 커피 젤리가 올라간 쉐이크'))
        self.assertEqual(conflict['kind'], 'beverage-scope-review')
        self.assertIsNone(b._banhada_scope_review(root('바닐라 아이스크림라떼', 'Vanilla Ice Cream Latte', '아이스크림을 올린 커피 음료')))

    def test_explicit_paul_dessert_and_bay_eaten_affogato_are_excluded(self):
        def paul(name, description):
            return b.Tree('<div class="menuTit"><dt>' + name + '</dt><dd>' + description + '</dd></div>').root
        review = b._paul_scope_review(paul('디카페인 밀크 소프트 아포가토', '진하고 부드럽게 즐길 수 있는 아이스크림 디저트'))
        self.assertEqual(review['kind'], 'non-beverage-excluded')
        self.assertIsNone(b._paul_scope_review(paul('아이스크림 카페라떼', '아이스크림을 올린 카페라떼 음료')))
        import json
        affogato = dict(name='아포가토', subcategory='커피', description='아이스크림에 에스프레소를 부어 먹어 커피와 아이스크림을 즐길 수 있는 제품', nutrition='열량(kcal) 128.1')
        latte = dict(name='아이스크림딸기라떼', subcategory='베이직라떼', description='아이스크림 풍미가 어우러진 라떼', nutrition='열량(kcal) 572.8')
        rows, _ = b._parse_bay('coffeebay', json.dumps({'content': [affogato, latte]}), 'url')
        self.assertEqual([row['menuName'] for row in rows], ['아이스크림딸기라떼'])

    def test_bean_missing_caffeine_is_not_zero(self):
        html = '<ul class="menu_list"><li><span class="kor">티</span><div class="info"><dl><dt>10</dt><dd>열량 Kcal</dd></dl></div></li></ul>'
        row = self.parse('coffeebean', html)[0]
        self.assertEqual(row['caffeineStatus'], 'UNDISCLOSED')
        self.assertIsNone(row['volumeMl'])

    def test_dalkomm_splits_each_size_not_last_value(self):
        html = '<li><p class="title">커피</p><div class="hover-info"><ul class="spec"><li><p>[Size : Regular]</p><p>제공량 355ml, 칼로리 6kcal, 카페인 136mg</p><p>[Size : Large]</p><p>제공량 473ml, 칼로리 8kcal, 카페인 204mg</p></li></ul></div></li>'
        rows = self.parse('dalkomm', html)
        self.assertEqual([(r['sizeLabel'], r['kcal']) for r in rows], [('Regular', 6), ('Large', 8)])

    def test_pascucci_posts_only_discovered_ids(self):
        seen = []
        def fetch(url, **kwargs):
            seen.append((url, kwargs))
            return b'<a data-productseq="2763"></a>' if 'productList' in url else b''
        result = b.collect('pascucci', fetch, [])
        self.assertTrue(any(k.get('data') == b'productSeq=2763' for _, k in seen))
        self.assertTrue(any(o['kind'] == 'layout-review-required' for o in result['observations']))

    def test_pascucci_literal_size_branches_and_g_not_ml(self):
        html = '<h1><strong>라떼</strong></h1><select id="sizeGubun"><option value="REGULAR">Regular<!-- 385ml --></option><option value="LARGE">Large</option></select><script>if($(this).val() == "REGULAR"){nutriHtml += "<li><p>300<small>g</small></p><span>총 내용량</span></li>";nutriHtml += "<li><p>240<small>kcal</small></p><span>kcal</span></li>";}else if($(this).val() == "LARGE"){nutriHtml += "<li><p>320<small>kcal</small></p><span>kcal</span></li>";}</script>'
        rows, _ = b._parse_pascucci('pascucci', b.Tree(html).root, 'https://www.pascucci.co.kr/product/productList.asp?typeCode=00100020', html)
        self.assertEqual([(r['sizeLabel'], r['kcal']) for r in rows], [('Regular', 240), ('Large', 320)])
        self.assertIsNone(rows[0]['volumeMl'])
        self.assertEqual(rows[0]['servingBasis'], '300g')

    def test_coffeebay_response_filters_food_and_does_not_infer_missing_caffeine(self):
        import json
        data = {'content': [{'name': '티(HOT/ICE)', 'subcategory': '주스&티', 'nutrition': '1회제공량(ml) 360, 열량(kcal) 30, 당류(g) 4, 단백질(g) 6.(11.9%)'}, {'name': '케이크', 'subcategory': '디저트', 'nutrition': '열량: 40kcal'}]}
        rows, _ = b._parse_bay('coffeebay', json.dumps(data), 'https://www.coffeebay.com/menu/coffeebay')
        self.assertEqual(len(rows), 2)
        self.assertEqual({r['temperature'] for r in rows}, {'HOT', 'ICE'})
        self.assertTrue(all(r['caffeineStatus'] == 'UNDISCLOSED' for r in rows))
        self.assertEqual(rows[0]['volumeMl'], 360)
        self.assertEqual(rows[0]['kcal'], 30)
        self.assertIsNone(rows[0]['proteinG'])

    def test_coffeebay_menu_bundles_are_not_parsed_as_html(self):
        from unittest.mock import patch
        import json
        script = 'config:{brandId:27};apiUrl:"https://brain.stg.togi.sh";html:"<div>"'
        api = json.dumps({'content': [{'name': '커피', 'subcategory': '커피', 'nutrition': '열량 10kcal 카페인 20mg'}]})
        def fetch(url):
            if '/menu/coffeebay' in url:
                return b'<script src="/_next/static/chunks/menu.js"></script>'
            return script.encode() if 'menu.js' in url else api.encode()
        with patch.object(b, 'Tree', wraps=b.Tree) as tree:
            result = b.collect('coffeebay', fetch, [])
        self.assertEqual(len(result['rows']), 1)
        parsed_inputs = [call.args[0] for call in tree.call_args_list]
        self.assertNotIn(script, parsed_inputs)
        self.assertNotIn(api, parsed_inputs)

    def tomntoms(self, *items):
        import json
        def fetch(url):
            return json.dumps({'data': {'elements': list(items) if 'page=1&' in url else []}}).encode()
        return b.collect('tomntoms', fetch, [])

    @staticmethod
    def tom_item(ident, title, **amounts):
        return {'id': ident, 'title': title, 'nutritional_ingredients': [{'name': k, 'amount': v} for k, v in amounts.items()]}

    def test_tomntoms_units_come_from_labels_and_missing_caffeine_stays_undisclosed(self):
        rows = self.tomntoms(
            {'id': 1, 'title': '아이스 라떼 ', 'nutritional_ingredients': [{'name': '1회 제공량[ml]', 'amount': '410'}, {'name': '열량[kal]', 'amount': '107'}, {'name': '카페인[mg]', 'amount': ''}]},
            self.tom_item(2, '딸기 스무디', **{'1회 제공량': '410ml', '열량': '176(휴게소 352.8)', '당류': '41(휴게소 70.6)', '카페인': '-'}),
            self.tom_item(3, '에스프레소', **{'1회 제공량': '30g', '열량': '5', '카페인': '79.24mg'}))['rows']
        self.assertEqual([(r['menuName'], r['temperature'], r['volumeMl'], r['kcal'], r['caffeineStatus']) for r in rows],
                         [('아이스 라떼', 'ICE', 410, 107, 'UNDISCLOSED'), ('딸기 스무디', None, 410, 176, 'UNDISCLOSED'), ('에스프레소', None, None, 5, 'DISCLOSED')])
        self.assertEqual(rows[1]['sugarG'], 41)

    def test_tomntoms_withholds_contradicting_rows_and_splits_same_name_by_volume(self):
        result = self.tomntoms(
            self.tom_item(1, '자몽 에이드', **{'1회 제공량': '410ml', '열량': '147', '당류': '217', '탄수화물': '17'}),
            self.tom_item(2, '아메리카노 레몬', **{'1회 제공량': '470ml', '열량': '170.81', '당류': '1', '탄수화물': '2'}),
            self.tom_item(3, '말차 라떼', **{'1회 제공량': '370ml', '열량': '319', '당류': '44', '탄수화물': '49', '단백질': '8', '지방': '10'}),
            self.tom_item(4, '말차 라떼', **{'1회 제공량': '470ml', '열량': '301', '당류': '43', '탄수화물': '48', '단백질': '7', '지방': '9'}),
            self.tom_item(5, '바닐라 라떼', **{'1회 제공량': '310ml', '열량': '231'}),
            self.tom_item(6, '바닐라 라떼', **{'1회 제공량': '310ml', '열량': '277'}))
        self.assertEqual([(r['menuName'], r['sizeLabel'], r['fatG']) for r in result['rows']], [('말차 라떼', '370ml', 10), ('말차 라떼', '470ml', 9)])
        self.assertEqual([o['menuName'] for o in result['observations'] if o['kind'] == 'nutrition-inconsistent'], ['자몽 에이드', '아메리카노 레몬'])

    def test_baekeok_pairs_each_temperature_with_its_own_table(self):
        table = lambda kcal: '<dl class="detail-list"><div class="list-item"><dt>칼로리 (kcal)</dt><dd>%s</dd></div><div class="list-item"><dt>당류 (g)</dt><dd>-</dd></div></dl>' % kcal
        detail = ('<div class="menu-modal-content"><span class="title-ko">아메리카노</span><button class="slide-btn">ICED</button><button class="slide-btn">HOT</button>'
                  '<dl class="detail-title"><dd>473ml</dd></dl><dl class="detail-title"><dd>380ml</dd></dl>' + table('9.89') + table('8.1') + '</div>')
        seen = []
        def fetch(url):
            seen.append(url)
            if '/detail/' in url:
                return detail.encode()
            more = '<button class="menu-more-btn"></button>' if url.endswith('coffee&page=1') else ''
            return ('<button class="menu-post-btn" data-menu-idx="306"></button>' + more).encode()
        rows = b.collect('baekeok', fetch, [])['rows']
        self.assertEqual([(r['temperature'], r['volumeMl'], r['kcal'], r['sugarG']) for r in rows], [('ICE', 473, 9.89, None), ('HOT', 380, 8.1, None)])
        self.assertEqual(sum(url.endswith('page=2') for url in seen), 1)
        self.assertEqual(sum('/detail/' in url for url in seen), 1)

    def test_hollys_alternative_size_annotation_is_not_separate_variant(self):
        html = '<div class="menu_info02"><span class="ft16B">제품영양정보 (1회 제공량 / Regular / 354ml 기준 (Grande / 472ml))</span><table><caption>라떼</caption><tr><th></th><th>칼로리</th><th>카페인</th></tr><tr><th>HOT</th><td>100kcal</td><td>-</td></tr></table></div>'
        rows = self.parse('hollys', html)
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['sizeLabel'], rows[0]['volumeMl']), ('Regular', 354))

    def test_milk_requires_explicit_replacement_for_exact_variant(self):
        variant = dict(brandSlug='paulbassett', menuName='라떼', temperature='HOT', sizeLabel='Standard', caffeineStatus='DISCLOSED', drinkKey='key')
        root = b._first(b.Tree('<div><p>오트 라떼</p><li>우유 선택 오리지널 / 저지방 / 락토프리 / 오트</li></div>').root, 'div')
        records = b._milk_evidence(root, 'https://official.test/product', [variant], [variant])
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['options'], ['low-fat', 'lactose-free', 'oat'])
        self.assertNotIn('오트 라떼', records[0]['quote'])
        self.assertEqual(b._milk_evidence(b.Tree('<p>오트 라떼</p>').root, 'url', [variant], [variant]), [])

    def test_new_recipe_key_matches_kotlin_existing_key_and_publishes_options(self):
        existing = dict(brandSlug='paulbassett', menuName='카페라떼', temperature='HOT', sizeLabel='Standard', caffeineStatus='DISCLOSED')
        kotlin_key = 'v1_AAtwYXVsYmFzc2V0dAAM7Lm07Y6Y652865a8AANIT1QACFN0YW5kYXJkAAlESVNDTE9TRUQ'
        self.assertEqual(b._drink_key(existing), kotlin_key)
        new = dict(existing, menuName='설향 딸기 라떼', temperature='ICE', volumeMl=360, kcal=280, sugarG=30, caffeineMg=0, caffeineStatus='ZERO')
        block = b._first(b.Tree('<div><li>우유 선택 오리지널 / 저지방 / 락토프리 / 오트</li></div>').root, 'div')
        record = b._milk_evidence(block, 'https://official.test/new', [new], [existing])[0]
        self.assertEqual(record['drinkKey'], b._drink_key(new))
        self.assertEqual(record['options'], ['low-fat', 'lactose-free', 'oat'])
        self.assertEqual(record['status'], 'verified')
        self.assertEqual(record['quote'], '우유 선택 오리지널 / 저지방 / 락토프리 / 오트')
        self.assertEqual(record['kcal'], 280)
        incomplete = dict(new)
        del incomplete['sizeLabel']
        self.assertEqual(b._milk_evidence(block, 'url', [incomplete], []), [])

    def test_key_uses_java_modified_utf8_for_nul_and_surrogate_pairs(self):
        row = dict(brandSlug='b', menuName='A\0😀', temperature=None, sizeLabel=None, caffeineStatus='ZERO')
        encoded = b._drink_key(row).removeprefix('v1_')
        payload = b.base64.urlsafe_b64decode(encoded + '=' * (-len(encoded) % 4))
        self.assertEqual(payload, b'\x00\x01b\x00\x09A\xc0\x80\xed\xa0\xbd\xed\xb8\x80\x00\x00\x00\x00\x00\x04ZERO')

    def test_single_fixed_milk_choice_is_native_not_substitution(self):
        v = dict(menuName='오트 라떼', temperature='ICE', sizeLabel='S', caffeineStatus='DISCLOSED', drinkKey='key')
        block = b._first(b.Tree('<div><li>우유 선택 오트</li></div>').root, 'div')
        records = b._milk_evidence(block, 'url', [v], [v])
        self.assertEqual(records[0]['status'], 'native')
        self.assertEqual(records[0]['nativeMilk'], 'oat')
        self.assertEqual(records[0]['options'], [])

    def test_negative_and_unknown_are_distinct(self):
        variant = dict(menuName='라떼', temperature='HOT', sizeLabel='S', caffeineStatus='DISCLOSED', drinkKey='key')
        records = b._milk_evidence(b._first(b.Tree('<div><p>오트 우유 변경 불가</p></div>').root, 'div'), 'url', [variant], [variant])
        self.assertEqual(records, [])
        block = b._first(b.Tree('<div><p>우유 선택 변경 불가</p></div>').root, 'div')
        unavailable = b._milk_evidence(block, 'url', [variant], [variant])
        self.assertEqual(unavailable[0]['status'], 'unavailable')
        self.assertEqual(unavailable[0]['options'], [])
        result = b.collect('gongcha', lambda _: b'', [])
        self.assertEqual(result['milk'][0]['status'], 'unknown')

    def test_milk_scope_native_ingredients_and_conditional_negation(self):
        v = dict(menuName='라떼', temperature='HOT', sizeLabel='S', caffeineStatus='DISCLOSED', drinkKey='key')
        for text in ('오트 변경 가능, 두유 변경 불가', '오트 우유는 일부 매장에 한해 선택 가능', '오트 라떼 위에 우유 휘핑크림'):
            block = b._first(b.Tree('<div><p>' + text + '</p></div>').root, 'div')
            self.assertEqual(b._milk_evidence(block, 'url', [v], [v]), [])
        block = b._first(b.Tree('<div><p>아몬드 시럽 라떼는 오트 밀크로 변경 가능</p></div>').root, 'div')
        self.assertEqual(b._milk_evidence(block, 'url', [v], [v])[0]['options'], ['oat'])
        root = b.Tree('<header>우유 선택 오트</header><div>라떼</div>').root
        self.assertEqual(b._milk_evidence(root, 'url', [v], [v]), [])

    def test_brand_and_store_options_keep_scope_and_publication_date(self):
        root = b.Tree('<div class="v_tit"><li>2025-06-02</li></div><div class="v_con"><p>저지방부터 두유, 아몬드 브리즈, 오트사이드까지!</p><p>매머드커피에는 우유 변경 옵션이 네 개나 있다는 사실</p></div>').root
        record = b._brand_milk_evidence('mammothexpress', root, 'url')[0]
        self.assertEqual(record['sourcePublishedAt'], '2025-06-02')
        self.assertEqual(record['observedOptions'], ['low-fat', 'soy', 'almond', 'oat'])
        self.assertFalse(record['appliesToRequestedBrand'])
        self.assertEqual(record['options'], [])

    def test_paul_current_faq_is_selected_drinks_only_not_recipe_evidence(self):
        html = '<div class="faqView"><p class="question">크라운오더 시 음료 옵션 변경 가능한가요?</p><div class="answer"><b>A</b><p>폴바셋은 우유또한 고객님의 기호에 따라 선택하여 이용하실 수 있습니다. (*일부음료에 한함) 우유는 오리지널우유/저지방우유/소화잘되는우유/오트중 선택하여 무료로 변경이 가능합니다. 추가 문의 사항은 고객센터로 문의 바랍니다.</p></div></div>'
        record = b._brand_milk_evidence('paulbassett', b.Tree(html).root, b.BRANDS['paulbassett']['milkSources'][0])[0]
        self.assertEqual((record['scope'], record['observedAvailability']), ('brand', 'brand-option-statement'))
        self.assertEqual(record['observedOptions'], ['low-fat', 'oat'])
        self.assertEqual(record['coverage'], 'crown-order-selected-drinks')
        self.assertIn('소화잘되는우유', record['sourceStatedMilkTypes'])
        self.assertEqual(record['options'], [])
        self.assertNotIn('drinkKey', record)
        self.assertIsNone(record['sourcePublishedAt'])
        self.assertEqual(b._brand_milk_evidence('paulbassett', b.Tree(html.replace('오트', '코코넛')).root, 'url'), [])

    def test_failure_has_dated_url_observation(self):
        def fetch(url):
            raise TimeoutError('inaccessible official origin')
        result = b.collect('mammothexpress', fetch, [])
        self.assertEqual(result['status'], 'failed')
        self.assertTrue(all(o.get('sourceUrl') and o.get('checkedAt') for o in result['observations']))

    def test_exact_previous_key_updates_and_identity_mismatch_review(self):
        html = '<table><tr><th>메뉴명</th><th>구분</th><th>사이즈</th><th>컵 용량(ml)</th><th>열량(kcal)</th><th>카페인(mg)</th></tr><tr><td>티</td><td>COLD</td><td>L</td><td>473</td><td>10</td><td>0</td></tr></table>'
        previous = [dict(brandSlug='gongcha', menuName='티', temperature='ICE', sizeLabel='L', caffeineStatus='ZERO', drinkKey='exact-key', kcal=20)]
        result = b.collect('gongcha', lambda _: html.encode(), previous)
        self.assertEqual(result['rows'][0]['drinkKey'], 'exact-key')
        self.assertEqual(result['rows'][0]['fields']['kcal'], 10)
        self.assertNotIn('caffeineStatus', result['rows'][0]['fields'])
        previous[0]['menuName'] = ' 티 '
        spaced = b.collect('gongcha', lambda _: html.encode(), previous)
        self.assertEqual(spaced['rows'], [])
        self.assertTrue(any(o['kind'] == 'identity-conflict' for o in spaced['observations']))
        previous[0]['menuName'] = '티'
        previous[0]['temperature'] = 'HOT'
        result = b.collect('gongcha', lambda _: html.encode(), previous)
        self.assertEqual(result['rows'], [])
        self.assertTrue(any(o['kind'] == 'identity-conflict' for o in result['observations']))


if __name__ == '__main__':
    unittest.main()

class CoffeeBeanLocatorTest(unittest.TestCase):
    def test_literal_parser_rejects_code(self):
        self.assertEqual(b._official_literal_rows("[{StoreNo:'140',StoreName:'실제 매장'}]"), [{'StoreNo':'140','StoreName':'실제 매장'}])
        for value in ("[{StoreNo:evil()}]", "[];alert(1)", "[{StoreNo:'1',StoreNo:'2'}]", "[{StoreNo:'1',}]", "[{StoreNo:'1'},]", "[{StoreNo:1}]", "[{StoreNo:'broken}]"):
            with self.assertRaises(ValueError, msg=value): b._official_literal_rows(value)

    def fixture(self, url):
        if url.endswith('app.asp'): return '<script src="/js/pages/store_pc.js"></script><script>var urlScript = "http://www.coffeebeankorea.com/store/store.asp?sNo=";</script>'
        if url.endswith('.js'): return 'store_local_data.asp store_data2.asp StoreLocal2 StoreSoymilk 두유'
        if url.endswith('store_local_data.asp'): return "[{StoreLocal:'서울'}]"
        if 'store_local_data.asp?' in url: return "[{StoreLocal:''},{StoreLocal:'A'},{StoreLocal:'B'}]"
        return "[{StoreNo:'140',StoreName:'실제 공식 매장명',StoreSoymilk:'1'},{StoreNo:'409',StoreName:'다른 공식 매장',StoreSoymilk:'1'},{StoreNo:'410',StoreName:'미표기',StoreSoymilk:'0'}]"

    def test_discovers_actual_names_ids_and_positive_metadata(self):
        milk, observations, details = b._collect_bean_stores(self.fixture)
        self.assertEqual([m['storeId'] for m in milk], ['140','409'])
        self.assertEqual(milk[0]['storeName'], '실제 공식 매장명')
        self.assertEqual(milk[0]['options'], [])
        self.assertEqual(milk[0]['observedOptions'], ['soy'])
        self.assertIn('StoreLocal2=', milk[0]['sourceUrl'])
        self.assertEqual(milk[0]['storeUrl'], 'https://www.coffeebeankorea.com/store/store.asp?sNo=140')
        self.assertEqual((details['storesExamined'],details['storesConfirmed']), (3,2))
        self.assertEqual(details['storeCoverage'], 'partial-official-listings')

    def test_rotates_leaf_requests_and_keeps_partial_positives(self):
        def fetch(url):
            if url.endswith('StoreLocal2=A'): raise RuntimeError('budget exhausted')
            return self.fixture(url)
        fetch.order_urls = lambda urls: list(reversed(urls))
        milk, observations, details = b._collect_bean_stores(fetch)
        self.assertEqual(len(milk), 2)
        self.assertEqual(details['storeSourceFailures'], 1)
        self.assertEqual(details['storeListingsExamined'], 1)

    def test_changed_locator_fails_closed(self):
        milk, _, details = b._collect_bean_stores(lambda url: '<p>두유 라떼</p>')
        self.assertEqual(milk, [])
        self.assertEqual(details['storeSourceFailures'], 1)
