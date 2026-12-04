package com.rbabbit.blocknight.warzone;

import android.app.Activity;
import android.app.Dialog;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.widget.CompoundButton;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.RadioButton;
import android.widget.RadioGroup;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

/** Native, responsive Home settings. Preferences never change native game statistics. */
final class HomeSettingsDialog {
    interface MusicChange { void changed(boolean enabled); }
    private static final int AMBER=0xffb96a00, CREAM=0xffffe4b5, RULE=0xffb18b53;

    static void show(Activity activity,boolean musicEnabled,MusicChange music,Runnable playGames,Runnable supporterPack) {
        Dialog dialog=new Dialog(activity,android.R.style.Theme_Material_Light_NoActionBar_Fullscreen);dialog.requestWindowFeature(Window.FEATURE_NO_TITLE);
        FrameLayout frame=new FrameLayout(activity);int edge=WarTable.dp(activity,5);frame.setPadding(edge,edge,edge,edge);
        ScrollView scroll=new ScrollView(activity);scroll.setBackground(WarTable.paper(activity));scroll.setFillViewport(true);
        scroll.setClipToPadding(false);scroll.setOverScrollMode(View.OVER_SCROLL_IF_CONTENT_SCROLLS);
        scroll.setScrollbarFadingEnabled(false);scroll.setScrollBarSize(WarTable.dp(activity,2));
        frame.addView(scroll,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout content=new LinearLayout(activity);content.setOrientation(LinearLayout.VERTICAL);
        scroll.addView(content,new ScrollView.LayoutParams(-1,-2));
        // Respond to the actual window, including compact phones and subsequent resizes.
        scroll.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            if(r-l==or-ol && b-t==ob-ot && content.getChildCount()>0)return;
            populate(activity,content,r-l,b-t,musicEnabled,music,playGames,supporterPack,dialog);
        });
        dialog.setContentView(frame);Window window=dialog.getWindow();
        if(window!=null){window.setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));window.addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
            window.getDecorView().setSystemUiVisibility(activity.getWindow().getDecorView().getSystemUiVisibility());window.setDimAmount(.6f);}
        dialog.show();if(window!=null)window.setLayout(-1,-1);
    }

    private static void populate(Activity a,LinearLayout content,int width,int height,boolean musicEnabled,
            MusicChange music,Runnable games,Runnable supporter,Dialog dialog) {
        boolean enabled=content.getTag() instanceof Boolean?(Boolean)content.getTag():musicEnabled;content.removeAllViews();
        float density=a.getResources().getDisplayMetrics().density,h=height/density,w=width/density;
        float scale=Math.max(.82f,Math.min(1.3f,h/420f));
        int pad=Math.round(Math.min(48,w*.035f)*density),vertical=WarTable.dp(a,12);content.setPadding(pad,vertical,pad,vertical);
        int usable=Math.max(WarTable.dp(a,supporter==null?410:485),height-2*vertical-WarTable.dp(a,supporter==null?5:6));
        float[] shares=supporter==null?new float[]{.14f,.15f,.19f,.19f,.21f,.12f}:new float[]{.13f,.12f,.17f,.17f,.19f,.11f,.11f};
        int[] heights=new int[shares.length];for(int i=0;i<shares.length;i++)heights[i]=Math.round(usable*shares[i]);

        LinearLayout top=row(a);top.addView(label(a,"Music",26*scale),new LinearLayout.LayoutParams(0,-1,1));
        MusicSwitch toggle=new MusicSwitch(a,scale);toggle.setChecked(enabled);
        toggle.setOnCheckedChangeListener((button,checked)->{content.setTag(checked);music.changed(checked);});
        top.addView(toggle,new LinearLayout.LayoutParams(WarTable.dp(a,Math.round(104*scale)),-1));
        TextView close=label(a,"×",46*scale);close.setGravity(Gravity.CENTER);close.setContentDescription(GameLanguage.text("Close settings"));
        close.setBackground(ripple());close.setClickable(true);close.setFocusable(true);close.setOnClickListener(v->dialog.dismiss());
        LinearLayout.LayoutParams closeSize=new LinearLayout.LayoutParams(WarTable.dp(a,Math.max(48,Math.round(52*scale))),-1);closeSize.leftMargin=WarTable.dp(a,Math.round(26*scale));
        top.addView(close,closeSize);add(content,top,heights[0]);rule(a,content);

        Segments interfaces=new Segments(a,new String[]{"Original UI","Command Wheel"},InGameUiSettings.commandWheel(a)?1:0,22*scale,
                index->InGameUiSettings.setCommandWheel(a,index==1));
        add(content,setting(a,"Interface",null,interfaces,null,scale),heights[1]);rule(a,content);
        Segments units=new Segments(a,new String[]{"1×","2×","3×"},UnitVisualSettings.scale(a)-1,22*scale,index->UnitVisualSettings.setScale(a,index+1));
        add(content,setting(a,"Unit visual size",null,units,"Trucks: maximum 1.5×. Applies next game.",scale),heights[2]);rule(a,content);

        Segments structures=new Segments(a,new String[]{"1×","2×","3×"},StructureVisualSettings.scale(a)-1,22*scale,index->StructureVisualSettings.setScale(a,index+1));
        add(content,setting(a,"Structure size","Defences only",structures,"Applies when you next open a game.",scale),heights[3]);rule(a,content);

        LinearLayout menu=new LinearLayout(a);menu.setOrientation(LinearLayout.VERTICAL);
        menu.addView(new MenuSlider(a,scale),new LinearLayout.LayoutParams(-1,0,1));
        LinearLayout endpoints=row(a);endpoints.addView(body(a,"1 = normal size",16*scale),new LinearLayout.LayoutParams(0,-2,1));
        TextView largest=body(a,"10 = largest",16*scale);largest.setGravity(Gravity.END);endpoints.addView(largest,new LinearLayout.LayoutParams(0,-2,1));
        menu.addView(endpoints,new LinearLayout.LayoutParams(-1,-2));menu.setPadding(0,0,0,WarTable.dp(a,8));
        add(content,setting(a,"Menu item size","Menu pictures and cards",menu,null,scale),heights[4]);rule(a,content);
        add(content,account(a,"Play Games",R.drawable.ic_play_games,scale,()->{dialog.dismiss();games.run();}),heights[5]);rule(a,content);
        if(supporter!=null){add(content,account(a,"Supporter Pack",R.drawable.wt_medal,scale,()->{dialog.dismiss();supporter.run();}),heights[6]);rule(a,content);}
    }

    private static LinearLayout row(Context c){LinearLayout l=new LinearLayout(c);l.setGravity(Gravity.CENTER_VERTICAL);return l;}
    private static TextView label(Context c,String text,float size){TextView v=new TextView(c);v.setText(GameLanguage.text(text));v.setTextSize(size);
        v.setTextColor(WarTable.INK);v.setTypeface(size>=20?WarTable.face(c):WarTable.regular(c));v.setIncludeFontPadding(false);v.setGravity(Gravity.CENTER_VERTICAL);return v;}
    private static TextView body(Context c,String text,float size){TextView v=label(c,text,size);v.setTypeface(WarTable.regular(c));return v;}
    private static LinearLayout setting(Context c,String name,String helper,View control,String hint,float scale){
        LinearLayout row=row(c),left=new LinearLayout(c),right=new LinearLayout(c);left.setOrientation(LinearLayout.VERTICAL);left.setGravity(Gravity.CENTER_VERTICAL);
        left.addView(label(c,name,26*scale),new LinearLayout.LayoutParams(-1,-2));if(helper!=null)left.addView(body(c,helper,16*scale),new LinearLayout.LayoutParams(-1,-2));
        row.addView(left,new LinearLayout.LayoutParams(0,-1,.285f));right.setOrientation(LinearLayout.VERTICAL);right.setGravity(Gravity.CENTER_VERTICAL);
        right.addView(control,new LinearLayout.LayoutParams(-1,helper!=null&&hint==null?-1:WarTable.dp(c,Math.max(44,Math.round(44*scale)))));
        if(hint!=null){TextView text=body(c,hint,16*scale);text.setPadding(0,WarTable.dp(c,4),0,0);right.addView(text,new LinearLayout.LayoutParams(-1,-2));
            if(helper==null)left.addView(new View(c),new LinearLayout.LayoutParams(1,text.getLineHeight()+text.getPaddingTop()));}
        row.addView(right,new LinearLayout.LayoutParams(0,-1,.715f));return row;
    }
    private static View account(Context c,String text,int icon,float scale,Runnable action){
        LinearLayout row=row(c);ImageView image=new ImageView(c);image.setImageResource(icon);image.setImageTintList(ColorStateList.valueOf(WarTable.INK));
        int size=WarTable.dp(c,Math.round(42*scale));row.addView(image,new LinearLayout.LayoutParams(size,size));
        TextView name=label(c,text,26*scale);name.setPadding(WarTable.dp(c,Math.round(20*scale)),0,0,0);row.addView(name,new LinearLayout.LayoutParams(0,-1,1));
        ImageView arrow=new ImageView(c);arrow.setImageResource(R.drawable.wt_caret_right);arrow.setScaleType(ImageView.ScaleType.CENTER_INSIDE);
        row.addView(arrow,new LinearLayout.LayoutParams(WarTable.dp(c,Math.round(30*scale)),WarTable.dp(c,Math.round(34*scale))));
        row.setContentDescription(GameLanguage.text(text));row.setClickable(true);row.setFocusable(true);row.setBackground(ripple());row.setOnClickListener(v->action.run());return row;
    }
    private static void add(LinearLayout parent,View child,int height){parent.addView(child,new LinearLayout.LayoutParams(-1,height));}
    private static void rule(Context c,LinearLayout content){View v=new View(c);v.setBackgroundColor(RULE);add(content,v,WarTable.dp(c,1));}
    private static RippleDrawable ripple(){return new RippleDrawable(ColorStateList.valueOf(0x22b96a00),new ColorDrawable(Color.TRANSPARENT),new ColorDrawable(Color.WHITE));}
    private interface Selection {void changed(int index);}

    private static final class Segments extends RadioGroup {
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        Segments(Context c,String[] labels,int selected,float size,Selection selection){super(c);setOrientation(HORIZONTAL);setGravity(Gravity.CENTER_VERTICAL);
            GradientDrawable shape=new GradientDrawable();shape.setColor(Color.TRANSPARENT);shape.setCornerRadius(WarTable.dp(c,6));setBackground(shape);setClipToOutline(true);
            for(int i=0;i<labels.length;i++){RadioButton b=new RadioButton(c);b.setId(View.generateViewId());b.setButtonDrawable(null);b.setText(GameLanguage.text(labels[i]));
                b.setTextSize(size);b.setTypeface(WarTable.face(c));b.setGravity(Gravity.CENTER);b.setIncludeFontPadding(false);b.setPadding(0,0,0,0);
                b.setMinWidth(0);b.setMinimumWidth(0);b.setMinimumHeight(0);b.setMinHeight(0);b.setBackgroundTintList(null);addView(b,new RadioGroup.LayoutParams(0,-1,1));if(i==selected)check(b.getId());}
            setOnCheckedChangeListener((group,id)->{paintSelection();selection.changed(indexOfChild(findViewById(id)));});paintSelection();
        }
        void paintSelection(){for(int i=0;i<getChildCount();i++){RadioButton b=(RadioButton)getChildAt(i);b.setTextColor(b.isChecked()?CREAM:WarTable.INK);
            b.setBackground(new RippleDrawable(ColorStateList.valueOf(0x22ffffff),new ColorDrawable(b.isChecked()?AMBER:Color.TRANSPARENT),new ColorDrawable(Color.WHITE)));}}
        @Override protected void dispatchDraw(Canvas canvas){super.dispatchDraw(canvas);p.setColor(WarTable.INK);p.setStrokeWidth(WarTable.dp(getContext(),1));p.setStyle(Paint.Style.STROKE);float inset=p.getStrokeWidth()/2;
            canvas.drawRoundRect(new RectF(inset,inset,getWidth()-inset,getHeight()-inset),WarTable.dp(getContext(),6),WarTable.dp(getContext(),6),p);
            for(int i=1;i<getChildCount();i++){float x=getChildAt(i).getLeft();canvas.drawLine(x,0,x,getHeight(),p);}p.setStyle(Paint.Style.FILL);}
    }
    private static final class MusicSwitch extends CompoundButton {
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);final float scale;
        MusicSwitch(Context c,float scale){super(c);this.scale=scale;setButtonDrawable(null);setBackground(ripple());setContentDescription(GameLanguage.text("Music"));setFocusable(true);setClickable(true);}
        @Override public CharSequence getAccessibilityClassName(){return android.widget.Switch.class.getName();}
        @Override protected void onDraw(Canvas canvas){float h=WarTable.dp(getContext(),Math.round(42*scale)),top=(getHeight()-h)/2,w=getWidth(),r=h/2;
            p.setColor(isChecked()?AMBER:0xff8d6e43);canvas.drawRoundRect(0,top,w,top+h,r,r,p);float cx=isChecked()?w-r:r;
            p.setColor(0xff6f522f);canvas.drawCircle(cx,top+r+WarTable.dp(getContext(),1),r-3,p);p.setColor(CREAM);canvas.drawCircle(cx,top+r,r-4,p);
            p.setTypeface(WarTable.face(getContext()));p.setTextSize(WarTable.dp(getContext(),Math.round(20*scale)));p.setTextAlign(Paint.Align.CENTER);
            Paint.FontMetrics fm=p.getFontMetrics();canvas.drawText(GameLanguage.text(isChecked()?"ON":"OFF"),isChecked()?(w-h)/2:(w+h)/2,top+r-(fm.ascent+fm.descent)/2,p);}
        @Override public void setChecked(boolean value){super.setChecked(value);invalidate();}
    }
    /** Real SeekBar: physical touch, keyboard and accessibility share the same ten saved steps. */
    private static final class MenuSlider extends SeekBar {
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);final float scale;
        MenuSlider(Context c,float scale){super(c);this.scale=scale;setMin(1);setMax(10);setKeyProgressIncrement(1);setProgress(MenuItemSettings.level(c));
            setPadding(WarTable.dp(c,24),0,WarTable.dp(c,24),0);setThumb(null);setProgressDrawable(new ColorDrawable(Color.TRANSPARENT));setSplitTrack(false);describe();
            setOnSeekBarChangeListener(new OnSeekBarChangeListener(){public void onProgressChanged(SeekBar b,int value,boolean user){if(user)MenuItemSettings.setLevel(c,value);describe();invalidate();}public void onStartTrackingTouch(SeekBar b){}public void onStopTrackingTouch(SeekBar b){}});}
        private void describe(){setContentDescription(GameLanguage.text("Menu item size")+", "+getProgress()+" / 10");}
        @Override protected void onDraw(Canvas canvas){float left=getPaddingLeft(),right=getWidth()-getPaddingRight(),y=getHeight()*.76f,step=(right-left)/9f,r=WarTable.dp(getContext(),5),track=WarTable.dp(getContext(),7);
            p.setStrokeWidth(track);p.setStrokeCap(Paint.Cap.ROUND);p.setColor(0xff957349);canvas.drawLine(left,y,right,y,p);p.setColor(AMBER);float thumb=left+(getProgress()-1)*step;canvas.drawLine(left,y,thumb,y,p);
            p.setStrokeCap(Paint.Cap.BUTT);p.setTypeface(WarTable.face(getContext()));p.setTextSize(WarTable.dp(getContext(),Math.round(18*scale)));p.setTextAlign(Paint.Align.CENTER);
            for(int i=1;i<=10;i++){float x=left+(i-1)*step;p.setColor(WarTable.INK);if(i!=getProgress())canvas.drawText(String.valueOf(i),x,y-WarTable.dp(getContext(),14),p);
                p.setColor(WarTable.INK);canvas.drawCircle(x,y,r+1,p);p.setColor(CREAM);canvas.drawCircle(x,y,r,p);}
            p.setColor(AMBER);float bw=WarTable.dp(getContext(),36),bh=WarTable.dp(getContext(),23),bottom=y-WarTable.dp(getContext(),23);
            canvas.drawRoundRect(thumb-bw/2,bottom-bh,thumb+bw/2,bottom,WarTable.dp(getContext(),3),WarTable.dp(getContext(),3),p);
            Path tip=new Path();tip.moveTo(thumb-4,bottom);tip.lineTo(thumb+4,bottom);tip.lineTo(thumb,bottom+7);tip.close();canvas.drawPath(tip,p);
            p.setColor(CREAM);Paint.FontMetrics fm=p.getFontMetrics();canvas.drawText(String.valueOf(getProgress()),thumb,bottom-bh/2-(fm.ascent+fm.descent)/2,p);
            p.setColor(AMBER);canvas.drawCircle(thumb,y,r*1.85f+1,p);p.setColor(CREAM);canvas.drawCircle(thumb,y,r*1.85f-1,p);}
    }
    private HomeSettingsDialog() {}
}
