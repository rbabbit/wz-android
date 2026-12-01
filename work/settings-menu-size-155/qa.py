from pathlib import Path
import runpy,json,time,sys,struct
R=Path(__file__).resolve().parents[2];Q=Path(__file__).resolve().parent
h=runpy.run_path(str(R/'work/startup-143/qa.py'));ev=h['ev'];adb=h['adb']
def evaluate(code):return ev('window.eval('+json.dumps('JSON.stringify('+code+')')+')')
def wait(code,seconds=45):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:value=evaluate(code)
  except RuntimeError:
   time.sleep(.5);continue
  if value:return value
  time.sleep(.4)
 raise RuntimeError('State unavailable: '+code)
def capture(name):
 frames=evaluate('window.__kalaWarzoneTouch?.report()?.nativeRenderFrames||0')
 if isinstance(frames,(int,float))and frames>0:wait('(window.__kalaWarzoneTouch?.report()?.nativeRenderFrames||0)>='+str(frames+2),15)
 Q.joinpath(name+'.png').write_bytes(adb('exec-out','screencap','-p'))
def canvas_tap(x,y):
 point=evaluate('({f:parent.document.getElementById("warzone-game-frame")?.getBoundingClientRect().toJSON()||{x:0,y:0},w:parent.innerWidth,h:parent.innerHeight,dpr:parent.devicePixelRatio,mp:!!parent.PcMultiplayerSession})')
 if point.get('mp'):
  view=h['route']('mp-state');h['tap'](view['x']+(x+point['f']['x'])*point['dpr']*view['scale'],view['y']+(y+point['f']['y'])*point['dpr']*view['scale']);return
 png=adb('exec-out','screencap','-p');w,hgt=struct.unpack('>II',png[16:24]);h['tap']((x+point['f']['x'])*w/point['w'],(y+point['f']['y'])*hgt/point['h'])
def tap(selector,host=False):
 if '#cw-sectors' in selector:wait('!parent.WarzoneCommandWheel.report().busy')
 where='window.parent.document' if host else 'document'
 paint="""(()=>{const e=DOC.querySelector(SELECTOR);if(!e)throw Error('No control');e.scrollIntoView({block:'nearest'});window.__researchQaPaint=false;requestAnimationFrame(()=>requestAnimationFrame(()=>window.__researchQaPaint=true));return true})()"""
 painted=evaluate(paint.replace('DOC',where).replace('SELECTOR',json.dumps(selector)))
 if painted is not True:raise RuntimeError('Visible DOM control unavailable: '+selector)
 wait('window.__researchQaPaint===true',10)
 code="""(()=>{const e=DOC.querySelector(SELECTOR);if(!e||e.disabled)throw Error('Unavailable control');const target=e.matches('#cw-sectors button')?e.querySelector('.cw-sector-label')||e:e;const b=target.getBoundingClientRect(),f=e.ownerDocument===document?parent.document.getElementById('warzone-game-frame').getBoundingClientRect():{x:0,y:0};if(!b.width||!b.height||!e.contains(e.ownerDocument.elementFromPoint(b.x+b.width/2,b.y+b.height/2)))throw Error('Covered control');return {x:f.x+b.x+b.width/2,y:f.y+b.y+b.height/2,w:parent.innerWidth,h:parent.innerHeight,dpr:parent.devicePixelRatio,mp:!!parent.PcMultiplayerSession};})()"""
 point=evaluate(code.replace('DOC',where).replace('SELECTOR',json.dumps(selector)))
 if not isinstance(point,dict)or'x'not in point:raise RuntimeError('No visible target '+str(point))
 if point.get('mp'):
  view=h['route']('mp-state');h['tap'](view['x']+point['x']*point['dpr']*view['scale'],view['y']+point['y']*point['dpr']*view['scale'])
 else:
  png=adb('exec-out','screencap','-p');width,height=struct.unpack('>II',png[16:24]);h['tap'](point['x']*width/point['w'],point['y']*height/point['h'])
if __name__=='__main__':
 action=sys.argv[1]
 if action=='eval':print(json.dumps(evaluate(sys.argv[2])))
 elif action=='wait':print(json.dumps(wait(sys.argv[2])))
 elif action=='tap':tap(sys.argv[2],len(sys.argv)>3)
 elif action=='screen':capture(sys.argv[2])
