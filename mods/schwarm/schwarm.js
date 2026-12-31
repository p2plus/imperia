// Tempo und Masse statt Einzelkämpfer
rules({ villagers: 9, start: { food: 400, wood: 350, gold: 200, stone: 100 } });
each("units", u => {
  if (u.hero || !u.trainAt) return null;
  if (u.id === "villager") return { time: 9 };
  return { hp: Math.max(15, Math.round(u.hp * 0.72)), cost: scale(u.cost, 0.6), time: Math.max(5, Math.round(u.time * 0.5)), speed: u.speed * 1.15 };
});
patch("house", { pop: 15, time: 11, desc: "Erhöht die Bevölkerungsgrenze um 15." });
each("techs", t => ({ time: Math.max(8, Math.round((t.time || 20) * 0.65)) }));
