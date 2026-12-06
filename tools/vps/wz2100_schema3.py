"""Production initial-segment FFA schema3 storage; never imports QA databases/code."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
import re
from secrets import token_hex
import sqlite3
from uuid import UUID
from wz2100_match_reports import (parse_participants, COMBAT_KEYS, RESEARCH_KEYS,
    RESEARCH_ID, increment_starts, increment_sessions, reported_kills, FALLBACK_MAPS)
MAX_BODY = 128 * 1024
COMPLETED = {'win', 'loss', 'draw', 'finished'}
RESULTS = COMPLETED | {'left'}
DIFFICULTIES = {'easy', 'medium', 'hard', 'insane', 'unknown'}
BASE_FIELDS = {'schema', 'eventId', 'gameId', 'segmentId', 'seq', 'type', 'mode', 'map',
    'difficulty', 'appVersion', 'resumed', 'segmentOrdinal', 'parentSegmentId',
    'parentCheckpointId', 'baselineCaptureId'}
RESEARCH_LISTS = {'researchCompleted', 'researchBaseline', 'researchDuringMatch'}
RESEARCH_EXTRA = {'researchBaseline', 'researchBaselineCount', 'researchDuringMatch',
    'researchDuringMatchCount', 'researchBaselineGameTime'}
RESEARCH_PROVENANCES = {'completed-topic-state',
    'completed-topic-state;grants-included;first-active-baseline-difference'}


def now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds').replace('+00:00', 'Z')


class Rejected(Exception):
    def __init__(self, status, code):
        self.status, self.code = status, code


def integer(value, lower=0, upper=604800):
    return type(value) is int and lower <= value <= upper


def uuid(value):
    try:
        parsed = UUID(value)
        return isinstance(value, str) and parsed.version == 4 and str(parsed) == value
    except (ValueError, TypeError, AttributeError):
        return False


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate key')
        result[key] = value
    return result


def validate_participants(items):
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ValueError('participants')
    # Reuse the retained strict combat validator without changing production.
    parse_participants([{key: value for key, value in item.items() if key not in RESEARCH_EXTRA}
        for item in items])
    for item in items:
        if item['slot'] >= 16:
            raise ValueError('slots')
        for key in RESEARCH_EXTRA & item.keys():
            value = item[key]
            if key in {'researchBaseline', 'researchDuringMatch'}:
                if (not isinstance(value, list) or len(value) > 1024
                        or not all(isinstance(topic, str) and RESEARCH_ID.fullmatch(topic) for topic in value)
                        or len(set(value)) != len(value)):
                    raise ValueError('research_set')
            elif not integer(value, 0, 604800000 if key == 'researchBaselineGameTime' else 1000000):
                raise ValueError('research_measurement')


def validate(raw, known_maps):
    if not raw or len(raw) > MAX_BODY:
        raise Rejected(413 if raw else 400, 'body_size')
    try:
        event = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_object,
            parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite')))
        if not isinstance(event, dict) or not BASE_FIELDS <= event.keys():
            raise ValueError('fields')
        optional = {'distribution', 'captureStatus'}
        end_fields = {'result', 'seconds', 'engineSeconds', 'capture'}
        if event['type'] not in {'start', 'end'}:
            raise ValueError('type')
        allowed = BASE_FIELDS | optional | (end_fields if event['type'] == 'end' else set())
        if not event.keys() <= allowed or type(event['schema']) is not int or event['schema'] != 3:
            raise ValueError('schema')
        if not all(uuid(event[key]) for key in ['eventId', 'gameId', 'segmentId']):
            raise ValueError('id')
        if type(event['seq']) is not int or event['seq'] != (1 if event['type'] == 'start' else 2):
            raise ValueError('seq')
        if event['mode'] != 'ffa' or event['map'] not in (set(known_maps.get('ffa', ())) | {'unknown', 'custom'}) or event['difficulty'] not in DIFFICULTIES:
            raise ValueError('scope')
        if not isinstance(event['appVersion'], str) or not re.fullmatch(r'[0-9]{1,5}(?:\.[0-9]{1,5}){2,3}', event['appVersion']):
            raise ValueError('version')
        if event['resumed'] is not False or type(event['segmentOrdinal']) is not int or event['segmentOrdinal'] != 0:
            raise ValueError('segment')
        if any(event[key] is not None for key in ['parentSegmentId', 'parentCheckpointId', 'baselineCaptureId']):
            raise ValueError('lineage_not_in_this_proof')
        if 'distribution' in event and event['distribution'] not in {'direct', 'play', 'unknown'}:
            raise ValueError('distribution')
        if 'captureStatus' in event and event['captureStatus'] not in {'terminal-native','partial-timeout','unavailable'}:
            raise ValueError('capture_status')
        if event['type'] == 'end':
            if not {'result', 'seconds'} <= event.keys() or event['result'] not in RESULTS or not integer(event['seconds']):
                raise ValueError('end')
            if 'engineSeconds' in event and not integer(event['engineSeconds']):
                raise ValueError('clock')
            if 'capture' in event:
                capture = event['capture']
                if not isinstance(capture, dict) or not {'captureId', 'captureOrdinal', 'participants'} <= capture.keys() <= {'captureId', 'captureOrdinal', 'participants', 'captureStatus', 'captureSource', 'researchProvenance'}:
                    raise ValueError('capture')
                if not uuid(capture['captureId']) or not integer(capture['captureOrdinal'], 0, 1000000):
                    raise ValueError('capture_identity')
                for key, allowed_values in {'captureStatus': {'terminal-native','partial-timeout','unavailable'}, 'captureSource': {'native-gamelog'}, 'researchProvenance': RESEARCH_PROVENANCES}.items():
                    if key in capture and capture[key] not in allowed_values:
                        raise ValueError('capture_metadata')
                validate_participants(capture['participants'])
        return event
    except (ValueError, TypeError, KeyError, RecursionError):
        raise Rejected(422, 'invalid_schema3_event')


PUBLIC_RECORDS_SQL = """SELECT public_id,mode,map,difficulty,ended_at,result,seconds,engine_seconds,resumed,
    participants,NULL AS capture_metadata_json FROM match_reports WHERE public_id IS NOT NULL
    UNION ALL SELECT public_id,mode,map,difficulty,ended_at,result,seconds,engine_seconds,0,
    participants,capture_metadata_json FROM v3_games WHERE public_id IS NOT NULL"""
METRICS_SQL = """SELECT ended_day,mode,map,difficulty,result,has_combat,has_research,local_unit_kills,bot_unit_kills
    FROM match_reports UNION ALL
    SELECT ended_day,mode,map,difficulty,result,has_combat,has_research,local_unit_kills,bot_unit_kills FROM v3_games"""
PRIVATE_RECORDS_SQL = """SELECT session_id,mode,map,map_hash,difficulty,app_version,distribution,resumed,started_at,
    ended_at,ended_day,result,seconds,engine_seconds,participants FROM match_reports
    UNION ALL SELECT game_id,mode,map,NULL,difficulty,app_version,distribution,0,started_at,
    ended_at,ended_day,result,seconds,engine_seconds,participants FROM v3_games"""


def create_tables(database):
    """Additive, idempotent migration; no old row's public policy changes."""
    database.execute('SAVEPOINT schema3_migration')
    try:
        database.execute('''CREATE TABLE IF NOT EXISTS v3_games (
            game_id TEXT PRIMARY KEY, segment_id TEXT NOT NULL UNIQUE,
            metadata_json TEXT NOT NULL, mode TEXT NOT NULL, map TEXT NOT NULL,
            difficulty TEXT NOT NULL, app_version TEXT NOT NULL, distribution TEXT,
            started_at TEXT, ended_at TEXT, ended_day TEXT, result TEXT, seconds INTEGER,
            engine_seconds INTEGER, participants TEXT, has_combat INTEGER, has_research INTEGER,
            local_unit_kills INTEGER, bot_unit_kills INTEGER, public_id TEXT,
            capture_metadata_json TEXT
        ) WITHOUT ROWID''')
        database.execute('''CREATE TABLE IF NOT EXISTS v3_events (
            event_id TEXT PRIMARY KEY, game_id TEXT NOT NULL REFERENCES v3_games(game_id),
            segment_id TEXT NOT NULL, seq INTEGER NOT NULL, type TEXT NOT NULL,
            body_sha256 TEXT NOT NULL, body_bytes BLOB NOT NULL, received_at TEXT NOT NULL,
            UNIQUE(segment_id, seq), UNIQUE(game_id, type)
        ) WITHOUT ROWID''')
        database.execute('CREATE UNIQUE INDEX IF NOT EXISTS v3_public_id ON v3_games(public_id) WHERE public_id IS NOT NULL')
        database.execute('CREATE INDEX IF NOT EXISTS v3_public_recent ON v3_games(ended_at DESC,public_id DESC) WHERE public_id IS NOT NULL')
        database.execute('CREATE INDEX IF NOT EXISTS v3_daily ON v3_games(ended_day,mode,map,difficulty,result) WHERE ended_day IS NOT NULL')
        database.execute('RELEASE schema3_migration')
    except Exception:
        database.execute('ROLLBACK TO schema3_migration')
        database.execute('RELEASE schema3_migration')
        raise


def receipt(event, digest, timestamp, duplicate):
    # Public report IDs are not needed to acknowledge a private ingestion event.
    return {'schema':3,'env':'production','committed':True,
        **{key:event[key] for key in ['eventId','gameId','segmentId','seq','type']},
        'bodySha256':digest,'receivedAt':timestamp,
        'disposition':'already_stored' if duplicate else 'stored'}


def ingest(database_path, raw, known_maps, before_commit=None):
    event=validate(raw,known_maps)
    digest,timestamp=sha256(raw).hexdigest(),now()
    metadata={key:event[key] for key in sorted(BASE_FIELDS-{'eventId','seq','type','schema'})}
    metadata_json=json.dumps(metadata,sort_keys=True,separators=(',',':'))
    with closing(sqlite3.connect(database_path,timeout=5,isolation_level=None)) as database:
        database.row_factory=sqlite3.Row
        database.execute('PRAGMA foreign_keys=ON')
        database.execute('PRAGMA synchronous=EXTRA')
        database.execute('PRAGMA busy_timeout=5000')
        try:
            database.execute('BEGIN IMMEDIATE')
            prior=database.execute('SELECT * FROM v3_events WHERE event_id=?',(event['eventId'],)).fetchone()
            if prior:
                if prior['body_sha256']!=digest or bytes(prior['body_bytes'])!=raw:
                    raise Rejected(409,'event_conflict')
                database.execute('COMMIT')
                return 200,receipt(event,digest,prior['received_at'],True)
            if database.execute('SELECT 1 FROM v3_events WHERE segment_id=? AND seq=?',(event['segmentId'],event['seq'])).fetchone():
                raise Rejected(409,'sequence_conflict')
            game=database.execute('SELECT * FROM v3_games WHERE game_id=?',(event['gameId'],)).fetchone()
            if game:
                if game['metadata_json']!=metadata_json or game['segment_id']!=event['segmentId']:
                    raise Rejected(409,'game_metadata_conflict')
            else:
                # Preserve the authoritative display fallback; no private hash
                # input is accepted and unknown maps get no guessed identity.
                name=FALLBACK_MAPS.get(event['map'],event['map'])
                database.execute('''INSERT INTO v3_games(game_id,segment_id,metadata_json,mode,map,difficulty,app_version,distribution)
                    VALUES(?,?,?,?,?,?,?,?)''',(event['gameId'],event['segmentId'],metadata_json,'ffa',name,
                    event['difficulty'],event['appVersion'],event.get('distribution')))
            database.execute('INSERT INTO v3_events VALUES(?,?,?,?,?,?,?,?)',(event['eventId'],event['gameId'],
                event['segmentId'],event['seq'],event['type'],digest,raw,timestamp))
            if event['type']=='start':
                database.execute('UPDATE v3_games SET started_at=? WHERE game_id=?',(timestamp,event['gameId']))
                increment_starts(database,timestamp[:10],'ffa')
            else:
                capture=event.get('capture',{});people=capture.get('participants',[])
                public_id=None
                if event['result'] in COMPLETED:
                    while True:
                        public_id=token_hex(16)
                        if not database.execute('SELECT 1 FROM match_reports WHERE public_id=? UNION ALL SELECT 1 FROM v3_games WHERE public_id=?',(public_id,public_id)).fetchone():break
                capture_metadata={key:capture[key] for key in ['captureStatus','captureSource','researchProvenance'] if key in capture}
                if 'captureStatus' in event:capture_metadata['captureStatus']=event['captureStatus']
                database.execute('''UPDATE v3_games SET ended_at=?,ended_day=?,result=?,seconds=?,engine_seconds=?,
                    participants=?,has_combat=?,has_research=?,local_unit_kills=?,bot_unit_kills=?,public_id=?,capture_metadata_json=?
                    WHERE game_id=?''',(timestamp,timestamp[:10],event['result'],event['seconds'],event.get('engineSeconds'),
                    json.dumps(people,separators=(',',':')),int(any(COMBAT_KEYS & p.keys() for p in people)),
                    int(any((RESEARCH_KEYS|RESEARCH_EXTRA) & p.keys() for p in people)),reported_kills(people,'local'),
                    reported_kills(people,'bot'),public_id,json.dumps(capture_metadata,separators=(',',':')),event['gameId']))
                name=FALLBACK_MAPS.get(event['map'],event['map'])
                increment_sessions(database,timestamp[:10],'ffa',name,event['difficulty'],
                    'left' if event['result']=='left' else 'finished',event['seconds'])
            if before_commit:before_commit()
            database.execute('COMMIT')
            return 201,receipt(event,digest,timestamp,False)
        except Exception:
            if database.in_transaction:database.execute('ROLLBACK')
            raise


def public_capture(recorded, catalogue):
    """Strict allowlist for native baseline/difference observations."""
    participant={key:value for key,value in recorded.items() if key in
        {'slot','side','researchCount','researchTotal',*COMBAT_KEYS,*RESEARCH_EXTRA}-RESEARCH_LISTS}
    labels={}
    for field in RESEARCH_LISTS & recorded.keys():
        participant[field]=[topic for topic in recorded[field] if topic in catalogue]
        labels.update({topic:catalogue[topic] for topic in participant[field]})
        if field=='researchCompleted':participant.setdefault('researchCount',len(recorded[field]))
    return participant,labels


def private_health(database_path):
    with closing(sqlite3.connect('file:'+str(database_path)+'?mode=ro',uri=True,timeout=2)) as database:
        database.execute('PRAGMA query_only=ON')
        return {'env':'production','schema':3,'scope':'initial-segment-ffa',
            'events':database.execute('SELECT COUNT(*) FROM v3_events').fetchone()[0],
            'games':database.execute('SELECT COUNT(*) FROM v3_games').fetchone()[0],
            'ended':database.execute('SELECT COUNT(*) FROM v3_games WHERE ended_at IS NOT NULL').fetchone()[0],
            'publicEligible':database.execute('SELECT COUNT(*) FROM v3_games WHERE public_id IS NOT NULL').fetchone()[0],
            'sqliteVersion':sqlite3.sqlite_version,'journalMode':database.execute('PRAGMA journal_mode').fetchone()[0]}

