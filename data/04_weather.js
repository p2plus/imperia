// IMPERIA – Wetter. speed = Bewegung, farm = Feldertrag (Faktoren), range = Reichweite von Schützen und los = Sichtweite (in Kacheln, addiert).
// fire: false = keine Brandpfeile. wind: Stärke [von, bis] zwischen 0 und 1; ab 0.6 löschen Brandpfeile, Pfeile tragen mit dem Wind weiter und gegen ihn kürzer.
// bolts: mittlerer Abstand der Blitzeinschläge in Sekunden. Metall zieht sie an, Umstehende geraten in Panik.
// chance: Häufigkeit je Klima [gemäßigt, nordisch, südlich]. look: clear, rain, storm, fog, snow. time: Dauer in Sekunden [von, bis].
weather("clear", { name: "Klar", desc: "Brandpfeile möglich, leichter Wind.", look: "clear", wind: [0.05, 0.3], time: [80, 160], chance: [45, 40, 62] });
weather("rain", { name: "Regen", desc: "Keine Brandpfeile. Bogensehnen werden feucht: −0,5 Reichweite. Alle 6 % langsamer. Felder +15 %.", look: "rain", fire: false, wind: [0.15, 0.45], speed: 0.94, range: -0.5, farm: 1.15, los: -1, time: [45, 90], chance: [22, 5, 11] });
weather("gale", { name: "Sturmwind", desc: "Keine Brandpfeile. Pfeile tragen mit dem Wind viel weiter, gegen ihn viel kürzer. Alle 8 % langsamer.", look: "gale", fire: false, wind: [0.7, 1], speed: 0.92, time: [40, 80], chance: [10, 12, 9] });
weather("storm", { name: "Gewitter", desc: "Keine Brandpfeile. Blitze schlagen ein, am liebsten in Metall, und lösen Panik aus. Alle 10 % langsamer, Schützen −1 Reichweite, Sicht −2.", look: "storm", fire: false, wind: [0.5, 0.9], bolts: 9, speed: 0.9, range: -1, los: -2, time: [35, 65], chance: [10, 6, 9] });
weather("fog", { name: "Nebel", desc: "Sicht −3. Gute Zeit für einen Überfall. Windstill.", look: "fog", wind: [0, 0.08], los: -3, time: [40, 80], chance: [13, 12, 9] });
weather("snow", { name: "Schneefall", desc: "Keine Brandpfeile. Alle 12 % langsamer, Felder −25 %, Sicht −1.", look: "snow", fire: false, wind: [0.1, 0.5], speed: 0.88, farm: 0.75, los: -1, time: [50, 100], chance: [0, 25, 0] });
