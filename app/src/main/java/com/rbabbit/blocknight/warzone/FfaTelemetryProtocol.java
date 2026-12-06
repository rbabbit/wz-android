package com.rbabbit.blocknight.warzone;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import org.json.JSONObject;

/** Immutable wire bytes and channel-bound commit receipts for fresh FFA runs. */
final class FfaTelemetryProtocol {
    static final int MAX_BODY_BYTES = 128 * 1024;
    private FfaTelemetryProtocol() {}

    static byte[] encode(JSONObject body) { return body.toString().getBytes(StandardCharsets.UTF_8); }

    static String sha256(byte[] body) {
        try {
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(body);
            StringBuilder value = new StringBuilder(64);
            for (byte b : hash) value.append(String.format(java.util.Locale.ROOT, "%02x", b & 255));
            return value.toString();
        } catch (java.security.NoSuchAlgorithmException impossible) { throw new AssertionError(impossible); }
    }

    static boolean matchesReceipt(byte[] body, String digest, int status, String response) {
        if (status != 200 && status != 201 || !sha256(body).equals(digest)) return false;
        try {
            JSONObject sent = new JSONObject(new String(body, StandardCharsets.UTF_8));
            JSONObject ack = new JSONObject(response);
            if (ack.optInt("schema") != 3 || !FfaTelemetryChannel.environment().equals(ack.optString("env"))
                    || !Boolean.TRUE.equals(ack.opt("committed")) || !digest.equals(ack.optString("bodySha256"))) return false;
            for (String key : new String[]{"eventId", "gameId", "segmentId", "type"})
                if (!sent.getString(key).equals(ack.optString(key))) return false;
            return sent.getLong("seq") == ack.optLong("seq", -1)
                    && (status == 201 && "stored".equals(ack.optString("disposition"))
                    || status == 200 && "already_stored".equals(ack.optString("disposition")));
        } catch (Exception invalid) { return false; }
    }
}
