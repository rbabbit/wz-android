from pathlib import Path
R=Path.cwd();Q=R/'work/maze-intelligence-123'
s=(R/'work/mp-room-122/build122.py').read_text()
s=s.replace('Warzone-2100-Android-0.99.121-Home-Settings-Test.apk','Warzone-2100-Android-0.99.122-Multiplayer-Waiting-Room-Test.apk')
start=s.index('    files =');end=s.index('    command =',start);s=s[:start]+s[end:]
s=s.replace('Syntax parsed; retained signing identity matched. Compiling APK without tests/lint.','Retained signing identity matched. Building APK; no tests/lint or emulator run requested.')
(Q/'build123.py').write_text(s)
