package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.res.AssetFileDescriptor;
import android.media.AudioAttributes;
import android.media.AudioFocusRequest;
import android.media.AudioManager;
import android.media.MediaPlayer;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.Set;
import org.json.JSONArray;
import org.json.JSONObject;

/** Offline Prunella narration. One player and a bounded queue per live Maze session. */
final class MazeNarrationPlayer {
    private static final String TAG="MazeNarration";
    private final Context context;
    private final AudioManager audio;
    private final AudioAttributes attributes=new AudioAttributes.Builder()
            .setUsage(AudioAttributes.USAGE_GAME).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build();
    private final JSONObject manifest;
    private final ArrayDeque<Clip> queue=new ArrayDeque<>();
    private final Set<String> heard=new HashSet<>();
    private AudioFocusRequest focus;
    private boolean focusHeld,activityPaused,dialogPaused,focusPaused,prepared;
    private MediaPlayer player;
    private Clip current;
    private String session="";
    private int generation;

    private static final class Clip {
        final String key,path;
        Clip(String key,String path){this.key=key;this.path=path;}
    }

    MazeNarrationPlayer(Context context) throws Exception {
        this.context=context;audio=(AudioManager)context.getSystemService(Context.AUDIO_SERVICE);
        try(InputStream in=context.getAssets().open("warzone/maze-voice/manifest.json");ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] buf=new byte[8192];for(int n;(n=in.read(buf))!=-1;)out.write(buf,0,n);
            manifest=new JSONObject(out.toString("UTF-8"));
        }
        focus=new AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN_TRANSIENT_MAY_DUCK)
                .setAudioAttributes(attributes).setOnAudioFocusChangeListener(change->{
                    if(change==AudioManager.AUDIOFOCUS_GAIN){focusPaused=false;applyPause();}
                    else if(change==AudioManager.AUDIOFOCUS_LOSS){stop();}
                    else {focusPaused=true;applyPause();}
                },new Handler(Looper.getMainLooper())).build();
    }

    void session(String value){if(!session.equals(value)){stop();heard.clear();session=value;}}

    void speak(int mission,String kind,String text){
        if("stop".equals(kind)){stop();return;}
        try{
            JSONArray missions=manifest.getJSONArray("missions");
            if(mission<1||mission>missions.length())return;
            JSONObject clips=missions.getJSONObject(mission-1).getJSONObject("clips"),entry=null;
            String id=kind;
            if("radio".equals(kind)){
                java.util.Iterator<String> keys=clips.keys();
                while(keys.hasNext()){
                    String candidate=keys.next();
                    if((candidate.startsWith("radio-")||candidate.startsWith("reinforcement-"))
                            &&text.equals(clips.getJSONObject(candidate).optString("text"))){id=candidate;entry=clips.getJSONObject(candidate);break;}
                }
            }else if("failed".equals(kind)){entry=manifest.getJSONObject("failed");}
            else if("briefing".equals(kind)||"debrief".equals(kind)){entry=clips.optJSONObject(kind);}
            if(entry==null){Log.w(TAG,"Missing cue "+mission+"/"+kind);return;}
            String key=mission+"/"+id;
            if(heard.contains(key))return;
            if(!"radio".equals(kind))stop();
            heard.add(key);
            if(queue.size()>=16){Log.w(TAG,"Radio queue full; skipped "+key);return;}
            queue.add(new Clip(key,entry.getString("file")));
            Log.i(TAG,"queue "+key);next();
        }catch(Exception e){Log.w(TAG,"Narration cue unavailable",e);}
    }

    private boolean paused(){return activityPaused||dialogPaused||focusPaused;}
    void activityPaused(boolean value){activityPaused=value;applyPause();}
    void dialogPaused(boolean value){dialogPaused=value;applyPause();}
    private void applyPause(){
        if(player==null){if(!paused())next();return;}
        if(!prepared)return;
        try{
            if(paused()&&player.isPlaying()){player.pause();Log.i(TAG,"pause "+current.key+" position="+player.getCurrentPosition());}
            else if(!paused()&&!player.isPlaying()){player.start();Log.i(TAG,"resume "+current.key+" position="+player.getCurrentPosition());}
        }catch(IllegalStateException e){Log.w(TAG,"Narration state changed",e);stop();}
    }

    private void next(){
        if(player!=null||paused())return;
        if(queue.isEmpty()){abandonFocus();return;}
        if(!focusHeld){
            focusHeld=audio.requestAudioFocus(focus)==AudioManager.AUDIOFOCUS_REQUEST_GRANTED;
            if(!focusHeld){Log.w(TAG,"Audio focus unavailable");queue.clear();return;}
        }
        current=queue.remove();Clip clip=current;final int token=++generation;
        MediaPlayer next=new MediaPlayer();player=next;prepared=false;
        next.setAudioAttributes(attributes);
        next.setOnPreparedListener(p->{
            if(player!=p||generation!=token)return;
            prepared=true;Log.i(TAG,"prepared "+clip.key+" duration="+p.getDuration());
            if(!paused()){p.start();Log.i(TAG,"start "+clip.key);}
        });
        next.setOnCompletionListener(p->{
            if(player!=p||generation!=token)return;
            Log.i(TAG,"complete "+clip.key);releaseCurrent();next();
        });
        next.setOnErrorListener((p,what,extra)->{
            if(player==p&&generation==token){Log.w(TAG,"playback error "+clip.key+" "+what+"/"+extra);releaseCurrent();next();}
            return true;
        });
        try(AssetFileDescriptor fd=context.getAssets().openFd("warzone/maze-voice/"+clip.path)){
            next.setDataSource(fd.getFileDescriptor(),fd.getStartOffset(),fd.getLength());next.prepareAsync();
        }catch(Exception e){Log.w(TAG,"Cannot open "+clip.path,e);releaseCurrent();next();}
    }

    private void releaseCurrent(){generation++;if(player!=null){player.release();player=null;}prepared=false;current=null;}
    private void abandonFocus(){if(focusHeld){focusHeld=false;audio.abandonAudioFocusRequest(focus);}focusPaused=false;}
    void stop(){if(current!=null)Log.i(TAG,"stop "+current.key);queue.clear();releaseCurrent();abandonFocus();}
    void endSession(){stop();session="";heard.clear();dialogPaused=false;}
    void close(){endSession();}
}
