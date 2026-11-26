package com.rbabbit.blocknight.warzone;
import android.content.Context;
import android.graphics.*;
import android.graphics.drawable.Drawable;
/** Physical plates with native focus and stable touch bounds. */
final class TowersControlDrawable extends Drawable {
 private final Drawable normal,active;private final boolean primary;private final Paint focus=new Paint(3);
 private int alpha=255;private boolean enabled=true,selected,pressed,focused;
 TowersControlDrawable(Context c,int fill,int radiusDp){primary=fill==TowersTheme.PRIMARY;normal=WarTable.plate(c,false);active=WarTable.plate(c,true);focus.setStyle(Paint.Style.STROKE);focus.setStrokeWidth(WarTable.dp(c,2));focus.setColor(WarTable.INK);}
 public void draw(Canvas c){Drawable d=primary||selected||pressed?active:normal;d.setBounds(getBounds());d.setAlpha(enabled?alpha:alpha*130/255);d.draw(c);if(focused){Rect b=getBounds();c.drawRect(b.left+3,b.top+3,b.right-3,b.bottom-3,focus);}}
 public boolean isStateful(){return true;}
 protected boolean onStateChange(int[] states){enabled=false;selected=false;pressed=false;focused=false;for(int s:states){if(s==android.R.attr.state_enabled)enabled=true;if(s==android.R.attr.state_pressed)pressed=true;if(s==android.R.attr.state_selected||s==android.R.attr.state_checked)selected=true;if(s==android.R.attr.state_focused)focused=true;}invalidateSelf();return true;}
 public void setAlpha(int a){alpha=a;invalidateSelf();}public void setColorFilter(ColorFilter f){normal.setColorFilter(f);active.setColorFilter(f);invalidateSelf();}public int getOpacity(){return PixelFormat.TRANSLUCENT;}
}
