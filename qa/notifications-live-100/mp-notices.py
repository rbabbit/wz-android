import sys,time,json
sys.path.insert(0,'qa/notifications-live-100');import check100 as q,fastqa as f
code="""(()=>{const g=document.getElementById('warzone-game-frame').contentWindow,c=(g.LaunchedModule||g.Module).canvas;const k=(type,key,code,keyCode,ctrl=false,loc=0)=>c.dispatchEvent(new g.KeyboardEvent(type,{key,code,keyCode,which:keyCode,ctrlKey:ctrl,location:loc,bubbles:true,cancelable:true}));k('keydown','Control','ControlLeft',17,true,1);setTimeout(()=>k('keydown','=','Equal',187,true),700);setTimeout(()=>k('keyup','=','Equal',187,true),2000);setTimeout(()=>k('keyup','Control','ControlLeft',17,false,1),2700);return true;})()"""
q.evaluate(code);time.sleep(3);q.shot('10-real-mp-command-refused')
q.evaluate("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,c=(g.LaunchedModule||g.Module).canvas;for(const [delay,type]of [[0,'keydown'],[1200,'keyup']])setTimeout(()=>c.dispatchEvent(new g.KeyboardEvent(type,{key:'`',code:'Backquote',keyCode:192,which:192,bubbles:true,cancelable:true})),delay);return true;})()")
time.sleep(1.5);q.shot('11-real-mp-console-history')
(q.O/'private-host/stop.request').write_text('Stop owned private host for actual disconnect notification test.\n')
f.wait("PcMultiplayerSession.phase!=='game'",45);q.shot('12-real-mp-disconnect');print(q.evaluate("JSON.stringify({phase:PcMultiplayerSession.phase,text:document.body.innerText.slice(-1000)})"),flush=True)
