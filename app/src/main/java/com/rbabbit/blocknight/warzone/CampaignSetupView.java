package com.rbabbit.blocknight.warzone;
import android.content.Context;
import android.widget.*;
import android.view.*;
import android.graphics.Typeface;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.media.MediaPlayer;
/** The Project dossier; download/readiness policy remains in CampaignVideoStore. */
final class CampaignSetupView extends FrameLayout {
 interface Actions{void start();void saves();void download();void cancel();void back();}
 private MediaPlayer introPlayer;private AudioFocusRequest introFocus;private boolean introPlayed,introCancelled;
 private final TextView status;private final Button start,saves,download;private final ProgressBar progress;private boolean busy;
 private final LinearLayout downloadHeader;
 CampaignSetupView(Context c,Actions a){
  super(c);WarTableScene scene=new WarTableScene(c);setClickable(true);addView(scene,new LayoutParams(-1,-1));
  Button back=scene.button("BACK",false,()->{dismissIntro();a.back();});scene.chrome("CAMPAIGN",back);
  LinearLayout copy=scene.column(scene.label("THE PROJECT",16,true));
  scene.add(copy,scene.label("THE YEAR IS 2100.",14,true),-2);
  scene.add(copy,scene.label("In 2085, a catastrophic failure of the NASDA (North American Strategic Defense Agency) satellite defence system triggered a global nuclear war. Cities were destroyed, civilisation collapsed and the survivors were left to fight for what remained.",12,false),-2);
  scene.add(copy,scene.label("A small group of survivors discovered an abandoned underground military base and formed an organisation known as The Project.",12,false),-2);
  scene.add(copy,scene.label("Their objective is to recover lost technology, restore civilisation and rebuild the world.",12,false),-2);
  scene.add(copy,scene.label("You are a Commander of The Project.",12,false),-2);
  scene.add(copy,scene.label("YOUR MISSION",14,true),-2);
  scene.add(copy,scene.label("• Establish and expand military bases.\n• Secure oil resources to generate power.\n• Construct factories, research facilities and defensive structures.\n• Explore enemy territory and recover technological artefacts.\n• Research new weapons, armour and advanced equipment.\n• Design and manufacture your own combat vehicles.\n• Command your forces in real-time battles.\n• Defend your bases and complete strategic military operations.",12,false),-2);
  scene.add(copy,scene.label("Your recovered technology allows you to develop increasingly powerful tanks, cyborgs, artillery and aircraft as the campaign progresses.",12,false),-2);
  scene.add(copy,scene.label("THE CAMPAIGN",14,true),-2);
  scene.add(copy,scene.label("The Project has deployed three teams across North America.",12,false),-2);
  scene.add(copy,scene.label("ALPHA — Western Sector",14,true),-2);
  scene.add(copy,scene.label("Establish your first base in the desert wastelands of Arizona. Recover lost technology, confront hostile scavengers and build your military forces.",12,false),-2);
  scene.add(copy,scene.label("BETA — Eastern Sector",14,true),-2);
  scene.add(copy,scene.label("Enter the ruins of a once-thriving urban civilisation. Face technologically advanced enemies and fight to secure The Project's future.",12,false),-2);
  scene.add(copy,scene.label("GAMMA — Northern Sector",14,true),-2);
  scene.add(copy,scene.label("Venture into the Rocky Mountains, uncover the truth behind the Collapse and confront the greatest threat to humanity's survival.",12,false),-2);
  scene.add(copy,scene.label("YOU ARE IN COMMAND",14,true),-2);
  scene.add(copy,scene.label("Every decision matters. Manage your resources, protect experienced units, adapt your tactics and develop superior technology.",12,false),-2);
  scene.add(copy,scene.label("The future of civilisation depends on the success of The Project.",12,false),-2);
  scene.add(copy,scene.label("Good luck, Commander.",14,true),-2);
  status=scene.label("Please Download Video first to Play",12,false);status.setTag("wt-notice");status.setTextColor(0xffeee2bf);
  progress=new ProgressBar(c,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(1000);progress.setVisibility(GONE);
  progress.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffffa000));
  progress.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0xff514a36));
  progress.setIndeterminateTintList(android.content.res.ColorStateList.valueOf(0xffffa000));
  start=scene.button("NEW CAMPAIGN",true,()->{dismissIntro();a.start();});start.setEnabled(false);
  saves=scene.button("CONTINUE",false,()->{dismissIntro();a.saves();});
  download=scene.button("DOWNLOAD VIDEOS · 205 MB",false,()->{dismissIntro();if(busy)a.cancel();else a.download();});
  LinearLayout downloadControls=scene.column();
  downloadControls.addView(download,new LinearLayout.LayoutParams(-1,WarTable.dp(c,48)));
  LinearLayout.LayoutParams bar=new LinearLayout.LayoutParams(-1,WarTable.dp(c,6));bar.topMargin=WarTable.dp(c,4);downloadControls.addView(progress,bar);
  downloadHeader=new LinearLayout(c);downloadHeader.setGravity(Gravity.CENTER_VERTICAL);
  downloadHeader.addView(downloadControls,new LinearLayout.LayoutParams(WarTable.dp(c,216),-2));
  LinearLayout.LayoutParams message=new LinearLayout.LayoutParams(0,-2,1);message.leftMargin=WarTable.dp(c,16);downloadHeader.addView(status,message);
  scene.pageWithToolbar(scene.split(scene.art(R.drawable.war_table_campaign),scene.panel(scene.scroll(copy),null)),downloadHeader);
  scene.footerActions(saves,start);

 }
 @Override protected void onAttachedToWindow(){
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
 void update(boolean ready,boolean working,long bytes,String phase,String error){
  busy=working;start.setEnabled(ready&&!working);saves.setEnabled(ready&&!working);
  downloadHeader.setVisibility(ready?GONE:VISIBLE);status.setVisibility(ready?GONE:VISIBLE);
  download.setVisibility(ready?GONE:VISIBLE);download.setEnabled(!"checking".equals(phase));download.setText(working?"CANCEL DOWNLOAD":"DOWNLOAD VIDEOS · 205 MB");
  long received=Math.min(CampaignVideoStore.ARCHIVE_BYTES,Math.max(0,bytes));
  progress.setVisibility(!ready&&(working||"checking".equals(phase))?VISIBLE:GONE);progress.setIndeterminate("checking".equals(phase)||"verifying".equals(phase)||"installing".equals(phase));progress.setProgress((int)(received*1000/CampaignVideoStore.ARCHIVE_BYTES));
  String detail="checking".equals(phase)?"Checking campaign videos…":"verifying".equals(phase)?"Verifying download…":"installing".equals(phase)?"Installing campaign videos…":working?String.format(java.util.Locale.ROOT,"Downloading · %d%% (%.1f / %.1f MB)",received*100/CampaignVideoStore.ARCHIVE_BYTES,received/1048576.0,CampaignVideoStore.ARCHIVE_BYTES/1048576.0):"";
  if(error!=null&&!error.isEmpty())detail=error;
  status.setText("Please Download Video first to Play"+(detail.isEmpty()?"":"\n"+detail));
 }
}
