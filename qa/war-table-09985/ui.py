import subprocess,time,xml.etree.ElementTree as ET,re,json
from pathlib import Path
ADB=r'C:\Users\punke\AppData\Local\Android\Sdk\platform-tools\adb.exe'
OUT=Path(__file__).resolve().parent
def adb(*args,timeout=25):
 return subprocess.run([ADB,'-s','emulator-5562',*args],capture_output=True,timeout=timeout,check=True).stdout
def tree():
 adb('shell','uiautomator','dump','/sdcard/war-table-ui.xml')
 return ET.fromstring(adb('shell','cat','/sdcard/war-table-ui.xml'))
def labels(root=None):
 return [(n.get('text'),n.get('content-desc'),n.get('bounds')) for n in (root if root is not None else tree()).iter('node') if n.get('text') or n.get('content-desc')]
def tap(label,contains=False):
 root=tree()
 for n in reversed(list(root.iter('node'))):
  fields=[n.get('text',''),n.get('content-desc','')]
  if any((label.lower() in s.lower()) if contains else (label.lower()==s.replace('›','').strip().lower()) for s in fields):
   if n.get('enabled')=='false': raise RuntimeError('Disabled: '+label)
   x1,y1,x2,y2=map(int,re.findall(r'\d+',n.get('bounds')))
   adb('shell','input','tap',str((x1+x2)//2),str((y1+y2)//2));return
 raise RuntimeError('Missing '+label+' '+str(labels(root)))
def back():adb('shell','input','keyevent','4')
def shot(name):
 root=tree();(OUT/(name+'.xml')).write_bytes(ET.tostring(root));(OUT/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'));print(name,flush=True)
def wait(label,seconds=12):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  try:
   if any(label.lower() in (a+' '+b).lower() for a,b,c in labels()):return
  except (subprocess.SubprocessError,ET.ParseError):pass
 raise RuntimeError('Timed out: '+label)
if __name__=='__main__':shot('current')
