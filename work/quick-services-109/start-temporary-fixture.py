from pathlib import Path
import subprocess,time
sdk=Path('C:/Users/punke/AppData/Local/Android/Sdk');q=Path('work/quick-services-109').resolve();avd=Path('C:/Users/punke/.android/avd/Warzone_Help_QA_220604.avd');adb=sdk/'platform-tools/adb.exe'
subprocess.run([str(adb),'-s','emulator-5562','emu','kill'],capture_output=True,timeout=15)
for i in range(30):
 if b'emulator-5562' not in subprocess.run([str(adb),'devices'],capture_output=True).stdout:break
 time.sleep(.5)
(avd/'config.ini').write_bytes((q/'emulator-config-before.ini').read_bytes())
data=q/'temporary-userdata.img';assert not data.exists()
log=(q/'emulator-clean.log').open('wb')
subprocess.Popen([str(sdk/'emulator/emulator.exe'),'-avd','Warzone_Help_QA_220604','-port','5562','-data',str(data),'-no-window','-no-audio','-no-snapshot-load','-no-snapshot-save','-gpu','swiftshader_indirect','-memory','4096'],stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
print('Owned5562 booting with temporary clean data; original data untouched.',flush=True)
