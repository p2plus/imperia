// Wenige, starke Krieger unter mächtigen Helden
rules({ heroes: 3, start: { food: 300, wood: 300, gold: 250, stone: 100 } });
each("units", u => {
  if (u.hero) return { age: 1, hp: Math.round(u.hp * 1.5), attack: Math.round(u.attack * 1.25), cost: scale(u.cost, 0.8), time: 30, hero: { cooldown: Math.round((u.hero.cooldown || 60) * 0.5), respawn: 90 } };
  if ((u.tags || []).includes("military") && u.trainAt && !u.tags.includes("siege")) return { hp: Math.round(u.hp * 1.7), attack: Math.round(u.attack * 1.25), cost: scale(u.cost, 1.5), time: Math.round(u.time * 1.35), pop: (u.pop || 1) + 1 };
});
