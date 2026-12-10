#include <cassert>
#include <map>
#include <vector>

struct vector {
    int x, y, z;
    vector(int x_, int y_, int z_) : x(x_), y(y_), z(z_) {}
};
struct Unit { int owner, type, hp = 40, maxHp = 40, attack = 12; };
std::vector<std::vector<int>> ints;
std::vector<std::vector<vector>> points;
std::map<int, Unit> units;
int nextId = 100, room = 100, blockedPad = -1;
bool eliminated = false;
const int cHitpoints = 0, cAttack = 9, cAddUnitAttribute = 11, cDamageClassPierce = 3;
int xsArrayCreateInt(int size, int fill, const char*) { ints.emplace_back(size, fill); return ints.size()-1; }
int xsArrayGetInt(int handle, int i) { return ints.at(handle).at(i); }
void xsArraySetInt(int handle, int i, int val) { ints.at(handle).at(i) = val; }
int xsArrayCreateVector(int size, vector fill, const char*) { points.emplace_back(size, fill); return points.size()-1; }
vector xsArrayGetVector(int h, int i) { return points.at(h).at(i); }
void xsArraySetVector(int h, int i, vector v) { points.at(h).at(i) = v; }
int xsTriggerVariable(int i) { assert(i == 50 || i == 55); return eliminated; }
int cbaWorldPlayerForColor(int color) { return color == 3 ? 7 : 2; }
bool cbaHasPopulationRoom(int owner, int type, int count) {
    assert((owner == 7 || owner == 2) && type == 279 && count == 6); return room >= count;
}
int xsCreateUnit(int type, int owner, vector p, bool foundation, bool sound, bool collision) {
    assert(!foundation && !sound && collision && type == 279);
    if (blockedPad == p.x) return -1;
    int id = nextId++; units[id] = Unit{owner, type}; --room; return id;
}
bool xsDoesUnitExist(int id) { return units.count(id) > 0; }
void xsRemoveUnit(int id) { assert(units.erase(id) == 1); ++room; }
void xsEffectAmount(int operation, int id, int attr, int amount, int owner) {
    Unit& unit = units.at(id);
    assert(operation == cAddUnitAttribute && unit.owner == owner);
    if (attr == cHitpoints) { assert(amount == 100); unit.maxHp += amount; }
    else { assert(attr == cAttack && amount == 776); unit.attack += 8; }
}
int xsGetUnitAttribute(int id, int attribute, int amountClass) {
    assert(attribute == cHitpoints && amountClass == -1); return units.at(id).maxHp;
}
void xsSetUnitHitpoints(int id, int hp) { units.at(id).hp = hp; }

// BACKUP_XS

int main() {
    units[10] = Unit{7, 279}; // unrelated Scorpion at the same base
    room = 5; cbaPrepareBackup(3);
    assert(!cbaHasBackup(3) && nextId == 100);
    room = 6; blockedPad = 15; cbaPrepareBackup(3); // fourth pad is obstructed
    assert(!cbaHasBackup(3) && units.size() == 1 && room == 6);
    blockedPad = -1; cbaPrepareBackup(3);
    assert(cbaHasBackup(3) && units.size() == 7 && room == 0);
    room = 10; int after = nextId; cbaPrepareBackup(3); assert(nextId == after);
    cbaPrepareBackup(8); assert(cbaHasBackup(8) && units.size() == 13);
    int ref = xsArrayGetInt(gBackupRefs, 12);
    assert(units.at(ref).hp == 140 && units.at(ref).attack == 20);
    units.at(ref).owner = 2; units.at(ref).type = 542; // transferred and upgraded
    xsRemoveUnit(xsArrayGetInt(gBackupRefs, 13)); // died before expiry
    cbaReleaseBackup(3);
    assert(!cbaHasBackup(3) && cbaHasBackup(8) && units.count(ref) == 0 && units.size() == 7);
    assert(units.at(10).hp == 40 && units.at(10).attack == 12);
    cbaReleaseBackup(3); cbaReleaseBackup(8); assert(units.size() == 1);
    eliminated = true; cbaPrepareBackup(3); assert(!cbaHasBackup(3));
}
