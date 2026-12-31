// Aufbau vor Angriff: lange Zeitalter und ein Sieg ohne Eroberung
rules({ start: { food: 250, wood: 300, gold: 150, stone: 200 } });
each("techs", t => ({ time: Math.round((t.time || 20) * 1.6), cost: scale(t.cost, t.ageUp ? 1.35 : 1) }));
each("buildings", b => ({ hp: Math.round(b.hp * 1.4) }));
each("units", u => (u.tags || []).includes("military") && u.trainAt && !u.hero ? { cost: scale(u.cost, 1.25) } : null);
building("wonder", { name: "Weltwunder", desc: "Steht es zehn Minuten, gewinnt dein Reich. Alle anderen erfahren davon, sobald es vollendet ist.", size: [4, 4], age: 3, cost: { food: 600, wood: 800, gold: 800, stone: 600 }, time: 220, hp: 5200, armor: { melee: 3, pierce: 12 }, los: 12, wonder: 600, tags: ["building", "core"] });
