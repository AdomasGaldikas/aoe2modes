// CBA_PROGRESSION_BEGIN
// The native player selector belongs to the trigger. Only the identity-token
// owner may be used to query kills and civilization in XS.
int cbaProgressOwner(int selector = 0) {
    if (xsTriggerVariable(${READY}) != 1) return(0);
    for (color = 1; <= 8) {
        if (xsTriggerVariable(${NATIVE} + color - 1) != selector) continue;
        if (xsTriggerVariable(${ACTIVE} + color - 1) != 1) continue;
        int owner = cbaWorldPlayerForColor(color);
        if (owner > 0 && xsGetPlayerInGame(owner)) return(owner);
    }
    return(0);
}

int cbaProgressCiv(int selector = 0) {
    int owner = cbaProgressOwner(selector);
    if (owner < 1) return(0);
    return(xsGetPlayerCivilization(owner));
}

int cbaCastleKills(int civ = 0) {
${CASTLE}
    return(-1);
}

int cbaImperialKills(int civ = 0) {
${IMPERIAL}
    return(-1);
}

bool cbaSecondSmith(int selector = 0) {
    int civ = cbaProgressCiv(selector);
    return(${SECOND});
}

bool cbaAgeReady(int selector = 0, bool imperial = false) {
    int owner = cbaProgressOwner(selector);
    if (owner < 1) return(false);
    int civ = xsGetPlayerCivilization(owner);
    int threshold = cbaCastleKills(civ);
    if (imperial) threshold = cbaImperialKills(civ);
    if (threshold < 1) return(false);
    return(xsPlayerAttribute(owner, cAttributeKills) >= threshold);
}

${WRAPPERS}
// CBA_PROGRESSION_END
