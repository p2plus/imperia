// Beispiel-Mod: ein schneller Kurier ab dem ersten Zeitalter und billigere Häuser.
// Einschalten im Hauptmenü unter Mods. Als Vorlage kopieren: „Mod-Ordner öffnen“, Datei hineinlegen, „Neu einlesen“.
unit("kurier", {
  name: "Kurier", desc: "Schneller Reiter für die Aufklärung. Kaum Kampfkraft.",
  model: "cavalry",                      // vorhandenes Modell wiederverwenden
  trainAt: "towncenter", age: 1, cost: { food: 80 }, time: 16, hp: 45, attack: 3, type: "melee", reload: 1.8,
  speed: 2.2, los: 11, radius: 0.36, tags: ["cavalry", "military"],
});
patch("house", { cost: { wood: 40 } });  // bestehende Werte ändern
