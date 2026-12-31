"""Archivbombe zum Testen: zehn Dateien zu je 200 MB Nullen, verpackt rund 2 MB"""
import zipfile
with zipfile.ZipFile("build/tmp/bombe.zip", "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("a.js", "")
    for i in range(10):
        with z.open(f"n{i}", "w") as f:
            for _ in range(200): f.write(bytes(1 << 20))
