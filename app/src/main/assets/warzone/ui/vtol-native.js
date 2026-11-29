/* Local player interface only. Orders use Warzone's normal synchronized API. */
var wtvtol_context = "vtol141:" + String(Date.now());
function wtvtol_aircraft(d) {
    return d.player === selectedPlayer && d.isVTOL === true
        && d.droidType !== DROID_TRANSPORTER
        && (typeof DROID_SUPERTRANSPORTER === "undefined" || d.droidType !== DROID_SUPERTRANSPORTER);
}
function wtvtol_state() {
    const aircraft = enumDroid(selectedPlayer, DROID_ANY).filter(wtvtol_aircraft);
    const factories = enumStruct(selectedPlayer, VTOL_FACTORY);
    const pads = enumStruct(selectedPlayer, REARM_PAD).filter(function(s) { return s.status === BUILT; });
    return { context:wtvtol_context + ":" + selectedPlayer, player:selectedPlayer,
        factoryLimit:getStructureLimit("A0VTolFactory1", selectedPlayer),
        propulsionAvailable:componentAvailable("V-Tol"),
        factoryAvailable:isStructureAvailable("A0VTolFactory1", selectedPlayer),
        factories:factories.filter(function(s) { return s.status === BUILT; }).map(function(s) { return s.id; }),
        pads:pads.map(function(s) { return s.id; }),
        aircraft:aircraft.map(function(d) { return { id:d.id, selected:!!d.selected,
            x:d.x, y:d.y, order:d.order, action:d.action,
            armed:d.weapons && d.weapons.length ? d.weapons[0].armed : null }; }) };
}
var wtvtol_originalSnapshot = wtcmd_snapshot;
wtcmd_snapshot = function() {
    const state = wtvtol_originalSnapshot();
    state.vtol = wtvtol_state();
    return state;
};
// VTOL factories have the same body-capacity/module check as native buildDroid.
// The old HTML adapter applied it only to vehicle factories.
var wtvtol_originalFactoryAllows = wtcmd_factoryAllows;
wtcmd_factoryAllows = function(design, factory) {
    if (!wtvtol_originalFactoryAllows(design, factory)) return false;
    if (factory.stattype !== VTOL_FACTORY) return true;
    const body = wtcmd_native[design.body];
    const size = body && body.value.Size;
    return typeof size !== "number" || size > 2 || size <= Number(factory.modules || 0);
};

// Component research alone does not mean this match permits aircraft production.
var wtvtol_originalValidateDesign = wtcmd_validateDesign;
wtcmd_validateDesign = function(request, requireHQ) {
    const propulsion = request && wtcmd_components[request.propulsion];
    const flying = request && (/v-tol/i.test(request.propulsion || "")
        || propulsion && propulsion.propulsionType === "Lift");
    if (flying && getStructureLimit("A0VTolFactory1", selectedPlayer) === 0
        && !enumStruct(selectedPlayer, VTOL_FACTORY).length) return { error:"vtol-disabled" };
    return wtvtol_originalValidateDesign(request, requireHQ);
};
