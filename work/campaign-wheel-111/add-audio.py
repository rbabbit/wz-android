from pathlib import Path
import shutil,json,hashlib
r=Path.cwd();q=r/'work/campaign-wheel-111';p=r/'app/src/main/java/com/rbabbit/blocknight/warzone/CampaignSetupView.java'
s=p.read_text();s=s.replace('import android.graphics.Typeface;','import android.graphics.Typeface;\nimport android.media.AudioAttributes;\nimport android.media.AudioFocusRequest;\nimport android.media.AudioManager;\nimport android.media.MediaPlayer;')
s=s.replace(' private final TextView status;', ' private MediaPlayer introPlayer;private AudioFocusRequest introFocus;private boolean introPlayed,introCancelled;\n private final TextView status;')
s=s.replace('scene.button("BACK",false,a::back)','scene.button("BACK",false,()->{dismissIntro();a.back();})')
s=s.replace('scene.button("NEW CAMPAIGN",true,a::start)','scene.button("NEW CAMPAIGN",true,()->{dismissIntro();a.start();})')
s=s.replace('scene.button("CONTINUE",false,a::saves)','scene.button("CONTINUE",false,()->{dismissIntro();a.saves();})')
s=s.replace('false,()->{if(busy)a.cancel();else a.download();}', 'false,()->{dismissIntro();if(busy)a.cancel();else a.download();}')
needle=' void update(boolean ready,boolean working,long bytes,String phase,String error){';assert needle in s
methods=''' @Override protected void onAttachedToWindow(){
  super.onAttachedToWindow();introPlayed=false;introCancelled=false;post(this::startIntro);
 }
 @Override protected void onDetachedFromWindow(){dismissIntro();super.onDetachedFromWindow();}
 @Override protected void onWindowVisibilityChanged(int visibility){
  super.onWindowVisibilityChanged(visibility);if(visibility!=VISIBLE&&introPlayer!=null)dismissIntro();
 }
 @Override public void onWindowFocusChanged(boolean focused){
  super.onWindowFocusChanged(focused);if(focused)startIntro();else if(introPlayer!=null)dismissIntro();
 }
 @Override public boolean dispatchTouchEvent(MotionEvent event){
  if(event.getActionMasked()==MotionEvent.ACTION_DOWN)dismissIntro();return super.dispatchTouchEvent(event);
 }
 @Override public boolean dispatchKeyEvent(KeyEvent event){
  if(event.getAction()==KeyEvent.ACTION_DOWN)dismissIntro();return super.dispatchKeyEvent(event);
 }
 private void startIntro(){
  if(introPlayed||introCancelled||!isAttachedToWindow()||getWindowVisibility()!=VISIBLE||!hasWindowFocus())return;
  introPlayed=true;
  try{
   AudioManager audio=(AudioManager)getContext().getSystemService(Context.AUDIO_SERVICE);
   AudioAttributes attributes=new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();
   introFocus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK).setAudioAttributes(attributes)
    .setOnAudioFocusChangeListener(change->{if(change<0)dismissIntro();}).build();
   if(audio==null||audio.requestAudioFocus(introFocus)!=AudioManager.AUDIOFOCUS_REQUEST_GRANTED){releaseIntro();return;}
   introPlayer=MediaPlayer.create(getContext(),R.raw.project_introduction,attributes,0);
   if(introPlayer==null){releaseIntro();return;}
   introPlayer.setLooping(false);
   introPlayer.setOnCompletionListener(player->{if(player==introPlayer)releaseIntro();});
   introPlayer.setOnErrorListener((player,what,extra)->{if(player==introPlayer)dismissIntro();return true;});
   introPlayer.start();
  }catch(RuntimeException error){releaseIntro();}
 }
 private void dismissIntro(){introCancelled=true;releaseIntro();}
 private void releaseIntro(){
  MediaPlayer player=introPlayer;introPlayer=null;
  if(player!=null){try{player.stop();}catch(RuntimeException ignored){}player.release();}
  AudioFocusRequest focus=introFocus;introFocus=null;
  AudioManager audio=(AudioManager)getContext().getSystemService(Context.AUDIO_SERVICE);
  if(audio!=null&&focus!=null)audio.abandonAudioFocusRequest(focus);
 }
'''
s=s.replace(needle,methods+needle);p.write_text(s)
raw=r/'app/src/main/res/raw';raw.mkdir(exist_ok=True);target=raw/'project_introduction.ogg';assert not target.exists();shutil.copyfile('C:/Users/punke/Downloads/The_Project_Introduction.ogg',target)
f=json.loads((q/'changed-files.json').read_text());f.append(target.relative_to(r).as_posix());(q/'changed-files.json').write_text(json.dumps(f,indent=2))
(q/'intro-audio.json').write_text(json.dumps({'original':'C:/Users/punke/Downloads/The_Project_Introduction.ogg','resource':target.relative_to(r).as_posix(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'bytes':target.stat().st_size},indent=2))
with (q/'SCOPE.md').open('a') as o:o.write('\nUser added The_Project_Introduction.ogg: auto-play once on each opening of native Campaign setup; immediately stop/release on first touch/click (including scroll, empty surface and footer), key interaction, focus loss or detach. Reopening starts fresh. Bundle exact supplied audio; no looping/background narration. Verify native MediaPlayer state externally, not with product debug UI. Same original one-hour cap.\n')
(q/'build-copy.log').write_bytes((q/'build.log').read_bytes())
print('Bundled original narration and Campaign page lifecycle handlers.')
