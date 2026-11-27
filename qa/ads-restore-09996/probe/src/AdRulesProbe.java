package com.rbabbit.adrulesprobe09996;
import android.app.*;import android.content.*;import android.os.*;import java.lang.reflect.*;import org.json.*;
/** Isolated preference namespace; does not edit real grants, wins, saves or purchases. */
public final class AdRulesProbe extends Instrumentation {
 Object records;Class<?> type;
 Object call(String name,Class<?>[] sig,Object... args)throws Exception{Method m=type.getDeclaredMethod(name,sig);m.setAccessible(true);return m.invoke(records,args);}
 boolean can(String map,boolean entitled)throws Exception{return (Boolean)call("canStart",new Class[]{String.class,String.class,boolean.class},"maps",map,entitled);}
 void require(boolean value,String why)throws Exception{if(!value)throw new Exception(why);}
 @Override public void onCreate(Bundle args){super.onCreate(args);start();}
 @Override public void onStart(){Bundle result=new Bundle();JSONObject report=new JSONObject();Context target=getTargetContext();String space="qa_ad_rules_09996";
  try{
   Class<?> config=Class.forName("com.rbabbit.blocknight.warzone.BuildConfig",true,target.getClassLoader());
   require(config.getField("MONETISATION_ENABLED").getBoolean(null),"Monetisation off");require(config.getField("MONETISATION_TEST").getBoolean(null),"Not demo mode");require(!config.getField("PLAY_STORE_BUILD").getBoolean(null),"Wrong distribution");
   require("ca-app-pub-3940256099942544/5224354917".equals(config.getField("REWARDED_AD_UNIT").get(null)),"Not Google demo unit");
   int id=target.getResources().getIdentifier("warzone_admob_app_id","string",target.getPackageName());require("ca-app-pub-3940256099942544~3347511713".equals(target.getString(id)),"Not Google demo app");
   target.deleteSharedPreferences(space);SharedPreferences data=target.getSharedPreferences(space,Context.MODE_PRIVATE);
   Context isolated=new ContextWrapper(target){@Override public SharedPreferences getSharedPreferences(String n,int mode){return getBaseContext().getSharedPreferences(space,mode);}};
   type=Class.forName("com.rbabbit.blocknight.warzone.MapRecords",true,target.getClassLoader());Constructor<?> ctor=type.getDeclaredConstructor(Context.class);ctor.setAccessible(true);records=ctor.newInstance(isolated);
   require(!can("ad_case",false),"Fresh map not locked");require(can("ad_case",true),"Entitlement not honoured");
   require((Boolean)call("grantToday",new Class[]{String.class,String.class},"maps","ad_case"),"Grant not saved");require(can("ad_case",false),"Today's grant not honoured");require(!can("other_map",false),"Grant leaked between maps");
   data.edit().putString("maps.ad_case.adDay","2000-01-01").commit();require(!can("ad_case",false),"Expired grant still valid");
   call("recordWin",new Class[]{String.class,String.class,String.class,String.class,long.class},"maps","win_case","easy","qa-run-96",60000L);
   call("recordWin",new Class[]{String.class,String.class,String.class,String.class,long.class},"maps","win_case","easy","qa-run-96",60000L);
   require(can("win_case",false),"Win not permanent");require("Wins: 1".equals(call("wins",new Class[]{String.class,String.class},"maps","win_case")),"Duplicate win counted");
   report.put("passed",true).put("demoIDsAndNormalChannel",true).put("freshLocked",true).put("entitlementBypass",true).put("dailyGrantPersists",true).put("grantMapScoped",true).put("expiredGrantLocks",true).put("winPermanentlyUnlocks",true).put("duplicateWinIgnored",true).put("isolatedFixture",space).put("realUserRecordsChanged",false);
   result.putString("report",report.toString());finish(Activity.RESULT_OK,result);
  }catch(Throwable e){result.putString("failure",e.toString());finish(Activity.RESULT_CANCELED,result);}finally{target.deleteSharedPreferences(space);}
 }
}
