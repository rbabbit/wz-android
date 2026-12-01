  // Read-only native values follow the same fields/calculation as ResearchStatsButton::getTip.
  let details = null, detailsModule = null, detailsPending = null, detailsSerial = 0;
  let guidePromise = null, infoFocus = null;
  function detailLines(topic) {
    const data = details?.player === state.catalogPlayer ? details.topics?.[topic.id] : null;
    const lab = state.engineLabs[state.activeLab], rate = details?.labs?.[String(lab?.id)]?.rate;
    const group = data ? data.category ? `(${data.category} ${data.stage}/${data.stages})` : '' : 'Research details unavailable';
    const seconds = data && rate > 0 ? Math.floor(Math.max(0, data.points - data.currentPoints) / rate) : null;
    const time = seconds === null ? '' : ` (${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')})`;
    return [group, `Cost: ${data?.power ?? topic.power ?? '—'}${time}`];
  }
  function pollDetails() {
    if (!state.open || !Number.isInteger(state.catalogPlayer)) return;
    const module = window.LaunchedModule || window.Module;
    if (!module?.FS) return;
    if (detailsModule !== module || details?.player !== state.catalogPlayer) {
      details = null; detailsPending = null; detailsModule = module;
    }
    if (detailsPending) {
      try {
        const value = JSON.parse(module.FS.readFile('/tmp/wz-research-details.json', {encoding:'utf8'}));
        if (value.nonce === detailsPending.nonce && value.player === state.catalogPlayer) {
          const changed = JSON.stringify([details?.topics, details?.labs]) !== JSON.stringify([value.topics, value.labs]);
          details = value; detailsPending = null;
          if (changed) renderAll();
        }
      } catch (_) {}
      if (detailsPending && performance.now() - detailsPending.at < 5000) return;
    }
    const nonce = `research-details-${Date.now()}-${++detailsSerial}`;
    try {
      module.FS.writeFile('/tmp/wz-research-details-request.json.tmp', JSON.stringify({nonce, player:state.catalogPlayer}));
      module.FS.rename('/tmp/wz-research-details-request.json.tmp', '/tmp/wz-research-details-request.json');
      detailsPending = {nonce, at:performance.now()};
    } catch (_) { detailsPending = null; }
  }
  const detailsTimer = setInterval(pollDetails, 650);
  window.addEventListener('pagehide', () => clearInterval(detailsTimer), {once:true});
  function loadResearchGuide() {
    if (window.WarzoneGuideResearchData) return Promise.resolve(window.WarzoneGuideResearchData);
    if (!guidePromise) guidePromise = new Promise((resolve, reject) => {
      const script = document.createElement('script'); script.src = '/guide/research-data.js';
      script.onload = () => resolve(window.WarzoneGuideResearchData);
      script.onerror = () => { script.remove(); guidePromise = null; reject(Error('Guide unavailable')); };
      document.head.appendChild(script);
    });
    return guidePromise;
  }
  function closeInfo() {
    const popup = document.querySelector('.bn-research-info');
    if (!popup) return false;
    popup.remove();
    if (infoFocus?.isConnected) infoFocus.focus({preventScroll:true});
    else document.querySelector(`[data-info-topic="${CSS.escape(infoFocus?.dataset?.infoTopic || '')}"]`)?.focus({preventScroll:true});
    return true;
  }
  async function showInfo(id, source) {
    closeInfo(); infoFocus = source;
    const shell = document.getElementById('blocknight-research-shell'); if (!shell) return;
    const popup = document.createElement('dialog'); popup.className = 'bn-research-info';
    popup.setAttribute('aria-labelledby','bn-research-info-title');
    popup.innerHTML = '<header><strong id="bn-research-info-title"></strong><button type="button" aria-label="Close research information">×</button></header><article><p>Loading bundled guide…</p></article>';
    popup.querySelector('strong').textContent = knownTopic(id)?.name || id;
    popup.querySelector('button').onclick = closeInfo;
    popup.addEventListener('cancel', event => { event.preventDefault(); closeInfo(); });
    shell.appendChild(popup); popup.showModal(); popup.querySelector('button').focus();
    const article = popup.querySelector('article');
    try {
      const guide = await loadResearchGuide(); if (!popup.isConnected) return;
      const mode = campaign ? 'campaign' : ['ffa','challenge'].includes(window.__warzoneFfaConfig?.mode) ? 'ffa' : 'towers';
      const topics = guide?.catalogues?.[mode] || [], entry = topics.find(topic => topic.id === id);
      article.replaceChildren();
      const node = (tag, text, parent = article) => { const e = document.createElement(tag); e.textContent = text; parent.appendChild(e); return e; };
      if (!entry) { node('p','No bundled guide entry is available for this technology.'); return; }
      const name = value => typeof value === 'string' ? knownTopic(value)?.name || topics.find(topic => topic.id === value)?.name || guide.components?.[mode]?.[value]?.name || value : value.name || value.id;
      const list = (title, values, empty) => {
        node('h2',title);
        if (!values.length) node('p',empty);
        else { const ul = node('ul',''); values.forEach(value => node('li',value,ul)); }
      };
      list('Effects and unlocks', [...(entry.unlocks || []).map(name), ...(entry.effects || []).map(effect => typeof effect === 'string' ? effect : effect.description || effect.text || 'Effect description unavailable.')], 'No effect description is recorded in the bundled guide.');
      list('Requires all', (entry.requiresAll || []).map(name), 'No earlier research topic is listed.');
      if (entry.requiredStructures?.length) list('Required structures',entry.requiredStructures.map(name),'');
      list('Leads to', (entry.requiredBy || []).map(name), 'No further topic is listed.');
      if (entry.campaignGate) node('p',entry.campaignGate);
      node('p', 'Bundled Warzone guide · base research data. The current game and mission determine availability and applied values.');
    } catch (_) { article.textContent = 'The bundled guide could not be loaded. Close this panel and try again.'; }
  }
