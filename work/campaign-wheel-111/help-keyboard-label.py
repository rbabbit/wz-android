from qa111 import *
ui.tap('Find research or help');ui.adb('shell','input','text','build');shot('delivery-help-keyboard')
print('KEYBOARD',ui.adb('shell','dumpsys','input_method').decode().find('mInputShown=true')>=0,flush=True)
ui.back();print('Help after Back',state()['help'],flush=True)
