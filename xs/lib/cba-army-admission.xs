// CBA_ADMISSION_BEGIN
int gCbaArmyRefs = -1;

// Castle waves, RAM reserves and the white King must count the same troops.
// Reuse one synchronized scratch array. Live ownership also handles deaths,
// conversion, elite upgrades and reinforcements already delivered this tick.
float cbaArmyOccupied(int owner = 0, int civ = 0) {
    // Ordinary armies share military space except for the controller Penguin.
    if (civ != 14) return(xsPlayerAttribute(owner, cAttributeMilitaryPopulation) - 1);
    if (gCbaArmyRefs < 0) gCbaArmyRefs = xsArrayCreateInt(0, -1, "cbaArmyRefs");
    gCbaArmyRefs = xsGetPlayerUnitIds(owner, -1, gCbaArmyRefs);
    int occupied = 0;
    int position = 0;
    int total = xsArrayGetSize(gCbaArmyRefs);
    while (position < total) {
        int unitRef = xsArrayGetInt(gCbaArmyRefs, position);
        position = position + 1;
        if (xsDoesUnitExist(unitRef) && xsGetUnitOwner(unitRef) == owner && xsGetUnitHitpoints(unitRef) > 0) {
            int unitId = xsGetUnitObjectId(unitRef);
            if (unitId == 771 || unitId == 773) occupied = occupied + 1;
        }
    }
    return(occupied);
}

// Castle waves and earned reinforcements use the same check before each birth.
bool cbaArmyHasRoom(int owner = 0, int unit = -1) {
    if (cbaHasPopulationRoom(owner, unit, 1) == false) return(false);
    int civ = xsGetPlayerCivilization(owner);
    if (civ < 1 || civ >= xsArrayGetSize(gCbaCapByCiv)) return(false);
    int limit = xsArrayGetInt(gCbaCapByCiv, civ);
    return(cbaArmyOccupied(owner, civ) < limit);
}
// The two CBA sides are fixed by map color, not by remapped lobby slot.
// Read only. Two, three or four matching picks add 1, 3 or 6 seconds.
// Never reset a timer already running when a teammate falls.
int cbaTeamInterval(int color = 0, int civ = 0) {
    int interval = xsArrayGetInt(gCbaIntervalByCiv, civ);
    if (color < 1 || color > 8) return(interval);
    int position = 1;
    if (color > 4) position = 5;
    int total = position + 4;
    int extra = 0;
    while (position < total) {
        int candidate = position;
        position = position + 1;
        if (candidate != color && xsTriggerVariable(120 + candidate) == 1 && xsTriggerVariable(47 + candidate) == 0) {
            int owner = cbaWorldPlayerForColor(candidate);
            if (owner > 0) {
                if (xsGetPlayerInGame(owner) && xsGetPlayerCivilization(owner) == civ) {
                    extra = extra + 1;
                    interval = interval + extra;
                }
            }
        }
    }
    return(interval);
}
// CBA_ADMISSION_END
