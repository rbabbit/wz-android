package com.rbabbit.blocknight.warzone;

import android.content.Context;

/** Defence models only; production, research and resource structures stay native-sized. */
final class StructureVisualSettings {
    static int scale(Context c) {
        return Math.max(1, Math.min(3, c.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE)
                .getInt("defence_visual_scale", 2)));
    }
    static void setScale(Context c, int value) {
        c.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE).edit()
                .putInt("defence_visual_scale", Math.max(1, Math.min(3, value))).apply();
    }
    private StructureVisualSettings() {}
}
