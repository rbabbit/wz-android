"""Curate a small local hub index from the approved website library.

No network, game archives, APK work or source-asset copies. Inventory paths
and original app/source files never enter the served JSON.
"""
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
CANDIDATE = SITE / 'stage3/candidate/public'
MODE_IDS = ('campaign', 'quick-towers', 'ffa', 'towers', 'maze-escort',
            'challenge', 'maps', 'survival', 'crystal-skirmish')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def build_data():
    native_modes = {m['id']: m for m in read(SITE/'stage2/modes.json')['modes']}
    catalog = read(SITE/'library/public/catalog.json')
    media = {m['id']: m for m in catalog['media']}
    rights_policy = read(SITE/'stage3/audit/media-release-policy.json')
    policy = {m['id']: m for m in rights_policy['media']}
    art = read(CANDIDATE/'data/activity-art.json')['byMode']
    sources = (CANDIDATE/'sources/index.html').read_text(encoding='utf-8')
    selected_media, modes = {}, []
    for key in MODE_IDS:
        native = native_modes[key]
        rules, start = list(native['rules']), list(native['start'])
        assert 3 <= len(rules) <= 5 and start
        record = {'id': key, 'label': native['label'], 'summary': rules[0],
            'rules': rules, 'start': start, 'image': None,
            'caption': 'Verified Android gameplay image unavailable.', 'version': None,
            'imageKind': None, 'imageSourceUrl': None, 'credit': None, 'license': None,
            'mapIds': [m['id'] for m in catalog['maps'] if key in m.get('modes', [])],
            'sourceUrl': '/records/sources/#mode-'+key}
        assert 'id="mode-'+key+'"' in sources
        # Challenge's retained capture is explicitly excluded by the policy.
        # A generic brand illustration must not become gameplay evidence.
        if key != 'challenge':
            image = art.get(key)
            if image and image.get('kind') == 'gameplay':
                identity = image['sourceUrl'].split('#media-', 1)[-1]
                source, approved = media[identity], policy[identity]
                assert approved['eligibleForOwnedWebsiteReuse'] is True
                assert source['kind'] == 'android-gameplay-capture'
                assert source.get('mode') == key
                assert not identity.startswith('multiplayer-')
                path = image['image']
                assert re.fullmatch(r'/assets/library/media/[A-Za-z0-9_-]+\.webp', path)
                actual = (CANDIDATE/path.lstrip('/')).read_bytes()
                assert sha256(actual).hexdigest() == approved['outputSha256']
                assert approved['path'] == 'assets/'+path.removeprefix('/assets/library/')
                assert 'id="media-'+identity+'"' in sources
                public_media = {'id': identity, 'mode': key, 'image': path,
                    'caption': image['caption'], 'version': image.get('version'),
                    'kind': 'gameplay', 'sourceUrl': '/records/sources/#media-'+identity,
                    'credit': source.get('credit'), 'license': approved.get('declaredTerms') or source.get('license')}
                selected_media[identity] = public_media
                record.update(image=path, caption=public_media['caption'], version=public_media['version'],
                    imageKind='gameplay', imageSourceUrl=public_media['sourceUrl'],
                    credit=public_media['credit'], license=public_media['license'])
        if key == 'maps' and record['image']:
            # One exact retained Maps capture has a verified public package
            # identity. This is an illustrative source link, not a matcher for
            # unknown telemetry names/hashes or proof every archive map runs.
            closure = rights_policy['aMazeSourceClosure']
            assert closure['status'] == 'resolved-exact-installed-package-to-vetted-public-record'
            assert closure['publicMapId'] in {m['id'] for m in catalog['maps']}
            record['mapIds'] = [closure['publicMapId']]
        modes.append(record)
    release_input = SITE/'compact-production/release-overrides/release.json'
    release = read(release_input if release_input.is_file() else CANDIDATE/'data/release.json')
    assert release['schemaVersion'] == 1 and release['applicationId'] == 'com.rbabbit.warzonetowers.lab'
    assert re.fullmatch(r'\d+\.\d+\.\d+', release['versionName'])
    assert re.fullmatch(r'[a-f0-9]{64}', release['sha256']) and release['sizeBytes'] > 0
    result = {'schemaVersion': 1, 'localReviewOnly': True,
        'modes': modes, 'release': release, 'media': list(selected_media.values()),
        'libraryCounts': {'maps': len(catalog['maps']),
            'equipment': read(CANDIDATE/'data/equipment.json')['count']},
        'sourceVersion': 'Android0.99.203 catalog; captures retain their individual versions',
        'captureNotice': 'Historical Android gameplay references; no image establishes newly verified runtime behavior.',
        'featuredMediaId': 'android-ffa'}
    encoded = json.dumps(result, ensure_ascii=False)
    assert not re.search(r'"[A-Za-z]:[/\\]|sourcePathInventoryOnly|originalAppSource', encoded)
    assert set(m['id'] for m in modes) == set(MODE_IDS)
    return result


def main():
    data = build_data()
    target = HERE/'data.json'
    target.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')
    print(json.dumps({'output': str(target), 'modes': len(data['modes']),
        'gameplayImages': len(data['media']), 'bytes': target.stat().st_size,
        'missingGameplay': [m['id'] for m in data['modes'] if m['image'] is None],
        'release': data['release']['versionName'], 'networkUsed': False}))


if __name__ == '__main__':
    main()
