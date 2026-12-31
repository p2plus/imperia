// Schneller Basisbau, Goldwirtschaft, frühes schweres Gerät
rules({ start: { food: 300, wood: 400, gold: 600, stone: 200 }, villagers: 6 });
each("buildings", b => ({ time: Math.max(4, Math.round((b.time || 10) * 0.5)) }));
each("units", u => (u.tags || []).includes("siege") && u.trainAt ? { age: 2, speed: u.speed * 1.45, hp: Math.round(u.hp * 1.3), time: Math.round(u.time * 0.7), cost: scale(u.cost, 0.85) } : null);
patch("villager", v => ({ gather: { gold: v.gather.gold * 2 } }));
patch("smelter", { craft: { amount: 12 } });
patch("tower", t => ({ cost: scale(t.cost, 0.8), attack: t.attack * 1.3 }));
