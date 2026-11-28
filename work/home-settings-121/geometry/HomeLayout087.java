package com.rbabbit.blocknight.warzone;

/** Home layout in density-independent units; scenery is separate from controls. */
final class HomeLayout087 {
    static final int BRAND=0, TITLE=1, SINGLE=2, MULTI=3, CAMPAIGN=4, QUICK=5,
            FFA=6, TOWERS=7, MAZE=8, PROJECT=9, STATUS=10;
    static final class Box {
        final float x,y,w,h;
        Box(float x,float y,float w,float h){this.x=x;this.y=y;this.w=w;this.h=h;}
    }
    final Box[] body = new Box[11], footer = new Box[5];
    final boolean compact;
    final float bodyHeight, footerHeight, viewportBodyHeight;
    final int columns, footerRows;

    private HomeLayout087(float width,float height) {
        compact=width<880||height<440;
        float pad=compact?8:16, gap=compact?6:14;
        columns=compact?2:3;
        // Keep the original body geometry: this task only reorganizes footer actions.
        int originalFooterRows=compact?2:1;
        float footerButtonHeight=compact?48:clamp(height*.105f,56,72);
        float footerGap=compact?4:8, footerPad=compact?6:10;
        float originalFooterHeight=footerButtonHeight*originalFooterRows
                +footerGap*(originalFooterRows-1)+footerPad*2;
        viewportBodyHeight=Math.max(1,height-originalFooterHeight);
        footerRows=width<600?2:1;
        footerHeight=footerButtonHeight*footerRows+footerGap*(footerRows-1)+footerPad*2;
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

        float left=clamp(width*.275f,136,340), mainX=pad+left+gap;
        float mainW=Math.max(1,width-mainX-pad), vh=viewportBodyHeight;
        float logoH=Math.min(left/(513f/278),compact?vh*.40f:vh*.38f);
        body[BRAND]=new Box(pad,pad,left,logoH);
        float titleH=compact?clamp(vh*.16f,30,48):clamp(vh*.18f,62,110);
        body[TITLE]=new Box(mainX,compact?pad:vh*.065f,titleH*(296f/134),titleH);

        float cardW=(mainW-gap*(columns-1))/columns;
        float gridY=compact?pad+titleH+gap:Math.max(vh*.34f,body[TITLE].y+titleH+gap);
        float rowGap=compact?gap:Math.max(gap,vh*.045f);
        float cardH=compact?clamp((vh-gridY-pad-2*gap)/3,48,70):
                Math.max(48,Math.min(cardW/(339f/119),(vh-gridY-pad-rowGap)/2));
        for(int i=0;i<5;i++) {
            int row=i/columns, col=i%columns;
            float x=mainX+col*(cardW+gap);
            if(compact&&i==4) x=mainX+(mainW-cardW)/2;
            body[CAMPAIGN+i]=new Box(x,gridY+row*(cardH+rowGap),cardW,cardH);
        }

        float tabH=compact?clamp((vh-logoH-3*gap-pad)/2,48,left/(448f/152)):left/(448f/152);
        float singleY=compact?pad+logoH+gap:Math.max(pad+logoH+gap,vh*.43f);
        tabH=Math.max(48,Math.min(tabH,(vh-singleY-gap-pad)/2));
        body[SINGLE]=new Box(pad,singleY,left,tabH);
        body[MULTI]=new Box(pad,singleY+tabH+gap,left,tabH);

        float lastBottom=body[MAZE].y+cardH;
        float noteW=compact?Math.min(340,mainW*.9f):Math.min(340,Math.max(230,cardW));
        float noteH=noteW/(432f/282);
        float noteY=compact?lastBottom+gap*2:Math.max(body[TOWERS].y+cardH*.3f,vh*.64f);
        if(!compact&&noteW>cardW) noteY=Math.max(noteY,lastBottom+gap);
        if(!compact&&noteY+noteH>vh-pad) {
            noteW=cardW;noteH=noteW/(432f/282);
            noteY=Math.max(body[TOWERS].y+cardH*.3f,vh-noteH-pad);
        }
        body[PROJECT]=new Box(mainX+mainW-noteW,noteY,noteW,noteH);
        body[STATUS]=new Box(mainX,Math.max(pad,gridY-54),mainW,48);
        bodyHeight=Math.max(vh,Math.max(noteY+noteH+pad,body[MULTI].y+tabH+pad));
    }
    static HomeLayout087 calculate(float widthDp,float heightDp) {
        return new HomeLayout087(Math.max(320,widthDp),Math.max(240,heightDp));
    }
    private static float clamp(float value,float min,float max){return Math.max(min,Math.min(max,value));}
}
