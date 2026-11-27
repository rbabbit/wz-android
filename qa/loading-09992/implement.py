from pathlib import Path
import subprocess,shutil,json
R=Path.cwd();Q=R/'qa/loading-09992';J=R/'app/src/main/java/com/rbabbit/blocknight/warzone'
files=['app/build.gradle.kts','app/src/main/java/com/rbabbit/blocknight/warzone/MainActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/MultiplayerActivity.java','app/src/main/java/com/rbabbit/blocknight/warzone/RewardsView.java','app/src/main/assets/multiplayer/multiplayer.css','app/src/main/assets/multiplayer/index.html']
for f in files:
 p=Q/'before'/f;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(R/f,p)
(Q/'audit.md').write_text('''# Loading and in-game presentation audit\n\nApproved loading mock and supplied device captures inspected. Installed .91 Maze briefing/loading/Return path reproduced in owned5562; captures retained.\n\n- Replace the shared flat beige native loading overlay for all single-player modes (Campaign, Towers, Survival, Quick Game, FFA, Challenge, Maze and Duel). Preserve live stage/error text, intercept loading taps and remove overlay at the existing engine-ready signal.\n- Apply the same artwork to multiplayer joining/loading cover; preserve Cancel and connection detail. Keep return-to-lobby transition monochrome.\n- Restore original monochrome controls for in-game Return dialogs, result/replay overlays and Rewards drawer/popup; preserve sepia frontend menus.\n- Preserve artwork proportions on wide, compact and tablet displays; observe actual loading and Cancel/Return, repeated entry and input restoration on the exact delivery APK.\n''')
for old,new in [('TowersTheme','InGameTheme'),('TowersControlDrawable','InGameControlDrawable')]:
 s=subprocess.check_output(['git','show','HEAD:app/src/main/java/com/rbabbit/blocknight/warzone/'+old+'.java']).decode();s=s.replace('TowersTheme','InGameTheme').replace('TowersControlDrawable','InGameControlDrawable');(J/(new+'.java')).write_text(s)
p=J/'MainActivity.java';s=p.read_text();s=s.replace('TowersTheme.','InGameTheme.')
a=s.index('    loadingOverlay = new FrameLayout(this);');b=s.index('    root.addView(\n        loadingOverlay,',a)
s=s[:a]+'''    WarTableLoadingView panel = new WarTableLoadingView(this);
    loadingOverlay = panel;
    loading = panel.status;
    loadingSpinner = panel.progress;
'''+s[b:]
p.write_text(s)
p=J/'MultiplayerActivity.java';s=p.read_text().replace('TowersTheme.','InGameTheme.');p.write_text(s)
p=J/'RewardsView.java';s=p.read_text();s=s.replace('private static final int INK = TowersTheme.TEXT, MUTED = TowersTheme.SECONDARY;','private final int INK, MUTED;');s=s.replace('this.inGame = inGame;','this.inGame = inGame;\n        INK=inGame?InGameTheme.TEXT:TowersTheme.TEXT; MUTED=inGame?InGameTheme.SECONDARY:TowersTheme.SECONDARY;');s=s.replace('face = WarTable.face(context);','face = inGame ? Typeface.createFromAsset(context.getAssets(),"warzone/ui/Oswald.ttf") : WarTable.face(context);');s=s.replace('drawer.setBackground(WarTable.paper(context));','drawer.setBackground(inGame ? surface(context,InGameTheme.PANEL,5) : WarTable.paper(context));')
a=s.index('    // Shared helpers retain');head=s[:a];tail=s[a:]
import re
for name in ['PANEL','CONTROL','PRIMARY','TEXT','SECONDARY','RIPPLE','PRIMARY_RIPPLE']:
 head=re.sub(r'(?<![\w.])TowersTheme\.'+name+r'\b',r'(inGame?InGameTheme.'+name+':TowersTheme.'+name+')',head)
head=head.replace('TowersTheme.control(', 'themeControl(').replace('TowersTheme.buttonText(', 'themeButtonText(').replace('TowersTheme.controlText(', 'themeControlText(')
# The state-specific backgrounds below use the original in-game drawable.
head=head.replace('Button button = action(getContext(), face, label, primary);','Button button = action(getContext(), face, label, primary);\n        button.setTextColor(themeButtonText(primary));')
head+='''    private android.graphics.drawable.Drawable themeControl(Context c,int fill,int radius) { return inGame?InGameTheme.control(c,fill,radius):TowersTheme.control(c,fill,radius); }
    private ColorStateList themeButtonText(boolean primary) { return inGame?InGameTheme.buttonText(primary):TowersTheme.buttonText(primary); }
    private ColorStateList themeControlText(boolean primary,int normal) { return inGame?InGameTheme.controlText(primary,normal):TowersTheme.controlText(primary,normal); }
'''
s=head+tail;p.write_text(s)
p=R/'app/build.gradle.kts';s=p.read_text().replace('95_000_191','95_000_192').replace('0.99.91','0.99.92');p.write_text(s)
asset=R/'app/src/main/assets/warzone/ui/wt-loading-092.png';shutil.copyfile('C:/Users/punke/.codex/generated_images/01a2127e-05f9-76a2-887b-30c21142d35d/exec-33438e06-ee6a-473d-a7fd-df2e9fcae85f.png',asset)
shutil.copyfile('C:/Users/punke/.codex/generated_images/01a2127e-05f9-76a2-887b-30c21142d35d/exec-7b054d1d-2f64-4236-96b1-4206f9aebf3f.png',Q/'approved-loading-mock.png')
(Q/'asset.md').write_text('Built-in imagegen edited approved mock: remove loading status and orange fill from the bottom rail, preserve composition, tank, logo, map and materials; remove tiny decorative underline. App renders live native/web text and indeterminate activity in these spaces. Asset: app/src/main/assets/warzone/ui/wt-loading-092.png. Original generated file retained.\n')
