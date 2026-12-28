// Compile the generated XS for both maps. Mock only calls across the engine boundary.
#include <cassert>
#include <cmath>
#include <map>
#include <set>
#include <tuple>
#include <vector>

struct vector {
    float x, y, z;
    vector(float a=0, float b=0, float c=-1) : x(a), y(b), z(c) {}
};
vector xsVectorSet(float x, float y, float z) { return vector(x,y,z); }
float xsVectorGetX(vector p) { return p.x; }
float xsVectorGetY(vector p) { return p.y; }
int xsCeilToInt(float v) { return int(std::ceil(v)); }
std::map<int, std::vector<int>> integers;
std::map<int, std::vector<vector>> vectors;
int handle=0;
int xsArrayCreateInt(int n, int v, const char*) {
    integers[++handle].assign(n,v);
    return handle;
}
int xsArrayCreateVector(int n, vector v, const char*) {
    vectors[++handle].assign(n,v);
    return handle;
}
int xsArrayGetSize(int a) { return int(integers.at(a).size()); }
int xsArrayGetInt(int a, int i) { return integers.at(a).at(i); }
void xsArraySetInt(int a,int i,int v) { integers.at(a).at(i)=v; }
void xsArrayResizeInt(int a,int n) { integers.at(a).resize(n); }
vector xsArrayGetVector(int a,int i) { return vectors.at(a).at(i); }
void xsArraySetVector(int a,int i,vector p) { vectors.at(a).at(i)=p; }

constexpr int cPlayerTypeComputer=3, cPlayerTypeHuman=1, cAttributeCurrentAge=6, cAvailableFlag=1;
constexpr int cDisabledFlag=2, cHitpoints=3, cMaxRange=4, cTrainLocation=5, cTrainTime=7;
int gCbaCapByCiv=-1, now=0, serial=0;
struct Seat {
    bool live=false;
    int type=cPlayerTypeHuman, civ=1, age=1;
    float room=200;
    std::map<int,int> location;
    std::set<int> techs;
};
struct Unit {
    int owner=0, id=0, kind=906;
    vector pos;
    float hp=100, maximum=100, range=1;
    int build=30, target=-1, activity=-1, garrison=-1;
};
struct Command {
    std::vector<int> ids;
    int action;
    vector point;
    int target;
};
std::map<int,Seat> seats;
std::map<int,int> variables;
std::map<int,Unit> units;
std::vector<Command> tasks, builds;
std::vector<std::pair<int,int>> train, research;
std::set<int> backup;
int xsTriggerVariable(int i) { return variables[i]; }
int xsGetGameTime() { return now; }
bool xsGetPlayerInGame(int p) { return seats.at(p).live; }
int xsGetPlayerType(int p) { return seats.at(p).type; }
int xsGetPlayerCivilization(int p) { return seats.at(p).civ; }
int xsPlayerAttribute(int p, int a) { assert(a==cAttributeCurrentAge); return seats.at(p).age; }
int xsGetTechState(int t,int p) { return int(seats.at(p).techs.count(t)); }
float cbaPopulationRoom(int p) { return seats.at(p).room; }
bool cbaHasPopulationRoom(int p, int, int n) { return cbaPopulationRoom(p)>=n; }
bool cbaHasBackup(int c) { return backup.count(c)>0; }
void cbaPrepareBackup(int c);
bool xsDoesUnitExist(int r) { return units.count(r)>0; }
float xsGetUnitHitpoints(int r) { return units.at(r).hp; }
int xsGetUnitOwner(int r) { return units.at(r).owner; }
int xsGetUnitClass(int r) { return units.at(r).kind; }
int xsGetUnitObjectId(int r) { return units.at(r).id; }
vector xsGetUnitPosition(int r) { return units.at(r).pos; }
int xsGetUnitBuildPoints(int r) { return units.at(r).build; }
int xsGetPlayerUnitIds(int p, int kind, int a) {
    assert(kind==-1);
    auto &row=integers.at(a);
    row.clear();
    for (auto &[r,u]:units) if (u.owner==p) row.push_back(r);
    return a;
}
float xsGetUnitProperty(int r,int key,int) {
    auto &u=units.at(r);
    if (key==10004) return 70;
    if (key==5) return float(u.garrison);
    if (key==10009) return float(u.activity);
    assert(key==10007);
    return float(u.target);
}
float xsGetUnitAttribute(int r,int key,int) {
    auto &u=units.at(r);
    if (key==cHitpoints) return u.maximum;
    if (key==cMaxRange) return u.range;
    assert(key==cTrainTime);
    return 30;
}
int xsGetObjectAttribute(int p, int id, int key) {
    auto &locations=seats.at(p).location;
    if (key==cAvailableFlag) return int(locations.count(id));
    if (key==cDisabledFlag) return 0;
    assert(key==cTrainLocation);
    return locations.at(id);
}
void owned(int ref) {
    auto &s=seats.at(xsGetUnitOwner(ref));
    assert(s.live && s.type==cPlayerTypeComputer && xsGetUnitHitpoints(ref)>0);
}
void xsTaskUnits(int a,int action,vector p,int target,bool shift,bool form,bool unload,int patrol) {
    assert(!shift && !form && !unload && patrol==-1);
    assert(xsArrayGetSize(a)>0 && xsArrayGetSize(a)<=32);
    for (auto r:integers.at(a)) owned(r);
    tasks.push_back({integers.at(a),action,p,target});
}
void xsBuildUnit(int a,int id,vector p,vector end,bool shift,bool form) {
    assert(end.x==-1 && end.y==-1 && !shift && !form);
    assert(xsArrayGetSize(a)>0 && xsArrayGetSize(a)<=8);
    for (auto r:integers.at(a)) { owned(r); assert(xsGetUnitClass(r)==904); }
    builds.push_back({integers.at(a),id,p,-1});
}
void xsTrainObject(int r,int id,int n) {
    owned(r);
    assert(n==1);
    train.emplace_back(r,id);
}
void xsInitiateResearch(int r,int t) { owned(r); research.emplace_back(r,t); }

#include "cba-tactician.h"

void cbaPrepareBackup(int c) {
    int p=cbaWorldPlayerForColor(c);
    assert(tacComputer(c) && variables[144+c]==1);
    if (seats.at(p).room<6) return;
    backup.insert(c);
    variables[144+c]=2;
}

void reset() {
    integers.clear(); vectors.clear(); handle=0;
    variables.clear(); units.clear(); seats.clear(); tasks.clear(); builds.clear();
    backup.clear(); research.clear(); train.clear();
    now=10; serial=800000;
    gTacClock=-10; gTacData=-1;
    gCbaCapByCiv=xsArrayCreateInt(63,0,"caps");
    initCaps(); tacInit();
    variables[56]=1;
}
int create(int c, int id, int kind, vector p, int r=-1) {
    if (r<0) r=++serial;
    assert(!units.count(r));
    units[r]={cbaWorldPlayerForColor(c),id,kind,p};
    return r;
}
void occupy(int c, bool computer=true) {
    // Deliberately different world owner and lobby colour.
    int p=9-c;
    seats[p].live=true;
    seats[p].type=computer?cPlayerTypeComputer:cPlayerTypeHuman;
    variables[136+c]=1000+p;
    variables[31+c]=1;
    variables[144+c]=1;
    for (int i=0;i<4;++i) {
        int r=create(c,82,903,tacPoint(c,0,-6+4*i),tacGet(c,tCastle0+i));
        units[r].hp=units[r].maximum=4800;
    }
    for (int i=0;i<3;++i) {
        int r=create(c,64,903,tacPoint(c,20.5f,4*i-4),tacGet(c,tGate0+i));
        units[r].hp=units[r].maximum=4000;
    }
    create(c,c==1?838:434,925,tacPoint(c,-13),tacGet(c,tKing));
    create(c,548,913,tacPoint(c,-15),tacGet(c,tMarker));
    create(c,103,903,tacPoint(c,-14),tacGet(c,tSmith));
    create(c,209,903,tacPoint(c,-14),tacGet(c,tUniversity));
}
void army(int c,int n) {
    for (int i=0;i<n;++i) create(c,74,906,tacPoint(c,8));
}
void tick(int seconds=5) { now+=seconds; tacTick(); }

void noHumanOrAbsentOrders() {
    reset();
    for (int c=1;c<=8;++c) {
        occupy(c,false);
        army(c,44);
        create(c,83,904,tacPoint(c,-3));
        seats[9-c].location={{12,83}};
        seats[9-c].techs={93};
    }
    tick(180);
    assert(tasks.empty() && builds.empty() && train.empty() && research.empty() && backup.empty());
    // A human who disconnects must never have outstanding orders inherited.
    seats[8].type=cPlayerTypeComputer;
    seats[1].live=false;
    tick();
    assert(!tacComputer(1) && tacOwner(8)==0 && tasks.empty() && builds.empty());
    reset(); occupy(8); occupy(3,false); army(8,40);
    variables[56]=0; tick(80); assert(tasks.empty());
    variables[56]=1; variables[31+8]=0; tick(); assert(tasks.empty());
    variables[31+8]=1; variables[47+8]=1; tick(); assert(tasks.empty());
    variables[47+8]=0; variables[136+8]=1000; tick(); assert(tasks.empty());
    variables[136+8]=1001; tick();
    assert(!tasks.empty() && tacGet(8,tTarget)==3 && tacGet(8,tOwner)==1);
    tasks.clear(); seats[1].type=cPlayerTypeHuman;
    tacSet(8,tLastOrder,-100); tacOrders(8); tick(25);
    assert(tasks.empty());
}

void allSeatAssignments() {
    // Reverse the world owners, mix every human/AI assignment, and give
    // everyone builders at home plus one worker in a teammate's courtyard.
    for (int mask=0; mask<256; ++mask) {
        reset();
        std::set<int> expected;
        int force=mask==255 ? 500 : 40;
        for (int c=1; c<=8; ++c) {
            bool bot=(mask & (1<<(c-1)))!=0;
            occupy(c,bot);
            if (bot) expected.insert(c);
            seats[9-c].civ=1+(8*mask+c-1)%62;
            seats[9-c].location={{12,83},{49,83},{87,83},{101,83}};
            army(c,force);
            create(c,83,904,tacPoint(c,9));
            create(c,293,904,tacPoint(c%2 ? c+1:c-1,11));
        }
        tick(35);
        std::set<int> commanded, construction, soldiers;
        int contest[3]={};
        for (const auto &order:tasks) {
            int color=9-xsGetUnitOwner(order.ids.front());
            assert(order.action==17 && order.target<0);
            commanded.insert(color);
            for (int ref:order.ids) {
                assert(9-xsGetUnitOwner(ref)==color && xsGetUnitClass(ref)==906);
                assert(soldiers.insert(ref).second);
            }
        }
        for (int c:commanded) {
            assert(tacGet(c,tLaunch)==force);
            int target=tacGet(c,tTarget);
            assert(target>=1 && target<=8 && tacTeam(c)!=tacTeam(target));
            if (tacGet(c,tPhase)==tHill) ++contest[tacTeam(c)];
            else assert(tacGet(c,tPhase)==tPush);
        }
        for (const auto &order:builds) {
            int color=9-xsGetUnitOwner(order.ids.front());
            assert(order.ids.size()==1 && tacCourt(xsGetUnitPosition(order.ids.front()))==color);
            assert(tacInsidePlot(color,order.point));
            construction.insert(color);
        }
        assert(contest[1]<=1 && contest[2]<=1 && backup.empty());
        assert(soldiers.size()==expected.size()*force);
        assert(commanded==expected && construction==expected);
    }
}

void onlyOwnCourtyard() {
    // All eight rotations, including the rear path by the Castle ends.
    for (int c=1;c<=8;++c) {
        reset(); occupy(c);
        int ally=c%4 ? c+1 : c-1;
        occupy(ally,false);
        int p=9-c;
        seats[p].location={{12,83},{49,83},{87,83},{101,83}};
        int first=create(c,83,904,tacPoint(c,-2,9.1f));
        int second=create(c,293,904,tacPoint(c,13));
        create(c,83,904,tacPoint(ally,10));
        create(ally,293,904,tacPoint(c,11));
        create(c,293,904,vector(72,72));
        assert(!tacWorkerAtHome(c,tacPoint(ally,5)));
        assert(!tacInsidePlot(c,tacPoint(c,10,0)));
        assert(!tacInsidePlot(c,tacPoint(c,24,4)));
        for (int other=1;other<=8;++other) for (int plot=0;plot<4;++plot) {
            vector pos=xsArrayGetVector(gTacPlots,4*other+plot);
            assert((c==other)==tacInsidePlot(c,pos));
            assert((c==other)==tacWorkerAtHome(c,pos));
        }
        int expected[]={12,49,87,101};
        for (int i=0;i<4;++i) {
            tick(21);
            assert(builds.size()==size_t(i+1));
            const auto &order=builds.back();
            assert(order.action==expected[i] && order.ids==std::vector<int>({first,second}));
            assert(tacInsidePlot(c,order.point));
            assert(tacDistance(order.point,tacPoint(c,i<2?10:15,(i%2)?4:-4))==0);
            if (i==0) continue; // A blocked first plot must not block the other three.
            int ref=create(c,order.action,903,order.point);
            units[ref].build=12;
            tick(21);
            assert(builds.size()==size_t(i+1) && tasks.back().target==ref);
            assert(tasks.back().ids==order.ids && tasks.back().action==0);
            units[ref].build=30;
        }
        tick(21);
        assert(builds.size()==5 && builds.back().action==12);
        // A lost ownership check, a corrupted plot or an allied foundation must fail closed.
        xsArraySetVector(gTacPlots,c*4,tacPoint(ally,10,-4));
        tick(21);
        assert(builds.size()==5);
        auto before=tasks.size();
        int friendly=create(ally,12,903,tacPoint(ally,10));
        tacSet(c,tDamaged,friendly);
        tacBuild(c);
        assert(tasks.size()==before);
        units[friendly].owner=p;
        tacBuild(c);
        assert(tasks.size()==before);
        units[tacGet(c,tGate1)].hp=800;
        tick(21);
        assert(tasks.back().target==tacGet(c,tGate1) && tasks.back().ids.size()==2);
        units[tacGet(c,tCastle2)].hp=180;
        tick(21);
        assert(tasks.back().target==tacGet(c,tCastle2));
        seats[p].type=cPlayerTypeHuman;
        auto count=tasks.size();
        tick(21);
        assert(tasks.size()==count && builds.size()==5);
    }
}

void backupAndWorkerSafety() {
    for(int c=1;c<=8;++c) {
        reset(); occupy(c); int foe=c>4?1:8; occupy(foe,false);
        int owner=9-c;
        seats[owner].location={{12,83},{49,83},{87,83},{101,83}};
        seats[owner].civ=3; seats[owner].age=2;
        int builder=create(c,83,904,tacPoint(c,11));
        int sheltered=create(c,293,904,tacPoint(c,-8));
        create(c,83,904,tacPoint(c,22));
        assert(!tacWorkerAtHome(c,tacPoint(c,22)));
        tick(88);
        assert(builds.size()==1 && builds.back().action==49 && builds.back().ids.size()==2);
        now+=3;
        int ram=create(foe,1258,913,tacPoint(c,15));
        tick();
        assert(backup.empty() && tasks.size()==1 && tasks.back().ids==std::vector<int>{builder});
        assert(tasks.back().action==1 && tacDistance(tasks.back().point,tacPoint(c,-8))==0);
        assert(units[sheltered].owner==owner);
        units.erase(ram); tick(); assert(backup.empty());
        create(foe,1258,913,tacPoint(c,24)); tick(); tick();
        assert(backup.empty()); // A ram passing outside an undamaged gate.
        seats[owner].age=3; tacSet(c,tNextPlot,0);
        tick(25);
        assert(builds.back().action==12);
        int hostile=create(foe,1258,913,tacPoint(c,16)); tick(); assert(backup.empty());
        units[hostile].hp=0; tick(); assert(backup.empty());
        units[hostile].hp=10; tick(); assert(backup.empty());
        tick(); assert(backup.count(c) && tacGet(c,tCalls)==1);
        tick(); assert(tacGet(c,tCalls)==1);
    }
}

void noEarlyBackupAndLastStand() {
    reset(); occupy(6); occupy(2,false);
    army(6,20);
    int owner=3;
    tick(90);
    assert(tacGet(6,tCount)==20 && tacGet(6,tCalls)==0 && backup.empty());
    // A stray scout at the gate and the immobile control ram do not count as a siege.
    int spy=create(2,448,912,tacPoint(6,24));
    tick();
    assert(tacGet(6,tThreat)==1 && tacGet(6,tSiege)==0 && backup.empty());
    for(int i=0;i<3;++i) units.erase(tacGet(6,tCastle0+i));
    tick();
    assert(tacComputer(6) && tacGet(6,tCastles)==1 && tacGet(6,tPhase)==tDefend);
    int ram=create(2,1258,913,tacPoint(6,15));
    seats[owner].room=5;
    tick();
    assert(tacGet(6,tPriority)==ram && backup.empty());
    assert(tasks.back().action==0 && tasks.back().target==ram);
    seats[owner].room=6;
    tick();
    assert(backup.count(6) && tacGet(6,tCalls)==1);
    backup.clear();
    variables[144+6]=0;
    units[tacGet(6,tCastle3)].hp=1;
    tick(22);
    assert(tacGet(6,tCalls)==1 && tacComputer(6));
    units.erase(ram); units.erase(spy); tick(28); tick(28);
    assert(tacGet(6,tPhase)==tPush && tacGet(6,tLaunch)>=16);
    tasks.clear();
    units[tacGet(6,tCastle3)].hp=0;
    tick(30);
    assert(tacGet(6,tCastles)==0 && !tacComputer(6) && tasks.empty());
}

void lostCastlesChangeTheMuster() {
    for (int c=1; c<=8; ++c) {
        reset(); occupy(c);
        int foe=c<=4?c+4:c-4;
        occupy(foe,false);
        seats[9-c].civ=4;
        army(c,16);
        tick(25);
        assert(tacGet(c,tCastles)==4 && tacNeed(c)==32 && tacGet(c,tPhase)==tGather);
        units.erase(tacGet(c,tCastle2));
        tick();
        assert(tacNeed(c)==32 && tacGet(c,tPhase)==tDefend);
        units.erase(tacGet(c,tCastle0));
        tick();
        assert(tacNeed(c)==16 && tacGet(c,tPhase)==tDefend && backup.empty());
        // Damage triggers a home defence even after the attacker retreats.
        tick(20);
        assert(tacGet(c,tPhase)==tRally);
        tick();
        assert(tacNeed(c)==16 && tacGet(c,tLaunch)==16 && tacGet(c,tTarget)==foe);
        units.erase(tacGet(c,tCastle3));
        units[tacGet(c,tCastle1)].hp=1;
        tick();
        assert(tacComputer(c) && tacGet(c,tCastles)==1);
        units.erase(tacGet(c,tCastle1));
        tasks.clear();
        tick(90);
        assert(!tacComputer(c) && tasks.empty());
    }
}

void musterCohortsAndFinish() {
    reset(); occupy(3); occupy(5,false); occupy(8,false);
    int p=6;
    for (int civ=1;civ<=62;++civ) {
        seats[p].civ=civ;
        tick();
        int need=tacNeed(3);
        assert(need>=14 && need<=32);
        variables[153]=30;
        assert(tacNeed(3)==(MODE_RAM?need:xsCeilToInt(need*0.75f)));
        variables[153]=0;
    }
    reset(); occupy(3); occupy(5,false); occupy(8,false);
    army(3,4); tick();
    assert(tacGet(3,tPhase)==tGather && tasks.empty());
    int control=create(3,639,906,tacPoint(3,-12));
    int passenger=create(3,74,906,tacPoint(3,5));
    units[passenger].garrison=tacGet(3,tCastle0);
    army(3,36);
    tick();
    assert(tacGet(3,tLaunch)==40 && tacGet(3,tTarget)==5);
    assert(tasks.size()==2 && tasks.front().ids.size()==32 && tasks.back().ids.size()==8);
    for (auto &order:tasks) {
        assert(order.action==17 && order.target==-1 && tacDistance(order.point,tacPoint(5,23))==0);
        for (int r:order.ids) {
            assert(r!=control && r!=passenger && xsGetUnitClass(r)==906);
            units[r].pos=tacPoint(5,22);
        }
    }
    army(3,4); tasks.clear();
    int gate=tacGet(5,tGate2);
    units[gate].hp=500;
    tick(16);
    assert(tacGet(3,tLastFocus)==gate);
    assert(!tasks.empty() && tasks.back().target==gate && tasks.back().action==0);
    for (auto &cmd:tasks) for (int ref:cmd.ids) assert(tacCourt(units[ref].pos)!=3);
    units.erase(gate);
    int castle=tacGet(5,tCastle3);
    units[castle].hp=900;
    tasks.clear();
    tick(12);
    assert(tacGet(3,tLastFocus)==castle && tasks.back().target==castle);
    for(auto &u:units) if(u.second.id==74 && tacCourt(u.second.pos)==5) {
        u.second.target=castle;
        u.second.activity=600;
    }
    tasks.clear(); tick(20);
    assert(tasks.empty()); // Preserve a productive hit and wait for enough fresh troops.
    units.erase(castle);
    tick();
    assert(!tasks.empty() && tasks.back().target==tacGet(5,tCastle1));
    for(int i=0;i<3;++i) units.erase(tacGet(5,tCastle0+i));
    tick();
    assert(tacGet(3,tTarget)==8 && tacGet(3,tLastFocus)<0);
    for(auto &u:units) if(u.second.id==74 && tacCourt(u.second.pos)==5) u.second.hp=0;
    army(3,5);
    tick(35);
    assert(tacGet(3,tCount)==9 && tacGet(3,tPhase)==tRally);
    tick(10);
    assert(tacGet(3,tPhase)==tRally);
    army(3,26); tick(15);
    assert(tacGet(3,tPhase)==tPush);
}

void closeEscortAndSecondGate() {
    reset(); occupy(3); occupy(5,false);
    int leader=create(3, MODE_RAM?2750:731, 925, tacPoint(3,7), tacGet(3,tLeader));
    units[leader].hp=units[leader].maximum=500;
    army(3,30); tick(100);
    assert(tacGet(3,tPhase)==tPush);
    for (auto &cmd:tasks) for (auto r:cmd.ids) {
        assert(r!=leader);
        units[r].pos=tacPoint(5,22);
    }
    tasks.clear();
    units.erase(tacGet(5,tGate1));
    tick(5);
    assert(tacGet(5,tBreach)==1 && tacSideGate(3,5)<0);
    for (auto &cmd:tasks) for (auto r:cmd.ids) assert(r!=leader);
    tasks.clear(); tick(45);
    int widening=0, main=0;
    for (auto &cmd:tasks) for (auto r:cmd.ids) {
        assert(r!=leader);
        if (cmd.target==tacGet(5,tGate0)) ++widening;
        if (cmd.target==tacGet(5,tCastle1)) ++main;
    }
    assert(main==20 && widening==10);
    units[tacGet(5,tCastle1)].hp-=1000;
    tick(15); assert(tacSideGate(3,5)<0);
    tasks.clear(); tick(80);
    assert(now>=240 && tasks.back().ids==std::vector<int>{leader});
    assert(tasks.back().action==0 && tasks.back().target==tacGet(5,tCastle1));
    units[leader].hp=200; units[leader].pos=tacPoint(5,12);
    tasks.clear(); tick(10);
    assert(tasks.back().ids==std::vector<int>{leader} && tasks.back().action==1);
    assert(tacCourt(tasks.back().point)==3);
    units[leader].pos=tacPoint(3,7); units[leader].hp=480;
    int siege=create(5,1258,913,tacPoint(3,17));
    tasks.clear(); tick(12);
    assert(tasks.back().ids==std::vector<int>{leader} && tasks.back().target==siege);
}

void researchAndRecruit() {
    reset(); occupy(1); occupy(8,false);
    int p=8;
    auto &s=seats[p]; s.age=2;
    s.techs={93};
    s.location={{1258,49},{93,12},{7,87},{38,101}};
    create(1,12,903,tacPoint(1,10,-4));
    int workshop=create(1,49,903,tacPoint(1,10,4));
    int range=create(1,87,903,tacPoint(1,15,-4));
    create(1,101,903,tacPoint(1,15,4));
    tick(30);
    assert(research.size()==1 && research.front()==std::make_pair(tacGet(1,tUniversity),93));
    assert(train.size()==1 && train.back()==std::make_pair(workshop,1258));
    s.techs.clear();
    for(int i=0;i<3;++i) create(1,1258,913,tacPoint(1,6));
    tick(25); assert(train.size()==1 && research.size()==1);
    for(int i=0;i<10;++i) create(8,38,912,tacPoint(1,21));
    tick(25); assert(train.size()==2 && train.back().second==93);
    for(auto &item:units) if(item.second.id==38) {
        item.second.id=4; item.second.kind=900; item.second.range=5;
    }
    tick(25); assert(train.size()==3 && train.back()==std::make_pair(range,7));
    s.room=9; tick(40); assert(train.size()==3);
}

void alliesAndRequests() {
    reset();
    for (int c=1;c<=8;++c) { occupy(c,c!=1); army(c,26); }
    tick();
    tacRequest(1,10); // Friendly target.
    assert(tacGet(2,tPingUntil)==0);
#if MODE_RAM
    variables[232]=1; variables[223]=13; tacHearSignal();
#else
    tacRequest(1,13);
#endif
    tick();
    for(int c=2;c<=4;++c) assert(tacGet(c,tTarget)==5 && tacGet(c,tPhase)==tPush);
    for(int c:{1,5,6,7,8}) assert(tacGet(c,tPingUntil)==0);
    tacRequest(1,18); tick(8);
    assert(tacGet(2,tPhase)==tRally && tacGet(3,tPhase)==tPush);
    tacRequest(1,1); tick(7);
    assert(tacGet(3,tPhase)==tAssist && tacGet(3,tTarget)==1);
    assert(tacGet(6,tPhase)!=tAssist);
    create(6,1258,913,tacPoint(3,22));
    tick();
    assert(tacGet(3,tPhase)==tDefend && tacGet(3,tTarget)==3);
    reset(); occupy(1,false); occupy(3); occupy(2); occupy(7,false);
    army(3,36); army(2,36);
    for(int i=0;i<20;++i) create(7,74,906,tacPoint(1,22));
    tick(90);
    int helpers=(tacGet(2,tPhase)==tAssist)+(tacGet(3,tPhase)==tAssist);
    assert(helpers==1);
}

int main() {
    noHumanOrAbsentOrders();
    allSeatAssignments();
    onlyOwnCourtyard();
    backupAndWorkerSafety();
    noEarlyBackupAndLastStand();
    lostCastlesChangeTheMuster();
    musterCohortsAndFinish();
    closeEscortAndSecondGate();
    researchAndRecruit();
    alliesAndRequests();
}
