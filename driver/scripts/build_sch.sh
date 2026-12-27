#!/bin/bash
# Regenerate the schematic and run ERC. Overwrites manual schematic edits.
cd "$(dirname "$0")/.."; K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli; mkdir -p build
python3 scripts/gen_sch.py || exit 1
for f in *.kicad_sch; do $K sch upgrade --force $f >/dev/null 2>&1; done
$K sch erc driver.kicad_sch --severity-all --format json -o build/erc.json 2>/dev/null | head -1
$K sch export netlist driver.kicad_sch -o build/driver.net >/dev/null 2>&1; $K sch export pdf driver.kicad_sch -o build/driver_sch.pdf >/dev/null 2>&1
