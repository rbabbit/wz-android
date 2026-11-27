from pathlib import Path
R=Path.cwd();J=R/'app/src/main/java/com/rbabbit/blocknight/warzone'
def edit(p,a,b):
 s=p.read_text();assert a in s,(p,a[:80]);p.write_text(s.replace(a,b,1))
edit(R/'app/build.gradle.kts','versionCode = 95_000_196','versionCode = 95_000_197');edit(R/'app/build.gradle.kts','versionName = "0.99.96"','versionName = "0.99.97"')
(J/'InGameUiSettings.java').write_text('''package com.rbabbit.blocknight.warzone;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;

/** Shared by single-player and multiplayer; original remains the initial choice. */
final class InGameUiSettings {
    static boolean commandWheel(Context context) {
        return "command-wheel".equals(context.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE).getString("style", "original"));
    }
    static void show(Activity activity) {
        AlertDialog dialog = new AlertDialog.Builder(activity)
                .setTitle("In-game UI")
                .setSingleChoiceItems(new String[]{"Original UI", "Command Wheel"}, commandWheel(activity) ? 1 : 0,
                        (view, which) -> activity.getSharedPreferences("in_game_ui", Context.MODE_PRIVATE).edit()
                                .putString("style", which == 1 ? "command-wheel" : "original").apply())
                .setPositiveButton("Back", null).create();
        dialog.show();
        if (dialog.getWindow() != null) {
            dialog.getWindow().setBackgroundDrawable(WarTable.paper(activity));
            WarTable.style(dialog.getWindow().getDecorView());
        }
    }
    private InGameUiSettings() {}
}
''')
edit(J/'GraphicsSetupView.java','default void settings() {}','default void settings() {}\n        default void inGameUi() {}')
edit(J/'MainActivity.java','public void updates() {','public void inGameUi() { InGameUiSettings.show(MainActivity.this); }\n              @Override\n              public void updates() {')
edit(J/'MainActivity.java','if(!window.WarzoneMusic?.closeMenu?.()) window.__towersHtml?.back();true','if(!window.WarzoneCommandWheel?.handleBack?.()&&!window.WarzoneMusic?.closeMenu?.()) window.__towersHtml?.back();true')
edit(J/'HomeModesView.java','footerViews=new View[6]','footerViews=new View[7]')
edit(J/'HomeModesView.java','for(View view:footerViews) footer.addView(view,new ViewGroup.LayoutParams(0,0));','''Button inGameUi=new Button(context);inGameUi.setText("In-game UI");inGameUi.setAllCaps(false);
        inGameUi.setContentDescription("In-game UI");inGameUi.setTypeface(WarTable.face(context));
        inGameUi.setTextColor(0xffefe3bc);inGameUi.setTextSize(14);inGameUi.setPadding(8,0,8,0);
        inGameUi.setMinWidth(0);inGameUi.setMinimumWidth(0);inGameUi.setMinHeight(0);inGameUi.setMinimumHeight(0);
        inGameUi.setAutoSizeTextTypeUniformWithConfiguration(11,16,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        inGameUi.setBackgroundTintList(null);inGameUi.setStateListAnimator(null);
        inGameUi.setBackground(new RippleDrawable(ColorStateList.valueOf(0x55ffb443),WarTable.footerPlate(context),null));
        inGameUi.setOnClickListener(view->actions.inGameUi());footerViews[6]=inGameUi;
        for(View view:footerViews) footer.addView(view,new ViewGroup.LayoutParams(0,0));''')
edit(J/'HomeLayout087.java','footer = new Box[6]','footer = new Box[7]')
edit(J/'HomeLayout087.java','197f/83,185f/82','197f/83,185f/82,2.6f')
edit(J/'HomeLayout087.java','int first=compact?row*3:0, count=compact?3:6;','int first=compact?(row==0?0:4):0, count=compact?(row==0?4:3):7;')
p=J/'BattleControls.java';edit(p,'private final String script;','private final String script;\n  private final String wheelScript;')
edit(p,'this.script = script;','''this.script = script;
    String optional = "";
    if (InGameUiSettings.commandWheel(context)) {
      try (InputStream input = context.getAssets().open("warzone/ui/command-wheel.js")) {
        optional = new String(input.readAllBytes(), StandardCharsets.UTF_8);
      } catch (IOException error) { Log.w("BattleControls", "Command Wheel could not load", error); }
    }
    wheelScript = optional;''')
edit(p,'evaluateHost.accept("window.androidBattleGeneration=" + generation + ";\\n" + script);','evaluateHost.accept("window.androidBattleGeneration=" + generation + ";\\n" + script + "\\n" + wheelScript);')
print('Native Home choice and isolated optional injection added')
