package com.rbabbit.blocknight.warzone;
import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.*;
import android.graphics.drawable.*;
import android.view.*;
import android.webkit.WebView;
import android.widget.*;
import java.util.*;
/** Shared raster materials, keeping real native text, hit targets and state. */
final class WarTable {
 static final int INK=0xff241f16,MUTED=0xff62513b,ORANGE=0xffe9a031;
 private static final Map<Integer,Bitmap> images=new HashMap<>();
 private static final android.util.LruCache<Bitmap,Bitmap> printedMaps=new android.util.LruCache<>(6);
 private static Typeface headingFace,regularFace,bodyFace;
 static Typeface regular(Context c){if(regularFace==null)regularFace=Typeface.createFromAsset(c.getAssets(),"warzone/ui/Oswald.ttf");return regularFace;}
 static Typeface face(Context c){if(headingFace==null)headingFace=Typeface.create(regular(c),Typeface.BOLD);return headingFace;}
 static Typeface body(Context c){if(bodyFace==null)bodyFace=Typeface.createFromAsset(c.getAssets(),"warzone/ui/CourierPrime-Regular.ttf");return bodyFace;}
 static synchronized Bitmap bitmap(Context c,int id){Bitmap b=images.get(id);if(b==null){b=BitmapFactory.decodeResource(c.getResources(),id);images.put(id,b);}return b;}
 static Bitmap mapPreview(Bitmap original){
  if(original==null)return null;Bitmap cached=printedMaps.get(original);if(cached!=null)return cached;
  int w=original.getWidth(),h=original.getHeight();int[] pixels=new int[w*h];original.getPixels(pixels,0,w,0,0,w,h);
  for(int i=0;i<pixels.length;i++){int p=pixels[i],r=Color.red(p),g=Color.green(p),b=Color.blue(p);
   boolean marker=(b>150&&b>r*1.3f)||(r>175&&r>g*1.4f)||(r>200&&g>150&&b<100);
   if(!marker){float l=r*.299f+g*.587f+b*.114f;pixels[i]=Color.argb(Color.alpha(p),Math.min(255,(int)(40+l*.85f)),Math.min(255,(int)(28+l*.74f)),Math.min(255,(int)(12+l*.55f)));}}
  Bitmap rendered=Bitmap.createBitmap(pixels,w,h,Bitmap.Config.ARGB_8888);printedMaps.put(original,rendered);return rendered;
 }
 static Drawable desk(Context c){return new Material(c,R.drawable.wt_clean_desk_088,false,false);}
 static Drawable paper(Context c){return new Material(c,R.drawable.wt_dossier_panel_088,true,false);}
 static Drawable plate(Context c,boolean orange){return new Material(c,orange?R.drawable.wt_orange_control_088:R.drawable.wt_cream_control_088,true,false);}
 static Drawable footerPlate(Context c){return new Material(c,R.drawable.wt_footer_control_088,true,false);}
 static Drawable row(Context c,boolean selected){GradientDrawable d=new GradientDrawable();d.setColor(selected?0x33e9a031:Color.TRANSPARENT);d.setStroke(dp(c,selected?2:1),selected?0xffce710c:0xffb99d73);d.setCornerRadius(dp(c,2));return d;}
 static Bitmap savedPreview(Context c,String mode,String id){
  try{String path="";
   if("survival".equals(mode))path=SurvivalMapCatalog.get(id).preview;
   else if("ffa".equals(mode))path=FfaMapCatalog.get(c).map(id).preview;
   else if("challenge".equals(mode))path=ChallengeMapCatalog.get(c).map(id).preview;
   else if(!"campaign".equals(mode))path=MapLevelCatalog.get(c).level(id).preview;
   if(!path.isEmpty())try(java.io.InputStream in=c.getAssets().open(path)){return mapPreview(BitmapFactory.decodeStream(in));}
  }catch(Exception ignored){}return null;
 }
 static void navigate(Context c,String target){
  if(c instanceof MainActivity)((MainActivity)c).navigateWarTable(target);
  else if(c instanceof android.app.Activity){android.app.Activity a=(android.app.Activity)c;android.content.Intent i=new android.content.Intent(a,MainActivity.class);i.addFlags(android.content.Intent.FLAG_ACTIVITY_CLEAR_TOP|android.content.Intent.FLAG_ACTIVITY_SINGLE_TOP);i.putExtra("warTableDestination",target);a.startActivity(i);a.finish();}
 }
 static int dp(Context c,int n){return Math.round(n*c.getResources().getDisplayMetrics().density);}
 static void dossier(View v){v.setBackground(paper(v.getContext()));int p=dp(v.getContext(),12);v.setPadding(p,p,p,p);}
 static void install(View root){root.setBackground(desk(root.getContext()));root.post(()->style(root,new HashSet<>()));}
 static void style(View root){style(root,new HashSet<>());}
 private static void style(View v,Set<View> seen){
  if(v instanceof WebView||v instanceof HomeModesView)return;
  if(seen.add(v)){
   if(v instanceof TextView&&!"wt-sprite".equals(v.getTag())&&!"wt-footer".equals(v.getTag())){TextView t=(TextView)v;if(t instanceof Button){t.setTextColor(TowersTheme.buttonText(false));t.setBackgroundTintList(null);t.setTypeface(face(t.getContext()));}else{t.setTextColor(INK);t.setTypeface(("wt-heading".equals(t.getTag())||!"wt-body".equals(t.getTag())&&t.getTextSize()/t.getResources().getDisplayMetrics().scaledDensity>=18)?face(t.getContext()):body(t.getContext()));}if(t instanceof EditText)((EditText)t).setHintTextColor(MUTED);
   }
   if(v instanceof CheckBox)((CheckBox)v).setButtonTintList(ColorStateList.valueOf(INK));
   if(v instanceof CheckedTextView)((CheckedTextView)v).setCheckMarkTintList(ColorStateList.valueOf(INK));
  }
  if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)style(g.getChildAt(i),seen);}
 }
 static final class Material extends Drawable {
  final Bitmap image;final boolean sliced,orange,paper,desk;final Rect region;final Paint paint=new Paint(3);final Rect src=new Rect();final RectF dst=new RectF();final float density;int alpha=255;
  Material(Context c,int id,boolean sliced,boolean orange){image=bitmap(c,id);this.sliced=sliced;this.orange=orange;density=c.getResources().getDisplayMetrics().density;paper=id==R.drawable.wt_dossier_panel_088;desk=id==R.drawable.wt_clean_desk_088;
   region=id==R.drawable.wt_cream_control_088?new Rect(5,160,2167,571):id==R.drawable.wt_orange_control_088?new Rect(10,124,2145,603):id==R.drawable.wt_footer_control_088?new Rect(41,108,2126,590):new Rect(0,0,image.getWidth(),image.getHeight());}
  public void draw(Canvas canvas){
   Rect b=getBounds();paint.setAlpha(alpha);paint.setColorFilter(orange?new PorterDuffColorFilter(ORANGE,PorterDuff.Mode.MULTIPLY):null);
   if(desk){
    int[] xx={0,64,image.getWidth()-64,image.getWidth()},yy={0,28,image.getHeight()-120,image.getHeight()};
    float edge=Math.min(16*density,b.width()/4f),top=Math.min(8*density,b.height()/4f),bottom=Math.min(28*density,b.height()/3f);
    float[] x={b.left,b.left+edge,b.right-edge,b.right},y={b.top,b.top+top,b.bottom-bottom,b.bottom};
    for(int r=0;r<3;r++)for(int c=0;c<3;c++){src.set(xx[c],yy[r],xx[c+1],yy[r+1]);dst.set(x[c],y[r],x[c+1],y[r+1]);canvas.drawBitmap(image,src,dst,paint);}return;
   }
   if(!sliced){float s=Math.max(b.width()/(float)image.getWidth(),b.height()/(float)image.getHeight()),w=image.getWidth()*s,h=image.getHeight()*s;dst.set(b.exactCenterX()-w/2,b.exactCenterY()-h/2,b.exactCenterX()+w/2,b.exactCenterY()+h/2);int save=canvas.save();canvas.clipRect(b);canvas.drawBitmap(image,null,dst,paint);canvas.restoreToCount(save);return;}
   int iw=region.width(),ih=region.height(),sx=Math.max(1,Math.round(iw*(paper?.20f:.08f))),sy=Math.max(1,Math.round(ih*(paper?.23f:.25f)));float dx=Math.min((paper?16:14)*density,b.width()/3f),dy=Math.min((paper?16:14)*density,b.height()/3f);
   int[] xx={region.left,region.left+sx,region.right-sx,region.right},yy={region.top,region.top+sy,region.bottom-sy,region.bottom};float[] x={b.left,b.left+dx,b.right-dx,b.right},y={b.top,b.top+dy,b.bottom-dy,b.bottom};
   for(int r=0;r<3;r++)for(int c=0;c<3;c++){src.set(xx[c],yy[r],xx[c+1],yy[r+1]);dst.set(x[c],y[r],x[c+1],y[r+1]);canvas.drawBitmap(image,src,dst,paint);}
  }
  public void setAlpha(int a){alpha=a;invalidateSelf();}public void setColorFilter(ColorFilter f){paint.setColorFilter(f);invalidateSelf();}public int getOpacity(){return PixelFormat.TRANSLUCENT;}
 }
 private WarTable(){}
}

