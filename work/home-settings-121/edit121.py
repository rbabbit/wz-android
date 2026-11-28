from pathlib import Path
import zipfile,json
r=Path.cwd();q=r/'work/home-settings-121'
names=['app/build.gradle.kts','app/src/main/java/com/rbabbit/blocknight/warzone/HomeModesView.java','app/src/main/java/com/rbabbit/blocknight/warzone/HomeLayout087.java','app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/InGameUiSettings.java']
with zipfile.ZipFile(q/'before-edit-source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in names:z.write(r/n,n)
(q/'changed-files.json').write_text(json.dumps(names+['app/src/main/java/com/rbabbit/blocknight/warzone/HomeSettingsDialog.java'],indent=2))
p=r/names[0];s=p.read_text().replace('95_000_220','95_000_221').replace('"0.99.120"','"0.99.121"');p.write_text(s)
p=r/names[1];s=p.read_text().replace('import android.app.Activity;\n','').replace('footerViews=new View[7]','footerViews=new View[5]');start=s.index('        footerViews[5]=');end=s.index('        for(View view:footerViews)',start);s=s[:start]+s[end:];p.write_text(s)
p=r/names[2];s=p.read_text().replace('footer = new Box[7]','footer = new Box[5]');start=s.index('        footerRows=');end=s.index('\n        float left=',start)
s=s[:start]+'''        // Keep the original body geometry: this task only reorganizes footer actions.
        int originalFooterRows=compact?2:1;
        float footerButtonHeight=compact?48:clamp(height*.105f,56,72);
        float footerGap=compact?4:8, footerPad=compact?6:10;
        float originalFooterHeight=footerButtonHeight*originalFooterRows
                +footerGap*(originalFooterRows-1)+footerPad*2;
        viewportBodyHeight=Math.max(1,height-originalFooterHeight);
        footerRows=width<600?2:1;
        footerHeight=footerButtonHeight*footerRows+footerGap*(footerRows-1)+footerPad*2;
        float[] aspects={226f/83,210f/83,221f/84,352f/85,197f/83};
        for(int row=0;row<footerRows;row++) {
            int first=footerRows==2?(row==0?0:3):0;
            int count=footerRows==2?(row==0?3:2):5;
            float total=0;
            for(int i=first;i<first+count;i++) total+=aspects[i]*footerButtonHeight;
            float scale=Math.min(1,(width-2*pad-footerGap*(count-1))/total);
            float h=footerButtonHeight*scale;
            float spacing=Math.max(footerGap,(width-total*scale)/(count+1));
            float x=spacing;
            for(int i=first;i<first+count;i++) {
                float w=aspects[i]*h;
                footer[i]=new Box(x,footerPad+row*(footerButtonHeight+footerGap),w,footerButtonHeight);
                x+=w+spacing;
            }
        }
''' +s[end:];p.write_text(s)
p=r/names[3];s=p.read_text();start=s.index('                android.app.AlertDialog.Builder dialog =',s.index('public void settings()'));end=s.index('\n              }',start);s=s[:start]+'''                HomeSettingsDialog.show(MainActivity.this, musicEnabled, checked -> {
                  synchronized (musicPreferenceLock) {
                    musicEnabled = checked;
                    getPreferences(MODE_PRIVATE).edit().putBoolean("music_enabled", checked).apply();
                  }
                }, () -> showPlayGames(), BuildConfig.MONETISATION_ENABLED ? () -> showSupporterPack() : null);''' +s[end:];p.write_text(s)
(q/'AUDIT.md').write_text('''# Home Settings scoped audit — 2026-11-28

Captured installed0.99.120 Home, Settings and In-game UI before edits. Home has seven footer controls; Exit and separate In-game UI match the reported redundant actions. Settings currently contains only Music on plus existing Play Games/conditional Supporter Pack. Music already defaults true; preserve explicit saved choices. UI preference already defaults Command Wheel and is shared with multiplayer.

Only footer and Settings are authorized. Preserve body sprite files, all existing eleven body boxes, game-mode handlers and future sixth-mode slot. No new mode or extra tab. The generated mock rearranges mode buttons and cannot override the user's explicit preservation instruction. Reuse its Settings grouping and single footer row only. Small/narrow viewports may wrap footer controls to retain usable touch targets.

Checklist: exact before/after body geometry; footer removes only Exit/separate UI; Settings embeds Music + Original UI/Command Wheel; existing links preserved; preferences persist and explicit choices retained; repeated Back/reopen returns; Quick and Maze destination pages reachable; wide/phone screenshots; exact signed demo APK with unchanged assets; max20min from09:11:21Z including setup/recovery, deadline09:31:21Z. No full gameplay suite needed.
''')
