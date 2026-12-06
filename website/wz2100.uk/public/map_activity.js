// Focused public map activity. Aggregates never become invented match records.
const modes = new Set(['campaign','quick-towers','ffa','towers','maze-escort','challenge','maps','survival','crystal-skirmish','duel','multiplayer']);
const privateValue = /[a-f0-9]{64}|[a-f0-9]{8}-[a-f0-9-]{27,}/i;
const publicId = /^[a-f0-9]{32}$/;
const validName = name => typeof name === 'string' && name.trim().length > 0 && name.length <= 160 && !privateValue.test(name);
const metricKeys = ['sessions','seconds','finished','finishedUnknown','left','wins','losses','draws','detailed','combatReports','researchReports','localUnitKills','botUnitKills'];
const metric = n => typeof n === 'number' && Number.isFinite(n) && n >= 0;
const cache = new Map();
const el = (tag, cls='', text) => {const n=document.createElement(tag);n.className=cls;if(text!==undefined)n.textContent=String(text);return n;};
const link = (text, href, cls='') => {const a=el('a',cls,text);a.href=href;return a;};
const button = (text, run) => {const b=el('button','',text);b.type='button';b.addEventListener('click',run);return b;};

export function mapActivityRoute(mode, name, period='today', tab='summary', page=1) {
  if(!modes.has(mode)||!validName(name))throw Error('Invalid public map selection.');
  const q=new URLSearchParams();
  if(['week','yesterday'].includes(period))q.set('period',period);
  q.set('map',name);
  if(['days','reports'].includes(tab))q.set('tab',tab);
  if(Number.isInteger(page)&&page>1)q.set('page',String(page));
  return '#/activity/'+mode+'?'+q;
}

export function aggregateMapRows(rows,mode,name) {
  const exact=(rows||[]).filter(r=>r?.mode===mode&&r.map===name);
  const out={rowCount:exact.length,difficulties:new Set()};
  for(const key of metricKeys)out[key]=exact.length&&exact.every(r=>metric(r[key]))?exact.reduce((sum,r)=>sum+r[key],0):null;
  if(!exact.length)out.sessions=0;
  for(const r of exact)if(['easy','medium','hard','insane','online'].includes(r.difficulty))out.difficulties.add(r.difficulty);
  return out;
}

export function safeReport(row,mode,name) {
  if(!row||!publicId.test(row.id)||row.mode!==mode||row.map!==name||!validName(row.map)
    ||!['win','loss','draw','finished','left'].includes(row.result)
    ||typeof row.reportedAt!=='string'||!Number.isFinite(new Date(row.reportedAt).getTime()))return null;
  return {id:row.id,mode,map:name,result:row.result,reportedAt:row.reportedAt,
    seconds:metric(row.seconds)?row.seconds:null,engineSeconds:metric(row.engineSeconds)?row.engineSeconds:null,
    difficulty:['easy','medium','hard','insane','online'].includes(row.difficulty)?row.difficulty:'unknown',
    resumed:row.resumed===true,kind:mode==='multiplayer'?'multiplayer-report':'match'};
}

async function read(path, signal) {
  const old=cache.get(path);
  if(old&&Date.now()-old.time<60000)return old.data;
  const response=await fetch(path,{method:'GET',credentials:'omit',signal,headers:{Accept:'application/json'}});
  if(!response.ok)throw Error('Public report data is unavailable.');
  const data=await response.json();
  if(!signal?.aborted)cache.set(path,{time:Date.now(),data});
  return data;
}
const resultLabel = result => ({win:'Win',loss:'Loss',draw:'Draw',finished:'Completed · outcome unavailable',left:'Early exit'}[result]||'Unavailable');
const receiptLabel = value => new Intl.DateTimeFormat('en-GB',{dateStyle:'medium',timeStyle:'short',timeZone:'UTC'}).format(new Date(value))+' UTC';
function difficultyLabel(values){return [...values].map(s=>s[0].toUpperCase()+s.slice(1)).join(' · ')||'Unavailable';}
function pair(label,value){const n=el('div','ca-map-fact');n.append(el('dt','',label),el('dd','',value));return n;}
function focusRoute(ctx,name,tab='summary',page=1,period=ctx.period) {
  const base=mapActivityRoute(ctx.mode,name,period,tab,page),back=ctx.params.get('backPage');
  return /^\d{1,4}$/.test(back||'')&&Number(back)>1?base+'&backPage='+back:base;
}
function pageNav(ctx,h,total,tab,page,pages) {
  const nav=el('nav','ca-pagination');nav.setAttribute('aria-label',tab==='days'?'Receipt day pages':'Public report pages');
  const previous=button('Previous',()=>ctx.navigate(focusRoute(ctx,ctx.params.get('map'),tab,page-1)));
  const next=button('Next',()=>ctx.navigate(focusRoute(ctx,ctx.params.get('map'),tab,page+1)));
  previous.disabled=page<=1;next.disabled=page>=pages;
  nav.append(previous,el('span','',`Page ${page} of ${pages} · ${total} receipt days`),next);return nav;
}
async function dailyRows(ctx,h,name) {
  const dates=[];for(let at=Date.parse(ctx.range.from+'T00:00:00Z');at<=Date.parse(ctx.range.to+'T00:00:00Z');at+=86400000)dates.push(new Date(at).toISOString().slice(0,10));
  return Promise.all(dates.reverse().map(async date=>{
    try {
      const range={from:date,to:date};
      const payload=await read('/api/players?'+new URLSearchParams({days:'1',date,mode:ctx.mode}),ctx.signal);
      h.validateActivity(payload,ctx.mode,range);
      const totals=aggregateMapRows(payload.maps,ctx.mode,name);
      // A truncated map list cannot establish that an absent map had no reports.
      if(!totals.rowCount&&(!metric(payload.mapCount)||payload.mapCount>payload.maps.length))throw Error('Incomplete map coverage');
      return {date,totals};
    }catch(error){if(ctx.signal?.aborted)throw error;return {date,error:true};}
  }));
}
function reportRoute(ctx,name,id) {
  return focusRoute(ctx,name,'reports')+'&report='+id;
}

async function reportDetail(ctx,h,name) {
  const id=ctx.params.get('report');if(!publicId.test(id||''))throw Error('Invalid public report selection.');
  const payload=await read('/players/battle.json?'+new URLSearchParams({id}),ctx.signal);
  if(ctx.signal?.aborted)return;
  const row=safeReport(payload.battle,ctx.mode,name);if(!row)throw Error('This report does not match the selected mode and map.');
  ctx.setTitle(name+' · battle report',focusRoute(ctx,name,'reports'));
  const tabs=el('nav','tabs');tabs.setAttribute('aria-label','Battle report sections');
  const selected=['combat','research'].includes(ctx.params.get('section'))?ctx.params.get('section'):'summary';
  for(const [key,label]of [['summary','Report'],['combat','Combat'],['research','Research']]){
    const a=link(label,reportRoute(ctx,name,id)+(key==='summary'?'':'&section='+key));if(selected===key)a.setAttribute('aria-current','page');tabs.append(a);
  }
  const wrap=el('section','ca-map-detail'),facts=el('dl','ca-map-facts');
  if(selected==='summary'){
    const duration=n=>metric(n)?h.foreground(n,1):'Unavailable';
    const values=[['Result',resultLabel(row.result)],['Received',receiptLabel(row.reportedAt)],['Game clock',duration(row.engineSeconds)],['Foreground time',duration(row.seconds)],['Difficulty',row.difficulty],['Recording',row.resumed?'Resumed segment':'Session report']];
    if(['terminal-native','partial-timeout'].includes(payload.battle.captureStatus))values.push(['Native capture',payload.battle.captureStatus==='terminal-native'?'Final combat and research recorded':'Partial · final combat unavailable']);
    values.forEach(([k,v])=>facts.append(pair(k,v)));wrap.append(facts,el('p','ca-note','Receipt time is when the server received this report. It may be later than the game.'));
  }else{
    const allowed=['unitKills','unitsLost','structuresDestroyed','structuresLost','unitsBuilt','structuresBuilt'];
    const titles={unitKills:'Unit kills',unitsLost:'Units lost',structuresDestroyed:'Structures destroyed',structuresLost:'Structures lost',unitsBuilt:'Units built',structuresBuilt:'Structures built'};
    const people=(payload.battle.participants||[]).filter(p=>['local','bot','human'].includes(p.side)&&Number.isInteger(p.slot)&&p.slot>=0).slice(0,16);
    if(selected==='combat'){
      const table=el('table','ca-combat-table'),head=el('tr');
      for(const label of ['Participant',...allowed.map(key=>titles[key])])head.append(el('th','',label));
      const thead=el('thead'),body=el('tbody');thead.append(head);
      for(const p of people){const tr=el('tr');tr.append(el('th','',(p.side==='local'?'Local player':p.side==='bot'?'Bot':'Other human')+' · '+p.slot));for(const key of allowed)tr.append(el('td','',metric(p[key])?h.displayCount(p[key]):'Unavailable'));body.append(tr);}
      table.append(thead,body);wrap.append(people.length?table:el('p','empty','No combat observations were supplied for this report.'));
      ctx.host.replaceChildren(tabs,wrap);return;
    }
    const units=[];
    for(const p of people){
      const side=p.side==='local'?'Local player':p.side==='bot'?'Bot':'Other human';
      if(selected==='combat'){
        for(const key of allowed)if(metric(p[key]))units.push([side+' · slot '+p.slot+' · '+titles[key],h.displayCount(p[key])]);
      }else if(selected==='research'){
        const baseline=Array.isArray(p.researchBaseline)?p.researchBaseline:[],during=Array.isArray(p.researchDuringMatch)?p.researchDuringMatch:[];
        if(metric(p.researchCount))units.push([side+' · slot '+p.slot+' · known completed topics',h.displayCount(p.researchCount)]);
        if(Array.isArray(p.researchBaseline))units.push([side+' · slot '+p.slot+' · starting topics',h.displayCount(baseline.length)]);
        if(Array.isArray(p.researchDuringMatch))units.push([side+' · slot '+p.slot+' · new topics during play',h.displayCount(during.length)]);
        const topics=Array.isArray(p.researchDuringMatch)?during:(Array.isArray(p.researchCompleted)?p.researchCompleted:[]);
        for(const topic of topics)if(/^R-[A-Za-z0-9_.-]{1,95}$/.test(topic))units.push([side+' · slot '+p.slot,payload.researchLabels?.[topic]||topic]);
      }
    }
    const size=innerWidth<700?3:6,page=h.pageRows(units,Number(ctx.params.get('part'))||1,size);
    for(const [k,v]of page.rows)facts.append(pair(k,v));
    wrap.append(units.length?facts:el('p','empty','No '+selected+' observations were supplied for this report.'));
    if(selected==='research')wrap.append(el('p','ca-note','New topics are the difference from the first observed starting state; grants can be included. Starting technology is separate.'));
    if(page.pages>1){const nav=el('div','ca-pagination');const change=n=>ctx.navigate(reportRoute(ctx,name,id)+'&section='+selected+'&part='+n);const p=button('Previous',()=>change(page.page-1)),n=button('Next',()=>change(page.page+1));p.disabled=page.page<=1;n.disabled=page.page>=page.pages;nav.append(p,el('span','',`Page ${page.page} of ${page.pages}`),n);wrap.append(nav);}
  }
  ctx.host.replaceChildren(tabs,wrap);
}

export async function renderMapActivity(ctx,h) {
  const name=ctx.params.get('map');if(!modes.has(ctx.mode)||!validName(name))throw Error('Invalid public map selection.');
  if(ctx.params.has('report'))return reportDetail(ctx,h,name);
  const totals=aggregateMapRows(ctx.data.maps,ctx.mode,name);
  const returnPage=/^\d{1,4}$/.test(ctx.params.get('backPage')||'')?Number(ctx.params.get('backPage')):1;
  ctx.setTitle(name+' · reported play',h.activityRoute(ctx.mode,ctx.period,returnPage));
  const wrap=el('section','ca-map-view'),heading=el('div','ca-map-heading');
  const record=h.exactMap(ctx.records,ctx.mode,name),art=h.safeArtPath(record?.preview?.path,ctx.mode);
  if(art){const image=el('img','ca-map-preview');image.src=art;image.alt=name+' native map preview, not gameplay';image.width=56;image.height=48;heading.append(image);}
  const headingCopy=el('div');headingCopy.append(el('strong','',h.MODE_LABELS[ctx.mode]),el('p','muted',`${ctx.range.from} – ${ctx.range.to} · UTC receipt days`));heading.append(headingCopy);
  if(record&&/^[a-z0-9][a-z0-9-]{0,179}$/.test(record.id))heading.append(link('Map facts','#/maps/'+record.id+'?from='+encodeURIComponent(focusRoute(ctx,name)),'ca-map-facts-link'));
  const periods=el('div','ca-periods');periods.setAttribute('role','group');periods.setAttribute('aria-label','Map receipt period');
  for(const [key,label]of [['today','Today'],['yesterday','Yesterday'],['week','7 days']]){const b=button(label,()=>ctx.navigate(focusRoute(ctx,name,'summary',1,key)));b.setAttribute('aria-pressed',String(ctx.period===key));periods.append(b);}
  const toolbar=el('div','ca-map-toolbar');toolbar.append(heading,periods);
  const sessionCount=totals.rowCount||metric(ctx.data.mapCount)&&ctx.data.mapCount<=ctx.data.maps.length?totals.sessions:null;
  const summary=el('div','ca-summary');summary.append(el('strong','',`${h.displayCount(sessionCount)} session ${sessionCount===1?'report':'reports'}`),el('span','',difficultyLabel(totals.difficulties)),el('span','',h.foreground(totals.seconds,totals.sessions)+' foreground'));
  const tabs=el('nav','tabs');tabs.setAttribute('aria-label','Map activity sections');
  const selected=['days','reports'].includes(ctx.params.get('tab'))?ctx.params.get('tab'):'summary';
  for(const [key,label]of [['summary','Summary'],['days','By day'],['reports','Battle reports']]){const a=link(label,focusRoute(ctx,name,key));if(selected===key)a.setAttribute('aria-current','page');tabs.append(a);}
  const panel=el('div','ca-map-detail');wrap.append(toolbar,summary,tabs,panel);ctx.host.replaceChildren(wrap);
  if(!totals.rowCount){panel.append(el('p','empty','No aggregate report group was returned for this exact mode and map.'));return;}
  if(selected==='days'){
    panel.append(el('p','ca-status','Loading exact map receipt days…'));
    const rows=await dailyRows(ctx,h,name);if(ctx.signal?.aborted)return;
    const size=Math.min(4,Math.max(2,ctx.pageSize||4)),page=h.pageRows(rows,Number(ctx.params.get('page'))||1,size),list=el('div','ca-day-list');
    for(const r of page.rows){const item=el('article','ca-day-row');item.append(el('strong','',r.date));
      if(r.error)item.append(el('span','', 'Map data unavailable for this day.'));
      else if(!r.totals.rowCount)item.append(el('span','muted','No end reports received'));
      else {item.append(el('span','',`${h.displayCount(r.totals.sessions)} ${r.totals.sessions===1?'report':'reports'} · ${h.foreground(r.totals.seconds,r.totals.sessions)} foreground`),el('span','muted',`${h.displayCount(r.totals.finished)} completed · ${h.displayCount(r.totals.left)} early ${r.totals.left===1?'exit':'exits'}`));}
      list.append(item);
    }
    panel.replaceChildren(list,pageNav(ctx,h,rows.length,'days',page.page,page.pages),el('p','ca-note','Receipt dates are available; individual game start and end times are not established by these totals.'));return;
  }
  if(selected==='summary'){
    const facts=el('dl','ca-map-facts');
    facts.append(pair('Completed',h.displayCount(totals.finished)),pair('Early exits',h.displayCount(totals.left)),pair('Completed · outcome unavailable',h.displayCount(totals.finishedUnknown)),pair('Combat reports',h.displayCount(totals.combatReports)),pair('Research reports',h.displayCount(totals.researchReports)));
    if(metric(totals.detailed)&&totals.detailed>0){facts.append(pair('Wins',h.displayCount(totals.wins)),pair('Losses',h.displayCount(totals.losses)),pair('Draws',h.displayCount(totals.draws)));}
    if(metric(totals.localUnitKills))facts.append(pair('Local unit kills',h.displayCount(totals.localUnitKills)));
    if(metric(totals.botUnitKills))facts.append(pair('Bot unit kills',h.displayCount(totals.botUnitKills)));
    panel.append(facts,link('See receipt-day breakdown',focusRoute(ctx,name,'days'),'ca-day-link'));
    if(totals.finishedUnknown>0)panel.append(el('p','ca-note','Completed reports without an outcome cannot be classified as wins, losses or draws.'));
  }
  const loading=el('p','ca-status','Checking individual public reports…');panel.append(loading);
  const cursor=ctx.params.get('before');if(cursor&&!publicId.test(cursor))throw Error('Invalid public report cursor.');
  const query=new URLSearchParams({mode:ctx.mode,map:name,limit:String(Math.min(6,Math.max(2,ctx.pageSize||4)))});if(cursor)query.set('before',cursor);
  let feed;
  try{feed=await read('/players/battles.json?'+query,ctx.signal);}catch(error){if(ctx.signal?.aborted)return;loading.textContent='Individual report feed is unavailable. Aggregate totals above remain separate.';return;}
  if(ctx.signal?.aborted)return;
  if(!Array.isArray(feed.battles))throw Error('Invalid public report response.');
  const records=feed.battles.slice(0,Number(query.get('limit'))).map(r=>safeReport(r,ctx.mode,name));if(records.some(r=>r===null))throw Error('Public reports did not match the selected mode and map.');
  const within=records.filter(r=>{const date=new Date(r.reportedAt).toISOString().slice(0,10);return date>=ctx.range.from&&date<=ctx.range.to;});
  loading.textContent=!records.length&&!feed.nextCursor?'Individual match details were not supplied for these aggregate reports. Exact match times, game clocks, kills and research are unavailable.':`${within.length} individual public ${within.length===1?'report':'reports'} on this page within the selected UTC days.`;
  if(selected==='summary'&&within.length){panel.append(link('Open available battle reports',focusRoute(ctx,name,'reports')));return;}
  if(selected==='reports'){
    const list=el('div','ca-list');
    for(const row of within){const item=el('article','ca-row'),copy=el('div','ca-copy');copy.append(link(resultLabel(row.result),reportRoute(ctx,name,row.id),'ca-title'),el('span','ca-detail','Received '+receiptLabel(row.reportedAt)));item.append(copy,el('span','ca-stats',metric(row.engineSeconds)?h.foreground(row.engineSeconds,1)+' game clock':h.foreground(row.seconds,1)+' foreground'));list.append(item);}
    panel.append(list);
    if(cursor||publicId.test(feed.nextCursor||'')){const nav=el('div','ca-pagination');nav.append(link('Latest reports',focusRoute(ctx,name,'reports')));if(publicId.test(feed.nextCursor||''))nav.append(link('Older reports',focusRoute(ctx,name,'reports')+'&before='+feed.nextCursor));panel.append(nav);}
    panel.append(el('p','ca-note','Session totals can include older aggregate records and early exits with no individual public report.'));
  }
}
