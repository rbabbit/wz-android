package com.rbabbit.mazevoiceprobe09993;
import android.app.*;
import android.content.*;
import android.content.res.AssetFileDescriptor;
import android.media.*;
import android.os.*;
import java.io.*;
import java.lang.reflect.*;
import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import org.json.*;

/** External same-signer fixture. No saves/progression writes or production debug hooks. */
public final class VoiceProbe extends Instrumentation {
  Object owner; Class<?> type; Activity activity;
  @Override public void onCreate(Bundle args){super.onCreate(args);start();}
  interface Work { void run() throws Exception; }
  void main(Work work)throws Exception{
    AtomicReference<Throwable> error=new AtomicReference<>();
    runOnMainSync(()->{try{work.run();}catch(Throwable e){error.set(e);}});
    if(error.get()!=null)throw new Exception(error.get());
  }
  Object field(Object obj,String name)throws Exception{Field f=obj.getClass().getDeclaredField(name);f.setAccessible(true);return f.get(obj);}
  void call(String name,Class<?>[] signature,Object... args)throws Exception{Method m=type.getDeclaredMethod(name,signature);m.setAccessible(true);m.invoke(owner,args);}
  void speak(int mission,String kind,String text)throws Exception{main(()->call("speak",new Class[]{int.class,String.class,String.class},mission,kind,text));}
  void flag(String name,boolean value)throws Exception{main(()->call(name,new Class[]{boolean.class},value));}
  MediaPlayer player()throws Exception{return (MediaPlayer)field(owner,"player");}
  void ready()throws Exception{
    long end=SystemClock.elapsedRealtime()+6000;
    while(SystemClock.elapsedRealtime()<end){AtomicReference<Boolean> ok=new AtomicReference<>(false);main(()->ok.set(player()!=null&&(Boolean)field(owner,"prepared")&&player().isPlaying()));if(ok.get())return;Thread.sleep(30);}
    throw new Exception("Player did not start");
  }
  void require(boolean yes,String text)throws Exception{if(!yes)throw new Exception(text);}
  @Override public void onStart(){
    Bundle result=new Bundle();JSONObject report=new JSONObject();
    try{
      Context context=getTargetContext();
      Intent intent=new Intent();intent.setClassName(context,"com.rbabbit.blocknight.warzone.MainActivity");intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
      activity=startActivitySync(intent);waitForIdleSync();
      JSONObject manifest;
      try(InputStream in=context.getAssets().open("warzone/maze-voice/manifest.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){
        byte[] b=new byte[8192];for(int n;(n=in.read(b))!=-1;)out.write(b,0,n);manifest=new JSONObject(out.toString("UTF-8"));
      }
      JSONArray prepared=new JSONArray();List<JSONObject> entries=new ArrayList<>();
      JSONArray missions=manifest.getJSONArray("missions");require(missions.length()==15,"Mission count");
      for(int i=0;i<missions.length();i++){JSONObject clips=missions.getJSONObject(i).getJSONObject("clips");Iterator<String> keys=clips.keys();while(keys.hasNext())entries.add(clips.getJSONObject(keys.next()));}
      entries.add(manifest.getJSONObject("failed"));require(entries.size()==138,"Clip count");
      for(JSONObject entry:entries){
        MediaPlayer p=new MediaPlayer();
        try(AssetFileDescriptor fd=context.getAssets().openFd("warzone/maze-voice/"+entry.getString("file"))){
          p.setDataSource(fd.getFileDescriptor(),fd.getStartOffset(),fd.getLength());p.prepare();
          require(Math.abs(p.getDuration()-entry.getDouble("duration")*1000)<250,"Duration "+entry.getString("file"));
          prepared.put(new JSONObject().put("file",entry.getString("file")).put("durationMs",p.getDuration()));
        }finally{p.release();}
      }
      report.put("nativePreparedClips",prepared);
      type=Class.forName("com.rbabbit.blocknight.warzone.MazeNarrationPlayer",true,context.getClassLoader());
      Constructor<?> ctor=type.getDeclaredConstructor(Context.class);ctor.setAccessible(true);
      main(()->{owner=ctor.newInstance(activity);call("session",new Class[]{String.class},"external-audio-fixture");});
      speak(1,"briefing","");ready();Thread.sleep(250);
      AtomicReference<Integer> before=new AtomicReference<>(),after=new AtomicReference<>();
      flag("activityPaused",true);main(()->before.set(player().getCurrentPosition()));Thread.sleep(300);main(()->{after.set(player().getCurrentPosition());require(!player().isPlaying(),"Background did not pause");});
      require(Math.abs(after.get()-before.get())<100,"Background position advanced");
      flag("activityPaused",false);ready();Thread.sleep(250);main(()->require(player().getCurrentPosition()>after.get()+100,"Resume did not advance"));report.put("backgroundPauseResume",true);
      flag("dialogPaused",true);main(()->require(!player().isPlaying(),"Dialog did not pause"));flag("dialogPaused",false);ready();report.put("dialogPauseResume",true);
      String text=missions.getJSONObject(0).getJSONObject("clips").getJSONObject("radio-01").getString("text");
      speak(1,"radio",text);speak(1,"radio",text);main(()->require(((Collection<?>)field(owner,"queue")).size()==1,"Radio duplicate or overlap"));report.put("deduplicatedQueuedRadio",true);
      speak(1,"debrief","");ready();main(()->{require("1/debrief".equals(field(field(owner,"current"),"key")),"Result did not interrupt");require(((Collection<?>)field(owner,"queue")).isEmpty(),"Result left stale queue");});report.put("terminalInterruption",true);
      main(()->call("endSession",new Class[]{}));flag("activityPaused",false);flag("dialogPaused",false);main(()->require(player()==null&&((Collection<?>)field(owner,"queue")).isEmpty(),"Exit restarted stale narration"));report.put("exitStopsPlayback",true);
      report.put("passed",true);result.putString("report",report.toString());finish(Activity.RESULT_OK,result);
    }catch(Throwable e){try{report.put("passed",false).put("failure",e.toString());}catch(Exception ignored){}result.putString("report",report.toString());result.putString("stack",android.util.Log.getStackTraceString(e));finish(Activity.RESULT_CANCELED,result);}
  }
}
