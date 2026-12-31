faction("mongol", { order: 3, name: "Mongolen", adjective: "Khanat", motto: "Nie da, wo man sie sucht",
  desc: "Ein Volk im Sattel. Seine Reiter schießen, während sie reiten, und leben von Beute. Mauern kennt es keine: Wer sich stellt, hat schon verloren.",
  strong: ["Reiterschützen treffen in voller Bewegung", "Keshig: gepanzerte Leibgarde zu Pferd", "Beute: Gold für jeden Sieg", "Örtöö: frische Pferde für lange Wege", "Späte, aber verheerende Katapulte", "Das ganze Lager zieht auf Wagen um"],
  weak: ["Keine Steinmauern, schwache Gebäude", "Kaum Fußvolk, keine Schützen zu Fuß", "Speere und dichter Wald bremsen das Heer"],
  unique: "keshig", uniqueTech: "hornbow", music: 4,
  leaders: ["Erdene Khan", "Solongo Bayar", "Ganzorig Temür"],
  lacks: ["swordsman", "swordsman2", "archer", "archer2", "wall", "gate", "fortification", "masonry", "arrows1", "arrows2", "leather1", "ballistics", "ram2"],
  crops: ["Hirsesaat", "Hirse", "Buchweizen", "Winterroggen"],   // Frühling, Sommer, Herbst, Winter
  costs: { cavalry: 1.05, siege: 1.3, building: 0.9, tower: 1.2 }, loot: 4,
  wagon: "campwagon",   // Lager lassen sich abbauen und anderswo wieder aufschlagen
  thicket: 25,          // Reiter sind zwischen Bäumen um so viel Prozent langsamer
  effects: [
    { stat: "gather.hunt", sel: "villager", mul: 1.35 }, { stat: "gather.farm", sel: "villager", mul: 0.95 },
    { stat: "trainTime", sel: "stable", mul: 0.85 }, { stat: "trainTime", sel: "archery", mul: 0.9 },
    { stat: "hp", sel: "cavalry", mul: 1.05 }, { stat: "hp", sel: "infantry", mul: 0.92 },
    { stat: "hp", sel: "building", mul: 0.8 }, { stat: "attack", sel: "tower", add: -2 },
    { stat: "speed", sel: "catapult", mul: 1.15 },
  ] });
