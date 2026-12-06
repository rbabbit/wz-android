"""Root-run only. Uses retained owned5562 observer; no fixture runs on import."""
from pathlib import Path
import json,sys,time,hashlib
Q=Path(__file__).resolve().parent
sys.path.insert(0,str(Q.parent/'home-nine-197'))
import check as home
qa=home.qa

def record(name,value):
    (Q/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    return value

def observe():
    return qa.evaluate('''(()=>{let fixture=window.__ffaQaNativeFixture;try{const m=window.LaunchedModule||window.Module,t=m.FS.readFile(m.WZVAL_configDirPath+'/logs/init.0.log',{encoding:'utf8'}),i=t.lastIndexOf('BNQA:');if(i>=0)fixture=JSON.parse(t.slice(i+5).split('\\n')[0]);}catch(_){}return {hook:window.__telemetryQaHook,fixture,ffa:window.__warzoneFfa?.report?.(),capture:window.__towersHtml?.report?.(),touch:window.__kalaWarzoneTouch?.report?.(),error:window.__blockNightLastWindowError};})()''')

def hook_fixture():
    fixture=(Q/'native-fixture.js').read_text()
    code='''(()=>{
      const m=window.Module;
      if(!m || window.__warzoneFfa?.report?.().snapshot)throw Error('Native module unavailable or match already active');
      window.__telemetryQaHook={installed:false,beforeMatch:true};
      window.addEventListener('blocknight-engine-output',e=>{const s=String(e.detail?.text||''),i=s.indexOf('BNQA:');if(i>=0){try{window.__ffaQaNativeFixture=JSON.parse(s.slice(i+5));}catch(_){}}});
      const install=()=>{
        if(m.FS && !window.__telemetryQaHook.installed){
          const p='/data/mp/multiplay/script/rules/init.js';
          if(!m.FS.analyzePath(p).exists)return;
          if(window.__warzoneFfa?.report?.().snapshot){window.__telemetryQaHook.error='Match already active';clearInterval(timer);return;}
          const before=m.FS.readFile(p,{encoding:'utf8'});
          m.FS.writeFile(p,before+'\\n'+FIXTURE,{encoding:'utf8'});
          window.__telemetryQaHook.installed=true;
          clearInterval(timer);
        }
      };
      const timer=setInterval(install,10);install();
      return window.__telemetryQaHook;
    })()'''.replace('FIXTURE',json.dumps(fixture))
    return qa.evaluate(code)

if __name__=='__main__':
    action=sys.argv[1]
    if action=='launch':
        rows=home.controls()
        if not home.node('START FFA',rows):
            if not home.node('Tower Rush',rows):
                import routes
                routes.home()
            home.tap('Single Player')
        home.tap('START FFA')
        qa.wait('!!window.Module?.monitorRunDependencies',20)
        record('fixture-hook',hook_fixture())
        print('Native runtime fixture hook installed before startup',flush=True)
    elif action=='state':
        value=record('latest-runtime',observe());f=value.get('ffa',{}).get('snapshot',{}) or {}
        print(json.dumps({'hook':value.get('hook'),'fixtureStage':value.get('fixture',{}).get('stage'),'fixtureError':value.get('fixture',{}).get('error'),'phase':f.get('phase'),'time':f.get('gameTime'),'capture':value.get('capture',{}).get('capture'),'error':value.get('error')}))
    elif action=='screen':
        (Q/(sys.argv[2]+'.png')).write_bytes(qa.adb('exec-out','screencap','-p'))
    elif action=='native-log':
        code='''(()=>{const m=window.LaunchedModule||window.Module,fs=m.FS,d=m.WZVAL_configDirPath+'/logs';return fs.readdir(d).filter(n=>/^gamelog_/.test(n)).map(n=>({name:n,text:fs.readFile(d+'/'+n,{encoding:'utf8'})}));})()'''
        value=qa.evaluate(code);record('native-terminal-log',value);print('Retained native log files:',len(value))
