package com.rbabbit.blocknight.warzone;

/** Home layout in density-independent units; scenery is separate from controls. */
final class HomeLayout087 {
    static final int BRAND=0, TITLE=1, SINGLE=2, MULTI=3, CAMPAIGN=4, QUICK=5,
            FFA=6, TOWERS=7, MAZE=8, CHALLENGE=9, MAPS=10, SURVIVAL=11,
            CRYSTAL=12, PROJECT=13, STATUS=14;
    static final int MODE_COUNT = CRYSTAL - CAMPAIGN + 1;
    // home_approved_artwork.png is 1672 × 941. The original FFA plate is 325 × 119.
    static final int MODE_ART_WIDTH = 325, MODE_ART_HEIGHT = 119;
    static final class Box {
        final float x,y,w,h;
        Box(float x,float y,float w,float h){this.x=x;this.y=y;this.w=w;this.h=h;}
    }
    final Box[] body = new Box[STATUS + 1], footer = new Box[5];
    final boolean compact;
    final float bodyHeight, footerHeight, viewportBodyHeight;
    final int columns, footerRows;

    private HomeLayout087(float width,float height) {
        compact=width<880||height<440;
        boolean stacked = width < 520;
        float pad=Math.min(compact?8:16,width/16), gap=Math.min(compact?6:14,width/24);
        columns=3;
        footerRows=width<600?2:1;
        float footerGap=Math.min(compact?4:8,Math.min(width/40,height/32));
        float footerPad=Math.min(compact?6:10,height/24);
        float footerShare=stacked&&height<240?.38f:.55f;
        float maxFooterButton=(height*footerShare-2*footerPad-footerGap*(footerRows-1))/footerRows;
        float footerButtonHeight=Math.min(compact?48:clamp(height*.105f,56,72),maxFooterButton);
        footerHeight=footerButtonHeight*footerRows+footerGap*(footerRows-1)+footerPad*2;
        viewportBodyHeight=Math.max(1,height-footerHeight);
        float[] aspects={226f/83,210f/83,221f/84,352f/85,197f/83};
        for(int row=0;row<footerRows;row++) {
            int first=footerRows==2?(row==0?0:3):0;
            int count=footerRows==2?(row==0?3:2):5;
            float total=0;
            for(int i=first;i<first+count;i++) total+=aspects[i]*footerButtonHeight;
            float scale=Math.min(1,(width-2*pad-footerGap*(count-1))/total);
            float h=footerButtonHeight*scale;
            float spacing=Math.max(footerGap,(width-total*scale)/(count+1));
            float x=spacing;
            for(int i=first;i<first+count;i++) {
                float w=aspects[i]*h;
                footer[i]=new Box(x,footerPad+row*(footerButtonHeight+footerGap),w,footerButtonHeight);
                x+=w+spacing;
            }
        }

        float left=clamp(width*.275f,136,340);
        if (stacked) left=Math.min(left,(width-2*pad-gap)*.55f);
        boolean shortStack=stacked&&viewportBodyHeight<155;
        if (shortStack) left=Math.min(left,viewportBodyHeight*.3f*(513f/278));
        float mainX=stacked?pad:pad+left+gap;
        float mainW=width-mainX-pad, vh=viewportBodyHeight;
        float logoH=compact?left/(513f/278):Math.min(left/(513f/278),vh*.36f);
        body[BRAND]=new Box(pad,pad,left,logoH);
        float titleH=compact?42:clamp(vh*.18f,62,96);
        float titleX=stacked?pad+left+gap:mainX;
        if (stacked) titleH=Math.min(titleH,Math.min(logoH,(width-pad-titleX)/(296f/134)));
        float titleY=stacked?pad+(logoH-titleH)/2:compact?pad:vh*.065f;
        body[TITLE]=new Box(titleX,titleY,Math.min(titleH*(296f/134),width-pad-titleX),titleH);

        float tabW=stacked?(width-2*pad-gap)/2:left;
        float singleY=stacked||compact?pad+logoH+gap:Math.max(pad+logoH+gap,vh*.43f);
        float maxTabHeight=compact?90:clamp((vh-singleY-2*gap-pad-38)/2,48,90);
        float tabH=shortStack?40:clamp(tabW/(448f/152),48,maxTabHeight);
        body[SINGLE]=new Box(pad,singleY,tabW,tabH);
        body[MULTI]=stacked?new Box(pad+tabW+gap,singleY,tabW,tabH)
                :new Box(pad,singleY+tabH+gap,tabW,tabH);
        float tabsBottom=body[MULTI].y+tabH;
        float cellW=(mainW-gap*(columns-1))/columns;
        float artworkScale=Math.min(width/1672f,height/941f);
        float cardW=Math.min(cellW,MODE_ART_WIDTH*artworkScale);
        float cardH=Math.max(48,cardW*MODE_ART_HEIGHT/MODE_ART_WIDTH);
        float titleBottom=titleY+titleH;
        float gridY=stacked?tabsBottom+gap:compact?titleBottom+gap:Math.max(vh*.32f,titleBottom+gap);
        float rowGap=compact?gap:Math.max(gap,vh*.035f);
        for(int i=0;i<MODE_COUNT;i++) {
            int row=i/columns, col=i%columns;
            float x=mainX+col*(cellW+gap)+(cellW-cardW)/2;
            body[CAMPAIGN+i]=new Box(x,gridY+row*(cardH+rowGap),cardW,cardH);
        }

        float lastBottom=body[CRYSTAL].y+cardH;
        float noteY=(stacked?lastBottom:tabsBottom)+gap;
        float noteW=Math.min(left*.55f,132);
        if (!compact) noteW=Math.min(noteW,Math.max(56,(vh-noteY-pad)*(432f/282)));
        float noteH=noteW/(432f/282);
        body[PROJECT]=new Box(stacked?width-pad-noteW:pad+left-noteW,noteY,noteW,noteH);
        body[STATUS]=new Box(mainX,Math.max(pad,gridY-54),mainW,48);
        bodyHeight=Math.max(vh,Math.max(lastBottom,noteY+noteH)+pad);
    }
    static HomeLayout087 calculate(float widthDp,float heightDp) {
        return new HomeLayout087(Math.max(1,widthDp),Math.max(1,heightDp));
    }
    private static float clamp(float value,float min,float max){return Math.max(min,Math.min(max,value));}
}
