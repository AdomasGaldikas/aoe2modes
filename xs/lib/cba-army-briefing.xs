    int interval = xsArrayGetInt(gCbaIntervalByCiv, civilization);
    for (seat = 1; <= 8) {
        if (cbaWorldPlayerForColor(seat) == localPlayer) interval = cbaTeamInterval(seat, civilization);
    }
    int limit = xsArrayGetInt(gCbaCapByCiv, civilization);
    if (civilization == 14) xsChatData("<YELLOW>HOLD | 1 per Castle / " + interval + "s | " + limit + " Conquistadors");
    else xsChatData("<YELLOW>HOLD | 1 per Castle / " + interval + "s | Cap " + limit);
    if (threshold == 1) xsChatData("2 builders per raze");
    else xsChatData("2 builders per raze from #" + threshold);
    xsChatData("Gather waves. Push together.");
    xsChatData("Team picks | 2, 3 or 4 of one civilization add 1s, 3s or 6s to their waves. Check your white King.");
