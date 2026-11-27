from pathlib import Path
import re,json,runpy,hashlib
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
native=Path('//wsl.localhost/Ubuntu-24.04/home/punkech/wz-blueprint-20261107/source/src')
patterns={
 'native_console':r'\b(?:addConsoleMessage(?:Debounced)?|CONPRINTF|console|consoleForPlayer)\s*\(',
 'native_cards':r'\b(?:addNotification|WZ_Notification|triggerNotification)\s*[({]',
 'mission_message':r'\b(?:addMessage|gameOverMessage|showMessage|hackAddMessage|removeMessage)\s*\(',
 'app_feedback':r'\b(?:showAppNotice|notify|toast|profileError|showReplayPanel|showMainMenuDialog|showRewardReceipt|showError|showNotice)\s*\(|WarzoneNotices\.show\s*\(',
 'android_feedback':r'Toast\.makeText\s*\(|new AlertDialog\.Builder\s*\('}
compiled={k:re.compile(v) for k,v in patterns.items()}
rows=[];files={};script_entries=[]
def scan(name,text,family):
 found=[]
 for line,content in enumerate(text.splitlines(),1):
  stripped=content.strip()
  if stripped.startswith(('//','/*','*','# ')):continue
  for kind,pattern in compiled.items():
   if pattern.search(content):rows.append({'file':name,'line':line,'family':family,'kind':kind,'source':stripped[:450]});found.append(kind)
 if found:files[name]=sorted(set(found))
for p in native.rglob('*'):
 if p.suffix in {'.cpp','.h'}:scan('native-src/'+p.relative_to(native).as_posix(),p.read_text(errors='replace'),'native')
for folder in [R/'app/src/main/assets',R/'app/src/main/java']:
 for p in folder.rglob('*'):
  if p.suffix not in {'.js','.java'} or p.name.startswith('warzone2100') or p.name.startswith('three') or p.name in {'practical-data.js'}:continue
  scan(p.relative_to(R).as_posix(),p.read_text(errors='replace'),'android' if p.suffix=='.java' else 'html')
helper=runpy.run_path(str(R/'tools/integrate-native-runtime.py'));seen=set()
for profile,jsname,dataname in [('shared','warzone/warzone2100.js','warzone/warzone2100.data'),('towers','warzone/warzone2100-towers-052.js','warzone/warzone2100.data'),('multiplayer','multiplayer/warzone2100.js','multiplayer/warzone2100.data')]:
 metadata=helper['package_call']((R/'app/src/main/assets'/jsname).read_text())[3]
 with (R/'warzone-data/src/main/assets'/dataname).open('rb') as data:
  for entry in metadata['files']:
   if not entry['filename'].endswith('.js'):continue
   key=(dataname,entry['filename'],entry['start'],entry['end'])
   if key in seen:continue
   seen.add(key);data.seek(int(entry['start']));raw=data.read(int(entry['end']-entry['start']));assert len(raw)==entry['end']-entry['start']
   name='bundled/'+profile+'/'+entry['filename'].lstrip('/');script_entries.append({'file':name,'sha256':hashlib.sha256(raw).hexdigest()});scan(name,raw.decode(errors='replace'),'bundled-script')
summary={'filesWithCallSites':len(files),'callSiteLines':len(rows),'byKind':{k:sum(x['kind']==k for x in rows) for k in patterns},'bundledScriptEntriesScanned':len(script_entries),'scope':'Notification/message call sites, including dynamic/localized content. This is not a count of unique messages. Native standard widget forms and OS/store/permission prompts are separately scoped.'}
(Q/'inventory.json').write_text(json.dumps({'summary':summary,'files':files,'callSites':rows,'bundledScripts':script_entries},indent=2),encoding='utf-8')
print(json.dumps(summary,indent=2))
