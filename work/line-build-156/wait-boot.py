import subprocess,time
adb='C:/Users/punke/AppData/Local/Android/Sdk/platform-tools/adb.exe'
end=time.monotonic()+90
while time.monotonic()<end:
 try:
  r=subprocess.run([adb,'-s','emulator-5562','shell','getprop','sys.boot_completed'],timeout=4,capture_output=True)
  if r.stdout.strip()==b'1':print('Owned emulator boot completed');break
 except subprocess.TimeoutExpired:pass
 time.sleep(.5)
else:raise RuntimeError('Owned emulator boot did not complete')
