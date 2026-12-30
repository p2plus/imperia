// IMPERIA – Wetter. speed = Bewegung, farm = Feldertrag (Faktoren), range = Reichweite von Schützen und los = Sichtweite (in Kacheln, addiert).
// chance: Häufigkeit je Klima [gemäßigt, nordisch, südlich]. look: clear, rain, storm, fog, snow. time: Dauer in Sekunden [von, bis].
weather("clear", { name: "Klar", desc: "Keine Wirkung.", look: "clear", time: [80, 160], chance: [50, 45, 70] });
weather("rain", { name: "Regen", desc: "Bogensehnen werden feucht: −0,5 Reichweite. Felder +15 %.", look: "rain", range: -0.5, farm: 1.15, los: -1, time: [45, 90], chance: [25, 5, 12] });
weather("storm", { name: "Gewitter", desc: "Alle 8 % langsamer, Schützen −1 Reichweite, Sicht −2.", look: "storm", speed: 0.92, range: -1, los: -2, time: [30, 60], chance: [10, 5, 8] });
weather("fog", { name: "Nebel", desc: "Sicht −3. Gute Zeit für einen Überfall.", look: "fog", los: -3, time: [40, 80], chance: [15, 15, 10] });
weather("snow", { name: "Schneefall", desc: "Alle 10 % langsamer, Felder −25 %, Sicht −1.", look: "snow", speed: 0.9, farm: 0.75, los: -1, time: [50, 100], chance: [0, 30, 0] });
