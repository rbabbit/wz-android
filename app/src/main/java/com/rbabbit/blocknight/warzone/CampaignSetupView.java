package com.rbabbit.blocknight.warzone;
import android.content.Context;
import android.widget.*;
import android.view.*;
import android.graphics.Typeface;
/** The Project dossier; download/readiness policy remains in CampaignVideoStore. */
final class CampaignSetupView extends FrameLayout {
 interface Actions{void start();void saves();void download();void cancel();void back();}
 private final TextView status;private final Button start,saves,download;private final ProgressBar progress;private boolean busy;
 CampaignSetupView(Context c,Actions a){
  super(c);WarTableScene scene=new WarTableScene(c);setClickable(true);addView(scene,new LayoutParams(-1,-1));
  Button back=scene.button("BACK",false,a::back);scene.chrome("CAMPAIGN",back);
  LinearLayout copy=scene.column(scene.label("THE PROJECT",24,true),scene.label("Recover pre-war technology and rebuild.\n\nFollow the story through Beta and Gamma.",15,false));
  status=scene.label("Checking campaign videos…",13,false);scene.add(copy,status,-2);
  progress=new ProgressBar(c,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(1000);progress.setVisibility(GONE);scene.add(copy,progress,6);
  start=scene.button("NEW CAMPAIGN",true,a::start);start.setEnabled(false);
  saves=scene.button("CONTINUE",false,a::saves);
  download=scene.button("DOWNLOAD VIDEOS · 205 MB",false,()->{if(busy)a.cancel();else a.download();});
  scene.page(scene.split(scene.art(R.drawable.war_table_campaign),scene.panel(scene.scroll(copy),scene.footer(start,saves,download))));

 }
 void update(boolean ready,boolean working,long bytes,String phase,String error){
  busy=working;start.setEnabled(ready&&!working);saves.setEnabled(ready&&!working);
  download.setVisibility(ready?GONE:VISIBLE);download.setEnabled(!"checking".equals(phase));download.setText(working?"CANCEL DOWNLOAD":"DOWNLOAD VIDEOS · 205 MB");
  progress.setVisibility(working?VISIBLE:GONE);progress.setIndeterminate("checking".equals(phase)||"verifying".equals(phase)||"installing".equals(phase));progress.setProgress((int)Math.min(1000,Math.max(0,bytes*1000/215283360L)));
  String message=ready?"Videos ready · Play offline":"checking".equals(phase)?"Checking campaign videos…":"verifying".equals(phase)?"Verifying download…":"installing".equals(phase)?"Installing campaign videos…":working?"Downloading videos · "+(bytes*100/215283360L)+"%":"Download campaign videos to play. Allow 500 MB free.";
  status.setText(error==null||error.isEmpty()?message:error);
 }
}
