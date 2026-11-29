package com.rbabbit.blocknight.warzone;
import android.content.Context;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.media.AudioAttributes;
import android.media.AudioManager;
import android.media.SoundPool;
import android.os.Bundle;
import android.os.SystemClock;
import android.provider.Settings;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewConfiguration;
import android.view.ViewGroup;
import android.view.accessibility.AccessibilityNodeInfo;
import android.widget.Button;
import java.util.Locale;

/** Feedback around real footer Buttons, preserving their listeners and permissions. */
final class FooterActionFeedback implements View.OnTouchListener {
  private static SoundPool sounds;
  private static int sample;
  private static boolean soundReady;
  // In-memory observer diagnostics; not displayed or persisted.
  private static int accepted,dispatched,suppressed,cancelled,soundStreams,mutedSounds;
  private final Button button;
  private final int slop;
  private boolean tracking,pending,painted,keyDown;
  private int pointer;
  private float downX,downY,oldX,oldY,oldTranslation;
  private Drawable oldForeground;
  private CharSequence originalText;
  private String busyText;
  private long acceptedAt;

  static void install(View view) {
    if(view instanceof Button){Button b=(Button)view;if(b.getTag(R.id.wt_footer_feedback)==null)b.setTag(R.id.wt_footer_feedback,new FooterActionFeedback(b));}
    else if(view instanceof ViewGroup){ViewGroup g=(ViewGroup)view;for(int i=0;i<g.getChildCount();i++)install(g.getChildAt(i));}
  }
  static CharSequence widthText(Button b) {
    Object tag=b.getTag(R.id.wt_footer_feedback);
    if(tag instanceof FooterActionFeedback){FooterActionFeedback f=(FooterActionFeedback)tag;if(f.pending&&f.originalText!=null)return f.originalText;}
    return b.getText();
  }
  private FooterActionFeedback(Button b) {
    button=b;slop=ViewConfiguration.get(b.getContext()).getScaledTouchSlop();
    b.setSoundEffectsEnabled(false);b.setOnTouchListener(this);prepareSound(b.getContext());
    b.setOnKeyListener((v,key,event)->{
      if(key!=KeyEvent.KEYCODE_ENTER&&key!=KeyEvent.KEYCODE_DPAD_CENTER&&key!=KeyEvent.KEYCODE_SPACE)return false;
      if(!b.isEnabled()){keyDown=false;if(!pending)release();return false;}
      if(event.getAction()==KeyEvent.ACTION_DOWN){if(pending){suppressed++;return true;}if(event.getRepeatCount()==0){keyDown=true;press();}return true;}
      if(event.getAction()==KeyEvent.ACTION_UP){boolean valid=keyDown&&!event.isCanceled();keyDown=false;if(valid)activate();else if(!pending)release();return true;}return false;
    });
    b.setAccessibilityDelegate(new View.AccessibilityDelegate(){
      @Override public boolean performAccessibilityAction(View host,int action,Bundle args){
        if(action==AccessibilityNodeInfo.ACTION_CLICK&&b.isEnabled()){activate();return true;}
        return super.performAccessibilityAction(host,action,args);
      }
    });
    b.addOnAttachStateChangeListener(new View.OnAttachStateChangeListener(){
      public void onViewAttachedToWindow(View v){}
      public void onViewDetachedFromWindow(View v){finish();}
    });
  }
  @Override public boolean onTouch(View v,MotionEvent e) {
    int action=e.getActionMasked();
    if(action==MotionEvent.ACTION_DOWN){
      if(pending){suppressed++;return true;}
      if(!button.isEnabled()||!button.isClickable())return false;
      tracking=true;pointer=e.getPointerId(0);downX=e.getX();downY=e.getY();press();return true;
    }
    if(action==MotionEvent.ACTION_MOVE&&tracking){int i=e.findPointerIndex(pointer);if(i<0||Math.hypot(e.getX(i)-downX,e.getY(i)-downY)>slop*2)cancel();return true;}
    if(action==MotionEvent.ACTION_POINTER_DOWN||action==MotionEvent.ACTION_CANCEL){cancel();return true;}
    if(action==MotionEvent.ACTION_UP){
      boolean valid=tracking&&e.getPointerId(0)==pointer&&e.getX()>=-slop&&e.getX()<=button.getWidth()+slop&&e.getY()>=-slop&&e.getY()<=button.getHeight()+slop;
      tracking=false;if(valid)activate();else if(!pending)release();return true;
    }
    return tracking||pending;
  }
  private void cancel(){if(tracking)cancelled++;tracking=false;if(!pending)release();}
  private void press(){
    if(painted)return;painted=true;oldX=button.getScaleX();oldY=button.getScaleY();oldTranslation=button.getTranslationY();oldForeground=button.getForeground();
    GradientDrawable tint=new GradientDrawable();tint.setColor(0x30fff1ce);tint.setCornerRadius(WarTable.dp(button.getContext(),5));
    button.setForeground(tint);button.setPressed(true);button.setScaleX(oldX*.985f);button.setScaleY(oldY*.97f);button.setTranslationY(oldTranslation+WarTable.dp(button.getContext(),1));button.invalidate();
  }
  private void release(){if(!painted)return;painted=false;button.setPressed(false);button.setForeground(oldForeground);button.setScaleX(oldX);button.setScaleY(oldY);button.setTranslationY(oldTranslation);}
  private void activate(){
    if(pending){suppressed++;return;}
    if(!button.isEnabled()||!button.isClickable()||!button.isAttachedToWindow()){release();return;}
    pending=true;accepted++;acceptedAt=SystemClock.uptimeMillis();originalText=button.getText();press();
    busyText=GameLanguage.text(busyLabel(originalText.toString()));if(busyText!=null)button.setText(busyText);tick(button.getContext());
    // Paint acknowledgement before launch/ad/download callbacks occupy the UI thread.
    button.postOnAnimation(()->button.postOnAnimation(()->{
      if(!pending)return;
      if(!button.isAttachedToWindow()||!button.isShown()||!button.isEnabled()){finish();return;}
      try{dispatched++;button.performClick();}
      finally{if(pending){release();button.postDelayed(this::finish,Math.max(0,650-(SystemClock.uptimeMillis()-acceptedAt)));}}
    }));
  }
  private void finish(){
    tracking=false;keyDown=false;release();if(busyText!=null&&busyText.contentEquals(button.getText())&&originalText!=null)button.setText(originalText);
    pending=false;busyText=null;originalText=null;
  }
  private static String busyLabel(String text){
    String s=GameLanguage.sourceText(text).trim().toUpperCase(Locale.ROOT);
    if(s.startsWith("WATCH AD"))return "Opening ad…";
    if(s.startsWith("DOWNLOAD"))return "Downloading…";
    if(s.startsWith("PLAY")||s.startsWith("START")||s.startsWith("NEW CAMPAIGN")||s.startsWith("REPLAY")||s.equals("CRYSTAL SKIRMISH"))return "Starting…";
    if(s.equals("CONTINUE"))return "Loading…";return null;
  }
  private static synchronized void prepareSound(Context context){
    if(sounds!=null)return;
    sounds=new SoundPool.Builder().setMaxStreams(2).setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()).build();
    sounds.setOnLoadCompleteListener((pool,id,status)->{if(id==sample)soundReady=status==0;});sample=sounds.load(context.getApplicationContext(),R.raw.menu_click,1);
  }
  private static void tick(Context context){
    try{
      AudioManager audio=(AudioManager)context.getSystemService(Context.AUDIO_SERVICE);
      if(audio==null||audio.getRingerMode()!=AudioManager.RINGER_MODE_NORMAL||audio.isStreamMute(AudioManager.STREAM_SYSTEM)||audio.getStreamVolume(AudioManager.STREAM_SYSTEM)==0||Settings.System.getInt(context.getContentResolver(),Settings.System.SOUND_EFFECTS_ENABLED,1)==0){mutedSounds++;return;}
      if(soundReady&&sounds.play(sample,.22f,.22f,1,0,1f)>0)soundStreams++;else audio.playSoundEffect(AudioManager.FX_KEY_CLICK,.15f);
    }catch(RuntimeException ignored){/* Visual acknowledgement remains when audio is unavailable. */}
  }
}
