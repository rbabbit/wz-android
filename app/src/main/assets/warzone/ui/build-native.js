/* Private construction queue policy; native geometry and orders remain authoritative. */
var wtcmd_buildPlan156 = wtcmd_planBuild;
wtcmd_planBuild = function(command) {
    const plan = wtcmd_buildPlan156(command);
    if (plan.job && Number.isSafeInteger(command.linePlacement) && command.linePlacement > 0
        && typeof command.session === "string" && command.session.length) {
        plan.job.linePlacement = command.session + ":" + command.linePlacement;
    }
    return plan;
};

var wtcmd_buildSpacing156 = wtcmd_tooClose;
var wtcmd_buildRects156 = null;
wtcmd_tooClose = function(a,b) {
    if (wtcmd_buildSpacing156(a,b)) return true;
    const aw=wtcmd_buildings[a.itemId],bw=wtcmd_buildings[b.itemId];
    if (!aw || !bw || a.parentId || b.parentId || (aw.kind!=="DEFENSE" && bw.kind!=="DEFENSE")) return false;
    if (!wtcmd_buildRects156) {
        structureCanFit(a.itemId,a.x,a.y);
        // Stock Campaign uses its original native footprints; its engine has
        // no scaled-model export. Other engines publish the exact Q16 bounds.
        const value=includeJSON("structure-model-clearance-154.json",true);
        if (!value || typeof value!=="object") return false;
        wtcmd_buildRects156=value;
    }
    const ar=wtcmd_buildRects156[a.itemId],br=wtcmd_buildRects156[b.itemId];
    if (!ar || !br || ar.exempt || br.exempt) return false;
    const unit=128*65536,ax=(a.x+aw.width%2/2)*unit,ay=(a.y+aw.breadth%2/2)*unit;
    const bx=(b.x+bw.width%2/2)*unit,by=(b.y+bw.breadth%2/2)*unit;
    const gap=wtcmd_buildPackability(aw)+wtcmd_buildPackability(bw)<=3?0:unit;
    return ax+ar.rect[0]<bx+br.rect[2]+gap && bx+br.rect[0]<ax+ar.rect[2]+gap
        && ay+ar.rect[1]<by+br.rect[3]+gap && by+br.rect[1]<ay+ar.rect[3]+gap;
};

function wtcmd_nextBuild156(ids,droid) {
    // Preserve blocked plans and their worker assignments for explicit Retry.
    // A failed line site does not prevent later independent sites from running.
    for (const id of ids) {
        const job=wtcmd_jobs.filter(function(j){return j.id===id;})[0];
        if (!job || job.status==="done" || job.status==="cancelled") continue;
        if (job.status==="blocked" && job.linePlacement && !job.parentId) {
            if(droid){
                const building=droid.order===DORDER_BUILD || droid.order===DORDER_HELPBUILD || droid.order===DORDER_LINEBUILD;
                if(job.issued[String(droid.id)] && droid.order!==0 && !building){wtcmd_stopWorkers([droid.id]);return null;}
            }
            continue;
        }
        return job;
    }
    return null;
}
