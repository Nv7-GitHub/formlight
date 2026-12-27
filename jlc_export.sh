#!/bin/bash
# JLCPCB files for one board, made with the Fabrication Toolkit plugin.
# Usage: ./jlc_export.sh led   ->  led/production/ (gerber zip, bom.csv, positions.csv)
# Stops if ERC or DRC reports an error. Zones must already be filled in the board file.
set -e; cd "$(dirname "$0")"; N="$1"; [ -f "$N/$N.kicad_pcb" ] || { echo "usage: $0 led|driver"; exit 1; }
C=/Applications/KiCad/KiCad.app/Contents; K=$C/MacOS/kicad-cli; B="$PWD/$N/$N.kicad_pcb"; mkdir -p "$N/build"
$K sch erc "$N/$N.kicad_sch" --severity-error --exit-code-violations -o "$N/build/erc_export.rpt"
$K pcb drc "$B" --schematic-parity --severity-error --exit-code-violations -o "$N/build/drc_export.rpt"
rm -rf "$N/production"
(cd "$HOME/Documents/KiCad/10.0/3rdparty/plugins" && "$C/Frameworks/Python.framework/Versions/Current/bin/python3" \
  -m com_github_bennymeg_JLC-Plugin-for-KiCad.cli --path "$B" --autoTranslate --excludeDNP --nonInteractive)
ls -l "$N/production"
