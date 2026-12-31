#!/usr/bin/env python3
"""Nimmt alle Bilder für README und docs neu auf: python3 tools/bilder/aufnehmen.py [name …]   (braucht Pillow, Spiel vorher bauen)
Jede Szene läuft einzeln mit eigenem Zielnamen, damit nie ein Bild unter falschem Namen landet."""
import os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); T = B + '/build/tmp/bilder'; os.makedirs(T, exist_ok=True); os.chdir(B)
APP = B + '/build/release/Imperia.app/Contents/MacOS/Imperia'
def dorf(volk, gegner, klima, karte, seed, zoom=27, sim=9000): return f'wait 5\nskirmish {volk} {gegner} 1 {klima} {karte} {seed}\nwait 5\ngive 3000 3000 3000 3000\nai\nsim {sim}\nweather clear\nseason 1\ncenter towncenter 0\nzoom {zoom}\nyaw 0.35\nwait 400\nFOTO'
def e2e(datei, bild):   # Ablauf aus tests/e2e bis zu genau diesem Bild
    s = open(f'tests/e2e/{datei}.txt').read(); i = s.index(f'shot build/tmp/s/{bild}.png'); return re.sub(r'^shot .*$', '', s[:i], flags=re.M) + 'FOTO'
S = {
 'schlacht': 'wait 5\nskirmish 1 2 1 0 0 11\nwait 5\nage 3\nweather clear\nspawn legionary 0 36 -9 7\nspawn archer 0 24 -9 11\nspawn cavalry 0 12 -9 14\nspawn catapult 0 3 -5 16\nspawn berserker 1 40 4 7\nspawn archer 1 24 5 10\nspawn cavalry 1 12 5 13\ncharge 0 10 -3 10\nnear -1 11\nzoom 17\nwait 170\nFOTO',
 'rom': dorf(1, 2, 0, 0, 21), 'wikinger': dorf(2, 0, 1, 0, 22), 'japan': dorf(0, 1, 0, 3, 20), 'mongolen': dorf(3, 1, 2, 0, 20), 'azteken': dorf(4, 1, 2, 0, 20),
 'reiter': e2e('mongolen_heer', 'mongolen_heer'), 'jaguare': e2e('azteken_heer', 'azteken_heer'), 'bruecke': e2e('bruecke', 'br3'), 'hinterhalt': e2e('hinterhalt', 'h1'), 'kastell': e2e('kastell', 'c2'), 'leuchtfeuer': e2e('ausguck', 'l1'),
 'geschuetzturm': 'wait 5\nskirmish 1 2 1 0 0 11\nwait 5\ngive 5000 5000 5000 5000\nage 3\nweather clear\nclear 0 12 14\nraise tower 4 12\nraise tower 9 12\nspawn scorpio 0 1 4 15\nnear 6 13\nzoom 15\nwait 60\ndunit scorpio\nwait 10\nground 4.5 12.5 1\nwait 10\nsim 400\nspawn legionary 0 6 7 17\nnear 7 13\nzoom 14\nwait 60\nFOTO',
 'tor': e2e('wehr', 'wehr1'), 'gewitter': e2e('blitz', 'blitz'), 'formation': 'wait 5\nskirmish 1 2 1 0 0 11\nwait 5\nage 3\nweather clear\nclear 0 11 14\nspawn legionary 0 24 -3 12\nnear 1 11\nzoom 15\nwait 60\ndunit legionary\nwait 10\nui Formation: Block\nwait 5\nground 1 11 1\nsim 260\nwait 40\nFOTO', 'menue': 'wait 20\nui Schnelles Spiel\nwait 5\nmove 5 300\nwait 5\nFOTO',
 'herbst': e2e('jahreszeiten', 'jahr_2'), 'winter': e2e('jahreszeiten', 'jahr_3'),
 'baum': 'wait 20\nui Technologiebaum\nwait 8\nui Römer\nwait 5\nmove 1380 700\nwait 2\npress 0\nwait 2\nmove 480 700\nwait 2\nrelease 0\nwait 2\nmove 1380 700\nwait 2\npress 0\nwait 2\nmove 480 700\nwait 2\nrelease 0\nwait 2\nmove 1380 700\nwait 2\npress 0\nwait 2\nmove 480 700\nwait 2\nrelease 0\nmove 5 300\nwait 5\nFOTO', 'mods': 'wait 20\nui Mods\nwait 5\nui Mod weltwunder\nwait 8\nui Mod heldenzeit\nwait 8\nmove 5 300\nwait 5\nFOTO',
 'huegel': 'wait 5\nskirmish 1 2 1 0 4 21\nwait 5\nkarte\nweather clear\nzoom 33\nhuegel\nyaw 0.6\nwait 60\nFOTO',
}
KARTEN = 'Mischland Seenland Hochland Waldland Steppe Flussland Stromland Schatzinsel Seenplatte,Großer See,Inselreich,Zwillingsstrom'.replace(' ', ',', 8).split(',')
def spiele(name, text):
    ziel = f'{T}/{name}.png'; open(f'{T}/{name}.txt', 'w').write(text.replace('FOTO', f'shot {ziel}\nwait 3\n'))
    if os.path.exists(ziel): os.remove(ziel)
    r = subprocess.run([APP, '--play', f'{T}/{name}.txt', '--hidden', '--mute'], env={**os.environ, 'IMPERIA_HOME': T + '/heim'}, capture_output=True, text=True); f = [z for z in (r.stdout + r.stderr).split('\n') if 'FEHLER' in z]
    if r.returncode or f or not os.path.exists(ziel): print('FEHLER', name, r.returncode, f)
    return Image.open(ziel).convert('RGB')
def karten():
    W = Image.new('RGB', (1440, 1230), (23, 17, 12)); D = ImageDraw.Draw(W); F = ImageFont.truetype('assets/fonts/Cinzel.ttf', 24)
    for k, n in enumerate(KARTEN):
        im = spiele(f'karte{k}', f'wait 5\nskirmish 1 2 1 0 {k} 7\nwait 5\nkarte\nweather clear\nlook 1 1 0\nzoom 9\nwait 20\nFOTO'); w, h = im.size; s = w / 1440
        c = im.crop((int(8 * s), int((h / s - 185) * s), int(188 * s), int((h / s - 5) * s))).resize((330, 330), Image.LANCZOS); x, y = 24 + k % 4 * 354, 20 + k // 4 * 400; W.paste(c, (x, y)); D.rectangle((x - 1, y - 1, x + 330, y + 330), outline=(156, 123, 69)); D.text((x + 165, y + 354), n, font=F, fill=(231, 212, 160), anchor='mm')
    return W
for n in sys.argv[1:] or [*S, 'karten']:
    im = karten() if n == 'karten' else spiele(n, S[n]); im.thumbnail((1600, 1300), Image.LANCZOS); im.save(f'docs/bilder/{n}.jpg', quality=88, optimize=True); print(n, im.size, flush=True)
