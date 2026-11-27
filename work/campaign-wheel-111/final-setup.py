from qa111 import *
import hashlib
if (Q/'checks.jsonl').exists() and not (Q/'checks-initial.jsonl').exists():(Q/'checks-initial.jsonl').write_bytes((Q/'checks.jsonl').read_bytes());(Q/'checks.jsonl').write_text('')
with (Q/'delivery-candidate111.apk').open('rb') as f:local=hashlib.file_digest(f,'sha256').hexdigest()
package=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1]
remote=ui.adb('shell','sha256sum',package).decode().split()[0];check('Exact installed APK hash',local==remote,local)
(Q/'installed-identity.json').write_text(json.dumps({'sha256':local,'packagePath':package,'apk':'delivery-candidate111.apk'},indent=2))
ui.tap('Campaign');shot('delivery-setup-top')
seen=[]
for i in range(9):
 labels=ui.labels();seen.extend(a for a,b,c in labels if a)
 if any('Good luck, Commander.' in a for a,b,c in labels):break
 root=ui.tree();nodes=[n for n in root.iter('node') if n.get('scrollable')=='true' and n.get('class')=='android.widget.ScrollView']
 assert nodes,'Missing native copy scroller'
 node=nodes[-1];x1,y1,x2,y2=map(int,re.findall(r'\d+',node.get('bounds')))
 ui.adb('shell','input','swipe',str((x1+x2)//2),str(y2-45),str((x1+x2)//2),str(y1+35),'350')
else:raise RuntimeError('Could not reach end of supplied narrative')
shot('delivery-setup-bottom')
for text in ['THE PROJECT','THE YEAR IS 2100.','North American Strategic Defense Agency','YOUR MISSION','THE CAMPAIGN','ALPHA','BETA','GAMMA','YOU ARE IN COMMAND','Good luck, Commander.']:
 check('Campaign copy '+text,any(text in t for t in seen))
check('New Campaign footer retained',any(a=='NEW CAMPAIGN' for a,b,c in ui.labels()))
(Q/'setup-observed-text.json').write_text(json.dumps(sorted(set(seen)),indent=2))
ui.tap('NEW CAMPAIGN')
print('Launched final APK Campaign.',flush=True)
