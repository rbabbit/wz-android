package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Rect;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.RippleDrawable;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.TouchDelegate;
import android.webkit.WebView;
import android.widget.*;

/** Native measured page layout. Artwork never supplies control coordinates. */
final class WarTableScene extends ViewGroup {
    private final ScrollView viewport;
    private final PageBody page;
    private final Button footerBack;
    private final TextView footerTagline;
    private View backAction;
    private PanePair pair;
    private int insetLeft,insetTop,insetRight,insetBottom;
    private int contentWidth,contentHeight,contentLeft,contentTop;
    private int heightLimit=480,widthLimit=1120;
    private boolean parentInsets;

    WarTableScene(Context context){
        super(context);setBackground(WarTable.desk(context));setClipChildren(true);
        viewport=new ScrollView(context);viewport.setFillViewport(true);viewport.setOverScrollMode(OVER_SCROLL_NEVER);
        viewport.setClipToPadding(false);viewport.setFocusable(false);
        page=new PageBody(context);viewport.addView(page,new ScrollView.LayoutParams(-1,-2));addView(viewport);
        footerBack=new Button(context);control(footerBack,14);footerBack.setText("‹ BACK");footerBack.setTag("wt-footer");
        footerBack.setTextColor(0xffeee2bf);footerBack.setBackgroundTintList(null);
        footerBack.setBackground(new RippleDrawable(ColorStateList.valueOf(0x33eee2bf),WarTable.footerPlate(context),null));
        footerBack.setPadding(dp(6),0,dp(6),0);footerBack.setSingleLine(true);
        footerBack.setContentDescription("Back to previous page");footerBack.setOnClickListener(v->{if(backAction!=null)backAction.performClick();});
        addView(footerBack);
        footerTagline=new TextView(context);footerTagline.setText("STRATEGY BY DESIGN");footerTagline.setTag("wt-footer");
        footerTagline.setContentDescription("Strategy by Design");footerTagline.setTextColor(0xffeee2bf);footerTagline.setTypeface(WarTable.face(context));
        footerTagline.setGravity(Gravity.CENTER);footerTagline.setIncludeFontPadding(false);footerTagline.setSingleLine(true);footerTagline.setLetterSpacing(.035f);
        footerTagline.setAutoSizeTextTypeUniformWithConfiguration(11,14,1,TypedValue.COMPLEX_UNIT_SP);addView(footerTagline);
        setOnApplyWindowInsetsListener((v,i)->{
            if(!parentInsets){
                if(android.os.Build.VERSION.SDK_INT>=30){android.graphics.Insets n=i.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());insetLeft=n.left;insetTop=n.top;insetRight=n.right;insetBottom=n.bottom;}
                else{insetLeft=i.getSystemWindowInsetLeft();insetTop=i.getSystemWindowInsetTop();insetRight=i.getSystemWindowInsetRight();insetBottom=i.getSystemWindowInsetBottom();
                    if(android.os.Build.VERSION.SDK_INT>=28&&i.getDisplayCutout()!=null){insetLeft=Math.max(insetLeft,i.getDisplayCutout().getSafeInsetLeft());insetTop=Math.max(insetTop,i.getDisplayCutout().getSafeInsetTop());insetRight=Math.max(insetRight,i.getDisplayCutout().getSafeInsetRight());insetBottom=Math.max(insetBottom,i.getDisplayCutout().getSafeInsetBottom());}}
            }
            requestLayout();return i;
        });
    }
    private int dp(int value){return WarTable.dp(getContext(),value);}
    private static void detach(View v){if(v!=null&&v.getParent() instanceof ViewGroup)((ViewGroup)v.getParent()).removeView(v);}
    void chrome(String title,View back){setContentDescription(title);detach(back);backAction=back;footerBack.setVisibility(back==null?GONE:VISIBLE);}
    void parentHandlesInsets(){parentInsets=true;insetLeft=insetTop=insetRight=insetBottom=0;}
    void heightLimit(int value){if(heightLimit!=value){heightLimit=value;requestLayout();}}
    void reader(View value){heightLimit=0;widthLimit=1280;page(panel(value,null));}
    void page(View value,View...actions){
        detach(value);page.removeAllViews();page.main=value;page.toolbar=actions.length==0?null:new FlowRow(getContext(),actions);
        if(page.toolbar!=null)page.addView(page.toolbar);page.addView(value);requestLayout();
        post(()->WarTable.style(page));
    }
    View split(View left,View right){return split(left,right,.54f,.42f);}
    View split(View left,View right,float wide,float compact){pair=new PanePair(left,right,wide,compact);return pair;}
    void detailVisible(boolean visible){if(pair!=null){pair.right.setVisibility(visible?VISIBLE:GONE);pair.requestLayout();}}
    LinearLayout column(View...items){LinearLayout value=new LinearLayout(getContext());value.setOrientation(LinearLayout.VERTICAL);for(View v:items)if(v!=null)add(value,v,-2);return value;}
    void add(LinearLayout column,View value,int height){
        detach(value);LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,height<0?height:dp(height));
        if(column.getChildCount()>0)p.topMargin=dp(8);column.addView(value,p);
    }
    void fill(LinearLayout column,View value){
        detach(value);LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,0,1);if(column.getChildCount()>0)p.topMargin=dp(8);column.addView(value,p);
    }
    LinearLayout panel(View content,View footer){
        LinearLayout panel=column();panel.setBackground(WarTable.paper(getContext()));int p=dp(14);panel.setPadding(p,p,p,p);
        fill(panel,content);if(footer!=null)add(panel,footer,-2);return panel;
    }
    ScrollView scroll(View value){
        detach(value);ScrollView scroll=new ScrollView(getContext());scroll.setFillViewport(false);scroll.setOverScrollMode(OVER_SCROLL_NEVER);
        scroll.setVerticalScrollBarEnabled(true);scroll.setScrollbarFadingEnabled(false);scroll.setVerticalFadingEdgeEnabled(true);scroll.setFadingEdgeLength(dp(10));
        scroll.addView(value,new ScrollView.LayoutParams(-1,-2));return scroll;
    }
    View unscroll(ScrollView scroll){View value=scroll.getChildAt(0);scroll.removeView(value);return value;}
    LinearLayout footer(View...items){LinearLayout result=column();for(View value:items){if(value==null)continue;if(value instanceof Button)control((Button)value,16);add(result,value,48);}return result;}
    View actions(View...items){return new FlowRow(getContext(),items);}
    View groupChoices(Button...items){return new ViewGroup(getContext()){
        int columns,cellWidth;
        {for(Button value:items){detach(value);control(value,14);addView(value);}}
        @Override protected void onMeasure(int ws,int hs){
            int w=MeasureSpec.getSize(ws);columns=w<dp(400)?2:4;cellWidth=Math.max(1,(w-dp(6)*(columns-1))/columns);
            for(Button value:items)value.measure(exact(cellWidth),exact(dp(48)));
            int rows=(items.length+columns-1)/columns;setMeasuredDimension(w,rows*dp(48)+(rows-1)*dp(6));
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int b){
            for(int i=0;i<items.length;i++){int x=(i%columns)*(cellWidth+dp(6)),y=(i/columns)*dp(54);items[i].layout(x,y,x+cellWidth,y+dp(48));}
        }
    };}
    LinearLayout row(View...items){
        LinearLayout row=new LinearLayout(getContext());row.setGravity(Gravity.CENTER_VERTICAL);
        for(View value:items){detach(value);LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,dp(48),1);if(row.getChildCount()>0)p.leftMargin=dp(6);row.addView(value,p);if(value instanceof Button){control((Button)value,14);if(items.length>=4)value.setPadding(dp(4),dp(4),dp(4),dp(4));}}
        return row;
    }
    View pager(View previous,TextView position,View next){
        FrameLayout center=new FrameLayout(getContext()){
            @Override protected void onMeasure(int ws,int hs){
                if(getChildCount()>0)getChildAt(0).getLayoutParams().width=Math.min(dp(232),MeasureSpec.getSize(ws));
                super.onMeasure(ws,hs);
            }
        };LinearLayout row=new LinearLayout(getContext());row.setGravity(Gravity.CENTER_VERTICAL);
        detach(previous);detach(position);detach(next);
        if(previous instanceof Button)control((Button)previous,22);if(next instanceof Button)control((Button)next,22);text(position,14,true);position.setGravity(Gravity.CENTER);
        row.addView(previous,new LinearLayout.LayoutParams(dp(48),dp(48)));row.addView(position,new LinearLayout.LayoutParams(0,dp(48),1));row.addView(next,new LinearLayout.LayoutParams(dp(48),dp(48)));
        center.addView(row,new FrameLayout.LayoutParams(dp(232),dp(48),Gravity.CENTER));return center;
    }
    View field(String label,View editor,View extra){
        LinearLayout row=new LinearLayout(getContext());row.setGravity(Gravity.CENTER_VERTICAL);TextView name=label(label,13,true);
        row.addView(name,new LinearLayout.LayoutParams(dp(72),-2));detach(editor);LinearLayout.LayoutParams input=new LinearLayout.LayoutParams(0,dp(48),1);input.leftMargin=dp(6);row.addView(editor,input);
        if(extra!=null){detach(extra);if(extra instanceof Button)control((Button)extra,13);LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(dp(84),dp(48));p.leftMargin=dp(6);row.addView(extra,p);}return row;
    }
    TextView label(String value,int size,boolean heading){TextView text=new TextView(getContext());text.setText(value);text(text,size,heading);return text;}
    void text(TextView value,int size,boolean heading){
        value.setTag(heading?"wt-heading":"wt-body");value.setTypeface(heading?WarTable.face(getContext()):WarTable.body(getContext()));value.setTextColor(WarTable.INK);
        value.setTextSize(TypedValue.COMPLEX_UNIT_SP,size);value.setIncludeFontPadding(false);
        if(!(value instanceof Button)&&!(value instanceof EditText)){value.setMaxLines(Integer.MAX_VALUE);value.setEllipsize(null);}
    }
    Button button(String value,boolean primary,Runnable action){
        Button button=new Button(getContext());button.setText(value);control(button,16);
        button.setBackground(new RippleDrawable(ColorStateList.valueOf(0x33e9a031),WarTable.plate(getContext(),primary),null));button.setContentDescription(value.replace("\n"," "));button.setOnClickListener(v->action.run());return button;
    }
    void control(Button value,int sp){
        value.setAllCaps(false);value.setAutoSizeTextTypeWithDefaults(TextView.AUTO_SIZE_TEXT_TYPE_NONE);value.setTextSize(TypedValue.COMPLEX_UNIT_SP,sp);value.setTypeface(WarTable.face(getContext()));
        value.setMinWidth(0);value.setMinimumWidth(0);value.setMinHeight(0);value.setMinimumHeight(0);value.setIncludeFontPadding(false);value.setPadding(dp(10),dp(4),dp(10),dp(4));value.setStateListAnimator(null);value.setElevation(0);
        value.setSingleLine(false);value.setMaxLines(2);value.setEllipsize(null);
    }
    ImageView art(int id){ImageView value=new ImageView(getContext());value.setImageDrawable(ReferenceArt088.hero(getContext(),id==R.drawable.war_table_maze));value.setScaleType(ImageView.ScaleType.FIT_CENTER);value.setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);return value;}
    ImageView image(Drawable image){ImageView value=new ImageView(getContext());value.setImageDrawable(image);value.setScaleType(ImageView.ScaleType.FIT_CENTER);value.setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);return value;}
    @Override protected void onMeasure(int widthSpec,int heightSpec){
        int w=MeasureSpec.getSize(widthSpec),h=MeasureSpec.getSize(heightSpec),safeW=Math.max(1,w-insetLeft-insetRight),safeH=Math.max(1,h-insetTop-insetBottom);
        int margin=dp(safeW/getResources().getDisplayMetrics().density>=1000?24:16);
        contentWidth=Math.max(1,Math.min(safeW-margin*2,dp(widthLimit)));
        int available=Math.max(1,safeH-dp(12)-dp(40));contentHeight=heightLimit>0?Math.min(available,dp(heightLimit)):available;
        contentLeft=insetLeft+(safeW-contentWidth)/2;contentTop=insetTop+dp(12)+(available-contentHeight)/2;
        viewport.measure(exact(contentWidth),exact(contentHeight));
        int backWidth=dp(84),faceHeight=dp(22),left=insetLeft+margin;
        footerBack.measure(exact(backWidth),exact(faceHeight));
        int symmetric=Math.max(left+backWidth+dp(16),insetRight+margin);
        footerTagline.measure(exact(Math.min(dp(300),Math.max(0,w-2*symmetric))),exact(faceHeight));
        setMeasuredDimension(w,h);
    }
    @Override protected void onLayout(boolean changed,int l,int t,int r,int b){
        viewport.layout(contentLeft,contentTop,contentLeft+contentWidth,contentTop+contentHeight);
        int safeWidth=getWidth()-insetLeft-insetRight,margin=dp(safeWidth/getResources().getDisplayMetrics().density>=1000?24:16);
        int left=insetLeft+margin,bottom=getHeight()-insetBottom,top=bottom-dp(25);
        footerBack.layout(left,top,left+footerBack.getMeasuredWidth(),top+footerBack.getMeasuredHeight());
        int labelLeft=(getWidth()-footerTagline.getMeasuredWidth())/2;
        footerTagline.layout(labelLeft,top,labelLeft+footerTagline.getMeasuredWidth(),top+footerTagline.getMeasuredHeight());
        // Expand into the existing empty gutter without enlarging the visible rail.
        setTouchDelegate(new TouchDelegate(new Rect(left,Math.max(0,bottom-dp(48)),left+footerBack.getMeasuredWidth(),bottom),footerBack));
    }
    private static int exact(int value){return MeasureSpec.makeMeasureSpec(Math.max(0,value),MeasureSpec.EXACTLY);}
    @Override protected void onAttachedToWindow(){super.onAttachedToWindow();requestApplyInsets();}

    private final class PageBody extends ViewGroup {
        View main;FlowRow toolbar;int mainTop,mainHeight;
        PageBody(Context c){super(c);}
        @Override protected void onMeasure(int widthSpec,int heightSpec){
            int w=MeasureSpec.getSize(widthSpec),top=0;
            if(toolbar!=null){toolbar.measure(exact(w),MeasureSpec.makeMeasureSpec(contentHeight,MeasureSpec.AT_MOST));top=toolbar.getMeasuredHeight()+dp(8);}
            mainTop=top;mainHeight=Math.max(1,contentHeight-top);
            if(main instanceof PanePair&&w<dp(560))mainHeight=Math.max(mainHeight,dp(680));
            if(main!=null)main.measure(exact(w),exact(mainHeight));setMeasuredDimension(w,Math.max(contentHeight,top+mainHeight));
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int b){if(toolbar!=null)toolbar.layout(0,0,getWidth(),toolbar.getMeasuredHeight());if(main!=null)main.layout(0,mainTop,getWidth(),mainTop+mainHeight);}
        @Override public boolean onInterceptTouchEvent(MotionEvent event){
            if(event.getActionMasked()==MotionEvent.ACTION_DOWN&&ownsScroll(this,event.getX(),event.getY()))getParent().requestDisallowInterceptTouchEvent(true);return false;
        }
        private boolean ownsScroll(ViewGroup group,float x,float y){
            for(int i=group.getChildCount()-1;i>=0;i--){View v=group.getChildAt(i);if(v.getVisibility()!=VISIBLE||x<v.getLeft()||x>=v.getRight()||y<v.getTop()||y>=v.getBottom())continue;
                if((v instanceof ScrollView||v instanceof AbsListView||v instanceof WebView)&&(v.canScrollVertically(1)||v.canScrollVertically(-1)))return true;
                if(v instanceof ViewGroup&&ownsScroll((ViewGroup)v,x-v.getLeft()+v.getScrollX(),y-v.getTop()+v.getScrollY()))return true;}
            return false;
        }
    }
    private final class PanePair extends ViewGroup {
        final View left,right;final float wide,compact;int leftWidth,leftHeight;boolean vertical;
        PanePair(View left,View right,float wide,float compact){super(WarTableScene.this.getContext());this.left=left;this.right=right;this.wide=wide;this.compact=compact;detach(left);detach(right);addView(left);addView(right);}
        @Override protected void onMeasure(int ws,int hs){
            int w=MeasureSpec.getSize(ws),h=MeasureSpec.getSize(hs),gap=dp(16);vertical=w<dp(560);
            if(right.getVisibility()==GONE){leftWidth=w;leftHeight=h;left.measure(exact(w),exact(h));}
            else if(vertical){leftWidth=w;leftHeight=Math.round((h-gap)*.44f);left.measure(exact(w),exact(leftHeight));right.measure(exact(w),exact(h-gap-leftHeight));}
            else{float fraction=Math.max(0,Math.min(1,(w/getResources().getDisplayMetrics().density-720)/280));float share=compact+(wide-compact)*fraction;leftWidth=Math.round((w-gap)*share);leftHeight=h;left.measure(exact(leftWidth),exact(h));right.measure(exact(w-gap-leftWidth),exact(h));}
            setMeasuredDimension(w,h);
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int b){left.layout(0,0,leftWidth,leftHeight);if(right.getVisibility()!=GONE){int x=vertical?0:leftWidth+dp(16),y=vertical?leftHeight+dp(16):0;right.layout(x,y,x+right.getMeasuredWidth(),y+right.getMeasuredHeight());}}
    }
    private final class FlowRow extends ViewGroup {
        FlowRow(Context c,View...values){super(c);for(View v:values){detach(v);addView(v);}}
        @Override protected void onMeasure(int ws,int hs){
            int w=MeasureSpec.getSize(ws),x=0,y=0,rowH=0,gap=dp(8);
            for(int i=0;i<getChildCount();i++){
                View v=getChildAt(i);if(v.getVisibility()==GONE)continue;int maxWidth=Math.min(w,dp(v instanceof Button?216:v instanceof ImageButton?112:360));
                if(v instanceof Button)control((Button)v,14);
                v.measure(MeasureSpec.makeMeasureSpec(maxWidth,MeasureSpec.AT_MOST),v instanceof TextView&&!(v instanceof Button)&&!(v instanceof EditText)?MeasureSpec.makeMeasureSpec(dp(96),MeasureSpec.AT_MOST):exact(dp(48)));
                int cw=v instanceof Button?Math.max(dp(120),v.getMeasuredWidth()):v instanceof ImageButton?dp(112):v.getMeasuredWidth();cw=Math.min(w,cw);int ch=Math.max(dp(48),v.getMeasuredHeight());v.measure(exact(cw),exact(ch));
                if(x>0&&x+cw>w){y+=rowH+gap;x=0;rowH=0;}x+=cw+gap;rowH=Math.max(rowH,ch);
            }
            setMeasuredDimension(w,y+rowH);
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int b){int x=0,y=0,rowH=0,gap=dp(8);for(int i=0;i<getChildCount();i++){View v=getChildAt(i);if(v.getVisibility()==GONE)continue;if(x>0&&x+v.getMeasuredWidth()>getWidth()){y+=rowH+gap;x=0;rowH=0;}v.layout(x,y,x+v.getMeasuredWidth(),y+v.getMeasuredHeight());x+=v.getMeasuredWidth()+gap;rowH=Math.max(rowH,v.getMeasuredHeight());}}
    }
}
