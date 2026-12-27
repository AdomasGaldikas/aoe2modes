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
// CBA_ADMISSION_END
