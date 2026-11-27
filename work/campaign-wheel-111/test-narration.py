from intro111 import *
import hashlib,zipfile
with (Q/'final111.apk').open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
package=ui.adb('shell','pm','path','com.rbabbit.warzonetowers.lab').decode().strip().split('package:')[1];remote=ui.adb('shell','sha256sum',package).decode().split()[0]
check('Final narration APK installed exactly',sha==remote,sha);(Q/'final-installed-identity.json').write_text(json.dumps({'sha256':sha,'packagePath':package,'apk':'final111.apk'},indent=2))
with zipfile.ZipFile(Q/'final111.apk') as z:
 expected=json.loads((Q/'intro-audio.json').read_text())['sha256'];entries=[n for n in z.namelist() if n.startswith('res/') and n.endswith('.ogg')];matches=[n for n in entries if hashlib.sha256(z.read(n)).hexdigest()==expected];check('Supplied audio bytes unchanged',len(matches)==1,matches);(Q/'audio-apk-entry.json').write_text(json.dumps(matches))
with zipfile.ZipFile(Q/'final111.apk') as a,zipfile.ZipFile(Q/'delivery-candidate111.apk') as b:
 check('Final wheel and renderer match verified build',all(a.read(n)==b.read(n) for n in ['assets/warzone/ui/command-wheel.js','assets/warzone/ui/command-wheel.css','assets/warzone/index-campaign.html']))
ui.tap('Campaign');a=wait_intro(lambda s:s.get('playing')==True);time.sleep(1);b=intro();check('Narration starts and advances',b.get('playing') and b['positionMs']>a['positionMs'],[a,b]);records=[{'stage':'first-open','a':a,'b':b}]
ui.tap('THE PROJECT');s=wait_intro(lambda s:s.get('introCancelled') and not s.get('playerPresent'));check('First text touch stops narration',True,s);records.append({'stage':'text-touch','state':s})
ui.tap('Back to previous page');wait_intro(lambda s:not s.get('present'));ui.tap('Campaign');s=wait_intro(lambda s:s.get('playing')==True);check('Reopening restarts narration',s['positionMs']<5000,s);records.append({'stage':'reopen','state':s})
ui.adb('shell','input','swipe','1800','850','1800','320','350');s=wait_intro(lambda s:s.get('introCancelled') and not s.get('playerPresent'));check('Scrolling touch stops narration',True,s)
ui.tap('Back to previous page');ui.tap('Campaign');wait_intro(lambda s:s.get('playing')==True);ui.adb('shell','input','keyevent','3');s=wait_intro(lambda s:not s.get('playerPresent'));check('Leaving app stops narration',True,s)
ui.adb('shell','am','start','-W','-n','com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity');check('Resume does not restart dismissed narration',not intro().get('playerPresent'))
ui.tap('Back to previous page');ui.tap('Campaign');wait_intro(lambda s:s.get('playing')==True);ui.tap('CONTINUE');s=intro();check('Footer click stops narration',not s.get('playerPresent'),s);shot('delivery-campaign-save-list')
print('SAVES',ui.labels()[-15:],flush=True);(Q/'narration-observations.json').write_text(json.dumps(records,indent=2))
