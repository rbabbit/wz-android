import check94 as q,time
print(q.adb('shell','pm','uninstall','-k','com.rbabbit.warzonetowers.lab').decode(),flush=True)
q.adb('reboot');q.adb('wait-for-device',timeout=45)
end=time.monotonic()+60
while q.adb('shell','getprop','sys.boot_completed').strip()!=b'1':
 if time.monotonic()>end:raise RuntimeError('Boot timeout')
 time.sleep(1)
print(q.adb('shell','df','-h','/data').decode(),flush=True)
