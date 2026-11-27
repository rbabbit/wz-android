package com.rbabbit.blocknight.warzone;
import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.BitmapRegionDecoder;
import android.graphics.Rect;
import android.util.Log;
import java.io.InputStream;

/** Decode one illustration region without retaining entire catalogue atlases. */
final class RewardArt {
  static Bitmap load(Context context,String id) {
    String sheet;int cell,columns=3;
    switch(id) {
      case "fortress":sheet="fortresses";cell=0;columns=2;break;
      case "missile_fortress":sheet="fortresses";cell=1;columns=2;break;
      case "mass_driver_fortress":sheet="fortresses";cell=2;columns=2;break;
      case "rocket_bastion":sheet="fortresses";cell=3;columns=2;break;
      case "gauss_hardpoint":sheet="defences";cell=0;break;
      case "gauss_emplacement":sheet="defences";cell=1;break;
      case "scourge_hardpoint":sheet="defences";cell=2;break;
      case "pulse_hardpoint":sheet="defences";cell=3;break;
      case "heavy_laser":sheet="defences";cell=4;break;
      case "emp_hardpoint":sheet="defences";cell=5;break;
      case "emp_mortar":sheet="artillery";cell=0;break;
      case "archangel":sheet="artillery";cell=1;break;
      case "ripple":sheet="artillery";cell=2;break;
      case "hellstorm":sheet="artillery";cell=3;break;
      case "ground_shaker":sheet="artillery";cell=4;break;
      case "wide_sensor":case "mf_fortress_sensor":sheet="support";cell=0;break;
      case "satellite_uplink":sheet="support";cell=1;break;
      case "laser_sat":sheet="support";cell=2;break;
      case "research":sheet="support";cell=3;break;
      case "supply":sheet="support";cell=4;break;
      case "mf_concrete_1":case "mf_concrete_2":case "mf_concrete_3":sheet="support";cell=5;break;
      default:return null;
    }
    BitmapRegionDecoder decoder=null;
    try(InputStream input=context.getAssets().open("warzone/rewards-art/"+sheet+".png")) {
      decoder=BitmapRegionDecoder.newInstance(input,false);
      int w=decoder.getWidth(),h=decoder.getHeight(),col=cell%columns,row=cell/columns;
      Rect region=new Rect(w*col/columns,h*row/2,w*(col+1)/columns,h*(row+1)/2);
      BitmapFactory.Options options=new BitmapFactory.Options();options.inScaled=false;options.inPreferredConfig=Bitmap.Config.ARGB_8888;
      return decoder.decodeRegion(region,options);
    }catch(Exception error){Log.w("RewardArt","Catalogue illustration unavailable: "+id,error);return null;}
    finally{if(decoder!=null)decoder.recycle();}
  }
  private RewardArt(){}
}
