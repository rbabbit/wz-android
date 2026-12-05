'use strict';
// Focused catalog, selection/config and non-destructive display regression checks.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'app/src/main/assets/warzone/ui/locales');
const index=JSON.parse(fs.readFileSync(path.join(dir,'index.json')));
const storage=new Map(),attributes={},intervals=[];
const element={nodeType:1,isConnected:true,closest:()=>null,getAttribute:()=>null,matches:()=>false};
const document={documentElement:element,createTreeWalker:()=>({nextNode:()=>false})};
const context={document,navigator:{languages:['en-US'],language:'en-US'},NodeFilter:{SHOW_ELEMENT:1,SHOW_TEXT:4,FILTER_REJECT:2,FILTER_ACCEPT:1},
 console,queueMicrotask,CustomEvent:class{constructor(type,options){this.type=type;this.detail=options?.detail;}},
 MutationObserver:class{observe(){}takeRecords(){return [];}},
 localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},
 addEventListener(){},dispatchEvent(){},setInterval:f=>intervals.push(f),
 WarzoneLanguageAndroid:{catalog:name=>fs.readFileSync(path.join(dir,name+'.json'),'utf8'),configuration:()=>'{"selection":""}',select(){}},
};context.window=context;vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(root,'app/src/main/assets/warzone/ui/language.js'),'utf8'),context);
async function main(){
 const api=context.WarzoneI18n;await api.ready;
 assert.equal(index.locales.length,41);
 for(const row of index.locales){await api.setLanguage(row.code);const raw=JSON.parse(fs.readFileSync(path.join(dir,row.code+'.json')));assert.equal(api.text('Manufacturing'),raw.Manufacturing,row.code);assert.equal(api.text('Blueprints'),raw.Blueprints,row.code);
  for(const label of ['Queue','Upgrade','Upgrading','Queued','Full','Build first','Unavailable']){
   assert.ok(raw[label],row.code+' '+label);
   assert.equal(api.text(label.toUpperCase()),raw[label],row.code+' '+label);
  }
 }
 for(const row of index.nativeLanguages){await api.setLanguage(row.language);assert.equal(api.locale,row.catalog,row.language);}
 await api.setLanguage('fr');assert.equal(api.text('MANUFACTURING'),'Fabrication');assert.equal(api.text('Engineering'),'Ingénérie');assert.equal(api.text('Wave 12'),'Vague 12');
 assert.equal(api.text('Arc Wave 2026'),'Arc Wave 2026');assert.equal(api.text('Cyborg mitrailleur'),'Cyborg mitrailleur');
 const files=new Map();const module={WZVAL_configDirPath:'/saved',FS:{mkdirTree(){},readFile:key=>{if(!files.has(key))throw Error('missing');return files.get(key);},writeFile:(key,value)=>files.set(key,value)}};
 files.set('/saved/config','[General]\nmouseKeyPan=2\ncdvol=73\n[Other]\nlanguage=de\n');api.prepare(module);
 assert.match(files.get('/saved/config'),/language=fr/);assert.match(files.get('/saved/config'),/cdvol=73/);assert.match(files.get('/saved/config'),/\[Other\]\nlanguage=de/);
 await api.setLanguage('cs_CZ');api.prepare(module);assert.match(files.get('/saved/config'),/language=cs_CZ/);
 files.set('/saved/config',files.get('/saved/config').replace('language=cs_CZ','language=de'));intervals[0]();await new Promise(r=>setImmediate(r));assert.equal(api.locale,'de');
 await api.setLanguage('');api.prepare(module);assert.match(files.get('/saved/config'),/wzMobileLanguageAutomatic=1/);
 const suffix=api.text(' '+ 'Factory'+' 2 ');assert.equal(suffix,' Factory 2 '); // English default and whitespace.
 const result={catalogs:41,nativeLanguageMappings:index.nativeLanguages.length,checks:'catalog/core-label parity, native language IDs, config sections/settings, saved-language changes, automatic selection, whitespace, native/user names',passed:true};
 fs.writeFileSync(path.join(root,'work/language-133/component-checks.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
}
main().catch(error=>{console.error(error);process.exitCode=1;});
