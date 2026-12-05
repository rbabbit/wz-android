package com.rbabbit.blocknight.warzone;

import android.app.Activity;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.widget.*;
import java.io.IOException;
import java.util.Locale;
import java.util.concurrent.Executors;
import java.util.concurrent.ExecutorService;

/** Startup-only data setup. The authored Home is created unchanged after verification. */
final class DirectDataBootstrap implements AutoCloseable {
  private final Activity activity;
  private final FrameLayout root;
  private final Runnable complete;
  private final Handler main=new Handler(Looper.getMainLooper());
  private final ExecutorService worker=Executors.newSingleThreadExecutor(r->new Thread(r,"warzone-data-setup"));
  private DirectGameData store;
  private ScrollView screen;
  private TextView status,detail;
  private ProgressBar progress;
  private Button download,pause;
  private volatile boolean closed;
  private boolean running,blocking=true,completed;
  DirectDataBootstrap(Activity activity,FrameLayout root,Runnable complete){this.activity=activity;this.root=root;this.complete=complete;}
  boolean blocking(){return blocking;}
  void start(){
    try {store=DirectGameData.get(activity);if(store.ready()){finish();return;}}
    catch(IOException failure){show();error(failure);return;}
    show();running=true;download.setEnabled(false);status.setText(GameLanguage.text("Checking game data…"));
    worker.execute(()->{try{store.verifyLocal(this::progress);post(()->{running=false;if(store.ready())finish();else waiting();});}
      catch(IOException failure){post(()->{running=false;error(failure);});}});
  }
  private void show(){
    screen=new ScrollView(activity);screen.setFillViewport(true);screen.setBackground(WarTable.desk(activity));
    LinearLayout content=new LinearLayout(activity);content.setOrientation(LinearLayout.VERTICAL);content.setGravity(Gravity.CENTER);
    content.setPadding(dp(24),dp(18),dp(24),dp(18));screen.addView(content,new ScrollView.LayoutParams(-1,-1));
    LinearLayout card=new LinearLayout(activity);card.setOrientation(LinearLayout.VERTICAL);card.setPadding(dp(26),dp(22),dp(26),dp(22));card.setBackground(WarTable.paper(activity));
    LinearLayout.LayoutParams cardSize=new LinearLayout.LayoutParams(Math.min(dp(680),activity.getResources().getDisplayMetrics().widthPixels-dp(48)),-2);content.addView(card,cardSize);
    TextView brand=text("STRATEGY BY DESIGN · WARZONE 2100",20);card.addView(brand);
    TextView title=text("Game data",28);LinearLayout.LayoutParams titleSize=new LinearLayout.LayoutParams(-1,-2);titleSize.topMargin=dp(12);card.addView(title,titleSize);
    detail=text("",17);detail.setTypeface(WarTable.body(activity));card.addView(detail);
    status=text("Preparing setup…",17);status.setTypeface(WarTable.body(activity));LinearLayout.LayoutParams statusSize=new LinearLayout.LayoutParams(-1,-2);statusSize.topMargin=dp(12);card.addView(status,statusSize);
    progress=new ProgressBar(activity,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(1000);card.addView(progress,new LinearLayout.LayoutParams(-1,dp(18)));
    LinearLayout buttons=new LinearLayout(activity);buttons.setGravity(Gravity.END);LinearLayout.LayoutParams buttonsSize=new LinearLayout.LayoutParams(-1,-2);buttonsSize.topMargin=dp(12);card.addView(buttons,buttonsSize);
    pause=button("Pause",false);pause.setVisibility(View.GONE);pause.setOnClickListener(v->pause());buttons.addView(pause);
    download=button("Download data",true);download.setOnClickListener(v->download());LinearLayout.LayoutParams primarySize=new LinearLayout.LayoutParams(-2,dp(48));primarySize.leftMargin=dp(12);buttons.addView(download,primarySize);
    root.addView(screen,new FrameLayout.LayoutParams(-1,-1));
    if(store!=null)detail.setText(GameLanguage.text(String.format(Locale.ROOT,"Download %s once to finish setup. Offline modes then work without an internet connection. Downloads can use Wi-Fi or mobile data.",size(store.totalBytes))));
  }
  private TextView text(String value,int sp){TextView view=new TextView(activity);view.setText(GameLanguage.text(value));view.setTextColor(TowersTheme.TEXT);view.setTextSize(sp);view.setTypeface(WarTable.face(activity));return view;}
  private Button button(String title,boolean primary){Button b=new Button(activity);b.setText(title);b.setAllCaps(false);b.setTextSize(19);b.setTypeface(WarTable.face(activity));b.setTextColor(TowersTheme.TEXT);b.setBackground(WarTable.plate(activity,primary));b.setPadding(dp(18),0,dp(18),0);b.setMinHeight(dp(48));return b;}
  private static String size(long bytes){return String.format(Locale.ROOT,"%.0f MiB",bytes/1048576d);}
  private int dp(int value){return Math.round(value*activity.getResources().getDisplayMetrics().density);}
  private void post(Runnable action){main.post(()->{if(!closed && !activity.isFinishing() && !activity.isDestroyed())action.run();});}
  private void progress(long current,long total,String phase){post(()->{progress.setProgress((int)(current*1000/Math.max(1,total)));status.setText(GameLanguage.text(phase+" · "+size(current)+" / "+size(total)));});}
  private void waiting(){
    long current=store.availableBytes();progress.setProgress((int)(current*1000/store.totalBytes));
    status.setText(GameLanguage.text(current>0?"Saved progress: "+size(current)+" / "+size(store.totalBytes):"Ready to download · "+size(store.totalBytes)));
    download.setText(GameLanguage.text(current>0?"Resume download":"Download data"));download.setEnabled(true);pause.setVisibility(View.GONE);
  }
  private void download(){
    if(running || store==null || closed)return;running=true;store.resume();download.setEnabled(false);pause.setEnabled(true);pause.setVisibility(View.VISIBLE);
    status.setText(GameLanguage.text("Connecting…"));
    worker.execute(()->{try{store.download(this::progress);post(()->{running=false;finish();});}
      catch(IOException failure){post(()->{running=false;error(failure);});}});
  }
  private void error(IOException failure){
    status.setText(GameLanguage.text(failure.getMessage()==null?"Download interrupted. Your progress is saved.":failure.getMessage()+". Your progress is saved."));
    download.setText(GameLanguage.text(store!=null && store.availableBytes()>0?"Resume download":"Try again"));download.setEnabled(store!=null);pause.setVisibility(View.GONE);
  }
  void pause(){if(running && store!=null){store.pause();pause.setEnabled(false);status.setText(GameLanguage.text("Pausing… Progress will be kept."));}}
  void back(){if(running)pause();else activity.finish();}
  private void finish(){
    if(closed || completed)return;completed=true;blocking=false;if(screen!=null)root.removeView(screen);
    worker.execute(store::pruneObsolete);
    worker.shutdown();
    complete.run();
  }
  @Override public void close(){closed=true;if(store!=null && blocking)store.pause();worker.shutdownNow();main.removeCallbacksAndMessages(null);}
}
