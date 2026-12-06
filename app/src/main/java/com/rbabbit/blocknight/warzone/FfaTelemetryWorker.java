package com.rbabbit.blocknight.warzone;

import android.content.Context;
import androidx.work.BackoffPolicy;
import androidx.work.Constraints;
import androidx.work.Data;
import androidx.work.ExistingWorkPolicy;
import androidx.work.NetworkType;
import androidx.work.OneTimeWorkRequest;
import androidx.work.WorkManager;
import androidx.work.Worker;
import androidx.work.WorkerParameters;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.TimeUnit;

/** One immutable channel-bound event per job, with no transport downgrade. */
public final class FfaTelemetryWorker extends Worker {
    private volatile HttpURLConnection activeConnection;
    private final String leaseOwner = java.util.UUID.randomUUID().toString();
    public FfaTelemetryWorker(Context context, WorkerParameters parameters){super(context,parameters);}

    static void schedule(Context context) {
        if(!FfaTelemetryChannel.enabled())return;
        for(String id:FfaTelemetryStore.get(context).pending()) {
            OneTimeWorkRequest request=new OneTimeWorkRequest.Builder(FfaTelemetryWorker.class)
                    .setInputData(new Data.Builder().putString("eventId",id).putString("environment",FfaTelemetryChannel.environment()).build())
                    .setConstraints(new Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
                    .setBackoffCriteria(BackoffPolicy.EXPONENTIAL,30,TimeUnit.SECONDS).build();
            WorkManager.getInstance(context).enqueueUniqueWork(FfaTelemetryChannel.workPrefix()+id,ExistingWorkPolicy.KEEP,request);
        }
    }

    @Override public Result doWork() {
        if(!FfaTelemetryChannel.enabled() || !FfaTelemetryChannel.environment().equals(getInputData().getString("environment")))
            return Result.success(); // Includes jobs left by the older QA APK, before opening any database.
        String id=getInputData().getString("eventId");if(id==null)return Result.success();
        FfaTelemetryStore store=FfaTelemetryStore.get(getApplicationContext());
        FfaTelemetryStore.Record record=store.claim(id,leaseOwner);
        if(record==null)return store.isPending(id)?Result.retry():Result.success();
        try {
            if(!FfaTelemetryProtocol.sha256(record.body).equals(record.digest)) {
                store.release(record,"quarantined_digest","local_digest_mismatch",null);return Result.success();
            }
            if(!FfaTelemetryChannel.matches(record.environment,record.endpoint))
                throw new IllegalStateException("Mismatched telemetry channel");
            URL endpoint=new URL(record.endpoint);
            HttpURLConnection connection=(HttpURLConnection)endpoint.openConnection();activeConnection=connection;
            connection.setInstanceFollowRedirects(false);connection.setConnectTimeout(8000);connection.setReadTimeout(8000);
            connection.setRequestMethod("POST");connection.setDoOutput(true);connection.setUseCaches(false);
            connection.setRequestProperty("Content-Type","application/json; charset=utf-8");
            connection.setRequestProperty("X-WZ-Telemetry-Schema","3");
            connection.setFixedLengthStreamingMode(record.body.length);
            try(java.io.OutputStream stream=connection.getOutputStream()){stream.write(record.body);}
            int status=connection.getResponseCode();String response=read(status<400?connection.getInputStream():connection.getErrorStream());
            if(isStopped()){store.release(record,"pending","worker_stopped",null);return Result.retry();}
            if(FfaTelemetryProtocol.matchesReceipt(record.body,record.digest,status,response)) {
                if(!store.release(record,"acked",null,response))
                    return store.isPending(id)?Result.retry():Result.success();
                store.schedulePending();return Result.success();
            }
            if(status==400||status==409||status==413||status==422) {
                store.release(record,"quarantined_http","http_"+status,null);store.schedulePending();return Result.success();
            }
            store.release(record,status==204||status==200||status==201?"blocked_protocol":"pending","http_"+status+"_not_acknowledged",null);
            return Result.retry();
        } catch(Exception unavailable) {
            store.release(record,"pending","transport_or_receipt_unavailable",null);return Result.retry();
        } finally {HttpURLConnection connection=activeConnection;activeConnection=null;if(connection!=null)connection.disconnect();}
    }

    private static String read(InputStream stream) throws java.io.IOException {
        if(stream==null)return "";
        try(InputStream in=stream;ByteArrayOutputStream out=new ByteArrayOutputStream()) {
            byte[] buffer=new byte[1024];int n;
            while((n=in.read(buffer))>=0){if(out.size()+n>8192)throw new java.io.IOException("Receipt too large");out.write(buffer,0,n);}
            return out.toString(StandardCharsets.UTF_8.name());
        }
    }

    @Override public void onStopped(){HttpURLConnection connection=activeConnection;if(connection!=null)connection.disconnect();super.onStopped();}
}
