package com.rbabbit.blocknight.warzone;

import android.content.Context;
import android.content.SharedPreferences;
import android.webkit.JavascriptInterface;
import org.json.JSONObject;
import org.json.JSONArray;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;

/** One offline display catalog for native Android and WebView UI. No game-state writes. */
final class GameLanguage {
  private static Context application;
  private static String selection="", locale="en";
  private static final Map<String,String> translated=new HashMap<>(), aliases=new HashMap<>();
  private static final Set<String> supported=new LinkedHashSet<>();
  private static final Map<String,String> nativeCatalogs=new HashMap<>();
  private static final Pattern SEPARATOR=Pattern.compile("(\\s*\\n\\s*|\\s+·\\s+|\\s+/\\s+|:\\s+)");
  private static final Pattern NUMBERED=Pattern.compile("^(.*?)(\\s+[\\d,.]+(?:\\s*[%×x]|\\s*/\\s*[\\d,.]+)?[.!…]?)$");

  static synchronized void initialize(Context context) {
    if(application!=null)return;
    application=context.getApplicationContext();
    try {
      JSONObject index=new JSONObject(read("index"));JSONArray rows=index.getJSONArray("locales");
      for(int i=0;i<rows.length();i++)supported.add(rows.getJSONObject(i).getString("code"));
      JSONArray nativeRows=index.getJSONArray("nativeLanguages");
      for(int i=0;i<nativeRows.length();i++){JSONObject row=nativeRows.getJSONObject(i);nativeCatalogs.put(fold(row.getString("language")),row.getString("catalog"));}
      JSONObject values=new JSONObject(read("aliases"));
      for(Iterator<String> keys=values.keys();keys.hasNext();){String key=keys.next();aliases.put(fold(key),values.getString(key));}
      selection=preferences().getString("selection","");load();
    } catch(Exception error){android.util.Log.w("WarzoneLanguage","Using English fallback",error);}
  }
  private static SharedPreferences preferences(){return application.getSharedPreferences("warzone_language_v1",Context.MODE_PRIVATE);}
  private static String fold(String value){return value.toLowerCase(Locale.ROOT);}
  private static String resolve(String value){
    String code=value.replace('-','_').replaceFirst("\\..*$","");
    if(nativeCatalogs.containsKey(fold(code)))return nativeCatalogs.get(fold(code));
    for(String supportedCode:supported)if(supportedCode.equalsIgnoreCase(code))return supportedCode;
    if(code.toLowerCase(Locale.ROOT).startsWith("zh"))return Pattern.compile("TW|HK|Hant",Pattern.CASE_INSENSITIVE).matcher(code).find()?"zh_TW":"zh_CN";
    for(String supportedCode:supported)if(supportedCode.equalsIgnoreCase(code.split("_")[0]))return supportedCode;
    return "en";
  }
  private static void load() throws Exception {
    locale=resolve(selection.isEmpty()?Locale.getDefault().toLanguageTag():selection);translated.clear();
    if(!"en".equals(locale)){
      JSONObject data=new JSONObject(read(locale));
      for(Iterator<String> keys=data.keys();keys.hasNext();){String key=keys.next();translated.put(fold(key),data.getString(key));}
    }
  }
  static synchronized String locale(){return locale;}
  static synchronized boolean english(){return "en".equals(locale)||locale.startsWith("en_");}
  static synchronized String text(CharSequence value){return value==null?null:translate(value.toString(),0);}
  static synchronized String sourceText(CharSequence value){
    if(value==null)return "";
    String text=value.toString();
    for(Map.Entry<String,String> entry:translated.entrySet())if(entry.getValue().equals(text))return entry.getKey();
    return text;
  }
  private static String translate(String source,int depth){
    if(depth>4||translated.isEmpty()||source.trim().isEmpty())return source;
    String key=source.trim(),result=translated.get(fold(key));
    if(result==null){String alias=aliases.get(fold(key));if(alias!=null)result=translated.get(fold(alias));}
    if(result==null){Matcher decorated=Pattern.compile("^([‹›«»←→↑↓]+\\s*)(.+)$").matcher(key);if(decorated.matches())result=decorated.group(1)+translate(decorated.group(2),depth+1);}
    if(result==null){
      Matcher parts=SEPARATOR.matcher(key);StringBuilder joined=new StringBuilder();int start=0;
      while(parts.find()){joined.append(translate(key.substring(start,parts.start()),depth+1)).append(parts.group());start=parts.end();}
      if(start>0){joined.append(translate(key.substring(start),depth+1));result=joined.toString();}
      else {Matcher number=NUMBERED.matcher(key);if(number.matches()){String prefix=translate(number.group(1),depth+1);if(!prefix.equals(number.group(1)))result=prefix+number.group(2);}}
    }
    if(result==null)return source;
    int offset=source.indexOf(key);return source.substring(0,offset)+result+source.substring(offset+key.length());
  }
  private static String read(String name) throws IOException {
    if(!name.matches("[A-Za-z_]+"))throw new IOException("Invalid language resource");
    try(InputStream input=application.getAssets().open("warzone/ui/locales/"+name+".json");ByteArrayOutputStream output=new ByteArrayOutputStream()){
      byte[] buffer=new byte[8192];for(int count;(count=input.read(buffer))!=-1;)output.write(buffer,0,count);
      return output.toString(StandardCharsets.UTF_8.name());
    }
  }
  static final class Bridge {
    Bridge(Context context){initialize(context);}
    @JavascriptInterface public int unitVisualScale(){return UnitVisualSettings.scale(application);}
    @JavascriptInterface public int structureVisualScale(){return StructureVisualSettings.scale(application);}
    @JavascriptInterface public int menuItemSize(){return MenuItemSettings.level(application);}
    @JavascriptInterface public boolean alwaysHealthBars(){return UnitVisualSettings.alwaysHealth(application);}
    @JavascriptInterface public void setAlwaysHealthBars(boolean value){UnitVisualSettings.setAlwaysHealth(application,value);}
    @JavascriptInterface public String configuration(){synchronized(GameLanguage.class){try{return new JSONObject().put("selection",selection).put("locale",locale).put("initialized",preferences().getBoolean("initialized",false)).toString();}catch(Exception ignored){return "{}";}}}
    @JavascriptInterface public String catalog(String name){synchronized(GameLanguage.class){try{
      if(!supported.contains(name)&&!"index".equals(name)&&!"aliases".equals(name))return "{}";
      return read(name);
    }catch(IOException error){return "{}";}}}
    @JavascriptInterface public void select(String value,boolean initialized){synchronized(GameLanguage.class){
      if(value==null||value.length()>24||(!value.isEmpty()&&!supported.contains(value)&&!nativeCatalogs.containsKey(fold(value))&&!"en".equals(value)))return;
      preferences().edit().putString("selection",value).putBoolean("initialized",initialized).apply();
      if(selection.equals(value))return;
      selection=value;try{load();}catch(Exception error){translated.clear();}
    }}
  }
  private GameLanguage(){}
}
