    int interval = xsArrayGetInt(gCbaIntervalByCiv, civilization);
    int limit = xsArrayGetInt(gCbaCapByCiv, civilization);
    if (civilization == 14) xsChatData("<YELLOW>HOLD | 1 per Castle / " + interval + "s | " + limit + " Conquistadors");
    else xsChatData("<YELLOW>HOLD | 1 per Castle / " + interval + "s | Cap " + limit);
    if (threshold == 1) xsChatData("2 builders per raze");
    else xsChatData("2 builders per raze from #" + threshold);
    xsChatData("Gather waves. Push together.");
