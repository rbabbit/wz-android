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
def capture(name):Q.joinpath(name+'.png').write_bytes(adb('exec-out','screencap','-p'))
def tap(selector,host=False):
 where='window.parent.document' if host else 'document'
 paint="""(()=>{const e=DOC.querySelector(SELECTOR);if(!e)throw Error('No control');e.scrollIntoView({block:'nearest'});window.__researchQaPaint=false;requestAnimationFrame(()=>requestAnimationFrame(()=>window.__researchQaPaint=true));return true})()"""
 evaluate(paint.replace('DOC',where).replace('SELECTOR',json.dumps(selector)));wait('window.__researchQaPaint===true',10)
 code="""(()=>{const e=DOC.querySelector(SELECTOR);if(!e||e.disabled)throw Error('Unavailable control');const b=e.getBoundingClientRect(),f=e.ownerDocument===document?parent.document.getElementById('warzone-game-frame').getBoundingClientRect():{x:0,y:0};if(!b.width||!b.height||!e.contains(e.ownerDocument.elementFromPoint(b.x+b.width/2,b.y+b.height/2)))throw Error('Covered control');return {x:f.x+b.x+b.width/2,y:f.y+b.y+b.height/2,w:parent.innerWidth,h:parent.innerHeight};})()"""
 point=evaluate(code.replace('DOC',where).replace('SELECTOR',json.dumps(selector)))
 if not isinstance(point,dict)or'x'not in point:raise RuntimeError('No visible target '+str(point))
 png=adb('exec-out','screencap','-p');width,height=struct.unpack('>II',png[16:24]);h['tap'](point['x']*width/point['w'],point['y']*height/point['h'])
if __name__=='__main__':
 action=sys.argv[1]
 if action=='eval':print(json.dumps(evaluate(sys.argv[2])))
 elif action=='wait':print(json.dumps(wait(sys.argv[2])))
 elif action=='tap':tap(sys.argv[2],len(sys.argv)>3)
 elif action=='screen':capture(sys.argv[2])
