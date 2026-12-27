#include <algorithm>
#include <cassert>
#include <map>
#include <vector>

struct vector {
    int x, y, z;
    vector(int x_, int y_, int z_) : x(x_), y(y_), z(z_) {}
};
struct Unit {
    int owner, type, hp = 40, maxHp = 40, attack = 11;
    float hpFloor = 0;
    void takeHit(int amount) { hp = std::max(int(maxHp * hpFloor), hp - amount); }
};
std::vector<std::vector<int>> ints;
std::vector<std::vector<vector>> points;
std::map<int, Unit> units;
int nextId = 100, room = 100, blockedPad = -1;
bool eliminated = false;
const int cAttack = 9, cSetUnitAttribute = 10, cAddUnitAttribute = 11;
const int cMulUnitAttribute = 12, cDamageClassPierce = 3;
int writes = 0, baseAttack = 11;
int xsArrayCreateInt(int size, int fill, const char*) { ints.emplace_back(size, fill); return ints.size()-1; }
int xsArrayGetInt(int handle, int i) { return ints.at(handle).at(i); }
void xsArraySetInt(int handle, int i, int val) { ints.at(handle).at(i) = val; }
int xsArrayCreateVector(int size, vector fill, const char*) { points.emplace_back(size, fill); return points.size()-1; }
vector xsArrayGetVector(int h, int i) { return points.at(h).at(i); }
void xsArraySetVector(int h, int i, vector v) { points.at(h).at(i) = v; }
int xsTriggerVariable(int i) { assert(i >= 48 && i <= 55); return eliminated; }
int cbaWorldPlayerForColor(int color) { return color == 3 ? 7 : 2; }
bool cbaHasPopulationRoom(int owner, int type, int count) {
    assert((owner == 7 || owner == 2) && type == 279 && count == 6); return room >= count;
}
int xsCreateUnit(int type, int owner, vector p, bool foundation, bool sound, bool collision) {
    assert(!foundation && !sound && collision && type == 279);
    if (blockedPad == p.x) return -1;
    int id = nextId++; units[id] = Unit{owner, type, 40, 40, baseAttack}; --room; return id;
}
bool xsDoesUnitExist(int id) { return units.count(id) > 0; }
void xsRemoveUnit(int id) { assert(units.erase(id) == 1); ++room; }
void xsEffectAmount(int operation, int id, int attr, int amount, int owner) {
    Unit& unit = units.at(id);
    ++writes;
    assert(id >= 100 && unit.owner == owner && unit.type == 279);
    if (operation == cSetUnitAttribute) {
        assert(attr == 129 && amount == 1);
        unit.hpFloor = amount;
        return;
    }
    // Decode the engine's packed attack class and magnitude independently.
    assert(attr == cAttack && amount / 256 == cDamageClassPierce);
    int value = amount % 256;
    if (operation == cAddUnitAttribute) unit.attack += value;
    else {
        assert(operation == cMulUnitAttribute);
        unit.attack = unit.attack * value / 100;
    }
    assert(unit.attack > 0 && unit.attack <= 32767);
}
int xsGetUnitAttribute(int id, int attr, int damageClass) {
    assert(attr == cAttack && damageClass == cDamageClassPierce);
    return units.at(id).attack;
}

// BACKUP_XS

int main() {
    units[10] = Unit{7, 279}; // Ordinary Scorpion on the same side.
    room = 5; cbaPrepareBackup(3);
    assert(!cbaHasBackup(3) && nextId == 100);
    room = 6;
    for (blockedPad = 12; blockedPad < 18; ++blockedPad) {
        cbaPrepareBackup(3);
        assert(!cbaHasBackup(3) && units.size() == 1 && room == 6 && writes == 0);
    }
    blockedPad = -1;
    for (int color=1; color<=8; ++color) {
        room = 6;
        baseAttack = (color % 2 == 0) ? 11 : 15;
        cbaPrepareBackup(color);
        assert(cbaHasBackup(color) && room == 0);
        for (int slot=0; slot<6; ++slot) {
            int ref = xsArrayGetInt(gBackupRefs, 6*(color-1) + slot);
            auto &scorpion = units.at(ref);
            assert(scorpion.owner == cbaWorldPlayerForColor(color));
            assert(scorpion.hp == 40 && scorpion.hpFloor == 1 && scorpion.attack == 32000);
            scorpion.takeHit(1);
            scorpion.takeHit(32000);
            scorpion.takeHit(1000000);
            assert(scorpion.hp == scorpion.maxHp);
            // Direct and reduced piercing hits against an armoured ram, hero and Castle.
            for (auto [hp, armour] : std::map<int,int>{{270,195}, {2500,8}, {4800,11}, {9000,14}}) {
                Unit target{1, 82, hp, hp};
                target.takeHit((scorpion.attack - armour) * 3 / 8);
                assert(target.hp == 0);
            }
        }
        room = 10;
        int after = nextId;
        cbaPrepareBackup(color);
        assert(after == nextId);
    }
    assert(units.size() == 49);
    int ref = xsArrayGetInt(gBackupRefs, 12);
    units.at(ref).owner = 2; units.at(ref).type = 542; // Transferred and upgraded.
    xsRemoveUnit(xsArrayGetInt(gBackupRefs, 13)); // Already removed on elimination.
    cbaReleaseBackup(3);
    assert(!cbaHasBackup(3) && cbaHasBackup(8) && units.count(ref) == 0 && units.size() == 43);
    for (int color=1; color<=8; ++color) cbaReleaseBackup(color);
    assert(units.size()==1 && units.at(10).attack==11 && units.at(10).hpFloor==0);
    units.at(10).takeHit(100);
    assert(units.at(10).hp==0);
    eliminated = true; cbaPrepareBackup(3); assert(!cbaHasBackup(3));
}
