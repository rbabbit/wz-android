package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.accessibility.AccessibilityManager;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.ScrollView;
import android.widget.TextView;

/** Responsive native Home: full-bleed scenery and independently placed original art. */
final class HomeModesView extends FrameLayout {
    private final ImageView background;
    private final ScrollView scroll;
    private final Composition body,footer;
    private final View[] bodyViews=new View[HomeLayout087.STATUS+1],footerViews=new View[5];
    private final Button campaign,settings;
    private final TextView status;
    private final HomeArt087 art;
    private int safeLeft,safeTop,safeRight,safeBottom;
    private HomeLayout087 geometry;
    private float density;

    HomeModesView(Context context,Typeface ignored,GraphicsSetupView.Actions actions,
            Runnable towers,MapLevelCatalog.Level map) {
        super(context);
        density=getResources().getDisplayMetrics().density;
        setClickable(true);setFocusable(false);
        setContentDescription("Home, Warzone 2100 version "+GraphicsSetupView.appVersion(context));
        art=new HomeArt087(context);
        background=new ImageView(context);background.setImageBitmap(art.desk());
        background.setScaleType(ImageView.ScaleType.CENTER_CROP);
        background.setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);
        addView(background,new LayoutParams(-1,-1));
        body=new Composition(context);footer=new Composition(context);
        footer.setBackground(art.rail());
        scroll=new ScrollView(context);scroll.setFillViewport(true);
        scroll.setClipToPadding(true);scroll.setFocusable(false);
        scroll.setDescendantFocusability(FOCUS_AFTER_DESCENDANTS);
        scroll.setVerticalScrollBarEnabled(true);
        scroll.setScrollbarFadingEnabled(false);
        int scrollbarWidth=Math.max(2,Math.round(3*density));
        scroll.setScrollBarSize(scrollbarWidth);
        if (android.os.Build.VERSION.SDK_INT>=29) {
            GradientDrawable thumb=new GradientDrawable();
            thumb.setColor(0xffd9b47a);
            thumb.setSize(scrollbarWidth,Math.round(26*density));
            thumb.setCornerRadius(scrollbarWidth/2f);
            scroll.setVerticalScrollbarThumbDrawable(thumb);
        }
        scroll.addView(body,new ScrollView.LayoutParams(-1,-2));
        addView(scroll,new LayoutParams(-1,-1));addView(footer,new LayoutParams(-1,-1));
        bodyViews[HomeLayout087.BRAND]=image(HomeArt087.BRAND,"Warzone 2100");
        bodyViews[HomeLayout087.TITLE]=image(HomeArt087.TITLE,"Home");
        Button single=destination("Single Player",HomeArt087.SINGLE,()->{});single.setSelected(true);
        single.setContentDescription(GameLanguage.text("Single Player")+", "+GameLanguage.text("Home"));
        bodyViews[HomeLayout087.SINGLE]=single;
        bodyViews[HomeLayout087.MULTI]=destination("Multiplayer",HomeArt087.MULTI,actions::multiplayer);
        String[] modeNames={"Campaign","Tower Rush","Single Player","Tower Defence","Tower Run",
                "Challenge","Maps","Survival","Crystal Skirmish"};
        Runnable[] modeActions={actions::campaign,actions::quickTowers,actions::ffa,towers,actions::mazeEscort,
                actions::challenge,actions::maps,actions::survival,actions::crystalSkirmish};
        for(int i=0;i<modeNames.length;i++) {
            Drawable card=art.modeCard(i,GameLanguage.text(modeNames[i]));
            bodyViews[HomeLayout087.CAMPAIGN+i]=destination(modeNames[i],card,modeActions[i]);
        }
        campaign=(Button)bodyViews[HomeLayout087.CAMPAIGN];
        bodyViews[HomeLayout087.PROJECT]=image(HomeArt087.PROJECT,
                "The Project. Recover pre-war technology. Rebuild civilisation.");
        status=new TextView(context);status.setTextColor(0xff211c13);
        status.setTypeface(Typeface.createFromAsset(context.getAssets(),"warzone/ui/Oswald.ttf"));
        status.setTextSize(16);status.setBackgroundColor(0xffefdab2);
        status.setAccessibilityLiveRegion(ACCESSIBILITY_LIVE_REGION_POLITE);status.setVisibility(GONE);
        bodyViews[HomeLayout087.STATUS]=status;
        for(View view:bodyViews) body.addView(view,new ViewGroup.LayoutParams(0,0));
        footerViews[0]=destination("Guide",HomeArt087.GUIDE,actions::guide);
        footerViews[1]=destination("Hub",HomeArt087.HUB,actions::hub);
        footerViews[2]=destination("About",HomeArt087.ABOUT,actions::about);
        footerViews[3]=destination("Check for updates",HomeArt087.UPDATES,actions::updates);
        settings=destination("Settings",HomeArt087.SETTINGS,actions::settings);footerViews[4]=settings;
        for(View view:footerViews) footer.addView(view,new ViewGroup.LayoutParams(0,0));
        setOnApplyWindowInsetsListener((view,insets)->{
            if(android.os.Build.VERSION.SDK_INT>=30){
                android.graphics.Insets safe=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
                safeLeft=safe.left;safeTop=safe.top;safeRight=safe.right;safeBottom=safe.bottom;
            }else{
                safeLeft=insets.getSystemWindowInsetLeft();safeTop=insets.getSystemWindowInsetTop();
                safeRight=insets.getSystemWindowInsetRight();safeBottom=insets.getSystemWindowInsetBottom();
                if(android.os.Build.VERSION.SDK_INT>=28&&insets.getDisplayCutout()!=null){
                    android.view.DisplayCutout cutout=insets.getDisplayCutout();
                    safeLeft=Math.max(safeLeft,cutout.getSafeInsetLeft());safeTop=Math.max(safeTop,cutout.getSafeInsetTop());
                    safeRight=Math.max(safeRight,cutout.getSafeInsetRight());safeBottom=Math.max(safeBottom,cutout.getSafeInsetBottom());
                }
            }
            requestLayout();return insets;
        });
    }

    private ImageView image(int sprite,String description) {
        ImageView image=new ImageView(getContext());image.setImageDrawable(art.sprite(sprite));
        image.setScaleType(ImageView.ScaleType.FIT_XY);image.setContentDescription(description);
        return image;
    }
    private Button destination(String label,int sprite,Runnable action) {
        return destination(label,art.sprite(sprite),action);
    }
    private Button destination(String label,Drawable artwork,Runnable action) {
        Button button=new Button(getContext());button.setId(View.generateViewId());
        button.setText(GameLanguage.text(label));button.setAllCaps(false);button.setTextColor(Color.TRANSPARENT);
        button.setContentDescription(GameLanguage.text(label));button.setPadding(0,0,0,0);
        button.setMinimumWidth(0);button.setMinWidth(0);button.setMinimumHeight(0);button.setMinHeight(0);
        button.setStateListAnimator(null);button.setElevation(0);button.setBackgroundTintList(null);
        int[][] states={{android.R.attr.state_focused},{android.R.attr.state_pressed},{}};
        ColorStateList feedback=new ColorStateList(states,new int[]{0x66ffb443,0x66ffb443,0x44ffb443});
        button.setBackground(new RippleDrawable(feedback,artwork,null));
        button.setOnClickListener(view->action.run());return button;
    }

    @Override protected void onMeasure(int widthSpec,int heightSpec) {
        // MainActivity handles density/window changes without recreation.
        density=getResources().getDisplayMetrics().density;
        int width=MeasureSpec.getSize(widthSpec),height=MeasureSpec.getSize(heightSpec);
        int availableWidth=Math.max(1,width-safeLeft-safeRight);
        int availableHeight=Math.max(1,height-safeTop-safeBottom);
        geometry=HomeLayout087.calculate(availableWidth/density,availableHeight/density);
        int footerHeight=Math.round(geometry.footerHeight*density);
        body.configure(bodyViews,geometry.body,Math.round(geometry.bodyHeight*density));
        footer.configure(footerViews,geometry.footer,footerHeight+safeBottom);
        background.measure(exact(width),exact(height));
        scroll.measure(exact(availableWidth),exact(Math.max(1,availableHeight-footerHeight)));
        footer.measure(exact(width),exact(footerHeight+safeBottom));
        // Footer scenery is full-bleed; controls keep the same cutout-safe origin as the body.
        footer.originX=safeLeft;
        setMeasuredDimension(width,height);
    }
    @Override protected void onLayout(boolean changed,int left,int top,int right,int bottom) {
        int width=right-left,height=bottom-top,footerHeight=footer.getMeasuredHeight();
        background.layout(0,0,width,height);
        scroll.layout(safeLeft,safeTop,width-safeRight,height-footerHeight);
        footer.layout(0,height-footerHeight,width,height);
    }
    private static int exact(int value){return MeasureSpec.makeMeasureSpec(Math.max(0,value),MeasureSpec.EXACTLY);}
    @Override protected void onAttachedToWindow(){super.onAttachedToWindow();requestApplyInsets();}

    private final class Composition extends ViewGroup {
        private View[] views;private HomeLayout087.Box[] boxes;private int desiredHeight,originX;
        Composition(Context context){super(context);setFocusable(false);setClipChildren(true);}
        void configure(View[] views,HomeLayout087.Box[] boxes,int desiredHeight){
            this.views=views;this.boxes=boxes;this.desiredHeight=desiredHeight;
            forceLayout();
        }
        @Override protected void onMeasure(int ws,int hs){
            if(views!=null)for(int i=0;i<views.length;i++) {
                HomeLayout087.Box b=boxes[i];views[i].measure(exact(Math.round(b.w*density)),exact(Math.round(b.h*density)));
            }
            setMeasuredDimension(MeasureSpec.getSize(ws),resolveSize(desiredHeight,hs));
        }
        @Override protected void onLayout(boolean changed,int l,int t,int r,int b){
            if(views!=null)for(int i=0;i<views.length;i++){
                HomeLayout087.Box box=boxes[i];View view=views[i];
                int x=originX+Math.round(box.x*density),y=Math.round(box.y*density);
                view.layout(x,y,x+view.getMeasuredWidth(),y+view.getMeasuredHeight());
            }
        }
    }

    void setRewardBalance(int amount){}void setSelectedMap(MapLevelCatalog.Level map){}
    void setCampaignBusy(boolean busy){campaign.setEnabled(!busy);campaign.setAlpha(busy?.5f:1f);}
    void showStatus(String message,boolean error){status.setText(GameLanguage.text(message));status.setVisibility(error&&message!=null&&!message.trim().isEmpty()?VISIBLE:GONE);}
    void setArtworkVisible(boolean visible){background.setVisibility(visible?VISIBLE:INVISIBLE);}
    void focusPlayGames(){settings.requestFocus();}
    void focusMode(int mode) {
        View tile=bodyViews[mode];
        if (!tile.isShown()) return;
        if (!tile.isInTouchMode()) tile.requestFocus();
        AccessibilityManager manager=getContext().getSystemService(AccessibilityManager.class);
        if (manager!=null && manager.isTouchExplorationEnabled()) {
            tile.performAccessibilityAction(AccessibilityNodeInfo.ACTION_ACCESSIBILITY_FOCUS,null);
        }
    }
}
