"""Isolated console-only notification renderer build; retain all 0.93 gameplay objects."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,runpy,re,shutil,hashlib,difflib
R=Path(__file__).resolve().parents[1];O=R/'vendor/native-099';O.mkdir(parents=True,exist_ok=True)
H=runpy.run_path(str(R/'tools/build-native-selection-089.py'));sha=H['digest'];write=H['jwrite'];old=json.loads((R/'vendor/native-093/native-build.json').read_text())
HELPER='''
// App-only presentation marker. Message storage, events, lifetimes and sounds stay native.
static bool mobileNotificationTheme()
{
#ifdef __EMSCRIPTEN__
 FILE *f = fopen("/tmp/warzone-notification-theme-v99", "rb");
 if (!f) return false;
 const bool enabled = fgetc(f) == '1'; fclose(f); return enabled;
#else
 return false;
#endif
}
static PIELIGHT mobileNoticeColour(uint8_t r, uint8_t g, uint8_t b)
{
 PIELIGHT c; c.fromRGBA(r,g,b,255); return c;
}
static void mobileNotificationBox(int x1,int y1,int x2,int y2)
{
 pie_UniTransBoxFill(x1,y1,x2,y2,mobileNoticeColour(210,210,210));
 if (x2-x1>2 && y2-y1>2) pie_UniTransBoxFill(x1+1,y1+1,x2-1,y2-1,mobileNoticeColour(17,17,17));
}
'''
def patch(s,family):
 original=s
 if family=='offline':
  a='static void towersConsoleBoxFill(int x1, int y1, int x2, int y2)\n{';assert s.count(a)==1
  s=s.replace(a,a+'\n\tif (mobileNotificationTheme()) { mobileNotificationBox(x1,y1,x2,y2); return; }',1)
  s=s.replace('if (towersSageTheme()) return towersSageColour(244,244,244);','if (mobileNotificationTheme() || towersSageTheme()) return towersSageColour(244,244,244);',1)
  s=s.replace('PIELIGHT colour = towersSageTheme() ?', 'PIELIGHT colour = (mobileNotificationTheme() || towersSageTheme()) ?')
  fn='towersConsoleBoxFill'
 else:
  s=s.replace('iV_TransBoxFill(', 'mobileConsoleBoxFill(')
  s=s.replace('PIELIGHT getConsoleTextColor(int player)\n{','PIELIGHT getConsoleTextColor(int player)\n{\n\tif (mobileNotificationTheme()) return mobileNoticeColour(244,244,244);',1)
  s=s.replace('PIELIGHT colour = mode ?', 'PIELIGHT colour = mobileNotificationTheme() ? mobileNoticeColour(244,244,244) : mode ?')
  fn='mobileConsoleBoxFill'
  extra='''\nstatic void mobileConsoleBoxFill(int x1,int y1,int x2,int y2)
{
 if (mobileNotificationTheme()) mobileNotificationBox(x1,y1,x2,y2);
 else iV_TransBoxFill(x1,y1,x2,y2);
}
'''
 anchor='// Towers opts in' if family=='offline' else '// FIXME: When we switch over to full JS'
 assert s.count(anchor)==1;s=s.replace(anchor,HELPER+(extra if family!='offline' else '')+'\n'+anchor,1)
 if '#include <cstdio>' not in s:s=s.replace('#include <string>','#include <cstdio>\n#include <string>',1)
 # Keep text positions and justification; tighten only the backdrop around the actual text.
 pattern=re.escape(fn)+r'\(mainConsole\.topX - CON_BORDER_WIDTH,[\s\S]*?getNumberConsoleMessages\(\) \* linePitch\) \+ CON_BORDER_HEIGHT - linePitch\);'
 m=re.search(pattern,s);assert m,(family,'console backdrop anchor')
 block='''if (mobileNotificationTheme())
            {
                int left = int(mainConsole.topX + mainConsole.width), right = int(mainConsole.topX);
                for (auto &message : ActiveMessages)
                {
                    const int width = int(message.display.width());
                    int x = int(mainConsole.topX);
                    if (message.JustifyType == RIGHT_JUSTIFY) x += int(mainConsole.width) - width;
                    else if (message.JustifyType == CENTRE_JUSTIFY) x += (int(mainConsole.width) - width) / 2;
                    left = std::min(left,x); right = std::max(right,x+width);
                }
                mobileNotificationBox(left-8,mainConsole.topY-mainConsole.textDepth-6,right+8,
                    mainConsole.topY+(getNumberConsoleMessages()*linePitch)+6-linePitch);
            }
            else { '''+m.group(0)+' }'
 s=s[:m.start()]+block+s[m.end():]
 # Info messages use their natural text width; stock drawing is retained without the marker.
 if family=='offline':
  a='if (towersSageTheme()) pie_UniTransBoxFill(0, 0, tmp, 18, towersSageColour(17,17,17));'
  assert s.count(a)==1;s=s.replace(a,'if (mobileNotificationTheme()) mobileNotificationBox(tmp-int(i->display.width())-12,0,tmp-2,18);\n\t\telse '+a,1)
 else:
  a='drawBlueBox(0, 0,tmp, 18);';assert s.count(a)==1;s=s.replace(a,'if (mobileNotificationTheme()) mobileNotificationBox(tmp-int(i->display.width())-12,0,tmp-2,18);\n\t\telse '+a,1)
 assert s.count('ActiveMessages.emplace_back')==original.count('ActiveMessages.emplace_back')
 assert s.count('InfoMessages.emplace_back')==original.count('InfoMessages.emplace_back')
 return s
caches={k:Path(v) for k,v in old['cacheRoots'].items()};env={};before={};compiles=[]
for family,cache in caches.items():
 env[family]=H['environment'](cache);before[family]=H['frozen'](cache);write(O/'proof'/ (family+'-cache-before.json'),before[family])
 src=cache/'source/src/console.cpp';text=src.read_text();out=O/'source'/family/'src/console.cpp';out.parent.mkdir(parents=True,exist_ok=True);out.write_text(patch(text,family));(out.parent/'console-before.cpp').write_text(text)
 (out.parent/'console.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),out.read_text().splitlines(True),fromfile='a/src/console.cpp',tofile='b/src/console.cpp')))
 obj=O/'objects'/family/'console.cpp.o';obj.parent.mkdir(parents=True,exist_ok=True);original,cmd=H['compile_command'](cache,'src/console.cpp',out,obj)
 compiles.append((family,cmd,obj,sha(src),sha(out)))
# Native notification cards have a separate blue backdrop from console.cpp.
for family,cache in caches.items():
 src=cache/'source/src/notifications.cpp';text=src.read_text();out=O/'source'/family/'src/notifications.cpp'
 helper="\n#include <cstdio>\nstatic bool mobileNotificationTheme099(){FILE *f=fopen(\"/tmp/warzone-notification-theme-v99\",\"rb\");if(!f)return false;bool on=fgetc(f)=='1';fclose(f);return on;}\n"
 anchor='// MARK: - Notification Ignore List';assert text.count(anchor)==1
 patched=text.replace(anchor,helper+'\n'+anchor,1)
 target='pie_UniTransBoxFill(x0, y0, x1, y1, WZCOL_NOTIFICATION_BOX);';assert patched.count(target)==1
 patched=patched.replace(target,'pie_UniTransBoxFill(x0, y0, x1, y1, mobileNotificationTheme099() ? pal_RGBA(17,17,17,255) : WZCOL_NOTIFICATION_BOX);',1)
 # Every notification uses these shared button/title renderers. Keep the native
 # palette for desktop, but remove blue medium/disabled text in the mobile skin.
 target='\n\tif (isActionButton)\n\t{';assert patched.count(target)==1
 patched=patched.replace(target,'\n\tif (mobileNotificationTheme099())\n\t{\n\t\tconst uint8_t ink = greyOut ? 136 : (hilight || isActionButton ? 244 : 188);\n\t\tcolour = pal_RGBA(ink, ink, ink, 255);\n\t}\n'+target,1)
 target='setFontColour(WZCOL_TEXT_BRIGHT);';assert patched.count(target)==2
 patched=patched.replace(target,'setFontColour(mobileNotificationTheme099() ? pal_RGBA(244,244,244,255) : WZCOL_TEXT_BRIGHT);')
 out.write_text(patched);(out.parent/'notifications-before.cpp').write_text(text)
 (out.parent/'notifications.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),patched.splitlines(True),fromfile='a/src/notifications.cpp',tofile='b/src/notifications.cpp')))
 obj=O/'objects'/family/'notifications.cpp.o';original,cmd=H['compile_command'](cache,'src/notifications.cpp',out,obj)
 compiles.append((family,cmd,obj,sha(src),sha(out)))

def compile_one(row):
 family,cmd,obj,b,a=row;secs=H['execute'](cmd,caches[family],env[family],O/'logs'/('compile-'+family+'-'+obj.name+'.log'));print('compiled '+family,flush=True);return dict(family=family,object=str(obj.relative_to(O)),sha256=sha(obj),beforeSource=b,afterSource=a,seconds=secs,command=cmd)
with ThreadPoolExecutor(max_workers=2) as p:results=list(p.map(compile_one,compiles))
def link_one(row):
 variant=row['variant'];family='multiplayer' if variant=='multiplayer' else 'offline';cmd=[]
 for token in row['isolatedCommand']:
  if '/vendor/native-093/' in token:token=str(R/'vendor/native-093'/token.split('/vendor/native-093/',1)[1])
  cmd.append(token)
 for source in ['console.cpp','notifications.cpp']:
  target=H['target']('src/'+source);assert cmd.count(target)==1;cmd[cmd.index(target)]=str(O/'objects'/family/(source+'.o'))
 out=O/'raw'/variant;out.mkdir(parents=True,exist_ok=True);cmd[cmd.index('-o')+1]=str(out/'warzone2100.html')
 secs=H['execute'](cmd,caches[family],env[family],O/'logs'/('link-'+variant+'.log'));print('linked '+variant,flush=True);return dict(variant=variant,isolatedCommand=cmd,seconds=secs,raw=[dict(file=n,bytes=(out/n).stat().st_size,sha256=sha(out/n)) for n in ['warzone2100.js','warzone2100.wasm']])
with ThreadPoolExecutor(max_workers=2) as p:links=list(p.map(link_one,old['links']))
for family,cache in caches.items():assert H['frozen'](cache)==before[family],family+' warm cache changed'
write(O/'native-build.json',dict(version='0.99.101',passed=True,consoleAndNotificationCardsOnly=True,compiles=results,links=links,cacheRoots=old['cacheRoots'],baselineProofSHA256=sha(R/'vendor/native-093/native-build.json'),warmSourcesObjectsLibrariesAndRawOutputsUnchanged=True,noGameplayObjectsChanged=True))
print('Native console build passed',flush=True)
