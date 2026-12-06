/* HTML interface transport and per-battle Android lifecycle. */
(() => {
  'use strict';
  if (window.__towersHtml) return;
  const campaign = window.__warzoneCampaignMode === true || new URLSearchParams(location.search).get('mode') === 'campaign';
  const ffa = window.__warzoneFfaConfig?.mode === 'ffa' && Object.isFrozen(window.__warzoneFfaConfig);
  const challenge = window.__warzoneFfaConfig?.mode === 'challenge' && Object.isFrozen(window.__warzoneFfaConfig);
  const session = new URLSearchParams(location.search).get('battle_session') || window.__towersHtmlSession || '';
  const quick = new URLSearchParams(location.search).get('mode') === 'quick-towers';
  const config=window.__warzoneDuelConfig;
  const survival=window.__warzoneSurvivalConfig?.mode==='survival'&&Object.isFrozen(window.__warzoneSurvivalConfig);
  const duel=config?.mode==='duel'&&Object.isFrozen(config),mode=quick?'quick-towers':challenge?'challenge':ffa?'ffa':campaign?'campaign':duel?'duel':survival?'survival':'tower-defense';
  let result = '', phase = 'loading', exitReason = '', menuRequested = false;
  const matchBridge = window.BlockNightAndroid;
  const nativeLog = (ffa || challenge || duel) && typeof matchBridge?.matchStats === 'function';
  const ffaConfig = window.__warzoneFfaConfig;
  // Downloaded maps and Crystal share the FFA launcher, but retain their
  // existing capture path until their own terminal sources are verified.
  const terminalFfa = nativeLog && ffa && typeof ffaConfig.map === 'string'
    && ffaConfig.map !== 'crystal-skirmish' && !ffaConfig.map.startsWith('download-');
  const startedAt = Date.now();
  const researchId = /^R-[A-Za-z0-9_.-]{1,95}$/;
  const ownResearch = new Map();
  let observedWave = null;
  let ffaContext = null, capturePending = false;
  let ffaCapture = {status:'not-requested', attempts:0};
  const nativeCounters = {unitKills:'kills', unitsLost:'droidsLost',
    structuresDestroyed:'structureKills', structuresLost:'structuresLost', unitsBuilt:'droidsBuilt',
    structuresBuilt:'structuresBuilt'};
  if (nativeLog) {
    const construct = window.constructWZModuleConfig;
    if (typeof construct === 'function') {
      window.constructWZModuleConfig = function (...args) {
        const config = construct.apply(this, args);
        config.arguments.push('--gamelog-output=log', '--gamelog-outputkey=playerindex',
          '--gamelog-outputnaming=default', '--gamelog-frameinterval=0');
        return config;
      };
    }
  }

  function validSlot(value) { return Number.isInteger(value) && value >= 0 && value < 16; }
  function validGameTime(value) { return Number.isSafeInteger(value) && value >= 0 && value <= 604800000; }
  function statCount(value) { return Number.isSafeInteger(value) && value >= 0 && value <= 1000000; }
  function observeResearch(text) {
    const marker = 'BNTECHDONE:', start = text.indexOf(marker);
    if (phase !== 'playing' && !(terminalFfa && capturePending) || start < 0 || text.length - start > 4096) return;
    try {
      const topic = JSON.parse(text.slice(start + marker.length));
      if (!validSlot(topic.player) || typeof topic.id !== 'string' || !researchId.test(topic.id)
          || !validGameTime(topic.gameTime)) return;
      if (terminalFfa && (topic.gameTime > (observedWave?.gameTime ?? 0) + 2000
          || !ffaContext || topic.gameTime < ffaContext.firstClock)) return;
      let seen = ownResearch.get(topic.player);
      if (!seen) ownResearch.set(topic.player, seen = new Set());
      if (seen.size < 2048) seen.add(topic.id);
    } catch (_) { /* The optional packet may arrive incomplete. */ }
  }

  function validFfaWave(wave) {
    return wave?.mode === 'ffa' && wave.map === ffaConfig.map && wave.nativeLevel === ffaConfig.level
      && wave.maxPlayers === ffaConfig.players && validSlot(wave.player)
      && typeof wave.session === 'string' && wave.session.length > 0 && wave.session.length <= 256
      && validGameTime(wave.gameTime) && Array.isArray(wave.players)
      && ['active','victory','defeated'].includes(wave.phase);
  }
  function rememberFfa(wave) {
    if (!terminalFfa || !validFfaWave(wave)) return;
    const module = window.LaunchedModule || window.Module;
    if (!ffaContext || ffaContext.nativeSession !== wave.session || wave.gameTime < ffaContext.lastClock
        || ffaContext.module && ffaContext.module !== module) {
      // A reload/rollback begins a new observation baseline. Never union topic
      // observations from an abandoned native session or save branch.
      ownResearch.clear();
      const baselines = new Map();
      if (wave.phase === 'active') for (const row of wave.players) {
        if (!validSlot(row?.player) || !Array.isArray(row.researchCompleted)) continue;
        const ids = new Set(row.researchCompleted.filter(value => typeof value === 'string' && researchId.test(value)));
        if (ids.size === row.researchCompleted.length && ids.size === row.researchCompletedCount)
          baselines.set(row.player, [...ids]);
      }
      ffaContext = {nativeSession:wave.session, module, fs:module?.FS, baselines,
        firstClock:wave.gameTime, lastClock:wave.gameTime, localSlot:wave.player, target:null};
    }
    if (!ffaContext.module && module) { ffaContext.module = module; ffaContext.fs = module.FS; }
    ffaContext.lastClock = wave.gameTime;
    pinFfaLog(ffaContext);
  }
  function pinFfaLog(context) {
    if (context.target) return;
    try {
      const directory = (context.module?.WZVAL_configDirPath || window.wz_js_get_config_dir_path?.()) + '/logs';
      const candidates = context.fs.readdir(directory).map(name => {
        const match = /^gamelog_(\d+)\.log$/.exec(name);
        return match ? {path:directory + '/' + name, timestamp:Number(match[1])} : null;
      }).filter(log => log && Number.isSafeInteger(log.timestamp)
        && log.timestamp >= startedAt - 5000 && log.timestamp <= Date.now() + 5000);
      // Multiple fresh files are ambiguous; do not choose whichever looks newest.
      if (candidates.length === 1) context.target = candidates[0];
    } catch (_) { /* The native log may not have been created yet. */ }
  }
  function readFfaTerminal(context, wave) {
    if (!validFfaWave(wave) || context !== ffaContext || context.nativeSession !== wave.session
        || window.__warzoneFfaConfig !== ffaConfig || context.localSlot !== wave.player
        || context.module !== (window.LaunchedModule || window.Module) || context.fs !== context.module?.FS)
      return {reason:'session-changed'};
    pinFfaLog(context);
    if (!context.target) return {reason:'native-log-unavailable-or-ambiguous'};
    try {
      const fs = context.fs, target = context.target, size = fs.stat(target.path).size;
      if (!Number.isSafeInteger(size) || size > 2 * 1024 * 1024) return {reason:'native-log-size'};
      const text = fs.readFile(target.path, {encoding:'utf8'}), marker = '__REPORTextended__';
      const start = text.lastIndexOf(marker), end = text.indexOf('__ENDREPORTextended__', start + marker.length);
      if (start < 0 || end < 0) return {reason:'terminal-report-pending'};
      const report = JSON.parse(text.slice(start + marker.length, end)), game = report.game;
      if (!game || game.cheated !== false || game.startDate !== target.timestamp
          || !Number.isSafeInteger(report.endDate) || report.endDate < game.startDate
          || report.endDate > Date.now() + 5000 || game.timeGameEnd !== report.gameTime
          || !validGameTime(report.gameTime) || Math.abs(report.gameTime - wave.gameTime) > 2000)
        return {reason:'terminal-clock-or-provenance-mismatch'};
      if (game.maxPlayers !== ffaConfig.players || ![ffaConfig.level, ffaConfig.mapName].filter(Boolean).includes(game.mapName))
        return {reason:'terminal-map-or-players-mismatch'};
      if (!Array.isArray(report.playerData)) return {reason:'terminal-participants-missing'};
      const expected = wave.players.filter(row => row?.player === wave.player || row?.isAI === true);
      if (expected.length !== ffaConfig.players || new Set(expected.map(row => row.player)).size !== expected.length
          || report.playerData.length !== expected.length) return {reason:'terminal-participants-mismatch'};
      for (const player of expected) {
        const rows = report.playerData.filter(row => row?.index === player.player);
        if (!validSlot(player.player) || rows.length !== 1
            || Object.values(nativeCounters).some(key => !statCount(rows[0][key])))
          return {reason:'terminal-counters-incomplete'};
      }
      const local = report.playerData.find(row => row.index === wave.player);
      if (['winner','loser'].includes(local?.usertype)
          && local.usertype !== (wave.phase === 'victory' ? 'winner' : 'loser'))
        return {reason:'terminal-verdict-mismatch'};
      return {report};
    } catch (_) { return {reason:'terminal-report-not-readable'}; }
  }
  function captureFfaTerminal(wave, notify) {
    const context = ffaContext, began = Date.now();
    capturePending = true;
    ffaCapture = {status:'waiting', attempts:0, gameTime:wave.gameTime,
      source:'native-gamelog', researchProvenance:'completed-topic-state'};
    const probe = () => {
      ffaCapture.attempts++;
      const reading = context ? readFfaTerminal(context, wave) : {reason:'native-session-unavailable'};
      if (reading.report || Date.now() - began >= 1500) {
        const status = reading.report ? 'terminal-native' : 'partial-timeout';
        ffaCapture.status = status;
        if (reading.reason) ffaCapture.reason = reading.reason;
        else delete ffaCapture.reason;
        ffaCapture.waitedMs = Date.now() - began;
        publishMatchStats(wave.gameTime, false, {report:reading.report, status});
        capturePending = false;
        notify();
        return;
      }
      ffaCapture.reason = reading.reason;
      setTimeout(probe, 50);
    };
    // Let the actual gameOverMessage call finish its current native turn, then
    // poll an observable report instead of assuming it exists after 120 ms.
    setTimeout(probe, 0);
  }

  function latestNativeReport(gameTime) {
    if (!nativeLog || !validGameTime(gameTime)) return null;
    const module = window.LaunchedModule || window.Module;
    const fs = module?.FS;
    const directory = (module?.WZVAL_configDirPath || window.wz_js_get_config_dir_path?.()) + '/logs';
    try {
      const matchLogs = fs.readdir(directory).map(name => {
        const match = /^gamelog_(\d+)\.log$/.exec(name);
        return match ? {name, timestamp:Number(match[1])} : null;
      }).filter(log => log && log.timestamp >= startedAt - 5000).sort((a, b) => b.timestamp - a.timestamp);
      const target = matchLogs[0];
      if (!target) return null;
      const path = directory + '/' + target.name;
      if (fs.stat(path).size > 2 * 1024 * 1024) return null;
      const text = fs.readFile(path, {encoding:'utf8'});
      const marker = '__REPORTextended__', start = text.lastIndexOf(marker);
      const end = text.indexOf('__ENDREPORTextended__', start + marker.length);
      if (start < 0 || end < 0) return null;
      const report = JSON.parse(text.slice(start + marker.length, end));
      if (report.game?.cheated === true || report.game?.startDate !== target.timestamp
          || report.game?.timeGameEnd !== report.gameTime || !validGameTime(report.gameTime)
          || Math.abs(report.gameTime - gameTime) > 2000 || !Array.isArray(report.playerData)) return null;
      return report;
    } catch (_) { return null; }
  }

  function researchStats(player, values, observedCount) {
    const unique = new Set();
    for (const value of values || [])
      if (typeof value === 'string' && researchId.test(value)) unique.add(value);
    if (statCount(observedCount)) player.researchCount = Math.max(observedCount, unique.size);
    else if (unique.size) player.researchCount = unique.size;
    if (unique.size || terminalFfa && observedCount === 0)
      player.researchCompleted = terminalFfa ? [...unique] : [...unique].slice(0, 1024);
  }

  function publishMatchStats(gameTime = observedWave?.gameTime, terminal = false, evidence = null) {
    if (!session || typeof matchBridge?.matchStats !== 'function') return;
    try {
      const participants = new Map();
      const localSlot = validSlot(observedWave?.player) ? observedWave.player : 0;
      if ((ffa || challenge) && Array.isArray(observedWave?.players)) {
        for (const row of observedWave.players) {
          if (!validSlot(row?.player) || row.player !== localSlot && row.isAI !== true) continue;
          const player = {slot:row.player, side:row.player === localSlot ? 'local' : 'bot'};
          researchStats(player, Array.isArray(row.researchCompleted) ? row.researchCompleted : [],
            row.researchCompletedCount);
          participants.set(player.slot, player);
        }
      }
      const knownResearch = ownResearch.get(localSlot);
      if (knownResearch?.size && (terminalFfa || !participants.has(localSlot))) {
        const player = participants.get(localSlot) || {slot:localSlot, side:'local'};
        researchStats(player, [...(player.researchCompleted || []), ...knownResearch], player.researchCount);
        participants.set(localSlot, player);
      }
      const report = evidence?.report || terminal && !terminalFfa && latestNativeReport(gameTime);
      if (report) {
        gameTime = report.gameTime;
        for (const row of report.playerData) {
          if (!validSlot(row?.index) || row.index !== localSlot && !row.ai && !participants.has(row.index)) continue;
          const player = participants.get(row.index) || {slot:row.index, side:row.index === localSlot ? 'local' : 'bot'};
          for (const [key, field] of Object.entries(nativeCounters)) {
            if (statCount(row[field])) player[key] = row[field];
          }
          const topics = (Array.isArray(report.researchComplete) ? report.researchComplete : [])
            .filter(event => event?.player === row.index).map(event => event.name);
          topics.push(...(player.researchCompleted || []));
          const nativeCount = statCount(row.researchComplete) ? row.researchComplete : undefined;
          researchStats(player, topics, Math.max(player.researchCount ?? -1, nativeCount ?? -1));
          participants.set(row.index, player);
        }
      }
      const packet = {};
      if (validGameTime(gameTime)) packet.engineSeconds = Math.floor(gameTime / 1000);
      if (terminalFfa) for (const player of participants.values()) {
        const baseline = ffaContext?.baselines.get(player.slot);
        if (baseline && Array.isArray(player.researchCompleted)) {
          const prior = new Set(baseline);
          player.researchBaseline = baseline.slice();
          player.researchBaselineCount = baseline.length;
          player.researchBaselineGameTime = ffaContext.firstClock;
          player.researchDuringMatch = player.researchCompleted.filter(id => !prior.has(id));
          player.researchDuringMatchCount = player.researchDuringMatch.length;
        }
      }
      if (participants.size) packet.participants = [...participants.values()];
      if (packet.engineSeconds === undefined && !packet.participants) return;
      if (terminalFfa && evidence) {
        packet.captureStatus = evidence.status;
        packet.captureSource = report ? 'native-gamelog' : 'native-ffa-snapshot';
        // Includes known/completed topic state and grants; this is not a count
        // of laboratory-earned topics or a percentage of an assumed ruleset.
        packet.researchProvenance = 'completed-topic-state;grants-included;first-active-baseline-difference';
        ffaCapture.source = packet.captureSource;
        ffaCapture.researchProvenance = packet.researchProvenance;
        ffaCapture.gameTime = gameTime;
        ffaCapture.participants = [...participants.values()].map(player => ({
          slot:player.slot, side:player.side,
          ...Object.fromEntries(Object.keys(nativeCounters).filter(key => key in player).map(key => [key,player[key]])),
          ...(player.researchCount !== undefined ? {researchCount:player.researchCount} : {}),
          researchIds:player.researchCompleted?.length ?? 0,
          ...(player.researchBaselineCount !== undefined ? {researchBaselineCount:player.researchBaselineCount,
            researchDuringMatchCount:player.researchDuringMatchCount} : {})}));
      }
      let body = JSON.stringify(packet);
      if (terminalFfa && body.length > 120 * 1024) {
        // Do not silently turn a full topic set into an arbitrary 64-ID sample.
        ffaCapture.status = 'unavailable-oversize';
        ffaCapture.reason = 'bridge-size-limit';
        return;
      }
      if (!terminalFfa && body.length > 110000) {
        for (const player of participants.values())
          if (player.researchCompleted) player.researchCompleted = player.researchCompleted.slice(0, 64);
        body = JSON.stringify(packet);
      }
      matchBridge.matchStats(session, body);
      if (terminalFfa && evidence) ffaCapture.bridgeSubmitted = true;
    } catch (_) {
      if (terminalFfa && evidence) {
        ffaCapture.status = 'unavailable-publish';
        ffaCapture.reason = 'evidence-bridge-failed';
      }
      /* Optional telemetry must never delay an engine transition. */
    }
  }
  function activate(wave) {
    // Only a packet emitted by the running scenario establishes a battle.
    // Pausing stops scenario ticks; absence of a packet is never an exit.
    if (phase === 'ended' || !wave || wave.mode !== mode) return false;
    if(duel&&(!['active','victory','defeated'].includes(wave.phase)||wave.humanBranch!==config.humanBranch||wave.botBranch!==config.botBranch))return false;
    if(survival&&(wave.map!==window.__warzoneSurvivalConfig.map||wave.nativeLevel!==window.__warzoneSurvivalConfig.level||wave.profile!=='survival'||wave.totalRounds!==60))return false;
    if (terminalFfa) rememberFfa(wave);
    if (validGameTime(wave.gameTime)) observedWave = wave;
    // The native simulation clock is used for optional score timing only.
    if (!quick && !campaign && !duel && Number.isFinite(Number(wave.gameTime))) {
      try { window.BlockNightAndroid?.playGamesFrame?.(session, JSON.stringify({mode:wave.mode,gameTime:Number(wave.gameTime)})); } catch (_) {}
    }
    if (!quick && (challenge || !duel && !campaign && !ffa)) {
      const credited = window.BlockNightAndroid?.rewardProgress?.(session, JSON.stringify({
        wave:challenge?0:wave.wave, phase:wave.phase, completedWaves:challenge?[]:wave.completedWaves || [], rewards:wave.rewards || null}));
      if (Number(credited) > 0) window.WarzoneRewards?.waveCredited?.(Number(credited));
    }
    if (phase === 'playing') return true;
    phase = 'playing';
    window.__kalaWarzoneTouch?.setBattleActive?.(true);
    window.parent?.WarzoneHost?.setPlaying?.();
    return true;
  }
  function retire(reason) {
    if (phase === 'ended') return false;
    phase = 'ended'; exitReason = reason;
    // This runs synchronously inside the native log callback, before the
    // engine can paint or accept taps on its stock frontend.
    window.parent?.WarzoneHost?.endBattle?.();
    window.__kalaWarzoneTouch?.setBattleActive?.(false);
    window.__kalaWarzoneTouch?.releaseAll?.(true);
    window.WarzoneBuildDisplay?.reset?.();
    window.dispatchEvent(new CustomEvent('warzone-battle-ended', {detail:{reason}}));
    return true;
  }
  function exit(reason = 'engine-exit') {
    if (!retire(reason)) return;
    result = 'exited';
    publishMatchStats();
    const android = window.BlockNightAndroid;
    const notify = () => android?.battleExited?.(session);
    const module = window.LaunchedModule || window.Module;
    // A return to the native frontend is not a process exit, so explicitly
    // persist ordinary saves/config before allowing the WebView to unload.
    if (quick || reason === 'engine-exit') {
      notify();
      return;
    }
    let completed = false;
    const done = error => {
      if (completed) return;
      completed = true;
      clearTimeout(timer);
      if (error && typeof android?.battleExitStorageFailed === 'function') android.battleExitStorageFailed(session);
      else notify();
    };
    const timer = setTimeout(() => done(Error('Battle storage did not respond.')), 18000);
    try { module?.wzSaveConfigDirToPersistentStore ? module.wzSaveConfigDirToPersistentStore(done) : done(Error('Battle storage is unavailable.')); }
    catch (error) { done(error); }
  }
  function graphicsLost(sessionId = session) {
    if (sessionId !== session || !retire('graphics-lost')) return;
    result = 'exited';
    publishMatchStats();
    window.BlockNightAndroid?.battleGraphicsLost?.(session);
  }
  function consume(name, nonce, revision) {
    const fs = (window.LaunchedModule || window.Module)?.FS;
    if (!fs?.readFile || !fs?.writeFile || !fs?.rename || !nonce && !revision) return;
    const path = (campaign ? '/data/base/script/campaign/mobile/' : '/data/mp/multiplay/script/rules/') + name;
    try {
      const current = JSON.parse(fs.readFile(path, {encoding:'utf8'}));
      if (revision ? current.revision !== revision : current.nonce !== nonce) return;
      const inert = revision ? {revision:'consumed-' + revision, commands:[]} : {nonce:''};
      fs.writeFile(path + '.tmp', JSON.stringify(inert), {encoding:'utf8'});
      fs.rename(path + '.tmp', path);
    } catch (_) { /* Never clear a newer request or remove a polled file. */ }
  }
  function finish(won) {
    // Only the accepted native FFA terminal packet may initiate this capture.
    if (terminalFfa && (!validFfaWave(observedWave)
        || observedWave.phase !== (won ? 'victory' : 'defeated'))) return;
    if((duel||ffa||challenge)&&result)return;
    if (result === 'exited' || result === 'victory' || result === 'defeated' && !won) return;
    result = won ? 'victory' : 'defeated';
    retire(result);
    const notify = () => {
      if (!terminalFfa) publishMatchStats(observedWave?.gameTime, nativeLog);
      if (won) window.BlockNightAndroid?.battleWon?.(session);
      else window.BlockNightAndroid?.battleFinished?.(session);
    };
    // The scenario emits its terminal packet just before the engine writes the
    // optional native report. Retire input first and allow that turn to finish.
    if (terminalFfa) captureFfaTerminal(observedWave, notify);
    else if (nativeLog) setTimeout(notify, 120);
    else notify();
  }
  async function back() {
    if (phase === 'ended') return;
    if (window.WarzoneRewards?.cancelTarget?.()) return;
    if (campaign && window.__warzoneCampaign?.handleBack?.()) return;
    if (!duel && !campaign && window.__warzoneIntelligence?.handleBack?.()) return;
    window.__kalaWarzoneTouch?.cancelFacilityNavigation?.();
    if(!duel&&window.parent?.TowersStatus?.handleBack?.())return;
    const commands = window.__warzoneCommands, tech = window.__blockNightResearch;
    if (tech?.report().open || tech?.report().opening) { tech.close(); return; }
    const help = window.parent.document.getElementById('warzone-towers-help-overlay');
    if (help && !help.hidden) { window.__kalaWarzoneTouch?.closeHelp?.(); return; }
    const state = commands?.report();
    if (state?.buildOpen || state?.placement || state?.nativeMenu === 'build' || state?.exitingBuild) {
      await commands.selectMode();
      return;
    }
    if (window.QuickTowers?.closeCommandWheelBuild?.()) return;
    if (!duel && commands?.handlePanelBack?.()) return;
    if (commands?.isOpen()) { await commands.close(); return; }
    if (state?.nativeMenu) { await commands.closeNative(); return; }
    const cancelledTool = window.__kalaWarzoneTouch?.releaseAll?.(true);
    if (cancelledTool || menuRequested || phase !== 'playing') return;
    const android = window.BlockNightAndroid;
    if (typeof android?.confirmReturnToMainMenu !== 'function') return;
    menuRequested = true;
    try {
      android.confirmReturnToMainMenu(session);
    } catch (error) {
      cancelMainMenuReturn(session);
      window.BlockNightAndroid?.showNotice?.('The main menu could not open. Please try Back again.');
    }
  }
  function cancelMainMenuReturn(expectedSession) {
    if (expectedSession !== session || !menuRequested || phase !== 'playing') return false;
    menuRequested = false;
    window.parent?.WarzoneHost?.restoreBattlefield?.();
    return true;
  }
  function returnToMainMenu(expectedSession) {
    if (expectedSession !== session || !menuRequested || phase !== 'playing') return false;
    menuRequested = false;
    // Retire input immediately, then flush saves before the confirmed WebView
    // unload. Never reveal or send keys into the engine's stock frontend.
    const leave = () => { if (phase !== 'ended') exit('main-menu'); };
    if ((challenge || !duel && !campaign && !ffa) && window.WarzoneRewards?.prepareExit)
      Promise.resolve(window.WarzoneRewards.prepareExit()).then(leave, leave);
    else leave();
    return true;
  }
  function observeNativeOutput(text) {
    observeResearch(text);
    const prefix=quick?'BNQUICK:':ffa||challenge?'BNFFA:':campaign?'BNCAMPAIGN:':duel?'BNDUEL:':'BNWAVE:',marker = text.indexOf(prefix);
    if (marker >= 0) {
      try {
        const wave = JSON.parse(text.slice(marker + prefix.length));
        if (quick && wave.session !== session) return;
        if (ffa || challenge) {
          window.__warzoneFfa?.accept?.(wave);
          return;
        }
        if(!activate(wave))return;
        if(quick)window.QuickTowers?.accept(wave);
        if (!campaign && ['defeated','victory'].includes(wave.phase)) finish(wave.phase === 'victory');
      } catch (_) {}
      return;
    }
    // Official --debug=main transitions, not inferred timeouts or pixel tests.
    if (/\bGAMECODE_QUITGAME\b/.test(text)) exit('quit');
    else if (/Failed to load.*(?:Exiting to main menu|Restarting main menu)|Trying to load Game .* failed!/i.test(text)) exit('load-failed');
  }
  window.addEventListener('blocknight-engine-output', event => {
    observeNativeOutput(String(event?.detail?.text || ''));
  });
  // The official debug callback uses EM_LOG_CONSOLE, which deliberately
  // bypasses Module.print/printErr. Observe its known transition tokens at
  // that boundary without changing the compiled engine or forwarding input.
  for (const method of ['log','warn','error']) {
    const original = console[method];
    console[method] = function (...args) {
      const text = args.map(String).join(' ');
      if (/BNQUICK:|BNWAVE:|BNDUEL:|BNCAMPAIGN:|BNFFA:|BNTECHDONE:|\bGAMECODE_QUITGAME\b|Trying to load Game .* failed!|(?:Exiting|Restarting) main menu/i.test(text)) observeNativeOutput(text);
      return original.apply(this, args);
    };
  }
  window.__towersHtml = {session, consume, activate, finish, exit, back, graphicsLost, cancelMainMenuReturn, returnToMainMenu, publishMatchStats, nativeOutput:observeNativeOutput,
    isActive:()=>phase === 'playing', isEnded:()=>phase === 'ended',
    result:()=>result, report:()=>({phase,result,exitReason,session,menuRequested,mode,
      ...(terminalFfa ? {capture:JSON.parse(JSON.stringify(ffaCapture))} : {})})};
})();
