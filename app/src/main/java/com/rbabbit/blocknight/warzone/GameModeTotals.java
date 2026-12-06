package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.SystemClock;
import android.util.Log;
import java.io.IOException;
import java.io.OutputStream;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Anonymous match summaries. Files, account IDs and player names stay on the device. */
final class GameModeTotals {
    private static final String TAG = "WarzoneModeTotals";
    private static final String ENDPOINT = "https://wz2100.uk/api/game-mode-count";
    private static final String PREFERENCES = "match_stats_outbox_v2";
    private static final long MAX_AGE_MS = TimeUnit.DAYS.toMillis(7);
    private static final int MAX_PENDING = 128;
    private static final int MAX_SECONDS = 604800;
    private static final int TIMEOUT_MS = 8000;
    private static final ScheduledExecutorService WORKER = Executors.newSingleThreadScheduledExecutor();
    private static final Object LOCK = new Object();
    private static boolean scheduled;
    private static int retrySeconds = 2;

    private GameModeTotals() {}

    static String onlineMap(Context context, String candidate) {
        if (candidate != null && candidate.length() <= 160) {
            for (FfaMapCatalog.MapInfo map : FfaMapCatalog.get(context).maps()) {
                if (candidate.equalsIgnoreCase(map.name) || candidate.equalsIgnoreCase(map.level)) return map.name;
            }
            for (ChallengeMapCatalog.MapInfo map : ChallengeMapCatalog.get(context).maps()) {
                if (candidate.equalsIgnoreCase(map.name) || candidate.equalsIgnoreCase(map.level)) return map.name;
            }
        }
        return "Online map";
    }

    static void resumePending(Context context) {
        if (FfaTelemetryChannel.enabled()) FfaTelemetryStore.get(context).schedulePending();
        if (BuildConfig.TELEMETRY_QA) return;
        schedule(context.getApplicationContext(), 0);
    }

    /** Lives only in the activity. All calls run on the UI thread. */
    static final class Tracker {
        private FfaTelemetryTracker ffaTracker;
        private boolean usingFfaV3;
        private Context context;
        private String sessionId;
        private String outboxKey;
        private String mode;
        private String map;
        private String difficulty;
        private boolean resumed;
        private long elapsedMs;
        private long foregroundSince = -1;
        private int engineSeconds = -1;
        private JSONArray participants;
        private String mapHash;

        void start(Context context, String mode, String map, String difficulty, boolean foreground, boolean resumed,
                   String knownMapHash) {
            if (FfaTelemetryChannel.captures(mode, resumed)) {
                usingFfaV3 = true;
                if (ffaTracker == null || ffaTracker.ended())
                    ffaTracker = new FfaTelemetryTracker(context, map, difficulty, foreground, resumed);
                return;
            }
            if (BuildConfig.TELEMETRY_QA) return;
            if (sessionId != null) return;
            usingFfaV3 = false;
            ffaTracker = null;
            this.context = context.getApplicationContext();
            this.sessionId = UUID.randomUUID().toString();
            this.outboxKey = System.currentTimeMillis() + "/" + sessionId;
            this.mode = mode;
            this.map = map;
            this.difficulty = difficulty;
            this.resumed = resumed;
            elapsedMs = 0;
            engineSeconds = -1;
            participants = null;
            mapHash = validMapHash(knownMapHash) ? knownMapHash : null;
            setForeground(foreground);
            enqueue(this.context, outboxKey, "begin", packet("start"));
        }

        void setForeground(boolean foreground) {
            if (usingFfaV3) { ffaTracker.setForeground(foreground); return; }
            if (BuildConfig.TELEMETRY_QA) return;
            if (sessionId == null) return;
            long now = SystemClock.elapsedRealtime();
            if (foreground && foregroundSince < 0) foregroundSince = now;
            if (!foreground && foregroundSince >= 0) {
                elapsedMs += now - foregroundSince;
                foregroundSince = -1;
            }
        }

        void setCampaignDifficulty(String value) {
            if (BuildConfig.TELEMETRY_QA || usingFfaV3) return;
            if (!"campaign".equals(mode)) return;
            switch (value) {
                case "easy": case "medium": case "hard": case "insane":
                    difficulty = value;
            }
        }

        void setOnlineMap(String value) {
            if (BuildConfig.TELEMETRY_QA || usingFfaV3) return;
            if ("multiplayer".equals(mode) && "Online map".equals(map)) map = value;
        }

        void updateEvidence(JSONObject evidence) {
            if (usingFfaV3) { ffaTracker.updateEvidence(evidence); return; }
            if (BuildConfig.TELEMETRY_QA) return;
            if (sessionId == null) return;
            Object seconds = evidence.opt("engineSeconds");
            if (seconds instanceof Integer && (int) seconds >= 0 && (int) seconds <= MAX_SECONDS)
                engineSeconds = Math.max(engineSeconds, (int) seconds);
            JSONArray records = evidence.optJSONArray("participants");
            if (records != null && records.length() > 0 && records.length() <= 16) participants = records;
            String digest = evidence.optString("mapHash");
            if (mapHash == null && validMapHash(digest)) mapHash = digest;
        }

        long elapsedMs() {
            if (usingFfaV3) return ffaTracker.elapsedMs();
            if (BuildConfig.TELEMETRY_QA) return 0;
            return elapsedMs + (foregroundSince < 0 ? 0 : SystemClock.elapsedRealtime() - foregroundSince);
        }

        void finish(String result, long nativeElapsedMs) {
            if (usingFfaV3) { ffaTracker.finish(result, nativeElapsedMs); return; }
            if (BuildConfig.TELEMETRY_QA) return;
            if (sessionId == null) return;
            setForeground(false);
            if (nativeElapsedMs > 0 && nativeElapsedMs <= MAX_SECONDS * 1000L)
                engineSeconds = Math.max(engineSeconds, (int) ((nativeElapsedMs + 999L) / 1000L));
            JSONObject report = packet("end");
            try {
                report.put("result", result).put("seconds", Math.min(MAX_SECONDS, (elapsedMs + 999L) / 1000L));
                if (engineSeconds > 0) report.put("engineSeconds", engineSeconds);
                if (participants != null) report.put("participants", participants);
                enqueue(context, outboxKey, "end", report);
            } catch (JSONException ignored) {
                Log.w(TAG, "Could not encode match summary");
            } finally {
                sessionId = null;
                mode = null;
                participants = null;
            }
        }

        void leave(long nativeElapsedMs) { finish("left", nativeElapsedMs); }

        private JSONObject packet(String phase) {
            try {
                return new JSONObject().put("schema", 2).put("sessionId", sessionId).put("phase", phase)
                        .put("mode", mode).put("map", map).put("difficulty", difficulty)
                        .put("resumed", resumed).put("mapHash", mapHash).put("appVersion", BuildConfig.VERSION_NAME)
                        .put("distribution", BuildConfig.PLAY_STORE_BUILD ? "play" : "direct");
            } catch (JSONException impossible) {
                throw new IllegalStateException(impossible);
            }
        }
    }

    private static boolean validMapHash(String value) {
        return value != null && value.matches("[a-f0-9]{64}");
    }

    private static SharedPreferences outbox(Context context) {
        return context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE);
    }

    private static JSONObject read(SharedPreferences preferences, String key) {
        try { return new JSONObject(preferences.getString(key, "{}")); }
        catch (JSONException ignored) { return new JSONObject(); }
    }

    private static void enqueue(Context context, String key, String field, JSONObject payload) {
        synchronized (LOCK) {
            SharedPreferences preferences = outbox(context);
            JSONObject record = read(preferences, key);
            try {
                record.put(field, payload);
                preferences.edit().putString(key, record.toString()).apply();
            } catch (JSONException impossible) {
                throw new IllegalStateException(impossible);
            }
        }
        schedule(context, 0);
    }

    private static void schedule(Context context, int delaySeconds) {
        synchronized (LOCK) {
            if (scheduled) return;
            scheduled = true;
        }
        WORKER.schedule(() -> drain(context), delaySeconds, TimeUnit.SECONDS);
    }

    private static void drain(Context context) {
        SharedPreferences preferences = outbox(context);
        while (true) {
            Pending pending;
            synchronized (LOCK) {
                pending = next(preferences);
                if (pending == null) {
                    scheduled = false;
                    retrySeconds = 2;
                    return;
                }
            }
            if (pending.legacy && !reserveLegacyAttempt(preferences, pending)) {
                WORKER.schedule(() -> drain(context), 2, TimeUnit.SECONDS);
                return;
            }
            Delivery result = deliver(pending);
            synchronized (LOCK) {
                JSONObject latest = read(preferences, pending.key);
                latest.remove("legacyAttempt");
                if (result == Delivery.RETRY) {
                    if (pending.legacy) preferences.edit().putString(pending.key, latest.toString()).apply();
                    int delay = retrySeconds;
                    retrySeconds = Math.min(retrySeconds * 2, 120);
                    WORKER.schedule(() -> drain(context), delay, TimeUnit.SECONDS);
                    return;
                }
                retrySeconds = 2;
                if (latest.length() == 0) continue;
                try {
                    if (result == Delivery.USE_LEGACY) {
                        latest.put("transport", "legacy");
                    } else {
                        if (result == Delivery.ACCEPTED && !pending.legacy) latest.put("transport", "v2");
                        latest.remove(pending.field);
                    }
                    if (!latest.has("begin") && !latest.has("end") && "end".equals(pending.field)) {
                        preferences.edit().remove(pending.key).apply();
                    } else {
                        preferences.edit().putString(pending.key, latest.toString()).apply();
                    }
                } catch (JSONException impossible) {
                    throw new IllegalStateException(impossible);
                }
            }
        }
    }

    private static boolean reserveLegacyAttempt(SharedPreferences preferences, Pending pending) {
        synchronized (LOCK) {
            JSONObject record = read(preferences, pending.key);
            try {
                record.put("legacyAttempt", pending.field);
                // A process crash after a legacy write must not send that phase twice.
                if (preferences.edit().putString(pending.key, record.toString()).commit()) return true;
                record.remove("legacyAttempt");
                preferences.edit().putString(pending.key, record.toString()).apply();
                return false;
            } catch (JSONException impossible) {
                throw new IllegalStateException(impossible);
            }
        }
    }

    private static Pending next(SharedPreferences preferences) {
        List<String> keys = new ArrayList<>(preferences.getAll().keySet());
        keys.sort(Comparator.naturalOrder());
        long cutoff = System.currentTimeMillis() - MAX_AGE_MS;
        int excess = Math.max(0, keys.size() - MAX_PENDING);
        Pending next = null;
        SharedPreferences.Editor expired = preferences.edit();
        boolean removed = false;
        for (String key : keys) {
            if (createdAt(key) < cutoff || excess > 0) {
                expired.remove(key);
                excess--;
                removed = true;
            } else if (next == null) {
                JSONObject record = read(preferences, key);
                String attempted = record.optString("legacyAttempt");
                if (!attempted.isEmpty()) {
                    record.remove(attempted);
                    record.remove("legacyAttempt");
                    if ("end".equals(attempted)) expired.remove(key);
                    else expired.putString(key, record.toString());
                    removed = true;
                }
                String field = record.has("begin") ? "begin" : "end";
                JSONObject payload = record.optJSONObject(field);
                if (payload != null)
                    next = new Pending(key, field, payload, record.optString("transport"));
            }
        }
        if (removed) expired.apply();
        return next;
    }

    private static long createdAt(String key) {
        int separator = key.indexOf('/');
        if (separator <= 0) return 0;
        try { return Long.parseLong(key.substring(0, separator)); }
        catch (NumberFormatException ignored) { return 0; }
    }

    private enum Delivery { ACCEPTED, RETRY, REJECTED, USE_LEGACY }

    private static final class Pending {
        final String key;
        final String field;
        final JSONObject payload;
        final String transport;
        final boolean legacy;

        Pending(String key, String field, JSONObject payload, String transport) {
            this.key = key;
            this.field = field;
            this.payload = payload;
            this.transport = transport;
            legacy = "legacy".equals(transport);
        }
    }

    private static Delivery deliver(Pending pending) {
        JSONObject payload = pending.payload;
        boolean begin = "begin".equals(pending.field);
        if (pending.legacy && ((begin && payload.optBoolean("resumed")) || (!begin && payload.optInt("seconds") <= 0)))
            return Delivery.ACCEPTED;
        HttpsURLConnection request = null;
        boolean writing = false;
        try {
            String contentType = "application/json";
            String body;
            if (!pending.legacy) {
                body = payload.toString();
            } else if (begin) {
                body = payload.getString("mode");
                contentType = "text/plain";
            } else {
                body = new JSONObject().put("mode", payload.getString("mode")).put("map", payload.getString("map"))
                        .put("difficulty", payload.getString("difficulty")).put("seconds", payload.getInt("seconds"))
                        .put("result", "left".equals(payload.getString("result")) ? "left" : "finished").toString();
            }
            byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
            request = (HttpsURLConnection) new URL(ENDPOINT).openConnection();
            request.setInstanceFollowRedirects(false);
            request.setConnectTimeout(TIMEOUT_MS);
            request.setReadTimeout(TIMEOUT_MS);
            request.setRequestMethod("POST");
            request.setDoOutput(true);
            request.setUseCaches(false);
            request.setRequestProperty("User-Agent", TAG);
            request.setRequestProperty("Content-Type", contentType);
            request.setFixedLengthStreamingMode(bytes.length);
            try (OutputStream output = request.getOutputStream()) {
                writing = true;
                output.write(bytes);
            }
            int status = request.getResponseCode();
            if (status == 204) return Delivery.ACCEPTED;
            if (status == 400 && pending.transport.isEmpty()) return Delivery.USE_LEGACY;
            if (!pending.legacy && (status == 429 || status >= 500)) return Delivery.RETRY;
            Log.w(TAG, "Match stats response HTTP " + status);
            return Delivery.REJECTED;
        } catch (IOException ignored) {
            // Legacy requests cannot be retried after bytes might have reached the server.
            return pending.legacy && writing ? Delivery.REJECTED : Delivery.RETRY;
        } catch (JSONException ignored) {
            return Delivery.REJECTED;
        } finally {
            if (request != null) request.disconnect();
        }
    }
}
