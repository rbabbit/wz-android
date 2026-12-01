"""Record observed final-candidate checks and prepare local delivery files."""
from pathlib import Path
import hashlib,json,shutil,datetime
Q=Path(__file__).resolve().parent;R=Q.parents[1]
out=Path('C:/Users/punke/Documents/Codex/2026-11-30/help-me-immediately-draft-concise-answers/outputs')
b=json.loads((Q/'BUILD-r16.json').read_text());sha=b['sha256']
modes=json.loads((Q/'FINAL-MODES.json').read_text())
required=['quick','maze','towers','survival','ffa','challenge','campaign','crystal','maps','mp']
assert all(modes.get(m,{}).get('scriptPassed') and modes[m]['apkSha256']==sha for m in required),modes
assert json.loads((Q/'INSTALLED.json').read_text())['sha256']==sha
access=json.loads((Q/'MAPS-ACCESS.json').read_text())
assert not access.get('adAccessFixture') or access.get('restored')
history=[c for c in json.loads((Q/'checks.json').read_text()) if c.get('candidate')==sha]
checks=list({c['name']:c for c in history}.values())
known=[c for c in checks if not c['passed'] and 'quick' in c['name'] and 'battlefield region contains detail' in c['name']]
assert checks and all(c['passed'] or c in known for c in checks),[c for c in checks if not c['passed'] and c not in known]
a=json.loads((Q/'delivery-maze-wide.json').read_text())['state'];z=json.loads((Q/'delivery-maze-moved.json').read_text())
assert a['session']==z['session']
before=a['escort']['convoy'];after=z['escort']['convoy']
movement={'sameSession':True,'before':before,'after':after,'phase':z['phase'],'builds':z['escort']['builds'],'candidate':sha}
assert any(v['tile']!=next(t['tile'] for t in before if t['id']==v['id']) for v in after)
(Q/'final-maze-movement.json').write_text(json.dumps(movement,indent=2))
art=json.loads((Q/'delivery-model-audit.json').read_text());lineage=json.loads((Q/'NATIVE-ART-LINEAGE.json').read_text())
assert len(art['rows'])==171 and all(r['reply']['ok'] for r in art['rows'])
assert all(x['unchangedSinceArtAudit'] for x in lineage['assets'])
cache=json.loads((Q/'FINAL-CACHE.json').read_text());assert cache['ready'] and len(cache['files'])==9 and all(f['bytes']==f['expected'] and not f['partial'] for f in cache['files'])
verification={'dateUTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'apkSha256':sha,'versionCode':b['versionCode'],'device':'owned emulator-5562','viewportsPhysicalPixels':[[2400,1080],[1280,720]],'modes':modes,'passedAssertions':sum(c['passed'] for c in checks),'knownBaselineRenderingFailures':known,'renderingObservations':json.loads((Q/'RENDERING-OBSERVATIONS.json').read_text()) if (Q/'RENDERING-OBSERVATIONS.json').exists() else [],'nativeModels':{'count':171,'auditCandidate':lineage['artAuditCandidate'],'unchangedNativeBinaryVerified':True},'fixture':{'seededUnitsOrDefences':False,'mp':'Unlisted local desktop host, Firefight, T1 advanced bases and one AI; no public room','maps':access,'observer':'Separate external instrumentation, excluded from game APK'},'limits':['Quick Game battlefield can remain flat grey on the owned SwiftShader emulator. Reproduced on preserved152 code/assets before the new grid; unfixed and not a passing visual battlefield check.','Focused Build journeys, not complete games or every map/mission.','Smaller viewport used in emulator; no physical phone or public internet MP certification.','Quick/Maze Info uses a cached native building picture, with native report text and requests retained. Other Intelligence flows unchanged; audio playback not separately certified.'],'published':False}
verification['resolvedEarlierFixtureChecks']=[c['name'] for c in history if not c['passed'] and next((v['passed']for v in checks if v['name']==c['name']),False)]
verification['fixtureResolutions']=json.loads((Q/'FIXTURE-RESOLUTIONS.json').read_text())
verification['limits'].append('An initial wheel return tap did not open the wheel in Survival and Maps. Focused return checks subsequently passed with explicit initial/exit state; the intermittent tap cause was not established and robust repeated-tap behavior is not certified.')
verification['limits'][0]='Quick Game’s large emulator viewport still shows the pre-existing flat-grey battlefield reproduced on preserved152 code/assets. The smaller-phone viewport showed textured terrain. The large-viewport symptom remains unfixed and is not a passing visual battlefield check.'
(Q/'VERIFICATION.json').write_text(json.dumps(verification,indent=2))
b['verification']='Focused exact-APK Build UI checks in ten public modes; pre-existing Quick emulator battlefield-rendering limitation remains; see VERIFICATION.json'
(Q/'BUILD-r16.json').write_text(json.dumps(b,indent=2))
readme=R/'README-BUILD-GRID-0.99.153.md'
s=readme.read_text().replace('Runtime evidence and exact candidate limitations will be recorded in work/build-grid-153/VERIFICATION.json.','Runtime evidence and exact candidate limitations are recorded in work/build-grid-153/VERIFICATION.json. Focused Build UI journeys covered ten public modes, with the pre-existing Quick battlefield-rendering limitation explicitly retained. Native construction completed in Towers and MP; Quick/Maze physical placement consumed actual stock and the Maze convoy moved using its original IDs.')
readme.write_text(s)
out.mkdir(parents=True,exist_ok=True)
apk=out/'Warzone-2100-Android-0.99.153-Build-Grid-Test.apk'
assert not apk.exists(),'Preserve existing delivery APK'
shutil.copy2(b['candidate'],apk);assert hashlib.sha256(apk.read_bytes()).hexdigest()==sha
for src,dst in [('delivery-maze-phone.png','Build-Grid-Maze-0.99.153.png'),('final-mp-phone.png','Build-Grid-MP-0.99.153.png'),('delivery-towers-final-build.png','Build-Grid-Towers-0.99.153.png'),('final-quick-phone.png','Build-Grid-Quick-0.99.153.png'),('delivery-maze-intelligence.png','Build-Grid-Maze-Info-0.99.153.png')]:shutil.copy2(Q/src,out/dst)
notes='''# Build grid 0.99.153 test update

Large native building pictures in a responsive 2×2 Build catalogue; two full rows fit the available panel. ALL and the duplicate power/truck strip are removed. A thin scrollbar remains visible when more buildings are available. Names, costs, selection and current construction remain.

Applied to Quick Game, Maze Escort, Towers, Survival, FFA, Challenge, Campaign, Crystal Skirmish, downloaded Maps and multiplayer. Maze keeps its own tier rail, mission unlocks, per-building stock, Info and convoy controls. Quick/Maze Info uses the same authentic native building picture; report text, availability and native close requests remain. Other Intelligence flows are unchanged.

The exact signed APK was installed and its SHA verified on owned emulator-5562. Focused checks covered large previews, scroll without unintended orders, close/reopen and Android Back. Quick, Maze and MP were also checked at 1280×720. Towers and private MP completed normal native construction. Quick/Maze physical placement updated native defence stock. A separate 171-building preview audit used the identical final native binaries.

MP used an unlisted local host and AI. Downloaded Maps used a temporary daily-access fixture on the owned emulator, restored afterward. No units or defences were seeded. External test instrumentation is not included in the game APK. These are focused Build checks, not whole-game, every-map, physical-phone, public-internet MP or audio certification.

An initial wheel return tap did not open the wheel in Survival and Maps. Focused Back/wheel/Build checks subsequently passed with explicit initial and exit state. The intermittent tap cause was not established; robust repeated-tap behavior is not certified.

Known limitation: Quick Game's large emulator viewport still shows the flat-grey battlefield reproduced on the preserved previous152 app code/assets. The smaller-phone viewport showed textured terrain. The large-viewport symptom remains unfixed. Quick's layout, stock, Info and return checks are separate from that visual limitation. Renderer, context-buffer and WebView-layer experiments were excluded from the delivery.

Version 0.99.153-build-grid-test / 95000262. Install as an update over the retained signed test app. Reuses the same nine cached game-data payloads; no data clear or uninstall. APK is approximately 294 MB. Previous APK/source files are preserved. No GitHub, Google Play, VPS or update-feed publication.

Complete matching source includes the retained project, native preview source and link records, scripts, exact-APK hash comparisons and runtime evidence under work/build-grid-153. Source archive excludes signing secrets.
'''
(out/'Build-Grid-0.99.153-Notes.md').write_text(notes)
shutil.copy2(Q/'VERIFICATION.json',out/'Build-Grid-0.99.153-Verification.json')
print('Local delivery APK, screenshots and verification prepared:',sha)
