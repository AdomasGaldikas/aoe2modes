// CBA_ARMY_REPORT_BEGIN
int gCbaWaveHintSeen = -1;
int gCbaReportLastSeen = -1;
int gCbaReportBuilders = -1;

// Requested on the white King only. Include male, female and working villagers.
int cbaCountBuilders(int owner = 0) {
    if (gCbaReportBuilders < 0) gCbaReportBuilders = xsArrayCreateInt(0, -1, "cbaReportBuilders");
    gCbaReportBuilders = xsGetPlayerUnitIds(owner, 904, gCbaReportBuilders);
    int i = 0;
    int total = 0;
    int count = xsArrayGetSize(gCbaReportBuilders);
    while (i < count) {
        int ref = xsArrayGetInt(gCbaReportBuilders, i);
        i = i + 1;
        if (xsDoesUnitExist(ref) == false) continue;
        if (xsGetUnitOwner(ref) != owner || xsGetUnitHitpoints(ref) <= 0) continue;
        if (xsGetUnitClass(ref) == 904) total = total + 1;
    }
    return(total);
}

bool cbaReportCastle(int refId = -1, int owner = 0) {
    if (xsDoesUnitExist(refId) == false) return(false);
    if (xsGetUnitHitpoints(refId) <= 0) return(false);
    return(xsGetUnitOwner(refId) == owner);
}

int cbaReportCastleCount(int color = 0, int owner = 0) {
    int count = 0;
${CASTLES}
    return(count);
}

int cbaReportOwner(int color = 0) {
    if (color < 1 || color > 8) return(0);
    if (xsTriggerVariable(${READY}) != 1) return(0);
    if (xsTriggerVariable(${ACTIVE} + color - 1) != 1) return(0);
    int owner = cbaWorldPlayerForColor(color);
    if (owner < 1 || xsGetPlayerInGame(owner) == false) return(0);
    int civ = xsGetPlayerCivilization(owner);
    if (civ < 1 || civ >= xsArrayGetSize(gCbaUnitByCiv)) return(0);
    if (xsArrayGetInt(gCbaUnitByCiv, civ) < 0) return(0);
    return(owner);
}

int cbaReportBlock(int owner = 0, int unitId = -1) {
    if (cbaHasPopulationRoom(owner, unitId, 1) == false) return(1);
    if (cbaArmyHasRoom(owner, unitId) == false) return(2);
    return(0);
}

string cbaReportHeroes(int color = 0, int owner = 0) {
    int kills = xsCeilToInt(xsPlayerAttribute(owner, cAttributeKills));
    string prefix = "<YELLOW>";
    if (kills == 1) prefix = prefix + "1 kill | ";
    else prefix = prefix + kills + " kills | ";
    int civ = xsGetPlayerCivilization(owner);
    int castle = cbaCastleKills(civ);
    int imperial = cbaImperialKills(civ);
    if (kills < castle) prefix = prefix + "Castle at " + castle + " | ";
    else if (kills < imperial) prefix = prefix + "Imperial at " + imperial + " | ";
    string state = "";
    if (xsTriggerVariable(${HERO} + color - 1) == 0) state = " (Penguin OFF)";
    else if (kills >= ${FIRST_TIER} && cbaPopulationRoom(owner) < 1.0) state = " (no room)";
${HEROES}
}

string cbaReportArmy(int color = 0, int owner = 0) {
    int civ = xsGetPlayerCivilization(owner);
    int total = cbaReportCastleCount(color, owner);
    if (total == 0) return("<YELLOW>No surviving Castles.");
    int interval = cbaTeamInterval(color, civ);
    int extra = interval - xsArrayGetInt(gCbaIntervalByCiv, civ);
    int limit = xsArrayGetInt(gCbaCapByCiv, civ);
    float occupied = cbaArmyOccupied(owner, civ);
    if (occupied < 0) occupied = 0;
    int used = xsCeilToInt(occupied);
    float gap = 1.0 * used - occupied;
    int level = xsTriggerVariable(${ARMY} + color - 1);
    string line = "<YELLOW>";
    if (level == 0) line = line + "HOLD";
    else line = line + "Route " + level;
    if (total == 1) line = line + " | 1 Castle";
    else line = line + " | " + total + " Castles";
    line = line + " / " + interval + "s";
    if (extra > 0) line = line + " (+" + extra + "s team)";
    line = line + " | ";
    if (civ == 14) line = line + "Conquistadors ";
    else line = line + "Military ";
    if (gap == 0.0) line = line + used;
    else if (gap == 0.5) line = line + (used - 1) + ".5";
    else line = line + occupied;
    line = line + "/" + limit + " | ";
    int blocked = cbaReportBlock(owner, xsArrayGetInt(gCbaUnitByCiv, civ));
    if (blocked == 1) return(line + "Waiting for population space");
    if (blocked == 2) return(line + "Waves paused");
    int due = xsArrayGetInt(gCbaNextSpawnByColor, color);
    if (due == 0) return(line + "Starting waves");
    int seconds = due - xsGetGameTime();
    if (seconds <= 0) return(line + "Wave due");
    return(line + "Next wave in " + seconds + "s");
}

void cbaReadReport(int color = 0) {
    int owner = cbaReportOwner(color);
    if (owner < 1) return;
    string army = cbaReportArmy(color, owner);
    string heroes = cbaReportHeroes(color, owner);
    int workers = cbaCountBuilders(owner);
    // Resolve on every client. Only the final presentation is local.
    if (owner == xsUnsyncGetLocalPlayerId()) {
        xsChatData(army);
        xsChatData(heroes);
        if (workers > 0) {
            xsChatData("<GREEN>Builders alive " + workers + " | New pairs at rear flags | Go to Idle Villager to cycle.");
        }
    }
}

// In DE the inverted multiplayer condition can fire while selection is
// unchanged. Record actual sightings instead, in the synchronized domain.
void cbaSelectedReport(int color = 0) {
    if (color < 1 || color > 8 || gCbaReportLastSeen < 0) return;
    int now = xsGetGameTime();
    int previous = xsArrayGetInt(gCbaReportLastSeen, color);
    xsArraySetInt(gCbaReportLastSeen, color, now);
    if (now - previous <= 2) return;
    cbaReadReport(color);
}

${WRAPPERS}

void cbaWaveHint(int color = 0) {
    if (xsArrayGetInt(gCbaWaveHintSeen, color) != 0) return;
    int due = xsArrayGetInt(gCbaNextSpawnByColor, color);
    if (due <= 0) return;
    int late = xsGetGameTime() - due;
    if (late < ${DELAY}) return;
    int owner = cbaReportOwner(color);
    if (owner < 1) return;
    int civ = xsGetPlayerCivilization(owner);
    int blocked = cbaReportBlock(owner, xsArrayGetInt(gCbaUnitByCiv, civ));
    if (blocked == 0) return;
    if (cbaReportCastleCount(color, owner) == 0) return;
    xsArraySetInt(gCbaWaveHintSeen, color, 1);
    if (owner == xsUnsyncGetLocalPlayerId()) {
        if (blocked == 1) xsChatData("<YELLOW>Castle waves need population space. Select your white King for details.");
        else if (civ == 14) xsChatData("<YELLOW>Conquistador limit reached. Heroes and support use separate space.");
        else xsChatData("<YELLOW>Waves paused. Heroes and trained troops count. Check your white King.");
    }
}

void cbaWaveHintTick() {
    if (gCbaReportLastSeen < 0) gCbaReportLastSeen = xsArrayCreateInt(9, -10, "cbaReportLastSeen");
    if (xsTriggerVariable(${READY}) != 1) return;
    if (gCbaWaveHintSeen < 0) gCbaWaveHintSeen = xsArrayCreateInt(9, 0, "cbaWaveHintSeen");
    for (color = 1; <= 8) {
        cbaWaveHint(color);
    }
}

rule cbaWaveHints
    active
    minInterval 1
{
    cbaWaveHintTick();
}
// CBA_ARMY_REPORT_END
