const cache = new Map();
const modeLabels = {campaign:'Campaign',ffa:'Single Player','quick-towers':'Tower Rush',towers:'Tower Defence','maze-escort':'Tower Run',challenge:'Challenge',maps:'Maps',survival:'Survival','crystal-skirmish':'Crystal Skirmish',multiplayer:'Multiplayer',duel:'Duel'};
const el = (tag, cls='', text) => { const node=document.createElement(tag);node.className=cls;if(text!==undefined)node.textContent=text;return node; };
const labels = list => (list||[]).map(key=>modeLabels[key]||key).join(' · ');
const safeImage = path => typeof path==='string' && /^\/assets\/[A-Za-z0-9/_-]+\.(webp|png|jpe?g)$/.test(path) && !/multiplayer|(?:^|[\/_-])mp(?:[\/_-]|$)/i.test(path);
const text = value => value===null||value===undefined||value===''?'Not supplied':String(value);

function href(kind, id, params=new URLSearchParams()) {
  return '#/'+kind+(id?'/'+encodeURIComponent(id):'')+(params.size?'?'+params.toString():'');
}
function changed(params, values) {
  const next=new URLSearchParams(params);for(const [key,value] of Object.entries(values))value===null||value===''?next.delete(key):next.set(key,String(value));return next;
}
function directoryParams(params) { const next=new URLSearchParams(params);next.delete('tab');next.delete('part');return next; }
function backHref(ctx) {
  const from=ctx.params.get('from');
  if(typeof from==='string'&&/^#\/(?:home|maps|equipment|modes|activity)(?:\/[A-Za-z0-9._-]+)?(?:\?[A-Za-z0-9%&=+_.~-]*)?$/.test(from))return from;
  const params=directoryParams(ctx.params);params.delete('from');return href(ctx.kind,null,params);
}
function slicePage(rows, requested, size) {
  const pages=Math.max(1,Math.ceil(rows.length/size)),number=Number(requested),page=Number.isInteger(number)&&number>0?Math.min(number,pages):1;
  return {page,pages,rows:rows.slice((page-1)*size,page*size)};
}
function filterRows(kind, rows, params) {
  const q=(params.get('q')||'').trim().toLocaleLowerCase('en-GB'),mode=params.get('mode'),source=params.get('source'),players=params.get('players'),preview=params.get('preview'),profile=params.get('ruleset'),category=params.get('category'),family=params.get('family');
  return rows.filter(row=>{
    if(q&&!JSON.stringify([row.name,row.id,row.nativeId,row.slug,row.author,row.profileLabel,row.families]).toLocaleLowerCase('en-GB').includes(q))return false;
    if(mode&&!row.modes?.includes(mode)&&!(kind==='maps'&&mode==='maps'&&row.source==='archive'))return false;
    if(kind==='maps')return (!source||row.source===source)&&(!players||String(row.players)===players)&&(!preview||(preview==='available')===Boolean(row.preview));
    return (!profile||row.ruleset===profile)&&(!category||row.category===category)&&(!family||row.families?.includes(family));
  });
}
async function read(path, signal, type='json') {
  const response=await fetch(path,{signal,credentials:'omit',headers:{Accept:type==='json'?'application/json':'text/html'}});
  if(!response.ok)throw new Error('The approved record could not be loaded.');
  return type==='json'?response.json():response.text();
}
async function index(kind, signal) {
  if(cache.has(kind))return cache.get(kind);
  const payload=await read('/data/'+kind+'.json',signal);
  if(!Array.isArray(kind==='maps'?payload.maps:payload.records))throw new Error('The catalog data is unavailable.');
  cache.set(kind,payload);return payload;
}
function image(path, alt, limit) {
  if(!safeImage(path))return el('span','cg-unavailable','Preview unavailable');
  const img=el('img');img.src=path;img.alt=alt;img.loading='lazy';img.decoding='async';img.style.maxWidth=limit+'px';img.style.maxHeight=limit+'px';img.style.objectFit='contain';
  img.addEventListener('error',()=>img.replaceWith(el('span','cg-unavailable','Preview unavailable')),{once:true});return img;
}
function link(label, target, cls='') { const a=el('a',cls,label);a.href=target;return a; }
function pager(ctx, page, pages, onPage, label='Page') {
  const nav=el('nav','cg-pager');nav.setAttribute('aria-label',label+' navigation');
  const previous=el('button','', 'Previous'),next=el('button','','Next');previous.type=next.type='button';previous.disabled=page<=1;next.disabled=page>=pages;
  previous.addEventListener('click',()=>onPage(page-1));next.addEventListener('click',()=>onPage(page+1));
  const status=el('span','',`${label} ${page} of ${pages}`);status.setAttribute('aria-live','polite');nav.append(previous,status,next);return nav;
}
function toolbar(ctx, payload) {
  const form=el('form','cg-toolbar'),input=el('input');input.type='search';input.name='q';input.value=ctx.params.get('q')||'';input.placeholder=ctx.kind==='maps'?'Find a map or native ID':'Find equipment, research or native ID';input.setAttribute('aria-label',input.placeholder);
  const search=el('button','','Search');search.type='submit';form.append(input,search);
  form.addEventListener('submit',event=>{event.preventDefault();ctx.navigate(href(ctx.kind,null,changed(directoryParams(ctx.params),{q:input.value.trim(),page:1})));});
  if(ctx.params.size)form.append(link('Clear',href(ctx.kind), 'cg-clear'));
  return form;
}
function mapCard(row, params) {
  const card=el('article','cg-map-card'),a=link('',href('maps',row.id,directoryParams(params)));
  a.append(image(row.preview?.path,`${row.name} native terrain preview`,80));const copy=el('div','cg-card-copy');copy.append(el('strong','',row.name),el('span','',`${text(row.width)} × ${text(row.height)} tiles · ${row.players===null?'Campaign terrain':text(row.players)+' slots'}`),el('span','',labels(row.modes)||'Official map archive'));a.append(copy);card.append(a);return card;
}
function equipmentRow(row, payload, params) {
  const a=link('',href('equipment',row.slug,directoryParams(params)),'cg-equipment-row');a.append(image(row.image,`${row.name} research illustration`,32));
  const identity=el('span','cg-equipment-identity');identity.append(el('strong','',row.name),el('small','',row.nativeId));
  a.append(identity,el('span','cg-profile',row.profileLabel),el('span','cg-category',payload.categoryLabels?.[row.category]||row.category));return a;
}
function renderDirectory(ctx,payload) {
  ctx.setTitle(ctx.kind==='maps'?'Battlefields':'Equipment & research','#/home');
  const all=ctx.kind==='maps'?payload.maps:payload.records,matches=filterRows(ctx.kind,all,ctx.params),limit=ctx.kind==='maps'?6:10,size=Math.max(1,Math.min(limit,Math.floor(Number(ctx.pageSize)||limit))),page=slicePage(matches,ctx.params.get('page'),size);
  const group=el('section',ctx.kind==='maps'?'cg-map-grid':'cg-equipment-list');
  for(const row of page.rows)group.append(ctx.kind==='maps'?mapCard(row,ctx.params):equipmentRow(row,payload,ctx.params));
  if(!matches.length)group.append(el('p','cg-empty','No exact catalog entries match this search.'),link('Browse all '+ctx.kind,href(ctx.kind)));
  const count=el('p','cg-count',`${matches.length.toLocaleString('en-GB')} records`);ctx.host.replaceChildren(toolbar(ctx,payload),count,group,pager(ctx,page.page,page.pages,n=>ctx.navigate(href(ctx.kind,null,changed(directoryParams(ctx.params),{page:n})))));
}

function rewriteHref(value, ctx) {
  if(!value)return null;
  const match=value.match(/^\/(maps|equipment|tech)\/([^/?#]+)\/?(?:\?([^#]*))?(?:#.*)?$/);
  if(match)return href(match[1]==='tech'?'equipment':match[1],decodeURIComponent(match[2]),new URLSearchParams(match[3]||''));
  const directory=value.match(/^\/(maps|equipment)\/?(?:\?([^#]*))?$/);if(directory)return href(directory[1],null,new URLSearchParams(directory[2]||''));
  const mode=value.match(/^\/modes\/([a-z0-9-]+)\/?$/);if(mode)return '#/modes/'+mode[1];
  if(value.startsWith('/sources/'))return '/records/sources/'+value.slice('/sources/'.length);
  if(value.startsWith('#'))return '/records/'+ctx.kind+'/'+encodeURIComponent(ctx.id)+'/'+value;
  if(/^https:\/\//.test(value)||/^\/assets\/[A-Za-z0-9/_.-]+$/.test(value))return value;
  return null;
}
function clean(original,ctx) {
  const copy=original.cloneNode(true);copy.querySelectorAll('script,style,link,iframe,object,embed,video,audio,form,canvas').forEach(n=>n.remove());
  for(const node of [copy,...copy.querySelectorAll('*')]) {
    for(const attribute of [...node.attributes])if(/^on/i.test(attribute.name)||['style','srcset'].includes(attribute.name))node.removeAttribute(attribute.name);
    if(node.tagName==='IMG'){const src=node.getAttribute('src');if(!safeImage(src)){node.replaceWith(el('span','cg-unavailable','Preview unavailable'));continue;}node.style.maxWidth=(ctx.kind==='equipment'?32:80)+'px';node.style.maxHeight=(ctx.kind==='equipment'?32:80)+'px';node.style.objectFit='contain';}
    if(node.tagName==='A'){const target=rewriteHref(node.getAttribute('href'),ctx);if(!target){node.removeAttribute('href');continue;}node.setAttribute('href',target);if(!target.startsWith('#/')){node.target='_blank';node.rel='noopener';}else{node.removeAttribute('target');node.removeAttribute('rel');}}
  }
  return copy;
}
function fact(label,value) { const item=el('div','cg-fact');item.append(el('dt','',label));const dd=el('dd');dd.append(value instanceof Node?value:document.createTextNode(text(value)));item.append(dd);return item; }
function facts(entries) { const dl=el('dl','cg-facts');for(const [key,value]of entries)dl.append(fact(key,value));return dl; }
function labeled(label,body) {const block=el('div','cg-detail-item');if(label)block.append(el('strong','cg-item-label',label));if(body.tagName==='LI'){const list=el('ul','cg-path-list');list.append(body);block.append(list);}else block.append(body);return block;}
function cellValue(cell,ctx){const value=el('span','cg-native-value'),copy=clean(cell,ctx);value.append(...copy.childNodes);return value;}
function unitsFrom(original,ctx) {
  if(!original)return [];
  const units=[],heading=original.querySelector('h2,h3')?.textContent?.trim()||'';
  for(const child of [...original.children]) {
    if(child.matches('h1,h2,h3,summary,.eyebrow,.section-heading,.eq-featured-stats'))continue;
    if(child.matches('dl')){for(const item of child.children){const list=el('dl','cg-facts');list.append(clean(item,ctx));units.push(list);}continue;}
    if(child.matches('ul,ol')){for(const item of child.children)units.push(labeled(heading,clean(item,ctx)));continue;}
    const table=child.matches('table')?child:child.querySelector('table');
    if(table){const caption=table.querySelector('caption');if(caption)units.push(el('p','cg-caption',caption.textContent));const headers=[...table.querySelectorAll('thead th')].map(n=>n.textContent);for(const row of table.querySelectorAll('tbody tr')){const cells=[...row.children];if(cells.length===2)units.push(facts([[cells[0].textContent,cellValue(cells[1],ctx)]]));else units.push(facts(cells.map((cell,i)=>[headers[i]||'Native value',cellValue(cell,ctx)])));}continue;}
    if(child.matches('.eq-grid')){for(const item of child.children)units.push(clean(item,ctx));continue;}
    units.push(clean(child,ctx));
  }
  return units;
}
function sectionsUnits(doc,selector,ctx){return [...doc.querySelectorAll(selector)].flatMap(section=>unitsFrom(section,ctx));}
function detailHead(ctx,row,imagePath,caption) {
  const head=el('div','cg-detail-head');head.append(image(imagePath,ctx.kind==='maps'?`${row.name} native terrain preview`:`${row.name} research illustration`,ctx.kind==='maps'?170:32));const identity=el('div','cg-detail-identity');identity.append(el('strong','',row.name),el('p','',ctx.kind==='maps'?labels(row.modes)||'Official map archive':row.profileLabel),el('p','cg-caption',caption));head.append(identity);return head;
}
async function sourceMapUnits(ctx,row) {
  let source=cache.get('sources');if(!source){source=await read('/records/sources/',ctx.signal,'html');cache.set('sources',source);}
  const doc=new DOMParser().parseFromString(source,'text/html'),record=doc.getElementById('map-'+row.id);
  if(!record)return [el('p','','Source evidence is unavailable for this exact catalog record.'),link('Open the approved source record','/records/sources/#map-'+row.id)];
  return unitsFrom(record,ctx);
}
async function detailTabs(ctx,row,head,tabs) {
  const selected=tabs.find(t=>t.id===ctx.params.get('tab'))||tabs.find(t=>t.default)||tabs[0],nav=el('nav','cg-tabs');nav.setAttribute('aria-label','Record sections');
  for(const tab of tabs){const a=link(tab.label,href(ctx.kind,ctx.id,changed(ctx.params,{tab:tab.id,part:null})));if(tab===selected)a.setAttribute('aria-current','page');nav.append(a);}
  const panel=el('section','cg-panel');panel.setAttribute('aria-label',selected.label);ctx.host.replaceChildren(head,nav,panel);
  const units=typeof selected.units==='function'?await selected.units():selected.units;if(ctx.signal.aborted)return;
  const size=Math.max(2,Math.min(8,Math.floor(Number(ctx.pageSize)||6))),page=slicePage(units,ctx.params.get('part'),size);
  if(!units.length)panel.append(el('p','cg-empty','No additional values are supplied for this section.'));
  for(const unit of page.rows)panel.append(unit);
  if(page.pages>1)panel.append(pager(ctx,page.page,page.pages,n=>ctx.navigate(href(ctx.kind,ctx.id,changed(ctx.params,{tab:selected.id,part:n}))),selected.label));
}
async function mapDetail(ctx,row,doc) {
  const caption=doc.querySelector('.terrain-figure figcaption')?.textContent||row.preview?.kind||'Native terrain preview, not gameplay.';
  const head=detailHead(ctx,row,row.preview?.path,caption),factsList=[['Dimensions',`${text(row.width)} × ${text(row.height)} native tiles`],['Player slots',text(row.players)],['Terrain',text(row.tileset)],['Author',text(typeof row.author==='object'?row.author?.name:row.author)],['Catalog identity',row.id],['Native identity',text(row.nativeId)],['Catalog source',row.source]];
  const overview=factsList.map(pair=>facts([pair]));
  const modeLinks=el('div','cg-record-links');for(const mode of row.modes||[])modeLinks.append(link(modeLabels[mode]||mode,'#/modes/'+mode));overview.push(modeLinks);
  const scenario=[...doc.querySelectorAll('.map-intel>p')].filter(p=>!p.classList.contains('caption')).map(p=>clean(p,ctx));
  const tabs=[{id:'facts',label:'Facts',units:overview}];if(scenario.length)tabs.push({id:'scenario',label:'Scenario',units:scenario});tabs.push({id:'sources',label:'Sources',units:()=>sourceMapUnits(ctx,row)});
  await detailTabs(ctx,row,head,tabs);
}
async function equipmentDetail(ctx,row,payload,doc) {
  const head=detailHead(ctx,row,row.image,row.image?'Research illustration, not a complete unit render.':'No verified illustration is assigned.'),overview=[facts([['Native identity',row.nativeId]]),facts([['Native profile',row.profileLabel]]),facts([['Category',payload.categoryLabels?.[row.category]||row.category]]),facts([['Android data snapshot',text(payload.sourceVersion)]]),facts([['Modes',labels(row.modes)]])];
  const stats=sectionsUnits(doc,'.eq-stat-section,.eq-research-cost,.eq-effects',ctx),research=sectionsUnits(doc,'.eq-main-data>.eq-path-section',ctx),rules=sectionsUnits(doc,'.eq-availability',ctx),sources=sectionsUnits(doc,'.eq-source-details',ctx),variants=sectionsUnits(doc,'.eq-variants',ctx),related=sectionsUnits(doc,'.eq-related',ctx);
  const tabs=[{id:'overview',label:'Record',units:overview},{id:'stats',label:row.kind==='research'?'Requirements & effects':'Stats',units:stats,default:row.kind!=='research'},{id:'research',label:'Research links',units:research,default:row.kind==='research'},{id:'rules',label:'Mode rules',units:rules},{id:'sources',label:'Sources',units:sources}];
  if(variants.length)tabs.push({id:'variants',label:'Other profiles',units:variants});if(related.length)tabs.push({id:'related',label:'Related',units:related});await detailTabs(ctx,row,head,tabs);
}

export async function renderCatalog(ctx) {
  if(!['maps','equipment'].includes(ctx.kind))throw new Error('Unsupported catalog.');
  ctx.host.replaceChildren(el('p','cg-loading','Loading '+ctx.kind+'…'));
  try {
    const payload=await index(ctx.kind,ctx.signal);if(ctx.signal.aborted)return;
    if(!ctx.id){renderDirectory(ctx,payload);return;}
    const rows=ctx.kind==='maps'?payload.maps:payload.records,row=rows.find(r=>(ctx.kind==='maps'?r.id:r.slug)===ctx.id);
    if(!row){ctx.setTitle('Record unavailable',href(ctx.kind));ctx.host.replaceChildren(el('p','cg-empty','This exact catalog identity is not available. No similar-name record has been substituted.'),link('Browse the catalog',href(ctx.kind)));return;}
    ctx.setTitle(row.name,backHref(ctx));
    const html=await read('/records/'+ctx.kind+'/'+encodeURIComponent(ctx.id)+'/',ctx.signal,'html');if(ctx.signal.aborted)return;
    const doc=new DOMParser().parseFromString(html,'text/html');
    if(ctx.kind==='maps')await mapDetail(ctx,row,doc);else await equipmentDetail(ctx,row,payload,doc);
  } catch(error) {
    if(ctx.signal.aborted||error.name==='AbortError')return;
    ctx.host.replaceChildren(el('p','cg-error',error.message||'The approved catalog is unavailable.'),link('Back to '+ctx.kind,href(ctx.kind)));
  }
}
