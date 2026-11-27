from pathlib import Path
import shutil
r=Path.cwd();q=r/'work/campaign-wheel-111/probe-audio';(q/'src').mkdir(parents=True,exist_ok=True)
base=r/'qa/command-wheel-09997/probe';shutil.copyfile(base/'AndroidManifest.xml',q/'AndroidManifest.xml');shutil.copyfile(base/'build-probe.py',q/'build-probe.py')
s=(base/'src/WheelProbe.java').read_text();needle='if(a==null)throw new Exception("No resumed activity");';assert needle in s
code='''if(i.getBooleanExtra("intro",false)){
    Field setupField=a.getClass().getDeclaredField("campaignSetup");setupField.setAccessible(true);Object setup=setupField.get(a);
    JSONObject state=new JSONObject().put("present",setup!=null);
    if(setup!=null){for(String n:new String[]{"introPlayed","introCancelled"}){Field f=setup.getClass().getDeclaredField(n);f.setAccessible(true);state.put(n,f.get(setup));}
     Field f=setup.getClass().getDeclaredField("introPlayer");f.setAccessible(true);android.media.MediaPlayer player=(android.media.MediaPlayer)f.get(setup);
     state.put("playerPresent",player!=null);if(player!=null)state.put("playing",player.isPlaying()).put("positionMs",player.getCurrentPosition()).put("durationMs",player.getDuration());}
    write(id,state.toString());return;
   }'''
s=s.replace(needle,needle+code);(q/'src/WheelProbe.java').write_text(s)
print('Prepared read-only external native narration observer.')
