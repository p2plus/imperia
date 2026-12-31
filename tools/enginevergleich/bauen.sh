#!/bin/zsh
# Filament-Vorschau übersetzen (Filament liegt unter build/extern/filament)
cd "${0:h}/../.."; F=$PWD/build/extern/filament/filament
for m in welt laub; do $F/bin/matc -p desktop -a metal -o build/tmp/$m.filamat tools/enginevergleich/$m.mat || exit 1; done
clang++ -std=c++20 -O2 -I$F/include tools/enginevergleich/main.mm -o build/tmp/filatest -L$F/lib/arm64 -lfilament-iblprefilter -lfilament -lbackend -lbluegl -lbluevk -lfilabridge -lfilaflat -lutils -lgeometry -lsmol-v -libl -labseil -lperfetto -lzstd -framework Cocoa -framework Metal -framework CoreVideo -framework QuartzCore -framework IOKit
