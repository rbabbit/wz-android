const fs=require('node:fs'),q=require('./cdp.cjs');
const delay=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const c=await q.connect();try{
 const action=process.argv[2];let result;
 if(action==='ready'){
  const end=Date.now()+45000;while(Date.now()<end){if(await c.host('!!document.getElementById("mp-room-ready")&&!document.getElementById("mp-room-ready").disabled'))break;await delay(250);}
  process.env.WZ_QA_UI_INPUT='trusted-cdp';await c.tap('#mp-room-ready');
  await c.wait('PcMultiplayerNative.state?.worldReady&&__warzoneCommands?.report().snapshot',45000);result={worldReady:true};
 }else if(action==='factory'){
  await c.evaluate('__warzoneCommands.open("factory");true');
  await c.wait('WarzoneUnitPreviews.report().cached>0||WarzoneUnitPreviews.report().failures.length',16000);
  result=await c.evaluate('WarzoneUnitPreviews.report()');c.screen('factory-native-previews');
 }else if(action==='state')result=await c.evaluate('({previews:WarzoneUnitPreviews.report(),phase:PcMultiplayerNative.state.phase,camera:PcMultiplayerNative.state.camera,errors:PcMultiplayerNative.errors})');
 fs.writeFileSync(__dirname+'/'+action+'.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
}finally{c.close()}})().catch(e=>{console.error(e);process.exitCode=1});
