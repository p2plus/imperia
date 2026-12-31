// IMPERIA – Jahreszeiten. Jede dauert 20 Minuten (length in Sekunden), danach folgt die nächste. Die Reihenfolge hier ist die Reihenfolge im Spiel.
// farm = Feldertrag je Klima [gemäßigt, nordisch, südlich]. chance = Wetterhäufigkeit je Klima, ersetzt für diese Zeit den Wert aus 04_weather.js.
// Was auf den Feldern wächst, steht beim Volk: crops: [Frühling, Sommer, Herbst, Winter].
season("spring", { name: "Frühling", desc: "Die Saat geht auf. Viel Regen, Felder tragen etwas weniger.", length: 1200, farm: [0.95, 0.9, 1], chance: { rain: [34, 18, 16], snow: [0, 6, 0] } });
season("summer", { name: "Sommer", desc: "Lange, klare Tage. Gewitter ziehen auf, Felder tragen normal.", length: 1200, farm: [1, 1, 1], chance: { storm: [14, 9, 13], snow: [0, 0, 0] } });
season("autumn", { name: "Herbst", desc: "Erntezeit: Felder tragen ein Fünftel mehr. Lege Vorräte an, der Winter ist lang.", length: 1200, farm: [1.2, 1.2, 1.15], chance: { fog: [24, 20, 14], gale: [15, 16, 12], snow: [0, 8, 0] } });
season("winter", { name: "Winter", desc: "Nur winterharte Früchte wachsen. Felder tragen deutlich weniger, Schnee bremst Mensch und Tier.", length: 1200, farm: [0.7, 0.6, 0.85], chance: { snow: [34, 48, 4], rain: [8, 0, 24], storm: [0, 0, 5] } });
