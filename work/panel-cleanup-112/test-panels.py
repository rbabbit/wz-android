from qa112 import *
import hashlib

def headers():
 return e("""(()=>{let g=document.getElementById('warzone-game-frame')?.contentWindow;return JSON.stringify([document,g?.document].filter(Boolean).flatMap(doc=>{let w=doc.defaultView;return [...doc.querySelectorAll('.cw-panelbar')].filter(b=>b.getClientRects().length&&w.getComputedStyle(b).visibility!=='hidden').map(b=>{let c=b.querySelector('.cw-panelclose'),i=c?.querySelector('img'),s=c&&w.getComputedStyle(c),r=c?.getBoundingClientRect(),ir=i?.getBoundingClientRect();return {panel:b.parentElement.id,title:b.querySelector('strong')?.textContent,parentCount:doc.querySelectorAll('.cw-parent').length,buttons:b.querySelectorAll('button').length,icon:i?.getAttribute('src'),width:r?.width,height:r?.height,iconWidth:ir?.width,iconHeight:ir?.height,border:s?.borderWidth,background:s?.backgroundColor,shadow:s?.boxShadow,aria:c?.getAttribute('aria-label'),withinViewport:!!r&&r.left>=0&&r.right<=w.innerWidth&&r.top>=0&&r.bottom<=w.innerHeight};});}));})()""")

def inspect(name):
 h=headers();check(name+' header visible',len(h)==1,h)
 b=h[0]
 check(name+' discreet borderless chevron',b['buttons']==1 and b['parentCount']==0 and b['icon'].endswith('/caret-down.svg') and b['iconWidth']==14 and b['iconHeight']==14 and b['width']>=40 and b['height']>=40 and b['border']=='0px' and b['background']=='rgba(0, 0, 0, 0)' and b['shadow']=='none' and b['withinViewport'],b)
 (Q/('headers-'+name+'.json')).write_text(json.dumps(h,indent=2));shot(name)
 return b

def closed():
 wait(lambda s:not s['research'] and not s['help'] and not s['panels']['page'] and not s['panels']['buildOpen'])

with (Q/'final112.apk').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
package=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
check('Exact installed APK',digest==ui.adb('shell','sha256sum',package).decode().split()[0],digest)
(Q/'installed-identity.json').write_text(json.dumps({'sha256':digest,'packagePath':package},indent=2))
ui.tap('Campaign');ui.tap('CONTINUE');ui.tap('Load Alpha campaign, Campaign checkpoint')
wait(lambda s:s.get('campaign') and s['campaign'].get('worldSafe') and bool(s.get('wheel')),90)
for key in ['research','build','factory']:
 mainwheel();tap('#cw-sectors [data-cw='+key+']')
 wait(lambda s:s['research'] if key=='research' else s['panels']['buildOpen'] if key=='build' else s['panels']['page']=='factory')
 b=inspect('wide-'+key)
 ui.tap(b['aria']);closed();check(key+' chevron closes existing panel',True)

for key in ['queue','players','help']:
 menu();tap('#cw-sectors [data-cw='+key+']')
 wait(lambda s:s['help'] if key=='help' else s['panels']['page']==key)
 b=inspect('wide-'+key);ui.tap(b['aria']);closed();check(key+' chevron closes existing panel',True)

for i in range(2):
 mainwheel();tap('#cw-sectors [data-cw=research]');wait(lambda s:s['research']);b=inspect('repeat-research-'+str(i));ui.tap(b['aria']);closed()
check('Repeated close and reopen restores wheel input',True)
mainwheel();m=menu();check('Main wheel Menu retained',m['wheel']['menu'] and len(m['sectors'])==5 and not m['headerActions'])
ui.back();wait(lambda s:s['wheel']['open'] and not s['wheel']['menu']);check('Main Menu Back restores commands',True)
print('Core panels passed. Continue with native factory navigation and compact coverage.',flush=True)
