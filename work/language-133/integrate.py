"""Narrow source integration; the initial fallback is retained beside this script."""
from pathlib import Path
import re,json
R=Path.cwd(); A=R/'app/src/main/assets'; J=R/'app/src/main/java/com/rbabbit/blocknight/warzone'
changed=[]
def save(p,s):
 old=p.read_text(encoding='utf-8');
 if old!=s:p.write_text(s,encoding='utf-8',newline='\n');changed.append(str(p.relative_to(R)))
for p in A.rglob('*.html'):
 if 'mapmaker' in p.parts:continue
 s=p.read_text(encoding='utf-8')
 if '<head' not in s:continue
 # Guide/Hub use /assets/, battlefield uses /. Both point to the same resources.
 url='/assets/warzone/ui/language.js' if p.relative_to(A).parts[0] in {'guide','hub'} else '/warzone/ui/language.js'
 s=re.sub(r'(<head\b[^>]*>)',r'\1<script src="'+url+r'"></script>',s,count=1)
 if p.parent.name=='warzone' and p.name.startswith('index'):
  needle="new TextEncoder().encode(touchConfig + graphicsConfig + musicConfig), true, true, true);"
  if needle in s:s=s.replace(needle,needle+'\n            window.WarzoneI18n.prepare(Module, previousConfig);',1)
  # Existing loader is asynchronous; finish language loading before main reads config.
  s=s.replace('createWZModule(Module).then(function(ResultModule)', 'window.WarzoneI18n.ready.then(() => createWZModule(Module)).then(function(ResultModule)')
 if p.relative_to(A).as_posix()=='multiplayer/engine.html':
  s=s.replace('async function boot(){','async function boot(){\n await window.WarzoneI18n.ready;')
  s=s.replace('window.PcMultiplayerNativeUI?.initialize?.(Module);','window.WarzoneI18n.prepare(Module);window.PcMultiplayerNativeUI?.initialize?.(Module);')
 save(p,s)
# Share the same Android preference/catalog bridge on every local WebView.
for name in ['MainActivity.java','MultiplayerActivity.java','GuideView.java','HubView.java']:
 p=J/name;s=p.read_text(encoding='utf-8')
 if name in {'MainActivity.java','MultiplayerActivity.java'}:
  s=s.replace('super.onCreate(state);','super.onCreate(state);\n    GameLanguage.initialize(this);',1)
  needle='webView.addJavascriptInterface('
  at=s.index(needle);s=s[:at]+'webView.addJavascriptInterface(new GameLanguage.Bridge(this), "WarzoneLanguageAndroid");\n    '+s[at:]
 else:
  s=s.replace('browser = new WebView(context);','browser = new WebView(context);\n        browser.addJavascriptInterface(new GameLanguage.Bridge(context), "WarzoneLanguageAndroid");',1)
 if name=='MultiplayerActivity.java':
  s=s.replace('return "warzone-command-pages.js".equals(path)', 'return "warzone-command-pages.js".equals(path)') # UI subdirectory is already allowed.
 save(p,s)
# Translate only UI setter arguments, never catalog/protocol/identity literals.
# Balanced scanning preserves ternaries, callbacks, escapes, and resource overloads.
methods={'setText','setHint','setContentDescription','setTitle','setMessage','setPositiveButton','setNegativeButton','setNeutralButton'}
def arguments(s,start):
 depth=0;quote=None;escape=False
 for i in range(start,len(s)):
  ch=s[i]
  if quote:
   if escape:escape=False
   elif ch=='\\':escape=True
   elif ch==quote:quote=None
  elif ch in '\"\'':quote=ch
  elif ch in '([{':depth+=1
  elif ch in ')]}':
   if depth==0:return i
   depth-=1
  elif ch==',' and depth==0:return i
 return None
counts={}
for p in J.glob('*.java'):
 if p.name in {'GameLanguage.java'}:continue
 # UI setters in these files are the render boundary. Data/network classes are excluded.
 if not any(x in p.stem for x in ['View','Menu','Dialog','Activity','WarTable','Theme','Bootstrap','Feedback']):continue
 s=p.read_text(encoding='utf-8');edits=[]
 for m in re.finditer(r'\.('+ '|'.join(methods)+r')\s*\(',s):
  start=m.end();end=arguments(s,start)
  if end is None:continue
  value=s[start:end].strip()
  if not value or value.startswith('GameLanguage.') or value in {'null','originalText','busyText'}:continue
  # User/native/map names and editable content are deliberately not lookup keys.
  if re.search(r'\.name\b|\.title\b|playerName|mapName|\.getText\(|\.getString\(|\.getSpannable',value):continue
  if not ('"' in value or value in {'value','label','text','question','detail','message','replayText(won)','replayText(true)'}):continue
  edits.append((start,end,'GameLanguage.text('+s[start:end]+')'))
 for start,end,value in reversed(edits):s=s[:start]+value+s[end:]
 if edits:counts[p.name]=len(edits);save(p,s)
p=R/'app/build.gradle.kts';s=p.read_text(encoding='utf-8').replace('95_000_232','95_000_233').replace('"0.99.132"','"0.99.133"');save(p,s)
(R/'work/language-133/integration.json').write_text(json.dumps({'files':changed,'setterCounts':counts},indent=2))
print(json.dumps({'files':len(changed),'localizedSetters':sum(counts.values())}))
