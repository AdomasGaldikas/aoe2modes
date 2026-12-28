// Optional offline browser checks for the generated, portable player guide.
const {chromium} = require("playwright-core");
const assert = require("node:assert/strict");
const path = require("node:path");
const {pathToFileURL} = require("node:url");
const fs = require("node:fs");

async function checkCastle(page,measured) {
  await page.locator("#castle-pressure > summary").click();
  const verified = await page.evaluate(roster => {
    const units = new Map(Object.values(roster).map(u => [u.unit_id,u]));
    const pick = tag => { el("civ").value = tag; updateArmy(); };
    const damage = unit => Math.max(1,[["26",0],["21",0],["11",8],["4",8],["3",11],["31",8]].reduce(
      (d,[key,resistance]) => d + Math.max(0,(unit.attack[key] || 0) - resistance),0));
    el("count").value = 24;
    let n = 0;
    for (const army of guide.armies) {
      pick(army.civ);
      const unit = units.get(army.id), hit = damage(unit);
      const row = Array.from(el("castle-rows").rows[0].cells,c => c.textContent);
      const expected = [unit.building_attack?.range || unit.range || "Close",hit,army.id === 1122 ? "—" : hit*24];
      if (row.slice(1).join() !== expected.join()) throw Error(army.civ + " " + row + " " + expected);
      el("castle-defender").value = army.civ;
      updateArmy();
      const reach = ["Vikings","Ethiopians","Malay"].includes(army.civ) ? 10 : 9;
      const hp = army.civ === "Byzantines" ? "5,760" : "4,800";
      if (!el("castle-reference").textContent.startsWith(army.civ + " · " + hp + " HP · " + reach + " range"))
        throw Error("Castle target for " + army.civ);
      n++;
    }
    return n;
  },measured.units);
  assert.equal(verified,62);
  const damage = () => page.locator("#castle-rows tr").first().locator("td").allTextContents();
  const tip = () => page.locator("#castle-tips").textContent();
  const allies = page.locator(".ally > label:first-child select");
  await page.selectOption("#civ","Wu");
  await page.selectOption("#castle-defender","Britons");
  await page.fill("#count","36");
  assert.deepEqual(await damage(),["11","4","144"]);
  assert.match(await tip(),/Saracens.*4 to 7.*2 tiles/);
  await page.selectOption("#castle-defender","Malay");
  assert.match(await tip(),/1 tile beyond/);
  await page.locator("#add-ally").click();
  await allies.first().selectOption("Saracens");
  assert.deepEqual(await damage(),["11","7","252"]);
  assert.match(await page.locator("#castle-gain").textContent(),/324 damage.*108 damage/);
  await page.locator("#add-ally").click();
  await allies.last().selectOption("Saracens");
  assert.deepEqual(await damage(),["11","7","252"]);
  await allies.last().selectOption("Hindustanis");
  assert.deepEqual(await page.locator("#castle-rows tr").nth(1).locator("td").allTextContents(),["3","5","120"]);
  await page.selectOption("#civ","Britons");
  assert.deepEqual(await damage(),["7","3","108"]);
  await page.fill("#count","150");
  assert.deepEqual(await damage(),["7","3","—"]);
  assert.match(await page.locator("#castle-gain").textContent(),/Available groups only/);
  await page.locator(".ally button").first().click();
  await page.selectOption("#civ","Berbers");
  await page.fill("#count","24");
  assert.deepEqual(await damage(),["5","2","48"]);
  await page.locator(".ally button").first().click();
  assert.deepEqual(await damage(),["5","1","24"]);
  console.log("Checked all 62 primary Castle hits, team bonuses, duplicates and unavailable groups.");
}

async function checkTravel(page,measured) {
  // Compare the inverse travel calculation to an independent, forward-only trip.
  const checked = await page.evaluate(rows => {
    const byId = new Map(rows.map(u => [u.unit_id,u]));
    const arrive = (start,g,rush) => {
      const boost = Math.min(Math.max(0,rush-start),g.tiles/(2*g.speed));
      return start + boost + Math.max(0,g.tiles - boost*2*g.speed) / g.speed;
    };
    let n = 0;
    for (const a of guide.armies) {
      const speed = guide.matchups[a.id].pace;
      if (Math.abs(speed-byId.get(a.id).speed) > 0.000001) throw Error(a.civ);
      for (const b of guide.armies) {
        const groups = [{tiles:54,speed,ready:6*a.speed[1]},
                        {tiles:b.id%105,speed:guide.matchups[b.id].pace,ready:10*b.speed[1]}];
        for (const rush of [0,1,55,80,120,300]) {
          const {meet, leave, spread} = planMarch(groups,rush);
          const same = Math.max(...groups.map(g => g.ready));
          const times = groups.map(g => arrive(same,g,rush));
          if (Math.abs(spread-Math.abs(times[0]-times[1])) > 1e-6) throw Error("Timing gap");
          const earliest = Math.max(...groups.map(g => arrive(g.ready,g,rush)));
          if (meet !== Math.ceil(earliest-1e-7)) throw Error("Meeting " + a.civ + b.civ + rush);
          for (const [i,g] of groups.entries()) {
            if (leave[i] < g.ready || arrive(leave[i],g,rush) > meet + 1e-6 ||
                arrive(leave[i]+1,g,rush) <= meet - 1e-6) throw Error("Missed meeting " + JSON.stringify(g));
          }
          n++;
        }
      }
    }
    return n;
  },Object.values(measured.units));
  assert.equal(checked,23064);
  await page.reload();
  await page.locator('[aria-controls="armies"]').click();
  await page.locator("#team > summary").click();
  await page.locator("#matchup > summary").click();
  await checkCastle(page,measured);
  await page.selectOption("#civ","Goths");
  await page.fill("#count","24");
  for(const mode of ["ram","speed"]) {
    await page.selectOption("#mode",mode);
    for(const [i,expected] of ["1:00","1:06","1:18","1:36"].entries()) {
      if (i) {
        await page.locator("#add-ally").click();
        await page.locator(".ally > label:first-child select").last().selectOption("Goths");
        const outputs = await page.locator(".ally output").allTextContents();
        assert.deepEqual(outputs,Array(i).fill(expected));
        assert.match(await page.textContent("#team-picks"),new RegExp("Goths × "+(i+1)));
      }
      assert.equal(await page.textContent("#waves"),expected + " · 6 waves");
    }
    const picks = page.locator(".ally > label:first-child select");
    await picks.first().selectOption("Spanish");
    await picks.nth(1).selectOption("Spanish");
    assert.equal(await page.textContent("#waves"),"1:06 · 6 waves");
    assert.deepEqual(await page.locator(".ally output").allTextContents(),["1:12","1:12","1:06"]);
    for(let i=0;i<3;i++) await page.locator(".ally button").last().click();
    assert.equal(await page.textContent("#waves"),"1:00 · 6 waves");
  }
  await page.selectOption("#civ","Britons");
  const text = id => page.locator("#" + id).textContent();
  const lane = () => page.locator("#lane-rows tr").first().locator("td").allTextContents();
  const routes = page.locator("#routes input"), friends = page.locator(".ally > label:first-child select");
  await page.selectOption("#enemy","554");
  assert.deepEqual(await lane(),["4","11"]);
  await page.selectOption("#lane-rush","1");
  assert.deepEqual(await lane(),["7","20"]);
  await page.selectOption("#civ","Teutons");
  assert.equal(await page.locator("#approach").isVisible(),false);
  await page.selectOption("#enemy","530");
  assert.deepEqual(await lane(),["2","3"]);
  await page.selectOption("#lane-rush","3");
  assert.deepEqual(await lane(),["4","8–9"]);
  await page.locator("#add-ally").click();
  await friends.first().selectOption("Malay");
  assert.equal(await page.locator("#lane-rows tr").count(),2);
  await page.locator("#sync-arrival").check();
  assert.equal(await routes.count(),2);
  assert.equal(await text("rally-call"),"Meet in 2:02. Leave Teutons +1:00, Malay +1:17. 48 soldiers.");
  assert.match(await text("arrival-gap"),/16 seconds/);
  await page.fill("#match-clock","15:00");
  assert.equal(await text("rally-call"),"Meet at 17:02. Leave Teutons 16:00, Malay 16:17. 48 soldiers.");
  await page.fill("#rush-left","300");
  assert.equal(await text("rally-call"),"Meet at 16:31. Leave Teutons 16:00, Malay 16:08. 48 soldiers.");
  assert.match(await text("march-note"),/lasts through/);
  assert.match(await text("arrival-gap"),/8 seconds/);
  await page.fill("#match-clock","18:50");
  await page.fill("#rush-left","70");
  assert.match(await text("march-note"),/on the way/);
  assert.equal(await text("rally-call"),"Meet at 20:42. Leave Teutons 19:50, Malay 19:58. 48 soldiers.");
  await page.fill("#rush-left","20");
  assert.match(await text("march-note"),/before travel/);
  await page.fill("#match-clock","14:59");
  assert.match(await text("rally-call"),/only start from 15:00/);
  await page.fill("#match-clock","59:59");
  await page.fill("#rush-left","301");
  assert.equal(await page.getAttribute("#rush-left","aria-invalid"),"true");
  assert.doesNotMatch(await text("rally-call"),/Meet/);
  await page.selectOption("#mode","ram");
  assert.deepEqual(await lane(),["4","11"]);
  assert.equal(await page.locator("#lane-controls").isVisible(),false);
  assert.equal(await page.locator("#rush-field").isVisible(),false);
  assert.match(await text("rally-call"),/Meet at 62:01/);
  await routes.first().fill("0");
  assert.match(await text("rally-call"),/Meet at 61:20.*Teutons 61:20/);
  for (const bad of ["-1","3.5","501",""]) {
    await routes.first().fill(bad);
    assert.match(await text("rally-call"),/whole number/);
    assert.equal(await text("march-note"),"");
    assert.equal(await text("arrival-gap"),"");
    assert.doesNotMatch(await text("routes"),/Leave/);
  }
  await routes.first().fill("54");
  await routes.last().fill("99");
  await page.fill("#match-clock","2:60");
  assert.equal(await page.locator("#rally-travel").isVisible(),false);
  await page.fill("#match-clock","35:50");
  await page.selectOption("#mode","speed");
  await page.fill("#rush-left","100");
  await friends.first().selectOption("Teutons");
  assert.match(await text("rally-call"),/Teutons #1.+Teutons #2/);
  for (let i=0;i<2;i++) await page.locator("#add-ally").click();
  assert.equal(await routes.count(),4);
  assert.match(await text("march-note"),/full team/);
  assert.equal(await page.locator("#rush-field").isVisible(),false);
  await routes.last().fill("27");
  await page.locator(".ally button").nth(1).click();
  assert.deepEqual(await routes.evaluateAll(rows => rows.map(r => r.value)),["54","99","27"]);
  await page.fill("#count","190");
  assert.equal(await text("rally-call"),"");
  await page.fill("#count","24");
  assert.match(await text("rally-call"),/Meet/);
  assert.equal(await routes.last().inputValue(),"27");
  await page.locator("#sync-arrival").uncheck();
  assert.match(await text("rally-call"),/Leave together/);
  assert.equal(await friends.count(),2);
  for (let i=0;i<2;i++) await page.locator(".ally button").first().click();
  assert.equal(await text("rally-call"),"");
  await page.locator("#add-ally").click();
  await page.locator("#sync-arrival").check();
  assert.equal(await routes.last().inputValue(),"54");
  console.log("Verified",checked,"team travel plans, lane directions, expiring Rush and corrected targets.");
}

async function check(page) {
  const errors = [], requests = [];
  page.on("pageerror", err => errors.push(err.message));
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  page.on("request", request => { if (!request.url().startsWith("file:")) requests.push(request.url()); });
  const root = path.resolve(__dirname,"../..");
  await page.goto(pathToFileURL(process.argv[2] || path.join(root,"dist","CBA-Player-Guide.html")).href);
  if (process.argv[3]) {
    const cases = JSON.parse(fs.readFileSync(process.argv[3],"utf8"));
    const checked = await page.evaluate(cases => {
      const armies = new Map(guide.armies.map(a => [a.id,a]));
      const tiers = new Map(guide.tiers.map(t => [t.kills,t.seconds]));
      for (const row of cases) {
        const [mode,unit,castles,target,gathered,other,free,kills,first,weighted,time,count] = row;
        const force = {gathered,other,free,seconds:tiers.get(kills)};
        const actual = simulate(armies.get(unit),mode,castles,target,force,first,weighted);
        if (actual.time !== time || actual.gathered !== count) {
          throw Error("Unexpected group " + JSON.stringify({row,actual}));
        }
      }
      return cases.length;
    },cases);
    assert.equal(checked,12096);
    console.log("Matched",checked,"spawn simulations from the written scenario pair.");
  }
  const tab = name => page.locator('[aria-controls="' + name + '"]').click();
  const text = id => page.locator("#" + id).textContent();
  const breaks = [0,200,400,600,800,1000,1500,2000,2501,3001,3500,5000];
  const names = ["Starting commander","Robin Hood","Theodoric the Goth","Charles Martel","Harald Hardrada",
    "Genghis Khan","Genghis Khan","Super Khan","Veteran Khan","Elite Khan","Elite Khan","Dual Elite Khans"];
  const rows = page.locator("#tier-rows tr");
  assert.equal(await rows.count(),12);
  const hp = [300,110,450,180,150,300,300,480,510,550,550,550];
  const attacks = [25,11,10,13,13,25,25,40,50,75,75,75];
  const range = [5,5,0,6,5,5,5,5,5,8,8,8];
  for (const [i,kills] of breaks.entries()) {
    assert.equal(await rows.nth(i).locator("td").last().textContent(), hp[i] + " HP · " + attacks[i] +
       (i >= 2 && i <= 4 ? " melee" : " pierce") + " · " + (range[i] ? range[i] + " range" : "close combat"));
    await page.fill("#kills",String(kills));
    assert.equal(await text("hero"),names[i]);
    assert.equal(await rows.nth(i).getAttribute("aria-current"),"true");
    if (i > 0) {
      await page.fill("#kills",(kills-1).toLocaleString("en-US"));
      assert.equal(await text("hero"),names[i-1]);
      assert.equal(await text("left"),"1 kill left");
    }
    await rows.nth(i).getByRole("button").click();
    assert.equal(await page.inputValue("#kills"),String(kills));
  }
  assert.match(await text("perks"),/4s.*6s.*250 HP.*50 pierce.*8 range/);
  await page.fill("#kills","2,500");
  assert.match(await text("perks"),/5s.*180 HP.*15 pierce/);
  assert.match(await text("perks"),/12 per game minute/);
  assert.match(await text("hero-total"),/480 HP.*40 pierce/);
  assert.match(await text("next"),/2,501.*Veteran Khan/);
  assert.match(await text("next-total"),/510 HP.*50 pierce/);
  await page.fill("#kills","2,501");
  assert.match(await text("perks"),/4s.*210 HP.*25 pierce/);
  await page.fill("#kills","23500");
  assert.match(await text("next"),/25 Elite Khans/);
  for (const bad of ["", "-1","3.5","1,00","abc"]) {
    await page.fill("#kills",bad);
    assert.equal(await page.getAttribute("#kills","aria-invalid"),"true");
    assert.equal(await page.locator("#tier-rows [aria-current=true]").count(),0);
  }
  await page.fill("#kills","2000");
  await page.locator("#hero-comparison summary").click();
  const group = i => rows.nth(i).locator(".hero-group").textContent();
  await page.locator(".hero-group").nth(1).waitFor({state:"visible"});
  assert.equal(await group(0),"");
  assert.equal(await group(6),"20 new × 23 damage = 460");
  assert.equal(await group(7),"12 new × 38 damage = 456");
  assert.equal(await group(11),"25 new × 73 damage = 1,825");
  await page.fill("#hero-slots","19");
  assert.equal(await group(6),"19 new × 23 damage = 437");
  assert.equal(await group(7),"12 new × 38 damage = 456");
  await page.fill("#hero-slots","1.5");
  assert.equal(await group(7),"");
  assert.equal(await page.getAttribute("#hero-slots","aria-invalid"),"true");
  await page.fill("#hero-slots","0");
  assert.equal(await group(11),"0 new × 73 damage = 0");
  await page.fill("#hero-slots","");
  await page.selectOption("#hero-target","761");
  assert.equal(await group(6),"20 new × 16 damage = 320");
  assert.equal(await group(7),"12 new × 31 damage = 372");
  const heroRows = await page.evaluate(() => {
    let count = 0;
    for (const choice of el("hero-target").options) {
      el("hero-target").value = choice.value;
      el("hero-target").dispatchEvent(new Event("input"));
      for (const [i,tier] of guide.tiers.entries()) {
        if (!i) continue;
        const hit = guide.matchups[choice.value].heroes[tier.kills];
        const n = [0,12,12,12,12,12,20,12,15,15,20,25][i];
        if (el("tier-rows").rows[i].querySelector(".hero-group").textContent !==
            n + " new × " + num(hit) + " damage = " + num(n * hit)) throw Error(choice.text + tier.name);
        count++;
      }
    }
    return count;
  });
  assert.equal(heroRows,682);
  await tab("armies");
  assert.equal(await text("waves"),"0:54 · 6 waves");
  const raw = fs.readFileSync(path.join(root,"docs/cba-armies.md"),"utf8");
  const lines = [...raw.matchAll(/^\| ([^|]+) \| ([^|]+?) \((\d+)\) \| ([^|]+) \| ([^|]+) \|/gm)];
  assert.equal(lines.length,62);
  const checks = await page.evaluate(lines => {
    const get = id => document.getElementById(id);
    function set(id,value) {
      get(id).value = value;
      get(id).dispatchEvent(new Event("input"));
    }
    let checked = 0;
    for(const [,name,unit,uid,ram,speed] of lines) {
      set("civ",name === "Maya" ? "Mayans" : name === "Inca" ? "Incas" : name);
      if(get("army-unit").textContent !== unit || get("tactic").textContent.length < 25) throw Error(name);
      for(const mode of ["ram","speed"]) {
        set("mode",mode);
        const [cap,interval] = (mode === "ram" ? ram : speed).split("/").map(Number);
        for (let castles = 1; castles <= 4; castles++) {
          set("castles",castles);
          const target = Math.min(23,cap);
          set("count",target);
          const waves = Math.ceil(target/castles), seconds = waves*interval;
          const result = Math.floor(seconds/60)+":"+String(seconds%60).padStart(2,"0")+" · "+waves+" waves";
          if (get("waves").textContent !== result) throw Error(name+" "+mode+" "+result);
          checked++;
        }
        set("count",cap+1);
        if (!get("waves").textContent.includes("limit")) throw Error(name);
      }
    }
    return checked;
  }, lines.map(line => Array.from(line)));
  assert.equal(checks,496);
  const counters = await page.evaluate(() => {
    const enemy = document.getElementById("enemy");
    const initial = enemy.value;
    const choices = new Set(Array.from(document.getElementById("civ").options,o=>o.value));
    let seen = 0;
    for(const opt of enemy.options) {
      enemy.value = opt.value;
      enemy.dispatchEvent(new Event("input"));
      const picks = document.getElementById("counter-team").textContent.split(" · ");
      if (picks.length !== 4 || new Set(picks).size !== 4 || picks.some(s=>!choices.has(s)))
        throw Error("Counter example for " + opt.value);
      if (opt.value === "761" && picks.join("/") !== "Teutons/Slavs/Malians/Gurjaras") throw Error("Goths");
      if (opt.value === "239" && picks.join("/") !== "Teutons/Italians/Saracens/Varangians") throw Error("Persians");
      seen++;
    }
    enemy.value = initial;
    enemy.dispatchEvent(new Event("input"));
    return seen;
  });
  assert.equal(counters,62);
  await page.locator("#matchup summary").click();
  const measured = JSON.parse(fs.readFileSync(path.join(root,"modes/ram/assets/balance/screen-inputs.json"),"utf8"));
  // The frozen combat snapshot precedes the per-player melee grant in both scenarios.
  measured.units["29"].armour["4"] += 1;
  const progression = fs.readFileSync(path.join(root,"modes/cba-progression.toml"),"utf8");
  const ages = [...progression.split("[blacksmith]")[0].matchAll(/^(\d+) = \[(\d+), (\d+)\]/gm)];
  assert.equal(ages.length,62);
  const ageRows = ages.map(([,id,castle,imperial]) => [measured.units[id].unit_id,castle,imperial]);
  const verifiedAges = await page.evaluate(rows => {
    for (const [unit,castle,imperial] of rows) {
      el("civ").value = guide.armies.find(a => a.id === unit).civ;
      updateArmy();
      if (!el("builders").textContent.endsWith("Castle Age at " + castle + " kills · Imperial at " + imperial))
        throw Error("Age mismatch for " + unit);
    }
    return rows.length;
  },ageRows);
  assert.equal(verifiedAges,62);
  assert.match(await text("computer-players"),/HELP P1.*ATTACK P5.*REGROUP P2/);
  const compared = await page.evaluate(roster => {
    const byId = new Map(Object.values(roster).map(u => [String(u.unit_id),u]));
    const landed = (profile,defender) => {
      let amount = 0;
      for (const [k,attack] of Object.entries(profile.attack)) {
        if (!(k in defender.armour)) continue;
        const ordinary = k === "3" || k === "4";
        const protectedTarget = [1001,1122,1706].includes(defender.unit_id);
        const armour = ordinary && profile.ignore_armour && !protectedTarget ? 0 : defender.armour[k];
        amount += Math.max(0,attack-armour)*(ordinary ? 1 : 1-defender.bonus_damage_resistance);
      }
      return Math.max(1,Math.round(amount*1e6)/1e6);
    };
    el("count").value = 12;
    let n = 0;
    for (const a of guide.armies) {
      el("civ").value = a.civ;
      const u = byId.get(String(a.id));
      for (const opt of el("enemy").options) {
        el("enemy").value = opt.value;
        updateArmy();
        const target = byId.get(opt.value);
        const attack = {...u.attack};
        for (const effect of u.team_attacks) {
          if (effect.unit_ids.includes(a.id)) attack[effect.attack_class] += effect.amount;
        }
        const hit = landed({...u,attack},target);
        const full = hit + Math.max(0,u.projectiles-1)*landed(u.secondary_profile || u,target);
        const cells = Array.from(el("matchup-rows").rows[0].cells,c => c.textContent);
        const approx = a.id === 1970 ? "≈" : "";
        const expected = [num(hit),approx + num(full),approx + num(12*full)];
        if (cells.slice(1).join() !== expected.join()) throw Error(a.civ + " vs " + opt.text + " " + cells);
        n++;
      }
    }
    return n;
  },measured.units);
  assert.equal(compared,3844);
  await page.selectOption("#civ","Teutons");
  await page.selectOption("#enemy","1125");
  assert.match(await text("matchup-stat"),/48 HP.*4 melee armour.*3 pierce armour/);
  assert.equal(await page.locator("#matchup-rows td").first().textContent(),"14");
  await page.selectOption("#enemy","554");
  assert.match(await text("matchup-stat"),/114 HP/);
  await page.selectOption("#civ","Armenians");
  await page.selectOption("#enemy","1706");
  assert.equal(await page.locator("#matchup-rows td").first().textContent(),"1");
  await page.selectOption("#civ","Lithuanians");
  assert.equal(await page.locator("#matchup-rows td").first().textContent(),"16");
  await page.selectOption("#civ","Portuguese");
  await page.selectOption("#enemy","1659");
  assert.match(await text("matchup-stat"),/40% less bonus damage/);
  const damage = () => page.locator("#matchup-rows tr").first().locator("td").allTextContents();
  assert.deepEqual(await damage(),["3.2","16","192"]);
  await page.selectOption("#civ","Wu");
  await page.selectOption("#enemy","554");
  assert.deepEqual(await damage(),["4","≈6","≈72"]);
  assert.match(await text("matchup-note"),/three arrows.*estimated at 3 pierce.*eleven tiles/);
  await page.selectOption("#civ","Portuguese");
  await page.selectOption("#enemy","1659");
  await page.fill("#count","150");
  assert.deepEqual(await damage(),["3.2","16","—"]);
  await page.selectOption("#civ","Gurjaras");
  assert.match(await text("matchup-note"),/behind the first/);
  const own = page.locator("#your-force");
  await own.locator("summary").click();
  const other = own.locator(".other"), free = own.locator(".free"), gathered = own.locator(".gathered");
  const production = own.locator(".production");
  assert.equal(await other.inputValue(), "1");
  assert.equal(await production.locator("option").count(),12);
  await page.selectOption("#civ","Spanish");
  await other.fill("32");
  await production.selectOption("5000");
  await page.fill("#count","60");
  assert.equal(await text("waves"),"2:45 · 15 waves");
  assert.equal(await text("army-limit-title"),"Conquistador limit");
  await page.fill("#count","61");
  assert.equal(await text("waves"),"Above the limit");
  assert.match(await text("calculation"),/60 regular and Elite/);
  await page.fill("#count","60");
  await free.fill("59");
  assert.equal(await text("waves"),"Need more space");
  await free.fill("");
  await production.selectOption("0");
  await other.fill("1");
  await page.selectOption("#civ","Persians");
  await page.fill("#count","24");
  assert.equal(await text("waves"),"1:36 · 6 waves");
  await production.selectOption("2000");
  assert.match(await text("calculation"),/16 of 24.*Pause heroes.*1:36/);
  await production.selectOption("1500");
  assert.match(await text("calculation"),/12 of 24/);
  await production.selectOption("5000");
  assert.match(await text("calculation"),/Pause heroes/);
  await production.selectOption("0");
  await gathered.fill("11");
  assert.equal(await text("waves"),"1:04 · 4 waves");
  await free.fill("12.5");
  assert.equal(await text("waves"),"Need more space");
  assert.match(await text("calculation"),/23 of 24/);
  await free.fill("13");
  assert.equal(await text("waves"),"1:04 · 4 waves");
  await gathered.fill("24");
  assert.equal(await text("waves"),"Ready now");
  await free.fill("0");
  assert.equal(await text("waves"),"Ready now");
  for(const [input,value] of [[gathered,""],[gathered,"-1"],[other,"0.5"],[free,"501"],[free,"2.3"]]) {
    const old = await input.inputValue();
    await input.fill(value);
    assert.equal(await text("waves"),"Check army settings");
    assert.equal(await input.getAttribute("aria-invalid"),"true");
    await input.fill(old);
  }
  await free.fill("");
  await gathered.fill("0");
  await page.selectOption("#civ","Khmer");
  await production.selectOption("3500");
  await page.fill("#count","9");
  assert.equal(await text("waves"),"Timing dependent");
  assert.match(await text("calculation"),/Aim for 8/);
  await production.selectOption("0");
  await page.selectOption("#civ","Malay");
  await free.fill("4.5");
  assert.equal(await text("waves"),"0:18 · 3 waves");
  await free.fill("4");
  assert.match(await text("calculation"),/8 of 9/);
  await free.fill("");
  await page.fill("#count","75");
  assert.equal(await text("waves"),"1:54 · 19 waves");
  await page.fill("#count","76");
  assert.equal(await text("waves"),"Above the limit");
  assert.match(await text("calculation"),/75 of 76/);
  await page.selectOption("#civ","Britons");
  await page.fill("#count","24");
  await page.locator("#team > summary").click();
  await page.locator("#add-ally").click();
  await page.locator(".ally select").first().selectOption("Khmer");
  assert.match(await text("team-result"),/Ally 1.*Khmer.*23 of 24/);
  assert.match(await text("use-groups"),/47 soldiers by 1:30/);
  await page.locator("#use-groups").click();
  assert.equal(await page.locator(".ally > label > input").inputValue(),"23");
  assert.equal(await page.locator("#use-groups").isVisible(),false);
  assert.match(await text("team-result"),/1:30.*47 soldiers/);
  await page.locator(".ally > label > input").fill("24");
  await page.locator(".ally summary").click();
  await page.locator(".ally .free").fill("0");
  assert.equal(await page.locator("#use-groups").isVisible(),false);
  await page.locator(".ally .free").fill("");
  await page.locator(".ally .other").fill("0");
  assert.match(await text("team-result"),/1:30.*48 soldiers.*36 seconds/);
  assert.match(await text("rally-call"),/in 1:30 with 48 soldiers/);
  await page.fill("#match-clock","59:59");
  assert.match(await text("rally-call"),/at 61:29 with 48 soldiers/);
  await page.fill("#match-clock","10:60");
  assert.equal(await page.getAttribute("#match-clock","aria-invalid"),"true");
  assert.doesNotMatch(await text("rally-call"),/Leave/);
  await page.fill("#match-clock","15:00");
  await page.locator(".ally > label > select").last().selectOption("2");
  assert.match(await text("team-result"),/3:00.*48 soldiers/);
  assert.match(await text("rally-call"),/at 18:00 with 48 soldiers/);
  await page.locator(".ally > label > input").fill("25");
  assert.match(await text("team-result"),/limit/);
  assert.equal(await page.locator("#rally-timing").isVisible(),false);
  assert.equal(await text("rally-call"),"");
  await page.selectOption("#mode","ram");
  assert.match(await text("team-result"),/3:15.*49 soldiers/);
  await page.locator(".ally .production").selectOption("5000");
  assert.match(await text("team-result"),/Ally 1.*Pause heroes/);
  await page.locator(".ally .gathered").fill("25");
  assert.match(await text("team-result"),/Ready together/);
  for (let i=0;i<2;i++) await page.locator("#add-ally").click();
  assert.equal(await page.locator(".ally").count(),3);
  assert.equal(await page.locator("#add-ally").isVisible(),false);
  await page.locator(".ally button").last().click();
  assert.equal(await page.locator("#add-ally").isVisible(),true);
  await page.selectOption("#civ","Teutons");
  await page.selectOption("#enemy","530");
  const baseline = Number((await damage())[0]);
  const friends = page.locator(".ally > label:first-child select");
  await friends.first().selectOption("Khitans");
  assert.equal(Number((await damage())[0]),baseline+2);
  await friends.last().selectOption("Khitans");
  assert.equal(Number((await damage())[0]),baseline+2);
  assert.match(await text("matchup-rows"),/\+2 from Khitans/);
  assert.match(await text("matchup-note"),/Khitans add \d+ damage/);
  await page.selectOption("#civ","Persians");
  await page.selectOption("#enemy","1001");
  const cavalry = Number((await damage())[0]);
  await friends.last().selectOption("Wei");
  assert.equal(Number((await damage())[0]),cavalry+2);
  await page.locator(".ally button").last().click();
  assert.equal(Number((await damage())[0]),cavalry);
  await page.selectOption("#enemy","2389");
  await page.selectOption("#civ","Puru");
  await tab("support");
  assert.equal(await page.locator("#target option").count(),63);
  assert.equal(await page.locator("#support-rows tr").count(),97);
  assert.doesNotMatch(await text("support-rows"),/\.\d{5,}/);
  const cells = await page.evaluate(() => {
    const target = document.getElementById("target");
    let count = 0;
    for(const option of target.options) {
      target.value = option.value;
      target.dispatchEvent(new Event("input"));
      let last = Infinity;
      for(const row of document.getElementById("support-rows").rows) {
        const n = Number(row.cells[row.cells.length - 1].textContent);
        if(!Number.isFinite(n) || n < 1 || n > last) throw Error(option.text);
        last = n;
        count++;
      }
    }
    return count;
  });
  assert.equal(cells,6111);
  await page.selectOption("#target","239");
  await page.fill("#search","halberdier");
  assert.equal(await page.locator("#support-rows tr").count(),1);
  assert.equal(await page.locator("#support-rows td").last().textContent(),"64");
  await page.selectOption("#target","554");
  assert.equal(await page.locator("#support-rows td").last().textContent(),"1");
  await page.fill("#search","1258");
  await page.selectOption("#target","82");
  assert.equal(await page.locator("#support-rows td").last().textContent(),"142");
  await page.fill("#search","2466");
  assert.equal(await page.locator("#support-rows tr").count(),1);
  assert.equal(await page.locator("#support-rows td").last().textContent(),"3");
  await page.fill("#search","unknown");
  assert.match(await text("support-note"),/No matching/);
  await page.fill("#search","");
  await page.selectOption("#producer","Macedonian Command Post");
  assert.equal(await page.locator("#support-rows tr").count(),17);
  await page.selectOption("#producer","");
  await page.selectOption("#target","2389");
  await checkTravel(page,measured);
  await page.locator("#hero-comparison").evaluate(box => {box.open = true;});
  await page.locator("#add-ally").click();
  await page.locator("#add-ally").click();
  for (const width of [320,360,365,390,480,680,700,768,1024,1440]) {
    await page.setViewportSize({width,height:800});
    for (const id of ["heroes","armies","support"]) {
      await tab(id);
      const overflow = await page.evaluate(() =>
        document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.ok(overflow <= 0,id+" overflow at "+width+"px by "+overflow+"px");
    }
  }
  assert.deepEqual(requests,[]);
  assert.deepEqual(errors,[]);
  console.log("Verified 12 tiers, 682 hero matchups, 3,844 Castle matchups, 496 wave plans, team bonuses, 6,111 support hits and 30 layouts offline.");
}

(async () => {
  const browser = await chromium.launch({
    headless:true, args:["--disable-gpu"], executablePath:process.env.CBA_CHROME,
  });
  try {
    const page = await browser.newPage({offline:true});
    page.setDefaultTimeout(5000);
    await check(page);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode=1; });
