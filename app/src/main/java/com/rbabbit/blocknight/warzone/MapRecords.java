package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.SharedPreferences;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.Locale;

/** Local map records and grants, keyed by stable mode and map identity. */
final class MapRecords {
    private final SharedPreferences data;

    MapRecords(Context context) {
        data = context.getSharedPreferences("warzone_map_records", Context.MODE_PRIVATE);
    }

    static String today() {
        return LocalDate.now(ZoneOffset.UTC).toString();
    }

    private static String key(String mode, String map) {
        return mode + "." + map + ".";
    }

    boolean canStart(String mode, String map, boolean unlocked) {
        return !BuildConfig.MONETISATION_ENABLED || unlocked
                || data.getInt(key(mode, map) + "wins", 0) > 0
                || today().equals(data.getString(key(mode, map) + "adDay", ""));
    }

    boolean grantToday(String mode, String map) {
        return data.edit().putString(key(mode, map) + "adDay", today()).commit();
    }

    synchronized void recordWave(String mode, String map, int wave) {
        String slot = key(mode, map) + "wave";
        if (wave > data.getInt(slot, 0)) data.edit().putInt(slot, wave).apply();
    }

    String waveSummary(String mode, String map, int total) {
        int wave = data.getInt(key(mode, map) + "wave", 0);
        return wave > 0 ? "Best: " + Math.min(total, wave) + " / " + total + " waves" : "No wave record yet";
    }

    synchronized void recordWin(String mode, String map, String runId, long elapsedMs) {
        recordWin(mode, map, "", runId, elapsedMs);
    }

    synchronized void recordWin(String mode, String map, String difficulty, String runId, long elapsedMs) {
        if (runId.isEmpty()) return;
        String prefix = key(mode, map);
        String counted = prefix + "win." + runId;
        if (data.contains(counted)) return;
        SharedPreferences.Editor edit = data.edit()
                .putBoolean(counted, true)
                .putInt(prefix + "wins", data.getInt(prefix + "wins", 0) + 1);
        String slot = timeKey(mode, map, difficulty);
        long best = data.getLong(slot, 0);
        if (elapsedMs > 0 && (best == 0 || elapsedMs < best)) edit.putLong(slot, elapsedMs);
        edit.apply();
    }

    synchronized void recordSurvival(String map, String difficulty, long elapsedMs) {
        String slot = timeKey("survival", map, difficulty);
        if (elapsedMs > data.getLong(slot, 0)) data.edit().putLong(slot, elapsedMs).apply();
    }

    private static String timeKey(String mode, String map, String difficulty) {
        return key(mode, map) + (difficulty.isEmpty() ? "" : difficulty.toLowerCase(Locale.ROOT) + ".") + "bestMs";
    }

    String bestTime(String mode, String map, String difficulty) {
        long elapsed = data.getLong(timeKey(mode, map, difficulty), 0);
        return elapsed > 0 ? duration(elapsed) : "No time yet";
    }

    String wins(String mode, String map) {
        return ""; // Counts are retained for progression/access, not displayed.
    }

    String winSummary(String mode, String map) {
        long elapsed = data.getLong(timeKey(mode, map, ""), 0);
        return wins(mode, map) + (elapsed > 0 ? " · Fastest win: " + duration(elapsed) : "");
    }

    private static String duration(long elapsed) {
        long seconds = Math.max(1, elapsed / 1000);
        return seconds / 60 + "m " + seconds % 60 + "s";
    }
}
