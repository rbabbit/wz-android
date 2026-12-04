/* Offline presentation-only translations. Never rewrite a game catalog or command. */
(() => {
  'use strict';
  if (window.WarzoneI18n) return;
  const base='/warzone/ui/locales/', bridge=window.WarzoneLanguageAndroid;
  const protectedContent='[translate="no"],[data-wz-raw],[contenteditable="true"],script,style,code,pre,canvas,'+
    '.wt-factory-design-copy strong,.wt-design-name,.wt-saved-name,#wt-design-name-button,.wt-library-copy h2,#wt-blueprint-name,#wt-intelligence-name,'+
    '.room-details h2,.room-map,.mp-room-player-name,#mp-room-chat-log,#mp-room-map,#mp-room-title,'+
    '#mp-room-preview-name,.wt-player-name,[data-player-name]';
  let locale='en',selection='',initialized=false,catalog={},aliases={},folded=new Map(),codes=[],nativeLanguages=[],generation=0;
  let pending=new Set(),scheduled=false,applying=false;
  const originals=new WeakMap(),attributeOriginals=new WeakMap();
  const readStorage=()=>{try{return JSON.parse(localStorage.getItem('warzone-language-v1')||'null');}catch{return null;}};
  function resolve(value){
    const code=String(value||'').replace(/-/g,'_').replace(/\..*$/,'');
    const native=nativeLanguages.find(row=>[row.language,row.locale,row.fallback].some(c=>c.toLowerCase()===code.toLowerCase()));
    if(native)return native.catalog;
    const exact=codes.find(c=>c.toLowerCase()===code.toLowerCase());if(exact)return exact;
    if(/^zh/i.test(code))return /TW|HK|Hant/i.test(code)?'zh_TW':'zh_CN';
    return codes.find(c=>c.toLowerCase()===code.split('_')[0].toLowerCase())||'en';
  }
  function exact(value){
    const key=folded.get(value.toLowerCase());
    return key?catalog[key]:null;
  }
  function text(value,depth=0){
    if(value===null||value===undefined)return value;
    const source=String(value);if(locale==='en'||depth>4||!source.trim())return source;
    const key=source.trim(),direct=exact(key),alias=aliases[key.toLowerCase()];
    let translated=direct||(alias&&exact(alias));
    const compound={'all tanks':['All','Tanks'],'all borgs':['All','Cyborgs'],'cancel all':['Cancel','All']};
    if(!translated&&compound[key.toLowerCase()])translated=compound[key.toLowerCase()].map(part=>text(part,depth+1)).join(' ');
    if(!translated){const decorated=key.match(/^([‹›«»←→↑↓]+\s*)(.+)$/u);if(decorated)translated=decorated[1]+text(decorated[2],depth+1);}
    if(!translated){
      const parts=key.split(/(\s*\n\s*|\s+·\s+|\s+\/\s+|:\s+)/);
      if(parts.length>1)translated=parts.map((p,i)=>i%2?p:text(p,depth+1)).join('');
      else {
        const numbered=key.match(/^(.*?)(\s+[\d,.]+(?:\s*[%×x]|\s*\/\s*[\d,.]+)?[.!…]?)$/u);
        if(numbered){const prefix=text(numbered[1],depth+1);if(prefix!==numbered[1])translated=prefix+numbered[2];}
      }
    }
    return translated?source.slice(0,source.indexOf(key))+translated+source.slice(source.indexOf(key)+key.length):source;
  }
  function translateNode(node){
    const parent=node.parentElement;if(!parent||parent.closest(protectedContent+',input,textarea'))return;
    const prior=originals.get(node),current=node.data;
    const source=prior&&prior.result===current?prior.source:current,result=text(source);
    originals.set(node,{source,result});if(current!==result)node.data=result;
  }
  function attributes(element){
    if(element.closest(protectedContent))return;
    let records=attributeOriginals.get(element);if(!records){records={};attributeOriginals.set(element,records);}
    for(const key of ['aria-label','title','placeholder','alt','label']){
      const value=element.getAttribute(key);if(!value)continue;
      const prior=records[key],source=prior?.result===value?prior.source:value,result=text(source);
      records[key]={source,result};if(result!==value)element.setAttribute(key,result);
    }
  }
  function scan(root){
    if(root.nodeType===3){translateNode(root);return;}
    if(root.nodeType!==1&&root.nodeType!==9)return;
    if(root.nodeType===1){if(root.closest(protectedContent))return;attributes(root);}
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT,{
      acceptNode(n){return n.nodeType===1&&n.matches(protectedContent)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT;}
    });
    while(walker.nextNode()){const n=walker.currentNode;if(n.nodeType===3)translateNode(n);else attributes(n);}
  }
  function enqueue(node){pending.add(node);if(scheduled)return;scheduled=true;queueMicrotask(()=>{
    scheduled=false;applying=true;for(const n of pending)if(n.isConnected)scan(n);pending.clear();observer.takeRecords();applying=false;
  });}
  const observer=new MutationObserver(records=>{if(applying)return;for(const r of records){
    if(r.type==='childList')for(const node of r.addedNodes)enqueue(node);else enqueue(r.target);
  }});
  observer.observe(document,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['title','aria-label','placeholder','alt','label']});
  async function json(name){
    if(bridge?.catalog)return JSON.parse(bridge.catalog(name));
    const response=await fetch(base+name+'.json');if(!response.ok)throw Error('Language resource '+name);return response.json();
  }
  function persistSelection(){
    try{localStorage.setItem('warzone-language-v1',JSON.stringify({selection,locale,initialized}));bridge?.select?.(selection,initialized);}catch(error){console.warn(error);}
  }
  async function setLanguage(value,persist=true,initial=false){
    if(!initial)initialized=true;
    const ticket=++generation;selection=String(value||'');const next=resolve(selection||(navigator.languages?.[0]||navigator.language));
    const data=next==='en'?{}:await json(next);if(ticket!==generation)return;
    locale=next;catalog=data;folded=new Map(Object.keys(data).map(k=>[k.toLowerCase(),k]));
    if(persist)persistSelection();
    document.documentElement.lang=locale.replace(/_/g,'-');document.documentElement.dir=/^(ar|fa|he)(_|$)/.test(locale)?'rtl':'ltr';
    enqueue(document.documentElement);dispatchEvent(new CustomEvent('warzone-language-changed',{detail:{locale,selection}}));
  }
  function languageSetting(source){
    let section='';for(const line of String(source||'').split(/\r?\n/)){
      const header=line.match(/^\s*\[([^\]]+)\]/);if(header){section=header[1].toLowerCase();continue;}
      const setting=section==='general'&&line.match(/^\s*language\s*=\s*(.*?)\s*$/i);if(setting)return setting[1];
    }return null;
  }
  let preparedModule=null,configPath='',writtenLanguage=null,lastConfig='';
  const healthBridge=()=>window.WarzoneLanguageAndroid||window.parent?.WarzoneLanguageAndroid;
  let alwaysHealth=false;
  function healthAlways(){try{const android=healthBridge();if(typeof android?.alwaysHealthBars==='function')alwaysHealth=Boolean(android.alwaysHealthBars());}catch{}return alwaysHealth;}
  function writeHealth(){if(preparedModule?.FS)preparedModule.FS.writeFile('/tmp/warzone-health-bars-always',healthAlways()?'1':'0');}
  window.WarzoneHealthBars={always:healthAlways,setAlways(value){
    alwaysHealth=Boolean(value);try{healthBridge()?.setAlwaysHealthBars?.(alwaysHealth);}catch{}
    writeHealth();return alwaysHealth;
  }};
  function prepare(module,previousConfig){
    if(!module?.FS)return;preparedModule=module;
    // One local render setting for every native engine, including MP's iframe.
    let unitScale=2;
    try {
      const android=window.WarzoneLanguageAndroid||window.parent?.WarzoneLanguageAndroid;
      const selected=Number(android?.unitVisualScale?.());
      if(Number.isInteger(selected)&&selected>=1&&selected<=3)unitScale=selected;
    } catch (_) {}
    module.FS.mkdirTree('/tmp');
    module.FS.writeFile('/tmp/warzone-unit-visual-scale',String(unitScale));
    let structureScale=2;
    try {
      const android=window.WarzoneLanguageAndroid||window.parent?.WarzoneLanguageAndroid;
      const selected=Number(android?.structureVisualScale?.());
      if(Number.isInteger(selected)&&selected>=1&&selected<=3)structureScale=selected;
    } catch (_) {}
    module.FS.writeFile('/tmp/warzone-defence-visual-scale',String(structureScale));
    writeHealth();
    const dir=module.WZVAL_configDirPath||(typeof window.wz_js_get_config_dir_path==='function'?window.wz_js_get_config_dir_path():null);if(!dir)return;
    configPath=dir+'/config';let existing='';try{existing=module.FS.readFile(configPath,{encoding:'utf8'});}catch{}
    const previous=languageSetting(previousConfig??existing),stored=readStorage();
    // Import an older explicit Warzone selection once. Our own automatic config
    // carries a marker so a later device-locale change remains automatic.
    const imported=!initialized&&previous&&!/wzMobileLanguageAutomatic=1/.test(previousConfig??existing)?previous:null;
    if(imported)void setLanguage(imported);
    const requested=imported||(stored?.selection??selection);
    // Leave Automatic to the native engine's LANG/gettext resolution. Explicit
    // choices use Warzone IDs, which are not always the catalog filenames.
    writtenLanguage=requested?(nativeLanguages.find(row=>row.catalog===resolve(requested))?.language||requested):'';
    // Called AFTER the launcher's required graphics/control configuration is written.
    let general=false,inserted=false;const lines=[];
    for(const line of existing.split(/\r?\n/)){
      const header=line.match(/^\s*\[([^\]]+)\]/);
      if(header){if(general&&!inserted){lines.push('language='+writtenLanguage);inserted=true;}general=header[1].toLowerCase()==='general';}
      if(general&&/^\s*wzMobileLanguageAutomatic\s*=/i.test(line))continue;
      if(general&&/^\s*language\s*=/i.test(line)){if(!inserted){lines.push('language='+writtenLanguage);inserted=true;}}else lines.push(line);
    }
    if(!inserted){if(!general)lines.push('[General]');lines.push('language='+writtenLanguage);}
    const generalIndex=lines.findIndex(line=>/^\s*\[General\]\s*$/i.test(line));
    lines.splice(generalIndex+1,0,'wzMobileLanguageAutomatic='+((imported||selection)?'0':'1'));
    lastConfig=lines.join('\n');module.FS.writeFile(configPath,lastConfig);
    initialized=true;persistSelection();
  }
  // Native settings save through libc, so observe the config file rather than patching FS writes.
  setInterval(()=>{if(!preparedModule||!configPath)return;try{
    const current=preparedModule.FS.readFile(configPath,{encoding:'utf8'});if(current===lastConfig)return;lastConfig=current;
    const selected=languageSetting(current);if(selected!==null&&selected!==writtenLanguage){writtenLanguage=selected;void setLanguage(selected);}
  }catch{}},2000);
  addEventListener('storage',event=>{if(event.key==='warzone-language-v1'){const state=readStorage();if(state)void setLanguage(state.selection,false);}});
  const ready=(async()=>{
    const [index,a]=await Promise.all([json('index'),json('aliases')]);codes=index.locales.map(x=>x.code);nativeLanguages=index.nativeLanguages;aliases=Object.fromEntries(Object.entries(a).map(([k,v])=>[k.toLowerCase(),v]));
    let state=readStorage();if(bridge?.configuration)try{state=JSON.parse(bridge.configuration());}catch{}
    initialized=Boolean(state?.initialized);await setLanguage(state?.selection||'',true,true);
  })().catch(error=>console.warn('Language resources:',error));
  window.WarzoneI18n={ready,text,prepare,setLanguage,get locale(){return locale;},get selection(){return selection;}};
  addEventListener('DOMContentLoaded',()=>enqueue(document.documentElement),{once:true});
})();
