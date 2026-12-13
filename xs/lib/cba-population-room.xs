// The Castle housing pool can exceed the population limit chosen by the host.
// Observe both, without ever writing the engine's population resources.
float cbaPopulationRoom(int owner = 0) {
    if (owner < 1) return(0.0);
    float room = xsPlayerAttribute(owner, cAttributePopulationCap);
    float limit = xsPlayerAttribute(owner, cAttributeUnitLimit);
    // DE rejects a subtraction after && in a float comparison at load time.
    if (limit <= 0.0) return(room);
    limit = limit - xsPlayerAttribute(owner, cAttributePopulation);
    if (limit < room) return(limit);
    return(room);
}
