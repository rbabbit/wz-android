"""Apply the requested log-only startup/runtime error presentation to all launchers."""
from pathlib import Path
R=Path.cwd();assets=R/'app/src/main/assets'
for name in ['index.html','index-campaign.html','index-ffa.html','index-challenge.html','index-duel.html','index-survival.html']:
 path=assets/'warzone'/name;text=path.read_text()
 tag='    <script src="/warzone/ui/quiet-errors.js"></script>\n'
 if tag not in text:text=text.replace('  <head>\n','  <head>\n'+tag,1)
 start=text.index('    function wz_display_loading_error(errorStr) {');end=text.index('    function wz_display_update_available_refresh_needed()',start)
 text=text[:start]+'''    function wz_display_loading_error(errorStr) {
      window.WarzoneErrorPresentation.record('launch error', errorStr);
      document.getElementById('loading-game').style.display = 'none';
      document.getElementById('nav-options-button').disabled = false;
      statusElement.textContent = ''; statusElement.hidden = true;
      progressElement.hidden = true;
      wz_js_display_loading_indicator(0);
    }
    function wz_display_runtime_error(errorStr) {
      window.WarzoneErrorPresentation.record('runtime error', errorStr);
    }
'''+text[end:]
 text=text.replace("statusElement.innerHTML = 'Exception thrown, see JavaScript console';","statusElement.textContent = ''; statusElement.hidden = true;")
 path.write_text(text)
path=assets/'multiplayer/engine.html';text=path.read_text();text=text.replace('<body class="wt-towers-polished">','<script src="/warzone/ui/quiet-errors.js"></script>\n<body class="wt-towers-polished">',1);path.write_text(text)
