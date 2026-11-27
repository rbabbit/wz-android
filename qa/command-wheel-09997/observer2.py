import sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'war-table-09985'));import ui
print(ui.adb('shell','am','instrument','-w','com.rbabbit.commandwheelprobe09997/.WheelProbe',timeout=3300).decode(),flush=True)
