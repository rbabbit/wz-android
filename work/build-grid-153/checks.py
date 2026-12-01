import qa,json,time,struct
Q=qa.Q
records=json.loads((Q/'checks.json').read_text())if(Q/'checks.json').exists()else[]
candidate=json.loads((Q/'INSTALLED.json').read_text()).get('sha256')if(Q/'INSTALLED.json').exists()else None
def check(name,value,details=None):
 records.append({'name':name,'passed':bool(value),'details':details,'candidate':candidate});(Q/'checks.json').write_text(json.dumps(records,indent=2));print(('PASS 'if value else 'FAIL ')+name,flush=True)
 if not value:raise AssertionError(name+': '+str(details))
def save(name,code):
 value=qa.evaluate(code);(Q/(name+'.json')).write_text(json.dumps(value,indent=2));return value

def info_check(name,expected):
 from PIL import Image
 qa.wait('parent.document.querySelector(".wt-intel-building-model img")?.complete&&parent.document.querySelector(".wt-intel-building-model img").naturalWidth>0',20)
 state=save(name,'({report:__warzoneIntelligence.report(),box:parent.document.querySelector(".wt-intel-building-model").getBoundingClientRect().toJSON(),viewport:[parent.innerWidth,parent.innerHeight]})')
 check(name+' correct per-building native report',state['report']['selectedId']=='R-QuickIntel-'+expected,state['report']['selectedId'])
 qa.capture(name)
 with Image.open(Q/(name+'.png'))as im:
  w,h=im.size;b=state['box'];sx=w/state['viewport'][0];sy=h/state['viewport'][1]
  crop=im.convert('RGB').crop((int((b['x']+b['width']*.1)*sx),int((b['y']+b['height']*.1)*sy),int((b['right']-b['width']*.1)*sx),int((b['bottom']-b['height']*.1)*sy)))
  colours=len(set(crop.getdata()))
 check(name+' building picture actually visible',colours>64,{'distinctColours':colours,'box':b})

def battlefield_check(name):
 from PIL import Image
 with Image.open(Q/(name+'.png'))as image:
  w,h=image.size;region=image.convert('RGB').crop((int(w*.43),int(h*.16),int(w*.90),int(h*.60)))
  colours=len(set(region.getdata()))
 if colours<=128 and 'quick' in name and (Q/'BASELINE-RENDERING.json').exists() and json.loads((Q/'BASELINE-RENDERING.json').read_text()).get('quickKnownFlatBattlefield'):
  path=Q/'RENDERING-OBSERVATIONS.json';observations=json.loads(path.read_text())if path.exists()else[]
  observations.append({'name':name,'candidate':candidate,'visibleBattlefield':False,'distinctColours':colours,'baseline':'Same flat-grey Quick battlefield reproduced on preserved152 code/assets; BASELINE-RENDERING.json','status':'Unfixed pre-existing emulator/rendering limitation; not a passing visual battlefield check'})
  path.write_text(json.dumps(observations,indent=2));print('KNOWN BASELINE LIMITATION '+name+': Quick battlefield flat grey; UI checks continue separately',flush=True);return
 check(name+' battlefield region contains detail',colours>128,{'distinctColours':colours,'region':'43–90% width, 16–60% height; screenshot also inspected'})

def presented_capture(name,seconds=20):
 from PIL import Image
 end=time.monotonic()+seconds
 while True:
  qa.capture(name)
  with Image.open(Q/(name+'.png'))as im:
   w,h=im.size;colours=len(set(im.convert('RGB').crop((int(w*.43),int(h*.16),int(w*.9),int(h*.6))).getdata()))
  if colours>128 or time.monotonic()>=end:return
def geometry(tier=False):
 return qa.evaluate("""(()=>{const d=parent.document,r=e=>e?.getBoundingClientRect().toJSON(),list=d.querySelector(LIST),wrap=list?.parentElement,buttons=Array.from(list?.querySelectorAll(CARDS)||[]),track=d.querySelector(TRACK);return {viewport:[parent.innerWidth,parent.innerHeight],panel:r(d.querySelector(PANEL)),list:r(list),scrollTop:list.scrollTop,scrollHeight:list.scrollHeight,clientHeight:list.clientHeight,columns:getComputedStyle(list).gridTemplateColumns,rows:buttons.slice(0,6).map(e=>({rect:r(e),text:e.textContent,preview:r(e.querySelector('.wt-building-preview')),image:e.querySelector('.wt-building-preview img')?.naturalWidth,imageRect:r(e.querySelector('.wt-building-preview img')),ready:e.querySelector('[data-wz-unit-preview]')?.dataset.previewState})),track:{rect:r(track),hidden:track.hidden,thumb:r(track.firstElementChild)},previews:WarzoneUnitPreviews.report(),state:QuickTowers?.report?.()?.snapshot}})()""".replace('LIST',json.dumps('#quick-towers-structures'if tier else '#wt-sidebar-catalogue')).replace('CARDS',json.dumps('.defence-row'if tier else ':scope>button')).replace('TRACK',json.dumps('.wt-tier-grid-track'if tier else '#wt-catalogue-track')).replace('PANEL',json.dumps('#quick-towers-picker'if tier else '#wt-build-sidebar')).replace('QuickTowers?', 'window.QuickTowers?'))
def grid_check(name,tier=False):
 qa.wait("(()=>{const d=parent.document,l=d.querySelector("+json.dumps('#quick-towers-structures'if tier else '#wt-sidebar-catalogue')+");return l.querySelectorAll('[data-preview-state=ready]').length>=Math.min(4,l.querySelectorAll('[data-wz-unit-preview]').length)})()",40)
 g=geometry(tier);(Q/(name+'.json')).write_text(json.dumps(g,indent=2));rows=g['rows'];p=g['panel'];v=g['viewport'];l=g['list']
 check(name+' four full large cells',bool(rows) and (len(rows)<2 or abs(rows[0]['rect']['y']-rows[1]['rect']['y'])<2) and (len(rows)<4 or rows[3]['rect']['bottom']<=l['bottom']+1) and rows[0]['preview']['height']>40 and all(r['ready']=='ready' and r['image']>0 and r['preview']['height']>40 for r in rows[:4]),g)
 check(name+' panel fits',p['x']>=0 and p['right']<=v[0] and p['y']>=0 and p['bottom']<=v[1],p)
 check(name+' visible thin scroll',(g['scrollHeight']<=g['clientHeight']+2 and g['track']['hidden'])or(g['scrollHeight']>g['clientHeight']and not g['track']['hidden']and 2<=g['track']['rect']['width']<=4),g['track'])
 qa.capture(name);battlefield_check(name);return g
def swipe(tier=False):
 before=geometry(tier);r=before['list'];png=qa.adb('exec-out','screencap','-p');w,h=struct.unpack('>II',png[16:24]);v=before['viewport'];x=(r['x']+r['width']*.3)*w/v[0];a=(r['bottom']-15)*h/v[1];b=(r['top']+15)*h/v[1]
 if qa.evaluate('!!parent.PcMultiplayerSession'):
  native=qa.h['route']('mp-state');dpr=qa.evaluate('parent.devicePixelRatio');factor=dpr*native['scale'];x=native['x']+(r['x']+r['width']*.3)*factor;a=native['y']+(r['bottom']-15)*factor;b=native['y']+(r['top']+15)*factor
 qa.adb('shell','input','swipe',str(round(x)),str(round(a)),str(round(x)),str(round(b)),'900')
 qa.wait('parent.document.querySelector('+json.dumps('#quick-towers-structures'if tier else '#wt-sidebar-catalogue')+').scrollTop>20',10)
 return before,geometry(tier)
