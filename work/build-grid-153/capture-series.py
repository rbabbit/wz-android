import qa,time,io,json
from PIL import Image
qa.adb('shell','wm','size','2398x1080');qa.wait('parent.innerWidth===1199')
qa.adb('shell','wm','size','2400x1080');qa.wait('parent.innerWidth===1200')
for n in range(6):
 if n==3:
  from checks import geometry
  geometry(True)
 raw=qa.adb('exec-out','screencap','-p');(qa.Q/('series-'+str(n)+'.png')).write_bytes(raw)
 im=Image.open(io.BytesIO(raw)).convert('RGB');w,h=im.size
 print(n,len(set(im.crop((int(w*.43),int(h*.16),int(w*.90),int(h*.60))).getdata())),flush=True)
