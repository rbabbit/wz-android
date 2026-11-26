package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.SharedPreferences;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Maze Escort's mission catalogue and local progress. */
final class MazeEscortCampaign {
  private final SharedPreferences preferences;
  private final JSONArray missions;

  MazeEscortCampaign(Context context) throws IOException, JSONException {
    preferences = context.getSharedPreferences("maze_escort_campaign", Context.MODE_PRIVATE);
    try (InputStream input = context.getAssets().open("warzone/maze-campaign.json");
        ByteArrayOutputStream bytes = new ByteArrayOutputStream()) {
      byte[] buffer = new byte[4096];
      for (int count; (count = input.read(buffer)) != -1;) bytes.write(buffer, 0, count);
      missions = new JSONArray(new String(bytes.toByteArray(), StandardCharsets.UTF_8));
    }
    if (missions.length() != 15) throw new JSONException("Expected fifteen Maze Escort missions");
  }

  int count() { return missions.length(); }
  int completed() { return Math.max(0, Math.min(count(), preferences.getInt("completed", 0))); }
  int nextMission() { return Math.min(count(), completed() + 1); }
  boolean canPlay(int mission) { return mission >= 1 && mission <= nextMission(); }
  String title(int mission) { return entry(mission).optString("title"); }
  String narrationText() { return missions.toString(); }
  String summary(int mission) { return entry(mission).optString("summary"); }

  synchronized boolean recordWin(int mission) {
    if (!canPlay(mission)) return false;
    return mission <= completed() || preferences.edit().putInt("completed", mission).commit();
  }

  private JSONObject entry(int mission) { return missions.optJSONObject(mission - 1); }
}
