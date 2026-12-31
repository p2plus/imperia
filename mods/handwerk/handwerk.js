// Werkstätten als Rückgrat der Wirtschaft
rules({ villagers: 7, start: { food: 300, wood: 400, gold: 100, stone: 200 } });
each("buildings", b => { const o = {}; if (b.craft) { o.age = 1; if (b.craft.amount) o.craft = { amount: b.craft.amount * 2 }; } if ((b.tags || []).includes("eco") || b.craft) o.cost = scale(b.cost, 0.6); return o; });
each("units", u => (u.tags || []).includes("military") && u.trainAt && !u.hero ? { cost: scale(u.cost, 1.4), hp: Math.round(u.hp * 1.15) } : null);
