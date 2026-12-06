package com.rbabbit.blocknight.warzone;

import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import android.util.Log;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import org.json.JSONObject;

/** Channel-isolated database. Pending/blocked bodies are never aged out or downgraded. */
final class FfaTelemetryStore extends SQLiteOpenHelper {
    private static final ExecutorService WRITER = Executors.newSingleThreadExecutor();
    private static FfaTelemetryStore instance;
    private final Context app;

    static synchronized FfaTelemetryStore get(Context context) {
        if (!FfaTelemetryChannel.enabled()) throw new IllegalStateException("FFA v3 telemetry is disabled");
        if (instance == null) instance = new FfaTelemetryStore(context.getApplicationContext());
        return instance;
    }

    private FfaTelemetryStore(Context context) {
        super(context, FfaTelemetryChannel.databaseName(), null, 2);
        app = context;
    }

    @Override public void onCreate(SQLiteDatabase db) {
        db.execSQL("CREATE TABLE events(event_id TEXT PRIMARY KEY, body BLOB NOT NULL, digest TEXT NOT NULL, "
                + "state TEXT NOT NULL, created_at INTEGER NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, "
                + "last_error TEXT, lease_owner TEXT, lease_until INTEGER NOT NULL DEFAULT 0, acked_at INTEGER, receipt TEXT, "
                + "environment TEXT NOT NULL, endpoint TEXT NOT NULL)");
        db.execSQL("CREATE TABLE checkpoints(game_id TEXT PRIMARY KEY, snapshot TEXT NOT NULL, updated_at INTEGER NOT NULL)");
    }

    @Override public void onUpgrade(SQLiteDatabase db, int oldVersion, int newVersion) {
        if (oldVersion == 1 && newVersion == 2) {
            // Only the earlier QA database had v1 rows. Never relabel them as production.
            db.execSQL("ALTER TABLE events ADD COLUMN environment TEXT NOT NULL DEFAULT 'qa'");
            db.execSQL("ALTER TABLE events ADD COLUMN endpoint TEXT NOT NULL DEFAULT 'http://127.0.0.1:8970/api/game-mode-count'");
        } else throw new IllegalStateException("Unknown FFA telemetry database migration");
    }

    @Override public void onOpen(SQLiteDatabase db) {
        super.onOpen(db);
        // App components use the default single process. An opened helper is reused
        // in that process; surviving leases at first open belong to a dead process.
        db.execSQL("UPDATE events SET state='pending',lease_owner=NULL,lease_until=0 WHERE state='leased'");
    }

    void capture(JSONObject event, JSONObject checkpoint, Runnable committed) {
        // Freeze on the calling thread; later evidence cannot alter queued bytes.
        final byte[] body = FfaTelemetryProtocol.encode(event);
        final String digest = FfaTelemetryProtocol.sha256(body);
        final String id = event.optString("eventId"), game = event.optString("gameId");
        final String snapshot = checkpoint.toString();
        WRITER.execute(() -> {
            try {
                SQLiteDatabase db = getWritableDatabase();
                db.beginTransaction();
                try {
                    ContentValues values = new ContentValues();
                    values.put("game_id", game); values.put("snapshot", snapshot);
                    values.put("updated_at", System.currentTimeMillis());
                    db.insertWithOnConflict("checkpoints", null, values, SQLiteDatabase.CONFLICT_REPLACE);
                    ContentValues row = new ContentValues();
                    row.put("event_id", id); row.put("body", body); row.put("digest", digest);
                    row.put("state", body.length <= FfaTelemetryProtocol.MAX_BODY_BYTES ? "pending" : "quarantined_size");
                    if (body.length > FfaTelemetryProtocol.MAX_BODY_BYTES) row.put("last_error", "body_exceeds_128KiB_no_truncation");
                    row.put("environment", FfaTelemetryChannel.environment());row.put("endpoint", FfaTelemetryChannel.endpoint());
                    row.put("created_at", System.currentTimeMillis());
                    if (db.insertWithOnConflict("events", null, row, SQLiteDatabase.CONFLICT_IGNORE) < 0) {
                        try (Cursor old = db.rawQuery("SELECT digest FROM events WHERE event_id=?", new String[]{id})) {
                            if (!old.moveToFirst() || !digest.equals(old.getString(0)))
                                throw new IllegalStateException("Immutable FFA event conflict");
                        }
                    }
                    db.setTransactionSuccessful();
                } finally { db.endTransaction(); }
                if (committed != null) committed.run();
                FfaTelemetryWorker.schedule(app);
            } catch (Exception failed) {
                Log.e("FfaTelemetry", "Capture was not committed", failed);
            }
        });
    }

    void checkpoint(JSONObject snapshot) {
        final String frozen = snapshot.toString(), game = snapshot.optString("gameId");
        WRITER.execute(() -> {
            try {
                ContentValues values = new ContentValues();values.put("game_id", game);
                values.put("snapshot", frozen);values.put("updated_at", System.currentTimeMillis());
                getWritableDatabase().insertWithOnConflict("checkpoints", null, values, SQLiteDatabase.CONFLICT_REPLACE);
            } catch (Exception failed) { Log.e("FfaTelemetry", "Checkpoint was not committed", failed); }
        });
    }

    void schedulePending() { WRITER.execute(() -> FfaTelemetryWorker.schedule(app)); }

    synchronized List<String> pending() {
        List<String> ids = new ArrayList<>();
        try (Cursor cursor = getReadableDatabase().rawQuery("SELECT event_id FROM events WHERE state IN "
                + "('pending','blocked_protocol','leased') AND environment=? AND endpoint=? ORDER BY created_at,event_id LIMIT 16",
                new String[]{FfaTelemetryChannel.environment(),FfaTelemetryChannel.endpoint()})) {
            while (cursor.moveToNext()) ids.add(cursor.getString(0));
        }
        return ids;
    }

    synchronized Record claim(String id, String owner) {
        SQLiteDatabase db = getWritableDatabase();long now = System.currentTimeMillis();
        db.beginTransaction();
        try (Cursor c = db.rawQuery("SELECT body,digest,state,lease_until,environment,endpoint FROM events WHERE event_id=?", new String[]{id})) {
            if (!c.moveToFirst() || !("pending".equals(c.getString(2)) || "blocked_protocol".equals(c.getString(2))
                    || "leased".equals(c.getString(2)) && c.getLong(3) <= now)
                    || !FfaTelemetryChannel.matches(c.getString(4),c.getString(5))) return null;
            ContentValues v = new ContentValues();v.put("state", "leased");v.put("lease_owner", owner);v.put("lease_until", now + 60000);
            db.update("events", v, "event_id=?", new String[]{id});
            db.execSQL("UPDATE events SET attempts=attempts+1 WHERE event_id=?", new Object[]{id});
            Record result = new Record(id,c.getBlob(0),c.getString(1),owner,c.getString(4),c.getString(5));db.setTransactionSuccessful();return result;
        } finally { db.endTransaction(); }
    }

    synchronized boolean isPending(String id) {
        try (Cursor c=getReadableDatabase().rawQuery("SELECT state FROM events WHERE event_id=? AND environment=? AND endpoint=?",
                new String[]{id,FfaTelemetryChannel.environment(),FfaTelemetryChannel.endpoint()})) {
            if(!c.moveToFirst())return false;String state=c.getString(0);
            return "pending".equals(state)||"blocked_protocol".equals(state)||"leased".equals(state);
        }
    }

    synchronized boolean release(Record record, String state, String reason, String receipt) {
        SQLiteDatabase db = getWritableDatabase();db.beginTransaction();
        try {
            ContentValues v=new ContentValues();v.put("state",state);v.put("last_error",reason);
            v.putNull("lease_owner");v.put("lease_until",0);
            if(receipt!=null){v.put("receipt",receipt);v.put("acked_at",System.currentTimeMillis());}
            int changed=db.update("events",v,"event_id=? AND digest=? AND lease_owner=? AND environment=? AND endpoint=?",
                    new String[]{record.id,record.digest,record.owner,record.environment,record.endpoint});
            db.setTransactionSuccessful();
            return changed==1;
        } finally { db.endTransaction(); }
    }

    static final class Record {
        final String id,digest,owner,environment,endpoint;final byte[] body;
        Record(String id,byte[] body,String digest,String owner,String environment,String endpoint){
            this.id=id;this.body=body;this.digest=digest;this.owner=owner;this.environment=environment;this.endpoint=endpoint;
        }
    }
}
