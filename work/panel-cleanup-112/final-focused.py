from qa112 import *
import hashlib,zipfile

with (Q/'final112.apk').open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
package=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
check('Exact installed APK',digest==ui.adb('shell','sha256sum',package).decode().split()[0],digest)
(Q/'installed-identity.json').write_text(json.dumps({'sha256':digest,'packagePath':package},indent=2))
with zipfile.ZipFile(Q/'shared-checked112.apk') as old,zipfile.ZipFile(Q/'final112.apk') as new:
 js='assets/warzone/ui/command-wheel.js';css='assets/warzone/ui/command-wheel.css'
 check('Nine-panel shared code unchanged from verified candidate',old.read(js)==new.read(js) and old.read(css).replace(b'top:8px;z-index:2}',b'top:8px;z-index:21}')==new.read(css))

ui.tap('Quick Game');ui.tap('PLAY LEVEL 1')
wait(lambda s:s.get('wheel',{}).get('mode')=='quick' and any(x['key']=='t1' and x['enabled'] for x in s['sectors']),90)
for name,size in [('wide',None),('compact','1280x720')]:
 if size:ui.adb('shell','wm','size',size)
 mainwheel();tap('#cw-sectors [data-cw=t1]')
 wait(lambda s:e("JSON.stringify(document.getElementById('warzone-game-frame')?.contentWindow.QuickTowers?.report?.().buildMenuOpen)")==True)
 hit=e("(()=>{let c=document.querySelector('.cw-quick-picker-close'),r=c.getBoundingClientRect();return document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===c;})()")
 check('Quick '+name+' chevron is above picker content',hit)
 discreet('.cw-quick-picker-close','quick-build-picker-'+name)
 tap_panel('.cw-quick-picker-close')
 wait(lambda s:e("JSON.stringify(document.getElementById('warzone-game-frame')?.contentWindow.QuickTowers?.report?.().buildMenuOpen)")==False)
 mainwheel();check('Quick '+name+' picker chevron restores wheel input',state()['wheel']['open']);ui.back()
ui.adb('shell','wm','size','2400x1080')
ui.back();ui.wait('Return to Quick Game?');ui.tap('Return');ui.wait('PLAY LEVEL 1');ui.back();ui.wait('Campaign')

# Representative final-APK integrated return path; all nine header types were
# already exercised before the final, Quick-only stacking correction.
ui.tap('Campaign');ui.tap('CONTINUE');ui.tap('Load Alpha campaign, Campaign checkpoint')
wait(lambda s:s.get('campaign') and s['campaign'].get('worldSafe') and bool(s.get('wheel')),90)
mainwheel();tap('#cw-sectors [data-cw=research]');wait(lambda s:s['research']);inspect('final-research');tap_panel('#blocknight-research-shell .cw-panelclose');closed();check('Final Research chevron closes and restores input',True)
menu();s=state();check('Main wheel Menu retained',s['wheel']['menu'] and len(s['sectors'])==5 and not s['headerActions'])
tap('#cw-sectors [data-cw=help]');wait(lambda s:s['help']);inspect('final-help');tap_panel('#warzone-towers-help .cw-panelclose');closed();check('Final Help chevron closes and restores input',True)
mainwheel();check('Final integrated wheel input restored',state()['wheel']['open']);ui.back()
print('Focused final-APK verification complete.',flush=True)
