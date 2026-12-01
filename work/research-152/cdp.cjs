const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
const root=path.resolve(__dirname,'../..');
process.env.WZ_QA_DEVICE='emulator-5562';process.env.WZ_QA_PACKAGE='com.rbabbit.warzonetowers.lab';process.env.WZ_QA_CDP_PORT='9299';process.env.WZ_NATIVE_QA=__dirname;
const original=path.join(root,'tools/native-live.cjs');let s=fs.readFileSync(original,'utf8');
const begin=s.indexOf('tab=tabs.find('),end=s.indexOf(';if(!tab)',begin);
if(begin<0||end<0)throw Error('Unexpected retained WebView connector');
s=s.slice(0,begin)+"tab=tabs.find(t=>/mobile.*\.html/.test(t.url))"+s.slice(end);
const m=new Module(original,module);m.filename=original;m.paths=Module._nodeModulePaths(path.dirname(original));m._compile(s,original);module.exports=m.exports;
if(require.main===module)(async()=>{const c=await m.exports.connect();try{const code=process.argv[2]||'({url:location.href,session:PcMultiplayerSession.report()})';console.log(JSON.stringify(await c.host(code)));}finally{c.close();}})().catch(e=>{console.error(e);process.exitCode=1;});
