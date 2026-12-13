"""Exercise the published snapshot and the importer without the coursework."""
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from prepare_data import prepare


class SnapshotTests(unittest.TestCase):
    def test_map_and_download_are_the_same_collection(self):
        data = ROOT / 'data'
        raw = (data / 'stops.geojson').read_text(encoding='utf-8')
        script = (data / 'stops.js').read_text(encoding='utf-8')
        self.assertEqual(script, 'window.STOPS = ' + raw.rstrip() + ';\n')
        collection = json.loads(raw)
        audit = json.loads((data / 'audit.json').read_bytes())
        self.assertEqual(collection['type'], 'FeatureCollection')
        stops = collection['features']
        ids = {f['properties']['NaptanCode'] for f in stops}
        self.assertEqual(len(ids), len(stops))
        self.assertEqual(len(ids), 121)
        for k in ('selected_stops', 'unique_identifiers', 'matched_source_records'):
            self.assertEqual(audit[k], len(ids))
        self.assertEqual(sum(audit['stop_types'].values()), len(ids))

    def test_whitelisted_fields_and_extent(self):
        stops = json.loads((ROOT / 'data/stops.geojson').read_bytes())['features']
        for f in stops:
            p = f['properties']
            self.assertEqual(set(p), {'NaptanCode', 'CommonName', 'Street', 'Landmark', 'LocalityName'})
            self.assertTrue(all(isinstance(v, str) and v.strip() for v in p.values()))
            self.assertEqual(f['geometry']['type'], 'Point')
            x, y = f['geometry']['coordinates']
            self.assertTrue(-2.9 < x < -2.7 and 56.3 < y < 56.4)


class ImportTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.archive = Path(tmp.name) / 'source'
        self.out = Path(tmp.name) / 'output'
        self.raw = self.archive / 'Assignment 4/StAndrewsStops.csv'
        submitted = self.archive / 'private-folder/Assignment 4'
        self.selected = submitted / 'CleanedStAndrewsStops.csv'
        self.geo = submitted / 'Assignment_4_Leaflet/data/bus_stops.geojson'
        row = dict(CommonName='Test', Street='Example', Landmark='Gate', LocalityName='Town',
                   NaptanCode='000123', Longitude='-2.8', Latitude='56.33', Route='Unverified')
        self.original = dict(row, NaptanCode='000123.0', Status='active', StopType='BCT')
        self.write_rows(self.raw, [self.original])
        self.write_rows(self.selected, [row])
        self.geo.parent.mkdir(parents=True)
        self.geo.write_text(json.dumps({'features': [
            dict(properties=row, geometry=dict(type='Point', coordinates=[-2.8, 56.33]))]}))

    @staticmethod
    def write_rows(path, rows):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

    def test_leading_zeroes_survive_and_route_is_excluded(self):
        prepare(self.archive, self.out)
        receipt = (self.out / 'audit.json').read_text(encoding='utf-8')
        self.assertNotIn('private-folder', receipt)
        self.assertEqual(json.loads(receipt)['sources'][1]['path'],
                         'submission/Assignment 4/CleanedStAndrewsStops.csv')
        p = json.loads((self.out / 'stops.geojson').read_bytes())['features'][0]['properties']
        self.assertEqual(p['NaptanCode'], '000123')
        self.assertNotIn('Route', p)

    def test_duplicate_source_record_is_rejected(self):
        self.write_rows(self.raw, [self.original, self.original])
        with self.assertRaisesRegex(ValueError, 'exactly one'):
            prepare(self.archive, self.out)
        self.assertFalse(self.out.exists())

    def test_changed_latitude_is_rejected(self):
        self.write_rows(self.raw, [dict(self.original, Latitude='56.34')])
        with self.assertRaisesRegex(ValueError, 'source mismatch in Latitude'):
            prepare(self.archive, self.out)

    def test_cannot_write_into_archive(self):
        with self.assertRaisesRegex(ValueError, 'outside'):
            prepare(self.archive, self.archive / 'output')
