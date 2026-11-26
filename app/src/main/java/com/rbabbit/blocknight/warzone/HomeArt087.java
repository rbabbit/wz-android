package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.Drawable;

/** Original approved artwork used as independent sprites, never re-lettered. */
final class HomeArt087 {
    static final int BRAND=0,TITLE=1,SINGLE=2,MULTI=3,CAMPAIGN=4,QUICK=5,
            FFA=6,TOWERS=7,MAZE=8,PROJECT=9,GUIDE=10,HUB=11,ABOUT=12,
            UPDATES=13,SETTINGS=14,EXIT=15;
    private final Bitmap atlas,desk;
    private static final int[][] RECTS={
        {7,23,520,301},{504,65,800,199},{12,348,460,500},{4,491,455,646},
        {466,303,805,422},{851,303,1176,422},{1234,303,1559,422},
        {608,452,937,572},{989,451,1353,572},{1240,529,1672,811},
        {180,833,406,916},{410,833,620,916},{623,833,844,917},
        {850,833,1202,918},{1282,833,1479,916},{1477,834,1662,916}};

    HomeArt087(Context context) {
        atlas=WarTable.bitmap(context,R.drawable.home_approved_artwork);
        desk=WarTable.bitmap(context,R.drawable.home_responsive_desk_087);
    }
    Bitmap desk(){return desk;}
    Drawable sprite(int id){return new Sprite(id);}
    Drawable rail(){return new Drawable(){
        final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        public void draw(Canvas c){c.drawBitmap(desk,new Rect(0,817,1672,941),getBounds(),p);}
        public void setAlpha(int a){p.setAlpha(a);invalidateSelf();}
        public void setColorFilter(ColorFilter f){p.setColorFilter(f);invalidateSelf();}
        public int getOpacity(){return PixelFormat.OPAQUE;}
    };}

    private final class Sprite extends Drawable {
        final Rect source;
        final Path mask=new Path();
        final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG|Paint.FILTER_BITMAP_FLAG);
        Sprite(int id) {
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
            canvas.restoreToCount(saved);
        }
        public void setAlpha(int alpha){paint.setAlpha(alpha);invalidateSelf();}
        public void setColorFilter(ColorFilter filter){paint.setColorFilter(filter);invalidateSelf();}
        public int getOpacity(){return PixelFormat.TRANSLUCENT;}
    }
}
