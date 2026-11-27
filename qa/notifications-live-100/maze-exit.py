import sys,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,cwqa as c,fastqa as f
c.tap('Menu');f.wait("!document.getElementById('cw-menu').hidden");c.tap('Return to main menu');q.ui.tap('Return');q.ui.wait('SELECT MISSION');q.ui.tap('Back to previous page');q.ui.wait('Home, Warzone');q.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id','stop','--ez','stop','true');print(q.adb('install','-r',str(q.O/'probe/wheel-probe-signed.apk')).decode())
