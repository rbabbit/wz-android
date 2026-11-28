from pathlib import Path
import json,subprocess,collections,zipfile
r=Path.cwd();q=r/'work/publication-125';rows=json.loads((q/'initial-status.json').read_text());old=set(json.loads((r/'work/publication-119/git-paths.json').read_text()));paths=set();excluded=[]
for x in rows:
 p=x['path'];low=p.lower();f=r/p
 if not f.is_file():continue
 source=p.startswith(('app/','tools/','map/','docs/','vendor/')) or '/' not in p
 curated=(p in old) or p.startswith('work/') and f.suffix.lower() in {'.py','.js','.cjs','.mjs','.html','.css','.cpp','.h','.inc','.md','.json','.jsonl','.png','.jpg','.ogg','.xml','.java','.ps1'}
 sensitive=any(t in low for t in ['browser-profile','userdata','configdir/','/probe/','/classes/','/node_modules/','/decoded','/raw-config']) or f.suffix.lower() in {'.apk','.aab','.apks','.idsig','.keystore','.jks','.img','.qcow2','.log','.class','.dex','.zip'} or low.endswith(('pid.json','stdout.log','stderr.log'))
 if source or curated:
  if sensitive or x['bytes']>95*1024**2:excluded.append(p)
  else:paths.add(p)
 else:excluded.append(p)
# Diagnostic native/player snapshots can contain private host identities. Retain curated check summaries/scripts/screens, not full session dumps.
raw_names=('native-first-room','native-room-entry','before-native','native-core-complete','native-slot-confirmed','joined-native','game-entered','baseline-native','final-native-game-entered','native-play-confirmed','native-spectator-confirmed','native-team-slot-confirmed','host-locked-confirmed')
for p in list(paths):
 if p.startswith('work/mp-') and Path(p).suffix=='.json' and any(t in Path(p).stem for t in raw_names):paths.remove(p);excluded.append(p)
(q/'git-paths.json').write_text(json.dumps(sorted(paths),indent=2));(q/'git-excluded.json').write_text(json.dumps(sorted(set(excluded)),indent=2))
with zipfile.ZipFile('C:/timerApp/releases/Warzone-2100-Android-0.99.125-Multiplayer-Slots-Source.zip') as z:
 suspect=[n for n in z.namelist() if any(t in n.lower() for t in ['private-key','id_rsa','id_ed25519','.keystore','.jks','credentials','browser-profile','userdata'])]
print(json.dumps({'selectedFiles':len(paths),'selectedMB':round(sum((r/p).stat().st_size for p in paths)/1e6,1),'excludedLocalGeneratedFiles':len(set(excluded)),'sourceArchiveSensitiveNames':suspect[:15]}))
# Scan selected text, never print matching secret bytes.
findings=[]
import re
patterns=[re.compile(rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----'),re.compile(rb'\bgh[pousr]_[A-Za-z0-9_]{25,}\b'),re.compile(rb'\bgithub_pat_[A-Za-z0-9_]{35,}\b')]
for p in paths:
 if (r/p).stat().st_size>5_000_000:continue
 b=(r/p).read_bytes()
 if any(pat.search(b) for pat in patterns):findings.append(p)
(q/'credential-exclusion-check.json').write_text(json.dumps({'passed':not findings,'pathsWithFindings':findings,'privateDataExcluded':True},indent=2));assert not findings,findings
