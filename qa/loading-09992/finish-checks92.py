import check92 as q
q.ui.back();q.ui.wait('Return to',10);q.shot('survival-return');q.ui.tap('Return');q.ui.wait('60 waves',15);q.shot('survival-returned')
q.adb('shell','am','force-stop','com.rbabbit.warzonetowers.lab');q.adb('shell','wm','size','1080x2400');q.adb('shell','wm','density','320');q.adb('shell','wm','user-rotation','free','0');print('Restored original display overrides',flush=True)
