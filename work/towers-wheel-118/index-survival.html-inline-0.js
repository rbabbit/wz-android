
const survivalMaps=[{"id":"tdn2","name":"EMAG TDN2","level":"Survival-TDN2-T1","rounds":60,"prepSeconds":240,"preview":"survival/previews/tdn2.png","width":128,"height":128},{"id":"wave","name":"EMAG Wave","level":"Survival-Wave-T1","rounds":60,"prepSeconds":240,"preview":"survival/previews/wave.png","width":128,"height":128}];
const survivalRequestedMap=new URLSearchParams(location.search).get('map');
const survivalMap=survivalMaps.find(value=>value.id===survivalRequestedMap);
if(!survivalMap)throw Error('Unknown Survival map.');
window.__warzoneSurvivalConfig=Object.freeze({mode:'survival',profile:'survival',map:survivalMap.id,mapName:survivalMap.name,level:survivalMap.level,player:0,enemyPlayer:1,players:2});
window.__warzoneSurvivalMaps=survivalMaps;
