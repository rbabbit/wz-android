import check97 as q
q.ui.tap('Command Wheel');q.ui.tap('BACK');print(q.adb('shell','am','instrument','-w','com.rbabbit.commandwheelprobe09997/.WheelProbe',timeout=3500).decode(),flush=True)
