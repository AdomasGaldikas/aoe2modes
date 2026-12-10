    int interval = xsArrayGetInt(gCbaIntervalByCiv, civilization);
    int limit = xsArrayGetInt(gCbaCapByCiv, civilization);
    xsChatData("[CBA] Your Castles start on HOLD. Each living Castle sends one soldier every "
        + interval + "s. Army limit: " + limit + " military population. Gather several waves before pushing.");
