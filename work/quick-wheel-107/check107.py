from pathlib import Path
import subprocess,time,xml.etree.ElementTree as ET,re,json
ADB='C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe'
O=Path(__file__).resolve().parent
DEADLINE=1795782576  # 2026-11-27 12:29:36 UTC, conservative turn-wide cap

def adb(*args,timeout=25):
 if time.time()>DEADLINE:raise RuntimeError('20-minute cap reached; ask before further testing')
 return subprocess.run([ADB,'-s','emulator-5562',*args],capture_output=True,timeout=timeout,check=True).stdout

def tree():
 adb('shell','uiautomator','dump','/sdcard/quick-wheel-107.xml')
 return ET.fromstring(adb('exec-out','cat','/sdcard/quick-wheel-107.xml'))

def labels(root=None):
 return [(n.get('text',''),n.get('content-desc',''),n.get('bounds'),n.get('enabled')) for n in (root if root is not None else tree()).iter('node') if n.get('text') or n.get('content-desc')]

def tap(label,contains=False):
 root=tree()
 for n in reversed(list(root.iter('node'))):
  fields=[n.get('text',''),n.get('content-desc','')]
  if any((label.lower() in s.lower()) if contains else label.lower()==s.strip().lower() for s in fields):
   if n.get('enabled')=='false':raise RuntimeError('Disabled: '+label)
   x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')))
   adb('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2));return
 raise RuntimeError('Missing '+label+' '+str(labels(root)))

def shot(name):
 root=tree();(O/(name+'.xml')).write_bytes(ET.tostring(root));(O/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'));print(name,flush=True)
 return labels(root)

def wait(label,seconds=25):
 end=min(time.time()+seconds,DEADLINE)
 while time.time()<end:
  try:
   found=labels()
   if any(label.lower() in (a+' '+b).lower() for a,b,c,d in found):return found
  except (subprocess.SubprocessError,ET.ParseError):pass
 raise RuntimeError('Timed out: '+label)
