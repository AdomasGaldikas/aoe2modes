int gBackupPads = -1;
int gBackupRefs = -1;
int gBackupReady = -1;

void cbaInitBackup() {
    if (gBackupPads >= 0) return;
    gBackupPads = xsArrayCreateVector(48, vector(-1, -1, -1), "backupPads");
    gBackupRefs = xsArrayCreateInt(48, -1, "backupRefs");
    gBackupReady = xsArrayCreateInt(9, 0, "backupReady");
/* PADS */
}

bool cbaHasBackup(int color = 0) {
    if (gBackupReady < 0) return(false);
    return(xsArrayGetInt(gBackupReady, color) == 1);
}

void cbaReleaseBackup(int color = 0) {
    if (gBackupRefs < 0) return;
    int start = 6 * (color - 1);
    for (slot = 0; < 6) {
        int ref = xsArrayGetInt(gBackupRefs, start + slot);
        if (ref >= 0 && xsDoesUnitExist(ref)) xsRemoveUnit(ref);
        xsArraySetInt(gBackupRefs, start + slot, -1);
    }
    xsArraySetInt(gBackupReady, color, 0);
}

void cbaPrepareBackup(int color = 0) {
    if (xsTriggerVariable(47 + color) == 1) return;
    int owner = cbaWorldPlayerForColor(color);
    if (owner < 1) return;
    if (cbaHasBackup(color)) return;
    if (cbaHasPopulationRoom(owner, 279, 6) == false) return;
    cbaInitBackup();
    int start = 6 * (color - 1);
    for (slot = 0; < 6) {
        int position = start + slot;
        vector point = xsArrayGetVector(gBackupPads, position);
        int ref = xsCreateUnit(279, owner, point, false, false, true);
        if (ref < 0) {
            // Roll back the group's tentative births in this same simulation
            // update. The native king, voice, charge and clock are untouched.
            cbaReleaseBackup(color);
            return;
        }
        xsArraySetInt(gBackupRefs, position, ref);
        xsEffectAmount(cAddUnitAttribute, ref, cHitpoints, 100, owner);
        xsSetUnitHitpoints(ref, xsGetUnitAttribute(ref, cHitpoints, -1));
        xsEffectAmount(cAddUnitAttribute, ref, cAttack, 256 * cDamageClassPierce + 8, owner);
    }
    xsArraySetInt(gBackupReady, color, 1);
}
