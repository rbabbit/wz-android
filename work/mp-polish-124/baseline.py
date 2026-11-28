from pathlib import Path
import zipfile,json,datetime,hashlib,sys
R=Path.cwd();Q=R/'work/mp-polish-124'
files=['app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerLobbyView.java','app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerLobbyModel.java','app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/WarTableScene.java','app/src/main/assets/multiplayer/native-landing.js','app/src/main/assets/multiplayer/lobby-ui.js','app/src/main/assets/multiplayer/index.html','app/src/main/assets/multiplayer/room-ui.js','app/src/main/assets/multiplayer/room-ui.css','app/src/main/assets/warzone/ui/command-wheel.js','app/src/main/assets/warzone/ui/command-wheel.css','app/build.gradle.kts']
with zipfile.ZipFile(Q/'before-edit.zip','x',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(R/f,f)
(Q/'scope.json').write_text(json.dumps({'start':datetime.datetime.now(datetime.timezone.utc).isoformat(),'minimumTestMinutes':20,'files':files,'homeSHA':hashlib.sha256((R/'app/src/main/java/com/rbabbit/blocknight/warzone/HomeLayout087.java').read_bytes()).hexdigest()},indent=2))
sys.path.insert(0,str(R/'qa/war-table-09985'));import ui
ui.OUT=Q
print(ui.adb('shell','am','instrument','-w','com.rbabbit.commandwheelprobe09997/.WheelProbe') if False else ui.adb('shell','dumpsys','activity','activities').decode()[-500:])
