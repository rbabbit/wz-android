from pathlib import Path
import json,datetime,subprocess
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
def read(n):return json.loads((Q/n).read_text())
pub={'version':'0.99.142','versionCode':95000242,'sourceCommit':read('github-source-verified.json')['commit'],'exactTestedAPK':read('DELIVERY.json')['smallAPK'],
 'GitHubRelease':read('github-release-published.json'),'VPS':read('vps-deployment.json'),'website':read('website-published.json'),
 'SourceForgeAPK':read('sourceforge-files-uploaded.json'),'SourceForgeSource':read('sourceforge-source-uploaded.json'),'SourceForgeDefault':read('sourceforge-default-verified.json'),
 'completeSource':read('SOURCE.json'),'PlayAAB':read('play-BUILD.json'),'PlayRuntimeParity':read('play-parity.json'),'publicChecks':read('final-public-verified.json'),
 'updateNotesPlayerFacingOnly':True,'PlayConsoleSubmitted':False,'noNewGameplayTestsDuringPublication':True,'previousReleasesAndSavesPreserved':True,'recordedUTC':datetime.datetime.now(datetime.timezone.utc).isoformat()}
pub['exactTestedAPK']['published']=True
(Q/'PUBLICATION.json').write_text(json.dumps(pub,indent=2))
readme=R/'README.md';text=readme.read_text();intro='''## Release 0.99.142 — VTOL controls and manufacturing fixes

Added VTOL selection, ALT patrol and Rearm controls. Fixed VTOL blueprint factory selection and availability checks, with clearer factory/research/module prerequisites. Existing game-language support is retained.

See [release notes](work/publication-142/README.md) and [release verification](docs/releases/0.99.142.md).

'''
if '## Release 0.99.142' not in text:readme.write_text(text.replace('# Warzone Towers\n\n','# Warzone Towers\n\n'+intro,1))
agents=R/'AGENTS.md';text=agents.read_text();memory='''
## Published VTOL controls and manufacturing142

2026-11-29: User explicitly authorized exact tested142 APK/source publication to GitHub, VPS/hash and SourceForge, plus local signed Play AAB delivery. Retain shared capability-based VTOL Select/ALT Patrol/Rearm and native host-limit/body-module checks. A fresh VTOL was created through physical designer choices, saved and manufactured in private T4 MP; normal EMAG FFA verifies the off guard. See work/publication-142/PUBLICATION.json. Engines/data/language catalogs retained, Vanilla excluded. Play AAB delivered, no Play Console submission. Future builds require their own authorization.

Player-facing in-app update and release notes must contain only features, bug fixes and useful player instructions. Keep user/conversation details, testing fixtures, signing/build machinery and publication history in separate verification records.
'''
if '## Published VTOL controls and manufacturing142' not in text:agents.write_text(text+memory)
print(json.dumps({'receiptReady':True,'release':pub['GitHubRelease']['release'],'sourceSHA256':pub['completeSource']['sha256'],'AAB':pub['PlayAAB']['delivery']}),flush=True)
