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
   try{Activity a=active;if(a==null)throw new Exception("No resumed activity");
   if(i.hasExtra("quick")){
    String action=i.getStringExtra("quick"),arg=i.getStringExtra("value");
    Object progress=fieldValue(a,"quickGameProgress"),setup=fieldValue(a,"quickGameSetup");
    android.content.SharedPreferences prefs=a.getSharedPreferences("quick_towers_progress",0);
    JSONObject result=new JSONObject();
    if(action.equals("seed")||action.equals("complete")){int n=Integer.parseInt(arg);if(n<0||n>100)throw new Exception("Invalid fixture boundary");Method m=progress.getClass().getDeclaredMethod(action.equals("seed")?"setCompletedLevel":"complete",int.class);m.setAccessible(true);result.put("changed",m.invoke(progress,n));}
    if(action.equals("restore")){if("unset".equals(arg))prefs.edit().remove("completed_level").commit();else prefs.edit().putInt("completed_level",Integer.parseInt(arg)).commit();}
    if(setup!=null){
     if(action.equals("browse")){Object maps=fieldValue(setup,"maps");Method browse=maps.getClass().getDeclaredMethod("browseBy",int.class);browse.setAccessible(true);browse.invoke(maps,Integer.parseInt(arg));}
     if(!action.equals("state")){Method refresh=setup.getClass().getDeclaredMethod("refresh");refresh.setAccessible(true);refresh.invoke(setup);}
     android.widget.TextView[] cells=(android.widget.TextView[])fieldValue(setup,"levels");JSONArray levels=new JSONArray();
     for(android.widget.TextView cell:cells){CharSequence text=cell.getText();int locks=text instanceof android.text.Spanned?((android.text.Spanned)text).getSpans(0,text.length(),android.text.style.ImageSpan.class).length:0;android.graphics.Rect b=new android.graphics.Rect();boolean visible=cell.getGlobalVisibleRect(b)&&cell.isShown();levels.put(new JSONObject().put("text",text.toString()).put("description",cell.getContentDescription()).put("enabled",cell.isEnabled()).put("selected",cell.isSelected()).put("locks",locks).put("visible",visible).put("bounds",new JSONArray(new int[]{b.left,b.top,b.right,b.bottom})));}
     result.put("levels",levels).put("map",fieldValue(setup,"selectedMap"));
     for(String name:new String[]{"previous","next","start","overall","mapProgress","position"}){android.widget.TextView v=(android.widget.TextView)fieldValue(setup,name);android.graphics.Rect b=new android.graphics.Rect();v.getGlobalVisibleRect(b);result.put(name,new JSONObject().put("text",v.getText()).put("enabled",v.isEnabled()).put("bounds",new JSONArray(new int[]{b.left,b.top,b.right,b.bottom})));}
    }
    result.put("setup",setup!=null).put("stored",prefs.contains("completed_level")).put("completed",prefs.getInt("completed_level",0));write(id,result.toString());return;
   }
if(i.getBooleanExtra("intro",false)){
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
 static Object fieldValue(Object target,String name)throws Exception{Field f=target.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(target);}
 void write(String id,String value){try{File f=new File(directory,"cw-qa-"+id+".json");try(FileOutputStream stream=new FileOutputStream(f)){stream.write(value.getBytes("UTF-8"));}Bundle b=new Bundle();b.putString("id",id);b.putString("file",f.getAbsolutePath());sendStatus(2,b);}catch(Exception e){Bundle b=new Bundle();b.putString("failure",e.toString());sendStatus(0,b);}}
}
