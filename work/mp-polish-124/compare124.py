from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
Q=Path('work/mp-polish-124')
pairs=[('room','C:/Users/punke/.codex/generated_images/01a21d86-7162-7782-8681-a4a77052ed8b/exec-dbe79326-a108-48d2-822b-3e34ed384c6c.png',Q/'final-room.png'),('game','C:/Users/punke/.codex/generated_images/01a21d86-7162-7782-8681-a4a77052ed8b/exec-18638be4-2e97-4412-8b3c-c0a54c8ec504.png',Q/'final-mp-main-wheel.png')]
for name,ref,actual in pairs:
 if not Path(actual).exists():continue
 a=Image.open(ref).convert('RGB');b=Image.open(actual).convert('RGB');b=b.crop((0,60,b.width,b.height))
 board=Image.new('RGB',(2000,500),'#222222');draw=ImageDraw.Draw(board)
 for x,img,label in [(0,a,'Approved mock'),(1000,b,'Exact APK emulator capture')]:
  img=ImageOps.contain(img,(996,466));board.paste(img,(x+(1000-img.width)//2,30+(466-img.height)//2));draw.text((x+12,10),label,fill='white')
 board.save(Q/(name+'-comparison.png'))
print('QA comparison inputs prepared')
