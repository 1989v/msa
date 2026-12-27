import io
from contextlib import redirect_stdout
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from src import cafe_public_nutrition as nutrition


def item(name, **values):
    return {'FOOD_NM_KR': name, 'MAKER_NM': '바나프레소', 'FOOD_CAT1_NM': '음료 및 차류', 'SERVING_SIZE': '100mL', 'Z10500': '355.000mL',
            'RESEARCH_YMD': '2025-11-20', 'AMT_NUM1': '31.00', 'AMT_NUM7': '2.54', 'AMT_NUM100': '4.51', 'AMT_NUM4': '', **values}


class PublicNutritionTest(unittest.TestCase):
    def row(self, name, **values):
        return nutrition.to_row('banapresso', '바나프레소', item(name, **values), '2026-01-01')

    def test_name_parts(self):
        self.assertEqual(nutrition.parse_name('커피_카페 아메리카노 아이스(ICED) (Tall)'), ('커피', '카페 아메리카노', 'ICE', 'Tall'))
        self.assertEqual(nutrition.parse_name('커피_콜드브루 핫(HOT) (K(코끼리))'), ('커피', '콜드브루', 'HOT', 'K(코끼리)'))
        self.assertEqual(nutrition.parse_name('과ㆍ채주스_딸기 쥬스'), ('과ㆍ채주스', '딸기 쥬스', None, None))

    def test_per_100_amounts_become_one_serving(self):
        row = self.row('커피_라떼 아이스(ICED)')
        self.assertEqual((row['kcal'], row['sugarG'], row['caffeineMg'], row['volumeMl']), ('110', '9.0', '16', '355'))
        self.assertEqual(row['caffeineStatus'], 'DISCLOSED')
        self.assertIsNone(row['fatG'])
        self.assertEqual(row['rawNutrition']['AMT_NUM1'], '31.00')

    def test_weight_is_not_stored_as_volume(self):
        row = self.row('커피_라떼', SERVING_SIZE='100g', Z10500='500.000g')
        self.assertEqual((row['volumeMl'], row['servingBasis']), (None, '500g'))

    def test_caffeine_status(self):
        self.assertEqual(self.row('커피_라떼', AMT_NUM100='')['caffeineStatus'], 'UNDISCLOSED')
        self.assertEqual(self.row('커피_라떼', AMT_NUM100='0.00')['caffeineStatus'], 'ZERO')
        self.assertEqual(self.row('커피_디카페인 라떼', AMT_NUM100='')['caffeineStatus'], 'DECAF')

    def test_mismatched_units_are_not_converted(self):
        self.assertIsNone(self.row('커피_라떼', SERVING_SIZE='100g'))
        self.assertIsNone(self.row('커피_라떼', Z10500=''))

    def test_figures_that_contradict_the_energy_are_left_out(self):
        self.assertIsNone(self.row('커피_말차 라떼', AMT_NUM1='50', AMT_NUM7='104.5'))
        self.assertIsNone(self.row('차_백도우롱', AMT_NUM1='0', AMT_NUM7='0', AMT_NUM3='8.6'))
        self.assertIsNotNone(self.row('차_제로 레몬티', AMT_NUM1='2', AMT_NUM7='0.9'))

    def test_other_makers_foods_and_older_surveys_are_left_out(self):
        items = [item('커피_라떼 (L)'), item('커피_라 떼', RESEARCH_YMD='2023-06-30'), item('커피_모카', MAKER_NM='바나프레소상사'),
                 item('빵_쿠키', FOOD_CAT1_NM='빵 및 과자류'), item('커피_옛 메뉴', RESEARCH_YMD='2022-01-01')]
        with patch.dict(nutrition.BRANDS, {'banapresso': ('바나프레소', '바나프레소', 2023, 1)}):
            rows, counts = nutrition.brand_rows('banapresso', items, '2026-01-01')
        self.assertEqual([row['menuName'] for row in rows], ['라떼'])
        self.assertEqual(counts, {'source': 2, 'skipped': 0, 'olderSurvey': 1})

    def test_shrunken_source_keeps_stored_rows_and_fails(self):
        posted = []
        def get(url, payload=None):
            if payload is not None: posted.append(payload)
            return {'header': {'resultCode': '00'}, 'body': {'totalCount': 1, 'items': [item('커피_라떼')]}}
        with redirect_stdout(io.StringIO()):
            failed = nutrition.run(SimpleNamespace(brands='banapresso', dry_run=False, base_url='http://fixture'), 'key', get)
        self.assertEqual((failed, posted), (['banapresso'], []))

    def test_request_failure_never_prints_the_key(self):
        def get(url, payload=None): raise OSError(url)
        output = io.StringIO()
        with redirect_stdout(output):
            nutrition.run(SimpleNamespace(brands='banapresso', dry_run=True, base_url='http://fixture'), 'secret-key', get)
        self.assertNotIn('secret-key', output.getvalue())


if __name__ == '__main__':
    unittest.main()
