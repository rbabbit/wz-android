package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.util.TypedValue;
import android.view.Gravity;
import android.widget.TextView;

/** Shared labels and actions for the native map pickers. */
final class MapMenu {
    private MapMenu() { }

    static String waves(Context context, String mode, String map, int total) {
        return context instanceof MainActivity game ? game.mapRecords().waveSummary(mode, map, total) : "";
    }

    static String wins(Context context, String mode, String map) {
        return context instanceof MainActivity game ? game.mapRecords().wins(mode, map) : "";
    }

    static boolean locked(Context context, String mode, String map) {
        return context instanceof MainActivity game && !game.canStartMap(mode, map);
    }

    static boolean allow(Context context, String mode, String map) {
        return !(context instanceof MainActivity game) || game.allowMapStart(mode, map);
    }

    static TextView timeLabel(Context context) {
        TextView label = new TextView(context);
        label.setTextColor(TowersTheme.SECONDARY);
        label.setGravity(Gravity.END | Gravity.CENTER_VERTICAL);
        label.setIncludeFontPadding(false);
        label.setMaxLines(2);
        label.setAutoSizeTextTypeUniformWithConfiguration(9, 13, 1, TypedValue.COMPLEX_UNIT_SP);
        return label;
    }

    static void showTime(TextView label, String mode, String map, String difficulty) {
        if (label.getContext() instanceof MainActivity game) {
            String title = "survival".equals(mode) ? "Longest survival" : "Best time";
            label.setText(title + "\n" + game.mapRecords().bestTime(mode, map, difficulty));
        }
    }

    static FfaSetupLayout.Box timeBox(FfaSetupLayout.Box facts, FfaSetupLayout.Box start, int gap) {
        return new FfaSetupLayout.Box(facts.left, start.top,
                Math.max(facts.left, start.left - gap), start.bottom);
    }
}
