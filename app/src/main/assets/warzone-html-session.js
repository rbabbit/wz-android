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
  const startedAt = Date.now();
  const researchId = /^R-[A-Za-z0-9_.-]{1,95}$/;
  const ownResearch = new Map();
  let observedWave = null;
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
    if (phase !== 'playing' || start < 0 || text.length - start > 4096) return;
    try {
      const topic = JSON.parse(text.slice(start + marker.length));
      if (!validSlot(topic.player) || typeof topic.id !== 'string' || !researchId.test(topic.id)
          || !validGameTime(topic.gameTime)) return;
      let seen = ownResearch.get(topic.player);
      if (!seen) ownResearch.set(topic.player, seen = new Set());
      if (seen.size < 2048) seen.add(topic.id);
    } catch (_) { /* The optional packet may arrive incomplete. */ }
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
    if (unique.size) player.researchCompleted = [...unique].slice(0, 1024);
  }

  function publishMatchStats(gameTime = observedWave?.gameTime, terminal = false) {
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
      if (knownResearch?.size && !participants.has(localSlot)) {
        const player = {slot:localSlot, side:'local'};
        researchStats(player, knownResearch);
        participants.set(localSlot, player);
      }
      const report = terminal && latestNativeReport(gameTime);
      if (report) {
        gameTime = report.gameTime;
        for (const row of report.playerData) {
          if (!validSlot(row?.index) || row.index !== localSlot && !row.ai && !participants.has(row.index)) continue;
          const player = participants.get(row.index) || {slot:row.index, side:row.index === localSlot ? 'local' : 'bot'};
          for (const [key, field] of Object.entries({unitKills:'kills', unitsLost:'droidsLost',
            structuresDestroyed:'structureKills', structuresLost:'structuresLost', unitsBuilt:'droidsBuilt',
            structuresBuilt:'structuresBuilt'})) {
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
      if (participants.size) packet.participants = [...participants.values()];
      if (packet.engineSeconds === undefined && !packet.participants) return;
      let body = JSON.stringify(packet);
      if (body.length > 110000) {
        for (const player of participants.values())
          if (player.researchCompleted) player.researchCompleted = player.researchCompleted.slice(0, 64);
        body = JSON.stringify(packet);
      }
      matchBridge.matchStats(session, body);
    } catch (_) { /* Optional telemetry must never delay an engine transition. */ }
  }
  function activate(wave) {
    // Only a packet emitted by the running scenario establishes a battle.
    // Pausing stops scenario ticks; absence of a packet is never an exit.
    if (phase === 'ended' || !wave || wave.mode !== mode) return false;
    if(duel&&(!['active','victory','defeated'].includes(wave.phase)||wave.humanBranch!==config.humanBranch||wave.botBranch!==config.botBranch))return false;
    if(survival&&(wave.map!==window.__warzoneSurvivalConfig.map||wave.nativeLevel!==window.__warzoneSurvivalConfig.level||wave.profile!=='survival'||wave.totalRounds!==60))return false;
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
    if((duel||ffa||challenge)&&result)return;
    if (result === 'exited' || result === 'victory' || result === 'defeated' && !won) return;
    result = won ? 'victory' : 'defeated';
    retire(result);
    const notify = () => {
      publishMatchStats(observedWave?.gameTime, nativeLog);
      if (won) window.BlockNightAndroid?.battleWon?.(session);
      else window.BlockNightAndroid?.battleFinished?.(session);
    };
    // The scenario emits its terminal packet just before the engine writes the
    // optional native report. Retire input first and allow that turn to finish.
    if (nativeLog) setTimeout(notify, 120);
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
    result:()=>result, report:()=>({phase,result,exitReason,session,menuRequested,mode})};
})();
