package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.Drawable;
import android.text.Layout;
import android.text.StaticLayout;
import android.text.TextPaint;
import java.util.Locale;

/** Original approved artwork used as independent sprites, never re-lettered. */
final class HomeArt087 {
    static final int BRAND=0,TITLE=1,SINGLE=2,MULTI=3,CAMPAIGN=4,QUICK=5,
            FFA=6,TOWERS=7,MAZE=8,PROJECT=9,GUIDE=10,HUB=11,ABOUT=12,
            UPDATES=13,SETTINGS=14,EXIT=15;
    private final Bitmap atlas,desk,modeCards;
    private final Typeface modeTypeface;
    private final Context context;
    private static final int[][] RECTS={
        {7,23,520,301},{504,65,800,199},{12,348,460,500},{4,491,455,646},
        {466,303,805,422},{851,303,1176,422},{1234,303,1559,422},
        {608,452,937,572},{989,451,1353,572},{1240,529,1672,811},
        {180,833,406,916},{410,833,620,916},{623,833,844,917},
        {850,833,1202,918},{1282,833,1479,916},{1477,834,1662,916}};

    HomeArt087(Context context) {
        this.context=context;
        atlas=WarTable.bitmap(context,R.drawable.home_approved_artwork);
        desk=WarTable.bitmap(context,R.drawable.home_responsive_desk_087);
        modeCards=WarTable.bitmap(context,R.drawable.home_mode_cards);
        modeTypeface=Typeface.create(Typeface.createFromAsset(context.getAssets(),"warzone/ui/Oswald.ttf"),Typeface.BOLD);
    }
    Bitmap desk(){return desk;}
    Drawable sprite(int id){return new Sprite(id);}
    Drawable modeCard(int index,String label){return new ModeCard(index,label);}
    Drawable rail(){return new Drawable(){
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        public void draw(Canvas c){c.drawBitmap(desk,new Rect(0,817,1672,941),getBounds(),p);}
        public void setAlpha(int a){p.setAlpha(a);invalidateSelf();}
        public void setColorFilter(ColorFilter f){p.setColorFilter(f);invalidateSelf();}
        public int getOpacity(){return PixelFormat.OPAQUE;}
    };}

    private final class ModeCard extends Drawable {
        private static final int WIDTH=HomeLayout087.MODE_ART_WIDTH, HEIGHT=HomeLayout087.MODE_ART_HEIGHT;
        private final Rect source;
        private final Rect plate=new Rect(0,0,WIDTH,HEIGHT);
        private final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        private final TextPaint lettering=new TextPaint(Paint.ANTI_ALIAS_FLAG);
        private final StaticLayout title;

        ModeCard(int index,String label) {
            int x=index%3*WIDTH,y=index/3*HEIGHT;
            source=new Rect(x,y,x+WIDTH,y+HEIGHT);
            lettering.setTypeface(modeTypeface);
            lettering.setColor(0xff271f14);
            Locale locale=Locale.forLanguageTag(GameLanguage.locale().replace('_','-'));
            String text=label.toUpperCase(locale);
            int textWidth=198;
            int size=39;
            lettering.setTextSize(size);
            while(size>28&&lettering.measureText(text)>textWidth) lettering.setTextSize(--size);
            StaticLayout layout;
            do {
                lettering.setTextSize(size--);
                layout=StaticLayout.Builder.obtain(text,0,text.length(),lettering,textWidth)
                        .setAlignment(Layout.Alignment.ALIGN_NORMAL).setIncludePad(false).build();
            } while ((layout.getLineCount()>2||layout.getHeight()>75)&&size>=16);
            title=layout;
        }

        @Override public void draw(Canvas canvas) {
            Rect bounds=getBounds();
            float scale=Math.min(bounds.width()/(float)WIDTH,bounds.height()/(float)HEIGHT);
            int save=canvas.save();
            canvas.translate(bounds.exactCenterX()-WIDTH*scale/2,bounds.exactCenterY()-HEIGHT*scale/2);
            canvas.scale(scale,scale);
            canvas.drawBitmap(modeCards,source,plate,paint);
            canvas.clipRect(84,15,282,91);
            canvas.translate(84,(106-title.getHeight())/2f);
            title.draw(canvas);
            canvas.restoreToCount(save);
        }
        @Override public void setAlpha(int alpha){paint.setAlpha(alpha);lettering.setAlpha(alpha);invalidateSelf();}
        @Override public void setColorFilter(ColorFilter filter){paint.setColorFilter(filter);lettering.setColorFilter(filter);invalidateSelf();}
        @Override public int getOpacity(){return PixelFormat.TRANSLUCENT;}
    }

    private final class Sprite extends Drawable {
        final int id;
        final Rect source;
        final Path mask=new Path();
        final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        Sprite(int id) {
            this.id=id;
            int[] b=RECTS[id];source=new Rect(b[0],b[1],b[2],b[3]);
            // These paths mask existing raster edges; they do not redraw artwork.
            float[] points=null;
            if(id==BRAND) points=new float[]{50,25,500,29,519,42,501,275,488,295,22,296,7,283,29,48};
            if(id==TITLE) points=new float[]{534,77,542,69,570,72,610,71,664,76,695,76,695,66,796,65,797,99,780,101,774,146,771,174,758,184,541,189,508,185,516,137,520,111};
            if(id==SINGLE) points=new float[]{55,353,394,360,423,374,452,407,447,491,35,490,30,473,14,465,17,401,36,397,39,370};
            if(id==MULTI) points=new float[]{38,496,409,509,450,528,446,626,437,637,41,632,29,645,5,643,7,610,14,602,17,552,15,530,35,525};
            if(id==PROJECT) points=new float[]{1291,579,1584,538,1587,529,1602,529,1604,537,1627,533,1640,537,1647,542,1654,540,1657,568,1662,658,1670,788,1640,800,1410,805,1285,799,1250,783,1242,756,1256,708,1265,650,1278,630,1278,596};
            if(points!=null) {
                mask.moveTo(points[0]-source.left,points[1]-source.top);
                for(int i=2;i<points.length;i+=2) mask.lineTo(points[i]-source.left,points[i+1]-source.top);
                mask.close();
            } else {
                mask.addRoundRect(new RectF(3,3,source.width()-3,source.height()-4),
                        id>=GUIDE?12:10,id>=GUIDE?12:10,Path.Direction.CW);
            }
        }
        public void draw(Canvas canvas) {
            Rect bounds=getBounds();
            float scale=Math.min(bounds.width()/(float)source.width(),bounds.height()/(float)source.height());
            int saved=canvas.save();
            canvas.translate(bounds.exactCenterX()-source.width()*scale/2,bounds.exactCenterY()-source.height()*scale/2);
            canvas.scale(scale,scale);canvas.clipPath(mask);
            canvas.drawBitmap(atlas,-source.left,-source.top,paint);
            localize(canvas);
            canvas.restoreToCount(saved);
        }
        private void localize(Canvas canvas) {
            if(GameLanguage.english()||id==BRAND||id==PROJECT||id==EXIT)return;
            String[] labels={"Warzone 2100","Home","Single Player","Multiplayer","Campaign","Quick Game","FFA","Towers","Maze Escort","The Project","Guide","Hub","About","Check for updates","Settings","Exit"};
            String label=GameLanguage.text(labels[id]);if(label.equals(labels[id]))return;
            // Replace lettering only, retaining the original icons, border and hit geometry.
            RectF area;
            if(id==TITLE)area=new RectF(30,35,source.width()-30,source.height()-28);
            else if(id==SINGLE)area=new RectF(172,30,365,117);
            else if(id==MULTI)area=new RectF(162,37,403,100);
            else if(id>=GUIDE)area=new RectF(id==UPDATES?86:id==SETTINGS?80:90,24,source.width()-8,source.height()-22);
            else if(id==CAMPAIGN)area=new RectF(98,27,282,78);
            else if(id==QUICK)area=new RectF(136,13,269,86);
            else if(id==FFA)area=new RectF(133,26,239,78);
            else if(id==TOWERS)area=new RectF(117,30,269,81);
            else area=new RectF(152,17,291,96);
            // Small unlettered regions of the same retained artwork provide the paper texture.
            Rect patch=id>=GUIDE?new Rect(650,843,665,854):id==SINGLE?new Rect(186,370,200,383):new Rect(690,318,710,328);
            canvas.drawBitmap(atlas,patch,area,paint);
            android.text.TextPaint lettering=new android.text.TextPaint(Paint.ANTI_ALIAS_FLAG);
            lettering.setColor(id>=GUIDE?0xffeee2bf:0xff211c13);lettering.setTypeface(Typeface.create(Typeface.DEFAULT,Typeface.BOLD));
            int width=Math.max(1,(int)area.width());android.text.StaticLayout layout=null;
            for(int size=id>=GUIDE?25:42;size>=12;size--){
                lettering.setTextSize(size);
                layout=android.text.StaticLayout.Builder.obtain(label,0,label.length(),lettering,width).setAlignment(android.text.Layout.Alignment.ALIGN_CENTER).setIncludePad(false).build();
                boolean wordsFit=true;
                for(String word:label.split("\\s+"))if(lettering.measureText(word)>width)wordsFit=false;
                if(layout.getHeight()<=area.height()&&wordsFit&&(id<GUIDE||layout.getLineCount()==1))break;
            }
            int save=canvas.save();canvas.clipRect(area);canvas.translate(area.left,area.top+(area.height()-layout.getHeight())/2);layout.draw(canvas);canvas.restoreToCount(save);
        }
        public void setAlpha(int alpha){paint.setAlpha(alpha);invalidateSelf();}
        public void setColorFilter(ColorFilter filter){paint.setColorFilter(filter);invalidateSelf();}
        public int getOpacity(){return PixelFormat.TRANSLUCENT;}
    }
}
