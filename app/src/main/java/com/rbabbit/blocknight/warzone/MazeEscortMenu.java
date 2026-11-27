package com.rbabbit.blocknight.warzone;
import android.content.Context;
import android.graphics.Typeface;
import android.view.*;
import android.widget.*;
import java.util.function.IntConsumer;
/** Project field dossiers for the real fifteen-mission convoy campaign. */
final class MazeEscortMenu extends FrameLayout {
 private final MazeEscortCampaign campaign;private final IntConsumer play;private final Runnable leave;
 private boolean choosing;private int selected;
 MazeEscortMenu(Context c,MazeEscortCampaign campaign,IntConsumer play,Runnable leave){super(c);this.campaign=campaign;this.play=play;this.leave=leave;selected=campaign.nextMission();showHome();}
 void back(){if(choosing)showHome();else leave.run();}
 private void showHome(){
  choosing=false;removeAllViews();WarTableScene s=new WarTableScene(getContext());addView(s,new LayoutParams(-1,-1));
  s.chrome("MAZE ESCORT",s.button("BACK",false,this::back));
  LinearLayout copy=s.column(s.label("THE RECOVERED KEY",10,true),s.label("Mission "+campaign.nextMission()+" · "+campaign.title(campaign.nextMission()),12,true),
   s.label("Objective: "+campaign.summary(campaign.nextMission()),12,false),s.label("Escort the convoy to the safe zone.",12,false),s.label("Progress: "+campaign.completed()+" / "+campaign.count()+" completed",12,false));
  String next=campaign.completed()==campaign.count()?"REPLAY FINAL MISSION":"CONTINUE";
  Button continueMission=s.button(next,true,()->play.accept(campaign.nextMission()));
  s.page(s.split(s.art(R.drawable.war_table_maze),s.panel(s.scroll(copy),null)),s.button("SELECT MISSION",false,this::showMissions));
  s.footerActions(continueMission);

 }
 private String status(int m){return m<=campaign.completed()?"Completed":campaign.canPlay(m)?"Available":"Locked";}
 private void showMissions(){
  choosing=true;removeAllViews();WarTableScene s=new WarTableScene(getContext());addView(s,new LayoutParams(-1,-1));
  s.chrome("SELECT MISSION",s.button("BACK",false,this::back));
  ScrollView sc=new ScrollView(getContext());LinearLayout list=new LinearLayout(getContext());list.setOrientation(LinearLayout.VERTICAL);sc.addView(list);
  for(int m=1;m<=campaign.count();m++){
   if(m==1||m==6||m==11){TextView h=s.label(m==1?"THE RECOVERED KEY":m==6?"THE NEXUS SIGNAL":"THE COMMAND RELAY",12,true);h.setPadding(10,14,0,10);list.addView(h,new LinearLayout.LayoutParams(-1,-2));}
   final int mission=m;Button row=s.button(m+"  "+campaign.title(m)+"  ·  "+status(m),m==selected,()->{selected=mission;showMissions();});
   row.setTextSize(15);row.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);row.setTypeface(WarTable.face(getContext()));row.setMaxLines(2);
   LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,WarTable.dp(getContext(),56));p.bottomMargin=WarTable.dp(getContext(),6);list.addView(row,p);
  }
  LinearLayout copy=s.column(s.label("Mission "+selected+" · "+status(selected),12,true),s.label(campaign.title(selected),10,true),s.label(campaign.canPlay(selected)?campaign.summary(selected):"Complete Mission "+(selected-1)+" to unlock this route.",12,false));
  Button start=s.button(selected<=campaign.completed()?"REPLAY MISSION":"START MISSION",true,()->play.accept(selected));start.setEnabled(campaign.canPlay(selected));
  s.page(s.split(s.panel(sc,null),s.panel(s.scroll(copy),null)));s.footerActions(start);
  sc.post(()->sc.scrollTo(0,Math.max(0,(selected-2)*WarTable.dp(getContext(),62))));
 }
}
