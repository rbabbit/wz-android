/* QA-only runtime fixture. Not packaged in the APK or game data.
 * Adds real native objects and orders, and waits for real laboratory research.
 * Never sets counters, result flags, game clock, or calls gameOverMessage.
 */
var ffaQaFixture = {stage:'waiting',seeded:true,ordinaryGameplay:false};
function ffaQaWrite() {
    var f = ffaQaFixture;
    f.gameTime = gameTime;
    f.players = ffaPlayerIds().map(ffaPlayerDiagnostic);
    dump('BNQA:' + JSON.stringify(f));
}
function ffaQaStep() {
    try {
        if (ffaQaFixture.stage === 'waiting') {
            if (!ffaReady || gameTime < 2200) return;
            var origin = enumDroid(selectedPlayer, DROID_CONSTRUCT)[0];
            var lab = enumStruct(selectedPlayer, RESEARCH_LAB)[0];
            if (!origin || !lab) throw new Error('Prepared native base/lab missing');
            ffaQaFixture.origin = {id:origin.id,x:origin.x,y:origin.y};
            ffaQaFixture.topic = enumResearch().filter(function(r){return r.id === 'R-Wpn-MG-Damage01';})[0]?.id || enumResearch()[0]?.id;
            if (!ffaQaFixture.topic || !pursueResearch(lab, ffaQaFixture.topic)) throw new Error('Actual laboratory research did not start');
            ffaQaFixture.labId = lab.id;
            ffaQaFixture.enemies = [];
            for (var player=0;player<maxPlayers;player++) {
                if (player===selectedPlayer) continue;
                enumDroid(player).forEach(function(d){removeObject(d,false);});
                enumStruct(player).forEach(function(s){removeObject(s,false);});
                var x=origin.x+12, y=origin.y+player*3;
                var d=addDroid(player,x,y,'QA native target','Body1REC','wheeled01','','','Spade1Mk1');
                if (!d || !droidCanReach(d,origin.x,origin.y)) throw new Error('Seeded target missing or unreachable');
                setHealth(d,1);setPower(0,player);orderDroid(d,DORDER_STOP);
                ffaQaFixture.enemies.push({id:d.id,player:player,x:d.x,y:d.y});
            }
            ffaQaFixture.stage='researching';
            ffaQaFixture.researchStartedAt=gameTime;
            ffaQaWrite();
        } else if (ffaQaFixture.stage==='researching') {
            var topic=getResearch(ffaQaFixture.topic,selectedPlayer);
            if (!topic?.done) return;
            ffaQaFixture.researchCompletedAt=gameTime;
            ffaQaFixture.attackOrders=[];
            ffaQaFixture.enemies.forEach(function(target){
                var enemy=getObject(DROID,target.player,target.id);
                if (!enemy) throw new Error('Target disappeared before real combat');
                var attacker=addDroid(selectedPlayer,enemy.x+2,enemy.y,'QA native attacker','Body1REC','wheeled01','','','MG1Mk1');
                if (!attacker || !droidCanReach(attacker,enemy.x,enemy.y)) throw new Error('Native combat unit missing or unreachable');
                var accepted=orderDroidObj(attacker,DORDER_ATTACK,enemy);
                ffaQaFixture.attackOrders.push({attacker:attacker.id,target:enemy.id,accepted:accepted});
                if (!accepted) throw new Error('Native attack rejected');
            });
            ffaQaFixture.stage='combat';ffaQaWrite();
        } else if (ffaQaFixture.stage==='combat') {
            ffaQaFixture.remainingTargets=ffaQaFixture.enemies.filter(function(target){return !!getObject(DROID,target.player,target.id);}).length;
            ffaQaWrite();
        }
    } catch(error) {
        ffaQaFixture.stage='failed';ffaQaFixture.error=String(error);ffaQaWrite();
        removeTimer('ffaQaStep');
    }
}
setTimer('ffaQaStep',500);
