package com.rbabbit.blocknight.warzone;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;

/** Shared by single-player and multiplayer; explicit player choices remain saved. */
final class InGameUiSettings {
    static boolean commandWheel(Context context) {
        return "command-wheel".equals(context.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE).getString("style", "command-wheel"));
    }
    static void setCommandWheel(Context context, boolean enabled) {
        context.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE).edit()
                .putString("style", enabled ? "command-wheel" : "original").apply();
    }
    static void show(Activity activity) {
        AlertDialog dialog = new AlertDialog.Builder(activity)
                .setTitle("In-game UI")
                .setSingleChoiceItems(new String[]{GameLanguage.text("Original UI"), GameLanguage.text("Command Wheel")}, commandWheel(activity) ? 1 : 0,
                        (view, which) -> setCommandWheel(activity, which == 1))
                .setPositiveButton(GameLanguage.text("Back"), null).create();
        dialog.show();
        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(WarTable.paper(activity));
            WarTable.style(dialog.getWindow().getDecorView());
            dialog.getListView().post(() -> WarTable.style(dialog.getWindow().getDecorView()));
        }
    }
    private InGameUiSettings() {}
}
