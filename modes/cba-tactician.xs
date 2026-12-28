// CBA_TACTICIAN_BEGIN
// All orders come from synchronized state. A colour is not a player id.
// Only an active original Castle owner of type Computer may receive orders.
${FIELDS}
const int tStride = ${STRIDE};
const int tGather = 0;
const int tPush = 1;
const int tDefend = 2;
const int tAssist = 3;
const int tRally = 4;
const int tHill = 5;
const int tMaxArmy = 512;
int gTacData = -1;
int gTacBase = -1;
int gTacFacing = -1;
int gTacPlots = -1;
int gTacArmy = -1;
int gTacWorkers = -1;
int gTacScan = -1;
int gTacBatch = -1;
int gTacClock = -10;

int tacGet(int color = 0, int field = 0) {
    return(xsArrayGetInt(gTacData, color * tStride + field));
}

void tacSet(int color = 0, int field = 0, int value = 0) {
    xsArraySetInt(gTacData, color * tStride + field, value);
}

void tacAdd(int color = 0, int field = 0, int amount = 1) {
    tacSet(color, field, tacGet(color, field) + amount);
}

void tacInit() {
    if (gTacData >= 0) return;
    gTacData = xsArrayCreateInt(9 * tStride, 0, "tacData");
    gTacBase = xsArrayCreateVector(9, vector(0, 0, 0), "tacBase");
    gTacFacing = xsArrayCreateVector(9, vector(0, 0, 0), "tacFacing");
    gTacPlots = xsArrayCreateVector(36, vector(-1, -1, -1), "tacPlots");
    gTacArmy = xsArrayCreateInt(9 * tMaxArmy, -1, "tacArmy");
    gTacWorkers = xsArrayCreateInt(72, -1, "tacWorkers");
    gTacScan = xsArrayCreateInt(0, -1, "tacScan");
    gTacBatch = xsArrayCreateInt(0, -1, "tacBatch");
${GEOMETRY}
}

int tacTeam(int color = 0) {
    if (color <= 4) return(1);
    return(2);
}

bool tacRush(int color = 0) {
    return(${RUSH});
}

bool tacOwns(int owner = 0, int ref = -1) {
    if (owner <= 0 || ref < 0) return(false);
    if (xsDoesUnitExist(ref) == false) return(false);
    if (xsGetUnitOwner(ref) != owner) return(false);
    return(xsGetUnitHitpoints(ref) > 0.0);
}

int tacOwner(int color = 0) {
    if (color < 1 || color > 8) return(0);
    if (xsTriggerVariable(31 + color) != 1 || xsTriggerVariable(47 + color) == 1) return(0);
    int owner = cbaWorldPlayerForColor(color);
    if (owner < 1 || owner > 8) return(0);
    if (xsGetPlayerInGame(owner) == false) return(0);
    return(owner);
}

// Recheck before dispatch in case a seat left or changed hands.
bool tacComputer(int color = 0) {
    int owner = tacOwner(color);
    if (owner == 0 || owner != tacGet(color, tOwner)) return(false);
    if (tacGet(color, tBot) != 1 || tacGet(color, tCastles) == 0) return(false);
    return(xsGetPlayerType(owner) == cPlayerTypeComputer);
}

vector tacPoint(int color = 0, float depth = 0.0, float side = 0.0) {
    vector home = xsArrayGetVector(gTacBase, color);
    vector facing = xsArrayGetVector(gTacFacing, color);
    float dx = xsVectorGetX(facing);
    float dy = xsVectorGetY(facing);
    float x = xsVectorGetX(home) + dx * depth - dy * side;
    float y = xsVectorGetY(home) + dy * depth + dx * side;
    return(xsVectorSet(x, y, -1));
}

float tacDistance(vector a = vector(0,0,0), vector b = vector(0,0,0)) {
    float x = xsVectorGetX(a) - xsVectorGetX(b);
    float y = xsVectorGetY(a) - xsVectorGetY(b);
    return(x * x + y * y);
}

// North, west, east and south courtyards end just beyond their own gate.
// Keep the eight regions disjoint. No side route or teammate's land qualifies.
int tacCourt(vector p = vector(0,0,0)) {
    float x = xsVectorGetX(p);
    float y = xsVectorGetY(p);
    if (y >= 8 && y < 47) {
        if (x >= 47 && x < 61) return(1);
        if (x >= 83 && x < 97) return(2);
    }
    if (y > 97 && y <= 136) {
        if (x >= 47 && x < 61) return(7);
        if (x >= 83 && x < 97) return(8);
    }
    if (x >= 8 && x < 47) {
        if (y >= 47 && y < 61) return(3);
        if (y >= 83 && y < 97) return(5);
    }
    if (x > 97 && x <= 136) {
        if (y >= 47 && y < 61) return(4);
        if (y >= 83 && y < 97) return(6);
    }
    return(0);
}

// Builders born behind the Castle row walk around either end to the
// courtyard. Include these short passages without admitting an ally's yard.
bool tacWorkerAtHome(int color = 0, vector p = vector(0,0,0)) {
    vector home = xsArrayGetVector(gTacBase, color);
    vector facing = xsArrayGetVector(gTacFacing, color);
    float dx = xsVectorGetX(p) - xsVectorGetX(home);
    float dy = xsVectorGetY(p) - xsVectorGetY(home);
    float depth = dx * xsVectorGetX(facing) + dy * xsVectorGetY(facing);
    float offset = dy * xsVectorGetX(facing) - dx * xsVectorGetY(facing);
    if (depth > 20.0) return(false);
    if (tacCourt(p) == color) return(true);
    if (depth < -14.0 || depth > 5.0) return(false);
    if (offset < -10.0 || offset > 10.0) return(false);
    return(true);
}

bool tacFighter(int ref = -1, int kind = -1) {
    int id = xsGetUnitObjectId(ref);
    if (id == 639 || id == 594 || id == 434 || id == 838) return(false);
    return(${FIGHTERS});
}

bool tacRam(int id = -1) {
    return(id == 1258 || id == 422 || id == 548 || id == 1744 || id == 1746);
}

void tacReset(int color = 0) {
    int owner = tacOwner(color);
    tacSet(color, tOwner, owner);
    tacSet(color, tBot, 0);
    tacSet(color, tCastles, 0);
    tacSet(color, tThreat, 0);
    tacSet(color, tInside, 0);
    tacSet(color, tPriority, -1);
    tacSet(color, tInvaders, 0);
    tacSet(color, tScouts, 0);
    tacSet(color, tMounted, 0);
    tacSet(color, tShooters, 0);
    tacSet(color, tSiege, 0);
    tacSet(color, tSiegeInside, 0);
    tacSet(color, tSiegeCount, 0);
    tacSet(color, tHome, 0);
    tacSet(color, tCount, 0);
    tacSet(color, tBuilders, 0);
    tacSet(color, tBarracks, -1);
    tacSet(color, tRange, -1);
    tacSet(color, tStable, -1);
    tacSet(color, tWorkshop, -1);
    tacSet(color, tFoundation, -1);
    tacSet(color, tCenter, 0);
    if (owner == 0) return;
    int total = 0;
    int damage = -1;
    float worst = 1.0;
    for (slot = 0; < 4) {
        int ref = tacGet(color, tCastle0 + slot);
        if (tacOwns(owner, ref) == false) continue;
        tacAdd(color, tCastles);
        float hp = xsGetUnitHitpoints(ref);
        total = total + xsCeilToInt(hp);
        float fraction = hp / xsGetUnitAttribute(ref, cHitpoints, -1);
        if (fraction < worst) {
            worst = fraction;
            damage = ref;
        }
    }
    if (total < tacGet(color, tLife)) {
        tacSet(color, tGateDamage, xsGetGameTime() + 18);
        tacSet(color, tLastDamage, xsGetGameTime());
    }
    tacSet(color, tLife, total);
    tacSet(color, tDamaged, damage);
    if (total <= 0) return;
    if (xsGetPlayerType(owner) == cPlayerTypeComputer) tacSet(color, tBot, 1);
    // A player who drops or resigns never gets a replacement computer.
    if (xsGetPlayerType(owner) == cPlayerTypeHuman) tacSet(color, tRetired, 1);
    if (tacGet(color, tRetired) != 0) tacSet(color, tBot, 0);
}

void tacProducer(int color = 0, int ref = -1, int id = 0) {
    int key = -1;
    if (id == 12) key = tBarracks;
    else if (id == 87) key = tRange;
    else if (id == 101) key = tStable;
    else if (id == 49) key = tWorkshop;
    if (key < 0) return;
    if (tacCourt(xsGetUnitPosition(ref)) != color) return;
    tacSet(color, key, ref);
    if (xsGetUnitBuildPoints(ref) < xsGetUnitAttribute(ref, cTrainTime, -1)) tacSet(color, tFoundation, ref);
}

void tacThreat(int place = 0, int color = 0, int ref = -1, int kind = 0, vector p = vector(0,0,0)) {
    // Only a local contact at an allied gate can trigger a defence or teach
    // a counter. Unseen units elsewhere do not influence target selection.
    if (tacGet(place, tCastles) == 0) return;
    if (tacTeam(place) == tacTeam(color)) return;
    tacAdd(place, tThreat);
    tacAdd(place, tScouts);
    tacSet(place, tSeen, xsGetGameTime() + 25);
    int score = 1;
    if (tacDistance(p, tacPoint(place, 0.0)) < 340.0) {
        tacAdd(place, tInside);
        score = 4;
    }
    if (kind == 912 || kind == 936 || kind == 923 || kind == 924 || kind == 926) tacAdd(place, tMounted);
    if (xsGetUnitAttribute(ref, cMaxRange, -1) >= 3) tacAdd(place, tShooters);
    if (tacRam(xsGetUnitObjectId(ref)) || xsGetUnitObjectId(ref) == 42) {
        if (score == 4) tacAdd(place, tSiegeInside);
        score = score + 8;
        tacAdd(place, tSiege);
    }
    if (score > tacGet(place, tInvaders)) {
        tacSet(place, tInvaders, score);
        tacSet(place, tPriority, ref);
    }
}

void tacSurvey(int color = 0) {
    int owner = tacGet(color, tOwner);
    if (owner < 1 || tacGet(color, tCastles) < 1) return;
    gTacScan = xsGetPlayerUnitIds(owner, -1, gTacScan);
    for (index = 0; < xsArrayGetSize(gTacScan)) {
        int ref = xsArrayGetInt(gTacScan, index);
        if (tacOwns(owner, ref) == false) continue;
        int id = xsGetUnitObjectId(ref);
        if (id == 12 || id == 87 || id == 101 || id == 49) {
            tacProducer(color, ref, id);
            continue;
        }
        if (xsGetUnitProperty(ref, 10004, -1) != 70) continue;
        if (xsGetUnitProperty(ref, 5, -1) >= 0) continue;
        if (ref == tacGet(color, tMarker)) continue;
        int kind = xsGetUnitClass(ref);
        vector p = xsGetUnitPosition(ref);
        int place = tacCourt(p);
        if (kind == 904) {
            int n = tacGet(color, tBuilders);
            if (tacWorkerAtHome(color, p) && n < 8) {
                xsArraySetInt(gTacWorkers, color * 8 + n, ref);
                tacAdd(color, tBuilders);
            }
            continue;
        }
        if (tacFighter(ref, kind) == false) continue;
        if (place > 0) tacThreat(place, color, ref, kind, p);
        if (place == color) tacAdd(color, tHome);
        if (tacRam(id)) tacAdd(color, tSiegeCount);
        if (tacDistance(p, vector(72,72,-1)) <= 36.0) tacAdd(color, tCenter);
        int count = tacGet(color, tCount);
        if (count >= tMaxArmy) continue;
        xsArraySetInt(gTacArmy, color * tMaxArmy + count, ref);
        tacAdd(color, tCount);
    }
}

// A static gate row is known from the mirrored map. Only units that reach
// its approach can pick a weak gate or identify an exposed Castle.
void tacObserve(int color = 0) {
    int owner = tacGet(color, tOwner);
    if (owner <= 0 || tacGet(color, tCastles) == 0) return;
    if (tacGet(color, tScouts) == 0 && tacGet(color, tBot) == 0) return;
    int gate = -1;
    int objective = -1;
    float minimum = 100000.0;
    int open = 0;
    for (j = 0; < 3) {
        int barrier = tacGet(color, tGate0 + j);
        if (tacOwns(owner, barrier) == false) {
            open = 1;
            continue;
        }
        float vitality = xsGetUnitHitpoints(barrier);
        if (vitality < minimum || (vitality == minimum && j == 1)) {
            gate = barrier;
            minimum = vitality;
        }
    }
    if (tacGet(color, tDamaged) < 0 && minimum < 100000 && gate >= 0) {
        if (minimum < xsGetUnitAttribute(gate, cHitpoints, -1)) tacSet(color, tDamaged, gate);
    }
    if (tacGet(color, tBot) == 1 && tacGet(color, tThreat) > 0) {
        if (tacGet(color, tMounted) * 2 >= tacGet(color, tThreat)) tacSet(color, tRoute, 1);
        else if (tacGet(color, tShooters) * 2 >= tacGet(color, tThreat)) tacSet(color, tRoute, 2);
        else tacSet(color, tRoute, 0);
    }
    if (tacGet(color, tScouts) == 0) return;
    if (open == 1) {
        minimum = 100000.0;
        for (k = 0; < 4) {
            int fort = tacGet(color, tCastle0 + k);
            if (tacOwns(owner, fort) == false) continue;
            float life = xsGetUnitHitpoints(fort);
            if (life < minimum || (life == minimum && k == 1)) {
                minimum = life;
                objective = fort;
            }
        }
    }
    tacSet(color, tBreach, open);
    tacSet(color, tGateFocus, gate);
    tacSet(color, tCastleFocus, objective);
    int weak = 0;
    if (open == 1) weak = 3;
    if (minimum < 900) weak = weak + 1;
    if (tacGet(color, tInside) > 0) weak = weak + (4 - tacGet(color, tCastles));
    tacSet(color, tWeak, weak);
}

// Move, repair, train and research through DE commands. No extra resources,
// free units, technology grants or health edits are granted to computer seats.
void tacClear() {
    xsArrayResizeInt(gTacBatch, 0);
}

void tacQueue(int ref = -1) {
    int size = xsArrayGetSize(gTacBatch);
    xsArrayResizeInt(gTacBatch, size + 1);
    xsArraySetInt(gTacBatch, size, ref);
}

bool tacAvailable(int owner = 0, int id = -1) {
    if (id < 0) return(false);
    if (xsGetObjectAttribute(owner, id, cDisabledFlag) > 0) return(false);
    return(xsGetObjectAttribute(owner, id, cAvailableFlag) > 0);
}

bool tacWorkers(int color = 0) {
    if (tacComputer(color) == false) return(false);
    int owner = tacGet(color, tOwner);
    tacClear();
    int count = tacGet(color, tBuilders);
    for (i = 0; < count) {
        int ref = xsArrayGetInt(gTacWorkers, color * 8 + i);
        if (tacOwns(owner, ref) == false) continue;
        if (xsGetUnitClass(ref) != 904) continue;
        if (tacWorkerAtHome(color, xsGetUnitPosition(ref)) == false) continue;
        tacQueue(ref);
    }
    return(xsArrayGetSize(gTacBatch) > 0);
}

// Never issue a construction command in an ally's base, on the central
// road, or on the far side of a gate, even if a plot table is corrupted.
bool tacInsidePlot(int color = 0, vector point = vector(0,0,0)) {
    if (tacCourt(point) != color) return(false);
    vector home = xsArrayGetVector(gTacBase, color);
    vector facing = xsArrayGetVector(gTacFacing, color);
    float dx = xsVectorGetX(point) - xsVectorGetX(home);
    float dy = xsVectorGetY(point) - xsVectorGetY(home);
    float depth = dx * xsVectorGetX(facing) + dy * xsVectorGetY(facing);
    float side = dy * xsVectorGetX(facing) - dx * xsVectorGetY(facing);
    if (depth != 10.0 && depth != 15.0) return(false);
    return(side == -4.0 || side == 4.0);
}

// If one site is occupied, try the other reserved lots before retrying it.
// The engine resolves whether a foundation can be placed at those coordinates.
void tacBuild(int color = 0) {
    int now = xsGetGameTime();
    if (tacGet(color, tBuilders) < 1 || tacComputer(color) == false) return;
    int owner = tacGet(color, tOwner);
    // Do not send workers through a breach to repair the very gate under attack.
    // Withdraw exposed home workers only. Leave those behind the Castle row alone.
    if (tacGet(color, tInside) > 0) {
        if (now < tacGet(color, tShelterAt)) return;
        tacClear();
        int workerCount = tacGet(color, tBuilders);
        for (w = 0; < workerCount) {
            int worker = xsArrayGetInt(gTacWorkers, color * 8 + w);
            if (tacOwns(owner, worker) == false || xsGetUnitClass(worker) != 904) continue;
            if (xsGetUnitProperty(worker, 5, -1) >= 0) continue;
            vector location = xsGetUnitPosition(worker);
            if (tacWorkerAtHome(color, location) == false) continue;
            if (tacDistance(location, tacPoint(color, -8.0)) <= 16.0) continue;
            tacQueue(worker);
        }
        if (xsArrayGetSize(gTacBatch) > 0) {
            xsTaskUnits(gTacBatch, 1, tacPoint(color, -8.0), -1, false, false, false, -1);
            tacSet(color, tShelterAt, now + 8);
        }
        return;
    }
    if (now < tacGet(color, tBuildAt)) return;
    int repair = tacGet(color, tDamaged);
    if (repair < 0) repair = tacGet(color, tFoundation);
    if (repair >= 0) {
        if (tacOwns(owner, repair) == false) return;
        vector site = xsGetUnitPosition(repair);
        if (tacCourt(site) != color) return;
        if (tacWorkers(color) == false) return;
        xsTaskUnits(gTacBatch, 0, site, repair, false, false, false, -1);
        tacSet(color, tBuildAt, now + 12);
        return;
    }
    // Goth Barracks are removed by the scenario until Imperial Age.
    bool canBarracks = true;
    if (xsGetPlayerCivilization(owner) == 3 && xsPlayerAttribute(owner, cAttributeCurrentAge) < 3) {
        canBarracks = false;
    }
    int building = -1;
    int plot = tacGet(color, tNextPlot);
    for (attempt = 0; < 4) {
        if (plot == 0 && canBarracks && tacGet(color, tBarracks) < 0 && tacAvailable(owner, 12)) building = 12;
        if (plot == 1 && tacGet(color, tWorkshop) < 0 && tacAvailable(owner, 49)) building = 49;
        if (plot == 2 && tacGet(color, tRange) < 0 && tacAvailable(owner, 87)) building = 87;
        if (plot == 3 && tacGet(color, tStable) < 0 && tacAvailable(owner, 101)) building = 101;
        if (building >= 0) break;
        plot = (plot + 1) % 4;
    }
    if (building < 0) return;
    tacSet(color, tNextPlot, (plot + 1) % 4);
    vector point = xsArrayGetVector(gTacPlots, color * 4 + plot);
    if (tacInsidePlot(color, point) == false) return;
    if (tacWorkers(color) == false) return;
    xsBuildUnit(gTacBatch, building, point, vector(-1,-1,-1), false, false);
    tacAdd(color, tProjects);
    tacSet(color, tBuildAt, now + 20);
}

bool tacTech(int color = 0, int key = 0, int tech = -1) {
    int owner = tacGet(color, tOwner);
    int ref = tacGet(color, key);
    if (tacOwns(owner, ref) == false) return(false);
    if (ref == tacGet(color, tFoundation)) return(false);
    if (xsGetTechState(tech, owner) != 1) return(false);
    xsInitiateResearch(ref, tech);
    tacAdd(color, tResearch);
    return(true);
}

void tacResearch(int color = 0) {
    int now = xsGetGameTime();
    if (now < 24 || now < tacGet(color, tResearchAt)) return;
    tacSet(color, tResearchAt, now + 16);
    int age = xsCeilToInt(xsPlayerAttribute(tacGet(color, tOwner), cAttributeCurrentAge));
    // Use only ready upgrades at the owner's original University and Smith,
    // or at production buildings built after earning villagers.
    if (age >= 2) {
        if (tacTech(color, tUniversity, 93)) return;
        if (tacTech(color, tUniversity, 50)) return;
        if (tacTech(color, tSmith, 199)) return;
        if (tacTech(color, tSmith, 67)) return;
        if (tacTech(color, tSmith, 82)) return;
        if (tacTech(color, tSmith, 76)) return;
        if (tacTech(color, tSmith, 68)) return;
        if (tacTech(color, tSmith, 200)) return;
        if (tacTech(color, tSmith, 212)) return;
        if (tacTech(color, tBarracks, 602)) return;
        if (tacTech(color, tBarracks, 215)) return;
        if (tacTech(color, tStable, 435)) return;
        if (tacTech(color, tStable, 39)) return;
        if (tacTech(color, tRange, 437)) return;
    }
    if (age >= 3) {
        if (tacTech(color, tWorkshop, 96)) return;
        if (tacTech(color, tWorkshop, 255)) return;
        if (tacTech(color, tWorkshop, 838)) return;
        if (tacTech(color, tSmith, 201)) return;
        if (tacTech(color, tSmith, 75)) return;
        if (tacTech(color, tSmith, 77)) return;
        if (tacTech(color, tSmith, 80)) return;
        if (tacTech(color, tSmith, 219)) return;
        if (tacTech(color, tUniversity, 47)) return;
    }
    if (tacTech(color, tBarracks, 197)) return;
    if (tacTech(color, tBarracks, 429)) return;
    if (tacTech(color, tRange, 98)) return;
    if (tacTech(color, tRange, 100)) return;
    if (tacTech(color, tRange, 237)) return;
    if (tacTech(color, tStable, 209)) return;
    if (tacTech(color, tStable, 265)) return;
    if (tacTech(color, tBarracks, 222)) return;
    if (tacTech(color, tBarracks, 207)) return;
    if (tacTech(color, tBarracks, 217)) return;
    if (tacTech(color, tBarracks, 264)) return;
}

bool tacRecruit(int color = 0, int key = 0, int id = -1) {
    int owner = tacGet(color, tOwner);
    int ref = tacGet(color, key);
    if (tacOwns(owner, ref) == false) return(false);
    if (ref == tacGet(color, tFoundation)) return(false);
    if (tacAvailable(owner, id) == false) return(false);
    if (xsGetObjectAttribute(owner, id, cTrainLocation) != xsGetUnitObjectId(ref)) return(false);
    if (cbaHasPopulationRoom(owner, id, 1) == false) return(false);
    xsTrainObject(ref, id, 1);
    tacAdd(color, tTrained);
    return(true);
}

int tacCap(int color = 0) {
    int civ = xsGetPlayerCivilization(tacGet(color, tOwner));
    if (civ < 1 || civ >= xsArrayGetSize(gCbaCapByCiv)) return(40);
    return(xsArrayGetInt(gCbaCapByCiv, civ));
}

void tacTrain(int color = 0) {
    int now = xsGetGameTime();
    if (now < tacGet(color, tTrainingAt)) return;
    int owner = tacGet(color, tOwner);
    if (cbaPopulationRoom(owner) < 12.0) return;
    if (tacGet(color, tBarracks) < 0) return;
    tacSet(color, tTrainingAt, now + 23);
    if (tacGet(color, tSiegeCount) < 3 && tacGet(color, tWorkshop) >= 0) {
        if (tacRecruit(color, tWorkshop, 548)) return;
        if (tacRecruit(color, tWorkshop, 422)) return;
        if (tacRecruit(color, tWorkshop, 1258)) return;
        if (tacRecruit(color, tWorkshop, 1746)) return;
        if (tacRecruit(color, tWorkshop, 1744)) return;
    }
    // Do not displace Castle waves with cheap filler. Reinforce a defence,
    // replace output lost with Castles or supplement a full fighting army.
    int limit = tacCap(color) - 4;
    if (tacGet(color, tCount) < limit && tacGet(color, tThreat) < 6 && tacGet(color, tCastles) >= 3) return;
    int counter = tacGet(color, tRoute);
    if (counter == 1) {
        if (tacRecruit(color, tBarracks, 359)) return;
        if (tacRecruit(color, tBarracks, 358)) return;
        if (tacRecruit(color, tBarracks, 93)) return;
    }
    if (counter == 2) {
        if (tacRecruit(color, tRange, 1155)) return;
        if (tacRecruit(color, tRange, 6)) return;
        if (tacRecruit(color, tRange, 7)) return;
    }
    if (tacRecruit(color, tStable, 569)) return;
    if (tacRecruit(color, tStable, 283)) return;
    if (tacRecruit(color, tStable, 38)) return;
    if (tacRecruit(color, tBarracks, 567)) return;
    if (tacRecruit(color, tBarracks, 473)) return;
    if (tacRecruit(color, tBarracks, 77)) return;
    if (tacRecruit(color, tRange, 492)) return;
    if (tacRecruit(color, tRange, 24)) return;
    if (tacRecruit(color, tRange, 4)) return;
}

// A physical King can flee by itself. A computer uses the same one-time,
// six-slot transaction only under an actual incursion or siege.
void tacBackup(int color = 0) {
    int now = xsGetGameTime();
    int prior = tacGet(color, tAlarmAt);
    tacSet(color, tAlarmAt, 0);
    if (tacComputer(color) == false || xsTriggerVariable(144 + color) != 1 || cbaHasBackup(color)) return;
    int owner = tacGet(color, tOwner);
    if (tacOwns(owner, tacGet(color, tKing)) == false) return;
    int danger = tacGet(color, tThreat);
    int inside = tacGet(color, tInside);
    int home = tacGet(color, tHome);
    bool damaged = (now < tacGet(color, tGateDamage));
    bool siege = (tacGet(color, tSiege) > 0);
    bool breach = (inside >= 6 && (danger >= home || damaged));
    bool pressure = (danger >= 12 && danger >= home && damaged);
    if (now < 75 && damaged == false) return;
    if (breach == false && pressure == false && tacGet(color, tSiegeInside) == 0) {
        if (siege == false || damaged == false) return;
    }
    // Two consecutive surveys are required. A single passing raid cannot spend it.
    tacSet(color, tAlarmAt, now);
    int age = now - prior;
    if (prior == 0 || age < 4 || age > 8) return;
    cbaPrepareBackup(color);
    if (cbaHasBackup(color)) tacAdd(color, tCalls);
}

// The human's marker is interpreted on the synchronized dispatch event,
// never from the local selection, camera, UI language or host player.
void tacRequest(int caller = 0, int event = 0) {
    if (gTacData < 0 || caller < 1 || caller > 8) return;
    if (event <= 0 || event > 24 || tacOwner(caller) == 0) return;
    int team = tacTeam(caller);
    int now = xsGetGameTime();
    for (ally = 1; <= 8) {
        if (tacTeam(ally) != team || tacComputer(ally) == false) continue;
        if (event <= 8) {
            if (caller == event) tacSet(caller, tHelpUntil, now + 45);
        }
        else if (event <= 16) {
            int target = event - 8;
            if (tacTeam(target) == team || tacOwner(target) == 0) continue;
            tacSet(ally, tPing, target);
            tacSet(ally, tPingUntil, now + 100);
            tacSet(ally, tPauseUntil, 0);
        }
        else {
            int requested = event - 16;
            if (requested == ally && requested != caller) tacSet(ally, tPauseUntil, now + 42);
        }
    }
}

int tacNeed(int color = 0) {
    int count = xsCeilToInt(0.57 * tacCap(color));
    if (count > 32) count = 32;
    if (count < 14) count = 14;
    if (tacRush(color)) count = xsCeilToInt(0.75 * count);
    if (tacGet(color, tCastles) <= 2 && count > 16) count = 16;
    if (xsGetGameTime() < tacGet(color, tPingUntil) && count > 16) count = 16;
    return(count);
}

bool tacEnemy(int color = 0, int other = 0) {
    if (other < 1 || other > 8) return(false);
    if (tacTeam(color) == tacTeam(other)) return(false);
    return(tacGet(other, tCastles) > 0);
}

int tacObjective(int color = 0) {
    int now = xsGetGameTime();
    int ping = tacGet(color, tPing);
    if (now < tacGet(color, tPingUntil) && tacEnemy(color, ping)) return(ping);
    int best = 0;
    int high = -10000;
    int current = tacGet(color, tTarget);
    int flank = 5;
    if (tacTeam(color) == 2) flank = 3;
    if (color == 2 || color == 4 || color == 6 || color == 8) flank = flank + 1;
    for (other = 1; <= 8) {
        if (tacEnemy(color, other) == false) continue;
        float distance = tacDistance(tacPoint(color, 24.0), tacPoint(other, 24.0));
        int score = 100 - xsCeilToInt(distance / 90.0);
        if (flank == other) score = score + 28;
        if (current == other) score = score + 18;
        if (now < tacGet(other, tSeen)) score = score + 20 * tacGet(other, tWeak);
        if (other == tacGet(color, tAvoid) && now < tacGet(color, tAvoidUntil)) score = score - 100;
        if (score > high) {
            high = score;
            best = other;
        }
    }
    return(best);
}

int tacHelp(int color = 0) {
    int now = xsGetGameTime();
    int high = 0;
    int best = 0;
    for (ally = 1; <= 8) {
        if (tacTeam(ally) != tacTeam(color) || ally == color) continue;
        if (tacGet(ally, tCastles) < 1) continue;
        int danger = tacGet(ally, tThreat);
        int score = danger - tacGet(ally, tHome);
        if (danger < 8) score = 0;
        if (tacGet(ally, tInside) >= 5) score = score + 20;
        if (now < tacGet(ally, tHelpUntil)) score = score + 120;
        else {
            if (score < 10) continue;
            // Keep a second flank active. Only the nearest free bot answers
            // an automatic call. A player's explicit HELP overrides this.
            float d = tacDistance(tacPoint(ally, 21.0), tacPoint(color, 21.0));
            for (peer = 1; <= 8) {
                if (peer == ally || peer == color || tacTeam(peer) != tacTeam(color)) continue;
                if (tacGet(peer, tBot) == 0 || tacGet(peer, tCount) < 10) continue;
                if (tacGet(peer, tThreat) >= 5) continue;
                float other = tacDistance(tacPoint(ally, 21.0), tacPoint(peer, 21.0));
                if (other < d || (other == d && peer < color)) score = 0;
            }
        }
        if (score > high) {
            best = ally;
            high = score;
        }
    }
    return(best);
}

void tacPhase(int color = 0, int phase = 0, int target = 0) {
    if (tacGet(color, tPhase) == phase && tacGet(color, tTarget) == target) return;
    int now = xsGetGameTime();
    tacSet(color, tPhase, phase);
    tacSet(color, tTarget, target);
    tacSet(color, tSince, now);
    tacSet(color, tLastOrder, -100);
    tacSet(color, tLastFocus, -2);
    tacSet(color, tReady, 0);
    if (phase == tPush || phase == tHill) {
        tacSet(color, tLaunch, tacGet(color, tCount));
        tacSet(color, tReinforce, now + 20);
        tacAdd(color, tAttacks);
        tacSet(color, tTargetSince, now);
    }
}

// One army per side can contest the hill while the other flank pushes.
// Switch to Castles promptly when a gate opens or the team calls a push.
bool tacTakeHill(int color = 0, int enemy = 0) {
    if (tacGet(color, tPingUntil) > xsGetGameTime() || tacRush(color)) return(false);
    if (tacGet(enemy, tBreach) == 1) return(false);
    int bots = 0;
    int choice = 0;
    for (peer = 1; <= 8) {
        if (tacTeam(peer) != tacTeam(color) || tacGet(peer, tCastles) == 0) continue;
        if (peer != color && tacGet(peer, tCenter) >= 5) return(false);
        if (tacGet(peer, tBot) == 0) continue;
        bots = bots + 1;
        if (peer == 1 || peer == 2 || peer == 7 || peer == 8) {
            if (choice == 0) choice = peer;
        }
    }
    if (bots < 2 || choice != color) return(false);
    return(true);
}

void tacPlan(int color = 0) {
    int now = xsGetGameTime();
    int phase = tacGet(color, tPhase);
    int elapsed = now - tacGet(color, tSince);
    int count = tacGet(color, tCount);
    int home = tacGet(color, tHome);
    int pressure = tacGet(color, tThreat);
    int inside = tacGet(color, tInside);
    int goal = tacGet(color, tTarget);
    bool emergency = (inside >= 3 || pressure >= 8 || tacGet(color, tSiege) > 0);
    if (now < tacGet(color, tGateDamage)) emergency = true;
    if (pressure > 0 && tacGet(color, tCastles) == 1) emergency = true;
    if (emergency) {
        tacPhase(color, tDefend, color);
        return;
    }
    if (phase == tDefend && (pressure > 0 || elapsed < 12)) return;
    if (now < tacGet(color, tPauseUntil)) {
        tacPhase(color, tRally, color);
        return;
    }
    int help = tacHelp(color);
    if (help > 0 && count >= 10 && pressure < 4) {
        tacPhase(color, tAssist, help);
        return;
    }
    if (phase == tAssist && elapsed < 32 && tacGet(goal, tCastles) > 0 && count >= 6) return;
    int target = tacObjective(color);
    if (target == 0) {
        tacPhase(color, tGather, 0);
        return;
    }
    if (phase == tPush || phase == tHill) {
        int floorSize = tacGet(color, tLaunch) / 4;
        if (floorSize < 7) floorSize = 7;
        if (floorSize > 14) floorSize = 14;
        // A fresh wave at home can disguise a complete wipe at the front.
        // Do not continue sending half-sized reinforcements to an empty lane.
        // DE rejects arithmetic inside this chained boolean initializer.
        int awayCount = count - home;
        if (elapsed >= 28 && awayCount <= 2 && count < tacNeed(color)) {
            tacPhase(color, tRally, color);
            return;
        }
        if (count < floorSize && elapsed > 16) {
            tacPhase(color, tRally, color);
            return;
        }
        if (phase == tHill) {
            if (elapsed >= 65 || now < tacGet(color, tPingUntil) || tacGet(target, tBreach) > 0) {
                tacPhase(color, tPush, target);
            }
            return;
        }
        int since = now - tacGet(color, tTargetSince);
        // A sighting through a breach is not evidence of a successful push.
        // Only actual Castle damage seen on this front extends our commitment.
        if (tacGet(target, tBreach) == 1 && tacGet(target, tScouts) > 0 &&
            tacGet(target, tLastDamage) > tacGet(color, tTargetSince)) {
            tacSet(color, tTargetSince, tacGet(target, tLastDamage));
            since = now - tacGet(color, tTargetSince);
        }
        if (since >= 150 && goal == target && now >= tacGet(color, tPingUntil)) {
            tacSet(color, tAvoid, goal);
            tacSet(color, tAvoidUntil, now + 95);
            target = tacObjective(color);
            tacSet(color, tTargetSince, now);
        }
        tacPhase(color, tPush, target);
        return;
    }
    if (phase != tGather && phase != tRally) {
        tacPhase(color, tRally, color);
        return;
    }
    int need = tacNeed(color);
    if (elapsed > 105 && count >= 9) need = 9;
    if (count < need) {
        tacSet(color, tReady, 0);
        return;
    }
    // Allow a partner close to finishing its next wave a short rendezvous.
    int ready = tacGet(color, tReady);
    if (ready == 0) {
        ready = now;
        tacSet(color, tReady, ready);
    }
    int waiting = now - ready;
    if (waiting < 16 && now >= tacGet(color, tPingUntil)) {
        for (peer = 1; <= 8) {
            if (peer == color || tacTeam(peer) != tacTeam(color)) continue;
            if (tacGet(peer, tBot) != 1 || tacGet(peer, tPhase) != tGather) continue;
            if (tacObjective(peer) != target) continue;
            int missing = tacNeed(peer) - tacGet(peer, tCount);
            if (missing > 0 && missing <= 8) return;
        }
    }
    if (home * 2 < count && phase == tRally && elapsed < 24) return;
    if (tacTakeHill(color, target)) tacPhase(color, tHill, target);
    else tacPhase(color, tPush, target);
}

// Use normal attack-move on the approach, then right-click the confirmed
// building. A screen of ranged units engages defenders while the rams work.
int tacFocus(int color = 0) {
    int phase = tacGet(color, tPhase);
    int target = tacGet(color, tTarget);
    int now = xsGetGameTime();
    if (phase == tDefend || phase == tAssist) {
        int ref = tacGet(target, tPriority);
        if (ref < 0 || xsDoesUnitExist(ref) == false) return(-1);
        int attacker = xsGetUnitOwner(ref);
        for (other = 1; <= 8) {
            if (tacGet(other, tOwner) == attacker && tacEnemy(color, other)) return(ref);
        }
        return(-1);
    }
    if (phase != tPush || tacEnemy(color, target) == false) return(-1);
    if (now >= tacGet(target, tSeen)) return(-1);
    int objective = tacGet(target, tGateFocus);
    if (tacGet(target, tBreach) == 1) objective = tacGet(target, tCastleFocus);
    if (tacOwns(tacGet(target, tOwner), objective)) return(objective);
    return(-1);
}

void tacSend(int color = 0, int action = 0, vector p = vector(-1,-1,-1), int ref = -1) {
    if (xsArrayGetSize(gTacBatch) == 0) return;
    if (tacComputer(color) == false) return;
    if (ref >= 0) {
        if (xsDoesUnitExist(ref) == false) return;
        if (xsGetUnitHitpoints(ref) <= 0.0) return;
        int owner = xsGetUnitOwner(ref);
        bool hostile = false;
        for (other = 1; <= 8) {
            if (tacGet(other, tOwner) == owner && tacEnemy(color, other)) hostile = true;
        }
        if (hostile == false) return;
    }
    // The last argument is an optional array handle. Zero is a valid array
    // and redirected DE attack-move orders toward the map origin.
    xsTaskUnits(gTacBatch, action, p, ref, false, false, false, -1);
    tacAdd(color, tOrders);
    tacClear();
}

// The starting commander is irreplaceable. Hold it behind the gate while
// it grows. Later, join an established push and pull back when hurt.
void tacCommandLeader(int color = 0) {
    int ref = tacGet(color, tLeader);
    int owner = tacGet(color, tOwner);
    if (tacOwns(owner, ref) == false) return;
    if (xsGetUnitProperty(ref, 5, -1) >= 0) return;
    int now = xsGetGameTime();
    if (now < tacGet(color, tLeaderAt)) return;
    int phase = tacGet(color, tPhase);
    int target = tacGet(color, tTarget);
    float hp = xsGetUnitHitpoints(ref);
    float maximum = xsGetUnitAttribute(ref, cHitpoints, -1);
    float doubledHp = hp * 2.0;
    bool hurt = (doubledHp < maximum);
    vector point = tacPoint(color, 7.0);
    int attack = -1;
    if (phase == tDefend) {
        if (hurt == false) point = tacPoint(color, 14.0);
        int danger = tacFocus(color);
        if (danger >= 0) {
            vector contact = xsGetUnitPosition(danger);
            if (tacDistance(point, contact) <= 49.0) attack = danger;
        }
        tacSet(color, tLeaderPushUntil, 0);
    }
    else if (phase == tPush && now >= 240 && hurt == false && tacEnemy(color, target)) {
        int escort = tacGet(color, tCount) - tacGet(color, tHome);
        if (escort >= 12 && tacGet(target, tScouts) >= 8) tacSet(color, tLeaderPushUntil, now + 35);
        if (escort >= 6 && now < tacGet(color, tLeaderPushUntil)) {
            point = tacPoint(target, 26.0);
            int focus = tacFocus(color);
            if (focus >= 0 && tacGet(target, tScouts) >= 6) attack = focus;
        }
    }
    else tacSet(color, tLeaderPushUntil, 0);
    if (attack >= 0) {
        if (xsGetUnitProperty(ref, 10007, -1) == attack) return;
        point = xsGetUnitPosition(attack);
    }
    else if (tacDistance(xsGetUnitPosition(ref), point) <= 20.0) return;
    tacClear();
    tacQueue(ref);
    if (attack >= 0) tacSend(color, 0, point, attack);
    else tacSend(color, 1, point, -1);
    tacSet(color, tLeaderAt, now + 8);
}

// If a choke stays jammed, a third of the assault can widen the opening
// and earn builder credit. The rest keep their original Castle objective.
int tacSideGate(int color = 0, int target = 0) {
    if (tacGet(target, tBreach) == 0 || tacGet(target, tScouts) < 8) return(-1);
    int stalledFor = xsGetGameTime() - tacGet(color, tTargetSince);
    if (stalledFor < 40) return(-1);
    int gate = tacGet(target, tGateFocus);
    if (tacOwns(tacGet(target, tOwner), gate) == false) return(-1);
    if (tacGet(color, tBuilders) > 0 && tacGet(target, tInside) >= 8) return(-1);
    return(gate);
}

void tacDispatch(int color = 0, int job = 0, int action = 0, vector point = vector(-1,-1,-1),
                 int focus = -1, int side = -1) {
    if (job == 2) tacSend(color, 0, xsGetUnitPosition(side), side);
    else if (job == 1) tacSend(color, 0, point, focus);
    else tacSend(color, action, point, -1);
}

void tacOrders(int color = 0) {
    int phase = tacGet(color, tPhase);
    int target = tacGet(color, tTarget);
    int count = tacGet(color, tCount);
    if (count <= 0 || phase == tGather) return;
    int now = xsGetGameTime();
    int focus = tacFocus(color);
    int last = tacGet(color, tLastOrder);
    int gap = now - last;
    bool direct = (phase == tPush && focus >= 0);
    bool urgent = (phase == tDefend || phase == tAssist);
    bool changed = (focus != tacGet(color, tLastFocus));
    int period = 13;
    if (urgent || direct) period = 7;
    if (gap < period && changed == false) return;
    int action = 17;
    vector destination = tacPoint(target, 23.0);
    if (phase == tHill) destination = vector(72,72,-1);
    if (phase == tRally) {
        destination = tacPoint(color, 12.0);
        action = 1;
    }
    if (phase == tDefend) destination = tacPoint(color, 17.0);
    if (phase == tAssist) destination = tacPoint(target, 23.0);
    if (focus >= 0) destination = xsGetUnitPosition(focus);
    int needed = tacNeed(color) / 2;
    if (needed < 8) needed = 8;
    bool launch = (last < 0);
    if (tacGet(color, tHome) >= needed && now >= tacGet(color, tReinforce)) launch = true;
    if (launch) tacSet(color, tReinforce, now + 18);
    int owner = tacGet(color, tOwner);
    int side = -1;
    if (direct) side = tacSideGate(color, target);
    // Group 0 follows the approach or defends. Group 1 focuses a building
    // or an immediate high-priority threat. Skip idle recruits until a batch
    // is ready, even while an earlier force is in combat.
    for (part = 0; < 3) {
        if (part == 1 && focus < 0) continue;
        if (part == 2 && side < 0) continue;
        tacClear();
        for (slot = 0; < count) {
            int ref = xsArrayGetInt(gTacArmy, color * tMaxArmy + slot);
            if (tacOwns(owner, ref) == false) continue;
            if (ref == tacGet(color, tLeader)) continue;
            vector p = xsGetUnitPosition(ref);
            bool home = (tacCourt(p) == color);
            if (home && launch == false && (phase == tPush || phase == tHill)) continue;
            if (phase == tRally && home) continue;
            int id = xsGetUnitObjectId(ref);
            float d = tacDistance(p, destination);
            int job = 0;
            if (urgent && focus >= 0) {
                if (tacGet(target, tSiege) > 0 && d <= 225) job = 1;
            }
            if (direct) {
                if (tacRam(id)) job = 1;
                else if (d <= 784) {
                    float reach = xsGetUnitAttribute(ref, cMaxRange, -1);
                    int fireTeam = slot % 3;
                    if (side >= 0 && fireTeam == 0 && id != 331 && id != 42) job = 2;
                    else if (reach < 3.0 || tacGet(target, tThreat) < 12) job = 1;
                    else if (fireTeam != 0) job = 1;
                }
            }
            if (part != job) continue;
            // Reissuing an identical command before a slow unit's attack
            // frame resets its wind-up. Preserve productive fights.
            int activity = xsCeilToInt(xsGetUnitProperty(ref, 10009, -1));
            if (activity == 600 && job == 0 && phase != tRally && changed == false) continue;
            if (job == 1 && xsGetUnitProperty(ref, 10007, -1) == focus && activity == 600) continue;
            if (job == 2 && xsGetUnitProperty(ref, 10007, -1) == side && activity == 600) continue;
            if (id == 331 && phase == tPush && d < 256.0) {
                tacDispatch(color, part, action, destination, focus, side);
                tacQueue(ref);
                tacSend(color, 16, p, -1);
                continue;
            }
            if (id == 42 && (phase != tPush || d > 400.0)) {
                tacDispatch(color, part, action, destination, focus, side);
                tacQueue(ref);
                tacSend(color, 15, p, -1);
                continue;
            }
            tacQueue(ref);
            if (xsArrayGetSize(gTacBatch) >= 32) {
                tacDispatch(color, part, action, destination, focus, side);
            }
        }
        tacDispatch(color, part, action, destination, focus, side);
    }
    tacSet(color, tLastOrder, now);
    tacSet(color, tLastFocus, focus);
}

void tacTick() {
    if (xsTriggerVariable(56) != 1 || gCbaCapByCiv < 0) return;
    int now = xsGetGameTime();
    if (now < 9 || now < gTacClock + 4) return;
    gTacClock = now;
    tacInit();
    int bots = 0;
    for (first = 1; <= 8) {
        tacReset(first);
        bots = bots + tacGet(first, tBot);
    }
    if (bots == 0) return;
    for (scan = 1; <= 8) {
        tacSurvey(scan);
    }
    for (fort = 1; <= 8) {
        tacObserve(fort);
    }
    for (color = 1; <= 8) {
        if (tacComputer(color) == false) continue;
        tacBackup(color);
        tacPlan(color);
        tacOrders(color);
        tacCommandLeader(color);
        tacBuild(color);
        tacResearch(color);
        tacTrain(color);
    }
}

rule cbaTactician
    active
    minInterval 2
{
    tacTick();
}
// CBA_TACTICIAN_END
