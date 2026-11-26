package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.Drawable;
import android.util.LruCache;
import java.util.Locale;

/** Measured regions from the actual approved mock atlases, not substitute artwork. */
final class ReferenceArt088 {
    private static final LruCache<Integer,Bitmap> CACHE=new LruCache<>(2);
    static final class Page {
        final int atlas;final Rect title,back;
        Page(int atlas,int[] title,int[] back){this.atlas=atlas;this.title=rect(title);this.back=rect(back);}
        private static Rect rect(int[] r){return new Rect(r[0],r[1],r[2],r[3]);}
    }
    static Page page(String title) {
        String t=title.toUpperCase(Locale.ROOT);
        if(t.equals("CAMPAIGN"))return new Page(R.drawable.wt_reference_campaign_088,new int[]{318,33,720,127},new int[]{1400,33,1650,123});
        if(t.equals("TOWERS"))return new Page(R.drawable.wt_reference_towers_088,new int[]{372,39,924,179},new int[]{1398,60,1647,159});
        if(t.equals("SURVIVAL"))return new Page(R.drawable.wt_reference_survival_088,new int[]{315,35,743,153},new int[]{1261,43,1641,145});
        if(t.equals("QUICK GAME"))return new Page(R.drawable.wt_reference_quick_game_088,new int[]{330,32,753,128},new int[]{1401,34,1640,123});
        if(t.equals("MAZE ESCORT"))return new Page(R.drawable.wt_reference_maze_088,new int[]{347,43,960,145},new int[]{1370,41,1635,139});
        if(t.equals("FFA"))return new Page(R.drawable.wt_reference_ffa_088,new int[]{331,22,600,114},new int[]{1382,28,1634,119});
        if(t.equals("CHALLENGE"))return new Page(R.drawable.wt_reference_challenge_088,new int[]{313,39,665,134},new int[]{1294,34,1632,135});
        if(t.equals("SELECT GAME MAP"))return new Page(R.drawable.wt_reference_maps_088,new int[]{317,50,814,165},new int[]{1334,61,1647,154});
        if(t.equals("MULTIPLAYER"))return new Page(R.drawable.wt_reference_multiplayer_088,new int[]{352,32,954,145},new int[]{1354,27,1626,121});
        if(t.equals("FIELD GUIDE"))return new Page(R.drawable.wt_reference_guide_088,new int[]{348,55,771,159},new int[]{1378,58,1634,157});
        if(t.equals("GAME HUB"))return new Page(R.drawable.wt_reference_hub_088,new int[]{326,34,750,140},new int[]{1403,37,1646,141});
        if(t.equals("ABOUT & LICENCES"))return new Page(R.drawable.wt_reference_about_088,new int[]{395,35,997,136},new int[]{1354,37,1638,141});
        if(t.equals("REWARDS"))return new Page(R.drawable.wt_reference_rewards_088,new int[]{337,27,695,135},new int[]{1403,31,1652,129});
        if(t.contains("SAVE"))return new Page(R.drawable.wt_reference_saves_088,new int[]{360,48,847,167},new int[]{1411,41,1649,138});
        return null;
    }
    static Drawable title(Context c,Page page){return sprite(c,page.atlas,page.title);}
    static Drawable back(Context c,Page page){return sprite(c,page.atlas,page.back);}
    static Drawable sprite(Context c,int resource,Rect source) {
        Bitmap bitmap=CACHE.get(resource);
        if(bitmap==null){BitmapFactory.Options o=new BitmapFactory.Options();o.inScaled=false;bitmap=BitmapFactory.decodeResource(c.getResources(),resource,o);CACHE.put(resource,bitmap);}
        return new Sprite(bitmap,source);
    }
    static Drawable hero(Context c,boolean maze) {
        return sprite(c,maze?R.drawable.wt_reference_maze_088:R.drawable.wt_reference_campaign_088,
                maze?new Rect(70,185,1020,820):new Rect(55,155,1100,827));
    }
    private static final class Sprite extends Drawable {
        final Bitmap image;final Rect source;final Paint paint=new Paint(3);
        Sprite(Bitmap image,Rect source){this.image=image;this.source=new Rect(source);}
        public int getIntrinsicWidth(){return source.width();}
        public int getIntrinsicHeight(){return source.height();}
        public void draw(Canvas c){
            Rect b=getBounds();float scale=Math.min(b.width()/(float)source.width(),b.height()/(float)source.height());
            RectF target=new RectF(b.exactCenterX()-source.width()*scale/2,b.exactCenterY()-source.height()*scale/2,
                    b.exactCenterX()+source.width()*scale/2,b.exactCenterY()+source.height()*scale/2);
            int save=c.save();c.clipRect(b);c.drawBitmap(image,source,target,paint);c.restoreToCount(save);
        }
        public void setAlpha(int a){paint.setAlpha(a);invalidateSelf();}
        public void setColorFilter(ColorFilter f){paint.setColorFilter(f);invalidateSelf();}
        public int getOpacity(){return PixelFormat.TRANSLUCENT;}
    }
}
