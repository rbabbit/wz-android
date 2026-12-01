from pathlib import Path
import json,time
import qa
Q=Path(__file__).resolve().parent;rows=[]
for iteration in range(2):
 if qa.evaluate('__blockNightResearch.report().open'):qa.tap('.cw-inline-close')
 qa.wait('!__blockNightResearch.report().open')
 qa.evaluate('__warzoneCommands.open("design")');qa.wait('!!parent.document.querySelector("#wt-design-name-button")')
 qa.tap('#wt-design-name-button',True);qa.wait('!!parent.document.querySelector("#wt-design-rename:not([hidden])")')
 ime=qa.adb('shell','dumpsys','input_method').decode(errors='replace')
 rows.append({'round':iteration+1,'keyboard':[line.strip()for line in ime.splitlines()if'mInputShown='in line or'mIsInputViewShown='in line]})
 qa.capture('r4-keyboard-'+str(iteration+1))
 qa.adb('shell','input','keyevent','4');time.sleep(.25)
 if qa.evaluate('!!parent.document.querySelector("#wt-design-rename:not([hidden])")'):qa.adb('shell','input','keyevent','4')
 qa.evaluate('(()=>{__warzoneCommands.close();return __blockNightResearch.open()})()');qa.wait('__blockNightResearch.report().open')
 rows[-1]['returned']=qa.evaluate('({open:__blockNightResearch.report().open,rows:document.querySelectorAll(".bn-tech-row").length,error:window.__blockNightLastWindowError})')
 qa.tap('[data-lab="1"]');qa.wait('__blockNightResearch.report().activeLab===1')
 qa.capture('r4-keyboard-return-'+str(iteration+1))
 qa.tap('.cw-inline-close');qa.wait('!__blockNightResearch.report().open')
 qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen')
 qa.tap('#wt-build-sidebar .cw-inline-close',True);qa.wait('!__warzoneCommands.report().buildOpen')
 qa.evaluate('__warzoneCommands.open("build")');qa.wait('__warzoneCommands.report().buildOpen')
 qa.capture('r4-build-'+str(iteration+1));qa.tap('#wt-build-sidebar .cw-inline-close',True)
 qa.evaluate('__warzoneCommands.open("factory")');qa.wait('!!parent.document.querySelector("#wt-command-pages .cw-inline-close")')
 qa.capture('r4-manufacturing-'+str(iteration+1));qa.tap('#wt-command-pages .cw-inline-close',True)
 rows[-1]['battlefield']=qa.evaluate('({page:__warzoneCommands.report().page,build:__warzoneCommands.report().buildOpen,canvasRestored:__blockNightResearch.report().canvasRestored})')
 (Q/'returns.json').write_text(json.dumps(rows,indent=2))
print('Two observed keyboard/Research/Build-close-Build/Manufacturing returns.',flush=True)
