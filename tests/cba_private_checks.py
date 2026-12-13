"""Build isolated single-player QA maps. Never imports into either released mode.

python tests/cba_private_checks.py build ra_speed 1213A
python tests/cba_private_checks.py read path/to/the/QA.xsdat --output observations.csv
Use a fresh label and the matching dataset. Fixed seats only for the artificial events.
"""

import argparse
import csv
import re
import struct
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from AoE2ScenarioParser.datasets.trigger_lists import Attribute, Operation

from aoe2modes import builder, registry

ROOT = Path(__file__).resolve().parents[1]
MAGIC = 127712062
HEADER = "magic mode time color native owner civ type".split()
ACTORS = (82, 731, 200, 168, 424, 426, 4, 74, 279, 83, 293)
TECHS = (67, 74, 81, 199, 211, 68, 76, 82, 200, 212, 102, 103)
FIELDS = "hp speed reload delay reach melee pierce ma pa pop accuracy count".split()
FIELDS += [f"tech{t}" for t in TECHS]
STATUS = ("age kills military population free razes villagers unitLimit robin theodoric charles harald "
          "khan castles active eliminated next armyRoute heroRoute stall selection team1 team2 tier").split()
TACTICS = ("playerType bot phase target focus count home threat inside launch attacks orders calls "
           "backup projects trained research builders barracks range stable workshop life gateLife").split()
FIELD = ("center front fighting stuck ordered away siege localAlert firstX firstY firstAction firstTarget "
         "damaged route scouts ready since helpUntil ping pingUntil pauseUntil foundation "
         "ownBuildings foreignBuildings").split()
RECORD = struct.Struct("<8i24f")
COURT = ("goalX goalY workerX workerY workerAction workerTarget blocked sites siegeTech inRear "
         "siegeReady siegeTrainLocation bAvailable rangeAvailable stableAvailable barracksX barracksY "
         "rangeX rangeY stableX stableY workX workY workshopAvailable").split()
QUEUE_TECHS = (93, 50, 82, 76, 68, 200, 212, 602, 215, 435, 96, 255)
QUEUE_UNITS = (1258, 422, 548, 1744, 1746, 93, 358, 359, 38, 283, 569, 7)
QUEUE = [f"upgrade{t}" for t in QUEUE_TECHS] + [f"produced{t}" for t in QUEUE_UNITS]
FRONT = ("leaderLife leaderMax leaderX leaderY leaderTarget leaderAction leaderPushUntil lastDamage "
         "gateTarget castleTarget breach pushSince enemyFocus buildersNeeded "
         "gate0HP gate1HP gate2HP castle0HP castle1HP castle2HP castle3HP "
         "infantry cavalry ranged").split()
assert len(FRONT) == 24
assert len(FIELDS) == len(STATUS) == len(TACTICS) == len(FIELD) == len(COURT) == len(QUEUE) == 24
LADDER = (199, 200, 249, 250, 299, 300, 349, 350, 399, 400, 449, 450, 499, 500, 599, 600, 649, 650,
          699, 700, 749, 750, 799, 800, 999, 1000, 1499, 1500, 1999, 2000, 2500, 2501, 3000, 3001,
          3499, 3500, 4999, 5000)


def milestones(ctx):
    def event(label, when):
        trigger = ctx.tm.add_trigger(f"QA {label}")
        trigger.new_condition.timer(timer=when)
        return trigger.new_effect

    def change(label, when, amount, owners, attribute=Attribute.UNITS_KILLED):
        effects = event(label, when)
        for owner in owners:
            effects.modify_resource(source_player=owner, tribute_list=attribute, operation=Operation.SET,
                                    quantity=amount)

    change("builders", 65, 4, [1], Attribute.RAZINGS)
    # Frequent clean samples of the early military count and both sides of
    # each unlock. P2 crosses all the gates at once. P7 stays in Feudal.
    change("leap", 90, 5000, [2])
    center = event("center", 25)
    for x, y in [(69, 69), (74, 74)]:
        center.create_object(source_player=1, object_list_unit_id=4, location_x=x, location_y=y)
    event("retreat", 194).remove_object(source_player=1, object_list_unit_id=4,
                                        area_x1=65, area_y1=65, area_x2=78, area_y2=78)
    for i, kills in enumerate(LADDER):
        change(f"ladder {kills}", 210 + 16 * i, kills, [1, 3, 4, 5, 6, 8])
    if ctx.spec.id == "ra_speed":
        # A Malay test player at 199.5 cannot receive a Khan. Free group
        # space so the same run checks births during Rush and their expiry.
        event("make room", 930).remove_object(source_player=1, object_list_unit_id=1125,
                                              area_x1=44, area_y1=20, area_x2=63, area_y2=38)
        # One opposing early departure, a qualifying teammate loss and refresh.
        for color, time in [(8, 865), (4, 915), (3, 1000)]:
            refs = [u.reference_id for u in ctx.um.units[color] if u.unit_const == 82]
            assert len(refs) == 4
            event(f"loss P{color}", time).remove_object(source_player=color, selected_object_ids=refs)


def measure(ctx, *, match=False):
    speed = ctx.spec.id == "ra_speed"
    leader = 731 if speed else 2750
    starters = [next(u.reference_id for u in ctx.um.units[c] if u.unit_const == leader) for c in range(1, 9)]
    lookup = "\n".join(f"    if (color == {c}) return({r});" for c, r in enumerate(starters, 1))
    techs = "\n".join(f"    xsWriteFloat(xsGetTechState({tech}, owner));" for tech in TECHS)
    objects = list(ACTORS) if speed else [*ACTORS, 2750]
    inspect = "\n".join(f"    qaType(color, owner, {uid});" for uid in objects)
    time_left = ("xsTriggerVariable(153)", "xsTriggerVariable(154)",
                 "xsArrayGetInt(gCbaHeroAnnounced, color)") if speed else (
                 "xsTriggerVariable(171)", "xsTriggerVariable(172)", "xsTriggerVariable(178)")
    inspection = ""
    if match:
        inspection = (ROOT / "tests/cba_private_ai.xs").read_text(encoding="utf8")
        calls = [f"    xsWriteFloat(xsGetTechState({t}, owner));" for t in QUEUE_TECHS]
        calls += [f"    xsWriteFloat(xsGetObjectCount(owner, {t}));" for t in QUEUE_UNITS]
        inspection = inspection.replace("// PRIVATE_QUEUE", "\n".join(calls))
    # DE stops appending at 1 MiB. A match needs the team snapshots only.
    # At most 151 snapshots x 8 seats x 6 records x 128 bytes over two hours.
    intervals = """    if (now > 200 && now <= 600 && slot % 3 != 0) return;
    if (now > 600 && now <= 1800 && slot % 6 != 0) return;
    if (now > 1800 && slot % 24 != 0) return;""" if match else ""
    capture = "qaArmy(color, owner);" if match else """if (slot == 4 || slot == 35 || slot == 165 ||
            slot == 178 || slot == 188 || slot == 206 || slot == 265) qaProfile(color, owner);"""
    sample = f"""// PRIVATE_CBA_QA
int qaClock = -1;
int qaSurvey = -1;

int qaStarter(int color = 0) {{
{lookup}
    return(-1);
}}

void qaHeader(int color = 0, int owner = 0, int kind = 0) {{
    xsWriteInt({MAGIC});
    xsWriteInt({1 if speed else 2});
    xsWriteInt(xsGetGameTime());
    xsWriteInt(color);
    xsWriteInt(xsTriggerVariable(39 + color));
    xsWriteInt(owner);
    xsWriteInt(xsGetPlayerCivilization(owner));
    xsWriteInt(kind);
}}

void qaType(int color = 0, int owner = 0, int typeId = -1) {{
    qaHeader(color, owner, typeId);
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cHitpoints));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cMovementSpeed));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cAttackReloadTime));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cAttackDelay));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cMaxRange));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cAttack, cDamageClassMelee));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cAttack, cDamageClassPierce));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cArmor, cDamageClassMelee));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cArmor, cDamageClassPierce));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cPopulation));
    xsWriteFloat(xsGetObjectAttribute(owner, typeId, cAccuracyPercent));
    xsWriteFloat(xsGetObjectCount(owner, typeId));
{techs}
}}

// Negative kinds are live units. -1 is the original leader. Other live
// records encode -2-ID and store the reference in place of tech 103.
void qaLive(int color = 0, int owner = 0, int ref = -1, int kind = -1) {{
    if (xsDoesUnitExist(ref) == false) return;
    qaHeader(color, owner, kind);
    xsWriteFloat(xsGetUnitAttribute(ref, cHitpoints));
    xsWriteFloat(xsGetUnitAttribute(ref, cMovementSpeed));
    xsWriteFloat(xsGetUnitAttribute(ref, cAttackReloadTime));
    xsWriteFloat(xsGetUnitAttribute(ref, cAttackDelay));
    xsWriteFloat(xsGetUnitAttribute(ref, cMaxRange));
    xsWriteFloat(xsGetUnitAttribute(ref, cAttack, cDamageClassMelee));
    xsWriteFloat(xsGetUnitAttribute(ref, cAttack, cDamageClassPierce));
    xsWriteFloat(xsGetUnitAttribute(ref, cArmor, cDamageClassMelee));
    xsWriteFloat(xsGetUnitAttribute(ref, cArmor, cDamageClassPierce));
    xsWriteFloat(xsGetUnitAttribute(ref, cPopulation));
    xsWriteFloat(xsGetUnitAttribute(ref, cAccuracyPercent));
    xsWriteFloat(xsGetUnitHitpoints(ref));
{techs.rsplit(chr(10), 1)[0]}
    xsWriteFloat(ref);
}}

void qaProfile(int color = 0, int owner = 0) {{
    for (index = 1; <= 62) {{
        qaType(color, owner, xsArrayGetInt(gCbaUnitByCiv, index));
    }}
{inspect}
    qaLive(color, owner, qaStarter(color), -1);
    if (color > 2) return;
    if (qaSurvey < 0) qaSurvey = xsArrayCreateInt(0, -1, "qaSurvey");
    qaSurvey = xsGetPlayerUnitIds(owner, -1, qaSurvey);
    for (cursor = 0; < xsArrayGetSize(qaSurvey)) {{
        int reference = xsArrayGetInt(qaSurvey, cursor);
        if (xsDoesUnitExist(reference) == false) continue;
        if (xsGetUnitProperty(reference, 10004, -1) != 70) continue;
        if (xsGetUnitHitpoints(reference) <= 0) continue;
        qaLive(color, owner, reference, -2 - xsGetUnitObjectId(reference));
    }}
}}

void qaStatus(int color = 0, int owner = 0) {{
    qaHeader(color, owner, 0);
    xsWriteFloat(xsPlayerAttribute(owner, cAttributeCurrentAge));
    xsWriteFloat(xsPlayerAttribute(owner, cAttributeKills));
    xsWriteFloat(xsPlayerAttribute(owner, cAttributeMilitaryPopulation));
    xsWriteFloat(xsPlayerAttribute(owner, cAttributePopulation));
    xsWriteFloat(xsPlayerAttribute(owner, cAttributePopulationCap));
    xsWriteFloat(xsPlayerAttribute(owner, cAttributeRazings));
    xsWriteFloat(xsPlayerAttribute(owner, cAttributeCivilianPopulation));
    xsWriteFloat(xsPlayerAttribute(owner, cAttributeUnitLimit));
    xsWriteFloat(xsGetObjectCount(owner, 200));
    xsWriteFloat(xsGetObjectCount(owner, 168));
    xsWriteFloat(xsGetObjectCount(owner, 424));
    xsWriteFloat(xsGetObjectCount(owner, 426));
    xsWriteFloat(xsGetObjectCount(owner, 731));
    xsWriteFloat(xsGetObjectCount(owner, 82));
    xsWriteFloat(xsTriggerVariable(31 + color));
    xsWriteFloat(xsTriggerVariable(47 + color));
    xsWriteFloat(xsArrayGetInt(gCbaNextSpawnByColor, color));
    xsWriteFloat(xsTriggerVariable(88 + color));
    xsWriteFloat(xsTriggerVariable(112 + color));
    xsWriteFloat(xsArrayGetInt(gCbaWaveHintSeen, color));
    xsWriteFloat(xsArrayGetInt(gCbaReportLastSeen, color));
    xsWriteFloat({time_left[0]});
    xsWriteFloat({time_left[1]});
    xsWriteFloat({time_left[2]});
}}

{inspection}
void qaCapture() {{
    int now = xsGetGameTime();
    if (now < 10 || now > {7200 if match else 1350}) return;
    if (xsTriggerVariable(56) != 1 || gCbaWaveHintSeen < 0) return;
    int slot = now / 5;
    if (slot <= qaClock) return;
{intervals}
    qaClock = slot;
    if (xsCreateFile(true) == false) return;
    for (color = 1; <= 8) {{
        int owner = cbaWorldPlayerForColor(color);
        if (owner <= 0 || xsGetPlayerInGame(owner) == false) continue;
        qaStatus(color, owner);
        {capture}
    }}
    xsCloseFile();
}}

rule qaObservations
    active
    minInterval 1
{{
    qaCapture();
}}
"""
    ctx.add_xs(sample, label="private scripted observations")


def build(mode, label, exercise="tiers"):
    if not re.fullmatch("[A-Za-z0-9]{1,10}", label):
        raise ValueError("Use a short unique label")
    prefix = "Speed" if mode == "ra_speed" else "RAM"
    spec = replace(registry.get(mode), filename=f"CBA QA {prefix} {label}")
    output = ROOT / "dist/private-checks"
    if (output / spec.output_name).exists():
        raise FileExistsError("Use a new QA label")
    source = builder._load_build_module(spec)

    def instrument(ctx):
        source.build(ctx)
        if mode == "ra_speed":
            # Live unit inspection uses the same engine property API as
            # the RAM hill. This is a declaration for xs-check only.
            args = ctx.xm.xs_check.additional_args
            args[args.index("--extra-prelude-path") + 1] = str(ROOT / "modes/ram/xs-check-185872.xs")
        if exercise == "tiers":
            milestones(ctx)
        elif exercise in ("defence", "courtyards"):
            seats = range(1, 9) if exercise == "courtyards" else (2, 3, 5, 6)
            for color in seats:
                reward = ctx.tm.add_trigger(f"QA builders P{color}")
                reward.new_condition.timer(timer=25)
                reward.new_effect.modify_resource(source_player=color, tribute_list=Attribute.RAZINGS,
                                                  operation=Operation.SET, quantity=4)
                if exercise == "courtyards":
                    # Exercise siege production and observe real upgrade queues.
                    reward.new_effect.modify_resource(
                        source_player=color, tribute_list=Attribute.UNITS_KILLED,
                        operation=Operation.SET, quantity=900,
                    )
        elif exercise != "match":
            raise ValueError(exercise)
        if exercise == "defence":
            refs = [u.reference_id for u in ctx.um.units[6] if u.unit_const == 82]
            assert len(refs) == 4
            for when, group in ((210, refs[1:]), (520, refs[:1])):
                remove = ctx.tm.add_trigger(f"QA last stand {when}")
                remove.new_condition.timer(timer=when)
                remove.new_effect.remove_object(source_player=6, selected_object_ids=group)
        measure(ctx, match=exercise != "tiers")

    with patch.object(builder, "_load_build_module", return_value=SimpleNamespace(build=instrument)):
        return builder.build_mode(spec, out_dir=output).output


def records(path):
    for row in RECORD.iter_unpack(path.read_bytes()):
        header = dict(zip(HEADER, row[:8], strict=True))
        if header["magic"] != MAGIC or header["mode"] not in (1, 2):
            raise ValueError("Unexpected QA record")
        keys = {0: STATUS, -100000: TACTICS, -100001: FIELD, -100002: COURT,
                -100003: QUEUE, -100004: FRONT}.get(header["type"], FIELDS)
        data = dict(zip(keys, row[8:], strict=True))
        if -100000 < header["type"] <= -2:
            data["ref"] = int(data.pop("tech103"))
        yield {**header, **data}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    create = actions.add_parser("build")
    create.add_argument("mode", choices=("ram", "ra_speed"))
    create.add_argument("label")
    create.add_argument("--exercise", choices=("match", "tiers", "defence", "courtyards"), default="tiers")
    read = actions.add_parser("read")
    read.add_argument("file", type=Path)
    read.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.action == "build":
        print(build(args.mode, args.label, args.exercise))
    else:
        with args.output.open("x", newline="", encoding="utf8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(
                [*HEADER, *STATUS, *FIELDS, *TACTICS, *FIELD, *COURT, *QUEUE, *FRONT, "ref"])))
            writer.writeheader()
            writer.writerows(records(args.file))
