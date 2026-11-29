package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.LinkedHashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Native playlist choices before the engine starts. Never opens a battle menu. */
final class MusicSetupView extends FrameLayout {
    interface Actions {
        void download(); void cancel(); void enabled(boolean on); void close(); void start();
        void tracks(Set<String> selected);
    }
    private final Actions actions;
    private final Typeface face;
    private final CheckBox enabled;
    private final TextView status, count;
    private final ProgressBar progress;
    private final Button download, back, start, all, clear;
    private final Map<String,CheckBox> tracks=new LinkedHashMap<>();
    private boolean cached, busy, updating;
    private boolean compactTowers;
    private LinearLayout compactPanel;
    private Boolean compactShortLayout;
    private static final int INK=0xFFF0E8D3, CYAN=0xFF83CDD1, MUTED=0xFFB4C4C3;

    MusicSetupView(Context context, MusicTrackCatalog catalog, Set<String> selected, Actions actions) {
        super(context); this.actions=actions;
        face=WarTable.face(context);
        WarTable.install(this);setClickable(true);setFocusable(true);
        android.view.View backdrop=new android.view.View(context);backdrop.setBackground(WarTable.desk(context));addView(backdrop,new LayoutParams(-1,-1));
        android.view.View shade=new android.view.View(context);
        shade.setBackground(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
                new int[]{0x00000000,0x00000000,0x00000000}));addView(shade,new LayoutParams(-1,-1));
        LinearLayout panel=new LinearLayout(context);panel.setOrientation(LinearLayout.VERTICAL);
        compactPanel=panel;
        panel.setPadding(dp(20),dp(12),dp(20),dp(12));addView(panel,new LayoutParams(-1,-1,Gravity.CENTER));
        LinearLayout header=new LinearLayout(context);header.setGravity(Gravity.CENTER_VERTICAL);
        TextView title=text("MUSIC",25,INK);title.setTypeface(face);
        header.addView(title,new LinearLayout.LayoutParams(0,dp(44),1));
        start=button("START GAME",true);start.setContentDescription(GameLanguage.text("Start game"));
        start.setOnClickListener(v->tryStart());
        header.addView(start,new LinearLayout.LayoutParams(dp(126),dp(44)));panel.addView(header);
        ScrollView scroll=new ScrollView(context);scroll.setFillViewport(false);
        LinearLayout content=new LinearLayout(context);content.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(content,new ScrollView.LayoutParams(-1,-2));
        panel.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        add(content,text("Choose your tracks. Nothing is selected by default.",14,INK),8,5);
        add(content,text("39 original tracks · Four albums · Original menu theme\n110 MiB · Download once from our server · Play offline",12,MUTED),0,8);
        enabled=new CheckBox(context);enabled.setText(GameLanguage.text("Music on"));enabled.setTextColor(INK);
        enabled.setButtonTintList(ColorStateList.valueOf(CYAN));
        content.addView(enabled,new LinearLayout.LayoutParams(-1,dp(48)));
        enabled.setOnCheckedChangeListener((button,on)->{if(!updating&&cached&&!busy){actions.enabled(on);refresh();}});
        LinearLayout selectionBar=new LinearLayout(context);selectionBar.setGravity(Gravity.CENTER_VERTICAL);
        count=text("",13,CYAN);selectionBar.addView(count,new LinearLayout.LayoutParams(0,dp(44),1));
        all=button("ALL",false);clear=button("CLEAR",false);
        all.setContentDescription(GameLanguage.text("Select all music tracks"));clear.setContentDescription(GameLanguage.text("Clear music track selection"));
        all.setOnClickListener(v->selectAll(true));clear.setOnClickListener(v->selectAll(false));
        selectionBar.addView(all,new LinearLayout.LayoutParams(dp(70),dp(44)));
        LinearLayout.LayoutParams clearParams=new LinearLayout.LayoutParams(dp(70),dp(44));clearParams.leftMargin=dp(8);
        selectionBar.addView(clear,clearParams);content.addView(selectionBar);
        for(MusicTrackCatalog.Album album:catalog.albums){
            TextView heading=text(album.title,19,CYAN);heading.setTypeface(face);add(content,heading,16,4);
            add(content,text(album.author,12,MUTED),0,5);
            for(MusicTrackCatalog.Track track:album.tracks){
                CheckBox choice=new CheckBox(context);choice.setText(track.title);choice.setTextColor(INK);
                choice.setTextSize(14);choice.setMinHeight(dp(48));choice.setButtonTintList(ColorStateList.valueOf(CYAN));
                choice.setContentDescription("Music track: "+album.title+" / "+track.title);
                choice.setChecked(selected.contains(track.id));tracks.put(track.id,choice);
                choice.setOnCheckedChangeListener((button,on)->{if(!updating){actions.tracks(selection());refresh();}});
                content.addView(choice,new LinearLayout.LayoutParams(-1,-2));
            }
        }
        status=text("Download Music to enable these options.",12,MUTED);add(panel,status,8,7);
        progress=new ProgressBar(context,null,android.R.attr.progressBarStyleHorizontal);progress.setMax(1000);
        progress.setProgressTintList(ColorStateList.valueOf(CYAN));progress.setVisibility(GONE);
        LinearLayout.LayoutParams progressParams=new LinearLayout.LayoutParams(-1,dp(5));progressParams.bottomMargin=dp(8);panel.addView(progress,progressParams);
        LinearLayout buttons=new LinearLayout(context);
        back=button("BACK",false);back.setOnClickListener(v->{actions.cancel();actions.close();});
        LinearLayout.LayoutParams backParams=new LinearLayout.LayoutParams(0,dp(44),1);backParams.rightMargin=dp(10);buttons.addView(back,backParams);
        download=button("DOWNLOAD MUSIC",true);download.setOnClickListener(v->{if(cached)actions.close();else actions.download();});
        buttons.addView(download,new LinearLayout.LayoutParams(0,dp(44),2));panel.addView(buttons);
        addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            if(compactTowers){fitCompactTowersPanel();return;}
            LayoutParams p=(LayoutParams)panel.getLayoutParams();int width=Math.min(getWidth(),dp(900));
            if(p.width!=width){p.width=width;panel.setLayoutParams(p);}
        });
        setCached(false,false);
    }

    /** Visual-only Towers settings; the default Duel view keeps its old layout. */
    void setCompactTowers(boolean compact) {
        if(!compact)return;
        compactTowers=true;
        compactPanel.setPadding(dp(16),dp(10),dp(16),dp(10));
        compactPanel.setBackground(WarTable.paper(getContext()));
        getChildAt(1).setAlpha(.65f);
        for(Button b:new Button[]{start,download,back,all,clear}){
            boolean primary=b==start||b==download;
            GradientDrawable surface=new GradientDrawable();
            surface.setColor(primary?0xFF9B580C:android.graphics.Color.TRANSPARENT);
            surface.setCornerRadius(dp(4));
            b.setBackground(TowersTheme.control(getContext(),primary?TowersTheme.PRIMARY:TowersTheme.CONTROL,0));b.setTextColor(TowersTheme.buttonText(primary));
            b.setMinWidth(dp(b==download?160:b==back?88:48));
            b.setMinimumWidth(dp(b==download?160:b==back?88:48));
            if(b!=start){
                LinearLayout.LayoutParams p=(LinearLayout.LayoutParams)b.getLayoutParams();
                p.width=LinearLayout.LayoutParams.WRAP_CONTENT;p.height=dp(44);p.weight=0;
                b.setLayoutParams(p);
            }
        }
        LinearLayout.LayoutParams countParams=(LinearLayout.LayoutParams)count.getLayoutParams();
        countParams.width=LinearLayout.LayoutParams.WRAP_CONTENT;countParams.weight=0;countParams.rightMargin=dp(10);
        count.setLayoutParams(countParams);count.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout content=(LinearLayout)((ScrollView)compactPanel.getChildAt(1)).getChildAt(0);
        content.getChildAt(0).setVisibility(GONE);
        ((TextView)content.getChildAt(1)).setText(GameLanguage.text("39 original tracks · Four albums · 110 MiB offline music"));
        content.removeView(enabled);
        LinearLayout selectionBar=(LinearLayout)count.getParent();
        LinearLayout.LayoutParams enabledParams=new LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT,dp(44));
        enabledParams.rightMargin=dp(12);enabled.setMinHeight(dp(44));
        selectionBar.addView(enabled,0,enabledParams);
        for(int i=0;i<content.getChildCount();i++){
            android.view.View child=content.getChildAt(i);
            if(child instanceof CheckBox)((CheckBox)child).setMinHeight(dp(44));
            LinearLayout.LayoutParams p=(LinearLayout.LayoutParams)child.getLayoutParams();
            p.topMargin=Math.min(p.topMargin,dp(8));p.bottomMargin=Math.min(p.bottomMargin,dp(5));
            child.setLayoutParams(p);
        }
        requestLayout();
    }

    private void fitCompactTowersPanel() {
        if(getWidth()<=0||getHeight()<=0)return;
        int width=Math.min(Math.max(0,getWidth()-dp(24)),dp(520));
        int height=Math.max(0,getHeight()-dp(24));
        LayoutParams p=(LayoutParams)compactPanel.getLayoutParams();
        int gravity=Gravity.TOP|Gravity.START,inset=dp(12);
        if(p.width!=width||p.height!=height||p.gravity!=gravity||p.leftMargin!=inset||p.topMargin!=inset){
            p.width=width;p.height=height;p.gravity=gravity;p.leftMargin=inset;p.topMargin=inset;
            compactPanel.setLayoutParams(p);
        }
        fitCompactTowersContent(getHeight()<dp(360));
    }
    private void fitCompactTowersContent(boolean shortLayout) {
        if(Boolean.valueOf(shortLayout).equals(compactShortLayout))return;
        compactShortLayout=shortLayout;
        compactPanel.setPadding(dp(16),dp(shortLayout?8:10),dp(16),dp(shortLayout?8:10));
        LinearLayout header=(LinearLayout)compactPanel.getChildAt(0);
        LinearLayout buttons=(LinearLayout)back.getParent();
        ((android.view.ViewGroup)start.getParent()).removeView(start);
        LinearLayout.LayoutParams startParams=new LinearLayout.LayoutParams(dp(126),dp(44));
        if(shortLayout){startParams.leftMargin=dp(8);buttons.addView(start,startParams);}
        else header.addView(start,startParams);
        TextView title=(TextView)header.getChildAt(0);
        title.setTextSize(shortLayout?20:25);
        LinearLayout.LayoutParams titleParams=(LinearLayout.LayoutParams)title.getLayoutParams();
        titleParams.height=shortLayout?LinearLayout.LayoutParams.WRAP_CONTENT:dp(44);title.setLayoutParams(titleParams);
        for(Button button:new Button[]{start,download,back,all,clear})button.setTextSize(shortLayout?12:14);
        LinearLayout.LayoutParams backParams=(LinearLayout.LayoutParams)back.getLayoutParams();
        backParams.width=shortLayout?dp(88):LinearLayout.LayoutParams.WRAP_CONTENT;back.setLayoutParams(backParams);
        LinearLayout.LayoutParams downloadParams=(LinearLayout.LayoutParams)download.getLayoutParams();
        downloadParams.width=shortLayout?0:LinearLayout.LayoutParams.WRAP_CONTENT;downloadParams.weight=shortLayout?1:0;download.setLayoutParams(downloadParams);
        enabled.setTextSize(shortLayout?13:14);count.setTextSize(shortLayout?12:13);
        LinearLayout content=(LinearLayout)((ScrollView)compactPanel.getChildAt(1)).getChildAt(0);
        content.getChildAt(1).setVisibility(shortLayout?GONE:VISIBLE);
        for(int i=3;i<content.getChildCount();i++){
            android.view.View child=content.getChildAt(i);
            if(child instanceof CheckBox){((CheckBox)child).setMinHeight(dp(shortLayout?36:44));continue;}
            if(!(child instanceof TextView))continue;
            TextView text=(TextView)child;boolean heading=face.equals(text.getTypeface());
            text.setTextSize(shortLayout?(heading?16:10):(heading?19:12));
            LinearLayout.LayoutParams margins=(LinearLayout.LayoutParams)text.getLayoutParams();
            margins.topMargin=dp(heading?(shortLayout?4:8):0);margins.bottomMargin=dp(shortLayout?2:heading?4:5);text.setLayoutParams(margins);
        }
        status.setTextSize(shortLayout?10:12);
        LinearLayout.LayoutParams statusParams=(LinearLayout.LayoutParams)status.getLayoutParams();
        statusParams.topMargin=dp(shortLayout?4:8);statusParams.bottomMargin=dp(shortLayout?4:7);status.setLayoutParams(statusParams);
    }
    private void tryStart(){if(!busy&&(!enabled.isChecked()||!selection().isEmpty()))actions.start();}
    private Set<String> selection(){Set<String> ids=new HashSet<>();for(Map.Entry<String,CheckBox> e:tracks.entrySet())if(e.getValue().isChecked())ids.add(e.getKey());return ids;}
    private void selectAll(boolean checked){updating=true;for(CheckBox c:tracks.values())c.setChecked(checked);updating=false;actions.tracks(selection());refresh();}
    private void refresh(){
        boolean usable=!busy;
        for(CheckBox c:tracks.values())c.setEnabled(usable);all.setEnabled(usable);clear.setEnabled(usable);
        int selected=selection().size();count.setText(GameLanguage.text(selected+" / 39 selected"));
        start.setEnabled(!busy&&(!enabled.isChecked()||selected>0));
        if(cached&&!busy){status.setText(GameLanguage.text(enabled.isChecked()&&selected==0?"Select a track, or turn Music off to start.":"Saved automatically · Ready offline"));status.setTextColor(MUTED);}
    }
    void setCached(boolean ready,boolean on){
        cached=ready;updating=true;enabled.setChecked(ready&&on);updating=false;
        enabled.setEnabled(ready&&!busy);download.setText(GameLanguage.text(ready?"SAVE & BACK":"DOWNLOAD MUSIC"));
        download.setContentDescription(download.getText());status.setText(GameLanguage.text(ready?"Saved automatically · Ready offline":"Choose tracks, then download Music. Normal play needs no download."));refresh();
    }
    void progress(long bytes,boolean verifying){
        busy=true;enabled.setEnabled(false);progress.setVisibility(VISIBLE);progress.setIndeterminate(verifying);
        progress.setProgress((int)(bytes*1000/MusicPackStore.BYTES));download.setEnabled(false);
        download.setText(GameLanguage.text("PREPARING MUSIC…"));back.setText(GameLanguage.text("CANCEL DOWNLOAD"));back.setOnClickListener(v->{actions.cancel();paused();});refresh();
        status.setText(GameLanguage.text(verifying?"Verifying your Music download…":String.format(java.util.Locale.ROOT,"Downloading Music · %d%% · %.1f / 109.4 MiB",bytes*100/MusicPackStore.BYTES,bytes/1048576.0)));
    }
    private void idle(){busy=false;progress.setVisibility(GONE);download.setEnabled(true);enabled.setEnabled(cached);back.setText(GameLanguage.text("BACK"));back.setOnClickListener(v->{actions.cancel();actions.close();});refresh();}
    void paused(){idle();download.setText(GameLanguage.text("RESUME DOWNLOAD"));status.setText(GameLanguage.text("Download paused. Your progress is saved."));}
    void ready(boolean on){idle();setCached(true,on);}
    void failed(String message){idle();status.setText(GameLanguage.text(message));status.setTextColor(0xFFFFAE9F);download.setText(GameLanguage.text("RETRY DOWNLOAD"));}
    private void add(LinearLayout parent,TextView view,int top,int bottom){LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);p.topMargin=dp(top);p.bottomMargin=dp(bottom);parent.addView(view,p);}
    private TextView text(String value,int size,int color){TextView t=new TextView(getContext());t.setText(GameLanguage.text(value));t.setTextSize(size);t.setTextColor(color);t.setIncludeFontPadding(false);return t;}
    private Button button(String value,boolean primary){Button b=new Button(getContext());b.setText(GameLanguage.text(value));b.setTextColor(INK);b.setTypeface(face);b.setTextSize(14);b.setAllCaps(false);b.setPadding(dp(10),0,dp(10),0);GradientDrawable bg=new GradientDrawable();bg.setColor(primary?TowersTheme.PRIMARY:TowersTheme.CONTROL);bg.setCornerRadius(dp(5));bg.setStroke(dp(1),primary?CYAN:0xFF566C70);b.setBackground(bg);return b;}
    private int dp(int value){return Math.round(value*getResources().getDisplayMetrics().density);}
}
