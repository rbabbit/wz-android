package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.graphics.Bitmap;
import android.graphics.Rect;
import android.webkit.WebResourceResponse;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.util.HashMap;
import java.util.Map;

/** Exact allowlisted, local-only UI materials for the existing offline/Hub readers. */
final class WarTableWeb088 {
    private static final String PREFIX="warzone/ui/";
    private static final Map<String,byte[]> PNGS=new HashMap<>();
    static boolean allowed(String path){
        return path.equals(PREFIX+"war-table-088.css")||path.equals(PREFIX+"CourierPrime-Regular.ttf")
            ||path.equals(PREFIX+"Oswald.ttf")||path.equals(PREFIX+"skin-cream-088.png")
            ||path.equals(PREFIX+"skin-orange-088.png")||path.equals(PREFIX+"skin-paper-088.png")
            ||path.equals(PREFIX+"skin-footer-088.png")||path.equals(PREFIX+"skin-guide-primer-088.png")
            ||path.equals(PREFIX+"skin-hub-battle-088.png")||path.equals(PREFIX+"skin-hub-base-088.png")
            ||path.equals(PREFIX+"skin-hub-skirmish-088.png")||path.equals(PREFIX+"skin-hub-detail-088.png");
    }
    static synchronized WebResourceResponse response(Context context,String path){
        if(!allowed(path)||!path.endsWith(".png"))return null;
        byte[] bytes=PNGS.get(path);
        if(bytes==null){
            int id;Rect bounds;
            if(path.endsWith("skin-cream-088.png")){id=R.drawable.wt_cream_control_088;bounds=new Rect(5,160,2167,571);}
            else if(path.endsWith("skin-orange-088.png")){id=R.drawable.wt_orange_control_088;bounds=new Rect(10,124,2145,603);}
            else if(path.endsWith("skin-footer-088.png")){id=R.drawable.wt_footer_control_088;bounds=new Rect(41,108,2126,590);}
            else if(path.endsWith("skin-guide-primer-088.png")){id=R.drawable.wt_reference_guide_088;bounds=new Rect(485,190,1645,820);}
            else if(path.endsWith("skin-hub-battle-088.png")){id=R.drawable.wt_reference_hub_088;bounds=new Rect(122,404,458,512);}
            else if(path.endsWith("skin-hub-base-088.png")){id=R.drawable.wt_reference_hub_088;bounds=new Rect(122,532,458,636);}
            else if(path.endsWith("skin-hub-skirmish-088.png")){id=R.drawable.wt_reference_hub_088;bounds=new Rect(121,662,458,770);}
            else if(path.endsWith("skin-hub-detail-088.png")){id=R.drawable.wt_reference_hub_088;bounds=new Rect(1252,355,1618,615);}
            else{id=R.drawable.wt_dossier_panel_088;bounds=new Rect(0,0,1391,1131);}
            Bitmap full=WarTable.bitmap(context,id);
            Bitmap region=Bitmap.createBitmap(full,bounds.left,bounds.top,bounds.width(),bounds.height());
            ByteArrayOutputStream output=new ByteArrayOutputStream();region.compress(Bitmap.CompressFormat.PNG,100,output);
            if(region!=full)region.recycle();bytes=output.toByteArray();PNGS.put(path,bytes);
        }
        WebResourceResponse result=new WebResourceResponse("image/png",null,new ByteArrayInputStream(bytes));
        Map<String,String> headers=new HashMap<>();headers.put("X-Content-Type-Options","nosniff");result.setResponseHeaders(headers);
        return result;
    }
}
