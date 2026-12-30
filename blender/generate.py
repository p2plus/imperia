"""Erzeugt alle Modelle reproduzierbar:
    blender -b --factory-startup -P blender/generate.py -- [--only muster] [--preview ordner] [--blend datei.blend]
"""
import sys, os, fnmatch, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import kit

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n): return argv[argv.index(n) + 1] if n in argv else None

kit.reset()
jobs = {}; dense = {}   # name -> funktion(name)
for modname in ("buildings", "units", "nature", "icons"):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), modname + ".py")):
        J = __import__(modname).JOBS; jobs.update(J); dense.update({n: {"buildings": 1.3, "units": 1.5}.get(modname, 1.0) for n in J})
import buildings; BUILDINGS = {n.split("_", 1)[1] for n in buildings.JOBS}
only = opt("--only"); t = time.time(); done = []
for name, fn in jobs.items():
    if only and not any(fnmatch.fnmatch(name, pat) for pat in only.split(",")): continue
    kit.DENSE = dense[name]; kit.TRIM = name.split("_", 1)[-1] in BUILDINGS and not name.endswith(("_bridge", "_bridgefort"))
    if not name.startswith(("icon_", "emblem_")): kit.LOD = 1; fn(name)       # zuerst die ferne Fassung
    kit.LOD = 0; fn(name); done.append(name)
print(f"{len(done)} Modelle in {time.time() - t:.1f}s")
if opt("--preview"):
    os.makedirs(opt("--preview"), exist_ok=True)
    big = [m for m in kit.Model.registry if m.name.split("_", 1)[-1] in ("towncenter",)]
    ms = kit.Model.registry; n = int(opt("--per") or 12); cell = float(opt("--cell") or 3); cols = int(opt("--cols") or 4)
    for i in range(0, len(ms), n): kit.preview(os.path.join(opt("--preview"), f"bogen_{i // n:02d}.png"), ms[i:i + n], cols=cols, cell=cell)
if opt("--blend"):
    import bpy
    for i, m in enumerate(kit.Model.registry): m.root.location = ((i % 10) * 5, -(i // 10) * 5, 0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--blend")))
