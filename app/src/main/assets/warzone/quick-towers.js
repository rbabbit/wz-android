/* Overlay and input for native Quick Game levels. */
(() => {
  'use strict';
  if (window.QuickTowers) return;

  const commandPath = '/data/mp/multiplay/script/rules/quick-towers-command.json';
  const radarZoom = 36;
  const session = window.__towersHtml.session;
  const scenario = window.__quickTowersScenario;
  const base = `/data/mp/multiplay/maps/${scenario.folder}/`;
  let startup = 'Waiting for ' + scenario.name + '’s game files', startupFailed = false, startupStage = 0;
  const originalConfig = constructWZModuleConfig;
  constructWZModuleConfig = function (...args) {
    const config = originalConfig.apply(this, args);
    const originalMonitor = config.monitorRunDependencies;
    let installed = false;
    function install() {
      const fs = config.FS;
      if (installed || !fs?.analyzePath(base + 'droid.json').exists) return;
      if (config.calledRun) throw new Error(scenario.name + ' files arrived after the engine started.');
      const read = path => JSON.parse(fs.readFile(path, {encoding:'utf8'}));
      const write = (path, value) => fs.writeFile(path, JSON.stringify(value));
      const structures = read(base + 'struct.json');
      const enemyBase = structures.structures.find(s => s.name === 'A0CommandCentre' && s.startpos === 1);
      const ownBase = structures.structures.find(s => s.name === 'A0CommandCentre' && s.startpos === 0);
      const uplink = structures.structures.find(s => s.name === 'A0Sat-linkCentre' && s.startpos === 0);
      if (!enemyBase || !ownBase || !uplink) throw new Error(scenario.name + ' is missing a Quick Game starting position.');
      structures.structures = [ownBase, uplink];
      write(base + 'struct.json', structures);
      const droids = read(base + 'droid.json');
      droids.droids = [];
      write(base + 'droid.json', droids);
      const features = read(base + 'feature.json');
      features.features = features.features.filter(feature => !['OilResource', 'OilDrum'].includes(feature.name));
      write(base + 'feature.json', features);

      // The existing Intelligence renderer takes research topics. Each Quick Game
      // entry references the real model and report without applying research results.
      const researchPath = '/data/mp/stats/research.json';
      const research = read(researchPath), stats = read('/data/mp/stats/structure.json');
      for (const [structure, message] of Object.entries(window.__quickTowersReports)) {
        const id = 'R-QuickIntel-' + structure;
        // The research category controls spoken report audio. Without a
        // category icon, native selection still plays its usual chime.
        research[id] = {id, name:stats[structure].name, statID:structure, researchPoints:1};
        if (message) research[id].msgName = message;
      }
      write(researchPath, research);

      // Retain the map's existing lobby and registered AI. The scenario
      // supplies all enemy orders in this engine instance.
      fs.writeFile('/data/mp/multiplay/skirmish/Scavengers.js', 'function eventStartLevel() {}');
      const init = '/data/mp/multiplay/script/rules/init.js';
      const bundledRules = fs.readFile(init, {encoding:'utf8'});
      fs.writeFile('/data/mp/tests/quick-towers-rules.js', window.__quickTowersRules);
      fs.writeFile(init, bundledRules + '\ninclude("tests/quick-towers-rules.js");\n');
      write('/data/mp/multiplay/script/rules/quick-towers-session.json', {
        session, level:scenario.level, rounds:scenario.rounds,
        name:scenario.name, entryX:Math.floor(enemyBase.position[0] / 128)
      });
      write(commandPath, {nonce:''});
      installed = true;
      startup = scenario.name + ' is installed. Waiting for the native lobby';
    }
    // preRun callbacks can fire while the archive is still downloading. The
    // final dependency notification arrives after the archive writes its files.
    config.preRun.push(install);
    config.monitorRunDependencies = function (left) {
      if (!installed && left === 0) {
        try { install(); }
        catch (error) {
          window.BlockNightAndroid?.engineFailed?.('Quick Game could not prepare ' + scenario.name + '. ' + error.message);
          throw error;
        }
      }
      originalMonitor?.call(config, left);
    };
    return config;
  };

  const owner = window.parent?.WarzoneHost ? window.parent.document : document;
  const tierButtons = [], structureButtons = [];
  const catalogue = new Map();
  const defenceIcons = {
    GuardTower2:'Twin Machinegun.gif',
    GuardTower4:'Flamer.gif',
    'Emplacement-MRLHvy-pit':'Mini-Rocket Battery.gif',
    'Emplacement-Rail2':'Rail Gun Emplacement.gif',
    'Emplacement-HeavyPlasmaLauncher':'Plasmite Flamer.gif',
    'Emplacement-ParticleGun':'Pulse Laser.gif'
  };
  let snapshot = null, hud, summary, preview, hint, start, mapButton, picker, structureList, radarPing;
  let healthPercent, healthBar, saving=false, restoreOffered=false, restoring=false, restorePayload=null;
  try { restorePayload=JSON.parse(window.BlockNightAndroid?.quickSavePayload?.(session)||'{}');restoring=Boolean(restorePayload.metadata); }
  catch (_) { startupFailed=true;startup='The saved game could not be read.'; }
  const checkpointKey='warzone-quick-checkpoint-v108';
  let gameSpeed = 1, speedBusy = false;
  let selectedTier = 0, selectedStructure, catalogueFailed = false, buildMenuOpen = true;
  let placementArmed = false, pickerRevision = 0, pendingPlacement = null;
  let serial = 0, pending = '', sentAt = 0;
  const logs = new Map();

  fetch('/warzone/command-catalog.json').then(response => {
    if (!response.ok) throw new Error('Defence catalogue unavailable');
    return response.json();
  }).then(({buildings}) => {
    buildings.forEach(item => catalogue.set(item.id, item));
    if (structureList) { renderStructures(); updateHud(); }
  }).catch(() => {
    catalogueFailed = true;
    if (structureList) { renderStructures(); updateHud(); }
  });

  function pollNativeLog() {
    const module = window.LaunchedModule || window.Module;
    const fs = module?.FS;
    if (!fs?.open) return;
    const directory = (module.WZVAL_configDirPath || '/warzone2100') + '/logs';
    try {
      for (const name of fs.readdir(directory)) {
        if (!name.endsWith('.log')) continue;
        const path = directory + '/' + name, size = fs.stat(path).size;
        let log = logs.get(path);
        if (!log || log.offset > size) {
          log = {offset:Math.max(0, size - 32768), partial:'', decoder:new TextDecoder()};
          logs.set(path, log);
        }
        if (size === log.offset) continue;
        const buffer = new Uint8Array(Math.min(size - log.offset, 65536));
        const file = fs.open(path, 'r');
        let count;
        try { count = fs.read(file, buffer, 0, buffer.length, log.offset); }
        finally { fs.close(file); }
        log.offset += count;
        const lines = (log.partial + log.decoder.decode(buffer.subarray(0,count), {stream:true})).split(/\r?\n/);
        log.partial = lines.pop();
        for (const line of lines) observeNativeLog(line);
      }
    } catch (_) { /* The engine creates its log directory on startup. */ }
  }

  function observeNativeLog(line) {
    const marker = line.indexOf('BNQUICK-START:');
    if (marker >= 0) {
      try {
        const event = JSON.parse(line.slice(marker + 'BNQUICK-START:'.length));
        if (event.session !== session || event.stage < startupStage) return;
        startupStage = event.stage;
        startup = event.message;
        startupFailed = Boolean(event.failed);
      } catch (_) { /* An incomplete log line is read again from the file. */ }
    } else if (line.startsWith('BNQUICK:')) {
      window.__towersHtml.nativeOutput(line);
    } else if (line.startsWith('BNWAVE:') && startup.includes('Waiting for the native lobby')) {
      startup = 'The native battlefield opened, but the Quick Game rules did not start';
    }
  }

  function button(doc, name, action) {
    const node = doc.createElement('button');
    node.type = 'button';
    node.textContent = name;
    node.addEventListener('click', action);
    return node;
  }

  function defenceImageUrl(item) {
    const fallback = defenceIcons[item.id];
    const path = item.image || (fallback && 'research-icons/' + encodeURIComponent(fallback));
    return path ? '/warzone/' + path : '';
  }

  function intelligenceDetails(topicId) {
    const id = topicId.slice('R-QuickIntel-'.length);
    const item = catalogue.get(id);
    const tier = snapshot?.tiers.find(tier => tier.structures.includes(id));
    return item && tier ? {image: defenceImageUrl(item), wave: tier.wave} : null;
  }

  async function showIntelligence(item) {
    const panel = window.__warzoneIntelligence;
    if (!await panel?.open('R-QuickIntel-' + item.id) && !panel?.isOpen()) {
      const error = panel?.report().lastError;
      if (error) console.warn('Quick Game Intelligence:', error);
      updateHud(error || 'Intelligence could not be opened. Tap ⓘ to try again.');
    }
  }

  function mount() {
    if (hud) return;
    const style = owner.createElement('style');
    style.textContent = `
      @font-face{font-family:Towers;src:url('/warzone/ui/Oswald.ttf') format('truetype');font-display:swap}
      body[data-playing="true"]{--wt-command-top:44px}
      body[data-playing="true"] #warzone-host{grid-template-rows:var(--wt-command-top) minmax(0,1fr)}
      #warzone-command-strip{background:#101410;color:#edf3ec}
      #quick-towers-header{box-sizing:border-box;display:flex;align-items:center;gap:8px;height:100%;padding:4px 8px;font:600 12px system-ui,sans-serif}
      #quick-towers-header span{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
      #quick-towers-summary{flex:1 1 auto}
      #quick-towers-health{display:grid;gap:3px;flex:none;width:clamp(110px,15vw,134px);color:#fff;font:700 10px/1 system-ui,sans-serif}
      #quick-towers-health div{display:flex;justify-content:space-between;gap:4px}
      #quick-towers-health progress{width:100%;height:7px;appearance:none;background:#000;border:1px solid #aaa;border-radius:3px;overflow:hidden}
      #quick-towers-health progress::-webkit-progress-bar{background:#000}
      #quick-towers-health progress::-webkit-progress-value{background:#fff}
      #quick-towers-wave-preview{flex:0 1 auto;max-width:51%;color:#c3ddcc;text-align:right}
      #quick-towers-header button,#quick-towers-picker button{background:#161d18;color:#f0f5ee;border:1px solid #788679;border-radius:6px;touch-action:manipulation}
      #quick-towers-header button{padding:0 9px;min-height:34px;white-space:nowrap;font:600 12px system-ui,sans-serif}
      #quick-towers-header button:disabled{opacity:.6}
      #quick-towers-wheel{position:fixed;right:8px;top:calc(50% + 22px);transform:translateY(-50%);width:104px;height:216px;z-index:20;pointer-events:none;color:#fff;font:600 11px system-ui,sans-serif}
      #quick-towers-wheel::before{content:'';position:absolute;right:-62px;top:16px;width:180px;height:180px;border:2px solid #a1b0a26b;border-radius:50%;clip-path:inset(0 62px 0 0)}
      #quick-towers-wheel button{position:absolute;width:45px;height:45px;border-radius:50%;pointer-events:auto;font:700 13px system-ui,sans-serif;line-height:1;background:#141c17e8}
      #quick-towers-wheel button.available{background:#2a4e3d;color:#e1f7e9;border-color:#82b49b}
      #quick-towers-wheel button[aria-pressed="true"]{background:#a9dcc2;color:#14251b;border-color:#e3f8e8}
      #quick-towers-wheel button.new-tier{border-color:#ffdb86;box-shadow:0 0 0 2px #ffdb86a6}
      #quick-towers-wheel button.locked{color:#aab3aa;border-style:dashed}
      #quick-towers-wheel button.locked[aria-pressed="true"]{background:#354839}
      #quick-towers-wheel button small{display:block;font-size:8px;margin-top:2px}
      #quick-towers-wheel button:nth-child(1){right:4px;top:3px}
      #quick-towers-wheel button:nth-child(2){right:40px;top:56px}
      #quick-towers-wheel button:nth-child(3){right:40px;top:113px}
      #quick-towers-wheel button:nth-child(4){right:4px;top:167px}
      #quick-towers-structures{position:fixed;z-index:20;top:calc(50% + 22px);right:112px;transform:translateY(-50%);width:min(264px,calc(100vw - 126px));max-height:min(68vh,380px);display:flex;flex-direction:column;gap:4px;overflow-y:auto;overscroll-behavior:contain;touch-action:pan-y}
      #quick-towers-structures[hidden]{display:none}
      #quick-towers-structures .defence-row{display:grid;grid-template-columns:minmax(0,1fr) 44px;gap:4px;flex:none}
      #quick-towers-picker #quick-towers-structures button{min-height:54px;pointer-events:auto;touch-action:pan-y}
      #quick-towers-picker .defence-build{display:flex;align-items:center;gap:8px;min-width:0;text-align:left;padding:4px 6px;background:#141c17ed;font:600 11px/1.2 system-ui,sans-serif}
      #quick-towers-structures img{flex:none;width:60px;height:46px;object-fit:contain}
      #quick-towers-picker #quick-towers-structures .defence-build[aria-pressed="true"],#quick-towers-header button[aria-pressed="true"]{background:#a9dcc2;color:#14251b;border-color:#e3f8e8}
      #quick-towers-structures .defence-build:disabled{opacity:.65}
      #quick-towers-structures span{min-width:0;overflow-wrap:anywhere}
      #quick-towers-structures small{display:block;margin-top:3px;white-space:nowrap;font:700 10px/1.2 system-ui,sans-serif;font-variant-numeric:tabular-nums}
      #quick-towers-structures small[hidden]{display:none}
      #quick-towers-picker .defence-info{padding:0;background:#171717;color:#f5f5f5;border-color:#818181;font:700 21px/1 system-ui,sans-serif}
      #quick-towers-structures p{color:#edf3ec;background:#141c17ed;border-radius:6px;margin:0;padding:7px;font:600 11px system-ui,sans-serif}
      #quick-towers-structures .defence-count{position:sticky;top:0;z-index:1;border:1px solid #788679;background:#161d18}
      #quick-towers-hint{position:fixed;z-index:20;left:10px;bottom:8px;max-width:calc(100% - 115px);box-sizing:border-box;padding:6px 9px;background:#101610ec;color:#edf3ec;border:1px solid #748074;border-radius:5px;pointer-events:none;font:600 11px/1.35 system-ui,sans-serif}
      body[data-battle-ended="true"] #quick-towers-picker,body[data-battle-ended="true"] #quick-towers-hint{display:none}
      body.quick-intelligence-open #quick-towers-picker,body.quick-intelligence-open #quick-towers-hint{display:none}
      body.quick-intelligence-open #wt-intelligence-scrim{bottom:0}
      @media(max-width:830px){
        body[data-playing="true"]{--wt-command-top:62px}
        #quick-towers-header{display:grid;grid-template-columns:auto minmax(0,1fr) auto auto auto;grid-template-rows:34px minmax(0,1fr);gap:3px 7px}
        #quick-towers-wave-preview{grid-row:2;grid-column:2/-1;max-width:none;text-align:left}
      }
      @media(max-height:310px){#quick-towers-wheel{scale:.83;transform-origin:right center}}
    `;
    owner.head.appendChild(style);
    // The native script's hideInterface leaves the power meter visible in this
    // engine build. Its bottom strip is outside the Quick Towers playfield.
    const canvasStyle = document.createElement('style');
    canvasStyle.textContent = `
      body::after{content:"";position:fixed;z-index:100;inset:auto 0 0;height:15px;background:#05090b;pointer-events:none}
      #quick-towers-radar-ping{position:fixed;z-index:2147483640;width:14px;height:14px;box-sizing:border-box;border:2px solid #ffd572;border-radius:50%;transform:translate(-50%,-50%);pointer-events:none;box-shadow:0 0 0 1px #382407;animation:quick-radar-ping 1.25s ease-out infinite}
      @keyframes quick-radar-ping{0%{scale:.8}75%,100%{scale:1.4}}
      @media(prefers-reduced-motion:reduce){#quick-towers-radar-ping{animation:none}}
    `;
    document.head.appendChild(canvasStyle);
    radarPing = document.createElement('span');
    radarPing.id = 'quick-towers-radar-ping';
    radarPing.hidden = true;
    radarPing.setAttribute('aria-hidden', 'true');
    document.body.appendChild(radarPing);
    window.addEventListener('resize', updateRadarPing);
    hud = owner.createElement('div');
    hud.id = 'quick-towers-header';
    summary = owner.createElement('span');
    summary.id = 'quick-towers-summary';
    const health = owner.createElement('div');
    health.id = 'quick-towers-health';
    const healthLabel = owner.createElement('div');
    const healthName = owner.createElement('span');
    healthName.textContent = 'Command Centre';
    healthPercent = owner.createElement('span');
    healthLabel.setAttribute('aria-hidden', 'true');
    healthLabel.append(healthName, healthPercent);
    healthBar = owner.createElement('progress');
    healthBar.max = 100;
    healthBar.setAttribute('aria-label', 'Command Centre health');
    health.append(healthLabel, healthBar);
    preview = owner.createElement('span');
    preview.id = 'quick-towers-wave-preview';
    start = button(owner, 'Next Wave', () => send('wave', {wave:snapshot.wave}));
    mapButton = button(owner, 'Map view', () => send('map'));
    hud.append(button(owner, 'Back', () => window.__towersHtml?.back()), summary, health, preview, mapButton, start);
    (owner.getElementById('warzone-command-strip') || owner.body).appendChild(hud);

    picker = owner.createElement('aside');
    picker.id = 'quick-towers-picker';
    picker.setAttribute('aria-label', 'Defences');
    const wheel = owner.createElement('div');
    wheel.id = 'quick-towers-wheel';
    wheel.setAttribute('aria-label', 'Defence tiers');
    snapshot.tiers.forEach((tier, index) => {
      const control = button(owner, 'T' + (index + 1), () => {
        placementArmed = false; ++pickerRevision;
        if (index === selectedTier) {
          buildMenuOpen = !buildMenuOpen;
        } else {
          selectedTier = index;
          buildMenuOpen = true;
          renderStructures();
        }
        updateHud(tier.wave > snapshot.wave ? 'Tier ' + (index + 1) + ' unlocks at wave ' + tier.wave + '.' : undefined);
      });
      control.setAttribute('aria-controls', 'quick-towers-structures');
      const unlock = owner.createElement('small');
      control.appendChild(unlock);
      wheel.appendChild(control);
      tierButtons.push({control, unlock});
    });
    structureList = owner.createElement('div');
    structureList.id = 'quick-towers-structures';
    picker.append(wheel, structureList);
    window.WarzoneUnitPreviews?.mountBuildGrid(structureList);
    owner.body.appendChild(picker);
    hint = owner.createElement('div');
    hint.id = 'quick-towers-hint';
    owner.body.appendChild(hint);

    window.WarzoneTerrain?.active(true);
    renderStructures();
  }

  function renderStructures() {
    const tier = snapshot.tiers[selectedTier];
    selectedStructure = tier.structures[0];
    structureButtons.length = 0;
    structureList.replaceChildren();
    structureList.scrollTop = 0;
    if (!catalogue.size) {
      const status = owner.createElement('p');
      status.textContent = catalogueFailed ? 'Defence list unavailable.' : 'Loading defences…';
      structureList.appendChild(status);
      return;
    }
    const heading = owner.createElement('p');
    heading.className = 'defence-count';
    heading.textContent = 'T' + (selectedTier + 1) + ' defences · ' + tier.structures.length;
    structureList.appendChild(heading);
    for (const id of tier.structures) {
      const item = catalogue.get(id);
      if (!item) continue;
      const row = owner.createElement('div');
      row.className = 'defence-row';
      const control = button(owner, '', () => {
        if(!snapshot.buildsLeft[id]){updateHud(item.name+' · No builds left.');return;}
        selectedStructure = id;
        placementArmed = true; ++pickerRevision; buildMenuOpen = false;
        updateHud();
      });
      control.className = 'defence-build';
      const image = owner.createElement('span');
      image.className = 'wt-building-preview';
      image.dataset.wzUnitPreview = JSON.stringify({structure:id});
      control.appendChild(image);
      const text = owner.createElement('span');
      const name = owner.createElement('b');
      name.textContent = item.name;
      const count = owner.createElement('small');
      text.append(name, count);
      control.appendChild(text);
      const info = button(owner, 'ⓘ', () => showIntelligence(item));
      info.className = 'defence-info';
      const infoImage = owner.createElement('img');infoImage.src='/warzone/ui/icons/info.svg';infoImage.alt='';info.replaceChildren(infoImage);
      info.setAttribute('aria-label', 'About ' + item.name);
      row.append(control, info);
      structureList.appendChild(row);
      structureButtons.push({id, control, count});
    }
  }

  function radarBounds() {
    const viewport = document.getElementById('canvas')?.getBoundingClientRect();
    const area = snapshot?.radarArea;
    if (!snapshot?.mapView || !area || !viewport?.width || !viewport.height) return null;
    // WZ's north-up radar uses radarZoom/16 pixels per tile and a 24px margin.
    // The native UI uses the logical viewport, independent of framebuffer DPI.
    const width = Math.floor((area.x2 - area.x) * radarZoom / 16);
    const height = Math.floor((area.y2 - area.y) * radarZoom / 16);
    const right = viewport.right - 25, bottom = viewport.bottom - 25;
    return {left:right - width, top:bottom - height, right, bottom, viewport};
  }

  function updateRadarPing() {
    if (!radarPing) return;
    const radar = radarBounds(), last = snapshot?.lastEnemy;
    radarPing.hidden = !radar || !last || window.__towersHtml.isEnded();
    if (radarPing.hidden) return;
    const area = snapshot.radarArea;
    const x = (last.x + .5 - area.x) / (area.x2 - area.x);
    const y = (last.y + .5 - area.y) / (area.y2 - area.y);
    radarPing.style.left = radar.left + x * (radar.right - radar.left) + 'px';
    radarPing.style.top = radar.top + y * (radar.bottom - radar.top) + 'px';
  }

  function wavePreview() {
    const wave = snapshot.preview;
    const label = wave.finale ? `${wave.finale} · T${wave.tier}` : `T${wave.tier}`;
    if (snapshot.phase === 'active') {
      return snapshot.lastEnemy ? 'Last enemy · ' + snapshot.lastEnemy.name
        : `${label} · ${snapshot.enemiesLeft} enemies left`;
    }
    const groups = Object.entries(wave.groups).map(([name, count]) => `${count} ${name}${count === 1 ? '' : 's'}`);
    return `${label} · ${groups.join(', ')}`;
  }

  function updateHud(message) {
    const tier = snapshot.tiers[selectedTier];
    summary.textContent = `Level ${snapshot.level}/${scenario.lastLevel} · ${scenario.name} · Wave ${snapshot.wave}/${snapshot.rounds}`;
    healthBar.value = snapshot.health;
    healthPercent.textContent = healthBar.value + '%';
    preview.textContent = wavePreview();
    preview.title = preview.textContent;
    const seconds = snapshot.prepSeconds;
    const countdown = Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
    start.textContent = snapshot.phase === 'build' ? 'Next Wave · ' + countdown : 'Wave active';
    start.disabled = snapshot.phase !== 'build' || Boolean(pending);
    mapButton.textContent = snapshot.mapView ? 'Battle view' : (snapshot.lastEnemy ? 'Find last enemy' : 'Map view');
    mapButton.setAttribute('aria-pressed', String(snapshot.mapView));
    mapButton.disabled = Boolean(pending);
    picker.hidden = snapshot.mapView || placementArmed;
    structureList.hidden = !buildMenuOpen;
    hint.hidden = !buildMenuOpen && !placementArmed && !snapshot.mapView;
    tierButtons.forEach(({control, unlock}, index) => {
      const item = snapshot.tiers[index], available = item.wave <= snapshot.wave;
      const expanded = String(buildMenuOpen && index === selectedTier);
      control.setAttribute('aria-pressed', expanded);
      control.setAttribute('aria-expanded', expanded);
      control.classList.toggle('locked', !available);
      control.classList.toggle('available', available);
      control.classList.toggle('new-tier', snapshot.phase === 'build' && item.wave === snapshot.wave && item.wave > 1);
      control.setAttribute('aria-label', `Tier ${index + 1}${available ? '' : ', unlocks at wave ' + item.wave}`);
      unlock.textContent = available ? '' : 'W' + item.wave;
    });
    structureButtons.forEach(({id, control, count}) => {
      control.disabled = tier.wave > snapshot.wave;
      control.setAttribute('aria-pressed', String(id === selectedStructure && !control.disabled));
      count.hidden = control.disabled;
      count.textContent = control.disabled ? '' : snapshot.buildsLeft[id] + ' left';
    });
    const name = catalogue.get(selectedStructure)?.name;
    if (message != null) hint.textContent = message;
    else if (snapshot.mapView) hint.textContent = 'Satellite map · Tap the minimap to move the camera.';
    else if (tier.wave > snapshot.wave) hint.textContent = 'Tier ' + (selectedTier + 1) + ' unlocks at wave ' + tier.wave + '.';
    else if (name && !snapshot.buildsLeft[selectedStructure]) hint.textContent = name + ' · No builds left.';
    else hint.textContent = name ? name + ' · Tap open ground to place.' : 'Select a defence.';
    updateRadarPing();
  }

  function send(action, extra = {}) {
    const fs = (window.LaunchedModule || window.Module)?.FS;
    if (!fs || !snapshot || restoring || startupFailed || !['build','active'].includes(snapshot.phase) || window.__warzoneIntelligence?.isOpen()) return false;
    if (pending && Date.now() - sentAt < 2500) return false;
    const nonce = session+'-'+Date.now()+'-'+(++serial);
    try {
      fs.writeFile(commandPath + '.tmp', JSON.stringify({action, nonce, ...extra}));
      fs.rename(commandPath + '.tmp', commandPath);
      pending = nonce;
      sentAt = Date.now();
      start.disabled = true;
      mapButton.disabled = true;
      return true;
    } catch (_) { hint.textContent = 'The engine could not receive the order. Tap again.'; return false; }
  }

  // The optional Command Wheel opens the existing picker, rather than toggling
  // the hidden original tier button. Original UI handlers remain unchanged.
  function checkpoint() {
    try { return JSON.parse(localStorage.getItem(checkpointKey)||'null'); } catch (_) { return null; }
  }
  function saveRoot() {
    const m=window.LaunchedModule||window.Module;
    return {fs:m?.FS,root:(m?.WZVAL_configDirPath||window.wz_js_get_config_dir_path?.()||'/warzone2100')+'/savegames/skirmish/QuickSave'};
  }
  function captureCheckpoint(fs,root){
    const files={};let count=0,total=0;
    function visit(path,prefix){for(const name of fs.readdir(path).filter(n=>n!=='.'&&n!=='..')){
      const file=path+'/'+name,relative=prefix+name,stat=fs.lstat(file);
      if(!relative||relative.startsWith('/')||relative.split('/').includes('..'))throw Error('Invalid save path.');
      if(fs.isDir(stat.mode)){visit(file,relative+'/');continue;}
      if(!fs.isFile(stat.mode)||++count>256||(total+=stat.size)>32*1024*1024)throw Error('The native save is too large.');
      const bytes=fs.readFile(file),chunks=[];for(let i=0;i<bytes.length;i+=8192)chunks.push(String.fromCharCode(...bytes.subarray(i,i+8192)));
      files[relative]=btoa(chunks.join(''));
    }}visit(root,'');return files;
  }
  async function loadArchivedCheckpoint(payload){
    const meta=payload?.metadata;if(!meta||meta.level!==scenario.level)return false;
    restoring=true;const {fs,root}=saveRoot();
    try{
      const files=payload.files;if(!files||!files['gam.json']||!files['scriptstate.json'])throw Error('The saved game is incomplete.');
      const decoded=Object.entries(files).map(([name,encoded])=>{
        if(!name||name.startsWith('/')||name.split('/').some(p=>!p||p==='.'||p==='..')||name.includes('\\'))throw Error('Invalid saved game path.');
        return [name,Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))];
      });
      const gam=JSON.parse(new TextDecoder().decode(decoded.find(([n])=>n==='gam.json')[1]));
      if(gam.levelName!==meta.nativeLevel||gam.gameTime!==meta.gameTime)throw Error('The saved game identity changed.');
      const remove=path=>{for(const name of fs.readdir(path).filter(n=>n!=='.'&&n!=='..')){const file=path+'/'+name;if(fs.isDir(fs.lstat(file).mode)){remove(file);fs.rmdir(file);}else fs.unlink(file);}};
      try{fs.stat(root);remove(root);}catch(e){if(e.errno!==44&&e.code!=='ENOENT')throw e;}
      fs.mkdirTree(root);for(const [name,bytes]of decoded){const file=root+'/'+name;fs.mkdirTree(file.slice(0,file.lastIndexOf('/')));fs.writeFile(file,bytes);}
      fs.writeFile(commandPath,JSON.stringify({nonce:''}));
      await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('Save storage did not respond.')),5000);fs.syncfs(false,e=>{clearTimeout(timer);e?reject(e):resolve();});});
      const restoreToken='restore-'+Date.now()+'-'+(++serial);
      const sessionPath='/data/mp/multiplay/script/rules/quick-towers-session.json';
      const sessionConfig=JSON.parse(fs.readFile(sessionPath,{encoding:'utf8'}));
      fs.writeFile(sessionPath,JSON.stringify({...sessionConfig,restoreToken}));
      pending='';window.__kalaWarzoneTouch?.releaseAll?.(true);
      if(window.__kalaWarzoneTouch?.nativePressKey?.('F8','F8',119)===false)throw Error('Load command is unavailable.');
      const deadline=Date.now()+60000;startup='Loading saved game…';updateHud(startup);
      while(snapshot?.loadToken!==restoreToken||snapshot?.level!==meta.level||snapshot.gameTime<meta.gameTime){
        if(window.__towersHtml?.isEnded?.())throw Error('The saved game was cancelled.');
        if(Date.now()>=deadline)throw Error('The native game did not restore this save.');
        await new Promise(resolve=>setTimeout(resolve,75));
      }
      window.BlockNightAndroid?.quickSaveLoaded?.(session);updateHud('Game loaded');
      return true;
    }catch(e){console.error('Quick Game restore:',e);startupFailed=true;startup='The saved game could not load. Tap to return Home.';window.BlockNightAndroid?.engineFailed?.(startup);updateHud(startup);return false;}
    finally{restoring=false;}
  }
  async function saveCheckpoint() {
    if(saving||!snapshot||!['build','active'].includes(snapshot.phase))return false;
    saving=true;
    try {
      const {fs,root}=saveRoot(); if(!fs?.syncfs)throw Error('Save storage is unavailable.');
      let old=0;try{old=Number(fs.stat(root+'/gam.json').mtime);}catch(_){}
      updateHud('Saving…');
      if(window.__kalaWarzoneTouch?.nativePressKey?.('F7','F7',118)===false)throw Error('Save command is unavailable.');
      const deadline=Date.now()+9000;let gam;
      while(Date.now()<deadline){
        try{if(Number(fs.stat(root+'/gam.json').mtime)!==old){gam=JSON.parse(fs.readFile(root+'/gam.json',{encoding:'utf8'}));if(gam.gameTime>=snapshot.gameTime-2000)break;gam=null;}}catch(_){}
        await new Promise(resolve=>setTimeout(resolve,100));
      }
      if(!gam)throw Error('The native game did not finish saving.');
      const scripts=JSON.parse(fs.readFile(root+'/scriptstate.json',{encoding:'utf8'}));
      const savedState=Object.values(scripts).find(v=>v?.quickTowerState&&v?.quickTowersSession===session);
      if(!savedState)throw Error('The Quick Game checkpoint could not be verified.');
      await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('Save storage did not respond.')),4000);fs.syncfs(false,e=>{clearTimeout(timer);e?reject(e):resolve();});});
      const metadata={session,mode:'quick',level:scenario.level,mapId:new URLSearchParams(location.search).get('map')||'beginner',nativeLevel:gam.levelName,gameTime:gam.gameTime,wave:savedState.quickTowerState.wave,totalWaves:scenario.rounds};
      const archived=JSON.parse(window.BlockNightAndroid?.quickSave?.(session,JSON.stringify(metadata),JSON.stringify(captureCheckpoint(fs,root)))||'{}');
      if(archived.ok!==true)throw Error(archived.error||'The saved game could not be added to Saved Games.');
      localStorage.setItem(checkpointKey,JSON.stringify({session,level:scenario.level,nativeLevel:gam.levelName,gameTime:gam.gameTime,wave:savedState.quickTowerState.wave}));
      updateHud('Game saved');window.BlockNightAndroid?.showNotice?.('Game saved');return true;
    }catch(e){updateHud('Save failed: '+String(e.message||e));window.BlockNightAndroid?.showNotice?.('Save failed: '+String(e.message||e));return false;}
    finally{saving=false;}
  }
  function offerCheckpoint(){
    if(restoreOffered)return;restoreOffered=true;
    try{if(restorePayload?.metadata)void loadArchivedCheckpoint(restorePayload);}
    catch(e){window.BlockNightAndroid?.showNotice?.('The saved game could not be read.');}
  }
  function commandWheelControls() {
    const ready = Boolean(snapshot && hud && !startupFailed && !pending && !restoring &&
      ['build','active'].includes(snapshot.phase) && !window.__towersHtml?.isEnded());
    const controls = {
      save:{enabled:ready&&!saving&&typeof window.__kalaWarzoneTouch?.nativePressKey==='function',label:saving?'Saving…':'Save'},
      music:{enabled:ready&&typeof window.WarzoneMusic?.showMenu==='function'},
      speed:{enabled:ready&&!speedBusy&&typeof window.__kalaWarzoneTouch?.nativeQuickSpeed==='function',active:gameSpeed===2,label:'Speed '+gameSpeed+'×',detail:'1× / 2×'},
      build:{enabled:ready, active:buildMenuOpen && !snapshot?.mapView},
      map:{enabled:ready && !mapButton?.disabled, active:Boolean(snapshot?.mapView), label:mapButton?.textContent || 'Map view'},
      intelligence:{enabled:ready && catalogue.has(selectedStructure)}
    };
    (snapshot?.tiers || []).forEach((tier,index) => {
      const locked = tier.wave > snapshot.wave;
      controls['t' + (index + 1)] = {enabled:ready, locked,
        active:buildMenuOpen && !snapshot.mapView && selectedTier === index,
        detail:locked ? 'W' + tier.wave : '',
        title:locked ? 'Tier ' + (index + 1) + ' unlocks at wave ' + tier.wave : 'Open tier ' + (index + 1)};
    });
    return controls;
  }

  function commandWheelAction(key) {
    if (!commandWheelControls()[key]?.enabled) return false;
    if(key==='save')return saveCheckpoint();
    if(key==='music'){window.WarzoneMusic?.setBattleActive?.(true);return window.WarzoneMusic?.showMenu?.(null,hud.ownerDocument)||false;}
    if(key==='speed'){
      speedBusy=true;
      const next=gameSpeed===1?2:1;
      return window.__kalaWarzoneTouch.nativeQuickSpeed(next).then(ok=>{if(ok)gameSpeed=next;return ok;}).finally(()=>{speedBusy=false;});
    }
    if (key === 'build' || /^t[1-4]$/.test(key)) {
      placementArmed = false; ++pickerRevision;
      if (snapshot.mapView && !send('map')) return false;
      const tier = key === 'build' ? selectedTier : Number(key[1]) - 1;
      if (tier !== selectedTier) { selectedTier = tier; renderStructures(); }
      buildMenuOpen = true;
      updateHud();
      return true;
    }
    if (key === 'map') return send('map');
    if (key === 'intelligence') return window.__warzoneIntelligence?.open('R-QuickIntel-' + selectedStructure) || false;
    return false;
  }

  function closeCommandWheelBuild() {
    const wasOpen = buildMenuOpen || placementArmed;
    placementArmed = false; ++pickerRevision;
    buildMenuOpen = false;
    if (snapshot && hud) updateHud();
    return wasOpen;
  }

  function place(x, y) {
    if (!snapshot || !['build','active'].includes(snapshot.phase)) return false;
    if (!placementArmed || snapshot.mapView || window.__warzoneIntelligence?.isOpen()) return true;
    if (!catalogue.has(selectedStructure) || !snapshot.buildsLeft[selectedStructure]) {
      updateHud();
      return true;
    }
    const point = window.WarzoneTerrain?.pick(x, y);
    if (!point) updateHud('Tap visible, open ground.');
    else if(send('place', {x:point.x, y:point.y, structure:selectedStructure}))
      pendingPlacement={nonce:pending,structure:selectedStructure,before:snapshot.buildsLeft[selectedStructure],revision:pickerRevision};
    return true;
  }

  function accept(value) {
    if (!value || value.mode !== 'quick-towers' || value.level !== scenario.level
        || value.gameTime === snapshot?.gameTime && value.loadToken === snapshot?.loadToken) return;
    const previousPhase = snapshot?.phase;
    snapshot = value;
    mount();
    if(!restoreOffered)queueMicrotask(offerCheckpoint);
    let message;
    if (pending && value.nonce === pending) {
      if(pendingPlacement?.nonce===pending){
        if(placementArmed&&pendingPlacement.revision===pickerRevision&&!value.mapView
          &&['build','active'].includes(value.phase)&&value.buildsLeft[pendingPlacement.structure]<pendingPlacement.before){
          placementArmed=false;buildMenuOpen=true;
        }
        pendingPlacement=null;
      }
      pending = '';
      updateHud(value.message || undefined);
      return;
    } else if (pending && Date.now() - sentAt >= 2500) {
      pending = '';
      message = 'The engine did not acknowledge the order. Try again.';
    } else if (previousPhase !== value.phase) message = value.message || undefined;
    if (value.phase === 'failed') window.BlockNightAndroid?.battleExited?.(window.__towersHtml.session);
    updateHud(message ?? (previousPhase === value.phase ? hint.textContent || undefined : undefined));
  }

  const timer = setInterval(pollNativeLog, 250);
  window.addEventListener('blocknight-engine-output', event => {
    const line = String(event.detail?.text || '');
    if (line.includes('BNQUICK-START:')) observeNativeLog(line);
  });
  window.addEventListener('pagehide', () => clearInterval(timer), {once:true});
  window.addEventListener('warzone-battle-ended', () => {
    clearInterval(timer);
    updateRadarPing();
  }, {once:true});
  window.QuickTowers = {accept, place, intelligenceDetails, radarZoom, radarBounds,
    commandWheelControls, commandWheelAction, closeCommandWheelBuild, saveCheckpoint, loadArchivedCheckpoint,
    report:() => ({snapshot, startup, startupFailed, restoring, selectedTier, selectedStructure, buildMenuOpen, placementArmed})};
})();
