package com.rbabbit.commandwheelprobe09997;
import android.app.*;import android.content.*;import android.os.*;import android.webkit.*;import android.util.Base64;import java.io.*;import java.lang.reflect.*;import java.util.concurrent.atomic.*;import org.json.*;
/** External QA only. Not compiled into delivery. No save/progression seeding. */
public final class WheelProbe extends Instrumentation {
 java.net.ServerSocket ipv6Relay;volatile int ipv6Accepted;
 android.view.View feedbackFixture;android.widget.Button feedbackButton;int fixtureClicks,paintBeforeDispatch;boolean fixturePainted;android.view.ViewTreeObserver.OnDrawListener drawObserver;volatile Activity active;volatile boolean stop;Context context;File directory;BroadcastReceiver receiver;
 @Override public void onCreate(Bundle args){super.onCreate(args);start();}
 @Override public void onStart(){Bundle out=new Bundle();try{
  context=getTargetContext();directory=context.getExternalFilesDir(null);
  ipv6Relay=new java.net.ServerSocket();ipv6Relay.setReuseAddress(true);ipv6Relay.bind(new java.net.InetSocketAddress(java.net.InetAddress.getByName("::1"),22127));
  Thread relayThread=new Thread(()->{while(!stop){try{java.net.Socket client=ipv6Relay.accept();ipv6Accepted++;Thread relayConnection=new Thread(()->{try{java.net.Socket host=new java.net.Socket();host.connect(new java.net.InetSocketAddress("10.0.2.2",22122),5000);Thread reverse=new Thread(()->pipe(host,client));reverse.setDaemon(true);reverse.start();pipe(client,host);}catch(Exception e){try{client.close();}catch(Exception ignored){}}});relayConnection.setDaemon(true);relayConnection.start();}catch(Exception e){if(!stop)throw new RuntimeException(e);}}});relayThread.setDaemon(true);relayThread.start();

  Application app=(Application)context.getApplicationContext();
  app.registerActivityLifecycleCallbacks(new Application.ActivityLifecycleCallbacks(){public void onActivityCreated(Activity a,Bundle b){}public void onActivityStarted(Activity a){}public void onActivityResumed(Activity a){active=a;}public void onActivityPaused(Activity a){}public void onActivityStopped(Activity a){}public void onActivitySaveInstanceState(Activity a,Bundle b){}public void onActivityDestroyed(Activity a){if(active==a)active=null;}});
  Intent intent=new Intent().setClassName(context,"com.rbabbit.blocknight.warzone.MainActivity").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);active=startActivitySync(intent);waitForIdleSync();
  receiver=new BroadcastReceiver(){@Override public void onReceive(Context c,Intent i){String id=i.getStringExtra("id");if(id==null||!id.matches("[a-zA-Z0-9_-]+"))return;
   if(i.getBooleanExtra("stop",false)){stop=true;return;}
   try{Activity a=active;if(a==null)throw new Exception("No resumed activity");
   if(i.hasExtra("route")){
    String action=i.getStringExtra("route");

    if(action.startsWith("data130-")){
     File base=new File(context.getNoBackupFilesDir(),"warzone-game-data-v1");
     JSONObject manifest;try(InputStream input=context.getAssets().open("direct-game-data.json")){ByteArrayOutputStream bytes=new ByteArrayOutputStream();byte[] buffer=new byte[8192];int count;while((count=input.read(buffer))!=-1)bytes.write(buffer,0,count);manifest=new JSONObject(bytes.toString("UTF-8"));}
     JSONArray entries=manifest.getJSONArray("files"),files=new JSONArray();
     if(action.equals("data130-corrupt")){
      JSONObject entry=entries.getJSONObject(0);String sha=entry.getString("sha256");File file=new File(base,sha+".data");
      if(!base.getCanonicalFile().equals(file.getCanonicalFile().getParentFile()) || !file.isFile())throw new Exception("Invalid QA cache target");
      try(RandomAccessFile random=new RandomAccessFile(file,"rw")){random.seek(16);int original=random.read();random.seek(16);random.write(original^1);random.getFD().sync();}
      if(!file.setLastModified(System.currentTimeMillis()+2000))throw new Exception("Could not mark changed cache timestamp");
      write(id,new JSONObject().put("corruptedOnlyDownloadedCache",true).put("path",entry.getString("path")).toString());return;
     }
     for(int n=0;n<entries.length();n++){JSONObject e=entries.getJSONObject(n);String sha=e.getString("sha256");files.put(new JSONObject().put("path",e.getString("path")).put("expected",e.getLong("bytes")).put("bytes",new File(base,sha+".data").length()).put("partial",new File(base,sha+".part").length()));}
     Class<?> storeClass=Class.forName("com.rbabbit.blocknight.warzone.DirectGameData",true,a.getClassLoader());Method get=storeClass.getDeclaredMethod("get",Context.class);get.setAccessible(true);Object store=get.invoke(null,context);Method ready=storeClass.getDeclaredMethod("ready");ready.setAccessible(true);
     write(id,new JSONObject().put("ready",ready.invoke(store)).put("files",files).toString());return;
    }
    if(action.equals("ipv6-relay-state")){write(id,new JSONObject().put("address",ipv6Relay.getLocalSocketAddress().toString()).put("accepted",ipv6Accepted).toString());return;}
    if(action.equals("mp-state")){
     WebView web=(WebView)fieldValue(a,"webView");int[] origin=new int[2];web.getLocationOnScreen(origin);
     JSONObject data=new JSONObject().put("landingGeneration",fieldValue(a,"landingGeneration")).put("sessionActive",fieldValue(a,"sessionActive"))
       .put("x",origin[0]).put("y",origin[1]).put("width",web.getWidth()).put("height",web.getHeight()).put("scale",web.getScaleX());
     write(id,data.toString());return;
    }
    if(action.startsWith("feedback")){
     android.view.ViewGroup root=(android.view.ViewGroup)fieldValue(a,"root");
     Class<?> feedback=Class.forName("com.rbabbit.blocknight.warzone.FooterActionFeedback",true,a.getClassLoader());
     if(action.equals("feedback-open")){
      if(feedbackFixture!=null)root.removeView(feedbackFixture);fixtureClicks=0;paintBeforeDispatch=0;fixturePainted=false;
      Class<?> sceneType=Class.forName("com.rbabbit.blocknight.warzone.WarTableScene",true,a.getClassLoader());java.lang.reflect.Constructor<?> ctor=sceneType.getDeclaredConstructor(android.content.Context.class);ctor.setAccessible(true);Object scene=ctor.newInstance(a);
      Method create=sceneType.getDeclaredMethod("button",String.class,boolean.class,Runnable.class);create.setAccessible(true);feedbackButton=(android.widget.Button)create.invoke(scene,"START FFA",true,(Runnable)()->{if(fixturePainted)paintBeforeDispatch++;fixtureClicks++;});feedbackButton.setContentDescription("Feedback component fixture");
      Method footer=sceneType.getDeclaredMethod("footerActions",android.view.View[].class);footer.setAccessible(true);footer.invoke(scene,(Object)new android.view.View[]{feedbackButton});feedbackFixture=(android.view.View)scene;root.addView(feedbackFixture,new android.widget.FrameLayout.LayoutParams(-1,-1));drawObserver=()->{if(feedbackButton!=null&&"Starting…".contentEquals(feedbackButton.getText())&&feedbackButton.isPressed())fixturePainted=true;};feedbackFixture.getViewTreeObserver().addOnDrawListener(drawObserver);
     }
     if(action.equals("feedback-disabled"))feedbackButton.setEnabled(false);
     if(action.equals("feedback-enabled"))feedbackButton.setEnabled(true);
     if(action.equals("feedback-key"))feedbackButton.requestFocusFromTouch();
     if(action.equals("feedback-accessible"))feedbackButton.performAccessibilityAction(android.view.accessibility.AccessibilityNodeInfo.ACTION_CLICK,null);
     if(action.equals("feedback-close")){feedbackFixture.getViewTreeObserver().removeOnDrawListener(drawObserver);root.removeView(feedbackFixture);feedbackFixture=null;feedbackButton=null;}
     JSONObject data=new JSONObject().put("fixtureClicks",fixtureClicks).put("paintBeforeDispatch",paintBeforeDispatch);for(String name:new String[]{"accepted","dispatched","suppressed","cancelled","soundStreams","mutedSounds","soundReady"}){Field f=feedback.getDeclaredField(name);f.setAccessible(true);data.put(name,f.get(null));}
     android.media.AudioManager audio=(android.media.AudioManager)a.getSystemService(android.content.Context.AUDIO_SERVICE);data.put("soundEffects",android.provider.Settings.System.getInt(a.getContentResolver(),"sound_effects_enabled",1)).put("ringer",audio.getRingerMode()).put("systemVolume",audio.getStreamVolume(android.media.AudioManager.STREAM_SYSTEM)).put("muted",audio.isStreamMute(android.media.AudioManager.STREAM_SYSTEM));
     int tag=a.getResources().getIdentifier("wt_footer_feedback","id",a.getPackageName());JSONArray buttons=new JSONArray();feedbackViews(root,buttons,tag);data.put("buttons",buttons);
     Object rewards=fieldValue(a,"rewardsView");if(rewards!=null){data.put("selected",fieldValue(rewards,"selectedId"));android.widget.ImageView preview=(android.widget.ImageView)fieldValue(rewards,"requisitionPreview");if(preview.getDrawable() instanceof android.graphics.drawable.BitmapDrawable){android.graphics.Bitmap b=((android.graphics.drawable.BitmapDrawable)preview.getDrawable()).getBitmap();data.put("previewWidth",b.getWidth()).put("previewHeight",b.getHeight());}
      if(action.equals("feedback-art-all")){Class<?> catalog=Class.forName("com.rbabbit.blocknight.warzone.RewardCatalog",true,a.getClassLoader());Method list=catalog.getDeclaredMethod("items");list.setAccessible(true);Method image=rewards.getClass().getDeclaredMethod("image",String.class);image.setAccessible(true);JSONArray images=new JSONArray();for(Object entry:(java.util.List<?>)list.invoke(null)){String key=(String)fieldValue(entry,"id");android.graphics.Bitmap b=(android.graphics.Bitmap)image.invoke(rewards,key);images.put(new JSONObject().put("id",key).put("width",b==null?0:b.getWidth()).put("height",b==null?0:b.getHeight()));}data.put("art",images);}
     }
     write(id,data.toString());return;
    }

    if(action.equals("grant-maps")||action.equals("restore-maps")){
     android.content.SharedPreferences prefs=a.getSharedPreferences("warzone_map_records",0);File backup=new File(directory,"map-access-before117.json");
     if(action.equals("grant-maps")){
      Object setup=fieldValue(a,"mapsSetup"),entry=fieldValue(setup,"selected");String mapId=(String)fieldValue(entry,"id"),key="maps."+mapId+".adDay";
      if(!backup.exists()){JSONObject before=new JSONObject().put("key",key).put("stored",prefs.contains(key)).put("value",prefs.getString(key,""));try(FileOutputStream stream=new FileOutputStream(backup)){stream.write(before.toString().getBytes("UTF-8"));}}
      else if(!new JSONObject(new String(java.nio.file.Files.readAllBytes(backup.toPath()),"UTF-8")).getString("key").equals(key))throw new Exception("Only one prepared Maps access fixture permitted");
      Object records=fieldValue(a,"mapRecords");Method grant=records.getClass().getDeclaredMethod("grantToday",String.class,String.class);grant.setAccessible(true);if(!Boolean.TRUE.equals(grant.invoke(records,"maps",mapId)))throw new Exception("Fixture access was not saved");
     }else{JSONObject before=new JSONObject(new String(java.nio.file.Files.readAllBytes(backup.toPath()),"UTF-8"));android.content.SharedPreferences.Editor edit=prefs.edit();if(before.getBoolean("stored"))edit.putString(before.getString("key"),before.getString("value"));else edit.remove(before.getString("key"));if(!edit.commit())throw new Exception("Fixture access restore failed");}
     Method refresh=a.getClass().getDeclaredMethod("refreshMapAccess");refresh.setAccessible(true);refresh.invoke(a);
    }
    if("home".equals(action)){Method m=a.getClass().getDeclaredMethod("returnToMainMenu");m.setAccessible(true);m.invoke(a);}
    JSONObject data=new JSONObject();for(String name:new String[]{"matchMode","ffaMapId","ffaDifficulty","ffaBotType","ffaSetup","mapsSetup","challengeSetup","loadingOverlay","savedGamesView"}){Object value=fieldValue(a,name);data.put(name,value==null?JSONObject.NULL:value instanceof String?value:true);}
    Object store=fieldValue(a,"mapsStore");Method maps=store.getClass().getDeclaredMethod("installedMaps");maps.setAccessible(true);data.put("installedMaps",JSONObject.wrap(maps.invoke(store)));
    Object setup=fieldValue(a,"mapsSetup");if(setup!=null){Object entry=fieldValue(setup,"selected");if(entry!=null)data.put("selectedMapId",fieldValue(entry,"id")).put("selectedMapName",fieldValue(entry,"name"));}
    JSONArray controls=new JSONArray();collectViews((android.view.View)fieldValue(a,"root"),controls);data.put("controls",controls);write(id,data.toString());return;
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
  ipv6Relay.close();runOnMainSync(()->context.unregisterReceiver(receiver));out.putString("completed","external wheel observer stopped");finish(Activity.RESULT_OK,out);
 }catch(Throwable e){out.putString("failure",e.toString());finish(Activity.RESULT_CANCELED,out);}}
 static void feedbackViews(android.view.View view,JSONArray out,int tag)throws Exception{if(!view.isShown()||view instanceof WebView)return;if(view instanceof android.widget.Button&&view.getTag(tag)!=null){android.widget.Button b=(android.widget.Button)view;android.graphics.Rect r=new android.graphics.Rect();b.getGlobalVisibleRect(r);Object f=view.getTag(tag);out.put(new JSONObject().put("text",b.getText().toString()).put("description",String.valueOf(b.getContentDescription())).put("enabled",b.isEnabled()).put("pressed",b.isPressed()).put("scaleX",b.getScaleX()).put("scaleY",b.getScaleY()).put("foreground",b.getForeground()!=null).put("pending",fieldValue(f,"pending")).put("bounds",new JSONArray(new int[]{r.left,r.top,r.right,r.bottom})));}if(view instanceof android.view.ViewGroup){android.view.ViewGroup g=(android.view.ViewGroup)view;for(int i=0;i<g.getChildCount();i++)feedbackViews(g.getChildAt(i),out,tag);}}
 static Object fieldValue(Object target,String name)throws Exception{Field f=target.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(target);}
 static void collectViews(android.view.View v,JSONArray out)throws Exception{if(!v.isShown()||v instanceof WebView)return;android.graphics.Rect b=new android.graphics.Rect();if(!v.getGlobalVisibleRect(b))return;if(v instanceof android.widget.TextView){android.widget.TextView t=(android.widget.TextView)v;String text=t.getText().toString();if(!text.isEmpty()&&text.length()<250)out.put(new JSONObject().put("text",text).put("description",String.valueOf(v.getContentDescription())).put("enabled",v.isEnabled()).put("bounds",new JSONArray(new int[]{b.left,b.top,b.right,b.bottom})));}if(v instanceof android.view.ViewGroup){android.view.ViewGroup g=(android.view.ViewGroup)v;for(int n=0;n<g.getChildCount();n++)collectViews(g.getChildAt(n),out);}}
 static void pipe(java.net.Socket from,java.net.Socket to){try{byte[] b=new byte[65536];int n;java.io.InputStream in=from.getInputStream();java.io.OutputStream out=to.getOutputStream();while((n=in.read(b))!=-1){out.write(b,0,n);out.flush();}}catch(Exception ignored){}finally{try{from.close();}catch(Exception ignored){}try{to.close();}catch(Exception ignored){}}}
 void write(String id,String value){try{File f=new File(directory,"cw-qa-"+id+".json");try(FileOutputStream stream=new FileOutputStream(f)){stream.write(value.getBytes("UTF-8"));}Bundle b=new Bundle();b.putString("id",id);b.putString("file",f.getAbsolutePath());sendStatus(2,b);}catch(Exception e){Bundle b=new Bundle();b.putString("failure",e.toString());sendStatus(0,b);}}
}
