"""Focused host checks only. Does not build an APK or contact a telemetry endpoint."""
from pathlib import Path
import hashlib,json,os,re,shutil,sqlite3,subprocess,urllib.request

R=Path(__file__).resolve().parents[2];W=Path(__file__).resolve().parent;H=W/'host-tests';H.mkdir(exist_ok=True)
J=Path('C:/Program Files/Android/Android Studio/jbr/bin');CACHE=Path('C:/Users/punke/.gradle/caches/modules-2/files-2.1')
SDK=Path('C:/Users/punke/AppData/Local/Android/Sdk/platforms/android-37.2/android.jar')
JSON=H/'json-20240303.jar';ORIGIN='https://repo.maven.apache.org/maven2/org/json/json/20240303/json-20240303.jar'
if not JSON.exists():
    with urllib.request.urlopen(ORIGIN,timeout=15) as response:JSON.write_bytes(response.read())
WORK=R/'work/local-ffa-telemetry-204/host-tests/work-runtime-classes.jar'
CP=os.pathsep.join(map(str,[SDK,WORK,next(CACHE.glob('com.google.guava/listenablefuture/1.0/*/*.jar')),next(CACHE.glob('androidx.annotation/annotation-jvm/1.9.1/*/*.jar')),JSON]))
BASE=R/'app/src/main/java/com/rbabbit/blocknight/warzone'
SOURCES=[BASE/'GameModeTotals.java',*sorted(BASE.glob('FfaTelemetry*.java'))]
TEST=r'''package com.rbabbit.blocknight.warzone;
import org.json.*;import java.nio.charset.StandardCharsets;
public final class ProductionHostTest {
 static void check(boolean value,String label){if(!value)throw new AssertionError(label);}
 public static void main(String[]args)throws Exception{
  boolean qa=BuildConfig.TELEMETRY_QA,enabled=qa||BuildConfig.TELEMETRY_PRODUCTION_FFA;
  check(FfaTelemetryChannel.enabled()==enabled,"enabled");
  check(FfaTelemetryChannel.captures("ffa",false)==enabled,"freshFFA");
  check(FfaTelemetryChannel.captures("ffa",true)==qa,"restoredFFAlegacy");
  for(String mode:new String[]{"campaign","quick-towers","towers","maze-escort","challenge","maps","survival","crystal-skirmish","duel","multiplayer"})check(!FfaTelemetryChannel.captures(mode,false),mode+"v2");
  String env=qa?"qa":"production",other=qa?"production":"qa";
  check(FfaTelemetryChannel.databaseName().equals("ffa_telemetry_"+env+"_v3.db"),"separateDB");
  check(FfaTelemetryChannel.workPrefix().equals("ffa-v3-"+env+"-"),"separateWork");
  check(!FfaTelemetryChannel.matches(other,FfaTelemetryChannel.endpoint()),"crossEnvBlocked");
  check(!FfaTelemetryChannel.matches(env,qa?"https://wz2100.uk/api/game-mode-count":"http://127.0.0.1:8970/api/game-mode-count"),"crossEndpointBlocked");
  JSONObject participant=new JSONObject().put("slot",0).put("side","local").put("unitKills",0).put("researchBaselineCount",0);
  JSONArray topics=new JSONArray();for(int i=0;i<2500;i++)topics.put("R-Test-Topic-"+i);
  participant.put("researchCompleted",topics).put("researchDuringMatch",topics).put("researchDuringMatchCount",2500);
  JSONObject event=new JSONObject().put("schema",3).put("eventId","event").put("gameId","game").put("segmentId","segment").put("seq",2).put("type","end").put("map","EMAG FFA / 漢字").put("capture",new JSONObject().put("participants",new JSONArray().put(participant)));
  byte[] body=FfaTelemetryProtocol.encode(event);String hash=FfaTelemetryProtocol.sha256(body);check(body.length>64*1024&&body.length<=FfaTelemetryProtocol.MAX_BODY_BYTES,"over64KiBCompleteEnvelope");
  JSONObject ack=new JSONObject().put("schema",3).put("env",env).put("eventId","event").put("gameId","game").put("segmentId","segment").put("seq",2).put("type","end").put("bodySha256",hash).put("committed",true).put("disposition","stored");
  check(FfaTelemetryProtocol.matchesReceipt(body,hash,201,ack.toString()),"committed201");ack.put("disposition","already_stored");check(FfaTelemetryProtocol.matchesReceipt(body,hash,200,ack.toString()),"duplicate200");
  check(!FfaTelemetryProtocol.matchesReceipt(body,hash,204,ack.toString()),"no204");
  for(String key:new String[]{"env","eventId","gameId","segmentId","type","bodySha256"}){Object previous=ack.get(key);ack.put(key,"wrong");check(!FfaTelemetryProtocol.matchesReceipt(body,hash,200,ack.toString()),"wrong"+key);ack.put(key,previous);}
  ack.put("committed","true");check(!FfaTelemetryProtocol.matchesReceipt(body,hash,200,ack.toString()),"strictBoolean");ack.put("committed",false);check(!FfaTelemetryProtocol.matchesReceipt(body,hash,200,ack.toString()),"uncommitted");ack.put("committed",true).put("seq",1);check(!FfaTelemetryProtocol.matchesReceipt(body,hash,200,ack.toString()),"wrongSeq");
  JSONObject stored=new JSONObject(new String(body,StandardCharsets.UTF_8)).getJSONObject("capture").getJSONArray("participants").getJSONObject(0);
  check(stored.has("unitKills")&&stored.getInt("unitKills")==0,"observedZero");check(!stored.has("unitsLost"),"unknownOmitted");check(stored.getJSONArray("researchCompleted").length()==2500&&stored.getJSONArray("researchDuringMatch").length()==2500,"noTopicTruncation");
  check(FfaTelemetryProtocol.MAX_BODY_BYTES==128*1024,"rawUTF8Limit");byte[] unicodeOversize=FfaTelemetryProtocol.encode(new JSONObject().put("text","\u6f22".repeat(44000)));check(unicodeOversize.length>FfaTelemetryProtocol.MAX_BODY_BYTES,"UTF8ratherThanCharacterLimit");
  System.out.println("PASS "+args[0]+": routing, channel separation, strict receipts, 2500-topic preservation, zero/unknown distinction");
 }
}'''
results=[]
for name,qa,prod in [('production',False,True),('qa',True,False),('legacy-default',False,False)]:
    d=H/name;src=d/'src/com/rbabbit/blocknight/warzone';src.mkdir(parents=True,exist_ok=True)
    for file in ['FfaMapCatalog.java','ChallengeMapCatalog.java']:
        shutil.copy2(R/'work/local-ffa-telemetry-204/host-tests/src/com/rbabbit/blocknight/warzone'/file,src/file)
    (src/'BuildConfig.java').write_text('package com.rbabbit.blocknight.warzone; final class BuildConfig { static final boolean TELEMETRY_QA='+str(qa).lower()+', TELEMETRY_PRODUCTION_FFA='+str(prod).lower()+', PLAY_STORE_BUILD=false; static final String VERSION_NAME="0.99.205"; }')
    (src/'ProductionHostTest.java').write_text(TEST)
    classes=d/'classes';classes.mkdir(exist_ok=True)
    p=subprocess.run([str(J/'javac.exe'),'--release','17','-nowarn','-cp',CP,'-d',str(classes),*map(str,SOURCES),*map(str,src.glob('*.java'))],capture_output=True,text=True)
    if p.returncode:raise RuntimeError(p.stderr)
    output=subprocess.check_output([str(J/'java.exe'),'-cp',os.pathsep.join([str(classes),str(JSON)]),'com.rbabbit.blocknight.warzone.ProductionHostTest',name],text=True);print(output.strip());results.append({'configuration':name,'javaCompile':True,'contractsPassed':True})

# Exercise the exact source SQL recovery/filter/ownership predicates with durable
# SQLite bytes on disk. This is not Android process-death runtime evidence.
source=(BASE/'FfaTelemetryStore.java').read_text()
pending_fragment=re.search(r'rawQuery\(("SELECT event_id.*?)\,\s*new String\[\]',source,re.S).group(1)
pending=''.join(re.findall(r'"([^"]*)"',pending_fragment))
recover=re.search(r'db.execSQL\("(UPDATE events SET state=\x27pending\x27[^\"]+)"\)',source).group(1)
dbpath=H/'recovery-fixture.sqlite3'
if dbpath.exists():dbpath.unlink()
db=sqlite3.connect(dbpath);db.execute('CREATE TABLE events(event_id TEXT PRIMARY KEY,body BLOB,digest TEXT,state TEXT,created_at INTEGER,environment TEXT,endpoint TEXT,lease_owner TEXT,lease_until INTEGER)')
produrl='https://wz2100.uk/api/game-mode-count';qaurl='http://127.0.0.1:8970/api/game-mode-count';body=b'{"immutable":"evidence","observedZero":0}'
for id,env,url in [('prod','production',produrl),('qa','qa',qaurl),('mismatch','production',qaurl)]:db.execute('INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?)',(id,body,hashlib.sha256(body).hexdigest(),'leased',1,env,url,'dead-process',999999))
db.commit();db.close()
db=sqlite3.connect(dbpath);db.execute(recover);db.commit()
assert [r[0] for r in db.execute(pending,('production',produrl))]==['prod']
assert db.execute('SELECT body FROM events WHERE event_id=?',('prod',)).fetchone()[0]==body
assert db.execute("UPDATE events SET state='acked' WHERE event_id=? AND digest=? AND lease_owner=? AND environment=? AND endpoint=?",('prod',hashlib.sha256(body).hexdigest(),'stale-owner','production',produrl)).rowcount==0
assert db.execute("SELECT state,lease_owner FROM events WHERE event_id='prod'").fetchone()==('pending',None)
db.close();dbpath.unlink()
gradle=(R/'app/build.gradle.kts').read_text();assert 'versionCode = 95_000_314' in gradle and 'versionName = "0.99.205"' in gradle
worker=(BASE/'FfaTelemetryWorker.java').read_text();assert 'X-WZ-Telemetry-Schema' in worker and 'getInputData().getString("environment")' in worker
facade=(BASE/'GameModeTotals.java').read_text();assert 'if (FfaTelemetryChannel.captures(mode, resumed))' in facade and 'if (BuildConfig.TELEMETRY_QA) return;' in facade
receipt={'passed':True,'apkBuildPerformed':False,'telemetryRequests':0,'configurations':results,'sqliteSourcePredicateTests':{'leasedBytesSurviveReopen':True,'recoveryUsesSourceSQL':True,'onlyMatchingEnvironmentEndpointSelected':True,'staleOwnerCannotAck':True},'topicTests':{'completedAndDifferenceSets':2500,'truncated':False,'unknownFieldsOmitted':True,'observedZeroPreserved':True},'rawUTF8EnvelopeLimit':128*1024,'dependency':{'hostOnly':True,'source':ORIGIN,'sha256':hashlib.sha256(JSON.read_bytes()).hexdigest()},'sourceSha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCES+[R/'app/build.gradle.kts']},'limits':['Host SQLite checks are not Android pending-event process-death proof.','Exact production APK, HTTPS production receipt, gameplay, and app restart must be verified by root.','FFA restored saves stay schema2; cross-save lineage is not implemented.','Existing native bridge 120KiB character guard remains an earlier bound; oversized encoded events are retained/quarantined, never silently truncated.']}
(W/'JAVA-VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print('PASS source SQLite recovery/channel predicates and immutable bytes')
