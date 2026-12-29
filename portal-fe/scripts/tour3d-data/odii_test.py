"""Synthetic fixtures are confined to these tests; production data must come from API."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import odii


def sites():
    return [{'id': 'palace', 'points': [{'id': 'gate', 'audioUrl':
        'https://www.odii.kr/smarttour_web/story/detail?lang=ko&tid=1&tlid=2&sid=3&slid=4'}]}]


def payload(**changes):
    item = dict(langCode='ko', tid='1', tlid='2', stid='3', stlid='4', script='Test transcript.<br/>Next line.')
    item.update(changes)
    return {'response': {'header': {'resultCode': '0000'}, 'body': {
        'totalCount': 1, 'pageNo': 1, 'numOfRows': 100, 'items': {'item': [item]}}}}


class Stub:
    def __init__(self, value):
        self.value = value
        self.calls = 0

    def page(self, group, page):
        self.calls += 1
        return self.value


class OdiiTests(unittest.TestCase):
    def test_exact_binding_text_rights_and_stale_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / 'public'
            output.mkdir()
            (output / 'stale.json').write_text('{}')
            result = odii.ingest(sites(), Stub(payload()), output, root / 'manifest.json')
            self.assertEqual(result, dict(eligible=1, matched=1, sites=1, missing=0))
            document = json.loads((output / 'palace.json').read_text())
            self.assertEqual(document['stories'], [dict(pointId='gate', lang='ko', tlid='2', slid='4', text='Test transcript.\nNext line.')])
            self.assertEqual(document['rights']['provider'], 'Korea Tourism Organization')
            self.assertFalse((output / 'stale.json').exists())
            self.assertEqual(json.loads((root / 'manifest.json').read_text()), ['palace'])

    def test_failures_never_change_public_files(self):
        for value in [payload(langCode='en'), payload(stlid='99'), payload(script=''), payload(script=None),
                      payload(script='<script>alert(1)</script>'), payload(script='a' * 50001)]:
            with self.subTest(value=value), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                output = root / 'public'
                output.mkdir()
                original = output / 'palace.json'
                original.write_text('preserved')
                manifest = root / 'manifest.json'
                manifest.write_text('preserved')
                with self.assertRaises(odii.IngestionError):
                    odii.ingest(sites(), Stub(value), output, manifest)
                self.assertEqual(original.read_text(), 'preserved')
                self.assertEqual(manifest.read_text(), 'preserved')

    def test_group_deduplication_and_missing_story(self):
        data = sites()
        data[0]['points'].append(dict(data[0]['points'][0], id='other'))
        client = Stub(payload())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = odii.ingest(data, client, root / 'public', root / 'manifest')
            self.assertEqual(result['matched'], 2)
            self.assertEqual(client.calls, 1)

    def test_page_limit_and_invalid_count_fail(self):
        value = payload()
        value['response']['body']['totalCount'] = 200
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(odii.IngestionError):
                odii.ingest(sites(), Stub(value), root / 'public', root / 'manifest', max_pages=1)
            self.assertFalse((root / 'manifest').exists())

    def test_no_network_in_offline_mode(self):
        with tempfile.TemporaryDirectory() as directory, patch('odii.build_opener') as network:
            with self.assertRaises(odii.IngestionError):
                odii.Client(Path(directory)).page(('ko', '1', '2'), 1)
            network.assert_not_called()

    def test_error_status_and_duplicate_identity(self):
        value = payload()
        value['response']['header']['resultCode'] = '30'
        with self.assertRaises(odii.IngestionError):
            odii.page_items(value, ('ko', '1', '2'), 1)
        value = payload()
        value['response']['body']['items']['item'] *= 2
        value['response']['body']['totalCount'] = 2
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(odii.IngestionError):
                odii.ingest(sites(), Stub(value), root / 'public', root / 'manifest')

    def test_encoded_key_and_error_redaction(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict('os.environ', {'ODII_API_KEY': 'SECRET%2BKEY'}), patch('odii.build_opener') as network:
            network.return_value.open.side_effect = OSError('URL contains SECRET+KEY')
            with self.assertRaisesRegex(odii.IngestionError, '^API request failed; no public output changed$'):
                odii.Client(Path(directory), fetch=True).page(('ko', '1', '2'), 1)
            url = network.return_value.open.call_args.args[0].full_url
            self.assertIn('serviceKey=SECRET%2BKEY', url)

    def test_korean_book_brackets_preserved_as_text(self):
        value = '<<서경>>과 <삼국사기>, <<서궐영건도감의궤 (西闕營建都監儀軌)>>'
        self.assertEqual(odii.clean_text(value), value)
        for unsafe in ['<script>alert(1)</script>', '<img src=x>', '<<서경>']:
            with self.assertRaises(odii.IngestionError):
                odii.clean_text(unsafe)

    def test_actual_page_count_and_empty_page(self):
        for total, page, count in [(28, 1, 28), (128, 2, 28), (0, 1, 0), (100, 2, 0)]:
            value = payload()
            body = value['response']['body']
            body.update(totalCount=total, pageNo=page, numOfRows=count)
            body['items']['item'] *= count
            for reported in (count, 100):
                with self.subTest(total=total, page=page, reported=reported):
                    body['numOfRows'] = reported
                    actual_total, items = odii.page_items(value, ('ko', '1', '2'), page)
                    self.assertEqual((actual_total, len(items)), (total, count))

    def test_partial_and_malformed_pages_fail_closed(self):
        for total, count, reported in [(101, 99, 99), (28, 27, 28), (28, 29, 28),
                                       (28, 28, 27), (0, 1, 0)]:
            value = payload()
            body = value['response']['body']
            body.update(totalCount=total, numOfRows=reported)
            body['items']['item'] *= count
            with self.subTest(total=total, count=count, reported=reported):
                with self.assertRaises(odii.IngestionError):
                    odii.page_items(value, ('ko', '1', '2'), 1)
        for field in ['totalCount', 'pageNo', 'numOfRows']:
            for invalid in [True, 1.5, '1.5', None]:
                value = payload()
                value['response']['body'][field] = invalid
                with self.assertRaises(odii.IngestionError):
                    odii.page_items(value, ('ko', '1', '2'), 1)
        for container in ['invalid', 5, {'item': [None]}]:
            value = payload()
            value['response']['body']['items'] = container
            with self.assertRaises(odii.IngestionError):
                odii.page_items(value, ('ko', '1', '2'), 1)

    def test_live_target_inventory(self):
        data = json.loads((odii.ROOT / 'src/pages/place/tour3d/sites.json').read_text())
        bindings = odii.targets(data)
        self.assertEqual(sum(x['lang'] == 'ko' for x in bindings), 118)
        self.assertEqual(sum(x['lang'] == 'en' for x in bindings), 108)


if __name__ == '__main__':
    unittest.main()
