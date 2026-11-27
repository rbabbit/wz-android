from pathlib import Path

root=Path(__file__).resolve().parents[2]
java=root/'app/src/main/java/com/rbabbit/blocknight/warzone'
def replace(name,start,end,value):
    p=java/name;s=p.read_text(encoding='utf-8');a=s.index(start);b=s.index(end,a)
    p.write_text(s[:a]+value+s[b:],encoding='utf-8')

replace('RewardsView.java','            scene.paper(', '            removeAllViews();', '''            scene.text(rewardRate,13,false);
            scene.text(wallet,16,true);
            LinearLayout listing=scene.column(header);scene.add(listing,tabs,48);scene.fill(listing,scroll);
            View skirmish=null;
            for(int i=0;i<drawer.getChildCount();i++){View child=drawer.getChildAt(i);if(child instanceof Button && "CRYSTAL SKIRMISH".contentEquals(((Button)child).getText())){skirmish=child;break;}}
            requisitionPreview=new ImageView(context);requisitionPreview.setScaleType(ImageView.ScaleType.FIT_CENTER);
            requisitionName=scene.label("",20,true);requisitionCopy=scene.label("",14,false);
            LinearLayout details=scene.column();scene.add(details,requisitionPreview,160);scene.add(details,requisitionName,-2);scene.add(details,requisitionCopy,-2);
            scene.page(scene.split(scene.panel(listing,skirmish==null?null:scene.footer(skirmish)),scene.panel(scene.scroll(details),null),.64f,.56f));
''')
p=java/'RewardsView.java';s=p.read_text();s=s.replace('dp(inGame?40:80), dp(inGame?32:64)','dp(inGame?40:52), dp(inGame?32:48)');p.write_text(s)

replace('SavedGamesView.java','        listPaper=scene.paper(', '        removeAllViews();', '''        scene.text(hint,14,false);scene.text(status,12,false);
        LinearLayout listing=scene.column(hint);scene.fill(listing,scroll);scene.add(listing,status,-2);
        selectedPreview=new android.widget.ImageView(context);selectedPreview.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);
        selectedDetail=scene.label("Select a saved match",14,false);
        selectionTitle=scene.label("SELECTED SAVE",18,true);
        LinearLayout details=scene.column(selectionTitle);scene.add(details,selectedPreview,150);scene.add(details,selectedDetail,-2);
        listPaper=scene.panel(listing,null);selectionPaper=scene.panel(scene.scroll(details),null);
        scene.page(scene.split(listPaper,selectionPaper,.62f,.56f));
''')
p=java/'SavedGamesView.java';s=p.read_text();s=s.replace('dp(85),dp(70)','dp(52),dp(52)');s=s.replace('            scene.resize(listPaper,65,180,isEmpty?1565:1010,640);\n            scene.resize(scroll,100,290,isEmpty?1495:925,475);','            scene.detailVisible(!isEmpty);\n            scene.heightLimit(isEmpty?190:Math.min(480,Math.max(312,144+valid*84)));\n            status.setVisibility(status.getText().length()==0?GONE:VISIBLE);');p.write_text(s)

replace('MapsSetupView.java','        scene.paper(', '        removeAllViews();', '''        scene.text(mapName,20,true);scene.text(mapFacts,13,false);scene.text(opponentFacts,13,false);scene.text(mapCredits,12,false);scene.text(status,12,false);
        LinearLayout listing=scene.column();scene.add(listing,scene.row(search,sizes),48);scene.fill(listing,rows);scene.add(listing,scene.pager(previous,pageLabel,next),48);scene.add(listing,status,-2);
        LinearLayout information=scene.column();scene.add(information,scene.field("Game type",gameType,teamButton),48);scene.add(information,scene.field("Opponent",bot,null),48);
        scene.add(information,mapFacts,-2);scene.add(information,opponentFacts,-2);scene.add(information,preview,120);scene.add(information,mapCredits,-2);
        LinearLayout launchControls=scene.footer(scene.field("Difficulty",difficulty,null),play);
        scene.page(scene.split(scene.panel(listing,null),scene.panel(scene.scroll(information),launchControls),.52f,.46f),saves,refresh,mapName);
''')
p=java/'MapsSetupView.java';s=p.read_text().replace('text.setTextSize(12); text.setTextColor(TowersTheme.TEXT);','text.setTextSize(14); text.setTextColor(TowersTheme.TEXT);');p.write_text(s)

for name in ['GuideView.java','HubView.java']:
    p=java/name;s=p.read_text();s=s.replace('scene.paper(65,180,1565,640);scene.put(browser,95,205,1505,595);','scene.reader(browser);');p.write_text(s)

replace('AboutView.java','        scene.paper(', '        removeAllViews();', '''        overview.setBackground(null);reader.setBackground(null);scene.reader(sheets);
        catalogueScene=scene;catalogueScene.setVisibility(GONE);
        landing=new WarTableScene(context);landing.chrome("ABOUT & LICENCES",landing.button("BACK",false,this::back));
        LinearLayout identity=landing.column(landing.label("WARZONE 2100",24,true),landing.label("Version "+GraphicsSetupView.appVersion(context)+" · rbabbit",13,false));
        landing.add(identity,landing.button("Android adaptation",false,this::showCatalogue),48);
        landing.add(identity,landing.button("Licences & source",false,this::showCatalogue),48);
        android.widget.ImageView scenery=landing.image(ReferenceArt088.sprite(context,R.drawable.wt_reference_about_088,new android.graphics.Rect(90,565,635,800)));
        landing.add(identity,scenery,150);
        if(adPrivacy!=null)landing.add(identity,landing.button("Ad Privacy",false,adPrivacy),48);
        LinearLayout information=landing.column(landing.label("An open-source real-time strategy game.\\nRecover pre-war technology and rebuild civilisation.",14,false));
        String[] linkLabels={"Official Warzone 2100 website","Upstream source","Android source"};
        String[] urls={"https://wz2100.net/","https://github.com/Warzone2100/warzone2100","https://github.com/rbabbit/wz-android"};
        for(int n=0;n<linkLabels.length;n++){
            final String url=urls[n];Button entry=landing.button(linkLabels[n],false,()->openBrowser(httpsUri(url)));
            entry.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);entry.setContentDescription(linkLabels[n]+(n==2?", private repository access required":"")+". Long press to copy link.");
            entry.setOnLongClickListener(v->{ClipboardManager clipboard=(ClipboardManager)getContext().getSystemService(Context.CLIPBOARD_SERVICE);if(clipboard!=null)clipboard.setPrimaryClip(ClipData.newPlainText("Project link",url));Toast.makeText(getContext(),"Link copied",Toast.LENGTH_SHORT).show();return true;});
            landing.add(information,entry,48);
        }
        landing.add(information,landing.button("Bundled licences",false,this::showCatalogue),48);
        landing.add(information,landing.button("Third-party notices",false,()->{showCatalogue();documentFromLanding=true;openDocument("Third-party notices","content/WARZONE-COPYING.NONGPL.txt",null);}),48);
        android.widget.ImageView photograph=landing.image(ReferenceArt088.sprite(context,R.drawable.wt_reference_about_088,new android.graphics.Rect(1270,285,1655,610)));
        landing.add(information,photograph,130);landing.add(information,landing.label("Copyright and licence notices are available offline.",13,false),-2);
        landing.page(landing.split(landing.panel(landing.scroll(identity),null),landing.panel(landing.scroll(information),null),.40f,.40f));
''')

replace('MultiplayerLobbyView.java','        scene.paper(', '        grid.setVerticalSpacing', '''        scene.parentHandlesInsets();
        Button refresh=scene.button("REFRESH",false,actions::refresh);
        hide.setTextSize(14);hide.setSingleLine(true);scene.text(status,13,false);
        android.widget.ImageView photo=scene.image(ReferenceArt088.sprite(context,R.drawable.wt_reference_multiplayer_088,new android.graphics.Rect(30,250,395,650)));
        LinearLayout roomsPanel=scene.column(scene.label("JOIN LIVE GAME",20,true),status);scene.fill(roomsPanel,body);
        scene.page(scene.split(photo,scene.panel(roomsPanel,null),.18f,.18f),profile,hide,refresh);
''')

p=java/'PlayGamesView.java';s=p.read_text();s=s.replace('scene.paper(65,180,1565,640);scene.put(body,95,215,1505,580);','scene.heightLimit(360);account.setBackground(null);scene.page(scene.panel(body,null));');p.write_text(s)

p=root/'app/src/main/assets/guide/guide.js';s=p.read_text();s=s.replace("    main.append(primer,heading('Research families','Choose a weapon family and its supporting upgrades.',modeName()+' · bundled research catalogue'));", "    const intro=node('section',null,'research-intro');intro.append(primer,heading('Research families','Choose a weapon family and its supporting upgrades.',modeName()+' · bundled research catalogue'));main.append(intro);");p.write_text(s)
p=root/'app/src/main/assets/hub/index.html';s=p.read_text();a=s.index('    <div class="hub-tools">');b=s.index('    <div class="hub-statusline">',a);tools=s[a:b];s=s[:a]+s[b:];at=s.index('      <button id="hub-refresh"');s=s[:at]+tools+s[at:];p.write_text(s)
p=root/'app/src/main/assets/warzone/ui/war-table-088.css';s=p.read_text();s+='''
/* Measured native readers leave a safe rail; their web content reflows naturally. */
.research-intro{display:grid;grid-template-columns:minmax(0,1fr) minmax(180px,1fr);gap:16px;align-items:center;margin-bottom:14px}
.research-intro .research-primer{max-height:190px;width:100%;object-fit:contain;margin:0}
.research-intro h1{margin-top:0}
.hub-header{flex-wrap:wrap;gap:8px!important}
.hub-header .hub-tools{flex:1 1 180px;min-width:160px;display:flex;flex-wrap:wrap;margin:0;padding:0}
.hub-tabs button{min-width:96px!important;font-size:1.15rem!important}
.hub-header .search-field{flex:1;max-width:none!important}
.hub-header .search-field input{width:100%}
.hub-header .board-buttons{flex-basis:100%}
@media(max-width:700px){.research-intro{grid-template-columns:1fr;gap:8px}.research-intro .research-primer{max-height:150px}.research-intro h1{font-size:1.6rem!important}.hub-tabs button{min-width:84px!important}}
''';p.write_text(s)
