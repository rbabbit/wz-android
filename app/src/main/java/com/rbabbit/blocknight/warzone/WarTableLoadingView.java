package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.res.ColorStateList;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.ProgressBar;
import android.widget.TextView;

/** Approved loading artwork with live, accessible status. Never stretches the artwork. */
final class WarTableLoadingView extends FrameLayout {
    private static Bitmap artwork;
    final TextView status;
    final ProgressBar progress;
    private final ImageView picture;
    private boolean expanded;

    WarTableLoadingView(Context context) {
        super(context);
        setBackground(WarTable.desk(context));
        setClickable(true);
        setFocusable(true);
        if (artwork == null) {
            try (java.io.InputStream in=context.getAssets().open("warzone/ui/wt-loading-092.png")) {
                artwork=BitmapFactory.decodeStream(in);
            } catch (java.io.IOException e) { throw new IllegalStateException("Loading artwork unavailable",e); }
        }
        picture=new ImageView(context);
        picture.setImageBitmap(artwork);
        picture.setScaleType(ImageView.ScaleType.FIT_CENTER);
        picture.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        addView(picture,new LayoutParams(-1,-1));
        status=new TextView(context);
        status.setText(GameLanguage.text("PREPARING THE BATTLEFIELD…"));
        status.setTextColor(0xffeee2bf);
        status.setTypeface(WarTable.face(context));
        status.setGravity(Gravity.CENTER);
        status.setIncludeFontPadding(false);
        status.setMaxLines(2);
        status.setAutoSizeTextTypeUniformWithConfiguration(10,20,1,android.util.TypedValue.COMPLEX_UNIT_SP);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        addView(status,new LayoutParams(1,1));
        status.addTextChangedListener(new android.text.TextWatcher() {
            public void beforeTextChanged(CharSequence s,int start,int count,int after) { }
            public void onTextChanged(CharSequence s,int start,int before,int count) {
                boolean next=s.toString().contains("\n")||s.length()>110;
                if (next!=expanded) {
                    expanded=next;status.setMaxLines(next?14:2);
                    status.setBackgroundColor(next?0xf0111111:0x00000000);
                    status.setPadding(next?WarTable.dp(context,12):0,next?WarTable.dp(context,8):0,next?WarTable.dp(context,12):0,next?WarTable.dp(context,8):0);
                    requestLayout();
                }
            }
            public void afterTextChanged(android.text.Editable s) { }
        });
        progress=new ProgressBar(context,null,android.R.attr.progressBarStyleHorizontal);
        progress.setIndeterminate(true);
        progress.setIndeterminateTintList(ColorStateList.valueOf(0xffeb860f));
        progress.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
        addView(progress,new LayoutParams(1,1));
    }

    @Override protected void onMeasure(int width,int height) {
        int w=MeasureSpec.getSize(width),h=MeasureSpec.getSize(height);
        setMeasuredDimension(w,h);
        picture.measure(MeasureSpec.makeMeasureSpec(w,MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(h,MeasureSpec.EXACTLY));
        float s=Math.min(w/1870f,h/841f);
        status.measure(MeasureSpec.makeMeasureSpec(Math.round(1350*s),MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(Math.round((expanded?280:58)*s),MeasureSpec.EXACTLY));
        progress.measure(MeasureSpec.makeMeasureSpec(Math.round(1280*s),MeasureSpec.EXACTLY),MeasureSpec.makeMeasureSpec(Math.max(4,Math.round(20*s)),MeasureSpec.EXACTLY));
    }

    @Override protected void onLayout(boolean changed,int l,int t,int r,int b) {
        int w=r-l,h=b-t;float s=Math.min(w/1870f,h/841f),x=(w-1870*s)/2,y=(h-841*s)/2;
        picture.layout(0,0,w,h);
        int sx=Math.round(x+260*s),sy=Math.round(y+(expanded?430:651)*s);
        status.layout(sx,sy,sx+status.getMeasuredWidth(),sy+status.getMeasuredHeight());
        int px=Math.round(x+294*s),py=Math.round(y+724*s);
        progress.layout(px,py,px+progress.getMeasuredWidth(),py+progress.getMeasuredHeight());
    }
}
