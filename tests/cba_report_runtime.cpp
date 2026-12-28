// Compile the actual owner resolver, admission guards and report from each map.
#include <array>
#include <cassert>
#include <cmath>
#include <map>
#include <string>
#include <vector>
using std::string;
using std::vector;
string operator+(const string &a, int b) { return a + std::to_string(b); }
string operator+(const string &a, float b) { return a + std::to_string(b); }

constexpr int cPopulation=110, cAttributeMilitaryPopulation=40, cAttributePopulationCap=4, cAttributeKills=20;
constexpr int cAttributePopulation=11, cAttributeUnitLimit=32;
int now=100, local=1;
std::map<int,vector<int>> arrays;
int xsArrayCreateInt(int size, int value, string) {
    int handle = int(arrays.size())+1;
    arrays[handle]=vector<int>(size,value);
    return handle;
}
int gCbaNextSpawnByColor=xsArrayCreateInt(9,0,"timer");
int gCbaUnitByCiv=xsArrayCreateInt(63,-1,"units");
int gCbaCapByCiv=xsArrayCreateInt(63,0,"limits");
int gCbaIntervalByCiv=xsArrayCreateInt(63,0,"intervals");
int xsArrayGetInt(int h,int i) { return arrays.at(h).at(i); }
void xsArraySetInt(int h,int i,int v) { arrays.at(h).at(i)=v; }
int xsArrayGetSize(int h) { return int(arrays.at(h).size()); }
std::array<int,256> vars;
std::array<int,9> civ;
std::array<bool,9> playing;
std::array<int,9> mappedOwner;
int xsGetWorldPlayerId(int selector) { return mappedOwner.at(selector); }
std::array<std::map<int,float>,9> resources;
std::map<int,int> living;
int xsTriggerVariable(int key) { return vars.at(key); }
int xsGetPlayerCivilization(int p) { return civ.at(p); }
bool xsGetPlayerInGame(int p) { return playing.at(p); }
float xsPlayerAttribute(int p,int key) { return resources.at(p).at(key); }
float xsGetObjectAttribute(int p,int type,int key) {
    assert(p>=1 && p<=8 && key==cPopulation);
    return -1.f;
}
int xsCeilToInt(float n) { return int(std::ceil(n)); }
int xsGetGameTime(){ return now; }
bool xsDoesUnitExist(int ref){ return living.count(ref)>0; }
int xsGetUnitHitpoints(int ref){ return living.at(ref)==-1 ? 0 : 500; }
int xsGetUnitOwner(int ref){ return living.at(ref); }
std::map<int,int> unitTypes;
int xsGetUnitObjectId(int ref) { return unitTypes.at(ref); }
std::vector<int> builders;
int xsGetUnitClass(int ref) {return ref==930 ? 906 : 904;}
int xsGetPlayerUnitIds(int owner, int type, int handle) {
    if (type==904) {
        assert(owner>=1 && owner<=8);
        arrays.at(handle)=builders;
        return handle;
    }
    assert(owner == 8 && type == -1);
    auto &refs = arrays.at(handle);
    refs.clear();
    for (auto [ref, id] : unitTypes) refs.push_back(ref);
    return handle;
}
int xsUnsyncGetLocalPlayerId(){ return local; }
vector<string> chat;
void xsChatData(string text){ assert(text.size()<=115); chat.push_back(text); }

#include "cba-report.h"

bool has(int i,string text) { return chat.at(i).find(text)!=string::npos; }
void (*report[])(void)={nullptr,cbaReadReportP1,cbaReadReportP2,cbaReadReportP3,cbaReadReportP4,
                        cbaReadReportP5,cbaReadReportP6,cbaReadReportP7,cbaReadReportP8};

int main() {
    initTables();
    // Vary native selectors, XS owners and colors independently. No protected
    // endpoint needs to be occupied, alive or in the original lobby order.
    assert(!cbaValidRearOwner(0) && !cbaValidRearOwner(9));
    for (int color=1;color<=8;color++) {
        for (int selector=1;selector<=8;selector++) {
            for (int owner=1;owner<=8;owner++) {
                vars.fill(0); playing.fill(false); mappedOwner.fill(0);
                vars[39+color]=selector; vars[136+color]=1000+owner;
                mappedOwner[selector]=owner; playing[owner]=true;
                assert(!cbaValidRearOwner(color));
                vars[120+color]=1;
                assert(cbaValidRearOwner(color));
                vars[47+color]=1;
                assert(!cbaValidRearOwner(color));
                vars[47+color]=0; playing[owner]=false;
                assert(!cbaValidRearOwner(color));
                playing[owner]=true; mappedOwner[selector]=owner%8+1;
                assert(!cbaValidRearOwner(color));
                mappedOwner[selector]=owner; vars[39+color]=9;
                assert(!cbaValidRearOwner(color));
                vars[39+color]=selector; vars[136+color]=0;
                assert(!cbaValidRearOwner(color));
            }
        }
    }
    vars.fill(0); playing.fill(false); mappedOwner.fill(0);
    vars[56]=1;
    for(int color=1;color<=8;color++) {
        int owner=9-color;
        vars[136+color]=1000+owner;
        vars[31+color]=1;
        vars[112+color]=1;
        playing[owner]=true;
        civ[owner]=1;
        resources[owner]={{4,200},{40,1},{20,0},{11,1},{32,200}};
        xsArraySetInt(gCbaNextSpawnByColor,color,105);
    }
    // Four Goths on each side. Their own three allies count once each.
    for(int color=1;color<=8;color++){ vars[120+color]=1; civ[9-color]=3; }
    for(int color=1;color<=8;color++){
        local=9-color; chat.clear(); cbaReadReport(color);
        assert(has(0,"Castles / 16s (+6s team)") && has(0,"Military 0/72"));
        int ally=(color==1 || color==5) ? color+1 : color-1;
        vars[47+ally]=1; chat.clear(); cbaReadReport(color);
        assert(has(0,"13s (+3s team)"));
        vars[47+ally]=0;
    }
    for(int color=1;color<=8;color++){ vars[120+color]=0; civ[9-color]=1; }
    // Idle, working, dead, missing, foreign and non-civilian references.
    builders={901,902,903,904,905,930};
    living[901]=8; living[902]=8; living[903]=-1; living[905]=7; living[930]=8;
    local=8; chat.clear(); cbaReadReport(1);
    assert(chat.size()==3 && has(2,"Builders alive 2") && has(2,"Idle Villager"));
    local=7; chat.clear(); cbaReadReport(1); assert(chat.empty());
    for(int r:builders) living.erase(r);
    builders.clear(); cbaReadReport(1);
    auto initialLiving=living;
    const auto initialArrays=arrays;
    const auto initialVars=vars;
    const auto initialResources=resources;
    for(int color=1;color<=8;color++) {
        for(local=0;local<=8;local++) {
            chat.clear();
            cbaReadReport(color);
            if(local!=9-color) { assert(chat.empty()); continue; }
            assert(chat.size()==2 && has(0,"HOLD") && has(0,"4 Castles / 9s"));
            assert(has(0,"Next wave in 5s") && has(0,"Military 0/"));
            assert(has(1,"0 kills") && has(1,"200 to Robin Hood"));
        }
    }
    assert(arrays==initialArrays && living==initialLiving && vars==initialVars && resources==initialResources);
    // DE repeatedly asserts the same multiplayer selection. A one-second
    // missed poll is still one press, and the next colour is independent.
    std::map<int,vector<int>> afterHold;
    for(local=0;local<=8;local++) {
        arrays=initialArrays; gCbaReportLastSeen=-1;
        vars[56]=0; cbaWaveHintTick(); vars[56]=1;
        chat.clear();
        for(now=100;now<=126;now++) {
            for(int color=1;color<=8;color++) {
                if(now==111 && color==3) continue;
                report[color](); report[color]();
            }
        }
        assert(chat.size()==(local==0 ? 0u : 2u));
        if(local!=0) assert(has(1,"Castle at 300"));
        now=129; report[1]();
        if(local==8) assert(chat.size()==4);
        else assert(chat.size()==(local==0 ? 0u : 2u));
        if(local==0) afterHold=arrays;
        assert(afterHold==arrays);
    }
    arrays=initialArrays; gCbaReportLastSeen=-1; now=100;
    // Native selectors, XS identities and scenario colours deliberately differ.
    for(int color=1;color<=8;color++) {
        int owner=9-color, selector=(color+2)%8+1;
        vars[39+color]=selector;
        assert(cbaProgressOwner(selector)==owner);
        for(int id=1;id<=62;id++) {
            civ[owner]=id;
            assert(cbaProgressCiv(selector)==id);
            assert(cbaSecondSmith(selector)==(id==11 || id==25 || id==29));
            for(int later=0;later<=1;later++) {
                int bound=later ? expectedImperial[id] : expectedCastle[id];
                for(int k : {0, bound-1, bound, bound+1, 5000}) {
                    resources[owner][20]=k;
                    assert(cbaAgeReady(selector,later)==(k>=bound));
                }
            }
        }
        for(int key : {31+color,39+color,136+color,56}) {
            int saved=vars[key]; vars[key]=0;
            assert(cbaProgressOwner(selector)==0 && !cbaAgeReady(selector,false));
            vars[key]=saved;
        }
        playing[owner]=false; assert(cbaProgressOwner(selector)==0); playing[owner]=true;
        civ[owner]=63; assert(!cbaAgeReady(selector,true) && !cbaAgeReady(selector,false));
        civ[owner]=1; resources[owner][20]=0;
    }
    local=8;
    for(int c=1;c<=62;c++) {
        civ[8]=c;
        int lim=xsArrayGetInt(gCbaCapByCiv,c);
        int interval=xsArrayGetInt(gCbaIntervalByCiv,c);
        if (c == 14) {
            assert(lim==60 && interval==11);
            resources[8][40]=109; // Includes heroes, support and other military.
            for (int i=0;i<59;i++) {
                unitTypes[200000+i] = i%2 ? 771 : 773;
                living[200000+i]=8;
            }
            unitTypes[300000]=771; living[300000]=7;  // Converted.
            unitTypes[300001]=773; living[300001]=-1; // Defeated.
            unitTypes[300002]=771;                    // No longer present.
            unitTypes[300003]=2750; living[300003]=8; // RAM commander.
            unitTypes[300004]=731; living[300004]=8;  // Khan.
            unitTypes[300005]=279; living[300005]=8;  // Backup.
            chat.clear(); cbaReadReport(1);
            assert(has(0,"Conquistadors 59/60") && has(0,"Next wave"));
            unitTypes[200059]=773; living[200059]=8;
            chat.clear(); cbaReadReport(1);
            assert(has(0,"Conquistadors 60/60") && has(0,"Waves paused"));
            living=initialLiving; unitTypes.clear();
            continue;
        }
        resources[8][40]=lim;
        chat.clear(); cbaReadReport(1);
        assert(chat.size()==2 && has(0,"Next wave") && has(0,"Castles / "+std::to_string(interval)+"s"));
        resources[8][40]=lim+1;
        chat.clear(); cbaReadReport(1);
        assert(has(0,"Waves paused") && has(0,"/"+std::to_string(lim)));
    }
    civ[8]=29; resources[8][4]=0.5; resources[8][40]=4.5;
    vars[89]=4;
    chat.clear(); cbaReadReport(1);
    assert(has(0,"Route 4") && has(0,"Military 3.5/") && has(0,"Next wave"));
    civ[8]=1;
    chat.clear(); cbaReadReport(1);
    assert(has(0,"Waiting for population"));
    resources[8][4]=100;
    resources[8][11]=200; resources[8][20]=5000;
    chat.clear(); cbaReadReport(1);
    assert(has(0,"Waiting for population") && has(1,"(no room)"));
    resources[8][11]=1; resources[8][20]=0;
    int bounds[]={0,200,400,600,800,1000,1500,2000,2501,3001,3500,5000};
    string names[]={"No hero waves","Robin Hood / 5s","Theodoric the Goth / 5s","Charles Martel / 5s",
                    "Harald Hardrada / 5s","Genghis Khan / 5s","Genghis Khan / 3s","Super Khan / 5s",
                    "Veteran Khan / 4s","Elite Khan / 4s","Elite Khan / 3s","Dual Elite Khans / 4s + 6s"};
    for(int i=0;i<12;i++) {
        resources[8][20]=bounds[i];
        chat.clear(); cbaReadReport(1);
        assert(has(1,names[i]));
        if(i>0) {
            resources[8][20]=bounds[i]-1;
            chat.clear(); cbaReadReport(1);
            assert(has(1,names[i-1]) && has(1,"1 to "));
            if(i==6 || i==10) assert(has(1,"1 to 3s spawns"));
        }
    }
    for(int k : {299,300,499,500}) {
        resources[8][20]=k; chat.clear(); cbaReadReport(1);
        assert(has(1,"Castle at 300")==(k<300));
        assert(has(1,"Imperial at 500")==(k>=300 && k<500));
    }
    vars[113]=0;
    resources[8][20]=2500;
    chat.clear(); cbaReadReport(1);
    assert(has(1,"Penguin OFF") && has(1,"1 to Veteran Khan"));
    resources[8][4]=0;
    vars[113]=3;
    chat.clear(); cbaReadReport(1);
    assert(has(1,"no room"));
    for(auto i=living.begin();i!=living.end();++i) if(i->second==8) i->second=-1;
    chat.clear(); cbaReadReport(1);
    assert(has(0,"No surviving Castles"));
    living=initialLiving;
    for(int which : {32,56,137}) {
        int saved=vars[which]; vars[which]=0;
        chat.clear(); cbaReadReport(1); assert(chat.empty());
        vars[which]=saved;
    }
    playing[8]=false; cbaReadReport(1); assert(chat.empty());
    playing[8]=true;

    // Two simultaneous stalls, with exactly the same bookkeeping on all clients.
    resources[7][40]=200;
    std::map<int,vector<int>> first;
    for(local=0;local<=8;local++) {
        arrays=initialArrays; gCbaWaveHintSeen=-1; gCbaReportLastSeen=-1;
        chat.clear();
        for(now=105;now<111;now++) cbaWaveHintTick();
        assert(chat.empty());
        for(now=111;now<=130;now++) cbaWaveHintTick();
        if(local==8) assert(chat.size()==1 && has(0,"population space"));
        else if(local==7) assert(chat.size()==1 && has(0,"Waves paused"));
        else assert(chat.empty());
        if(local==0) first=arrays;
        assert(first==arrays);
        for(int i=1;i<=8;i++) assert(xsArrayGetInt(gCbaWaveHintSeen,i)==(i<=2));
    }
    return 0;
}
