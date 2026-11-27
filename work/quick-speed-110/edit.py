from pathlib import Path
import zipfile
r=Path.cwd();q=r/'work/quick-speed-110'
files=['app/build.gradle.kts','app/src/main/assets/warzone-touch-controls.js','app/src/main/assets/warzone/quick-towers.js','app/src/main/assets/warzone/ui/command-wheel.js']
with zipfile.ZipFile(q/'before-edit-source.zip','x',zipfile.ZIP_DEFLATED) as z:
 for f in files:z.write(r/f,f)
(q/'changed-files.json').write_text(__import__('json').dumps(files))
p=r/files[0];s=p.read_text();p.write_text(s.replace('95_000_209','95_000_210').replace('0.99.109','0.99.110'))
p=r/files[3];s=p.read_text().replace("['save','music','rewards']","['save','music','speed']");p.write_text(s)
p=r/files[1];s=p.read_text();needle='    nativePressKey: (keyValue, code, keyCode, shiftKey = false) => pressKey(keyValue, code, keyCode, shiftKey),'
s=s.replace(needle,needle+'''
    // Use the engine's standard single-player time compression shortcuts.
    nativeQuickSpeed: async speed => {
      if (![1,2].includes(speed) || !canvas() || !state.battleActive) return false;
      const pause = () => new Promise(resolve => setTimeout(resolve,100));
      releaseAll(true);
      dispatchKey('Control','ControlLeft',17,true,false,true);
      try {
        await pause();
        const keys = [['Backspace','Backspace',8], ...(speed === 2 ? Array(3).fill(['=','Equal',187]) : [])];
        for (const [key,code,num] of keys) {
          dispatchKey(key,code,num,true,false,true); await pause();
          dispatchKey(key,code,num,false,false,true); await pause();
        }
        return true;
      } finally { dispatchKey('Control','ControlLeft',17,false); releaseAll(true); }
    },''');p.write_text(s)
p=r/files[2];s=p.read_text().replace("  let selectedTier = 0", "  let gameSpeed = 1, speedBusy = false;\n  let selectedTier = 0")
s=s.replace("      rewards:{enabled:ready&&typeof window.BlockNightAndroid?.showQuickRewards==='function'},", "      speed:{enabled:ready&&!speedBusy&&typeof window.__kalaWarzoneTouch?.nativeQuickSpeed==='function',active:gameSpeed===2,label:'Speed '+gameSpeed+'×',detail:'1× / 2×'},")
s=s.replace("    if(key==='rewards'){window.BlockNightAndroid.showQuickRewards(session);return true;}", """    if(key==='speed'){
      speedBusy=true;
      const next=gameSpeed===1?2:1;
      return window.__kalaWarzoneTouch.nativeQuickSpeed(next).then(ok=>{if(ok)gameSpeed=next;return ok;}).finally(()=>{speedBusy=false;});
    }""");p.write_text(s)
(q/'SCOPE.md').write_text('Quick Game Command Wheel only: replace Rewards/crystals with Speed 1x/2x. Keep Save and Music. Native single-player time compression changes movement, waves and countdown together. Local APK/source only. Preserve prior deliveries and original emulator data. Focused menu, timing, movement, save/music/Back checks on owned5562 temporary fixture. No seeded gameplay.\n')
s=(r/'work/quick-services-109/build109.py').read_text().replace('0.99.108-Quick-Menu','0.99.109-Quick-Services').replace("'warzone/ui/command-wheel.js'","'warzone-touch-controls.js','warzone/ui/command-wheel.js'")
(q/'build110.py').write_text(s)
