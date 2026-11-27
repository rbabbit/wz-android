package com.rbabbit.blocknight.warzone;

import android.app.Activity;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.RippleDrawable;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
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
    private final View[] bodyViews=new View[11],footerViews=new View[7];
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
        scroll.addView(body,new ScrollView.LayoutParams(-1,-2));
        addView(scroll,new LayoutParams(-1,-1));addView(footer,new LayoutParams(-1,-1));
        bodyViews[HomeLayout087.BRAND]=image(HomeArt087.BRAND,"Warzone 2100");
        bodyViews[HomeLayout087.TITLE]=image(HomeArt087.TITLE,"Home");
        Button single=destination("Single Player",HomeArt087.SINGLE,()->{});single.setSelected(true);
        bodyViews[HomeLayout087.SINGLE]=single;
        bodyViews[HomeLayout087.MULTI]=destination("Multiplayer",HomeArt087.MULTI,actions::multiplayer);
        campaign=destination("Campaign",HomeArt087.CAMPAIGN,actions::campaign);
        bodyViews[HomeLayout087.CAMPAIGN]=campaign;
        bodyViews[HomeLayout087.QUICK]=destination("Quick Game",HomeArt087.QUICK,actions::quickTowers);
        bodyViews[HomeLayout087.FFA]=destination("FFA",HomeArt087.FFA,actions::ffa);
        bodyViews[HomeLayout087.TOWERS]=destination("Towers",HomeArt087.TOWERS,towers);
        bodyViews[HomeLayout087.MAZE]=destination("Maze Escort",HomeArt087.MAZE,actions::mazeEscort);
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
        footerViews[5]=destination("Exit",HomeArt087.EXIT,()->{
            if(getContext() instanceof Activity)((Activity)getContext()).finish();
        });
        Button inGameUi=new Button(context);inGameUi.setText("In-game UI");inGameUi.setAllCaps(false);
        inGameUi.setContentDescription("In-game UI");inGameUi.setTypeface(WarTable.face(context));
        inGameUi.setTextColor(0xffefe3bc);inGameUi.setTextSize(14);inGameUi.setPadding(8,0,8,0);
        inGameUi.setMinWidth(0);inGameUi.setMinimumWidth(0);inGameUi.setMinHeight(0);inGameUi.setMinimumHeight(0);
        inGameUi.setAutoSizeTextTypeUniformWithConfiguration(11,16,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        inGameUi.setBackgroundTintList(null);inGameUi.setStateListAnimator(null);
        inGameUi.setBackground(new RippleDrawable(ColorStateList.valueOf(0x55ffb443),WarTable.footerPlate(context),null));
        inGameUi.setOnClickListener(view->actions.inGameUi());footerViews[6]=inGameUi;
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
        Button button=new Button(getContext());button.setId(View.generateViewId());
        button.setText(label);button.setAllCaps(false);button.setTextColor(Color.TRANSPARENT);
        button.setContentDescription(label);button.setPadding(0,0,0,0);
        button.setMinimumWidth(0);button.setMinWidth(0);button.setMinimumHeight(0);button.setMinHeight(0);
        button.setStateListAnimator(null);button.setElevation(0);button.setBackgroundTintList(null);
        int[][] states={{android.R.attr.state_focused},{android.R.attr.state_pressed},{}};
        ColorStateList feedback=new ColorStateList(states,new int[]{0x66ffb443,0x66ffb443,0x44ffb443});
        button.setBackground(new RippleDrawable(feedback,art.sprite(sprite),art.sprite(sprite)));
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
    void showStatus(String message,boolean error){status.setText(message);status.setVisibility(error&&message!=null&&!message.trim().isEmpty()?VISIBLE:GONE);}
    void setArtworkVisible(boolean visible){background.setVisibility(visible?VISIBLE:INVISIBLE);}
    void focusPlayGames(){settings.requestFocus();}
}
