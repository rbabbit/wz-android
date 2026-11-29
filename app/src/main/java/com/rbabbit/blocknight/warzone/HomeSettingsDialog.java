package com.rbabbit.blocknight.warzone;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.res.ColorStateList;
import android.view.View;
import android.widget.LinearLayout;
import android.widget.RadioButton;
import android.widget.RadioGroup;
import android.widget.ScrollView;
import android.widget.Switch;
import android.widget.TextView;

/** Home settings only; mode destinations and their controls remain independent. */
final class HomeSettingsDialog {
    interface MusicChange { void changed(boolean enabled); }

    static void show(Activity activity, boolean musicEnabled, MusicChange music,
            Runnable playGames, Runnable supporterPack) {
        LinearLayout content = new LinearLayout(activity);
        content.setOrientation(LinearLayout.VERTICAL);
        int pad = WarTable.dp(activity, 20);
        content.setPadding(pad, 0, pad, WarTable.dp(activity, 8));

        Switch toggle = new Switch(activity);
        toggle.setText(GameLanguage.text("Music"));
        toggle.setTextSize(20);
        toggle.setMinHeight(WarTable.dp(activity, 52));
        toggle.setChecked(musicEnabled);
        toggle.setOnCheckedChangeListener((button, checked) -> music.changed(checked));
        toggle.setThumbTintList(new ColorStateList(new int[][]{
                {android.R.attr.state_checked}, {}}, new int[]{WarTable.ORANGE, 0xffa18b69}));
        content.addView(toggle, new LinearLayout.LayoutParams(-1, -2));

        View divider = new View(activity);
        divider.setBackgroundColor(0xffb99d73);
        LinearLayout.LayoutParams rule = new LinearLayout.LayoutParams(-1, WarTable.dp(activity, 1));
        rule.topMargin = WarTable.dp(activity, 8);
        rule.bottomMargin = WarTable.dp(activity, 12);
        content.addView(divider, rule);
        TextView heading = new TextView(activity);
        heading.setText(GameLanguage.text("IN-GAME UI"));
        heading.setTextSize(18);
        heading.setTag("wt-heading");
        content.addView(heading, new LinearLayout.LayoutParams(-1, -2));

        RadioGroup choices = new RadioGroup(activity);
        choices.setOrientation(RadioGroup.VERTICAL);
        String[] labels = {"Original UI", "Command Wheel"};
        int selected = InGameUiSettings.commandWheel(activity) ? 1 : 0;
        for (int i = 0; i < labels.length; i++) {
            RadioButton option = new RadioButton(activity);
            option.setId(View.generateViewId());
            option.setText(GameLanguage.text(labels[i]));
            option.setTextSize(18);
            option.setMinHeight(WarTable.dp(activity, 48));
            option.setButtonTintList(new ColorStateList(new int[][]{
                    {android.R.attr.state_checked}, {}}, new int[]{0xffbb650b, WarTable.INK}));
            choices.addView(option, new RadioGroup.LayoutParams(-1, -2));
            if (i == selected) choices.check(option.getId());
        }
        choices.setOnCheckedChangeListener((group, id) ->
                InGameUiSettings.setCommandWheel(activity, group.indexOfChild(group.findViewById(id)) == 1));
        content.addView(choices, new LinearLayout.LayoutParams(-1, -2));
        ScrollView scroll = new ScrollView(activity);
        scroll.addView(content);

        AlertDialog.Builder builder = new AlertDialog.Builder(activity)
                .setTitle(GameLanguage.text("SETTINGS")).setView(scroll)
                .setPositiveButton(GameLanguage.text("Back"), null)
                .setNeutralButton(GameLanguage.text("Play Games"), (dialog, which) -> playGames.run());
        if (supporterPack != null)
            builder.setNegativeButton(GameLanguage.text("Supporter Pack"), (dialog, which) -> supporterPack.run());
        AlertDialog dialog = builder.create();
        dialog.show();
        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(WarTable.paper(activity));
            WarTable.style(dialog.getWindow().getDecorView());
        }
    }
    private HomeSettingsDialog() {}
}
