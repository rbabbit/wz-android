/* Native rules for the 400 × 400 free-build prototype. */
namespace("worldBuild_");
td_eventStartLevel = function () {};
td_eventDestroyed = function () {};
tdspawner_eventStartLevel = function () {};
warzoneTowersWaves_eventStartLevel = function () {};
wtcmd_initialize = function () {};
checkGameOver = function () {};

const worldBuildPlayer = 0;
const worldBuildSettings = includeJSON('world-build-session.json');
const worldBuildCatalogue = includeJSON('world-buildings.json');
const worldBuildValleyGroups = worldBuildSettings.valley ? includeJSON('valley-buildings.json') : null;
const worldBuildModules = {
    'FACTORY MODULE': [FACTORY, VTOL_FACTORY],
    'POWER MODULE': [POWER_GEN],
    'RESEARCH MODULE': [RESEARCH_LAB],
};
const worldBuildLandmarks = {
    centre: worldBuildSettings.valley ? [117, 240] : [200, 200],
    northwest: [16, 16], northeast: [384, 16],
    southwest: [16, 384], southeast: [384, 384],
};
if (worldBuildSettings.valley) worldBuildLandmarks.cliffs = [102, 222];
let worldBuildNonce = '';
let worldBuildMapView = false;
let worldBuildMessage = '';

function worldBuildPrompt() {
    if (worldBuildSettings.escort) return 'Protect the convoy. Build beside the paved trail.';
    if (worldBuildSettings.siege) return 'Defend the Command Centre. Gauss tanks attack from every front.';
    return worldBuildSettings.valley ? 'Choose a build category on the right.' : 'Choose a structure and tap open ground.';
}

function worldBuild_emitStartup(stage, message, failed) {
    const line = 'BNQUICK-START:' + JSON.stringify({session: worldBuildSettings.session, stage, message, failed});
    dump(line);
    debug(line);
}

function worldBuild_eventStartLevel() {
    worldBuild_emitStartup(2, 'Opening the native World of Warzone map', false);
    queue('worldBuildStart', 200);
}

function worldBuildStart() {
    try {
        if (mapWidth !== 400 || mapHeight !== 400) throw new Error('The engine opened a map with the wrong dimensions.');
        setMissionTime(-1);
        setMiniMap(false);
        setRevealStatus(true);
        setScrollLimits(0, 0, mapWidth, mapHeight);
        setPower(1000000, worldBuildPlayer);
        hideInterface();
        for (const id of Object.keys(worldBuildCatalogue)) setStructureLimits(id, mapWidth * mapHeight, worldBuildPlayer);
        const valleyOverview = worldBuildSettings.valley && !worldBuildSettings.siege && !worldBuildSettings.escort;
        const opening = valleyOverview ? [112, 234] : worldBuildLandmarks.centre;
        centreView(opening[0], opening[1]);
        cameraZoom(valleyOverview ? 4100 : 2600, 0);
        let restored = 0;
        for (const saved of worldBuildSettings.placements) {
            if (worldBuildPlace(saved.x, saved.y, saved.structure)) restored++;
        }
        const savedCount = worldBuildSettings.placements.length;
        const status = !savedCount ? worldBuildPrompt()
            : restored === savedCount ? 'Restored ' + restored + ' buildings.'
            : 'Restored ' + restored + ' of ' + savedCount + ' buildings. Some sites are blocked.';
        if (worldBuildSettings.siege) worldSiegeStart();
        if (worldBuildSettings.escort) worldEscortStart();
        worldBuildEmit(status);
        setTimer('worldBuildTick', 100);
    } catch (error) {
        worldBuild_emitStartup(3, String(error.message || error), true);
    }
}

function worldBuildPlace(x, y, structure) {
    const item = worldBuildCatalogue[structure];
    if (!item || !Number.isInteger(x) || !Number.isInteger(y) ||
        x < 3 || y < 3 || x > mapWidth - 3 || y > mapHeight - 3) return null;
    const modules = worldBuildModules[item.type];
    if (modules) {
        const parent = getObject(x, y);
        if (!parent || parent.type !== STRUCTURE || parent.player !== worldBuildPlayer ||
            modules.indexOf(parent.stattype) === -1) return null;
    } else {
        const left = x - Math.floor(item.width / 2), top = y - Math.floor(item.height / 2);
        for (let tileY = top; tileY < top + item.height; tileY++) {
            for (let tileX = left; tileX < left + item.width; tileX++) {
                const type = terrainType(tileX, tileY), object = getObject(tileX, tileY);
                if (type === TER_CLIFFFACE || type === TER_WATER || tileIsBurning(tileX, tileY)) return null;
                if (item.type === 'RESOURCE EXTRACTOR') {
                    if (!object || object.type !== FEATURE || object.name !== 'OilResource' && object.stattype !== OIL_RESOURCE) return null;
                } else if (object) return null;
            }
        }
    }
    return addStructure(structure, worldBuildPlayer, x * 128 + 64, y * 128 + 64);
}

function worldBuildTick() {
    if (worldBuildSettings.escort) worldEscortCameraTick();
    const command = includeJSON('world-build-command.json');
    if (!command || !command.nonce || command.nonce === worldBuildNonce) return;
    worldBuildNonce = command.nonce;
    if (command.action === 'escort-briefing' && worldBuildSettings.escort) {
        worldEscortAcceptBriefing();
    } else if (command.action === 'escort-go' && worldBuildSettings.escort) {
        worldEscortLaunch();
    } else if (command.action === 'escort-pace' && worldBuildSettings.escort) {
        worldEscortSelectPace(command.pace);
    } else if (command.action === 'map' && !worldBuildSettings.escort) {
        worldBuildMapView = !worldBuildMapView;
        setMiniMap(worldBuildMapView);
        cameraZoom(worldBuildMapView ? 4600 : 2600, 0);
        worldBuildEmit(worldBuildMapView ? 'Tap the minimap or choose a map area.' :
            worldBuildSettings.siege && worldSiege.phase === 'active' ? 'Tracked Gauss assault in progress.' : worldBuildPrompt());
    } else if (command.action === 'jump' && Object.prototype.hasOwnProperty.call(worldBuildLandmarks, command.area)) {
        const [x, y] = worldBuildLandmarks[command.area];
        centreView(x, y);
        worldBuildEmit('Camera moved to tile ' + x + ', ' + y + '.');
    } else if (command.action === 'wave' && worldBuildSettings.siege) {
        worldSiegeBegin();
    } else if (command.action === 'place') {
        if (worldBuildSettings.escort) {
            const tier = worldEscortDefenceTiers.findIndex(group => group.some(item => item.id === command.structure)) + 1;
            if (!tier || tier > worldEscort.tier) {
                worldBuildEmit(tier ? 'Tier ' + tier + ' is still locked.' : 'That structure is outside the escort build menu.');
                return;
            }
        } else if (worldBuildValleyGroups && !Object.values(worldBuildValleyGroups).some(group =>
            Object.prototype.hasOwnProperty.call(group, command.structure))) {
            worldBuildEmit('That structure is outside the valley build menu.');
            return;
        }
        const item = worldBuildCatalogue[command.structure];
        if ((worldBuildSettings.siege || worldBuildSettings.escort) && item && Number.isInteger(command.x) && Number.isInteger(command.y) &&
            command.x >= 3 && command.x <= mapWidth - 3 && command.y >= 3 && command.y <= mapHeight - 3) {
            const issue = worldBuildSettings.escort ? worldEscortBuildIssue(command.x, command.y, command.structure, item)
                : worldSiegeBuildIssue(command.x, command.y, item);
            if (issue) {
                worldBuildEmit(issue);
                return;
            }
        }
        const built = worldBuildPlace(command.x, command.y, command.structure);
        if (built && worldBuildSettings.escort) {
            worldEscort.builds[command.structure] = (worldEscort.builds[command.structure] || 0) + 1;
        }
        if (built && worldBuildSettings.siege) {
            if (item.type === 'WALL') worldSiege.walls--;
            else worldSiege.defences--;
        }
        const message = built ? item.name + ' placed at ' + built.x + ', ' + built.y + '.'
            : item && item.type === 'RESOURCE EXTRACTOR' ? 'Place an Oil Derrick on oil.'
            : item && worldBuildModules[item.type] ? 'Place this module on a compatible building.'
            : worldBuildSettings.valley ? 'Choose clear ground with room for the building, away from cliffs and water.'
            : 'Choose clear ground with enough room for the building.';
        worldBuildEmit(message, built ? {structure: command.structure, x: command.x, y: command.y,
            nativeX: built.x, nativeY: built.y, nativeId: built.id} : null);
    }
}

function worldBuildEmit(message = worldBuildMessage, placement = null) {
    worldBuildMessage = message;
    const line = 'BNQUICK:' + JSON.stringify({
        mode: 'quick-towers', phase: worldBuildSettings.siege ? worldSiege.phase
            : worldBuildSettings.escort ? worldEscort.phase : 'build',
        level: worldBuildSettings.mission || 1, session: worldBuildSettings.session,
        width: mapWidth, height: mapHeight, gameTime, nonce: worldBuildNonce,
        mapView: worldBuildMapView, message, placement,
        siege: worldBuildSettings.siege ? worldSiegeSnapshot() : null,
        escort: worldBuildSettings.escort ? worldEscortSnapshot() : null,
    });
    dump(line);
    debug(line);
}

/* The player builds defences while a native convoy carries the recovered technology. */
const worldEscortEnemy = 1;
const worldEscortDrive = 'tracked01';
const worldEscortSensor = 'Sensor-WideSpec';
const worldEscortBody = 'Body14SUP';
const worldEscortCannon = 'Cannon1Mk1';
const worldEscortApproachTiles = 14;
const worldEscortAttackers = {
    medium: [2, 'Cannon Tank', 'Body8MBT', worldEscortDrive, 'Cannon2A-TMk1'],
    lancer: [2, 'Lancer Tank', 'Body5REC', 'HalfTrack', 'Rocket-LtA-T'],
    heavy: [3, 'Heavy Cannon Tank', 'Body11ABT', worldEscortDrive, 'Cannon375mmMk1'],
    mortar: [3, 'Mortar Carrier', 'Body8MBT', 'HalfTrack', 'Mortar1Mk1'],
    howitzer: [3, 'Howitzer Carrier', 'Body11ABT', worldEscortDrive, 'Howitzer105Mk1'],
    rail: [4, 'Railgun Tank', 'Body12SUP', worldEscortDrive, 'RailGun2Mk1'],
    laser: [4, 'Pulse Laser Tank', 'Body12SUP', worldEscortDrive, 'Laser2PULSEMk1'],
    scourge: [4, 'Scourge Tank', 'Body14SUP', worldEscortDrive, 'Missile-A-T'],
};
const worldEscortDefenceTiers = worldBuildSettings.escort ? includeJSON('quick-escort-defences.json') : [];
if (worldBuildSettings.escort) {
    const worldEscortSetupResearch = setupResearch;
    setupResearch = function (player) {
        worldEscortSetupResearch(player);
        if (player !== worldBuildPlayer) return;
        for (const item of worldEscortDefenceTiers.flat()) completeResearch('R-QuickIntel-' + item.id, player);
    };
}
const worldEscort = {
    route: [], scenario: null, convoy: [], leaderId: 0, prepUntil: 0, cleared: 0,
    phase: 'escort-briefing', reportAt: 0, targetAt: 0, enemyTargets: Object.create(null),
    builds: Object.create(null), tier: 0, tierWaves: [], following: false, cameraNonce: '',
    group: 0, groupAt: 0, radio: null, radioSequence: 0,
    pace: 1, effectivePace: 1, slowing: false,
};

function worldEscortUnlockTier(tier) {
    const state = worldEscort;
    if (tier <= state.tier) return false;
    for (const group of worldEscortDefenceTiers.slice(state.tier, tier)) {
        for (const item of group) enableStructure(item.id, worldBuildPlayer);
    }
    state.tier = tier;
    return true;
}

function worldEscortBuildAllowance() {
    return 2 + Math.floor(worldEscort.cleared / 10);
}

function worldEscortSurvivors() {
    return worldEscort.convoy.map(member => ({member, tank: getObject(DROID, worldBuildPlayer, member.id)}))
        .filter(entry => entry.tank);
}

function worldEscortStart() {
    const state = worldEscort;
    state.scenario = includeJSON('maze-escort.json');
    if (state.scenario.number !== worldBuildSettings.mission) throw new Error('Maze Escort opened the wrong mission.');
    state.route = state.scenario.route;
    for (let i = 1; i < state.route.length; i++) {
        const [sx, sy] = state.route[i - 1];
        const [tx, ty] = state.route[i];
        if (!propulsionCanReach(worldEscortDrive, sx, sy, tx, ty)) {
            throw new Error('The convoy cannot reach waypoint ' + i + '.');
        }
    }
    for (const part of [worldEscortBody, worldEscortDrive, worldEscortSensor, worldEscortCannon]) {
        makeComponentAvailable(part, worldBuildPlayer);
    }
    state.tierWaves = [1, 0, 0, 0];
    const components = new Set();
    for (const [index, ambush] of state.scenario.ambushes.entries()) {
        for (const group of ambush.groups) {
            for (const [, , type] of group.units) {
                const [tier, , ...parts] = worldEscortAttackers[type];
                for (const part of parts) components.add(part);
                for (let i = 1; i < tier; i++) if (!state.tierWaves[i]) state.tierWaves[i] = index + 1;
            }
        }
    }
    for (const part of components) makeComponentAvailable(part, worldEscortEnemy);
    worldEscortUnlockTier(1);
    if (allianceExistsBetween(worldBuildPlayer, worldEscortEnemy)) {
        setAlliance(worldBuildPlayer, worldEscortEnemy, false);
    }
    for (const [index, [x, y]] of state.scenario.convoy.entries()) {
        const sensor = index === 0;
        const tank = addDroid(worldBuildPlayer, x, y, sensor ? 'Escort Sensor Tank' : 'Artifact Carrier ' + index,
            worldEscortBody, worldEscortDrive, '', '', sensor ? worldEscortSensor : worldEscortCannon);
        if (!tank) throw new Error('Warzone could not create the full escort convoy.');
        setDroidExperience(tank, sensor ? 64 : 12);
        state.convoy.push({id: tank.id, offset: [0, -2, 2, 1][index], next: 1, orderAt: 0, lastTile: null});
    }
    if (state.scenario.relay) {
        const [x, y] = state.scenario.relay;
        if (!worldBuildPlace(x, y, 'A0Sat-linkCentre')) throw new Error('The command relay site is blocked.');
    }
    cameraZoom(2800, 0);
    worldEscortFollow();
    setTimer('worldEscortTick', 250);
}

function worldEscortFollow(tank = worldEscortSurvivors()[0]?.tank) {
    if (tank) {
        centreView(tank.x, tank.y);
        cameraTrack(tank);
        worldEscort.leaderId = tank.id;
        worldEscort.following = true;
    }
}

function worldEscortCameraTick() {
    const command = includeJSON('world-escort-camera.json');
    if (!command || !command.nonce || command.nonce === worldEscort.cameraNonce) return;
    worldEscort.cameraNonce = command.nonce;
    if (command.ambush) {
        const stop = worldEscortNextAmbush();
        if (stop?.number === command.ambush) {
            cameraTrack();
            worldEscort.following = false;
            centreView(stop.x, stop.y);
            worldBuildEmit('Ambush ' + stop.number + ' · Build beside the paved trail.');
        } else worldBuildEmit();
        return;
    }
    if (command.follow) worldEscortFollow();
    else {
        cameraTrack();
        worldEscort.following = false;
    }
    worldBuildEmit();
}

function worldEscortNextAmbush() {
    const state = worldEscort;
    if (!['escort-ready', 'escort-moving', 'escort-ambush'].includes(state.phase)) return null;
    const ambush = state.scenario.ambushes[state.cleared];
    if (!ambush) return null;
    const [x, y] = state.route[ambush.at];
    return {number: state.cleared + 1, x, y};
}

function worldEscortAcceptBriefing() {
    const state = worldEscort;
    if (state.phase !== 'escort-briefing') return;
    state.phase = 'escort-ready';
    state.prepUntil = gameTime + 20000;
    worldBuildEmit('Choose a defence and build on open ground beside the paved trail.');
}

function worldEscortLaunch() {
    if (worldEscort.phase !== 'escort-ready') return;
    worldEscort.phase = 'escort-moving';
    worldBuildEmit('Convoy moving. Build beside the paved trail.');
}

function worldEscortSelectPace(pace) {
    if (['escort-ready', 'escort-moving', 'escort-ambush'].includes(worldEscort.phase) && (pace === 1 || pace === 2)) {
        worldEscort.pace = pace;
    }
    worldBuildEmit();
}

function worldEscortDistanceToStop(member, tank, stop) {
    if (member.next > stop) return 0;
    const route = worldEscort.route;
    const [x, y] = route[member.next];
    let distance = Math.abs(tank.x - x) + Math.abs(tank.y - y);
    for (let i = member.next; i < stop; i++) {
        distance += Math.abs(route[i + 1][0] - route[i][0]) + Math.abs(route[i + 1][1] - route[i][1]);
    }
    return distance;
}

function worldEscortApplyPace(convoy, pace) {
    if (worldEscort.effectivePace === pace) return;
    for (const {tank} of convoy) setConvoyFast(tank, pace === 2);
    worldEscort.effectivePace = pace;
}

function worldEscortTarget(enemy, convoy) {
    let target = convoy[0].tank;
    let nearest = Infinity;
    for (const {tank} of convoy) {
        const distance = Math.abs(tank.x - enemy.x) + Math.abs(tank.y - enemy.y);
        if (distance < nearest) {
            nearest = distance;
            target = tank;
        }
    }
    orderDroidObj(enemy, DORDER_ATTACK, target);
    worldEscort.enemyTargets[enemy.id] = target.id;
}

function worldEscortAmbush(convoy, ambush) {
    const state = worldEscort;
    state.phase = 'escort-ambush';
    worldEscortApplyPace(convoy, 1);
    state.targetAt = gameTime + 1500;
    state.enemyTargets = Object.create(null);
    state.group = 0;
    worldEscortSpawnGroup(convoy, ambush);
}

function worldEscortSpawnGroup(convoy, ambush) {
    const state = worldEscort;
    const group = ambush.groups[state.group++];
    state.radio = {sequence: ++state.radioSequence, speaker: group.speaker, text: group.text};
    state.groupAt = gameTime + (ambush.groups[state.group]?.delay || 0);
    let unlocked = false;
    const faction = state.scenario.number === 1 ? 'NEXUS ' : 'New Paradigm ';
    for (const [x, y, type] of group.units) {
        const [tier, name, body, drive, weapon] = worldEscortAttackers[type];
        const enemy = addDroid(worldEscortEnemy, x, y, faction + name, body, drive, '', '', weapon);
        if (enemy) {
            if (worldEscortUnlockTier(tier)) unlocked = true;
            worldEscortTarget(enemy, convoy);
        }
    }
    worldBuildEmit('Wave ' + (state.cleared + 1) + ' ambush. ' +
        (unlocked ? 'T' + state.tier + ' defences unlocked.' : state.group > 1 ? 'Reinforcements have arrived.' : 'Clear the approaches to continue.'));
}

function worldEscortAdvance(member, tank, ambush) {
    const route = worldEscort.route;
    if (member.next >= route.length || (ambush && member.next > ambush.at)) return false;
    const [fromX] = route[member.next - 1];
    const [waypointX, waypointY] = route[member.next];
    const x = waypointX + (fromX === waypointX ? member.offset : 0);
    const y = waypointY + (fromX === waypointX ? 0 : member.offset);
    // The engine can stop a tile short of a move target. The exit target is well inside the safe zone.
    if (Math.abs(tank.x - x) <= 1 && Math.abs(tank.y - y) <= 1) {
        member.next++;
        member.orderAt = 0;
        if (member.next === route.length || (ambush && member.next > ambush.at)) orderDroid(tank, DORDER_STOP);
        return true;
    }
    if (gameTime >= member.orderAt) {
        if (!member.lastTile || member.orderAt === 0 || tank.order !== DORDER_MOVE ||
            (tank.x === member.lastTile[0] && tank.y === member.lastTile[1])) {
            orderDroidLoc(tank, DORDER_MOVE, x, y);
        }
        member.lastTile = [tank.x, tank.y];
        member.orderAt = gameTime + 2500;
    }
    return false;
}

function worldEscortTick() {
    const state = worldEscort;
    const convoy = worldEscortSurvivors();
    if (state.phase === 'escort-won') {
        for (const {member, tank} of convoy) worldEscortAdvance(member, tank, null);
        if (convoy.every(({member}) => member.next === state.route.length)) removeTimer('worldEscortTick');
        worldBuildEmit();
        return;
    }
    if (!convoy.length) {
        state.phase = 'escort-lost';
        state.following = false;
        cameraTrack();
        removeTimer('worldEscortTick');
        worldBuildEmit('Escort failed. Every tank in the convoy was destroyed.');
        return;
    }
    const leader = convoy[0].tank;
    if (state.following && state.leaderId !== leader.id) worldEscortFollow(leader);
    if (state.phase === 'escort-ready' && gameTime >= state.prepUntil) worldEscortLaunch();
    if (state.phase === 'escort-moving' || state.phase === 'escort-ambush') {
        const ambush = state.scenario.ambushes[state.cleared];
        const stop = ambush?.at ?? state.route.length - 1;
        if (state.phase === 'escort-moving') {
            // Once the lead tank approaches the stop, keep the whole convoy at normal speed.
            state.slowing ||= convoy.some(({member, tank}) =>
                worldEscortDistanceToStop(member, tank, stop) <= worldEscortApproachTiles);
            worldEscortApplyPace(convoy, state.slowing ? 1 : state.pace);
        }
        for (const {member, tank} of convoy) {
            if (!worldEscortAdvance(member, tank, ambush)) continue;
            if (member.next === state.route.length) {
                state.phase = 'escort-won';
                worldEscortApplyPace(convoy, 1);
                state.following = false;
                cameraTrack();
                const [x, y] = state.route[state.route.length - 1];
                centreView(x, y + 8);
                cameraZoom(3700, 750);
                worldBuildEmit(state.scenario.number === 15
                    ? 'New Paradigm command is offline. The convoy is safe.' : 'Recovered technology delivered to the safe zone.');
                return;
            }
            if (state.phase === 'escort-moving' && ambush && member.next > ambush.at) worldEscortAmbush(convoy, ambush);
        }
    }
    if (state.phase === 'escort-ambush') {
        const ambush = state.scenario.ambushes[state.cleared];
        if (state.group < ambush.groups.length && gameTime >= state.groupAt) worldEscortSpawnGroup(convoy, ambush);
        const enemies = enumDroid(worldEscortEnemy);
        if (!enemies.length && state.group >= ambush.groups.length) {
            state.cleared++;
            state.slowing = false;
            if (state.cleared < state.scenario.ambushes.length) state.builds = Object.create(null);
            state.phase = 'escort-moving';
            worldBuildEmit(state.cleared < state.scenario.ambushes.length
                ? 'Wave cleared. Two fresh builds per structure for the next wave.'
                : 'Final ambush cleared. Protect the convoy until it reaches the safe zone.');
        } else if (gameTime >= state.targetAt) {
            for (const enemy of enemies) {
                if (enemy.order !== DORDER_ATTACK || !convoy.some(({tank}) => tank.id === state.enemyTargets[enemy.id])) {
                    worldEscortTarget(enemy, convoy);
                }
            }
            state.targetAt = gameTime + 1500;
        }
    }
    if (gameTime >= state.reportAt) {
        state.reportAt = gameTime + 500;
        worldBuildEmit();
    }
}

function worldEscortBuildIssue(x, y, id, item) {
    const state = worldEscort;
    if (state.phase === 'escort-briefing') return 'Begin the escort before building.';
    if (state.phase === 'escort-won' || state.phase === 'escort-lost') return 'This escort run has ended.';
    if ((state.builds[id] || 0) >= worldEscortBuildAllowance()) {
        return 'All ' + item.name + ' builds were used this wave.';
    }
    const left = x - Math.floor(item.width / 2), top = y - Math.floor(item.height / 2);
    const safe = state.scenario.safeZone;
    for (let ty = top; ty < top + item.height; ty++) {
        for (let tx = left; tx < left + item.width; tx++) {
            if (tx >= safe.left && tx <= safe.right && ty >= safe.top && ty <= safe.bottom) {
                return 'Keep the safe zone clear for the convoy.';
            }
            if (tx >= state.route[0][0] - 2 && tx <= state.route[0][0] + 2 &&
                ty >= state.route[0][1] && ty <= state.scenario.convoy[state.scenario.convoy.length - 1][1] + 2) {
                return 'Keep the paved escort lane clear. Build beside it.';
            }
            for (let i = 1; i < state.route.length; i++) {
                const [ax, ay] = state.route[i - 1], [bx, by] = state.route[i];
                if (tx >= Math.min(ax, bx) - 2 && tx <= Math.max(ax, bx) + 2 &&
                    ty >= Math.min(ay, by) - 2 && ty <= Math.max(ay, by) + 2) {
                    return 'Keep the paved escort lane clear. Build beside it.';
                }
            }
            if (state.scenario.ambushes.slice(state.cleared).some(ambush => ambush.groups.some(group =>
                group.units.some(([sx, sy]) => tx === sx && ty === sy)))) {
                return 'Keep the ambush entrances clear.';
            }
        }
    }
    return '';
}

function worldEscortSnapshot() {
    const state = worldEscort;
    const convoy = worldEscortSurvivors();
    const tank = convoy[0]?.tank;
    return {health: tank ? Math.ceil(tank.health) : 0, total: state.convoy.length,
        convoy: convoy.map(({member, tank}) => ({id: tank.id, tile: [tank.x, tank.y],
            health: Math.ceil(tank.health), order: tank.order, next: member.next})),
        tile: tank ? [tank.x, tank.y] : null,
        leg: Math.min(state.route.length - 1, Math.max(1, ...convoy.map(({member}) => member.next))),
        legs: state.route.length - 1,
        wave: Math.min(state.cleared + 1, state.scenario.ambushes.length),
        waves: state.scenario.ambushes.length,
        buildLimit: worldEscortBuildAllowance(), builds: state.builds,
        tier: state.tier, tierWaves: state.tierWaves, radio: state.radio,
        pace: state.pace, effectivePace: state.effectivePace, slowing: state.slowing,
        following: state.following, cameraNonce: state.cameraNonce, nextAmbush: worldEscortNextAmbush(),
        prep: state.phase === 'escort-ready' ? Math.max(0, Math.ceil((state.prepUntil - gameTime) / 1000)) : 0,
        enemies: state.phase === 'escort-ambush' ? enumDroid(worldEscortEnemy).length : 0};
}
