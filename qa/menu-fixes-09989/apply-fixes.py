from pathlib import Path
import zipfile
root=Path.cwd();q=root/'qa/menu-fixes-09989';base=root/'app/src/main/java/com/rbabbit/blocknight/warzone'
files=[base/n for n in ['WarTableScene.java','RewardsView.java','AppUpdateController.java','MapsSetupView.java','SavedGamesView.java']]+[root/'app/src/main/assets/warzone/ui/war-table-088.css',root/'app/build.gradle.kts']
with zipfile.ZipFile(q/'pre-fix-source.zip','x',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,p.relative_to(root).as_posix())
(q/'issue-checklist.md').write_text('''# Reported issues and focused checks\n\n- Reproduced Rewards > Defences crash: RewardCatalog.get(\"\") in render after setCategory clears selectedId. Check all four categories repeatedly and preview selection.\n- Reproduced black update dialog with dark body/actions. Check checking/result, Check again, Close and reopen.\n- Repeated brand/title/Back/photos and footer reserve screen height. Remove shared subpage chrome and reserved height; keep Home intact. Check main/nested pages, compact phone and tablet, system Back and keyboard returns.\n- Move Maps Saves/Refresh into body; retain gameplay actions.\n- Guide primer constrained by max-height leaves blank width; use natural responsive aspect ratio.\n- Empty save selection panel wastes width; collapse it when no valid saves exist.\n\nBaseline release .88 APK and complete source preserved. Owned emulator5562 only. Maximum 900 seconds of testing; stage accounting in test-budget.json. No publication.\n''')
p=base/'WarTableScene.java';s=p.read_text();s=s.replace('private static final float W=1672,TOP=170;','private static final float W=1672,TOP=170;')
s=s.replace('private final Map<View,float[]> slots=new LinkedHashMap<>(),extras=new LinkedHashMap<>();','private final Map<View,float[]> slots=new LinkedHashMap<>();')
a=s.index('    private final ImageView brand;');b=s.index('    private int il',a);s=s[:a]+s[b:]
s=s.replace('headerH,footerH','headerH,footerH')
s=s.replace('        homeArt=new HomeArt087(context);\n','')
a=s.index('        brand=new ImageView(context);');b=s.index('        setOnApplyWindowInsetsListener',a);s=s[:a]+s[b:]
a=s.index('    void chrome(');b=s.index('    TextView label(',a)
s=s[:a]+'''    // Home owns navigation/branding. Subpages devote their safe viewport to content.
    void chrome(String title,View back){
        pageTitle=title;setContentDescription(title);
        if(back!=null)detach(back);
    }
'''+s[b:]
s=s.replace('    void paper(float x,float y,float w,float h){View p=', '    View paper(float x,float y,float w,float h){View p=')
s=s.replace('put(p,x,y,w,h);}\n    void art','put(p,x,y,w,h);return p;}\n    void art')
s=s.replace('        if(y<TOP){extras.put(v,box);addView(v);}else{slots.put(v,box);body.addView(v);}','        slots.put(v,box);body.addView(v);')
s=s.replace('        float dpH=(h-it-ib)/density;headerH=Math.round(Math.max(70,Math.min(110,dpH*.18f))*density);\n        footerH=Math.round(Math.max(52,Math.min(72,dpH*.105f))*density);','        headerH=0;footerH=0;')
a=s.index('        int brandW=');b=s.index('        setMeasuredDimension(w,h);',a);s=s[:a]+s[b:]
a=s.index('        brand.layout');b=s.index('\n    }\n    private static int exact',a);s=s[:a]+s[b:]
s=s.replace('/** Original artwork chrome plus a responsive, scrollable native dossier workspace. */','/** Responsive native dossier workspace; shared navigation lives on Home only. */')
p.write_text(s)
p=base/'RewardsView.java';s=p.read_text();a=s.index('            RewardCatalog.Item selected=RewardCatalog.get(selectedId);');b=s.index('            if("fortress".equals(selected.id))',a)
s=s[:a]+'''            RewardCatalog.Item selected=null;
            for(RewardCatalog.Item entry:visible)if(entry.id.equals(selectedId)){selected=entry;break;}
            if(selected==null&&!visible.isEmpty())selected=visible.get(0);
            if(selected==null){
                selectedId="";requisitionPreview.setImageDrawable(null);requisitionName.setText("");
                requisitionCopy.setText("No rewards available in this category.");return;
            }
            selectedId=selected.id;
'''+s[b:];p.write_text(s)
p=base/'AppUpdateController.java';s=p.read_text();s=s.replace('new AlertDialog.Builder(activity)','new AlertDialog.Builder(activity, android.R.style.Theme_Material_Light_Dialog_Alert)')
s=s.replace('prompt.getWindow().setBackgroundDrawableResource(android.R.color.black)','prompt.getWindow().setBackgroundDrawable(WarTable.paper(activity))').replace('dialog.getWindow().setBackgroundDrawableResource(android.R.color.black)','dialog.getWindow().setBackgroundDrawable(WarTable.paper(activity))')
s=s.replace('        message.setTextSize(15);','        message.setTextSize(15);\n        message.setTypeface(WarTable.body(activity));')
s=s.replace('        LinearLayout.LayoutParams bar =','        progress.setProgressTintList(android.content.res.ColorStateList.valueOf(WarTable.ORANGE));\n        progress.setIndeterminateTintList(android.content.res.ColorStateList.valueOf(WarTable.ORANGE));\n        LinearLayout.LayoutParams bar =');p.write_text(s)
p=base/'MapsSetupView.java';s=p.read_text();s=s.replace('scene.put(saves,850,40,200,76,30);scene.put(refresh,1080,40,220,76);','scene.put(saves,100,210,330,65,30);scene.put(refresh,450,210,345,65);')
s=s.replace('scene.put(search,100,225,445,65);scene.put(sizes,565,225,230,65);','scene.put(search,100,285,390,65);scene.put(sizes,510,285,285,65);')
s=s.replace('scene.put(rows,100,310,695,420);','scene.put(rows,100,365,695,365);');p.write_text(s)
p=base/'SavedGamesView.java';s=p.read_text();s=s.replace('    private String confirming =','    private android.view.View listPaper,selectionPaper,selectionTitle;\n    private String confirming =')
s=s.replace('scene.paper(65,180,1010,640);scene.paper(1105,180,525,640);','listPaper=scene.paper(65,180,1010,640);selectionPaper=scene.paper(1105,180,525,640);')
s=s.replace('scene.put(scene.label("SELECTED SAVE",40,true),1140,230,450,70,40);','selectionTitle=scene.label("SELECTED SAVE",40,true);scene.put(selectionTitle,1140,230,450,70,40);')
s=s.replace('        if (valid == 0) {','''        boolean empty=valid==0;
        if(scene!=null){
            int visible=empty?GONE:VISIBLE;
            selectionPaper.setVisibility(visible);selectionTitle.setVisibility(visible);
            selectedPreview.setVisibility(visible);selectedDetail.setVisibility(visible);
            scene.put(listPaper,65,180,empty?1565:1010,640);
            scene.put(scroll,100,290,empty?1495:925,475);
            // Keep the paper behind controls after reflowing a refreshed list.
            listPaper.getParent().bringChildToFront(scroll);
            status.bringToFront();
        }
        if (valid == 0) {
            selectedId="";''')
# Re-adding the paper would cover hint/status. Use slot sizing without reparenting instead.
s=s.replace('scene.put(listPaper,65,180,empty?1565:1010,640);','scene.resize(listPaper,65,180,empty?1565:1010,640);').replace('scene.put(scroll,100,290,empty?1495:925,475);','scene.resize(scroll,100,290,empty?1495:925,475);')
s=s.replace('            // Keep the paper behind controls after reflowing a refreshed list.\n            listPaper.getParent().bringChildToFront(scroll);\n            status.bringToFront();\n','')
p.write_text(s)
p=base/'WarTableScene.java';s=p.read_text();i=s.index('    private static void detach(');s=s[:i]+'''    void resize(View view,float x,float y,float w,float h){
        float[] box=slots.get(view);if(box==null)return;
        if(box[0]==x&&box[1]==y&&box[2]==w&&box[3]==h)return;
        box[0]=x;box[1]=y;box[2]=w;box[3]=h;body.requestLayout();requestLayout();
    }
'''+s[i:];p.write_text(s)
p=root/'app/src/main/assets/warzone/ui/war-table-088.css';s=p.read_text().replace('/* The native chrome supplies the brand/title, Back and common footer. */','/* Home owns branding/navigation; readers use the full subpage viewport. */').replace('width:100%;height:auto;max-height:calc(100vh - 24px);object-fit:contain;object-position:top left;display:block;margin:0 0 18px','width:auto;max-width:100%;height:auto;display:block;margin:0 0 18px');p.write_text(s)
p=root/'app/build.gradle.kts';s=p.read_text().replace('95_000_188','95_000_189').replace('versionName = "0.99.88"','versionName = "0.99.89"');p.write_text(s)
print('Patched seven files; previous source backed up.')
