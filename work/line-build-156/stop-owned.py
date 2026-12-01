from pathlib import Path
import subprocess,time,json
q=Path('work/line-build-156');adb='C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe'
try:
 print(subprocess.run([adb,'-s','emulator-5562','emu','kill'],timeout=10,capture_output=True,text=True).stdout)
except subprocess.TimeoutExpired:print('Guest restart hung; console stop requested')
