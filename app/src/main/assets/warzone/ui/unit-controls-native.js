/* Player-private manufacturing controls, using the existing native cancellation API. */
function wtuc_pruneLostFactories(factories) {
    const live = new Set(factories.map(factory => String(factory.id)));
    for (const records of [wtcmd_production, wtcmd_factoryActive]) {
        for (const id of Object.keys(records)) {
            if (!live.has(id)) delete records[id];
        }
    }
}

function wtuc_cancelProduction(command) {
    const key = command.action === "cancel-recipe-production" ? command.recipeKey : null;
    if (key !== null && (typeof key !== "string" || key.length > 2048)) {
        wtcmd_answer(command, false, "production-changed"); return;
    }
    const results = [];
    enumStruct(selectedPlayer).filter(function(f) {
        return f.player === selectedPlayer && f.status === BUILT
            && [FACTORY,CYBORG_FACTORY,VTOL_FACTORY].indexOf(f.stattype) >= 0;
    }).forEach(function(factory) {
        const id = String(factory.id), active = wtcmd_factoryActive[id], current = wtcmd_currentProduction(factory);
        const matches = function(d) { return !!d && (key === null || wtcmd_productionDesignKey(Array.isArray(d.turrets)?d:wtcmd_templateParts(d)) === key); };
        const jobs = wtcmd_production[id] || [], policy = wtcmd_productionRepeats[id];
        const cancelCurrent = (key === null && !structureIdle(factory)) || matches(current);
        const cancelRepeat = policy && matches(policy.design);
        const removed = jobs.filter(function(j) { return matches(j.design); });
        if (!cancelCurrent && !cancelRepeat && !removed.length) return;
        // Validate and cancel the native subject before removing its FIFO/repeat plan.
        if (cancelCurrent) {
            const observation = wtcmd_productionObservation(factory,current,active);
            const identity = String(observation.progress.currentId || "").split(":").map(Number);
            if (!observation.queueKnown || !observation.progress.available || identity.length !== 3 || identity[0] !== factory.id
                || identity.some(function(n) { return !Number.isInteger(n) || n < 0 || n > 4294967295; })
                || typeof towersCancelProduction !== "function" || !towersCancelProduction(identity[0],identity[1],identity[2])) {
                results.push({factoryId:factory.id,ok:false}); return;
            }
            if (active) active.status = "cancelled";
            delete wtcmd_factoryActive[id];
        }
        if (cancelRepeat) wtcmd_setProductionRepeatPlan(factory,null,false);
        wtcmd_production[id] = jobs.filter(function(j) { return !matches(j.design); });
        results.push({factoryId:factory.id,ok:true,currentCancelled:cancelCurrent,waitingCancelled:removed.length});
    });
    const ok = results.every(function(r) { return r.ok; });
    wtcmd_answer(command,ok,ok?"production-stopped":"production-unavailable",{factories:results});
}
