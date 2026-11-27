from pathlib import Path
R=Path.cwd();J=R/'app/src/main/java/com/rbabbit/blocknight/warzone';q=R/'qa/maze-voice-09993'
p=R/'app/src/main/assets/warzone/maze-campaign.json';p.write_bytes((q/'edited-mission-text.json').read_bytes())
p=J/'MazeEscortCampaign.java';s=p.read_text();assert 'String narrationText()' not in s;s=s.replace('  String summary(int mission)', '  String narrationText() { return missions.toString(); }\n  String summary(int mission)');p.write_text(s)
p=J/'MainActivity.java';s=p.read_text();s=s.replace('  private MazeEscortCampaign mazeEscortCampaign;', '  private MazeEscortCampaign mazeEscortCampaign;\n  private MazeNarrationPlayer mazeNarration;')
s=s.replace('  private void launchGame(BattleLaunchSpec launch) {','  private void launchGame(BattleLaunchSpec launch) {\n    if (mazeNarration != null) mazeNarration.endSession();')
s=s.replace('"warzone-touch-controls.js", "warzone/world-build.js",', '"warzone-touch-controls.js", "warzone/world-build.js",')
needle='      byte[] buffer = new byte[8192];\n      if (isQuickTowersBattle())'
assert needle in s;s=s.replace(needle,'      byte[] buffer = new byte[8192];\n      if (isMazeEscortBattle() && mazeEscortCampaign != null) {\n        output.write(("window.__mazeMissionText=" + mazeEscortCampaign.narrationText() + ";\\n").getBytes(StandardCharsets.UTF_8));\n      }\n      if (isQuickTowersBattle())',1)
s=s.replace('  public final class EngineBridge {','''  private void playMazeVoice(String kind, String text) {
    if (!isMazeEscortBattle() || battleSession.isEmpty() || battleLaunch == null) return;
    try {
      if (mazeNarration == null) mazeNarration = new MazeNarrationPlayer(this);
      mazeNarration.session(battleSession);
      mazeNarration.activityPaused(!activityResumed);
      mazeNarration.dialogPaused(mainMenuDialog != null);
      mazeNarration.speak(battleLaunch.escortMission, kind, text);
    } catch (Exception error) { Log.w(TAG, "Maze narration unavailable", error); }
  }

  public final class EngineBridge {
    @JavascriptInterface
    public void mazeVoice(String session, int mission, String kind, String text) {
      if (kind == null || text == null || kind.length() > 20 || text.length() > 2048) return;
      runOnUiThread(() -> {
        if (session == null || !session.equals(battleSession) || !isMazeEscortBattle()
            || battleLaunch == null || mission != battleLaunch.escortMission
            || isFinishing() || isDestroyed() || loadingOverlay != null) return;
        playMazeVoice(kind, text);
      });
    }
''',1)
s=s.replace('  private void returnToMainMenu() {','  private void returnToMainMenu() {\n    if (mazeNarration != null) mazeNarration.endSession();')
# Pause only the actual native Return confirmation, preserving its listeners.
a=s.index('  private void showMainMenuDialog(');b=s.index('  private void returnToMainMenu()',a);part=s[a:b];part=part.replace('    dialog.show();','    if (mazeNarration != null) mazeNarration.dialogPaused(true);\n    dialog.show();',1);part=part.replace('      if (mainMenuDialog == dialog) mainMenuDialog = null;','      if (mainMenuDialog == dialog) mainMenuDialog = null;\n      if (mazeNarration != null && !mainMenuReturnPending) mazeNarration.dialogPaused(false);',1);s=s[:a]+part+s[b:]
needle='      showCombatHud();\n      hideLoadingPanel();\n      webView.requestFocus();\n      return;';assert needle in s;s=s.replace(needle,'      showCombatHud();\n      hideLoadingPanel();\n      if (isMazeEscortBattle()) playMazeVoice("briefing", "");\n      webView.requestFocus();\n      return;',1)
s=s.replace('  protected void onPause() {','  protected void onPause() {\n    if (mazeNarration != null) mazeNarration.activityPaused(true);',1)
s=s.replace('    activityResumed = true;','    activityResumed = true;\n    if (mazeNarration != null) mazeNarration.activityPaused(false);',1)
s=s.replace('  protected void onDestroy() {','  protected void onDestroy() {\n    if (mazeNarration != null) mazeNarration.close();',1);p.write_text(s)
p=R/'app/build.gradle.kts';s=p.read_text().replace('95_000_192','95_000_193').replace('0.99.92','0.99.93').replace('listOf("wasm", "data")','listOf("wasm", "data", "ogg")');p.write_text(s)
