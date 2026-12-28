#!/bin/bash
# Regenerate schematic, board, checks and render. Overwrites manual edits. PY = python with shapely.
set -e; cd "$(dirname "$0")"; mkdir -p build renders; C=/Applications/KiCad/KiCad.app/Contents; K=$C/MacOS/kicad-cli
export PYTHONPATH=scripts
${PY:-python3} scripts/gen_copper.py
python3 scripts/gen_sch.py
for f in *.kicad_sch; do $K sch upgrade --force $f >/dev/null 2>&1; done
$K sch erc led.kicad_sch --severity-all --format json -o build/erc.json | tail -2
$K sch export netlist led.kicad_sch -o build/led.net >/dev/null
$C/Frameworks/Python.framework/Versions/Current/bin/python3 scripts/gen_pcb.py
$C/Frameworks/Python.framework/Versions/Current/bin/python3 ../scripts/silkscreen.py led 2>/dev/null
$K pcb drc led.kicad_pcb --schematic-parity --severity-all --format json -o build/drc.json | tail -4
$K pcb render led.kicad_pcb --side top --zoom 1.85 -w 2400 --height 1300 --background opaque -o renders/led_top.png >/dev/null
python3 scripts/check.py
