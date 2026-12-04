#pragma once
#include "structure-model-scale-154.h"
#include "lib/framework/trig.h"
#include <nlohmann/json.hpp>
#include <cstdio>

// Use the original gameplay-safe PIE bounds, never client display/faction overrides.
// Network simulation retains its fixed2x policy on every peer. Local exported
// catalogue rectangles cover the selected display size, with native2x as the minimum.
// Offline placement follows the chosen display size. Q16 uses native PIE bounds/trig.
struct StructureModelRect154 { int64_t left, top, right, bottom; };
static bool structureModelExempt154(const STRUCTURE_STATS *s)
{
    return IsStatExpansionModule(s) || s->type == REF_DEMOLISH || s->type == REF_WALL
        || s->type == REF_WALLCORNER || s->type == REF_GATE;
}
static StructureModelRect154 structureModelRect154(const STRUCTURE_STATS *s, Vector2i pos, uint16_t dir, int modelScale = (NetPlay.bComms ? 2 : mobileDefenceVisualScale157()))
{
    constexpr int64_t q = 65536;
    const auto b = getStructureBounds(s, pos, dir);
    StructureModelRect154 r{int64_t(world_coord(b.map.x))*q, int64_t(world_coord(b.map.y))*q,
        int64_t(world_coord(b.map.x+b.size.x))*q, int64_t(world_coord(b.map.y+b.size.y))*q};
    if (s->type != REF_DEFENSE || s->pIMD.empty() || !s->pIMD.front()) return r;
    const auto *model = s->pIMD.front();
    int64_t minX=0, minY=0, maxX=0, maxY=0;
    const int64_t c=iCos(dir), sn=iSin(dir);
    for (int x : {model->min.x,model->max.x}) for (int z : {model->min.z,model->max.z})
    {
        const int64_t rx=c*x-sn*z, ry=-sn*x-c*z;
        minX=std::min(minX,rx); maxX=std::max(maxX,rx);
        minY=std::min(minY,ry); maxY=std::max(maxY,ry);
    }
    // Same tile-centre alignment as buildStructureDir, including even footprints.
    const int64_t cx=(int64_t(world_coord(map_coord(pos.x)))+b.size.x%2*TILE_UNITS/2)*q;
    const int64_t cy=(int64_t(world_coord(map_coord(pos.y)))+b.size.y%2*TILE_UNITS/2)*q;
    const int64_t growth=modelScale-1;
    // Preserve the native footprint's original margin while covering scaled PIE geometry.
    r.left=std::min(r.left+minX*growth,cx+minX*modelScale);
    r.right=std::max(r.right+maxX*growth,cx+maxX*modelScale);
    r.top=std::min(r.top+minY*growth,cy+minY*modelScale);
    r.bottom=std::max(r.bottom+maxY*growth,cy+maxY*modelScale);
    return r;
}
static bool structureModelsTooClose154(const STRUCTURE_STATS *a, Vector2i pa, uint16_t da,
    const STRUCTURE_STATS *b, Vector2i pb, uint16_t db)
{
    if ((a->type!=REF_DEFENSE && b->type!=REF_DEFENSE)
        || structureModelExempt154(a) || structureModelExempt154(b)) return false;
    const auto ra=structureModelRect154(a,pa,da), rb=structureModelRect154(b,pb,db);
    const int64_t gap=canPack(baseStructureTypePackability(a->type),baseStructureTypePackability(b->type))
        ? 0 : int64_t(TILE_UNITS)*65536;
    return ra.left<rb.right+gap && rb.left<ra.right+gap
        && ra.top<rb.bottom+gap && rb.top<ra.bottom+gap;
}
static void publishStructureModelRects154()
{
    static const STRUCTURE_STATS *published=nullptr;
    static unsigned count=0;
    if (published==asStructureStats && count==numStructureStats) return;
    nlohmann::json values=nlohmann::json::object();
    for (unsigned i=0;i<numStructureStats;++i)
    {
        const auto *s=&asStructureStats[i];
        const auto r=structureModelRect154(s,Vector2i(0,0),0,std::max(mobileDefenceVisualScale157(),NetPlay.bComms?2:1));
        const int64_t cx=int64_t(s->baseWidth%2*TILE_UNITS/2)*65536;
        const int64_t cy=int64_t(s->baseBreadth%2*TILE_UNITS/2)*65536;
        values[s->id.toUtf8()]={{"rect",{r.left-cx,r.top-cy,r.right-cx,r.bottom-cy}},
            {"scaled",s->type==REF_DEFENSE},{"exempt",structureModelExempt154(s)}};
    }
    // The app FIFO rules consume these exact native rectangles; no second model parser.
    const char *path="/data/mp/multiplay/script/rules/structure-model-clearance-154.json";
    if (FILE *f=fopen(path,"wb"))
    {
        const auto text=values.dump();
        const bool ok=fwrite(text.data(),1,text.size(),f)==text.size();fclose(f);
        if (ok) { published=asStructureStats;count=numStructureStats; }
    }
}
static bool structureModelSiteClear154(const STRUCTURE_STATS *s, Vector2i pos, uint16_t dir, unsigned player)
{
    publishStructureModelRects154();
    if (structureModelExempt154(s)) return true;
    for (unsigned p=0;p<MAX_PLAYERS;++p) for (const auto *other:apsStructLists[p])
    {
        if (!other->visible[player] && !aiCheckAlliances(player,other->player)) continue;
        if (structureModelsTooClose154(s,pos,dir,other->pStructureType,other->pos.xy(),other->rot.direction)) return false;
    }
    return true;
}
