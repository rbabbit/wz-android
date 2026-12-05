/* Shared aircraft controls. Native ownership, availability and orders stay authoritative. */
(() => {
  'use strict';
  if (window.WarzoneVtolControls) return;
  const host = window.parent?.WarzoneHost ? window.parent : window, doc = host.document;
  let nativeSource = '', panel = null, open = true, armed = false, busy = false, message = '', context = '', serial = 0;
  const paths = ['/data/mp/tests/warzone-towers-commands.js', '/data/mp/tests/ffa-commands.js',
    '/data/mp/tests/challenge-commands.js', '/data/mp/tests/duel-commands.js',
    '/data/base/script/campaign/mobile/campaign-bridge.js'];
  const researchPaths = ['/data/mp/tests/blocknight-queue-rules.js', '/data/mp/tests/warzone-towers-bridge.js',
    '/data/mp/tests/ffa-research-bridge.js', '/data/mp/tests/challenge-research-bridge.js',
    '/data/mp/tests/duel-research-bridge.js'];
  const marker = '/* WZ_MOBILE_VTOL_141 */';
  const researchMarker = '/* WZ_RESEARCH_REQUEST_EXPIRY */';
  const geometryName = 'structure-model-clearance-154.json';
  const skirmishGeometryPath = '/data/mp/multiplay/script/rules/' + geometryName;
  const campaignGeometryPath = '/data/base/script/campaign/' + geometryName;
  const preparedFilesystems = new WeakSet();
  const ready = Promise.all(['/warzone/ui/vtol-native.js','/warzone/ui/unit-controls-native.js','/warzone/ui/build-native.js'].map(path=>fetch(path).then(r => {
    if (!r.ok) throw Error('Aircraft controls could not load');
    return r.text();
  }))).then(sources => { nativeSource = sources.join('\n'); });
  function decorateResearch(source) {
    if (source.includes(researchMarker) || !source.includes('function blockNightV32PollQueueCommand()')) return source;
    const anchor = 'if (!Array.isArray(command.labs) || command.labs.length < 1 || command.labs.length > 16)';
    if (source.split(anchor).length !== 2) throw Error('Research queue adapter is unavailable');
    return source.replace(anchor, researchMarker + '\n'
      + '    if (command.expiresAt !== undefined && (!Number.isSafeInteger(command.expiresAt) || Date.now() >= command.expiresAt)) {\n'
      + '        blockNightV28EmitQueueState(command.nonce, false, "expired", []);\n'
      + '        return;\n'
      + '    }\n    ' + anchor);
  }
  function decorateNative(source) {
    source = decorateResearch(source);
    if (source.includes(marker)) return source;
    const anchor = 'if (command.action === "state") wtcmd_answer(command, true, "", wtcmd_snapshot());';
    if (!source.includes(anchor) || !nativeSource) throw Error('Aircraft command adapter is unavailable');
    const head='const job = wtcmd_jobs.filter(function (j) { return j.id === ids[0]; })[0];';
    if(source.split(head).length!==2)throw Error('Construction queue adapter is unavailable');
    const productionTick = 'factories.forEach(function (factory, index) {';
    if (source.split(productionTick).length !== 2) throw Error('Manufacturing queue adapter is unavailable');
    return source.replace(head,'const job = wtcmd_nextBuild156(ids,droid);')
      .replace(productionTick, 'wtuc_pruneLostFactories(factories);\n    ' + productionTick)
      .replaceAll('(wtcmd_workers[String(d.id)]||[])[0]===job.id','wtcmd_nextBuild156(wtcmd_workers[String(d.id)]||[])?.id===job.id')
      .replaceAll('ids[0] === job.id','wtcmd_nextBuild156(ids)?.id === job.id')
      .replace(anchor,anchor+'\n            else if (command.action === \"command-receipts\") wtcmd_commandReceipts(command);'
        +'\n            else if (command.action === \"cancel-recipe-production\" || command.action === \"cancel-all-production\") wtuc_cancelProduction(command);') + '\n' + marker + '\n' + nativeSource;
  }
  function installOfflineFilesystem(module) {
    const fs = module.FS;
    if (preparedFilesystems.has(fs) || !window.BlockNightAndroid || !module.WZVAL_configDirPath) return;
    preparedFilesystems.add(fs);
    if (window.__warzoneCampaignMode === true) {
      const open = fs.open;
      fs.open = function(path, ...args) {
        return open.call(this, path === skirmishGeometryPath ? campaignGeometryPath : path, ...args);
      };
    }

    // Native dump() opens a player script log, writes one complete packet and
    // closes it. Deliver command replies in memory through the usual JS event.
    const logDir = module.WZVAL_configDirPath.replace(/\/+$/, '') + '/logs/';
    const prefix = 'WTCMD:';
    const packets = new WeakMap();
    const write = fs.write, close = fs.close;
    fs.write = function(stream, buffer, offset, length, ...args) {
      let packet = packets.get(stream);
      if (!packet && length >= prefix.length && stream.path?.startsWith(logDir)
          && /\.\d+\.log$/.test(stream.path)
          && Array.from(prefix).every((char, index) => buffer[offset + index] === char.charCodeAt(0))) {
        packet = {decoder:new TextDecoder(),text:''};
        packets.set(stream,packet);
      }
      if (!packet) return write.call(this,stream,buffer,offset,length,...args);
      // TextDecoder requires an unshared buffer, while Emscripten writes from shared memory.
      const bytes = new Uint8Array(buffer.subarray(offset,offset+length));
      packet.text += packet.decoder.decode(bytes,{stream:true});
      return length;
    };
    fs.close = function(stream) {
      const packet = packets.get(stream);
      const result = close.call(this,stream);
      if (packet) {
        packets.delete(stream);
        const text = (packet.text + packet.decoder.decode()).trimEnd();
        queueMicrotask(() => window.dispatchEvent(new CustomEvent('blocknight-engine-output', {detail:{text}})));
      }
      return result;
    };
  }
  function installNative(module) {
    if (!module?.FS) return;
    installOfflineFilesystem(module);
    for (const path of paths) {
      if (!module.FS.analyzePath(path).exists) continue;
      const source = module.FS.readFile(path, {encoding:'utf8'});
      if (!source.includes(marker) && source.includes('function wtcmd_snapshot()'))
        module.FS.writeFile(path, decorateNative(source));
    }
    for (const path of researchPaths) {
      if (!module.FS.analyzePath(path).exists) continue;
      const source = module.FS.readFile(path, {encoding:'utf8'});
      const decorated = decorateResearch(source);
      if (decorated !== source) module.FS.writeFile(path, decorated);
    }
  }
  function prepare(module) {
    const monitor = module.monitorRunDependencies;
    module.monitorRunDependencies = function(...args) {
      if (args[0] === 0) installNative(module);
      return monitor?.apply(module, args);
    };
    const initialized = module.onRuntimeInitialized;
    module.onRuntimeInitialized = function(...args) {
      installNative(module);
      return initialized?.apply(module, args);
    };
    module.preRun ||= [];
    module.preRun.push(installNative);
  }
  const pages = () => window.__warzoneCommands;
  const touch = () => window.__kalaWarzoneTouch;
  const state = () => pages()?.report?.().snapshot?.vtol;
  function allowed() {
    const t = touch()?.report?.(), mp = window.PcMultiplayerState;
    return t?.hudVisible === true && !doc.hidden && !document.hidden && mp?.nativeMenuOpen !== true
      && !window.__towersHtml?.isEnded?.() && mp?.spectator !== true && mp?.canIssueOrders !== false
      && !pages()?.isOpen?.() && !pages()?.nativeMenuOpen?.() && !pages()?.isPlacement?.()
      && !pages()?.report?.().buildOpen && !window.__blockNightResearch?.report?.().open
      && !window.__warzoneIntelligence?.isOpen?.()
      && !doc.querySelector('#warzone-towers-help:not([hidden]),#warzone-towers-help-overlay:not([hidden]),#wt-map-music-menu:not([hidden])');
  }
  const text = value => (host.WarzoneI18n || window.WarzoneI18n)?.text?.(value) || value;
  const icons = {
    select:'<path d="M7 5v4l-5 2v2l5-1v4l-2 1v1l4-1 4 1v-1l-2-1v-4l5 1v-2l-5-2V5z"/><path d="M17 13v4l-4 2v2l4-1v3h3v-3l3 1v-2l-3-2v-4z"/>',
    patrol:'<path d="M4 20c-5-9 12-3 9-10M17 3a4 4 0 0 0-4 4c0 3 4 7 4 7s4-4 4-7a4 4 0 0 0-4-4z"/><circle cx="17" cy="7" r="1"/>',
    rearm:'<ellipse cx="12" cy="20" rx="10" ry="3"/><path d="M10 2v5l-7 3v2l7-1v4l-3 2v1l5-1 5 1v-1l-3-2v-4l7 1v-2l-7-3V2z"/>'
  };
  const icon = name => '<svg viewBox="0 0 24 25" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true">' + icons[name] + '</svg>';
  function mount() {
    const style = doc.createElement('style');
    style.textContent = `#wt-vtol-controls{position:fixed;right:14px;bottom:210px;width:min(228px,30vw);z-index:100020;background:#111416f5;color:#fff;border:1px solid #707273;border-radius:6px;padding:8px;box-sizing:border-box;font-family:Oswald,'Arial Narrow',sans-serif;pointer-events:auto;touch-action:manipulation}#wt-vtol-controls[hidden]{display:none!important}#wt-vtol-controls button{font:inherit;color:inherit;touch-action:manipulation;cursor:pointer}#wt-vtol-toggle{display:flex;justify-content:space-between;align-items:center;width:100%;background:none;border:0;padding:0 3px 7px;font-size:21px;text-align:left}#wt-vtol-body{display:grid;gap:7px}#wt-vtol-body[hidden]{display:none}#wt-vtol-body>button{display:flex;align-items:center;gap:10px;background:#15191c;border:1px solid #707273;border-radius:5px;min-height:44px;padding:6px 10px;text-align:left;font-size:17px;line-height:1.15;overflow-wrap:anywhere}#wt-vtol-body>button:disabled{opacity:.48;cursor:default}#wt-vtol-body>button[aria-pressed=true]{border-color:#ffb000;color:#ffb000;background:#221e12}#wt-vtol-body svg{width:29px;height:29px;flex:none}#wt-vtol-body kbd{font:inherit;border:1px solid currentColor;border-radius:3px;padding:3px 5px;color:#ffb000}#wt-vtol-message{margin:2px 2px 0;font:13px/1.3 sans-serif;color:#c9cbcc;overflow-wrap:anywhere}#wt-vtol-message:empty{display:none}@media(max-height:430px){#wt-vtol-controls{padding:6px;width:min(200px,30vw)}#wt-vtol-toggle{font-size:18px;padding-bottom:4px}#wt-vtol-body{gap:4px}#wt-vtol-body>button{min-height:38px;font-size:15px;padding:4px 7px}#wt-vtol-body svg{width:25px;height:25px}}`;
    doc.head.appendChild(style);
    panel = doc.createElement('section'); panel.id = 'wt-vtol-controls'; panel.hidden = true;
    panel.setAttribute('aria-label', 'VTOL controls');
    panel.innerHTML = '<button id="wt-vtol-toggle" aria-expanded="true" aria-controls="wt-vtol-body"><span>VTOL</span><span aria-hidden="true">⌄</span></button><div id="wt-vtol-body">'
      + '<button id="wt-vtol-select">' + icon('select') + '<span>Select all VTOLs</span></button>'
      + '<button id="wt-vtol-patrol" aria-pressed="false">' + icon('patrol') + '<kbd>ALT</kbd><span>Patrol</span></button>'
      + '<button id="wt-vtol-rearm">' + icon('rearm') + '<span>Rearm</span></button><p id="wt-vtol-message" role="status" aria-live="polite"></p></div>';
    doc.body.appendChild(panel);
    panel.querySelector('#wt-vtol-toggle').onclick = () => { open = !open; if (!open) cancel(); paint(); };
    panel.querySelector('#wt-vtol-select').onclick = select;
    panel.querySelector('#wt-vtol-patrol').onclick = () => { armed = !armed; message = armed ? 'Tap a patrol destination' : ''; paint(); };
    panel.querySelector('#wt-vtol-rearm').onclick = () => { armed = false; void order('vtol-rearm'); };
    for (const event of ['pointerdown','pointerup','touchstart','touchend','mousedown','mouseup','click'])
      panel.addEventListener(event, e => e.stopPropagation());
  }
  function cancel() { armed = false; message = ''; }
  async function select() {
    if (busy || !allowed()) return;
    const before = state(), token = ++serial; busy = true; cancel();
    try {
      if (!touch()?.selectAllVtols?.()) throw Error('Aircraft selection is unavailable');
      const until = performance.now() + 2500;
      while (token === serial && allowed() && state()?.context === before.context && performance.now() < until) {
        await new Promise(resolve => setTimeout(resolve, 90));
        const reply = await pages().send('state');
        const s = reply?.result?.vtol;
        if (s?.aircraft.length && s.aircraft.every(d => d.selected)) { message = ''; return; }
      }
      message = 'Aircraft selection could not be confirmed';
    } catch (_) { message = 'Aircraft selection is unavailable'; }
    finally { busy = false; paint(); }
  }
  async function order(action, point) {
    const s = state(); if (busy || !allowed() || !s) return false;
    const ids = s.aircraft.filter(d => d.selected).map(d => d.id);
    if (!ids.length) { message = 'Select VTOLs first'; paint(); return false; }
    const selected = pages().report().snapshot.selectedUnits || [];
    if (selected.some(d => !ids.includes(d.id))) { message = 'Select VTOLs only'; paint(); return false; }
    if (action === 'vtol-rearm' && !s.pads.length) { message = 'Build a VTOL rearming pad first'; paint(); return false; }
    busy = true; const token = ++serial;
    try {
      touch()?.holdCombatSelection?.('vtols');
      const ok = action === 'vtol-rearm' ? await touch()?.rearmVtols?.()
        : await touch()?.nativeAltClick?.(point.clientX, point.clientY);
      if (token !== serial || state()?.context !== s.context) return false;
      message = ok ? (action === 'vtol-rearm' ? 'Returning to rearm' : '') : 'Aircraft order could not be confirmed';
      void pages().send('state'); return !!ok;
    } catch (_) { message = 'Aircraft order could not be confirmed'; return false; }
    finally { busy = false; paint(); }
  }
  function place(x, y) {
    if (!armed || !allowed()) return false;
    const p = window.WarzoneTerrain?.pick(x, y);
    if (!p) { message = 'Choose a destination on the map'; paint(); return true; }
    armed = false; void order('vtol-patrol', {clientX:x, clientY:y}); paint(); return true;
  }
  function layout() {
    const frame = host === window ? null : doc.getElementById('warzone-game-frame');
    const origin = frame?.getBoundingClientRect() || {left:0,top:0};
    const radar = touch()?.nativeSelectionBounds?.()?.radar;
    const visibleRadar = doc.querySelector('#cw-radar-frame:not([hidden])')?.getBoundingClientRect();
    let top = radar?.top === undefined ? null : origin.top + radar.top;
    let right = radar?.right === undefined ? null : origin.left + radar.right;
    if (visibleRadar?.width > 0 && visibleRadar.height > 0) { top = visibleRadar.top; right = visibleRadar.right; }
    const height = host.innerHeight, width = host.innerWidth;
    panel.style.right = Math.max(10, right === null ? 14 : width - right) + 'px';
    panel.style.bottom = Math.max(14, top === null ? height * .30 : height - top + 9) + 'px';
    panel.style.maxHeight = Math.max(50, (top ?? height * .70) - Math.max(origin.top, 8) - 14) + 'px';
    panel.style.overflowY = 'auto';
  }
  function paint() {
    if (!doc.body) return;
    const s = state(), usable = allowed();
    if (context !== (s?.context || '')) { context = s?.context || ''; ++serial; busy = false; cancel(); }
    if (!usable) cancel();
    else if (!s?.aircraft.some(d => d.selected)) armed = false;
    const show = usable && s && (s.aircraft.length > 0 || s.factoryLimit > 0 && s.factories.length > 0 && s.propulsionAvailable);
    if (!panel && !show) return;
    if (!panel) mount();
    panel.hidden = !show; if (!show) return;
    panel.querySelector('#wt-vtol-toggle').setAttribute('aria-expanded', String(open));
    panel.querySelector('#wt-vtol-body').hidden = !open;
    panel.querySelector('#wt-vtol-select').disabled = busy || !s.aircraft.length;
    const selectedIds = new Set(s.aircraft.filter(d => d.selected).map(d => d.id));
    const mixed = (pages().report().snapshot.selectedUnits || []).some(d => !selectedIds.has(d.id));
    panel.querySelector('#wt-vtol-patrol').disabled = busy || !selectedIds.size || mixed;
    panel.querySelector('#wt-vtol-patrol').setAttribute('aria-pressed', String(armed));
    panel.querySelector('#wt-vtol-rearm').disabled = busy || !selectedIds.size || mixed;
    panel.querySelector('#wt-vtol-rearm').title = s.pads.length ? text('Rearm') : text('Build a VTOL rearming pad first');
    const status = panel.querySelector('#wt-vtol-message'), value = text(message || (mixed && selectedIds.size ? 'Select VTOLs only' : ''));
    if (status.textContent !== value) status.textContent = value;
    layout();
  }
  const timer = setInterval(paint, 180);
  window.addEventListener('blur', () => { armed = false; paint(); });
  window.addEventListener('pagehide', () => { clearInterval(timer); ++serial; panel?.remove(); }, {once:true});
  doc.addEventListener('keydown', e => { if (e.key === 'Escape') { cancel(); paint(); } }, true);
  function handleBack() {
    if (!panel || panel.hidden || !allowed() || !armed && !open) return false;
    if (armed) cancel(); else open = false;
    paint(); return true;
  }
  window.WarzoneVtolControls = {ready,prepare,decorateNative,place,cancel,paint,handleBack,
    report:() => ({visible:!!panel && !panel.hidden, open, armed, busy, message, state:state()})};
})();
