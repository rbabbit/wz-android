package com.rbabbit.blocknight.warzone;

import android.content.Context;

/** Local rendering preference. Never changes native unit or multiplayer stats. */
final class UnitVisualSettings {
    static int scale(Context context) {
        return Math.max(1, Math.min(3, context.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE)
                .getInt("unit_visual_scale", 2)));
    }
    static void setScale(Context context, int value) {
        context.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE).edit()
                .putInt("unit_visual_scale", Math.max(1, Math.min(3, value))).apply();
    }
    static boolean alwaysHealth(Context context) {
        return context.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE)
                .getBoolean("always_health_bars", false);
    }
    static void setAlwaysHealth(Context context, boolean value) {
        context.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE).edit()
                .putBoolean("always_health_bars", value).apply();
    }
    private UnitVisualSettings() {}
}
