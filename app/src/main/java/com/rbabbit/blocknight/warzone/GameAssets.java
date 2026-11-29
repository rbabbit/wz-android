package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.webkit.WebResourceResponse;
import androidx.webkit.WebViewAssetLoader;
import java.io.*;

/** Same engine URLs in full/PAD and small APKs; executable files are never downloaded. */
final class GameAssets implements WebViewAssetLoader.PathHandler {
  private final Context context;
  private final WebViewAssetLoader.AssetsPathHandler bundled;
  GameAssets(Context context){this.context=context.getApplicationContext();bundled=new WebViewAssetLoader.AssetsPathHandler(context);}
  static InputStream open(Context context,String path) throws IOException {
    if(BuildConfig.DIRECT_DATA_DOWNLOAD && !BuildConfig.PLAY_STORE_BUILD && path.endsWith(".data")){
      DirectGameData store=DirectGameData.get(context);if(store.contains(path))return store.open(path);
    }
    return context.getAssets().open(path);
  }
  @Override public WebResourceResponse handle(String path){
    if(BuildConfig.DIRECT_DATA_DOWNLOAD && !BuildConfig.PLAY_STORE_BUILD && path!=null && path.endsWith(".data")){
      try {if(DirectGameData.get(context).contains(path))return new WebResourceResponse("application/octet-stream",null,open(context,path));}
      catch(IOException missing){return new WebResourceResponse("text/plain","UTF-8",404,"Not Found",java.util.Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));}
    }
    return bundled.handle(path);
  }
}
