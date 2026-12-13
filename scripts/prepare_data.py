"""Recover a checked NaPTAN-only snapshot from the private 2024 coursework.

Portfolio preparation, December 2026, AI-assisted. Does not refresh service data.
Uses Python's standard library. Original archives are never modified.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


def prepare(archive, output):
    archive = archive.resolve()
    output = output.resolve()
    if output.is_relative_to(archive):
        raise ValueError('Choose an output directory outside the coursework archive')
    raw_path = archive / 'Assignment 4/StAndrewsStops.csv'
    candidates = [p.parent for p in archive.glob('*/Assignment 4/CleanedStAndrewsStops.csv')
                  if p.is_file()]
    if len(candidates) != 1:
        raise ValueError('Expected exactly one submitted stop selection')
    submitted = candidates[0]
    csv_path = submitted / 'CleanedStAndrewsStops.csv'
    geo_path = submitted / 'Assignment_4_Leaflet/data/bus_stops.geojson'
    with raw_path.open(encoding='utf-8-sig', newline='') as f:
        raw = list(csv.DictReader(f))
    with csv_path.open(encoding='utf-8-sig', newline='') as f:
        selected = list(csv.DictReader(f))
    original_geo = json.loads(geo_path.read_text(encoding='utf-8-sig'))
    index = defaultdict(list)
    for row in raw:
        # This archive's pandas export wrote numeric identifiers with '.0'.
        # Strip only that suffix; never convert arbitrary identifiers to floats.
        index[row['NaptanCode'].removesuffix('.0')].append(row)
    geo_index = {str(f['properties']['NaptanCode']): f for f in original_geo['features']}
    ids = [r['NaptanCode'] for r in selected]
    if not ids or any(not code.strip() for code in ids):
        raise ValueError('Empty selection or missing stop identifier')
    if len(ids) != len(set(ids)) or len(geo_index) != len(original_geo['features']):
        raise ValueError('Duplicate stop identifiers')
    if set(ids) != set(geo_index):
        raise ValueError('Submitted CSV and GeoJSON identifiers differ')
    keys = ['CommonName', 'Landmark', 'Street', 'LocalityName']
    features = []
    type_counts = Counter()
    for row in selected:
        code = row['NaptanCode']
        matches = index[code]
        if len(matches) != 1:
            raise ValueError(f'{code}: expected exactly one archived NaPTAN match')
        source = matches[0]
        for key in keys + ['Longitude', 'Latitude']:
            if row[key] != source[key]:
                raise ValueError(f'{code}: source mismatch in {key}')
        coordinates = [float(row['Longitude']), float(row['Latitude'])]
        if not (-2.9 < coordinates[0] < -2.7 and 56.3 < coordinates[1] < 56.4):
            raise ValueError(f'{code}: outside expected St Andrews extent')
        original = geo_index[code]
        if original['geometry'] != {'type': 'Point', 'coordinates': coordinates}:
            raise ValueError(f'{code}: submitted geometry mismatch')
        if any(original['properties'][key] != row[key] for key in keys):
            raise ValueError(f'{code}: submitted attributes mismatch')
        if source['Status'] != 'active' or source['StopType'] not in {'BCT', 'BCS', 'BCQ'}:
            raise ValueError(f'{code}: unexpected archived status or stop type')
        type_counts[source['StopType']] += 1
        properties = {'NaptanCode': code, **{k: row[k] for k in keys}}
        features.append({'type': 'Feature', 'properties': properties,
                         'geometry': {'type': 'Point', 'coordinates': coordinates}})
    collection = {'type': 'FeatureCollection', 'features': features}
    output.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(collection, ensure_ascii=False, indent=2) + '\n'
    (output / 'stops.geojson').write_text(encoded, encoding='utf-8', newline='\n')
    (output / 'stops.js').write_text('window.STOPS = ' + encoded.rstrip() + ';\n', encoding='utf-8', newline='\n')
    manifest = {
        'audit_date': '2026-12-09', 'snapshot': '2024 coursework; exact download day unknown',
        'selected_stops': len(features), 'archived_source_rows': len(raw),
        'unique_identifiers': len(set(ids)), 'matched_source_records': len(features),
        'archived_status': 'active', 'stop_types': dict(sorted(type_counts.items())),
        'coordinates_and_names_match_archived_source': True,
        'scope': 'Original submitted selection, not an assertion of town-wide completeness',
        'excluded': 'Routes: manually joined bustimes.org data not independently verified',
        'sources': [{'path': p.relative_to(archive).as_posix() if p == raw_path else
                              'submission/Assignment 4/' + p.relative_to(submitted).as_posix(),
                     'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in [raw_path, csv_path, geo_path]],
    }
    (output / 'audit.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True, help='Visualisation and Cartography folder')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parents[1] / 'data')
    args = parser.parse_args()
    print(json.dumps(prepare(args.archive, args.output), indent=2))
