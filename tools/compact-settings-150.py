from pathlib import Path
R=Path(__file__).resolve().parents[1];p=R/'app/src/main/java/com/rbabbit/blocknight/warzone/HomeSettingsDialog.java'
s=p.read_text();backup=R/'work/unit-controls-150/before'/p.relative_to(R);backup.parent.mkdir(parents=True,exist_ok=True)
if not backup.exists():backup.write_bytes(p.read_bytes())
s=s.replace('import android.widget.LinearLayout;','import android.widget.LinearLayout;\nimport android.widget.Button;')
s=s.replace('int pad = WarTable.dp(activity, 20);','int pad = WarTable.dp(activity, 14);').replace('content.setPadding(pad, 0, pad, WarTable.dp(activity, 8));','content.setPadding(pad, pad, pad, pad);')
s=s.replace('toggle.setTextSize(20);','toggle.setTextSize(18);').replace('toggle.setMinHeight(WarTable.dp(activity, 52));','toggle.setMinHeight(WarTable.dp(activity, 44));')
s=s.replace('content.addView(toggle, new LinearLayout.LayoutParams(-1, -2));','''LinearLayout musicRow = new LinearLayout(activity);
        musicRow.setGravity(android.view.Gravity.CENTER_VERTICAL);
        musicRow.addView(toggle, new LinearLayout.LayoutParams(0, -2, 1));
        Button close = new Button(activity);
        close.setText("×"); close.setTextSize(22);
        close.setContentDescription(GameLanguage.text("Close"));
        close.setMinWidth(0); close.setMinimumWidth(0);
        LinearLayout.LayoutParams closeSize = new LinearLayout.LayoutParams(WarTable.dp(activity, 44), WarTable.dp(activity, 44));
        closeSize.leftMargin = WarTable.dp(activity, 12);
        musicRow.addView(close, closeSize);
        content.addView(musicRow);''')
s=s.replace('rule.topMargin = WarTable.dp(activity, 8);','rule.topMargin = WarTable.dp(activity, 4);').replace('rule.bottomMargin = WarTable.dp(activity, 12);','rule.bottomMargin = WarTable.dp(activity, 4);')
s=s.replace('"IN-GAME UI"','"Interface"').replace('heading.setTextSize(18);','heading.setTextSize(16);')
s=s.replace('choices.setOrientation(RadioGroup.VERTICAL);','choices.setOrientation(RadioGroup.HORIZONTAL);')
s=s.replace('choices.addView(option, new RadioGroup.LayoutParams(-1, -2));','''option.setButtonDrawable(null);
            option.setGravity(android.view.Gravity.CENTER);
            choices.addView(option, new RadioGroup.LayoutParams(0, -2, 1));''')
s=s.replace('''choices.setOnCheckedChangeListener((group, id) ->
                InGameUiSettings.setCommandWheel(activity, group.indexOfChild(group.findViewById(id)) == 1));''','''choices.setOnCheckedChangeListener((group, id) -> {
            InGameUiSettings.setCommandWheel(activity, group.indexOfChild(group.findViewById(id)) == 1);
            paintChoices(activity, choices);
        });
        paintChoices(activity, choices);''')
s=s.replace('unitHeading.setTextSize(18);','unitHeading.setTextSize(16);').replace('unitHeading.setPadding(0, WarTable.dp(activity, 16), 0, WarTable.dp(activity, 4));','unitHeading.setPadding(0, WarTable.dp(activity, 6), 0, 0);')
s=s.replace('sizes.addView(option, new RadioGroup.LayoutParams(0, -2, 1));','''option.setButtonDrawable(null);
            option.setGravity(android.view.Gravity.CENTER);
            sizes.addView(option, new RadioGroup.LayoutParams(0, -2, 1));''')
s=s.replace('''sizes.setOnCheckedChangeListener((group, id) ->
                UnitVisualSettings.setScale(activity, group.indexOfChild(group.findViewById(id)) + 1));''','''sizes.setOnCheckedChangeListener((group, id) -> {
            UnitVisualSettings.setScale(activity, group.indexOfChild(group.findViewById(id)) + 1);
            paintChoices(activity, sizes);
        });
        paintChoices(activity, sizes);''')
a=s.index('        Switch health =');b=s.index('        dialog.show();',a)
s=s[:a]+'''        LinearLayout footer = new LinearLayout(activity);
        Button games = new Button(activity);
        games.setText(GameLanguage.text("Play Games"));
        games.setTextSize(16); games.setAllCaps(false);
        footer.addView(games, new LinearLayout.LayoutParams(0, WarTable.dp(activity, 44), 1));
        Button supporter = new Button(activity);
        supporter.setText(GameLanguage.text("Supporter Pack"));
        supporter.setTextSize(16); supporter.setAllCaps(false);
        if (supporterPack != null) {
            LinearLayout.LayoutParams size = new LinearLayout.LayoutParams(0, WarTable.dp(activity, 44), 1);
            size.leftMargin = WarTable.dp(activity, 8); footer.addView(supporter, size);
        }
        content.addView(footer);
        ScrollView scroll = new ScrollView(activity);
        scroll.addView(content);
        AlertDialog dialog = new AlertDialog.Builder(activity).setView(scroll).create();
        close.setOnClickListener(v -> dialog.dismiss());
        games.setOnClickListener(v -> { dialog.dismiss(); playGames.run(); });
        supporter.setOnClickListener(v -> { dialog.dismiss(); if(supporterPack != null) supporterPack.run(); });
'''+s[b:]
s=s.replace('dialog.getWindow().setBackgroundDrawable(WarTable.paper(activity));','''dialog.getWindow().setBackgroundDrawable(WarTable.paper(activity));
            int width = Math.min(WarTable.dp(activity, 600), activity.getResources().getDisplayMetrics().widthPixels - pad * 2);
            dialog.getWindow().setLayout(width, android.view.ViewGroup.LayoutParams.WRAP_CONTENT);''')
s=s.replace('    private HomeSettingsDialog() {}','''    private static void paintChoices(Activity activity, RadioGroup group) {
        for(int i=0;i<group.getChildCount();i++) {
            RadioButton option=(RadioButton)group.getChildAt(i);
            option.setBackground(WarTable.row(activity,option.isChecked()));
        }
    }
    private HomeSettingsDialog() {}''')
p.write_text(s,encoding='utf-8',newline='\n')
g=R/'app/build.gradle.kts';s=g.read_text().replace('95_000_258','95_000_259').replace('0.99.149-campaign-mp-test','0.99.150-unit-controls-test');g.write_text(s,encoding='utf-8',newline='\n')
