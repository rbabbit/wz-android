"""Synthetic production adapter tests; temporary DB/loopback only."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from uuid import uuid4
import wz2100_mode_totals as service
import wz2100_schema3 as v3

TOOLS=Path(__file__).resolve().parents[3]/'tools/vps'
KNOWN=json.loads((TOOLS/'wz2100_stats_maps.json').read_text())


def event(kind='start', shared=None, **extra):
    value=dict(shared or {'gameId':str(uuid4()),'segmentId':str(uuid4())})
    value.update(schema=3,eventId=str(uuid4()),seq=1 if kind=='start' else 2,type=kind,mode='ffa',map='EMAG FFA',
        difficulty='easy',appVersion='0.99.205',resumed=False,segmentOrdinal=0,parentSegmentId=None,
        parentCheckpointId=None,baselineCaptureId=None)
    if kind=='end':value.update(result='win',seconds=51,engineSeconds=52,capture={
        'captureId':str(uuid4()),'captureOrdinal':1,'captureStatus':'terminal-native','captureSource':'native-gamelog',
        'researchProvenance':'completed-topic-state;grants-included;first-active-baseline-difference',
        'participants':[{'slot':0,'side':'local','unitKills':0,'researchCount':1,
            'researchCompleted':['R-Wpn-Cannon1Mk1'],'researchBaseline':[],'researchBaselineCount':0,
            'researchDuringMatch':['R-Wpn-Cannon1Mk1'],'researchDuringMatchCount':1,'researchBaselineGameTime':0},
            {'slot':1,'side':'bot','unitKills':3}]})
    value.update(extra);return value


def encode(value):return json.dumps(value,separators=(',',':')).encode('utf-8')


class ProductionTests(unittest.TestCase):
    def setUp(self):
        self.folder=TemporaryDirectory();self.addCleanup(self.folder.cleanup)
        self.path=str(Path(self.folder.name)/'counts.sqlite3')
        previous=service.DATABASE;service.DATABASE=self.path;self.addCleanup(setattr,service,'DATABASE',previous)
        service.initialise_database()

    def counts(self):
        with closing(sqlite3.connect(self.path)) as db:
            return {name:db.execute('SELECT COUNT(*) FROM '+name).fetchone()[0] for name in ['v3_events','v3_games','match_reports']}

    def ingest(self,value):return v3.ingest(self.path,encode(value),KNOWN)

    def test_receipt_exact_bytes_duplicate_conflict_and_counters_once(self):
        start=event();end=event('end',{'gameId':start['gameId'],'segmentId':start['segmentId']})
        for value in [start,end]:
            raw=encode(value);status,ack=v3.ingest(self.path,raw,KNOWN)
            self.assertEqual(status,201);self.assertEqual(ack['env'],'production');self.assertTrue(ack['committed'])
            self.assertEqual(ack['bodySha256'],sha256(raw).hexdigest())
            self.assertEqual({k:ack[k] for k in ['eventId','gameId','segmentId','seq','type']},{k:value[k] for k in ['eventId','gameId','segmentId','seq','type']})
            repeated,replay=v3.ingest(self.path,raw,KNOWN);self.assertEqual(repeated,200);self.assertEqual(replay['receivedAt'],ack['receivedAt'])
        with self.assertRaises(v3.Rejected) as caught:v3.ingest(self.path,json.dumps(end,indent=1).encode(),KNOWN)
        self.assertEqual(caught.exception.status,409)
        totals=service.dashboard_data('days=1&mode=ffa')['totals']
        self.assertEqual((totals['starts'],totals['sessions'],totals['wins'],totals['finishedUnknown'],totals['detailed'],totals['seconds']),(1,1,1,0,1,51))
        self.assertEqual(totals['localUnitKills'],0);self.assertEqual(totals['botUnitKills'],3)
        self.assertEqual(self.counts(),{'v3_events':2,'v3_games':1,'match_reports':0})

    def test_concurrent_duplicate_and_end_before_start(self):
        end=event('end');raw=encode(end)
        with ThreadPoolExecutor(max_workers=3) as pool:statuses=list(pool.map(lambda _:v3.ingest(self.path,raw,KNOWN)[0],range(3)))
        self.assertEqual(sorted(statuses),[200,200,201])
        self.assertEqual(service.dashboard_data('days=1')['totals']['starts'],0)
        self.ingest(event('start',{'gameId':end['gameId'],'segmentId':end['segmentId']}))
        totals=service.dashboard_data('days=1')['totals'];self.assertEqual((totals['starts'],totals['sessions']),(1,1))

    def test_public_union_private_boundary_research_zero_and_unknown_map(self):
        end=event('end',map='unknown');self.ingest(end)
        self.assertEqual(service.dashboard_data('days=1')['maps'][0]['map'],'Unknown map')
        page=service.list_battles(self.path,'mode=ffa',service.MODES);self.assertEqual(len(page['battles']),1)
        public_id=page['battles'][0]['id'];self.assertNotEqual(public_id,end['gameId'].replace('-',''))
        labels=json.loads((TOOLS/'wz2100_public_research.json').read_text())
        report=service.battle_details(self.path,'id='+public_id,labels)
        person=report['battle']['participants'][0]
        self.assertEqual(person['unitKills'],0);self.assertEqual(person['researchBaseline'],[])
        self.assertEqual(person['researchBaselineCount'],0);self.assertEqual(person['researchDuringMatch'],['R-Wpn-Cannon1Mk1'])
        self.assertEqual(report['researchLabels']['R-Wpn-Cannon1Mk1'],'Light Cannon')
        self.assertIn('grants-included',report['battle']['researchProvenance'])
        text=json.dumps(report)
        for value in [end['eventId'],end['gameId'],end['segmentId'],end['capture']['captureId'],sha256(encode(end)).hexdigest(),'appVersion','distribution','mapHash']:
            self.assertNotIn(value,text)
        private=service.dashboard_data('days=1',private=True);self.assertEqual(private['matches'][0]['sessionId'],end['gameId'])

    def test_incomplete_and_left_not_promoted_completed_or_public(self):
        start=event();self.ingest(start)
        self.assertEqual(service.list_battles(self.path,'',service.MODES)['battles'],[])
        self.ingest(event('end',{'gameId':start['gameId'],'segmentId':start['segmentId']},result='left'))
        totals=service.dashboard_data('days=1')['totals']
        self.assertEqual((totals['left'],totals['wins'],totals['losses'],totals['finished']),(1,0,0,0))
        self.assertEqual(service.list_battles(self.path,'',service.MODES)['battles'],[])

    def test_rejections_do_not_store_and_unavailable_has_no_fake_metrics(self):
        for extra in [dict(resumed=True),dict(mode='towers'),dict(playerName='private'),dict(mapHash='a'*64),dict(seconds=True),dict(result='unknown')]:
            with self.assertRaises(v3.Rejected) as caught:self.ingest(event('end',**extra))
            self.assertEqual(caught.exception.status,422)
        for raw in [b'{"schema":3,"schema":3}',b'{"x":NaN}',b'X'*(v3.MAX_BODY+1)]:
            with self.assertRaises(v3.Rejected):v3.ingest(self.path,raw,KNOWN)
        self.assertEqual(self.counts()['v3_events'],0)
        end=event('end');end['capture']={'captureId':str(uuid4()),'captureOrdinal':0,'captureStatus':'unavailable','participants':[]}
        self.ingest(end);totals=service.dashboard_data('days=1')['totals']
        self.assertIsNone(totals['localUnitKills']);self.assertEqual(totals['researchReports'],0)

    def test_crash_before_commit_rolls_back_after_commit_retry_is_duplicate(self):
        raw=encode(event())
        program="import wz2100_schema3 as v,json,sys,os; v.ingest(sys.argv[1],bytes.fromhex(sys.argv[2]),json.loads(sys.argv[3]),before_commit=lambda:os._exit(23))"
        result=subprocess.run([sys.executable,'-B','-c',program,self.path,raw.hex(),json.dumps(KNOWN)],cwd=Path(__file__).parent,capture_output=True)
        self.assertEqual(result.returncode,23);self.assertEqual(self.counts()['v3_events'],0)
        program="import wz2100_schema3 as v,json,sys,os; v.ingest(sys.argv[1],bytes.fromhex(sys.argv[2]),json.loads(sys.argv[3])); os._exit(24)"
        result=subprocess.run([sys.executable,'-B','-c',program,self.path,raw.hex(),json.dumps(KNOWN)],cwd=Path(__file__).parent,capture_output=True)
        self.assertEqual(result.returncode,24);self.assertEqual(v3.ingest(self.path,raw,KNOWN)[0],200)
        self.assertEqual(service.dashboard_data('days=1')['totals']['starts'],1)

    def test_http_dispatch_legacy_v2_v3_limits_and_private_routes_absent(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),service.ModeCountHandler);server.known_maps=KNOWN
        server.public_research=json.loads((TOOLS/'wz2100_public_research.json').read_text())
        thread=Thread(target=server.serve_forever);thread.start()
        def request(value,headers=None,path='/api/game-mode-count'):
            with closing(HTTPConnection('127.0.0.1',server.server_port,timeout=5)) as connection:
                connection.request('POST',path,value,headers or {'Content-Type':'application/json','X-WZ-Telemetry-Schema':'3'})
                response=connection.getresponse();return response.status,response.read()
        try:
            raw=encode(event());self.assertEqual(request(raw)[0],201);self.assertEqual(request(raw)[0],200)
            self.assertEqual(request(raw,{'Content-Type':'application/json'})[0],200)
            self.assertEqual(request(b'{}')[0],422);self.assertEqual(request(b'X'*(128*1024+1))[0],413)
            self.assertEqual(request(b'ffa',{'Content-Type':'text/plain'})[0],204)
            old={'schema':2,'sessionId':str(uuid4()),'phase':'end','mode':'towers','map':KNOWN['towers'][0],
                'difficulty':'easy','result':'win','seconds':5}
            self.assertEqual(request(encode(old),{'Content-Type':'application/json'})[0],204)
            self.assertEqual(request(b'{}',path='/qa/events.json')[0],404)
        finally:server.shutdown();thread.join();server.server_close()
