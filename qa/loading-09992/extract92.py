from pathlib import Path
import imageio_ffmpeg,json
from PIL import Image,ImageChops,ImageStat
Q=Path('qa/loading-09992');ref=Image.open(Q/'approved-loading-mock.png').convert('RGB')
for video in Q.glob('*.mp4'):
 reader=imageio_ffmpeg.read_frames(str(video),pix_fmt='rgb24');meta=next(reader);w,h=meta['size'];best=None;bestscore=1e9
 for i,data in enumerate(reader):
  if i%3:continue
  im=Image.frombytes('RGB',(w,h),data);s=min(w/1870,h/841);x=(w-1870*s)/2;y=(h-841*s)/2
  # Logo and hero patches identify the real transient loading screen, ignoring live status.
  a=im.crop((int(x+60*s),int(y+50*s),int(x+560*s),int(y+270*s))).resize((200,88))
  b=ref.crop((60,50,560,270)).resize((200,88));score=sum(ImageStat.Stat(ImageChops.difference(a,b)).mean)
  if score<bestscore:bestscore=score;best=im;idx=i
 if best:
  best.save(Q/(video.stem+'-loading.png'));best.thumbnail((1400,1000));best.save(Q/(video.stem+'-loading.jpg'));print(video.stem,idx,bestscore,flush=True)
