package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.List;

final class QuickTowersProgress {
  static final int LEVELS_PER_MAP = 10;
  static final List<String> MAPS = List.of("beginner", "simplee01", "simplee02", "simplee03",
      "simplee07", "simplem01", "simplem07", "simplem11", "simpleh02", "simpleh05");
  static final int LAST_LEVEL = MAPS.size() * LEVELS_PER_MAP;
  private static final String COMPLETED = "completed_level";

  private final SharedPreferences progress;

  QuickTowersProgress(Context context) {
    progress = context.getSharedPreferences("quick_towers_progress", Context.MODE_PRIVATE);
  }

  static String mapForLevel(int level) {
    if (level < 1 || level > LAST_LEVEL) throw new IllegalArgumentException("Invalid Quick Game level");
    return MAPS.get((level - 1) / LEVELS_PER_MAP);
  }

  int completedLevel() {
    return Math.max(0, Math.min(LAST_LEVEL, progress.getInt(COMPLETED, 0)));
  }

  int nextLevel() { return Math.min(LAST_LEVEL, completedLevel() + 1); }

  static int firstLevel(String map) {
    int index = MAPS.indexOf(map);
    if (index < 0) throw new IllegalArgumentException("Invalid Quick Game map");
    return index * LEVELS_PER_MAP + 1;
  }

  static int wavesForMap(String map) {
    return 10 + (firstLevel(map) - 1) / LEVELS_PER_MAP * 5;
  }

  boolean isMapPermanentlyUnlocked(String map) {
    return completedLevel() >= firstLevel(map) - 1;
  }

  boolean canPlayLevel(int level) {
    return level >= 1 && level <= nextLevel();
  }

  int defaultLevelForMap(String map) {
    int first = firstLevel(map), next = completedLevel() + 1;
    if (next < first) return 0;
    return next < first + LEVELS_PER_MAP ? next : first;
  }

  boolean complete(int level) {
    int completed = completedLevel();
    return level == completed + 1 && setCompletedLevel(level);
  }

  boolean setCompletedLevel(int level) {
    return level >= 0 && level <= LAST_LEVEL && progress.edit().putInt(COMPLETED, level).commit();
  }
}
