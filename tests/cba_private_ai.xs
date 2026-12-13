// Private referee. Read only, never orders units or modifies the match.
float qaSafeHealth(int owner = 0, int ref = -1) {
    if (tacOwns(owner, ref)) return(xsGetUnitHitpoints(ref));
    return(0);
}

void qaArmy(int color = 0, int owner = 0) {
    if (gTacData < 0) return;
    float gateLife = 0.0;
    for (slot = 0; < 3) {
        int gate = tacGet(color, tGate0 + slot);
        if (tacOwns(owner, gate)) gateLife = gateLife + xsGetUnitHitpoints(gate);
    }
    qaHeader(color, owner, -100000);
    xsWriteFloat(xsGetPlayerType(owner));
    xsWriteFloat(tacGet(color, tBot));
    xsWriteFloat(tacGet(color, tPhase));
    xsWriteFloat(tacGet(color, tTarget));
    xsWriteFloat(tacGet(color, tLastFocus));
    xsWriteFloat(tacGet(color, tCount));
    xsWriteFloat(tacGet(color, tHome));
    xsWriteFloat(tacGet(color, tThreat));
    xsWriteFloat(tacGet(color, tInside));
    xsWriteFloat(tacGet(color, tLaunch));
    xsWriteFloat(tacGet(color, tAttacks));
    xsWriteFloat(tacGet(color, tOrders));
    xsWriteFloat(tacGet(color, tCalls));
    xsWriteFloat(xsTriggerVariable(144 + color));
    xsWriteFloat(tacGet(color, tProjects));
    xsWriteFloat(tacGet(color, tTrained));
    xsWriteFloat(tacGet(color, tResearch));
    xsWriteFloat(tacGet(color, tBuilders));
    xsWriteFloat(tacGet(color, tBarracks));
    xsWriteFloat(tacGet(color, tRange));
    xsWriteFloat(tacGet(color, tStable));
    xsWriteFloat(tacGet(color, tWorkshop));
    xsWriteFloat(tacGet(color, tLife));
    xsWriteFloat(gateLife);

    int front = 0;
    int fighting = 0;
    int stuck = 0;
    int ordered = 0;
    int away = 0;
    int infantry = 0;
    int cavalry = 0;
    int ranged = 0;
    float x = -1.0;
    float y = -1.0;
    float action = -1.0;
    float target = -1.0;
    int count = tacGet(color, tCount);
    for (i = 0; < count) {
        int ref = xsArrayGetInt(gTacArmy, color * tMaxArmy + i);
        if (tacOwns(owner, ref) == false) continue;
        vector p = xsGetUnitPosition(ref);
        int place = tacCourt(p);
        if (place != color) away++;
        if (xsGetUnitClass(ref) == 906) infantry++;
        if (xsGetUnitClass(ref) == 912) cavalry++;
        if (xsGetUnitAttribute(ref, cMaxRange, -1) >= 3) ranged++;
        if (place > 0 && tacTeam(place) != tacTeam(color)) front++;
        float job = xsGetUnitProperty(ref, 10009, -1);
        if (job == 600) fighting++;
        if (job == 606 || job < 0) stuck++;
        if (job == 610 || job == 633) ordered++;
        if (x < 0.0 || (place != color && action != 600)) {
            x = xsVectorGetX(p);
            y = xsVectorGetY(p);
            action = job;
            target = xsGetUnitProperty(ref, 10007, -1);
        }
    }
    int own = 0;
    int foreign = 0;
    int rear = 0;
    int blocked = 0;
    vector worker = vector(-1,-1,-1);
    float jobId = -1.0;
    float at = -1.0;
    if (qaSurvey < 0) qaSurvey = xsArrayCreateInt(0, -1, "qaSurvey");
    qaSurvey = xsGetPlayerUnitIds(owner, -1, qaSurvey);
    for (j = 0; < xsArrayGetSize(qaSurvey)) {
        int b = xsArrayGetInt(qaSurvey, j);
        if (tacOwns(owner, b) == false) continue;
        int id = xsGetUnitObjectId(b);
        if (xsGetUnitClass(b) == 904) {
            worker = xsGetUnitPosition(b);
            jobId = xsGetUnitProperty(b, 10009, -1);
            at = xsGetUnitProperty(b, 10007, -1);
            if (tacCourt(worker) != color) blocked++;
            if (tacDistance(worker, tacPoint(color, -9.0)) < 100.0) rear++;
        }
        if (id != 12 && id != 87 && id != 101 && id != 49) continue;
        if (tacCourt(xsGetUnitPosition(b)) == color) own++;
        else foreign++;
    }
    qaHeader(color, owner, -100001);
    xsWriteFloat(tacGet(color, tCenter));
    xsWriteFloat(front);
    xsWriteFloat(fighting);
    xsWriteFloat(stuck);
    xsWriteFloat(ordered);
    xsWriteFloat(away);
    xsWriteFloat(tacGet(color, tSiegeCount));
    xsWriteFloat(tacGet(color, tGateDamage));
    xsWriteFloat(x);
    xsWriteFloat(y);
    xsWriteFloat(action);
    xsWriteFloat(target);
    xsWriteFloat(tacGet(color, tDamaged));
    xsWriteFloat(tacGet(color, tRoute));
    xsWriteFloat(tacGet(color, tScouts));
    xsWriteFloat(tacGet(color, tReady));
    xsWriteFloat(tacGet(color, tSince));
    xsWriteFloat(tacGet(color, tHelpUntil));
    xsWriteFloat(tacGet(color, tPing));
    xsWriteFloat(tacGet(color, tPingUntil));
    xsWriteFloat(tacGet(color, tPauseUntil));
    xsWriteFloat(tacGet(color, tFoundation));
    xsWriteFloat(own);
    xsWriteFloat(foreign);
    qaHeader(color, owner, -100002);
    vector goal = tacPoint(tacGet(color, tTarget), 23.0);
    xsWriteFloat(xsVectorGetX(goal));
    xsWriteFloat(xsVectorGetY(goal));
    xsWriteFloat(xsVectorGetX(worker));
    xsWriteFloat(xsVectorGetY(worker));
    xsWriteFloat(jobId);
    xsWriteFloat(at);
    xsWriteFloat(blocked);
    xsWriteFloat(tacGet(color, tProjects));
    xsWriteFloat(xsGetTechState(96, owner));
    xsWriteFloat(rear);
    xsWriteFloat(xsGetObjectAttribute(owner, 1258, cAvailableFlag));
    xsWriteFloat(xsGetObjectAttribute(owner, 1258, cTrainLocation));
    xsWriteFloat(xsGetObjectAttribute(owner, 12, cAvailableFlag));
    xsWriteFloat(xsGetObjectAttribute(owner, 87, cAvailableFlag));
    xsWriteFloat(xsGetObjectAttribute(owner, 101, cAvailableFlag));
    for (index = 0; < 4) {
        int producer = tacGet(color, tBarracks + index);
        vector pos = vector(-1,-1,-1);
        if (tacOwns(owner, producer)) pos = xsGetUnitPosition(producer);
        xsWriteFloat(xsVectorGetX(pos));
        xsWriteFloat(xsVectorGetY(pos));
    }
    xsWriteFloat(xsGetObjectAttribute(owner, 49, cAvailableFlag));
    qaHeader(color, owner, -100003);
// PRIVATE_QUEUE
    qaHeader(color, owner, -100004);
    int leader = tacGet(color, tLeader);
    xsWriteFloat(qaSafeHealth(owner, leader));
    if (tacOwns(owner, leader)) {
        xsWriteFloat(xsGetUnitAttribute(leader, cHitpoints, -1));
        xsWriteFloat(xsVectorGetX(xsGetUnitPosition(leader)));
        xsWriteFloat(xsVectorGetY(xsGetUnitPosition(leader)));
        xsWriteFloat(xsGetUnitProperty(leader, 10007, -1));
        xsWriteFloat(xsGetUnitProperty(leader, 10009, -1));
    }
    else {
        for (pad = 0; < 5) {
            xsWriteFloat(-1);
        }
    }
    xsWriteFloat(tacGet(color, tLeaderPushUntil));
    xsWriteFloat(tacGet(color, tLastDamage));
    xsWriteFloat(tacGet(color, tGateFocus));
    xsWriteFloat(tacGet(color, tCastleFocus));
    xsWriteFloat(tacGet(color, tBreach));
    xsWriteFloat(tacGet(color, tTargetSince));
    xsWriteFloat(tacGet(color, tPriority));
    xsWriteFloat(xsArrayGetInt(gCbaBuilderThresholdByCiv, xsGetPlayerCivilization(owner)));
    for (g = 0; < 3) {
        xsWriteFloat(qaSafeHealth(owner, tacGet(color, tGate0 + g)));
    }
    for (k = 0; < 4) {
        xsWriteFloat(qaSafeHealth(owner, tacGet(color, tCastle0 + k)));
    }
    xsWriteFloat(infantry);
    xsWriteFloat(cavalry);
    xsWriteFloat(ranged);
}
