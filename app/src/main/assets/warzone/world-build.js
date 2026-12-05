/* Android controls for native free building on the large test map. */
(() => {
  'use strict';
  if (window.QuickTowers) return;

  const session = window.__towersHtml.session;
  const doc = window.parent?.WarzoneHost ? window.parent.document : document;
  const params = new URLSearchParams(location.search);
  const valley = params.get('world') === 'valley';
  const siege = valley && params.get('siege') === '1';
  const escort = params.get('escort') === '1';
  const mission = Number(params.get('mission')) || 1;
  const rules = '/data/mp/multiplay/script/rules/';
  const mailbox = rules + 'world-build-command.json';
  const cameraMailbox = rules + 'world-escort-camera.json';
  const saveKey = 'world-of-warzone-400-layout' + (valley ? ':valley' : '');
  const radarZoom = 8;
  const logs = new Map();
  let layout = [], buildings = [], selected, snapshot, pending, serial = 0;
  let valleyGroups, valleyCategory, valleyControls, valleyPanel, valleyTitle, valleyScroll;
  let startup = 'Preparing the 400 × 400 map', startupFailed = false;
  let header, picker, rows, status, mapButton, mapAreas, buildButton, paceButton, paceLabel, paceNote;
  let siegeInfo, siegeSupplies, siegeHealth, siegeMeter, waveButton;
  let cameraRequest, briefing, escortResult, escortMission;
  let radioBox, radioSpeaker, radioText, radioSequence = 0, radioTimer;
  let ambushArrow, ambushDirection, ambushArrowLabel, ambushPin, ambushPinLabel;
  let ambushMarkerFrame, ambushMarkerNumber, ambushGroundHeight, ambushHeightRetry = 0;
  let escortDefences, escortTier = 0, escortListOpen = true, escortNewTier = 0, escortTierSeen = 1;
  let placementArmed = false, pickerRevision = 0;
  const escortTierButtons = [], escortStructureButtons = [];
  try {
    const entries = siege || escort ? [] : JSON.parse(localStorage.getItem(saveKey) || '[]');
    if (Array.isArray(entries)) {
      layout = entries.filter(item => item && typeof item.structure === 'string' &&
        Number.isInteger(item.x) && Number.isInteger(item.y));
    }
  } catch (_) { /* A new layout can still be opened. */ }

  const original = constructWZModuleConfig;
  function storyStops(text) {
    return String(text || '').replace(/,\s*/g, '. ')
      .replace(/([.!?]\s+)([a-z])/g, (_, pause, letter) => pause + letter.toUpperCase());
  }
  function updateStoryCopy(value) {
    if (Array.isArray(value)) value.forEach(updateStoryCopy);
    else if (value && typeof value === 'object') {
      for (const key of Object.keys(value)) {
        if (key === 'text' && typeof value[key] === 'string') value[key] = storyStops(value[key]);
        else updateStoryCopy(value[key]);
      }
    }
  }
  function narrate(kind, text = '') {
    if (!escort) return;
    try { window.BlockNightAndroid?.mazeVoice?.(session, mission, kind, text); }
    catch (_) { /* Subtitles and gameplay remain available without voice playback. */ }
  }
  constructWZModuleConfig = function (...args) {
    const config = original.apply(this, args);
    const observe = config.monitorRunDependencies;
    let prepared = false;
    function prepare() {
      const fs = config.FS;
      if (prepared || !fs?.analyzePath(rules + 'init.js').exists) return;
      if (escort) {
        // Keep interactive Escort placement on the same native model-clearance check.
        // Patch the retained command branch only; initial and restored layouts keep their path.
        const sourcePath = '/data/mp/tests/world-build-rules.js';
        const placementRules = fs.readFile(sourcePath, {encoding: 'utf8'});
        const placement = 'const built = worldBuildPlace(command.x, command.y, command.structure);';
        fs.writeFile(sourcePath, placementRules.replace(placement,
          "if (!structureCanFit(command.structure, command.x, command.y)) { worldBuildEmit('Choose clear ground with enough room for the building.'); return; }\n        " + placement));
        const staging = '/data/mp/tests/';
        const map = '/data/mp/multiplay/maps/greenhaven-beginner/';
        const source = fs.readFile(staging + 'maze-' + mission + '.json', {encoding: 'utf8'});
        escortMission = JSON.parse(source);
        const copy = window.__mazeMissionText?.[mission - 1];
        if (copy) for (const key of ['title', 'summary', 'briefing', 'debrief']) escortMission[key] = copy[key];
        updateStoryCopy(escortMission);
        fs.writeFile(rules + 'maze-escort.json', JSON.stringify(escortMission));
        fs.writeFile(map + 'game.map', fs.readFile(staging + 'maze-' + mission + '.map'));
        for (const name of fs.readdir(staging)) {
          if (name.startsWith('maze-texture-')) {
            fs.writeFile('/data/base/texpages/' + name.slice('maze-texture-'.length), fs.readFile(staging + name));
          }
        }
      } else if (valley) {
        const staging = '/data/mp/tests/';
        const entries = fs.readdir(staging);
        for (const variant of ['valley-']) {
          for (const entry of entries) {
            if (!entry.startsWith(variant)) continue;
            const name = entry.slice(variant.length);
            const folder = name.endsWith('.png') ? '/data/base/texpages/' : '/data/mp/multiplay/maps/greenhaven-beginner/';
            fs.writeFile(folder + name, fs.readFile(staging + entry));
          }
        }
      }
      fs.writeFile(rules + 'world-build-session.json', JSON.stringify({session, placements: layout, valley, siege, escort, mission}));
      fs.writeFile(mailbox, JSON.stringify({nonce: ''}));
      if (escort) {
        fs.writeFile(cameraMailbox, JSON.stringify({nonce: ''}));
        escortDefences = JSON.parse(fs.readFile(rules + 'quick-escort-defences.json', {encoding: 'utf8'}));
        const researchPath = '/data/mp/stats/research.json';
        const research = JSON.parse(fs.readFile(researchPath, {encoding: 'utf8'}));
        for (const item of escortDefences.flat()) {
          const id = 'R-QuickIntel-' + item.id;
          research[id] = {id, name: item.name, statID: item.id, researchPoints: 1};
          if (item.report) research[id].msgName = item.report;
        }
        fs.writeFile(researchPath, JSON.stringify(research));
      }
      startup = 'Waiting for the Warzone battlefield';
      prepared = true;
    }
    config.preRun.push(prepare);
    config.monitorRunDependencies = function (left) {
      if (left === 0) prepare();
      observe?.call(config, left);
    };
    return config;
  };

  async function loadCatalogue(name) {
    const response = await fetch('/warzone/' + name + '.json');
    if (!response.ok) throw Error('Could not load the construction catalogue.');
    return response.json();
  }

  if (!escort) Promise.all([loadCatalogue('world-buildings'), valley ? loadCatalogue('valley-buildings') : null])
    .then(([catalogue, groups]) => {
      valleyGroups = groups;
      buildings = Object.entries(catalogue).map(([id, item]) => ({id, ...item}))
        .sort((a, b) => a.name.localeCompare(b.name));
      refreshList();
    }).catch(error => { if (status) status.textContent = error.message; });

  function button(label, action) {
    const control = doc.createElement('button');
    control.type = 'button';
    control.textContent = label;
    control.addEventListener('click', action);
    return control;
  }

  function mount() {
    if (header) return;
    const css = doc.createElement('style');
    css.textContent = `
      body[data-playing="true"] #warzone-host{grid-template-rows:44px minmax(0,1fr)}
      #world-header{display:flex;align-items:center;gap:8px;height:100%;padding:0 9px;background:#141717;color:#f7f7f7;font:600 12px system-ui,sans-serif}
      #world-header strong{flex:1;min-width:0}
      #world-header button,#world-picker button,#world-map-areas button{border:1px solid #728077;border-radius:6px;background:#232925;color:#f8f8f8;min-height:32px;padding:4px 9px;font:600 12px system-ui,sans-serif}
      #world-header button[aria-pressed="true"],#world-picker button[aria-pressed="true"]{background:#dbebdc;color:#151c16}
      #world-header button:disabled,#world-map-areas button:disabled{opacity:.55}
      #world-picker{box-sizing:border-box;position:fixed;z-index:21;right:8px;top:52px;bottom:37px;width:clamp(170px,27vw,280px);display:flex;flex-direction:column;gap:7px;padding:8px;background:#141817f2;border:1px solid #657369;border-radius:8px;color:#f6f6f6;font:12px system-ui,sans-serif}
      #world-picker input,#world-picker select{box-sizing:border-box;width:100%;min-height:32px;border:1px solid #758075;border-radius:5px;background:#252d27;color:#fff;padding:4px 7px;font:12px system-ui,sans-serif}
      #world-build-list{overflow:auto;min-height:0;overscroll-behavior:contain;touch-action:pan-y;display:flex;flex-direction:column;gap:5px}
      #world-build-list button{text-align:left;flex:none}
      #world-status{position:fixed;z-index:21;left:9px;bottom:9px;max-width:calc(100% - 18px);box-sizing:border-box;padding:5px 8px;border:1px solid #657369;border-radius:5px;background:#141817eb;color:#fff;pointer-events:none;font:600 11px system-ui,sans-serif}
      #world-map-areas{position:fixed;top:51px;left:9px;z-index:21;display:flex;flex-wrap:wrap;gap:5px}
      #world-picker[hidden],#world-map-areas[hidden],body[data-battle-ended="true"] #world-picker,body[data-battle-ended="true"] #world-status,body[data-battle-ended="true"] #world-map-areas{display:none}
      #world-picker.valley-picker{display:block;inset:0;width:auto;padding:0;border:0;background:none;pointer-events:none}
      #world-picker.valley-picker[hidden],body[data-battle-ended="true"] #world-picker.valley-picker{display:none}
      #valley-wheel{position:absolute;right:14px;top:calc(50% + 22px);transform:translateY(-50%);width:112px;height:248px}
      #valley-wheel::before{content:'';position:absolute;right:-58px;top:20px;width:203px;height:203px;border:2px solid #a1b0a26b;border-radius:50%;clip-path:inset(0 58px 0 0)}
      #world-picker #valley-wheel button{position:absolute;display:grid;align-content:center;justify-items:center;gap:1px;width:60px;height:60px;border-radius:50%;padding:4px;pointer-events:auto;background:#141c17f2;font-size:10px;line-height:1.1}
      #valley-wheel img{width:33px;height:25px;object-fit:contain;pointer-events:none}
      #valley-wheel button:nth-child(1){right:4px;top:0}
      #valley-wheel button:nth-child(2){right:39px;top:62px}
      #valley-wheel button:nth-child(3){right:39px;top:126px}
      #valley-wheel button:nth-child(4){right:4px;top:188px}
      #world-picker #valley-wheel button[aria-expanded="true"],#world-picker.valley-picker #world-build-list button[aria-pressed="true"]{background:#a9dcc2;color:#14251b;border-color:#e3f8e8}
      #valley-build-panel{position:absolute;top:calc(50% + 22px);right:130px;transform:translateY(-50%);box-sizing:border-box;width:min(254px,calc(100vw - 146px));max-height:min(calc(100vh - 72px),382px);display:flex;flex-direction:column;gap:6px;padding:7px;border:1px solid #728077;border-radius:9px;background:#121815f5;pointer-events:auto}
      #valley-build-panel[hidden],#valley-build-panel button[hidden]{display:none}
      #valley-build-panel header{display:flex;align-items:center;justify-content:space-between;gap:8px}
      #valley-build-panel h2{margin:0 0 0 5px;font:700 13px system-ui,sans-serif}
      #world-picker #valley-build-panel header button{min-width:42px;min-height:36px}
      #world-picker.valley-picker #world-build-list{padding-right:3px;scrollbar-gutter:stable}
      #world-picker.valley-picker #world-build-list::-webkit-scrollbar{width:5px}
      #world-picker.valley-picker #world-build-list::-webkit-scrollbar-thumb{background:#7e9588;border-radius:4px}
      #world-picker.valley-picker #world-build-list button{display:flex;align-items:center;gap:8px;min-height:52px;background:#232c26;touch-action:pan-y;line-height:1.2;overflow-wrap:anywhere}
      #world-picker.valley-picker #world-build-list img{flex:none;box-sizing:border-box;width:57px;height:42px;padding:2px;border-radius:4px;background:#111713;object-fit:contain;pointer-events:none}
      #valley-build-panel .escort-count{display:block;margin-top:3px;font-size:10px;opacity:.8}
      #valley-build-panel button:disabled{opacity:.6}
      #world-picker #valley-build-panel .valley-scroll{width:100%;min-height:34px}
      #world-header .siege-health{display:grid;gap:3px;min-width:83px;font-size:10px;text-align:center}
      #world-header progress{appearance:none;width:100%;height:6px;overflow:hidden;border:1px solid #adb9b0;border-radius:3px;background:#111513}
      #world-header progress::-webkit-progress-bar{background:#111513}
      #world-header progress::-webkit-progress-value{background:#fff}
      #world-header .siege-supplies{color:#d5e5d9;font-size:10px}
      #world-header .siege-wave{white-space:nowrap}
      #world-header .siege-launch:not(:disabled){background:#bde6cd;color:#16251c}
      #world-header .escort-pace{white-space:nowrap;line-height:1.1}
      #world-header .escort-pace small{display:block;margin-top:2px;font-size:9px}
      #world-header .escort-pace small[hidden]{display:none}
      #escort-briefing{box-sizing:border-box;width:min(490px,calc(100% - 36px));max-height:calc(100% - 30px);overflow:auto;padding:clamp(16px,3vw,25px);border:1px solid #fff;border-radius:10px;background:#111;color:#fff;font:14px/1.45 system-ui,sans-serif}
      #escort-briefing::backdrop{background:#0009}
      #escort-briefing h2{margin:0 0 12px;font-size:21px}
      #escort-briefing p{margin:0 0 12px}
      #escort-briefing button{display:block;margin:16px 0 0 auto;min-height:42px;padding:6px 16px;border:1px solid white;border-radius:6px;background:white;color:#111;font:700 13px system-ui,sans-serif}
      #escort-ambush-arrow,#escort-ambush-pin button{color:#fff2cc;background:#17130ef2;border:1px solid #e0b764;border-radius:6px;font:700 11px system-ui,sans-serif}
      #escort-ambush-arrow{position:fixed;z-index:21;transform:translate(-50%,-50%);display:flex;align-items:center;justify-content:center;gap:7px;width:116px;min-height:36px;padding:4px 7px;touch-action:manipulation}
      #escort-ambush-arrow .direction{display:inline-block;color:#ffd577;font-size:16px;line-height:1}
      #escort-ambush-pin{position:fixed;z-index:19;transform:translate(-50%,-100%);display:grid;justify-items:center;pointer-events:none;white-space:nowrap}
      #escort-ambush-pin button{min-height:30px;padding:5px 7px;pointer-events:auto;touch-action:manipulation}
      #escort-ambush-pin::after{content:'';width:7px;height:7px;border-radius:50%;background:#ffd577;box-shadow:0 0 0 2px #17130e;margin-top:4px;transform:translateY(50%)}
      #escort-ambush-arrow[hidden],#escort-ambush-pin[hidden]{display:none}
      #escort-result{position:fixed;top:56px;left:50%;transform:translateX(-50%);z-index:22;padding:7px 16px;border:1px solid #fff;border-radius:6px;background:#111;color:#fff;font:700 17px system-ui,sans-serif;pointer-events:none}
      #escort-result{box-sizing:border-box;width:max-content;max-width:min(400px,64vw);text-align:center}
      #escort-result p{margin:5px 0 8px;font:400 12px/1.4 system-ui,sans-serif}
      #escort-result button{border:1px solid #fff;border-radius:5px;padding:5px 12px;background:#fff;color:#141414;min-height:34px;font:700 12px system-ui,sans-serif;pointer-events:auto}
      #escort-radio{position:fixed;top:55px;left:50%;transform:translateX(-50%);box-sizing:border-box;z-index:22;width:max-content;max-width:min(480px,57vw);padding:7px 12px;border:1px solid #e2e2e2;border-radius:6px;background:#111f;color:#fff;pointer-events:none;font:600 12px/1.35 system-ui,sans-serif}
      #escort-radio strong{display:block;margin-bottom:2px;color:#cfcfcf;font-size:10px;text-transform:uppercase;letter-spacing:.05em}
      body.quick-intelligence-open #escort-radio{display:none}
      #escort-fireworks{position:fixed;inset:44px 0 0;z-index:21;overflow:hidden;pointer-events:none}
      .escort-burst{position:absolute}
      .escort-spark{position:absolute;width:4px;height:4px;border-radius:50%;background:currentColor;box-shadow:0 0 6px currentColor;animation:escort-spark 1.35s ease-out both;animation-delay:var(--delay)}
      @keyframes escort-spark{0%{opacity:0;transform:translateY(85px)}20%{opacity:1;transform:translate(0)}100%{opacity:0;transform:translate(var(--x),var(--y))}}
      @media(max-width:650px){#world-header .siege-health{min-width:56px}#world-header .siege-supplies{max-width:62px}}
      @media(max-width:650px){#world-header{gap:5px;font-size:10px}#world-header button{padding-inline:6px}}
      @media(max-width:560px){#world-header:has(.escort-pace) .siege-wave{white-space:normal;max-width:92px;line-height:1.2}}
    `;
    doc.head.append(css);
    header = doc.createElement('div');
    header.id = 'world-header';
    const title = doc.createElement('strong');
    title.textContent = (valley ? 'Slatewater Valley' : 'World of Warzone') + ' · ' + snapshot.width + ' × ' + snapshot.height;
    mapButton = escort ? button('Free camera', () => setEscortCamera(!escortFollowing())) : button('Map view', () => send('map'));
    buildButton = button('Build', () => {
      if (snapshot.mapView) return;
      if(escort){placementArmed=false; ++pickerRevision;}
      picker.hidden = !picker.hidden;
      buildButton.setAttribute('aria-pressed', String(!picker.hidden));
    });
    buildButton.setAttribute('aria-pressed', 'true');
    header.append(button('Back', () => window.__towersHtml.back()), title);
    if (siege || escort) {
      title.textContent = escort ? mission + '/15 · ' + escortMission.title : 'Valley Siege';
      mountTrialHud();
    }
    header.append(buildButton, mapButton);
    if (escort) {
      paceButton = button('', () => send('escort-pace', {pace: snapshot.escort.pace === 2 ? 1 : 2}));
      paceButton.className = 'escort-pace';
      paceLabel = doc.createElement('span');
      paceNote = doc.createElement('small');
      paceButton.append(paceLabel, paceNote);
      header.append(paceButton);
    }
    (doc.getElementById('warzone-command-strip') || doc.body).append(header);

    picker = doc.createElement('aside');
    picker.id = escort ? 'quick-towers-picker' : 'world-picker';
    picker.setAttribute('aria-label', 'Construction');
    rows = doc.createElement('div');
    rows.id = 'world-build-list';
    if (escort) mountEscortPicker();
    else if (valley) mountValleyPicker();
    else mountFlatPicker();
    status = doc.createElement('div');
    status.id = 'world-status';
    status.setAttribute('role', 'status');
    mapAreas = doc.createElement('div');
    mapAreas.id = 'world-map-areas';
    mapAreas.hidden = true;
    const areas = [
      ['centre', 'Centre'], ['northwest', 'Northwest'], ['northeast', 'Northeast'],
      ['southwest', 'Southwest'], ['southeast', 'Southeast'],
    ];
    if (valley) areas.splice(1, 0, ['cliffs', 'Cliffs']);
    for (const [area, name] of areas) mapAreas.append(button(name, () => send('jump', {area})));
    doc.body.append(picker, status, mapAreas);
    if (escort) {
      mountEscortBriefing();
      mountEscortAmbushMarker();
      mountEscortRadio();
    }
    window.WarzoneTerrain?.active(true, false);
    refreshList();
  }

  function mountTrialHud() {
    siegeInfo = doc.createElement('span');
    siegeInfo.className = 'siege-wave';
    siegeSupplies = doc.createElement('span');
    siegeSupplies.className = 'siege-supplies';
    const health = doc.createElement('div');
    health.className = 'siege-health';
    siegeHealth = doc.createElement('span');
    siegeMeter = doc.createElement('progress');
    siegeMeter.max = 100;
    siegeMeter.setAttribute('aria-label', escort ? 'Lead tank health' : 'Command Centre health');
    health.append(siegeHealth, siegeMeter);
    waveButton = button(escort ? 'Start escort' : 'Start wave', () => send(escort ? 'escort-go' : 'wave'));
    waveButton.className = 'siege-launch';
    if (escort) header.append(siegeInfo, health, waveButton);
    else header.append(siegeInfo, siegeSupplies, health, waveButton);
  }

  function mountEscortBriefing() {
    briefing = doc.createElement('dialog');
    briefing.id = 'escort-briefing';
    briefing.setAttribute('aria-labelledby', 'escort-briefing-title');
    const title = doc.createElement('h2');
    title.id = 'escort-briefing-title';
    title.textContent = 'Mission ' + mission + '. ' + escortMission.title + '.';
    briefing.append(title);
    for (const text of [
      escortMission.briefing,
      'Build defences on open ground beside the paved trail. Keep the trail clear. So the convoy can move.',
      'At least one tank must reach the exit alive to complete the mission. If every tank is destroyed. The mission fails.',
    ]) {
      const paragraph = doc.createElement('p');
      paragraph.textContent = text;
      briefing.append(paragraph);
    }
    briefing.append(button('Begin Escort', () => { narrate('stop'); send('escort-briefing'); }));
    briefing.addEventListener('cancel', event => event.preventDefault());
    doc.body.append(briefing);
  }

  function showEscortResult(won) {
    if (escortResult) return;
    escortResult = doc.createElement('div');
    escortResult.id = 'escort-result';
    escortResult.setAttribute('role', 'status');
    escortResult.textContent = won ? (mission === 15 ? 'Campaign Complete' : 'Escort Complete') : 'Escort Failed';
    window.__towersHtml.publishMatchStats?.(snapshot?.gameTime);
    window.BlockNightAndroid?.escortResult?.(session, mission, won);
    const saved = won && window.BlockNightAndroid?.saveEscortWin?.(session, mission);
    if (won) {
      const detail = doc.createElement('p');
      detail.textContent = escortMission.debrief;
      escortResult.append(detail);
      if (!saved) detail.textContent += ' Progress could not be saved.';
      if (saved && mission < 15) {
        const next = button('Next Mission', () => window.BlockNightAndroid?.advanceEscort?.(session, mission));
        escortResult.append(next);
      }
    }
    doc.body.append(escortResult);
    narrate(won ? 'debrief' : 'failed');
    if (!won || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const fireworks = doc.createElement('div');
    fireworks.id = 'escort-fireworks';
    fireworks.setAttribute('aria-hidden', 'true');
    const bursts = [[40, 44, '#ffdc79'], [59, 32, '#82dfff'], [54, 52, '#f8a7e4'],
      [32, 31, '#a4fbbf'], [66, 44, '#ffae68'], [49, 28, '#ffdc79']];
    const viewport = doc.documentElement.clientWidth;
    for (const [index, [left, top, color]] of bursts.entries()) {
      const burst = doc.createElement('div');
      burst.className = 'escort-burst';
      burst.style.cssText = 'left:' + left + '%;top:' + top + '%;color:' + color;
      for (let i = 0; i < 16; i++) {
        const spark = doc.createElement('span');
        spark.className = 'escort-spark';
        const angle = i * Math.PI / 8;
        const radius = Math.min(96, viewport * 0.10) * (i % 2 ? 0.64 : 1);
        spark.style.setProperty('--x', Math.round(Math.cos(angle) * radius) + 'px');
        spark.style.setProperty('--y', Math.round(Math.sin(angle) * radius * 0.8 + 14) + 'px');
        spark.style.setProperty('--delay', (0.5 + index * 0.5) + 's');
        burst.append(spark);
      }
      fireworks.append(burst);
    }
    doc.body.append(fireworks);
    setTimeout(() => fireworks.remove(), 4600);
  }

  function mountEscortRadio() {
    radioBox = doc.createElement('div');
    radioBox.id = 'escort-radio';
    radioBox.hidden = true;
    radioBox.setAttribute('role', 'status');
    radioSpeaker = doc.createElement('strong');
    radioText = doc.createElement('span');
    radioBox.append(radioSpeaker, radioText);
    doc.body.append(radioBox);
    window.addEventListener('pagehide', () => clearTimeout(radioTimer), {once: true});
  }

  function updateEscortRadio(radio, ended) {
    if (ended) {
      clearTimeout(radioTimer);
      radioBox.hidden = true;
      return;
    }
    if (!radio || radio.sequence <= radioSequence) return;
    radioSequence = radio.sequence;
    radioSpeaker.textContent = radio.speaker;
    radioText.textContent = storyStops(radio.text);
    narrate('radio', radioText.textContent);
    radioBox.hidden = false;
    clearTimeout(radioTimer);
    radioTimer = setTimeout(() => { radioBox.hidden = true; }, 5000);
  }

  function renderEscortHud() {
    const {health, prep, leg, legs, enemies, wave, waves, cameraNonce, convoy, total, pace, effectivePace, slowing} = snapshot.escort;
    const phase = snapshot.phase;
    const reading = phase === 'escort-briefing';
    const preparing = phase === 'escort-ready';
    const won = phase === 'escort-won';
    const ended = won || phase === 'escort-lost';
    if (reading && !briefing.open) briefing.showModal();
    if (!reading && briefing.open) briefing.close();
    updateEscortRadio(snapshot.escort.radio, ended);
    if (ended) showEscortResult(won);
    siegeInfo.textContent = 'Convoy ' + convoy.length + '/' + total +
      (ended ? '' : ' · Wave ' + wave + '/' + waves + ' · Route ' + leg + '/' + legs);
    siegeHealth.textContent = 'Lead ' + health + '%';
    siegeMeter.value = health;
    waveButton.textContent = reading ? 'Briefing' : preparing ? 'Start escort · ' + prep + 's'
      : ended ? (won ? 'Exit reached' : 'Escort lost')
      : phase === 'escort-ambush' ? 'Ambush · ' + enemies + ' tanks' : 'Moving';
    waveButton.disabled = !preparing;
    mapButton.disabled = health === 0;
    paceButton.disabled = reading || ended;
    paceButton.setAttribute('aria-pressed', String(pace === 2));
    paceLabel.textContent = 'Convoy ' + pace + '×';
    paceNote.textContent = pace === 2 && effectivePace === 1 && !ended
      ? phase === 'escort-ambush' ? '1× in combat' : phase === 'escort-moving' && slowing ? '1× approaching' : ''
      : '';
    paceNote.hidden = !paceNote.textContent;
    paceButton.setAttribute('aria-label', 'Convoy speed ' + pace + '×' + (paceNote.hidden ? '' : ', ' + paceNote.textContent));
    if (cameraRequest?.nonce === cameraNonce) cameraRequest = null;
    updateEscortCameraButton();
    updateEscortBuildList();
    return ended;
  }

  function escortFollowing() {
    return cameraRequest?.follow ?? snapshot?.escort?.following;
  }

  function mountEscortAmbushMarker() {
    const jump = () => {
      const stop = snapshot.escort.nextAmbush;
      if (stop && stop.number === ambushMarkerNumber) setEscortCamera(false, stop.number);
    };
    ambushArrow = button('', jump);
    ambushArrow.id = 'escort-ambush-arrow';
    ambushDirection = doc.createElement('span');
    ambushDirection.className = 'direction';
    ambushDirection.textContent = '▲';
    ambushDirection.setAttribute('aria-hidden', 'true');
    ambushArrowLabel = doc.createElement('span');
    ambushArrow.append(ambushDirection, ambushArrowLabel);
    ambushPin = doc.createElement('div');
    ambushPin.id = 'escort-ambush-pin';
    ambushPinLabel = button('', jump);
    ambushPin.append(ambushPinLabel);
    ambushArrow.hidden = ambushPin.hidden = true;
    doc.body.append(ambushArrow, ambushPin);
    function draw(time) {
      renderEscortAmbushMarker(time);
      ambushMarkerFrame = requestAnimationFrame(draw);
    }
    ambushMarkerFrame = requestAnimationFrame(draw);
    const stop = () => {
      cancelAnimationFrame(ambushMarkerFrame);
      ambushArrow.hidden = ambushPin.hidden = true;
    };
    window.addEventListener('pagehide', stop, {once: true});
    window.addEventListener('warzone-battle-ended', stop, {once: true});
  }

  function ambushClipPoint(matrix, x, y, height) {
    return [0, 1, 2, 3].map(row =>
      matrix[row] * x + matrix[row + 4] * height - matrix[row + 8] * y + matrix[row + 12]);
  }

  function renderEscortAmbushMarker(time) {
    const stop = snapshot.escort.nextAmbush;
    if (!stop || window.__warzoneIntelligence?.isOpen()) {
      ambushArrow.hidden = ambushPin.hidden = true;
      return;
    }
    if (stop.number !== ambushMarkerNumber) {
      ambushMarkerNumber = stop.number;
      ambushGroundHeight = undefined;
      ambushHeightRetry = 0;
      ambushArrowLabel.textContent = 'Ambush ' + stop.number;
      ambushPinLabel.textContent = 'Ambush ' + stop.number + ' · Convoy stop';
      ambushArrow.setAttribute('aria-label', 'Jump to ambush ' + stop.number);
      ambushPinLabel.setAttribute('aria-label', 'Jump to ambush ' + stop.number);
      ambushArrow.title = 'Jump to the convoy’s next stop';
    }
    const terrain = window.WarzoneTerrain;
    const view = terrain?.view();
    if (!view) return;
    const frame = doc === document ? null : doc.getElementById('warzone-game-frame')?.getBoundingClientRect();
    const left = view.left + (frame?.left ?? 0), top = view.top + (frame?.top ?? 0);
    const x = stop.x * 128 + 64, y = stop.y * 128 + 64;
    let [clipX, clipY, clipZ, w] = ambushClipPoint(view.matrix, x, y, ambushGroundHeight ?? 128);
    const inView = () => w > 0 && Math.abs(clipZ) <= w && Math.abs(clipX) < w && Math.abs(clipY) < w;
    if (inView() && ambushGroundHeight == null && time >= ambushHeightRetry) {
      ambushHeightRetry = time + 400;
      const height = terrain.heightAt(x, y);
      if (Number.isFinite(height)) {
        ambushGroundHeight = height;
        [clipX, clipY, clipZ, w] = ambushClipPoint(view.matrix, x, y, height);
      }
    }
    const viewX = (1 + clipX / w) * view.width / 2, viewY = (1 - clipY / w) * view.height / 2;
    const rightInset = picker.hidden ? 68 : Math.min(view.width * .44, escortListOpen ? 442 : 180);
    const visible = ambushGroundHeight != null && inView() &&
      viewX >= 70 && viewX <= view.width - rightInset && viewY >= 44 && viewY <= view.height - 25;
    ambushPin.hidden = !visible;
    ambushArrow.hidden = visible;
    if (visible) {
      ambushPin.style.left = Math.round(left + viewX) + 'px';
      ambushPin.style.top = Math.round(top + viewY) + 'px';
      return;
    }
    const minX = 68, maxX = Math.max(minX + 12, view.width - rightInset);
    const minY = 26, maxY = Math.max(minY + 12, view.height - 58);
    const originX = Math.max(minX, Math.min(maxX, view.width / 2));
    const originY = Math.max(minY, Math.min(maxY, view.height / 2));
    const dx = clipX * view.width;
    const dy = (w <= 0 ? Math.max(Math.abs(clipY), -w, 1) : -clipY || -1) * view.height;
    const toEdgeX = dx < 0 ? originX - minX : maxX - originX;
    const toEdgeY = dy < 0 ? originY - minY : maxY - originY;
    const scale = Math.min(dx ? toEdgeX / Math.abs(dx) : Infinity, toEdgeY / Math.abs(dy));
    ambushArrow.style.left = Math.round(left + originX + dx * scale) + 'px';
    ambushArrow.style.top = Math.round(top + originY + dy * scale) + 'px';
    ambushDirection.style.transform = 'rotate(' + (Math.atan2(dy, dx) * 180 / Math.PI + 90) + 'deg)';
  }

  function updateEscortCameraButton() {
    mapButton.textContent = escortFollowing() ? 'Free camera' : 'Follow convoy';
  }

  function setEscortCamera(follow, ambush) {
    if (!snapshot?.escort?.health || (!ambush && follow === escortFollowing())) return;
    const fs = (window.LaunchedModule || window.Module)?.FS;
    if (!fs) return;
    const nonce = String(++serial);
    try {
      fs.writeFile(cameraMailbox + '.tmp', JSON.stringify({nonce, follow, ambush}));
      fs.rename(cameraMailbox + '.tmp', cameraMailbox);
      cameraRequest = {nonce, follow};
      updateEscortCameraButton();
    } catch (_) { status.textContent = 'Camera control did not reach the engine. Try again.'; }
  }

  function updateEscortBuildList() {
    const {tier, tierWaves, buildLimit, builds} = snapshot.escort;
    if (tier > escortTierSeen) {
      escortTierSeen = tier;
      escortNewTier = tier;
    }
    rows.hidden = !escortListOpen;
    escortTierButtons.forEach(({control, unlock}, index) => {
      const number = index + 1;
      const available = number <= tier;
      const expanded = String(escortListOpen && index === escortTier);
      control.setAttribute('aria-pressed', expanded);
      control.setAttribute('aria-expanded', expanded);
      control.setAttribute('aria-label', 'Tier ' + number + (available ? '' : ', locked'));
      control.classList.toggle('locked', !available);
      control.classList.toggle('available', available);
      control.classList.toggle('new-tier', number === escortNewTier);
      control.disabled = !available;
      unlock.textContent = available ? (number === escortNewTier ? 'NEW' : '') : tierWaves[index] ? 'W' + tierWaves[index] : 'Locked';
    });
    for (const {item, control, count} of escortStructureButtons) {
      control.disabled = escortTier >= tier || (builds[item.id] || 0) >= buildLimit;
      control.setAttribute('aria-pressed', String(selected?.id === item.id && !control.disabled));
      count.hidden = escortTier >= tier;
      count.textContent = Math.max(0, buildLimit - (builds[item.id] || 0)) + ' left';
    }
  }

  function mountEscortPicker() {
    const style = doc.createElement('link');
    style.rel = 'stylesheet';
    style.href = '/warzone/ui/quick-defence-wheel.css';
    doc.head.append(style);
    const wheel = doc.createElement('div');
    wheel.id = 'quick-towers-wheel';
    wheel.setAttribute('aria-label', 'Defence tiers');
    rows.id = 'quick-towers-structures';
    escortDefences.forEach((_, index) => {
      const control = button('T' + (index + 1), () => {
        const available = index < snapshot.escort.tier;
        if (!available) { status.textContent = escortTierAvailability(index + 1); return; }
        if (index !== escortTier) {
          escortTier = index;
          renderEscortStructures();
        }
        escortListOpen = true;
        if (escortNewTier === index + 1) escortNewTier = 0;
        updateEscortBuildList();
        if (!available) status.textContent = escortTierAvailability(index + 1);
        else if (escortListOpen) status.textContent = 'Choose a defence and tap open ground.';
      });
      control.setAttribute('aria-controls', rows.id);
      const unlock = doc.createElement('small');
      control.append(unlock);
      wheel.append(control);
      escortTierButtons.push({control, unlock});
    });
    picker.append(wheel, rows);
    window.WarzoneUnitPreviews?.mountBuildGrid(rows);
    renderEscortStructures();
  }

  function renderEscortStructures() {
    const structures = escortDefences[escortTier];
    selected = structures[0];
    escortStructureButtons.length = 0;
    const heading = doc.createElement('p');
    heading.className = 'defence-count';
    heading.textContent = 'T' + (escortTier + 1) + ' defences · ' + structures.length;
    rows.replaceChildren(heading);
    rows.scrollTop = 0;
    for (const item of structures) {
      const row = doc.createElement('div');
      row.className = 'defence-row';
      const control = button('', () => {
        selected = item;
        placementArmed = true; ++pickerRevision; picker.hidden = true;
        buildButton.setAttribute('aria-pressed','false');
        updateEscortBuildList();
        status.textContent = item.name + ' · Tap open ground to place.';
      });
      control.className = 'defence-build';
      const image = doc.createElement('span');
      image.className = 'wt-building-preview';
      image.dataset.wzUnitPreview = JSON.stringify({structure:item.id});
      const text = doc.createElement('span'), name = doc.createElement('b'), count = doc.createElement('small');
      name.textContent = item.name;
      text.append(name, count);
      control.append(image, text);
      const info = button('ⓘ', async () => {
        const panel = window.__warzoneIntelligence;
        if (!await panel?.open('R-QuickIntel-' + item.id) && !panel?.isOpen()) {
          status.textContent = panel?.report().lastError || 'The defence report could not open.';
        }
      });
      info.className = 'defence-info';
      const infoImage = doc.createElement('img');infoImage.src='/warzone/ui/icons/info.svg';infoImage.alt='';info.replaceChildren(infoImage);
      info.setAttribute('aria-label', 'About ' + item.name);
      row.append(control, info);
      rows.append(row);
      escortStructureButtons.push({item, control, count});
    }
  }

  function escortTierAvailability(tier) {
    if (tier <= snapshot.escort.tier) return 'T' + tier + ' defences available.';
    const wave = snapshot.escort.tierWaves[tier - 1];
    if (wave) return 'T' + tier + ' unlocks when its enemies appear in wave ' + wave + '.';
    return 'T' + tier + ' stays locked in this mission.';
  }

  function intelligenceDetails(topicId) {
    if (!escort || !snapshot?.escort) return null;
    const id = topicId.slice('R-QuickIntel-'.length);
    const tier = escortDefences.findIndex(group => group.some(item => item.id === id));
    if (tier === -1) return null;
    const item = escortDefences[tier].find(item => item.id === id);
    return {image: '/warzone/' + item.image, availability: escortTierAvailability(tier + 1)};
  }

  function renderSiegeHud() {
    const {wave, waves, health, prep, remaining, defences, walls} = snapshot.siege;
    const preparing = snapshot.phase === 'build';
    const active = snapshot.phase === 'active';
    siegeInfo.textContent = 'Wave ' + wave + '/' + waves;
    siegeSupplies.textContent = defences + ' defences · ' + walls + ' walls';
    siegeHealth.textContent = 'HQ ' + health + '%';
    siegeMeter.value = health;
    const timer = Math.floor(prep / 60) + ':' + String(prep % 60).padStart(2, '0');
    waveButton.textContent = preparing ? 'Start wave · ' + timer
      : active ? remaining + ' tanks left' : snapshot.phase === 'siege-won' ? 'Victory' : 'Defeat';
    waveButton.disabled = !preparing;
    return !active && !preparing;
  }

  function mountFlatPicker() {
    const search = doc.createElement('input');
    search.type = 'search';
    search.placeholder = 'Find a structure';
    search.setAttribute('aria-label', 'Find a structure');
    search.addEventListener('input', refreshList);
    const categories = doc.createElement('select');
    categories.setAttribute('aria-label', 'Structure type');
    for (const name of ['All structures', 'Base buildings', 'Defences', 'Walls and gates', 'Modules']) {
      const option = doc.createElement('option');
      option.textContent = name;
      categories.append(option);
    }
    categories.addEventListener('change', refreshList);
    picker.append(search, categories, rows);
  }

  function mountValleyPicker() {
    picker.classList.add('valley-picker');
    valleyControls = doc.createElement('div');
    valleyControls.id = 'valley-wheel';
    valleyPanel = doc.createElement('section');
    valleyPanel.id = 'valley-build-panel';
    valleyPanel.hidden = true;
    const heading = doc.createElement('header');
    valleyTitle = doc.createElement('h2');
    const close = button('×', () => setValleyCategory(null));
    close.setAttribute('aria-label', 'Close build list');
    heading.append(valleyTitle, close);
    valleyScroll = button('More ↓', () => rows.scrollBy({
      top: rows.scrollTop + rows.clientHeight >= rows.scrollHeight - 2 ? -rows.scrollHeight : rows.clientHeight - 45,
      behavior: 'smooth',
    }));
    valleyScroll.className = 'valley-scroll';
    valleyScroll.hidden = true;
    rows.addEventListener('scroll', updateValleyScroll, {passive: true});
    new ResizeObserver(updateValleyScroll).observe(rows);
    valleyPanel.append(heading, rows, valleyScroll);
    picker.append(valleyControls, valleyPanel);
  }

  function updateValleyScroll() {
    if (!rows.clientHeight) return;
    valleyScroll.hidden = rows.scrollHeight <= rows.clientHeight + 2;
    valleyScroll.textContent = rows.scrollTop + rows.clientHeight >= rows.scrollHeight - 2
      ? 'Back to top ↑' : 'More ↓';
  }

  function setValleyCategory(name) {
    valleyCategory = valleyCategory === name ? null : name;
    selected = null;
    status.textContent = valleyCategory ? 'Choose a structure to place.' : 'Choose a build category on the right.';
    refreshValleyList();
  }

  function preview(path) {
    const image = doc.createElement('img');
    image.src = '/warzone/' + encodeURI(path);
    image.alt = '';
    return image;
  }

  function refreshValleyList() {
    if (!valleyGroups) return;
    if (!valleyControls.childElementCount) {
      for (const [name, group] of Object.entries(valleyGroups)) {
        const control = button(name, () => setValleyCategory(name));
        control.prepend(preview(Object.values(group)[0]));
        control.setAttribute('aria-controls', valleyPanel.id);
        valleyControls.append(control);
      }
    }
    for (const control of valleyControls.children) {
      control.setAttribute('aria-expanded', String(control.textContent === valleyCategory));
    }
    valleyPanel.hidden = !valleyCategory;
    rows.replaceChildren();
    if (!valleyCategory) return;
    valleyTitle.textContent = valleyCategory;
    for (const [id, icon] of Object.entries(valleyGroups[valleyCategory])) {
      const item = buildings.find(building => building.id === id);
      if (!item) continue;
      const entry = button(item.name, () => selectStructure(item, entry));
      entry.setAttribute('aria-pressed', String(selected?.id === id));
      entry.prepend(preview(icon));
      rows.append(entry);
    }
    rows.scrollTop = 0;
    valleyScroll.hidden = true;
    updateValleyScroll();
  }

  function selectStructure(item, entry) {
    selected = item;
    for (const row of rows.children) row.setAttribute('aria-pressed', String(row === entry));
    status.textContent = item.name + ' · Tap the map to place it.';
  }

  function group(type) {
    if (type.endsWith(' MODULE')) return 'Modules';
    if (['DEFENSE', 'FORTRESS', 'LASSAT', 'MISSILE SILO'].includes(type)) return 'Defences';
    if (type === 'WALL' || type === 'GATE') return 'Walls and gates';
    return 'Base buildings';
  }

  function refreshList() {
    if (!rows || escort) return;
    if (valley) {
      refreshValleyList();
      return;
    }
    const query = picker.querySelector('input').value.trim().toLowerCase();
    const filter = picker.querySelector('select').value;
    const entries = buildings.filter(item => (filter === 'All structures' || group(item.type) === filter)
      && item.name.toLowerCase().includes(query));
    const scroll = rows.scrollTop;
    rows.replaceChildren(...entries.map(item => {
      const entry = button(item.name, () => {
        selectStructure(item, entry);
        picker.querySelector('input').blur();
      });
      entry.setAttribute('aria-pressed', String(selected?.id === item.id));
      return entry;
    }));
    if (entries.length === 0) {
      const empty = doc.createElement('div');
      empty.textContent = buildings.length ? 'No matching structures.' : 'Loading structures…';
      rows.append(empty);
    }
    rows.scrollTop = scroll;
  }

  function send(action, payload = {}) {
    const fs = (window.LaunchedModule || window.Module)?.FS;
    if (!fs || !snapshot || pending && Date.now() - pending.sent < 2500) return false;
    const nonce = String(++serial);
    try {
      fs.writeFile(mailbox + '.tmp', JSON.stringify({nonce, action, ...payload}));
      fs.rename(mailbox + '.tmp', mailbox);
      pending = {nonce, sent: Date.now(), action, revision:pickerRevision,
        before:escort&&action==='place'?snapshot.escort.builds[payload.structure]||0:0,structure:payload.structure};
      return true;
    } catch (_) { status.textContent = 'That order could not reach the engine. Try again.'; return false; }
  }

  function place(x, y) {
    if (!snapshot) return false;
    if ((escort?!placementArmed:picker.hidden) || !selected || snapshot.mapView || buildButton.disabled) return true;
    if (escort) {
      if (!escortListOpen || escortTier >= snapshot.escort.tier || window.__warzoneIntelligence?.isOpen()) return true;
      if ((snapshot.escort.builds[selected.id] || 0) >= snapshot.escort.buildLimit) {
        status.textContent = selected.name + ' · No builds left.';
        return true;
      }
    }
    const point = window.WarzoneTerrain?.pick(x, y);
    if (point) send('place', {structure: selected.id, x: point.x, y: point.y});
    else status.textContent = 'Tap visible ground to place ' + selected.name + '.';
    return true;
  }

  function accept(value) {
    if (!value || value.session !== session || (escort && value.level !== mission) || value.width !== 400 || value.height !== 400 ||
      value.gameTime === snapshot?.gameTime && value.nonce === snapshot?.nonce) return;
    const mapChanged = snapshot && snapshot.mapView !== value.mapView;
    const messageChanged = !snapshot || value.nonce !== snapshot.nonce || value.message !== snapshot.message;
    snapshot = value;
    mount();
    if (messageChanged) status.textContent = value.message;
    if (!escort) {
      mapButton.textContent = value.mapView ? 'Build view' : 'Map view';
      mapButton.setAttribute('aria-pressed', String(value.mapView));
    }
    const trialEnded = escort ? renderEscortHud() : siege && renderSiegeHud();
    buildButton.disabled = value.mapView || trialEnded || value.phase === 'escort-briefing';
    mapAreas.hidden = !value.mapView;
    if (mapChanged || trialEnded) picker.hidden = value.mapView || trialEnded;
    buildButton.setAttribute('aria-pressed', String(!picker.hidden));
    if (pending?.nonce === value.nonce) {
      if(escort&&pending.action==='place'&&placementArmed&&pending.revision===pickerRevision
        &&!value.mapView&&!trialEnded&&(value.escort.builds[pending.structure]||0)>pending.before){
        placementArmed=false;picker.hidden=false;escortListOpen=true;
        buildButton.setAttribute('aria-pressed','true');updateEscortBuildList();
      }
      pending = null;
      if (value.placement && !siege && !escort) {
        const {structure, x, y} = value.placement;
        layout.push({structure, x, y});
        try { localStorage.setItem(saveKey, JSON.stringify(layout)); }
        catch (_) { status.textContent += ' Layout could not be saved.'; }
      }
    }
  }

  function observeLine(line) {
    const marker = line.indexOf('BNQUICK-START:');
    if (marker >= 0) {
      try {
        const state = JSON.parse(line.slice(marker + 'BNQUICK-START:'.length));
        if (state.session !== session) return;
        startup = state.message;
        startupFailed = Boolean(state.failed);
      } catch (_) { /* Wait for the next complete engine line. */ }
    } else if (line.startsWith('BNQUICK:')) window.__towersHtml.nativeOutput(line);
  }

  function pollNativeLog() {
    const module = window.LaunchedModule || window.Module;
    const fs = module?.FS;
    if (!fs?.open) return;
    const dir = (module.WZVAL_configDirPath || '/warzone2100') + '/logs';
    try {
      for (const name of fs.readdir(dir)) {
        if (!name.endsWith('.log')) continue;
        const path = dir + '/' + name, size = fs.stat(path).size;
        let stream = logs.get(path);
        if (!stream || stream.offset > size) {
          stream = {offset: Math.max(0, size - 32768), partial: '', decoder: new TextDecoder()};
          logs.set(path, stream);
        }
        if (size === stream.offset) continue;
        const buffer = new Uint8Array(Math.min(size - stream.offset, 65536));
        const fd = fs.open(path, 'r');
        let count;
        try { count = fs.read(fd, buffer, 0, buffer.length, stream.offset); }
        finally { fs.close(fd); }
        stream.offset += count;
        const lines = (stream.partial + stream.decoder.decode(buffer.subarray(0, count), {stream: true})).split(/\r?\n/);
        stream.partial = lines.pop();
        for (const line of lines) observeLine(line);
      }
    } catch (_) { /* The native log directory is created during startup. */ }
  }

  const clock = setInterval(pollNativeLog, 250);
  window.addEventListener('blocknight-engine-output', event => observeLine(String(event.detail?.text || '')));
  window.addEventListener('pagehide', () => clearInterval(clock), {once: true});
  window.addEventListener('warzone-battle-ended', () => clearInterval(clock), {once: true});
  function radarBounds() {
    const viewport = document.getElementById('canvas')?.getBoundingClientRect();
    if (!snapshot?.mapView || !viewport?.width || !viewport.height) return null;
    const right = viewport.right - 25, bottom = viewport.bottom - 25;
    return {left: right - snapshot.width * radarZoom / 16,
      top: bottom - snapshot.height * radarZoom / 16, right, bottom, viewport};
  }
  function commandWheelControls() {
    const ready = Boolean(escort && snapshot && header && !startupFailed &&
      !window.__towersHtml?.isEnded() && !['escort-briefing','escort-won','escort-lost'].includes(snapshot.phase));
    return {
      build:{enabled:ready && !buildButton?.disabled, active:Boolean(picker && !picker.hidden && escortListOpen)},
      follow:{enabled:ready && !mapButton?.disabled, active:Boolean(escortFollowing()), label:mapButton?.textContent || 'Follow convoy'},
      speed:{enabled:ready && !paceButton?.disabled && !pending, active:snapshot?.escort?.pace === 2,
        label:paceLabel?.textContent || 'Convoy speed', detail:paceNote?.hidden ? '' : paceNote?.textContent},
      start:{enabled:ready && !waveButton?.disabled && !pending, label:waveButton?.textContent || 'Start escort'},
      intelligence:{enabled:ready && Boolean(selected && intelligenceDetails('R-QuickIntel-' + selected.id))}
    };
  }
  function commandWheelAction(key) {
    if (!commandWheelControls()[key]?.enabled) return false;
    if (key === 'build') {
      placementArmed=false; ++pickerRevision;
      picker.hidden = false;
      escortListOpen = true;
      buildButton.setAttribute('aria-pressed','true');
      updateEscortBuildList();
      status.textContent = escortTierAvailability(escortTier + 1);
      return true;
    }
    if (key === 'intelligence') return window.__warzoneIntelligence?.open('R-QuickIntel-' + selected.id) || false;
    const control = {follow:mapButton, speed:paceButton, start:waveButton}[key];
    if (!control) return false;
    control.click();
    return true;
  }
  function closeCommandWheelBuild() {
    if (!escort || !picker || picker.hidden&&!placementArmed) return false;
    placementArmed=false; ++pickerRevision;
    picker.hidden = true;
    buildButton.setAttribute('aria-pressed', 'false');
    return true;
  }
  window.QuickTowers = {accept, place, radarZoom, radarBounds, escort, intelligenceDetails,
    commandWheelControls, commandWheelAction, closeCommandWheelBuild,
    takeCamera: () => { if (escortFollowing()) setEscortCamera(false); },
    report: () => ({snapshot, startup, startupFailed, placementArmed, selectedStructure:selected?.id})};
})();
