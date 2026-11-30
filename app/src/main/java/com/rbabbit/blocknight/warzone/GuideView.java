package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.net.Uri;
import android.view.inputmethod.InputMethodManager;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.LinearLayout;
import androidx.webkit.WebViewAssetLoader;
import java.io.ByteArrayInputStream;

/** Offline reading surface. It has no game bridge and cannot issue engine orders. */
final class GuideView extends LinearLayout {
    private final WebView browser;
    private final Runnable close;
    private boolean disposed;

    GuideView(Context context, Runnable onClose) {
        super(context);
        close = onClose;
        setOrientation(VERTICAL);
        WarTable.install(this);

        browser = new WebView(context);
        browser.addJavascriptInterface(new GameLanguage.Bridge(context), "WarzoneLanguageAndroid");
        browser.setBackgroundColor(android.graphics.Color.TRANSPARENT);
        WebSettings settings = browser.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setBuiltInZoomControls(false);
        WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(context)).build();
        browser.setWebViewClient(new WebViewClient() {
            @Override public boolean onRenderProcessGone(WebView failed, android.webkit.RenderProcessGoneDetail detail) {
                disposed = true;
                if (failed.getParent() instanceof android.view.ViewGroup) ((android.view.ViewGroup)failed.getParent()).removeView(failed);
                failed.destroy(); post(close); return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if ("https".equals(uri.getScheme()) && "appassets.androidplatform.net".equals(uri.getHost())) {
                    String path=uri.getPath();
                    if(path!=null&&path.startsWith("/assets/")){
                        WebResourceResponse skin=WarTableWeb088.response(context,path.substring(8));if(skin!=null)return skin;
                    }
                    WebResourceResponse response = loader.shouldInterceptRequest(uri);
                    if (response != null) return response;
                }
                return new WebResourceResponse("text/plain", "UTF-8", 404, "Offline guide", null,
                    new ByteArrayInputStream(new byte[0]));
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                return !"https".equals(uri.getScheme()) || !"appassets.androidplatform.net".equals(uri.getHost())
                    || uri.getPath() == null || !uri.getPath().startsWith("/assets/guide/");
            }
        });
        android.widget.LinearLayout header=new android.widget.LinearLayout(context);
        header.setGravity(android.view.Gravity.CENTER_VERTICAL);
        android.widget.TextView heading=new android.widget.TextView(context);heading.setText(GameLanguage.text("FIELD GUIDE"));heading.setTextSize(22);heading.setTextColor(WarTable.INK);heading.setPadding(24,0,0,0);
        header.addView(heading,new LayoutParams(0,WarTable.dp(context,48),1));
        android.widget.Button back=RewardsView.action(context,android.graphics.Typeface.createFromAsset(context.getAssets(),"warzone/ui/Oswald.ttf"),"BACK",false);
        back.setOnClickListener(v->back());header.addView(back,new LayoutParams(WarTable.dp(context,90),WarTable.dp(context,48)));
        addView(header,new LayoutParams(-1,-2));
        addView(browser, new LayoutParams(-1, 0, 1));
        WarTableScene scene=new WarTableScene(context);scene.chrome("FIELD GUIDE",back);
        scene.reader(browser);
        removeAllViews();setPadding(0,0,0,0);addView(scene,new LayoutParams(-1,-1));
        browser.loadUrl("https://appassets.androidplatform.net/assets/guide/index.html");
    }

    void back() {
        if (disposed) { close.run(); return; }
        browser.evaluateJavascript("(() => {const editor=document.activeElement;"
            + "if(editor?.matches('input,textarea,[contenteditable=true]')){editor.blur();return 'keyboard';}"
            + "return window.WarzoneGuide?.back() ? 'handled' : 'close';})()", handled -> {
            if (disposed) return;
            if ("\"keyboard\"".equals(handled)) {
                InputMethodManager keyboard = (InputMethodManager) getContext().getSystemService(Context.INPUT_METHOD_SERVICE);
                if (keyboard != null) keyboard.hideSoftInputFromWindow(browser.getWindowToken(), 0);
            } else if (!"\"handled\"".equals(handled)) close.run();
        });
    }

    void dispose() {
        if (disposed) return;
        disposed = true;
        browser.stopLoading();if(browser.getParent() instanceof android.view.ViewGroup)((android.view.ViewGroup)browser.getParent()).removeView(browser);browser.destroy();
    }
}
