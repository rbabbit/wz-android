// Display-only bridge to Warzone's own composite template-button renderer.
#if defined(__EMSCRIPTEN__)
#include <GLES3/gl3.h>
#include <cstdio>
#include <fstream>
#include <nlohmann/json.hpp>
#include "lib/ivis_opengl/piemode.h"
#include "lib/ivis_opengl/pieclip.h"
#include "lib/ivis_opengl/gfx_api.h"
#include "stats.h"
#include "template.h"
#include "research.h"
#include "structure.h"
#include "hci.h"

namespace MobileResearch152 {
static std::string lastNonce;
static void frame() {
    std::ifstream input("/tmp/wz-research-details-request.json"); if(!input)return;
    auto request=nlohmann::json::parse(input,nullptr,false);
    if(request.is_discarded()||!request.is_object()||!request.contains("nonce")||!request["nonce"].is_string())return;
    const auto nonce=request["nonce"].get<std::string>();
    if(nonce.empty()||nonce.size()>160||nonce==lastNonce)return;
    lastNonce=nonce;
    nlohmann::json result={{"nonce",nonce},{"player",selectedPlayer},{"topics",nlohmann::json::object()},{"labs",nlohmann::json::object()}};
    if(selectedPlayer<MAX_PLAYERS&&request.value("player",-1)==int(selectedPlayer)) {
        for(const auto &research:asResearch) {
            auto current=research.index>=0&&size_t(research.index)<asPlayerResList[selectedPlayer].size()?asPlayerResList[selectedPlayer][research.index].currentPoints:0;
            result["topics"][research.id.toUtf8()]={{"category",research.category.toUtf8()},{"stage",research.categoryProgress},{"stages",research.categoryMax},{"power",research.researchPower},{"points",research.researchPoints},{"currentPoints",current}};
        }
        for(auto *lab:apsStructLists[selectedPlayer])if(lab->pStructureType->type==REF_RESEARCH&&lab->status==SS_BUILT) {
            result["labs"][std::to_string(lab->id)]={{"rate",getBuildingResearchPoints(lab)},{"modules",lab->capacity}};
        }
    }
    const auto text=result.dump();if(FILE *f=fopen("/tmp/wz-research-details.json.tmp","wb")){fwrite(text.data(),1,text.size(),f);fclose(f);rename("/tmp/wz-research-details.json.tmp","/tmp/wz-research-details.json");}
}
}
namespace MobileUnitPreview151 {
static std::string lastNonce;
static GLuint framebuffer=0,colourTexture=0,depthBuffer=0;
static int targetWidth=0,targetHeight=0;
static void publish(const nlohmann::json &value) {
    const auto text=value.dump();
    if(FILE *file=fopen("/tmp/wz-unit-preview-result.json.tmp","wb")) {
        fwrite(text.data(),1,text.size(),file);fclose(file);
        rename("/tmp/wz-unit-preview-result.json.tmp","/tmp/wz-unit-preview-result.json");
    }
}
static bool resolve(const nlohmann::json &design,DROID_TEMPLATE &unit,std::string &error) {
    if(!design.is_object()||!design.contains("body")||!design["body"].is_string()
        ||!design.contains("propulsion")||!design["propulsion"].is_string()
        ||!design.contains("turrets")||!design["turrets"].is_array()||design["turrets"].size()>MAX_WEAPONS) {error="incomplete-template";return false;}
    const auto body=design["body"].get<std::string>(),prop=design["propulsion"].get<std::string>();
    if(body.empty()||prop.empty()||body.size()>128||prop.size()>128){error="incomplete-template";return false;}
    const auto *bodyPart=getCompStatsFromName(WzString::fromUtf8(body.c_str())),*propPart=getCompStatsFromName(WzString::fromUtf8(prop.c_str()));
    if(!bodyPart||!propPart||bodyPart->compType!=COMP_BODY||propPart->compType!=COMP_PROPULSION){error="component-missing";return false;}
    const int b=bodyPart->index,p=propPart->index;
    if(b<=0||p<=0||b>255||p>255||size_t(b)>=asBodyStats.size()||size_t(p)>=asPropulsionStats.size()){error="component-missing";return false;}
    unit.asParts[COMP_BODY]=b;unit.asParts[COMP_PROPULSION]=p;
    if(asBodyStats[b].droidTypeOverride!=DROID_ANY)unit.droidType=asBodyStats[b].droidTypeOverride;
    COMPONENT_TYPE first=COMP_NUMCOMPONENTS;
    for(const auto &entry:design["turrets"]) {
        if(!entry.is_string()||entry.get_ref<const std::string&>().size()>128){error="component-missing";return false;}
        const auto id=entry.get<std::string>();
        auto *part=getCompStatsFromName(WzString::fromUtf8(id.c_str()));
        if(!part||part->compType==COMP_BODY||part->compType==COMP_PROPULSION||part->compType>=COMP_NUMCOMPONENTS){error="component-missing";return false;}
        if(first!=COMP_NUMCOMPONENTS&&first!=part->compType){error="incompatible-template";return false;}
        first=part->compType;
        const int index=part->index;
        if(index<=0){error="component-missing";return false;}
        if(part->droidTypeOverride!=DROID_ANY)unit.droidType=part->droidTypeOverride;
        if(part->compType==COMP_WEAPON)unit.asWeaps[unit.numWeaps++]=index;
        else {
            if(design["turrets"].size()!=1||index>255){error="incompatible-template";return false;}
            unit.asParts[part->compType]=index;
        }
    }
    // The same local completion used by intValidTemplate; no availability/research changes.
    if(unit.asParts[COMP_BRAIN]) {
        const auto *weapon=unit.getBrainStats()->psWeaponStat;
        if(!weapon){error="component-missing";return false;}
        unit.numWeaps=1;unit.asWeaps[0]=weapon-asWeaponStats.data();
    }
    if(!unit.asParts[COMP_SENSOR])unit.asParts[COMP_SENSOR]=aDefaultSensor[selectedPlayer];
    if(!unit.asParts[COMP_ECM])unit.asParts[COMP_ECM]=aDefaultECM[selectedPlayer];
    if(!unit.asParts[COMP_REPAIRUNIT])unit.asParts[COMP_REPAIRUNIT]=aDefaultRepair[selectedPlayer];
    unit.droidType=droidTemplateType(&unit);
    if(unsigned(unit.numWeaps)>asBodyStats[b].weaponSlots){error="incompatible-template";return false;}
    // Preserve an existing exact native template's complete defaults and special identity.
    enumerateTemplates(selectedPlayer,[&](DROID_TEMPLATE *candidate){
        if(candidate->asParts[COMP_BODY]!=b||candidate->asParts[COMP_PROPULSION]!=p||candidate->numWeaps!=unit.numWeaps)return true;
        for(int i=0;i<unit.numWeaps;++i)if(candidate->asWeaps[i]!=unit.asWeaps[i])return true;
        for(auto type:{COMP_CONSTRUCT,COMP_BRAIN,COMP_SENSOR,COMP_ECM,COMP_REPAIRUNIT})
            if(candidate->asParts[type]!=unit.asParts[type])return true;
        unit=*candidate;return false;
    });
    return true;
}
static bool target(int width,int height) {
    if(framebuffer&&targetWidth==width&&targetHeight==height)return true;
    if(framebuffer)glDeleteFramebuffers(1,&framebuffer);
    if(colourTexture)glDeleteTextures(1,&colourTexture);
    if(depthBuffer)glDeleteRenderbuffers(1,&depthBuffer);
    GLint texture=0,renderbuffer=0;glGetIntegerv(GL_TEXTURE_BINDING_2D,&texture);glGetIntegerv(GL_RENDERBUFFER_BINDING,&renderbuffer);
    glGenFramebuffers(1,&framebuffer);glBindFramebuffer(GL_FRAMEBUFFER,framebuffer);
    glGenTextures(1,&colourTexture);glBindTexture(GL_TEXTURE_2D,colourTexture);
    glTexImage2D(GL_TEXTURE_2D,0,GL_RGBA,width,height,0,GL_RGBA,GL_UNSIGNED_BYTE,nullptr);
    glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
    glFramebufferTexture2D(GL_FRAMEBUFFER,GL_COLOR_ATTACHMENT0,GL_TEXTURE_2D,colourTexture,0);
    glGenRenderbuffers(1,&depthBuffer);glBindRenderbuffer(GL_RENDERBUFFER,depthBuffer);
    glRenderbufferStorage(GL_RENDERBUFFER,GL_DEPTH_COMPONENT16,width,height);
    glFramebufferRenderbuffer(GL_FRAMEBUFFER,GL_DEPTH_ATTACHMENT,GL_RENDERBUFFER,depthBuffer);
    const bool ok=glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE;
    glBindTexture(GL_TEXTURE_2D,texture);glBindRenderbuffer(GL_RENDERBUFFER,renderbuffer);
    targetWidth=ok?width:0;targetHeight=ok?height:0;return ok;
}
}

void mobileUnitPreviewFrame151() {
    MobileResearch152::frame();
    using namespace MobileUnitPreview151;
    FILE *file=fopen("/tmp/wz-unit-preview-request.json","rb");if(!file)return;
    char bytes[8193];const size_t count=fread(bytes,1,sizeof(bytes),file);fclose(file);if(count>=sizeof(bytes))return;
    const auto request=nlohmann::json::parse(bytes,bytes+count,nullptr,false);
    if(!request.is_object()||!request.contains("nonce")||!request["nonce"].is_string()||!request.contains("key")||!request["key"].is_string())return;
    const auto nonce=request["nonce"].get<std::string>(),key=request["key"].get<std::string>();
    if(nonce.empty()||nonce.size()>160||key.size()>4096||nonce==lastNonce)return;
    lastNonce=nonce;nlohmann::json result={{"nonce",nonce},{"key",key},{"ok",false}};
    if(selectedPlayer>=MAX_PLAYERS||!request.contains("player")||!request["player"].is_number_integer()||request["player"]!=selectedPlayer){result["reason"]="player-changed";publish(result);return;}
    DROID_TEMPLATE unit;std::string error;
    STRUCTURE *lab=nullptr; const STRUCTURE_STATS *building=nullptr;
    if(request.contains("design")&&request["design"].contains("structureId")&&request["design"]["structureId"].is_number_unsigned()) {
        const auto id=request["design"]["structureId"].get<unsigned>();
        for(auto *s:apsStructLists[selectedPlayer])if(s->id==id&&s->pStructureType->type==REF_RESEARCH&&s->status==SS_BUILT){lab=s;break;}
        if(!lab){result["reason"]="laboratory-missing";publish(result);return;}
    }else if(request.contains("design")&&request["design"].contains("structure")&&request["design"]["structure"].is_string()) {
        const auto id=request["design"]["structure"].get<std::string>();
        if(!id.empty()&&id.size()<=128)for(unsigned i=0;i<numStructureStats;++i)if(asStructureStats[i].id.toUtf8()==id){building=&asStructureStats[i];break;}
        if(!building){result["reason"]="structure-stats-missing";publish(result);return;}
    }else if(!request.contains("design")||!resolve(request["design"],unit,error)){result["reason"]=error;publish(result);return;}
    GLint viewport[4],draw=0,read=0,pack=4;GLfloat clear[4],depthRange[2],clearDepth=1;GLboolean depthMask=GL_TRUE;
    glGetIntegerv(GL_VIEWPORT,viewport);glGetIntegerv(GL_DRAW_FRAMEBUFFER_BINDING,&draw);glGetIntegerv(GL_READ_FRAMEBUFFER_BINDING,&read);
    glGetIntegerv(GL_PACK_ALIGNMENT,&pack);glGetFloatv(GL_COLOR_CLEAR_VALUE,clear);glGetFloatv(GL_DEPTH_CLEAR_VALUE,&clearDepth);glGetFloatv(GL_DEPTH_RANGE,depthRange);glGetBooleanv(GL_DEPTH_WRITEMASK,&depthMask);
    const bool scissor=glIsEnabled(GL_SCISSOR_TEST);const int ox=rendSurface.xcentre,oy=rendSurface.ycentre;
    const int width=pie_GetVideoBufferWidth(),height=pie_GetVideoBufferHeight(),side=std::min({building?512:256,width,height});
    bool ok=side>=64&&target(width,height);
    std::vector<unsigned char> pixels(size_t(std::max(0,side))*std::max(0,side)*4);
    int minX=side,minY=side,maxX=-1,maxY=-1;
    if(ok) {
        glBindFramebuffer(GL_FRAMEBUFFER,framebuffer);glViewport(0,0,width,height);glDisable(GL_SCISSOR_TEST);glPixelStorei(GL_PACK_ALIGNMENT,1);
        pie_SetGeometricOffset(side/2,side/2);pie_BeginInterface();
        const Vector3i rotation(-30,45,0),position(0,0,BUTTON_DEPTH);
        int scale=DROID_BUT_SCALE*(building?12:6);
        if(unit.droidType==DROID_TRANSPORTER)scale/=2;
        else if(unit.droidType==DROID_SUPERTRANSPORTER)scale/=3;
        for(int attempt=0;attempt<(building?6:3);++attempt) {
            glDepthMask(GL_TRUE);glClearColor(0,0,0,0);glClearDepthf(1);glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT);
            glDepthMask(depthMask);glClearColor(clear[0],clear[1],clear[2],clear[3]);glClearDepthf(clearDepth);
            if(building)displayStructureStatButton(building,&rotation,&position,scale);else if(lab)displayStructureButton(lab,&rotation,&position,scale);else displayComponentButtonTemplate(&unit,&rotation,&position,scale);
            glReadPixels(0,height-side,side,side,GL_RGBA,GL_UNSIGNED_BYTE,pixels.data());
            minX=side;minY=side;maxX=maxY=-1;
            for(int y=0;y<side;++y)for(int x=0;x<side;++x)if(pixels[(size_t(y)*side+x)*4+3]>16){minX=std::min(minX,x);maxX=std::max(maxX,x);minY=std::min(minY,y);maxY=std::max(maxY,y);}
            if(maxX<0||(minX>2&&minY>2&&maxX<side-3&&maxY<side-3))break;
            scale/=2;
        }
        ok=maxX>=minX&&maxY>=minY&&minX>0&&minY>0&&maxX<side-1&&maxY<side-1;
    }
    pie_SetGeometricOffset(ox,oy);gfx_api::context::get().set_depth_range(depthRange[0],depthRange[1]);
    glBindFramebuffer(GL_DRAW_FRAMEBUFFER,draw);glBindFramebuffer(GL_READ_FRAMEBUFFER,read);glViewport(viewport[0],viewport[1],viewport[2],viewport[3]);glPixelStorei(GL_PACK_ALIGNMENT,pack);
    if(scissor)glEnable(GL_SCISSOR_TEST);else glDisable(GL_SCISSOR_TEST);
    if(ok) {
        const int w=maxX-minX+1,h=maxY-minY+1;std::vector<unsigned char> crop(size_t(w)*h*4);
        for(int y=0;y<h;++y)std::copy_n(pixels.data()+(size_t(maxY-y)*side+minX)*4,size_t(w)*4,crop.data()+size_t(y)*w*4);
        if(FILE *output=fopen("/tmp/wz-unit-preview-result.rgba.tmp","wb")) {
            fwrite(crop.data(),1,crop.size(),output);fclose(output);rename("/tmp/wz-unit-preview-result.rgba.tmp","/tmp/wz-unit-preview-result.rgba");
            result["ok"]=true;result["width"]=w;result["height"]=h;result["player"]=selectedPlayer;result["colour"]=getPlayerColour(selectedPlayer);
            if(building){result["statId"]=building->id.toUtf8();}
            else if(lab){result["structureId"]=lab->id;result["statId"]=lab->pStructureType->id.toUtf8();}
            else {
            result["droidType"]=int(unit.droidType);result["body"]=unit.getBodyStats()->id.toUtf8();result["propulsion"]=unit.getPropulsionStats()->id.toUtf8();
            auto equipment=nlohmann::json::array();if(unit.asParts[COMP_BRAIN])equipment.push_back(unit.getBrainStats()->id.toUtf8());
            else if(unit.numWeaps)for(int i=0;i<unit.numWeaps;++i)equipment.push_back(unit.getWeaponStats(i)->id.toUtf8());
            else for(auto type:{COMP_CONSTRUCT,COMP_SENSOR,COMP_ECM,COMP_REPAIRUNIT})if(unit.asParts[type]){auto *part=getCompStatsFromName(WzString::fromUtf8(request["design"]["turrets"].empty()?"":request["design"]["turrets"][0].get<std::string>().c_str()));if(part&&part->compType==type)equipment.push_back(part->id.toUtf8());}
            result["equipment"]=equipment;
            }
        }else result["reason"]="preview-write-failed";
    }else {result["reason"]="preview-render-failed";if(building)result["bounds"]={{"left",minX},{"right",maxX},{"top",minY},{"bottom",maxY},{"side",side}};}
    publish(result);
}
#else
void mobileUnitPreviewFrame151() {}
#endif
