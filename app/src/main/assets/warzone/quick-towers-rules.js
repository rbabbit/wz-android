/* Quick Game runs on the bundled Towers maps. */
namespace("quickTowers_");
// Keep the engine's standard game initialization. Quick Towers owns waves,
// free defence placement and its win/loss state for this launch.
td_eventStartLevel = function () {};
td_eventDestroyed = function () {};
tdspawner_eventStartLevel = function () {};
warzoneTowersWaves_eventStartLevel = function () {};
wtcmd_initialize = function () {};
checkGameOver = function () {};

const quickTowersHuman = 0, quickTowersEnemy = 1;
const quickTowersFirstPrep = 30000, quickTowersNextPrep = 15000;
const quickTowersCommand = 'quick-towers-command.json';
const quickTowersScenario = includeJSON('quick-towers-session.json');
const quickTowersLevel = quickTowersScenario.level;
const quickTowersRounds = quickTowersScenario.rounds;
const quickTowersMapIndex = Math.floor((quickTowersLevel - 1) / 10);
const quickTowersRank = (quickTowersLevel - 1) % 10;
const quickTowersSpawnInterval = 1000 - quickTowersRank * 60;
const quickTowersTech = [
    {wave:1, structures:[
        'GuardTower1', 'PillBox1', 'WallTower01', 'GuardTower2', 'PillBox5',
        'GuardTower4', 'GuardTower6', 'PillBox4', 'WallTower02', 'Emplacement-MortarPit01'
    ], enemies:['scout','twin']},
    {wave:3, structures:[
        'WallTower03', 'WallTower-HPVcannon', 'GuardTower5', 'WallTower06', 'Emplacement-MortarPit02',
        'Emplacement-RotMor', 'Emplacement-MortarPit-Incendiary', 'Tower-Projector', 'Pillbox-RotMG', 'Wall-VulcanCan'
    ], enemies:['cannon','lancer']},
    {wave:5, structures:[
        'WallTower04', 'Emplacement-MRLHvy-pit', 'Emplacement-HvyATrocket', 'PillBox-Cannon6', 'WallTower-TwinAssaultGun',
        'Emplacement-Howitzer105', 'Emplacement-Howitzer-Incendiary', 'Emplacement-PrisLas', 'GuardTower-Rail1', 'Plasmite-flamer-bunker'
    ], enemies:['heavy','mortar','howitzer']},
    {wave:8, structures:[
        'Emplacement-Rail2', 'WallTower-Rail2', 'Emplacement-MdART-pit', 'GuardTower-BeamLas', 'Emplacement-PulseLaser',
        'Emplacement-HeavyPlasmaLauncher', 'Emplacement-ParticleGun', 'GuardTower-ATMiss', 'Emplacement-PlasmaCannon', 'Sys-SpyTower'
    ], enemies:['rail','laser','scourge']}
];
const quickTowersTiers = quickTowersTech.map((tier, index) => ({
    wave:tier.wave,
    structures:index === 1 && quickTowersMapIndex > 0
        ? tier.structures.concat('Emplacement-MRL-pit') : tier.structures
}));

// Use Warzone's starting-research setup, which applies grants locally. In a
// running skirmish, completeResearch sends a debug message the engine rejects.
const quickTowersSetupResearch = setupResearch;
setupResearch = function (player) {
    quickTowersSetupResearch(player);
    if (player !== quickTowersHuman) return;
    for (const tier of quickTowersTiers) {
        for (const structure of tier.structures) {
            completeResearch('R-QuickIntel-' + structure, player);
        }
    }
};

const quickTowersVehicles = {
    scout:['MG scout','Body1REC','wheeled01','MG1Mk1'],
    twin:['Twin-MG scout','Body1REC','HalfTrack','MG2Mk1'],
    cannon:['Light cannon tank','Body1REC','wheeled01','Cannon1Mk1'],
    lancer:['Lancer tank','Body5REC','HalfTrack','Rocket-LtA-T'],
    heavy:['Heavy cannon tank','Body11ABT','tracked01','Cannon375mmMk1'],
    mortar:['Mortar carrier','Body8MBT','HalfTrack','Mortar1Mk1'],
    howitzer:['Howitzer carrier','Body11ABT','tracked01','Howitzer105Mk1'],
    rail:['Railgun tank','Body12SUP','tracked01','RailGun2Mk1'],
    laser:['Pulse laser tank','Body12SUP','tracked01','Laser2PULSEMk1'],
    scourge:['Scourge tank','Body14SUP','tracked01','Missile-A-T'],
    command:['Command tank','Body14SUP','tracked01','RailGun2Mk1'],
    siege:['Siege tank','Body14SUP','tracked01','Howitzer150Mk1'],
    gauss:['Gauss tank','Body14SUP','tracked01','RailGun3Mk1']
};
// A command vehicle closes each map's final wave, following its own escort.
const quickTowersFinales = [
    ['Command escort','command','rail','heavy'],
    ['Artillery convoy','siege','howitzer','scourge'],
    ['Laser spearhead','laser','laser','lancer'],
    ['Missile column','scourge','scourge','mortar'],
    ['Railgun brigade','gauss','rail','cannon'],
    ['Siege column','siege','heavy','rail'],
    ['Armoured convoy','command','heavy','laser'],
    ['Rocket escort','scourge','lancer','rail'],
    ['Gauss assault','gauss','gauss','howitzer'],
    ['Final command','command','gauss','scourge']
];

var quickTowerState = {wave:1, phase:'build', left:0, spawned:0, nextAt:0, prepUntil:0,
    lastNonce:'', message:'', placed:Object.create(null), failures:0, emittedPhase:'', lastEmitAt:0, mapView:false,
    plan:quickTowersWavePlan(1)};
var quickTowersSession = quickTowersScenario.session;

function quickTowersWavePlan(wave) {
    const tier = quickTowersTech.filter(tech => tech.wave <= wave).length;
    const tech = quickTowersTech[tier - 1];
    const count = 3 + wave * 2 + quickTowersMapIndex * 2 + Math.floor(quickTowersRank / 3);
    const finale = quickTowersRank === 9 && wave === quickTowersRounds ? quickTowersFinales[quickTowersMapIndex] : null;
    let groups;
    if (finale) {
        const escorts = Math.ceil((count - 1) * 0.6);
        groups = [{type:finale[1], count:1, veteran:true}, {type:finale[2], count:escorts},
            {type:finale[3], count:count - 1 - escorts}];
    } else if (quickTowersMapIndex === 0 && wave === 1) {
        groups = [{type:'scout', count:count}];
    } else {
        const first = (quickTowersMapIndex + wave - tech.wave) % tech.enemies.length;
        const second = (first + 1) % tech.enemies.length;
        const escort = tier > 1 ? Math.floor(count / 4) : 0;
        const main = Math.ceil((count - escort) * 0.65);
        groups = [{type:tech.enemies[first], count:main}, {type:tech.enemies[second], count:count - escort - main}];
        if (escort) {
            const lower = quickTowersTech[tier - 2].enemies;
            groups.push({type:lower[quickTowersMapIndex % lower.length], count:escort});
        }
    }
    const roster = [];
    const regulars = groups.filter(group => !group.veteran);
    for (let unit = 0; unit < Math.max(...regulars.map(group => group.count)); unit++) {
        regulars.forEach(group => { if (unit < group.count) roster.push(group); });
    }
    if (finale) roster.push(groups[0]);
    const display = Object.create(null);
    groups.forEach(group => {
        const name = (group.veteran ? 'Veteran ' : '') + quickTowersVehicles[group.type][0];
        display[name] = (display[name] || 0) + group.count;
    });
    return {roster:roster, preview:{tier:tier, finale:finale ? finale[0] : '', groups:display}};
}

function quickTowersStatus(stage, message, failed) {
    const line = 'BNQUICK-START:' + JSON.stringify({session:quickTowersSession, stage:stage, message:message, failed:Boolean(failed)});
    dump(line);
    debug(line);
}

function quickTowers_eventGameInit() {
    quickTowersStatus(1, quickTowersScenario.name + ' is initializing', false);
}

function quickTowers_eventStartLevel() {
    quickTowersStatus(2, 'Native battlefield opened. Preparing the Quick Game controls', false);
    queue('quickTowersStart', 200);
}

function quickTowersStart() {
    try {
        const hq = quickTowersHQ();
        if (!hq) throw new Error('The command centre is missing.');
        if (!enumStruct(quickTowersHuman).some(structure => structure.stattype === SAT_UPLINK)) {
            throw new Error('The Satellite Uplink is missing.');
        }
        setMissionTime(-1);
        hideInterface();
        setMiniMap(false);
        const components = new Set();
        Object.values(quickTowersVehicles).forEach(function(vehicle) {
            vehicle.slice(1).forEach(function(component) { components.add(component); });
        });
        components.forEach(function(component) { makeComponentAvailable(component, quickTowersEnemy); });
        centreView(hq.x - 4, hq.y - 9);
        cameraZoom(2600, 0);
        quickTowerState.prepUntil = gameTime + quickTowersFirstPrep;
        quickTowersEmit();
        setTimer('quickTowersTick', 100);
    } catch (error) {
        quickTowersStatus(3, 'Quick Game could not start. ' + String(error.message || error), true);
    }
}

function quickTowersHQ() { return enumStruct(quickTowersHuman, HQ)[0]; }

function quickTowersLastEnemy(enemies) {
    return quickTowerState.phase === 'active' && quickTowerState.left === 0 && enemies.length === 1 ? enemies[0] : null;
}

function quickTowersBuildsLeft(structure, unlockWave) {
    const state = quickTowerState;
    const allowance = 2 + Math.floor((state.wave - 1) / 10);
    return state.wave < unlockWave ? 0 : Math.max(0, allowance - (state.placed[structure] || 0));
}

function quickTowersBeginWave() {
    const state = quickTowerState;
    if (state.phase !== 'build') return;
    state.phase = 'active';
    state.prepUntil = 0;
    state.left = state.plan.roster.length;
    state.spawned = 0;
    state.failures = 0;
    state.nextAt = gameTime;
    state.message = '';
}

function quickTowersReceive(hq) {
    const command = includeJSON(quickTowersCommand);
    const state = quickTowerState;
    if (!command || typeof command.nonce !== 'string' || !command.nonce || command.nonce === state.lastNonce) return;
    state.lastNonce = command.nonce;
    state.message = '';
    if (command.action === 'map') {
        state.mapView = !state.mapView;
        setMiniMap(state.mapView);
        const enemy = state.mapView ? quickTowersLastEnemy(enumDroid(quickTowersEnemy)) : null;
        centreView(state.mapView ? (enemy ? enemy.x : Math.floor(mapWidth / 2)) : hq.x - 4,
            state.mapView ? (enemy ? enemy.y : Math.floor(mapHeight / 2) - 4) : hq.y - 9);
        cameraZoom(state.mapView ? 5000 : 2600, 0);
        return;
    }
    if (command.action === 'wave') {
        if (command.wave === state.wave) quickTowersBeginWave();
        return;
    }
    if (command.action !== 'place') return;
    const {x, y, structure} = command;
    const tier = quickTowersTiers.find(item => item.structures.includes(structure));
    if (!tier || tier.wave > state.wave) return;
    if (!quickTowersBuildsLeft(structure, tier.wave)) {
        state.message = 'No builds left for this defence.';
        return;
    }
    if (!quickTowersBuildable(x, y) || !structureCanFit(structure, x, y)) {
        state.message = 'Choose open, buildable ground.';
        return;
    }
    const built = addStructure(structure, quickTowersHuman, x * 128 + 64, y * 128 + 64);
    if (!built) { state.message = 'Warzone could not place a defence there.'; return; }
    state.placed[structure] = (state.placed[structure] || 0) + 1;
    state.message = built.name + ' placed.';
}

function quickTowersOccupied(x, y) {
    return Boolean(getObject(x, y)) || [quickTowersHuman, quickTowersEnemy].some(function(player) {
        return enumDroid(player).some(function(droid) {
            return droid.x === x && droid.y === y;
        });
    });
}

function quickTowersBuildable(x, y) {
    if (!Number.isInteger(x) || !Number.isInteger(y) || x < 1 || y < 1 || x >= mapWidth - 1 || y >= mapHeight - 1) return false;
    const type = terrainType(x, y);
    return type !== TER_CLIFFFACE && type !== TER_WATER && !tileIsBurning(x, y) && !quickTowersOccupied(x, y);
}

function quickTowersSpawn(hq) {
    const state = quickTowerState;
    const spawn = state.plan.roster[state.spawned];
    const vehicle = quickTowersVehicles[spawn.type];
    // Look farther along the northern approach if the first entry is occupied.
    let droid = null;
    const leftEdge = quickTowersScenario.entryX - 4;
    for (let y = 2; y <= 15 && !droid; y++) {
        for (let offset = 0; offset < 12 && !droid; offset++) {
            const x = leftEdge + (2 + (state.spawned % 8) + offset) % 12;
            if (quickTowersBuildable(x, y)) {
                droid = addDroid(quickTowersEnemy, x, y, vehicle[0], vehicle[1], vehicle[2], '', '', vehicle[3]);
            }
        }
    }
    if (!droid) {
        if (++state.failures >= 8) {
            state.phase = 'failed';
            state.message = 'The engine could not deploy the next enemy vehicle.';
        }
        return;
    }
    state.failures = 0;
    state.left--;
    state.spawned++;
    if (spawn.veteran) setDroidExperience(droid, 64);
    orderDroidObj(droid, DORDER_ATTACK, hq);
}

function quickTowersTick() {
    const state = quickTowerState, hq = quickTowersHQ();
    const previousNonce = state.lastNonce;
    if (!hq) state.phase = 'defeated';
    if (state.phase === 'build' || state.phase === 'active') quickTowersReceive(hq);
    if (state.phase === 'build' && gameTime >= state.prepUntil) quickTowersBeginWave();
    let enemies = [];
    if (state.phase === 'active') {
        if (state.left > 0 && gameTime >= state.nextAt) {
            state.nextAt = Math.max(state.nextAt + quickTowersSpawnInterval, gameTime + 100);
            quickTowersSpawn(hq);
        }
        if (state.phase === 'active') {
            enemies = enumDroid(quickTowersEnemy);
            if (gameTime - state.lastEmitAt >= 500) {
                enemies.forEach(droid => {
                    if (droid.order !== DORDER_ATTACK) orderDroidObj(droid, DORDER_ATTACK, hq);
                });
            }
            if (state.left === 0 && enemies.length === 0) quickTowersCompleteWave();
        }
    }
    if (previousNonce !== state.lastNonce || state.emittedPhase !== state.phase || gameTime - state.lastEmitAt >= 500) {
        quickTowersEmit(enemies);
    }
    if (['victory','defeated','failed'].indexOf(state.phase) !== -1) removeTimer('quickTowersTick');
}

function quickTowersCompleteWave() {
    const state = quickTowerState;
    if (state.wave === quickTowersRounds) {
        state.phase = 'victory';
        return;
    }
    state.wave++;
    state.placed = Object.create(null);
    state.plan = quickTowersWavePlan(state.wave);
    state.phase = 'build';
    state.prepUntil = gameTime + quickTowersNextPrep;
    state.message = 'Wave cleared. Prepare for the next wave.';
}

function quickTowersEmit(enemies = []) {
    const state = quickTowerState, hq = quickTowersHQ();
    const last = quickTowersLastEnemy(enemies);
    const buildsLeft = {};
    quickTowersTiers.forEach(tier => tier.structures.forEach(structure => {
        buildsLeft[structure] = quickTowersBuildsLeft(structure, tier.wave);
    }));
    const line = 'BNQUICK:' + JSON.stringify({mode:'quick-towers', session:quickTowersSession, loadToken:quickTowersLoadToken, phase:state.phase, wave:state.wave,
        level:quickTowersLevel, preview:state.plan.preview, enemiesLeft:state.left + enemies.length,
        lastEnemy:last ? {x:last.x, y:last.y, name:last.name} : null,
        rounds:quickTowersRounds, prepSeconds:state.phase === 'build' ? Math.max(0, Math.ceil((state.prepUntil - gameTime) / 1000)) : 0,
        health:hq ? Math.ceil(hq.health) : 0, buildsLeft:buildsLeft,
        gameTime:gameTime, nonce:state.lastNonce, message:state.message, tiers:quickTowersTiers,
        mapView:state.mapView, radarArea:state.mapView ? getScrollLimits() : null
    });
    state.lastEmitAt = gameTime;
    dump(line);
    if (state.emittedPhase !== state.phase) {
        state.emittedPhase = state.phase;
        debug(line);
    }
}

// A native QuickSave restores the actual world, timers and free-build quotas.
var quickTowersLoadToken = '';
function quickTowers_eventGameLoaded() {
    const restored = includeJSON('quick-towers-session.json');
    quickTowersSession = restored.session;
    quickTowersLoadToken = String(restored.restoreToken || '');
    quickTowerState.lastEmitAt = 0;
    hideInterface();
    setMiniMap(Boolean(quickTowerState.mapView));
    quickTowersEmit();
}
