import check97 as q
q.ui.tap('Back to previous page');q.ui.wait('In-game UI');q.adb('shell','am','broadcast','-a','com.rbabbit.commandwheelprobe09997.EVAL','-p','com.rbabbit.warzonetowers.lab','--es','id','stop','--ez','stop','true');print('Ready for next candidate')
