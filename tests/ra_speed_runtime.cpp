// Compiles the emitted XS state machine itself, with independent engine stubs.
#include <cassert>
#include <cmath>
#include <iostream>
#include <map>
#include <string>
#include <tuple>
#include <vector>
using std::string;
constexpr int cSetAttribute = 0, cMulAttribute = 5, cMovementSpeed = 5, cAttackReloadTime = 10, cAttackDelay = 41;
constexpr int cSetUnitAttribute = 10;
struct Individual {
    int owner, id, hp;
    std::map<int,float> duration;
};
std::map<int, Individual> individuals;
int individualWrites = 0;
std::vector<std::vector<int>> arrays;
std::vector<std::vector<float>> delays;
int frameStorage = 0; // 0 = fraction, 1 = truncate, 2 = nearest
std::map<int, int> vars;
std::map<std::tuple<int,int,int>, float> attributes;
std::vector<string> chats;
int now = 0, calls = 0;
int owners[9] = {0,7,2,5,8,3,1,4,6};
bool inGame[9] = {false,true,true,true,true,true,true,true,true};
int xsArrayCreateInt(int size, int initial, string) {
    arrays.emplace_back(size,initial); return arrays.size()-1;
}
int xsArrayCreateFloat(int size, float initial, string) {
    delays.emplace_back(size,initial); return delays.size()-1;
}
float xsArrayGetFloat(int array, int index) {return delays.at(array).at(index);}
void xsArraySetFloat(int array, int index, float value) {delays.at(array).at(index)=value;}
int xsArrayGetInt(int array, int index) {return arrays.at(array).at(index);}
int xsArrayGetSize(int array) {return int(arrays.at(array).size());}
int xsGetPlayerUnitIds(int owner, int type, int array) {
    assert(type == -1 && owner >= 1 && owner <= 8);
    auto &list = arrays.at(array);
    list.clear();
    for (auto &[ref,u]:individuals) if (u.owner==owner || ref==107) list.push_back(ref);
    list.push_back(-1);
    return array;
}
bool xsDoesUnitExist(int ref) {return individuals.count(ref)>0;}
int xsGetUnitOwner(int ref) {return individuals.at(ref).owner;}
int xsGetUnitObjectId(int ref) {return individuals.at(ref).id;}
int xsGetUnitHitpoints(int ref) {return individuals.at(ref).hp;}
float xsGetUnitAttribute(int ref, int attr, int) {return individuals.at(ref).duration.at(attr);}
void xsArraySetInt(int array, int index, int value) {arrays.at(array).at(index)=value;}
int xsTriggerVariable(int id) {return vars[id];}
void xsSetTriggerVariable(int id, int value) {vars[id]=value;}
int xsGetGameTime() {return now;}
bool xsGetPlayerInGame(int owner) {return inGame[owner];}
int cbaWorldPlayerForColor(int color) {return owners[color];}
int localPlayer = 0;
constexpr int cAttributeKills = 20;
float kills[9] = {};
int xsUnsyncGetLocalPlayerId() { return localPlayer; }
int xsCeilToInt(float n) {return int(std::ceil(n));}
float xsPlayerAttribute(int owner, int attribute) {
    assert(owner >= 1 && owner <= 8 && attribute == cAttributeKills);
    return kills[owner];
}
void xsChatData(string text) {chats.push_back(text);}
float initialDelay(int owner, int unit) {
    if (!frameStorage) return 0.6f;
    if (unit == 530) return 10;
    if (unit == 731) return 0;
    return (unit + 17*owner) % 33;
}
float xsGetObjectAttribute(int owner, int unit, int attr) {
    assert(owner>0 && owner<=8);
    auto key=std::make_tuple(owner,unit,attr);
    if (attr!=cAttackDelay) return attributes.at(key);
    return attributes.emplace(key,initialDelay(owner,unit)).first->second;
}
void xsEffectAmount(int kind, int unit, int attr, double factor, int owner) {
    if (kind==cSetUnitAttribute) {
        auto &live=individuals.at(unit);
        assert(live.owner==owner && live.hp>0);
        live.duration.at(attr)=factor;
        ++individualWrites;
        return;
    }
    assert(kind==cMulAttribute || (kind==cSetAttribute && attr==cAttackDelay));
    assert(unit>=0 && owner>0 && owner<=8 && inGame[owner]);
    assert(attr==cMovementSpeed || attr==cAttackReloadTime || attr==cAttackDelay);
    auto key=std::make_tuple(owner,unit,attr);
    if (!attributes.count(key)) attributes[key]=(attr==5 ? 0.9 : attr==10 ? 2.4 : initialDelay(owner,unit));
    if (attr==cAttackDelay && frameStorage && kind==cMulAttribute) factor=int(factor);
    if (kind==cSetAttribute) attributes[key]=factor;
    else attributes[key]*=factor;
    if (attr==cAttackDelay && frameStorage)
        attributes[key]=frameStorage==1 ? std::floor(attributes[key]) : std::round(attributes[key]);
    ++calls;
}
// GENERATED_RUNTIME

void clear() {
    arrays.clear(); delays.clear(); vars.clear(); attributes.clear(); chats.clear(); calls=0; now=0;
    gCbaHeroAnnounced=-1;
    gRaSpeedSeenLoss=gRaSpeedUntil=gRaSpeedApplied=gRaSpeedRefs=-1;
    individuals.clear(); individualWrites=0;
    cbaSpeedTick(); assert(calls==0); // Guard against an early rule before main.
    cbaSpeedInitialize(); cbaSpeedInitialize(); assert(arrays.size()==3 && delays.size()==1);
    for (int owner=1;owner<=8;++owner) inGame[owner]=true;
    for (int color=1;color<=8;++color) {
        vars[120+color]=1; vars[47+color]=0; vars[112+color]=3; kills[color]=0;
    }
}
bool boosted(int color) {return xsArrayGetInt(gRaSpeedApplied,owners[color])==1;}
void closeSlot(int color) {vars[120+color]=0; vars[47+color]=1;}
void lose(int color) {vars[47+color]=1;}
void checkFactors(int owner, double movement, double fire) {
    bool found=false;
    for (auto &entry:attributes) if (std::get<0>(entry.first)==owner) {
        found=true;
        int attr=std::get<2>(entry.first);
        double expected=attr==5 ? 0.9*movement : (attr==10 ? 2.4 : 0.6)/fire;
        assert(std::abs(entry.second-expected)<1e-4);
    }
    assert(found);
}
void heroMessages() {
    const int unlocks[] = {200,400,600,800,1000,1500,2000,2501,3001,3500,5000};
    const string titles[] = {"Robin Hood","Theodoric","Charles Martel","Harald Hardrada",
        "Genghis Khan","Genghis Khan","Super Khan","Veteran Khan","Elite Khan",
        "Elite Khan","Dual Elite Khans"};
    // Different clients see only their own notices, but save identical tier state.
    std::vector<int> recorded;
    for (localPlayer=0;localPlayer<=8;++localPlayer) {
        clear();
        for(int color=1;color<=8;++color) kills[owners[color]]=unlocks[color-1];
        cbaHeroNotices();
        assert(chats.empty() && gCbaHeroAnnounced==-1);
        vars[56]=1;
        cbaHeroNotices(); cbaHeroNotices();
        assert(chats.size()==(localPlayer==0 ? 0U : 1U));
        for(int color=1;color<=8;++color) if(owners[color]==localPlayer)
            assert(chats[0].find(titles[color-1])!=string::npos);
        if(!localPlayer) recorded=arrays.at(gCbaHeroAnnounced);
        assert(arrays.at(gCbaHeroAnnounced)==recorded && calls==0);
    }
    clear(); vars[56]=1; localPlayer=owners[8];
    for (int i=0;i<11;++i) {
        kills[localPlayer]=unlocks[i]-0.25f; cbaHeroNotices();
        assert(chats.size()==static_cast<size_t>(i));
        kills[localPlayer]=unlocks[i]; cbaHeroNotices(); cbaHeroNotices();
        assert(chats.size()==static_cast<size_t>(i+1) && chats.back().find(titles[i])!=string::npos);
    }
    assert(chats[6].find("2,000-2,500 kills | Super Khan every 5s | +180 HP, +15 pierce attack")!=string::npos);
    assert(chats[7].find("2,501-3,000 kills | Veteran Khan every 4s | +210 HP, +25 pierce attack")!=string::npos);
    assert(chats[8].find("3,001-3,499 kills | Elite Khan every 4s | +250 HP, +50 pierce attack, 8 range")!=string::npos);
    assert(chats[9].find("3,500-4,999 kills | Elite Khan every 3s")!=string::npos);
    assert(chats[10].find("5,000+ kills | Dual Elite Khans | One every 4s and one every 6s")!=string::npos);
    kills[localPlayer]=200; cbaHeroNotices();
    kills[localPlayer]=8000; cbaHeroNotices(); assert(chats.size()==11);

    clear(); vars[56]=1; localPlayer=owners[5]; vars[117]=0;
    kills[localPlayer]=3001; inGame[localPlayer]=false;
    cbaHeroNotices(); assert(chats.empty());
    inGame[localPlayer]=true; int saved=owners[5]; owners[5]=0;
    cbaHeroNotices(); assert(chats.empty());
    owners[5]=saved; cbaHeroNotices(); cbaHeroNotices();
    assert(chats.size()==2 && chats[0].find("3,001-3,499")!=string::npos);
    assert(chats[1].find("Penguin")!=string::npos);
    vars[117]=3; cbaHeroNotices(); assert(chats.size()==2);
    lose(5); kills[localPlayer]=5000; cbaHeroNotices(); assert(chats.size()==2);
    clear(); vars[56]=1; closeSlot(5); kills[localPlayer]=5000;
    cbaHeroNotices(); assert(chats.empty());
}
void wholeFrameDelays() {
    for (int format : {1,2}) {
        frameStorage=format;
        clear();
        for (int cycle=0;cycle<3;++cycle) {
            for(int owner=1;owner<=8;++owner) cbaSpeedSetOwner(owner,true);
            int count=0;
            for (const auto &entry:attributes) {
                auto [owner,unit,attr]=entry.first;
                if (attr!=cAttackDelay) continue;
                ++count;
                float expected=std::ceil(initialDelay(owner,unit)*(1.0f/1.8f));
                assert(entry.second==expected);
            }
            assert(count==8*164);
            for (int owner=1;owner<=8;++owner) {
                for (int unit : {1225,1227,1252,1253}) {
                    assert(std::abs(attributes.at({owner,unit,cMovementSpeed})-1.8f)<1e-4);
                    assert(std::abs(attributes.at({owner,unit,cAttackReloadTime})-2.4f/1.8f)<1e-4);
                }
            }
            for(int owner=8;owner>=1;--owner) cbaSpeedSetOwner(owner,false);
            for (const auto &entry:attributes) {
                auto [owner,unit,attr]=entry.first;
                if (attr==cAttackDelay) assert(entry.second==initialDelay(owner,unit));
                if (attr==cMovementSpeed) assert(std::abs(entry.second-0.9f)<1e-4);
                if (attr==cAttackReloadTime) assert(std::abs(entry.second-2.4f)<1e-4);
            }
        }
        // An unrelated change between Rush windows becomes the new baseline.
        attributes[{owners[2],530,cAttackDelay}]=13;
        now=900; lose(1); cbaSpeedTick();
        now=1199; lose(3); cbaSpeedTick();
        now=1499; cbaSpeedTick();
        assert(xsGetObjectAttribute(owners[2],530,cAttackDelay)==13);
    }
    frameStorage=0;
}
void individualRush() {
    clear();
    int owner=owners[1];
    std::map<int,float> initial={{5,0.9f},{10,2.4f},{41,0.6f}};
    individuals[101]={owner,731,77,initial};
    individuals[102]={owner,279,103,initial};
    individuals[103]={owner,542,118,initial};
    individuals[104]={owner,4,15,initial};
    individuals[105]={owner,731,0,initial};
    individuals[107]={owners[6],731,84,initial};
    now=900; lose(4); cbaSpeedTick();
    assert(individualWrites==9);
    for (int ref:{101,102,103}) {
        auto &stats=individuals.at(ref).duration;
        assert(std::abs(stats.at(5)-1.8f)<1e-4 && std::abs(stats.at(10)-2.4f/1.8f)<1e-4);
    }
    individuals[109]={owner,731,15,individuals.at(101).duration}; // born during Rush
    now=986; lose(3); cbaSpeedTick();
    assert(individualWrites==9);
    individuals.erase(103);
    now=1286; cbaSpeedTick();
    assert(individualWrites==18 && individuals.at(101).hp==77);
    for (auto &[ref,u]:individuals) {
        for (const auto &[attr,value]:initial) assert(std::abs(u.duration.at(attr)-value)<1e-4);
    }
}
int main() {
    individualRush();
    wholeFrameDelays();
    heroMessages();
    clear(); closeSlot(2); closeSlot(4); closeSlot(6); closeSlot(7);
    now=899; lose(1); cbaSpeedTick(); assert(calls==0);
    now=900; cbaSpeedTick(); assert(calls==0); // No retroactive early loss.
    now=905; lose(5); cbaSpeedTick();
    assert(!boosted(3) && boosted(8) && vars[154]==300 && vars[153]==0); checkFactors(owners[8],2,1.8);
    int first=calls; for(now=906;now<1205;++now) cbaSpeedTick(); assert(calls==first);
    now=1205; cbaSpeedTick(); assert(!boosted(8) && vars[154]==0); checkFactors(owners[8],1,1);
    assert(chats.size()==2 && chats.back()=="[RA Speed] Team 2 rush ended.");
    first=calls; now=1400; cbaSpeedTick(); assert(calls==first && chats.size()==2);

    clear(); now=900; lose(1); lose(2); cbaSpeedTick();
    assert(boosted(3) && boosted(4) && !boosted(5));
    assert(chats.size()==1 && chats[0].find("Team 1 rush started:")!=string::npos);
    checkFactors(owners[3],2,1.8); checkFactors(owners[4],2,1.8);
    first=calls; now=1199; lose(3); cbaSpeedTick(); assert(calls==first+first/2);
    assert(xsArrayGetInt(gRaSpeedUntil,1)==1499 && boosted(4) && !boosted(3));
    assert(chats.size()==2 && chats[1].find("Team 1 rush refreshed:")!=string::npos);
    checkFactors(owners[4],2,1.8); // Refresh never re-multiplies the survivor.
    now=1200; cbaSpeedTick(); assert(boosted(4));
    now=1499; cbaSpeedTick(); assert(!boosted(4)); checkFactors(owners[4],1,1);

    clear(); now=900; lose(1); cbaSpeedTick();
    now=1000; lose(5); cbaSpeedTick();
    now=1200; cbaSpeedTick(); assert(!boosted(2) && boosted(6));
    now=1300; cbaSpeedTick(); assert(!boosted(6));

    clear(); int oldOwner=owners[3]; owners[3]=0; now=900; lose(1); cbaSpeedTick();
    owners[3]=oldOwner; now=1199; cbaSpeedTick(); assert(boosted(3));
    now=1200; cbaSpeedTick(); assert(!boosted(3)); checkFactors(owners[3],1,1);

    clear(); now=900; lose(1); cbaSpeedTick();
    // Multiplicative civilization/tech upgrades during the boost are retained.
    for(auto &entry:attributes) if(std::get<0>(entry.first)==owners[2]) entry.second*=1.1;
    now=1200; cbaSpeedTick();
    for(auto &entry:attributes) if(std::get<0>(entry.first)==owners[2]) {
        int attr=std::get<2>(entry.first);
        double expected=(attr==5 ? 0.9 : attr==10 ? 2.4 : 0.6)*1.1;
        assert(std::abs(entry.second-expected)<1e-4);
    }

    clear(); now=900; lose(1); cbaSpeedTick();
    now=910; lose(2); for(int c=5;c<=8;++c) lose(c);
    cbaSpeedTick(); assert(!boosted(3) && !boosted(4));
    assert(vars[153]==0 && vars[154]==0 && chats.size()==1);
    checkFactors(owners[3],1,1); // No new Rush on the decisive loss.

    clear(); now=900; lose(1); lose(2); lose(3); lose(4); cbaSpeedTick();
    assert(calls==0 && chats.empty()); // No survivor, no boost.
    for(int i=0;i<100;++i) {cbaSpeedSetOwner(owners[8],true); cbaSpeedSetOwner(owners[8],false);}
    checkFactors(owners[8],1,1); // Repeated cycles stay within engine float precision.
    std::cout << "Speed runtime contracts passed\n";
}
