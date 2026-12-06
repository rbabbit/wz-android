// Local compact preview. Public GETs only; imagery never establishes a battle.
export const MODE_LABELS = Object.freeze({campaign:'Campaign','quick-towers':'Tower Rush',ffa:'Single Player',towers:'Tower Defence','maze-escort':'Tower Run',challenge:'Challenge',maps:'Maps',survival:'Survival','crystal-skirmish':'Crystal Skirmish',duel:'1v1 Duel',multiplayer:'Multiplayer'});
const knownMode = mode => typeof mode === 'string' && Object.hasOwn(MODE_LABELS, mode);
const privateIdentity = /[a-f0-9]{64}|[a-f0-9]{8}-[a-f0-9-]{27,}/i;
const nf = new Intl.NumberFormat('en-GB');
const active = new WeakMap();
export const observed = value => typeof value === 'number' && Number.isFinite(value) && value >= 0;
export const displayCount = value => observed(value) ? nf.format(value) : 'Unavailable';
export const safeMapName = value => typeof value === 'string' && value.trim() && value.length <= 160 && !privateIdentity.test(value) ? value : 'Unknown map';

export function foreground(seconds, sessions) {
  if (!observed(sessions) || sessions <= 0 || !observed(seconds)) return 'Unavailable';
  const amount = Math.floor(seconds), h = Math.floor(amount / 3600), m = Math.floor(amount % 3600 / 60), s = amount % 60;
  return h ? `${h}h ${m}m ${s}s` : m ? `${m}m ${s}s` : `${s}s`;
}

export function reportedStarts(starts, mode, coverage) {
  const source = coverage?.releasedClientCompatibility || coverage?.coverage || coverage?.modes || [];
  const rows = Array.isArray(source) ? source : Object.values(source);
  const row = rows.find(item => item?.mode === mode);
  if (starts === 0 && (row?.startsReported === false || row?.reportedMode && row.reportedMode !== mode)) return 'Unavailable';
  return displayCount(starts);
}

export function periodRange(period, now = new Date()) {
  const end = new Date(now.toISOString().slice(0, 10) + 'T00:00:00Z');
  if (period === 'yesterday') end.setUTCDate(end.getUTCDate() - 1);
  const start = new Date(end);
  const days = period === 'week' ? 7 : 1;
  start.setUTCDate(start.getUTCDate() - days + 1);
  return {days, date:end.toISOString().slice(0, 10), from:start.toISOString().slice(0, 10), to:end.toISOString().slice(0, 10)};
}

export function activityRoute(mode = null, period = 'today', page = 1) {
  if (mode !== null && mode !== '' && !knownMode(mode)) throw new Error('Unknown activity mode');
  const params = new URLSearchParams();
  if (period === 'yesterday' || period === 'week') params.set('period', period);
  if (Number.isInteger(page) && page > 1) params.set('page', String(page));
  return '#/activity' + (mode ? '/' + mode : '') + (params.size ? '?' + params : '');
}

export function safeArtPath(path, mode) {
  if (mode === 'multiplayer' || typeof path !== 'string' || /multiplayer[-_.]/i.test(path)) return null;
  return /^\/assets\/library\/(?:media|maps|scenarios)\/[a-zA-Z0-9/_-]+\.(?:webp|png|jpe?g)$/.test(path) ? path : null;
}

export function exactMap(records, mode, name) {
  if (!knownMode(mode) || mode === 'maps' || mode === 'multiplayer' || safeMapName(name) !== name
      || /^(?:unknown|custom|downloaded|online) map$/i.test(name)) return null;
  const matches = records.filter(row => Array.isArray(row?.telemetryAliases?.[mode]) && row.telemetryAliases[mode].includes(name));
  return matches.length === 1 ? matches[0] : null;
}

export function groupMaps(rows, mode) {
  const groups = new Map();
  for (const row of rows) {
    if (!knownMode(row?.mode) || row.mode !== mode) continue;
    const name = safeMapName(row.map), key = row.mode + '\u0000' + name;
    const item = groups.get(key) || {mode, name, sessions:0, seconds:0, difficulties:new Set()};
    item.sessions = item.sessions !== null && observed(row.sessions) ? item.sessions + row.sessions : null;
    item.seconds = item.seconds !== null && observed(row.seconds) ? item.seconds + row.seconds : null;
    if (['easy','medium','hard','insane','online'].includes(row.difficulty)) item.difficulties.add(row.difficulty);
    groups.set(key, item);
  }
  return [...groups.values()].sort((a, b) => (b.sessions || 0) - (a.sessions || 0) || a.name.localeCompare(b.name));
}

export function pageRows(rows, requestedPage, size) {
  const pages = Math.max(1, Math.ceil(rows.length / size));
  const page = Math.min(pages, Math.max(1, Number.isInteger(requestedPage) ? requestedPage : 1));
  return {page, pages, total:rows.length, rows:rows.slice((page - 1) * size, page * size)};
}

export function validateActivity(data, mode, range) {
  if (!data || !data.totals || !Array.isArray(data.modes) || !Array.isArray(data.maps)
      || data.from !== range.from || data.to !== range.to) throw new Error('The service returned a different receipt period.');
  if (mode) {
    if (data.modes.length !== 1 || data.modes[0]?.mode !== mode || data.maps.some(row => row.mode !== mode)) throw new Error('Mode-specific activity is unavailable.');
    for (const key of ['starts','sessions','seconds']) {
      if (observed(data.totals[key]) && observed(data.modes[0][key]) && data.totals[key] !== data.modes[0][key]) throw new Error('Mode-specific totals could not be verified.');
    }
  }
  return data;
}

function element(tag, className = '', text) {
  const item = document.createElement(tag);
  item.className = className;
  if (text !== undefined) item.textContent = text;
  return item;
}

function anchor(text, route, className = '') {
  const item = element('a', className, text);
  item.href = route;
  return item;
}

function action(text, handler, className = '') {
  const item = element('button', className, text);
  item.type = 'button';
  item.addEventListener('click', handler);
  return item;
}

function thumbnail(path, mode, description) {
  const src = safeArtPath(path, mode);
  if (!src) return mode === 'multiplayer' ? null : element('span', 'ca-thumb ca-no-preview', 'No preview');
  const frame = element('span', 'ca-thumb');
  const image = element('img');
  image.src = src;
  image.width = 56;
  image.height = 48;
  image.alt = description;
  image.title = description;
  image.loading = 'lazy';
  image.decoding = 'async';
  image.addEventListener('error', () => frame.replaceChildren(element('span', 'ca-no-preview', 'No preview')), {once:true});
  frame.append(image);
  return frame;
}

async function readJSON(path, signal) {
  const response = await fetch(path, {method:'GET', signal, credentials:'omit', headers:{Accept:'application/json'}});
  if (!response.ok) throw new Error('Public activity could not be loaded.');
  return response.json();
}

function mapRoute(record) {
  return typeof record?.id === 'string' && /^[a-z0-9][a-z0-9-]{0,179}$/.test(record.id) && !privateIdentity.test(record.id) ? '#/maps/' + record.id : null;
}

function totalsLabel(totals, mode, coverage) {
  const starts = reportedStarts(totals.starts, mode, coverage), sessions = displayCount(totals.sessions);
  return `${starts} ${totals.starts === 1 ? 'start' : 'starts'} · ${sessions} ${totals.sessions === 1 ? 'session report' : 'session reports'}`;
}

export async function renderActivity(ctx) {
  const {host, signal} = ctx;
  const mode = ctx.mode || null;
  const params = ctx.params instanceof URLSearchParams ? ctx.params : new URLSearchParams(ctx.params || '');
  const period = ['today','yesterday','week'].includes(params.get('period')) ? params.get('period') : 'today';
  const requested = /^\d{1,6}$/.test(params.get('page') || '') ? Number(params.get('page')) : 1;
  const size = Math.min(6, Math.max(1, Number.isInteger(ctx.pageSize) ? ctx.pageSize : mode ? 4 : 6));
  const range = periodRange(period);
  const title = mode && knownMode(mode) ? MODE_LABELS[mode] + ' activity' : 'Reported activity';
  ctx.setTitle?.(title);
  host.classList.add('ca-activity');
  active.get(host)?.abort();
  const controller = new AbortController();
  active.set(host, controller);
  const abort = () => controller.abort();
  signal?.addEventListener('abort', abort, {once:true});
  if (signal?.aborted) controller.abort();
  const current = () => !controller.signal.aborted && active.get(host) === controller;
  const navigate = route => ctx.navigate ? ctx.navigate(route) : (location.hash = route.slice(1));
  const toolbar = element('div', 'ca-toolbar');
  if (mode) toolbar.append(anchor('All activity', activityRoute(null, period), 'ca-back'));
  const periods = element('div', 'ca-periods');
  periods.setAttribute('role', 'group');
  periods.setAttribute('aria-label', 'UTC receipt period');
  for (const [key, label] of [['today','Today'],['yesterday','Yesterday'],['week','7 days']]) {
    const button = action(label, () => navigate(activityRoute(mode, key)), 'ca-period');
    button.setAttribute('aria-pressed', String(period === key));
    periods.append(button);
  }
  toolbar.append(periods);
  const message = element('p', 'ca-status', 'Loading public reports…');
  message.setAttribute('role', 'status');
  host.replaceChildren(toolbar, message);
  host.setAttribute('aria-busy', 'true');
  try {
    if (mode && !knownMode(mode)) throw new Error('Unknown activity mode.');
    const query = new URLSearchParams({days:String(range.days), date:range.date});
    if (mode) query.set('mode', mode);
    const [payload, mapData, artData, coverage] = await Promise.all([
      readJSON('/api/players?' + query, controller.signal),
      mode && !['maps','multiplayer'].includes(mode) ? readJSON('/data/map-links.json', controller.signal).catch(() => null) : null,
      !mode ? readJSON('/data/activity-art.json', controller.signal).catch(() => null) : null,
      readJSON('/data/released-client.json', controller.signal).catch(() => null)
    ]);
    if (!current()) return;
    const data = validateActivity(payload, mode, range);
    const records = Array.isArray(mapData) ? mapData : mapData?.records || mapData?.maps || [];
    if(params.has('map')) {
      const {renderMapActivity}=await import('./map_activity.js');
      if(!current())return;
      await renderMapActivity({...ctx,mode,params,data,records,range,period,signal:controller.signal,pageSize:size},
        {MODE_LABELS,observed,displayCount,safeMapName,foreground,periodRange,activityRoute,exactMap,safeArtPath,validateActivity,pageRows});
      return;
    }
    const art = artData?.byMode || {};
    const summary = element('div', 'ca-summary');
    summary.append(element('span', 'ca-receipt', (range.from === range.to ? range.to : range.from + ' – ' + range.to) + ' · UTC receipt days'),
      element('span', 'ca-totals', totalsLabel(data.totals, mode, coverage)),
      element('span', 'ca-duration', foreground(data.totals.seconds, data.totals.sessions) + ' foreground'));
    const list = element('div', 'ca-list');
    list.setAttribute('role', 'list');
    let rows;
    if (mode) rows = groupMaps(data.maps, mode);
    else rows = data.modes.filter(row => knownMode(row.mode) && (observed(row.starts) && row.starts > 0 || observed(row.sessions) && row.sessions > 0))
      .sort((a, b) => (b.starts || 0) - (a.starts || 0) || (b.sessions || 0) - (a.sessions || 0) || a.mode.localeCompare(b.mode));
    const page = pageRows(rows, requested, size);
    for (const row of page.rows) {
      const item = element('article', 'ca-row' + (row.mode === 'multiplayer' ? ' ca-text-only' : ''));
      item.setAttribute('role', 'listitem');
      const copy = element('div', 'ca-copy');
      if (mode) {
        const record = exactMap(Array.isArray(records) ? records : [], mode, row.name);
        const caption = record?.preview?.caption || 'Map preview; not a gameplay capture.';
        const thumb = thumbnail(record?.preview?.path, mode, row.name + ' · ' + caption);
        if (thumb) item.append(thumb);
        const mapQuery=new URLSearchParams();if(period!=='today')mapQuery.set('period',period);mapQuery.set('map',row.name);if(page.page>1)mapQuery.set('backPage',String(page.page));
        const route='#/activity/'+mode+'?'+mapQuery;
        copy.append(anchor(row.name, route, 'ca-title'));
        if (row.difficulties.size) copy.append(element('span', 'ca-detail', [...row.difficulties].map(value => value[0].toUpperCase() + value.slice(1)).join(' · ')));
        item.append(copy, anchor(`${displayCount(row.sessions)} ${row.sessions === 1 ? 'session report' : 'session reports'} · ${foreground(row.seconds, row.sessions)} foreground`,route,'ca-stats ca-report-link'));
      } else {
        const image = art[row.mode];
        const description = [MODE_LABELS[row.mode], image?.kind === 'illustration' ? 'Promotional illustration' : 'Gameplay reference', image?.caption, image?.version ? 'Version ' + image.version : ''].filter(Boolean).join(' · ');
        const thumb = thumbnail(image?.image, row.mode, description);
        if (thumb) item.append(thumb);
        copy.append(anchor(MODE_LABELS[row.mode], activityRoute(row.mode, period), 'ca-title'), element('span', 'ca-detail', totalsLabel(row, row.mode, coverage)));
        item.append(copy, element('span', 'ca-stats', foreground(row.seconds, row.sessions) + ' foreground'));
      }
      list.append(item);
    }
    if (!rows.length) list.append(element('p', 'ca-empty', 'No activity reports for this receipt period.'));
    const pagination = element('nav', 'ca-pagination');
    pagination.setAttribute('aria-label', mode ? 'Reported map groups' : 'Reported modes');
    const previous = action('Previous', () => navigate(activityRoute(mode, period, page.page - 1)), 'ca-previous');
    const next = action('Next', () => navigate(activityRoute(mode, period, page.page + 1)), 'ca-next');
    previous.disabled = page.page <= 1;
    next.disabled = page.page >= page.pages;
    pagination.append(previous, element('span', '', `Page ${page.page} of ${page.pages} · ${page.total} ${mode ? 'map groups' : 'modes'}`), next);
    const note = element('p', 'ca-note', 'Anonymous client reports, not online people. Foreground time needs a supplied end-report duration.');
    note.title = 'Queued reports can arrive later. Multiplayer reports can describe the same battle. Exact map identity is required for a preview.';
    if (typeof data.generatedAt === 'string' && Number.isFinite(new Date(data.generatedAt).getTime())) note.title += ' Data generated ' + new Date(data.generatedAt).toISOString() + '.';
    host.replaceChildren(toolbar, summary, list, pagination, note);
  } catch (error) {
    if (!current()) return;
    message.className = 'ca-status ca-error';
    message.textContent = error.message || 'Public activity is unavailable.';
    message.append(action('Retry', () => renderActivity(ctx), 'ca-retry'));
    host.replaceChildren(toolbar,message);
  } finally {
    signal?.removeEventListener('abort', abort);
    if (current()) host.setAttribute('aria-busy', 'false');
  }
}
