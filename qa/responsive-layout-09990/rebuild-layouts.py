from pathlib import Path
root=Path.cwd();b=root/'app/src/main/java/com/rbabbit/blocknight/warzone'
p=b/'WarTableScene.java';s=p.read_text().replace('super(getContext());this.left=left','super(WarTableScene.this.getContext());this.left=left').replace('(w/(float)dp(1)-720)/280','(w/getResources().getDisplayMetrics().density-720)/280');p.write_text(s)
p=b/'WarTable.java';s=p.read_text().replace('!"wt-body".equals(t.getTag())&&t.getTextSize()/t.getResources().getDisplayMetrics().scaledDensity>=18','("wt-heading".equals(t.getTag())||!"wt-body".equals(t.getTag())&&t.getTextSize()/t.getResources().getDisplayMetrics().scaledDensity>=18)')
s=s.replace('final boolean sliced,orange,paper;','final boolean sliced,orange,paper,desk;').replace('paper=id==R.drawable.wt_dossier_panel_088;','paper=id==R.drawable.wt_dossier_panel_088;desk=id==R.drawable.wt_clean_desk_088;')
a=s.index('   if(!sliced){');s=s[:a]+'''   if(desk){
    int[] xx={0,64,image.getWidth()-64,image.getWidth()},yy={0,28,image.getHeight()-120,image.getHeight()};
    float edge=Math.min(16*density,b.width()/4f),top=Math.min(8*density,b.height()/4f),bottom=Math.min(28*density,b.height()/3f);
    float[] x={b.left,b.left+edge,b.right-edge,b.right},y={b.top,b.top+top,b.bottom-bottom,b.bottom};
    for(int r=0;r<3;r++)for(int c=0;c<3;c++){src.set(xx[c],yy[r],xx[c+1],yy[r+1]);dst.set(x[c],y[r],x[c+1],y[r+1]);canvas.drawBitmap(image,src,dst,paint);}return;
   }
'''+s[a:];s=s.replace('(paper?24:14)*density','(paper?16:14)*density');p.write_text(s)

def replace_block(name,start,end,new):
 p=b/name;s=p.read_text();a=s.index(start);z=s.index(end,a);s=s[:a]+new+s[z:];p.write_text(s)
replace_block('GraphicsSetupView.java','        scene.put(survival,','        removeView(homeActions);','''        scene.text(mapTitle,22,true);scene.text(mapMeta,13,false);scene.text(mapDescription,14,false);scene.text(mapCompletion,12,false);scene.text(bestTime,12,false);
        LinearLayout previewColumn=scene.column();scene.fill(previewColumn,maps);scene.add(previewColumn,scene.pager(previous,mapPosition,next),48);
        LinearLayout information=scene.column(mapTitle);scene.add(information,difficultyChoices,48);scene.add(information,mapMeta,-2);scene.add(information,scene.unscroll(mapFacts),-2);scene.add(information,bestTime,-2);
        scene.page(scene.split(scene.panel(previewColumn,null),scene.panel(scene.scroll(information),scene.footer(start))),survival,rewards,savedGames);
''')
for name in ['FfaSetupView.java','ChallengeSetupView.java']:
 start='        scene.put(mapBrowser,' if name.startswith('Ffa') else '        scene.put(rewards,'
 extras='mapBrowser,challenge,saves' if name.startswith('Ffa') else 'rewards,saves'
 group='scene.add(previewColumn,groups,48);' if name.startswith('Ffa') else ''
 replace_block(name,start,'        removeAllViews();addView(scene',f'''        scene.text(title,22,true);scene.text(meta,13,false);scene.text(bots,14,false);scene.text(description,14,false);scene.text(bestTime,12,false);
        compactHeading.setVisibility(GONE);
        LinearLayout previewColumn=scene.column();{group}scene.fill(previewColumn,maps);scene.add(previewColumn,scene.pager(previous,position,next),48);
        LinearLayout information=scene.column(heading);scene.add(information,choices,48);scene.add(information,scene.unscroll(facts),-2);scene.add(information,bestTime,-2);
        scene.page(scene.split(scene.panel(previewColumn,null),scene.panel(scene.scroll(information),scene.footer(start))),{extras});
''')
replace_block('SurvivalSetupView.java','        scene.put(rewards,','        removeAllViews();addView(scene', '''        scene.text(name,22,true);scene.text(meta,13,false);scene.text(description,14,false);scene.text(error,13,false);scene.text(bestTime,12,false);
        LinearLayout previewColumn=scene.column();scene.add(previewColumn,choices,48);scene.fill(previewColumn,maps);scene.add(previewColumn,scene.pager(previous,position,next),48);
        LinearLayout information=scene.column(scene.unscroll(facts),bestTime);
        scene.page(scene.split(scene.panel(previewColumn,null),scene.panel(scene.scroll(information),scene.footer(play))),rewards,saves);
''')
replace_block('QuickGameSetupView.java','        scene.paper(65,200','        setPadding(0,0,0,0);removeAllViews();', '''        scene.text(mapName,22,true);scene.text(overall,12,false);scene.text(mapProgress,13,false);scene.text(objective,14,false);scene.text(access,12,false);
        mapName.setGravity(Gravity.START);mapName.setBackground(null);overall.setGravity(Gravity.START);
        LinearLayout previewColumn=scene.column(mapName,overall);scene.fill(previewColumn,maps);scene.add(previewColumn,scene.pager(previous,position,next),48);
        LinearLayout levelChoices=(LinearLayout)scene.unscroll(scroll);
        for(TextView level:levels){level.setTextSize(15);level.setPadding(0,0,0,0);}
        LinearLayout information=scene.column(mapProgress,levelChoices,objective);
        scene.page(scene.split(scene.panel(previewColumn,null),scene.panel(scene.scroll(information),scene.footer(start))));
''')
# Campaign: retain download/readiness policy and action callbacks.
p=b/'CampaignSetupView.java';s=p.read_text();a=s.index('  scene.art(');z=s.index('\n }\n void update',a);s=s[:a]+'''  LinearLayout copy=scene.column(scene.label("THE PROJECT",24,true),scene.label("Recover pre-war technology and rebuild.\\n\\nFollow the story through Beta and Gamma.",15,false));
  status=scene.label("Checking campaign videos…",13,false);scene.add(copy,status,-2);
  progress=new ProgressBar(c,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(1000);progress.setVisibility(GONE);scene.add(copy,progress,6);
  start=scene.button("NEW CAMPAIGN",true,a::start);start.setEnabled(false);
  saves=scene.button("CONTINUE",false,a::saves);
  download=scene.button("DOWNLOAD VIDEOS · 205 MB",false,()->{if(busy)a.cancel();else a.download();});
  scene.page(scene.split(scene.art(R.drawable.war_table_campaign),scene.panel(scene.scroll(copy),scene.footer(start,saves,download))));
'''+s[z:];p.write_text(s)
# Maze overview and mission selector keep all fifteen mission rows and locks.
p=b/'MazeEscortMenu.java';s=p.read_text();a=s.index('  s.art(');z=s.index('\n }\n private String status',a);s=s[:a]+'''  LinearLayout copy=s.column(s.label("THE RECOVERED KEY",23,true),s.label("Mission "+campaign.nextMission()+" · "+campaign.title(campaign.nextMission()),18,true),
   s.label("Objective: "+campaign.summary(campaign.nextMission()),14,false),s.label("Description: Escort the convoy to the safe zone. Fifteen missions follow the story.",14,false),s.label("Progress: "+campaign.completed()+" / "+campaign.count()+" completed",13,false));
  String next=campaign.completed()==campaign.count()?"REPLAY FINAL MISSION":"CONTINUE";
  View controls=s.footer(s.button(next,true,()->play.accept(campaign.nextMission())),s.button("SELECT MISSION",false,this::showMissions));
  s.page(s.split(s.art(R.drawable.war_table_maze),s.panel(s.scroll(copy),controls)));
'''+s[z:]
s=s.replace('s.chrome("SELECT MISSION",s.button("BACK",false,this::back));s.paper(65,185,890,635);s.paper(995,185,635,635);','s.chrome("SELECT MISSION",s.button("BACK",false,this::back));')
s=s.replace('"THE COMMAND RELAY",23,true','"THE COMMAND RELAY",16,true').replace('WarTable.dp(getContext(),52)','WarTable.dp(getContext(),56)')
a=s.index('  s.put(sc,');z=s.index('  sc.post(',a)
s=s[:a]+'''  LinearLayout copy=s.column(s.label("Mission "+selected+" · "+status(selected),15,true),s.label(campaign.title(selected),24,true),s.label(campaign.canPlay(selected)?campaign.summary(selected):"Complete Mission "+(selected-1)+" to unlock this route.",14,false));
  View start=campaign.canPlay(selected)?s.footer(s.button(selected<=campaign.completed()?"REPLAY MISSION":"START MISSION",true,()->play.accept(selected))):null;
  s.page(s.split(s.panel(sc,null),s.panel(s.scroll(copy),start)));
'''+s[z:];p.write_text(s)
print('Replaced shared coordinate engine and six launcher layouts; preserved callbacks/data.')
