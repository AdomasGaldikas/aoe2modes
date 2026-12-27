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

// DE attribute 129 floors combat HP at a fraction of this individual unit's
// maximum. The Scorpion stays selectable and can still be removed on expiry.
void cbaArmBackup(int owner = 0, int ref = -1) {
    xsEffectAmount(cSetUnitAttribute, ref, 129, 1.0, owner);
    // The packed attack operand only has one byte for the amount. Normalize
    // the existing pierce class, then double eight times (200 means 200%).
    // 125 * 256 = 32000, below the signed 16-bit ceiling.
    float basePierce = xsGetUnitAttribute(ref, cAttack, cDamageClassPierce);
    xsEffectAmount(cAddUnitAttribute, ref, cAttack, 256.0 * cDamageClassPierce + 125 - basePierce, owner);
    for (step = 0; < 8) {
        xsEffectAmount(cMulUnitAttribute, ref, cAttack, 256 * cDamageClassPierce + 200, owner);
    }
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
    }
    // Only arm a complete group. The six references belong to this color.
    for (index = 0; < 6) {
        cbaArmBackup(owner, xsArrayGetInt(gBackupRefs, start + index));
    }
    xsArraySetInt(gBackupReady, color, 1);
}
