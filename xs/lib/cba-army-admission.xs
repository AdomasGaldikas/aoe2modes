// Castle waves and earned reinforcements use the same check before each birth.
bool cbaArmyHasRoom(int owner = 0, int unit = -1) {
    if (cbaHasPopulationRoom(owner, unit, 1) == false) return(false);
    int civ = xsGetPlayerCivilization(owner);
    if (civ < 1 || civ >= xsArrayGetSize(gCbaCapByCiv)) return(false);
    int limit = xsArrayGetInt(gCbaCapByCiv, civ);
    // The controller Penguin occupies one point of military population.
    float occupied = xsPlayerAttribute(owner, cAttributeMilitaryPopulation) - 1;
    if (occupied >= limit) return(false);
    return(true);
}
