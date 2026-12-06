package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.os.SystemClock;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;
import java.util.UUID;

/** Single fresh FFA run. Restored-save identity remains on the legacy path. */
final class FfaTelemetryTracker {
    private final FfaTelemetryStore store;
    private final String gameId=UUID.randomUUID().toString(),segmentId=UUID.randomUUID().toString();
    private final String map,difficulty;
    private final boolean resumed;
    private long foregroundSince=-1,elapsedMs;
    private int engineSeconds=-1;
    private JSONArray participants;
    private JSONObject evidence=new JSONObject();
    private boolean ending;
    private volatile boolean committedEnd;

    FfaTelemetryTracker(Context context,String map,String difficulty,boolean foreground,boolean resumed) {
        store=FfaTelemetryStore.get(context);this.map=map;this.difficulty=difficulty;this.resumed=resumed;
        setForeground(foreground);store.capture(packet("start",1),checkpoint(),null);
    }
    boolean ended(){return ending;}
    void setForeground(boolean foreground) {
        if(ending)return;long now=SystemClock.elapsedRealtime();
        if(foreground&&foregroundSince<0)foregroundSince=now;
        else if(!foreground&&foregroundSince>=0){elapsedMs+=now-foregroundSince;foregroundSince=-1;store.checkpoint(checkpoint());}
    }
    long elapsedMs(){return elapsedMs+(foregroundSince<0?0:SystemClock.elapsedRealtime()-foregroundSince);}
    void updateEvidence(JSONObject value) {
        if(ending)return;
        try {
            Object seconds=value.opt("engineSeconds");
            if(seconds instanceof Number&&((Number)seconds).longValue()>=0&&((Number)seconds).longValue()<=604800)
                engineSeconds=Math.max(engineSeconds,((Number)seconds).intValue());
            JSONArray rows=value.optJSONArray("participants");
            if(rows!=null&&rows.length()>0&&rows.length()<=16)participants=new JSONArray(rows.toString());
            evidence=new JSONObject(value.toString());store.checkpoint(checkpoint());
        }catch(JSONException invalid){throw new IllegalArgumentException("Invalid FFA evidence",invalid);}
    }
    void finish(String result,long nativeElapsedMs) {
        if(ending)return;setForeground(false);
        if(nativeElapsedMs>=0&&nativeElapsedMs<=604800000L)engineSeconds=Math.max(engineSeconds,(int)((nativeElapsedMs+999)/1000));
        try {
            JSONObject end=packet("end",2).put("result",result).put("seconds",Math.min(604800,(elapsedMs()+999)/1000));
            if(engineSeconds>=0)end.put("engineSeconds",engineSeconds);
            JSONObject capture=new JSONObject().put("captureId",UUID.randomUUID().toString()).put("captureOrdinal",1);
            if(participants!=null)capture.put("participants",participants);
            for(String key:new String[]{"captureStatus","captureSource","researchProvenance"})
                if(evidence.opt(key) instanceof String)capture.put(key,evidence.getString(key));
            if(!capture.has("captureStatus"))capture.put("captureStatus","unavailable");
            end.put("capture",capture);
            JSONObject finalCheckpoint=checkpoint().put("terminalResult",result).put("ending",true);
            ending=true;store.capture(end,finalCheckpoint,()->committedEnd=true);
        }catch(JSONException impossible){throw new IllegalStateException(impossible);}
    }
    private JSONObject packet(String type,int seq) {
        try {
            return new JSONObject().put("schema",3).put("eventId",UUID.randomUUID().toString())
                    .put("gameId",gameId).put("segmentId",segmentId).put("seq",seq).put("type",type)
                    .put("mode","ffa").put("map",map).put("difficulty",difficulty).put("appVersion",BuildConfig.VERSION_NAME)
                    .put("resumed",resumed).put("segmentOrdinal",0).put("parentSegmentId",JSONObject.NULL)
                    .put("parentCheckpointId",JSONObject.NULL).put("baselineCaptureId",JSONObject.NULL);
        }catch(JSONException impossible){throw new IllegalStateException(impossible);}
    }
    private JSONObject checkpoint() {
        try {
            JSONObject saved=new JSONObject().put("gameId",gameId).put("segmentId",segmentId).put("mode","ffa")
                    .put("map",map).put("difficulty",difficulty).put("foregroundMs",elapsedMs()).put("ending",ending);
            if(engineSeconds>=0)saved.put("engineSeconds",engineSeconds);
            if(participants!=null)saved.put("participants",participants);
            return saved;
        }catch(JSONException impossible){throw new IllegalStateException(impossible);}
    }
}
