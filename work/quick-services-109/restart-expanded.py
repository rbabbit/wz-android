from pathlib import Path
import subprocess,shutil,time
avd=Path('C:/Users/punke/.android/avd/Warzone_Help_QA_220604.avd');sdk=Path('C:/Users/punke/AppData/Local/Android/Sdk');q=Path('work/quick-services-109');adb=sdk/'platform-tools/adb.exe'
subprocess.run([str(adb),'-s','emulator-5562','emu','kill'],capture_output=True,timeout=15)
for i in range(30):
 if b'emulator-5562' not in subprocess.run([str(adb),'devices'],capture_output=True).stdout:break
 time.sleep(.5)
disk=avd/'userdata-qemu.img.qcow2';backup=avd/'userdata-qemu.before-quick109.qcow2';assert not backup.exists();shutil.copyfile(disk,backup)
p=avd/'config.ini';s=p.read_text();p.write_text(s.replace('disk.dataPartition.size = 6442450944','disk.dataPartition.size = 12884901888'))
log=(q/'emulator-expanded-start.log').open('wb')
subprocess.Popen([str(sdk/'emulator/emulator.exe'),'-avd','Warzone_Help_QA_220604','-port','5562','-partition-size','12288','-no-window','-no-audio','-no-snapshot-load','-no-snapshot-save','-gpu','swiftshader_indirect','-memory','4096'],stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
print('Original disk backed up; emulator automatic partition growth requested.',flush=True)
