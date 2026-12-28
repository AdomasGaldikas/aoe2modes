// CBA_CONFIRM_BEGIN
// 0 idle, -1 waiting for a return to snow, -2 first sighting on the mark,
// positive values are expiry times. Only the owner gets the prompt.
int gCbaCallUntil = -1;
int gCbaCallOwner = -1;
int gCbaCallSince = -1;

int cbaCallPlayer(int color = 0, int kingRef = -1) {
    if (color < 1 || color > 8) return(0);
    if (xsTriggerVariable(56) != 1 || xsTriggerVariable(31 + color) != 1) return(0);
    if (xsTriggerVariable(47 + color) != 0 || xsTriggerVariable(144 + color) != 1) return(0);
    int owner = cbaWorldPlayerForColor(color);
    if (owner < 1 || xsGetPlayerInGame(owner) == false) return(0);
    if (xsGetPlayerType(owner) != cPlayerTypeHuman) return(0);
    if (xsDoesUnitExist(kingRef) == false) return(0);
    if (xsGetUnitOwner(kingRef) != owner || xsGetUnitHitpoints(kingRef) <= 0) return(0);
    return(owner);
}

void cbaBackupHint(int owner = 0, string hint = "") {
    if (owner == xsUnsyncGetLocalPlayerId()) xsChatData(hint);
}

void cbaMarkBackup(int color = 0, int kingRef = -1) {
    int owner = cbaCallPlayer(color, kingRef);
    if (owner == 0) return;
    if (gCbaCallUntil < 0) {
        gCbaCallUntil = xsArrayCreateInt(9, 0, "cbaCallUntil");
        gCbaCallOwner = xsArrayCreateInt(9, 0, "cbaCallOwner");
        gCbaCallSince = xsArrayCreateInt(9, 0, "cbaCallSince");
    }
    int until = xsArrayGetInt(gCbaCallUntil, color);
    int now = xsGetGameTime();
    if (until == -1) return;
    if (until == 0) {
        xsArraySetInt(gCbaCallSince, color, now);
        xsArraySetInt(gCbaCallOwner, color, owner);
        xsArraySetInt(gCbaCallUntil, color, -2);
        return;
    }
    if (xsArrayGetInt(gCbaCallOwner, color) != owner) {
        xsArraySetInt(gCbaCallUntil, color, -1);
        return;
    }
    if (until == -2) {
        if (now <= xsArrayGetInt(gCbaCallSince, color)) return;
        xsArraySetInt(gCbaCallUntil, color, now + 12);
        cbaBackupHint(owner, "<YELLOW>Scorpion Backup? Move this King back to snow within 12s to confirm. Wait to cancel.");
        return;
    }
    if (now > until) {
        xsArraySetInt(gCbaCallUntil, color, -1);
        cbaBackupHint(owner, "<GREEN>Backup cancelled. Return to snow to reset. Your call is still available.");
    }
}

void cbaConfirmBackup(int color = 0, int kingRef = -1) {
    if (gCbaCallUntil < 0 || color < 1 || color > 8) return;
    int until = xsArrayGetInt(gCbaCallUntil, color);
    if (until == 0) return;
    // A return is one attempt. Never spend a stale request later when a pad opens.
    xsArraySetInt(gCbaCallUntil, color, 0);
    if (until < 1) return;
    int owner = cbaCallPlayer(color, kingRef);
    if (owner < 1 || owner != xsArrayGetInt(gCbaCallOwner, color)) return;
    int now = xsGetGameTime();
    int armedAt = until - 12;
    if (now > until || now <= armedAt) {
        cbaBackupHint(owner, "<GREEN>Backup cancelled. Move to the mark again when ready.");
        return;
    }
    if (cbaHasBackup(color)) return;
    cbaPrepareBackup(color);
    if (cbaHasBackup(color) == false) {
        cbaBackupHint(owner, "<YELLOW>Backup saved. Clear six landing spots and six population slots, then try again.");
    }
}
// CBA_CONFIRM_END
