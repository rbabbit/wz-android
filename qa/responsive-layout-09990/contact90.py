from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import sys,math
out=Path(__file__).resolve().parent
prefix=sys.argv[1] if len(sys.argv)>1 else 'delivery-small-'
files=sorted(out.glob(prefix+'*.png'))
assert files
font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
cols=2;cellW,cellH=720,550
sheet=Image.new('RGB',(cols*cellW,math.ceil(len(files)/cols)*cellH),'#25251f');draw=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
 x=(i%cols)*cellW;y=(i//cols)*cellH
 draw.text((x+12,y+8),p.stem,font=font,fill='#eee3cc')
 im=Image.open(p).convert('RGB');im.thumbnail((cellW-24,cellH-48))
 sheet.paste(im,(x+(cellW-im.width)//2,y+40+(cellH-48-im.height)//2))
dest=out/(prefix.rstrip('-')+'-contact.jpg');sheet.save(dest,quality=90);print(dest)
