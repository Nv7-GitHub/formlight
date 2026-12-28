#!/bin/bash
# Rebuild the whole driver board from scripts: placement, power copper, signal routing, finishing, DRC, copper loss, renders.
# Overwrites driver.kicad_pcb, so do not run it after editing the board by hand. "build_pcb.sh renders" only redraws the pictures.
set -e; cd "$(dirname "$0")/.."; C=/Applications/KiCad/KiCad.app/Contents; K=$C/MacOS/kicad-cli; PY=$C/Frameworks/Python.framework/Versions/Current/bin/python3; mkdir -p renders build
if [ "$1" != renders ]; then
  for s in gen_pcb route_power route_signals finish more_vias merge_vias; do $PY scripts/$s.py 2>/dev/null; done
  $PY ../scripts/silkscreen.py driver 2>/dev/null
  $K pcb drc driver.kicad_pcb --schematic-parity --severity-all --format json -o build/drc.json 2>/dev/null | head -4
  $PY scripts/copper_loss.py 2>/dev/null
fi
$K pcb render driver.kicad_pcb --side top -w 1200 --height 2200 --background opaque -o renders/driver_top.png >/dev/null 2>&1
$K pcb render driver.kicad_pcb --side bottom -w 1200 --height 2200 --background opaque -o renders/driver_bottom.png >/dev/null 2>&1
$K pcb render driver.kicad_pcb --rotate "-45,0,-60" --perspective -w 1800 --height 1300 --background opaque -o renders/driver_persp.png >/dev/null 2>&1
$K pcb render driver.kicad_pcb --side top -w 2000 --height 4000 --background opaque -o build/big.png >/dev/null 2>&1
python3 scripts/annotate.py
