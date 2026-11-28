from pathlib import Path
import subprocess,shutil,time,json
q=Path('work/quick-services-109');avd=Path('C:/Users/punke/.android/avd/Warzone_Help_QA_220604.avd');sdk=Path('C:/Users/punke/AppData/Local/Android/Sdk');adb=sdk/'platform-tools/adb.exe';emu=sdk/'emulator';disk=avd/'userdata-qemu.img.qcow2';raw=avd/'quick109-expanded.raw';new=avd/'quick109-expanded.qcow2';backup=avd/'userdata-qemu.before-quick109.qcow2'
def run(args,t=100):
 r=subprocess.run(list(map(str,args)),capture_output=True,timeout=t);print(r.stdout.decode(errors='replace')[-1000:],r.stderr.decode(errors='replace')[-1000:],flush=True);return r
assert shutil.disk_usage(avd).free>25*1024**3
assert not backup.exists() and not raw.exists() and not new.exists()
run([adb,'-s','emulator-5562','emu','kill'],15)
for i in range(30):
 p=run([adb,'devices'],5).stdout
 if b'emulator-5562' not in p:break
 time.sleep(.5)
shutil.copy2(avd/'config.ini',q/'emulator-config-before.ini')
run([emu/'qemu-img.exe','convert','-O','raw',disk,raw]).check_returncode()
run([emu/'qemu-img.exe','resize','-f','raw',raw,'12G']).check_returncode()
r=run([emu/'bin64/e2fsck.exe','-f','-p',raw]);assert r.returncode in (0,1),r.returncode
run([emu/'bin64/resize2fs.exe',raw]).check_returncode()
run([emu/'qemu-img.exe','convert','-f','raw','-O','qcow2',raw,new]).check_returncode()
# Verify every replacement stays within the explicitly named owned AVD.
assert disk.resolve().parent==avd.resolve() and new.resolve().parent==avd.resolve()
disk.rename(backup);new.rename(disk)
config=(avd/'config.ini').read_text().replace('disk.dataPartition.size = 6442450944','disk.dataPartition.size = 12884901888');(avd/'config.ini').write_text(config)
log=(q/'emulator.log').open('wb');subprocess.Popen([str(emu/'emulator.exe'),'-avd','Warzone_Help_QA_220604','-port','5562','-no-window','-no-audio','-no-snapshot-load','-no-snapshot-save','-gpu','swiftshader_indirect','-memory','4096'],stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
print('Expanded owned emulator disk; original preserved at '+str(backup),flush=True)
