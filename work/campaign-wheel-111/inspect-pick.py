from qa111 import *
print(e("(()=>{let g=document.getElementById('warzone-game-frame').contentWindow,m=g.Module,fs=m.FS,p=m.WZVAL_configDirPath+'/savegames/campaign';let dirs=fs.readdir(p);let values=[];for(let d of dirs)try{let data=JSON.parse(fs.readFile(p+'/'+d+'/droid.json',{encoding:'utf8'}));values.push({d,units:Object.values(data).filter(t=>[160001,160003,160005].includes(t.id)).map(t=>({id:t.id,pos:t.position}))});}catch(_){}return JSON.stringify({dirs,values});})()"))
shot('movement-pick-inspect')
