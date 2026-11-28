from pathlib import Path
import zipfile
R=Path.cwd();A=R/'app/src/main/assets';Q=R/'work/mp-polish-124'
# Retain the additional untouched engine launcher before the narrow compatibility change.
with zipfile.ZipFile(Q/'additional-before-edit.zip','x') as z:z.write(A/'multiplayer/engine.html','app/src/main/assets/multiplayer/engine.html')
p=A/'multiplayer/session.js';s=p.read_text().replace("let matchMap='';","let matchMap='',matchCapacity=0;")
s=s.replace("matchMap=typeof value.mapName==='string'?value.mapName:'';","matchMap=typeof value.mapName==='string'?value.mapName:'';matchCapacity=Number.isInteger(value.maxPlayers)?value.maxPlayers:0;")
s=s.replace("matchStartCounted=false;matchMap='';","matchStartCounted=false;matchMap='';matchCapacity=0;")
s=s.replace('session.roomSummary=()=>roomSnapshot?{mapName:roomSnapshot.mapName,maxPlayers:roomSnapshot.maxPlayers}:null;','session.roomSummary=()=>session.active&&matchMap?{mapName:matchMap,maxPlayers:matchCapacity}:null;');p.write_text(s)
p=A/'warzone/ui/command-wheel.js';s=p.read_text();s=s.replace("['save','queue','players','music','help'].filter(key=>key!=='save'||target(key))","['save','queue','players','music','help'].filter(key=>target(key))");p.write_text(s)
p=A/'multiplayer/engine.html';s=p.read_text();anchor=' const canvas=document.getElementById(\'canvas\');canvas.width=innerWidth;canvas.height=innerHeight;'
assert anchor in s
s=s.replace(anchor,anchor+'''
 // Match the existing launchers' narrow software-renderer terrain fallback.
 const graphicsArguments=[];let graphicsProbe;
 try{graphicsProbe=document.createElement('canvas').getContext('webgl2');const info=graphicsProbe?.getExtension('WEBGL_debug_renderer_info');const renderer=info?String(graphicsProbe.getParameter(info.UNMASKED_RENDERER_WEBGL)):'';if(/swiftshader/i.test(renderer))graphicsArguments.push('--notexturecompression');window.PcGraphicsCompatibility={renderer,uncompressedTerrain:graphicsArguments.length>0};}
 catch(_){/* Keep native hardware defaults when renderer detection is unavailable. */}
 finally{graphicsProbe?.getExtension('WEBGL_lose_context')?.loseContext();}
''')
s=s.replace('arguments:[...parent.PcMultiplayerSession.arguments,','arguments:[...parent.PcMultiplayerSession.arguments,...graphicsArguments,');p.write_text(s)
