package com.rbabbit.commandwheelprobe09997;
import android.app.*;import android.content.*;import android.os.*;import android.webkit.*;import android.util.Base64;import java.io.*;import java.lang.reflect.*;import java.util.concurrent.atomic.*;import org.json.*;
/** External QA only. Not compiled into delivery. No save/progression seeding. */
public final class WheelProbe extends Instrumentation {
 volatile Activity active;volatile boolean stop;Context context;File directory;BroadcastReceiver receiver;
 @Override public void onCreate(Bundle args){super.onCreate(args);start();}
 @Override public void onStart(){Bundle out=new Bundle();try{
  context=getTargetContext();directory=context.getExternalFilesDir(null);
  Application app=(Application)context.getApplicationContext();
  app.registerActivityLifecycleCallbacks(new Application.ActivityLifecycleCallbacks(){public void onActivityCreated(Activity a,Bundle b){}public void onActivityStarted(Activity a){}public void onActivityResumed(Activity a){active=a;}public void onActivityPaused(Activity a){}public void onActivityStopped(Activity a){}public void onActivitySaveInstanceState(Activity a,Bundle b){}public void onActivityDestroyed(Activity a){if(active==a)active=null;}});
  Intent intent=new Intent().setClassName(context,"com.rbabbit.blocknight.warzone.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);active=startActivitySync(intent);waitForIdleSync();
  receiver=new BroadcastReceiver(){@Override public void onReceive(Context c,Intent i){String id=i.getStringExtra("id");if(id==null||!id.matches("[a-zA-Z0-9_-]+"))return;
   if(i.getBooleanExtra("stop",false)){stop=true;return;}
   try{Activity a=active;if(a==null)throw new Exception("No resumed activity");if(i.getBooleanExtra("intro",false)){
    Field setupField=a.getClass().getDeclaredField("campaignSetup");setupField.setAccessible(true);Object setup=setupField.get(a);
    JSONObject state=new JSONObject().put("present",setup!=null);
    if(setup!=null){for(String n:new String[]{"introPlayed","introCancelled"}){Field f=setup.getClass().getDeclaredField(n);f.setAccessible(true);state.put(n,f.get(setup));}
     Field f=setup.getClass().getDeclaredField("introPlayer");f.setAccessible(true);android.media.MediaPlayer player=(android.media.MediaPlayer)f.get(setup);
     state.put("playerPresent",player!=null);if(player!=null)state.put("playing",player.isPlaying()).put("positionMs",player.getCurrentPosition()).put("durationMs",player.getDuration());}
    write(id,state.toString());return;
   }Field field=a.getClass().getDeclaredField("webView");field.setAccessible(true);WebView web=(WebView)field.get(a);if(web==null)throw new Exception("No WebView");String js=new String(Base64.decode(i.getStringExtra("code"),Base64.DEFAULT),"UTF-8");web.evaluateJavascript(js,value->write(id,value));}catch(Throwable e){write(id,"{\"probeError\":"+JSONObject.quote(e.toString())+"}");}
  }};
  runOnMainSync(()->{if(Build.VERSION.SDK_INT>=33)context.registerReceiver(receiver,new IntentFilter("com.rbabbit.commandwheelprobe09997.EVAL"),Context.RECEIVER_EXPORTED);else context.registerReceiver(receiver,new IntentFilter("com.rbabbit.commandwheelprobe09997.EVAL"));});
  out.putString("ready",directory.getAbsolutePath());sendStatus(1,out);long end=SystemClock.elapsedRealtime()+3_300_000;
  while(!stop&&SystemClock.elapsedRealtime()<end)SystemClock.sleep(50);
  runOnMainSync(()->context.unregisterReceiver(receiver));out.putString("completed","external wheel observer stopped");finish(Activity.RESULT_OK,out);
 }catch(Throwable e){out.putString("failure",e.toString());finish(Activity.RESULT_CANCELED,out);}}
 void write(String id,String value){try{File f=new File(directory,"cw-qa-"+id+".json");try(FileOutputStream stream=new FileOutputStream(f)){stream.write(value.getBytes("UTF-8"));}Bundle b=new Bundle();b.putString("id",id);b.putString("file",f.getAbsolutePath());sendStatus(2,b);}catch(Exception e){Bundle b=new Bundle();b.putString("failure",e.toString());sendStatus(0,b);}}
}
