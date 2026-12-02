# keg20 sensor – JLCPCB PCB + assembly

| file | upload where |
|---|---|
| `sensor-gerber.zip` | PCB order: Gerber + Excellon drill (contents in `gerber/`) |
| `sensor-bom.csv` | PCB Assembly → BOM |
| `sensor-cpl.csv` | PCB Assembly → CPL (pick and place) |

PCB: 2 layers, 1.6 mm, 61.0 × 25.5 mm, min. track/space 0.2 mm, min. drill 0.3 mm (vias 0.6/0.3).
Default JLC options are fine (HASL lead-free or ENIG, any mask colour).

Assembly: **top side only**, Economic. 28 parts, 15 BOM lines.

Not assembled (solder by hand or leave empty):

- J1, J2, J7 pin headers, U3 DS18B20+ (TO-92, LCSC C9753) – THT
- R8 – not fitted (DNP), see `sensor/README.md`
- J3–J6 solder pads for the load cell wires, J8 Spy-Bi-Wire pogo pads, JP1–JP3 solder jumpers,
  H1/H2 mounting holes – no part

Check before ordering:

- **Placement preview**: pin 1 of U1 (TSSOP-16), U2 (SOIC-16), U4 (SOT-23-5), D4 (SOT-23)
  and the cathode of D1–D3. The CPL already has the usual KiCad → JLC rotation offsets
  (SOT-23 +180°, SOIC/TSSOP +270°), but JLC's models are not always consistent.
- **U4**: C51953292 is XLP5907MFX-3.3-XC, a clone of TI's LP5907MFX-3.3 (not stocked when
  checked). Replace it if the TI part is available.
- **D4** PESD3V3S2UT (C7508770): low stock when checked.
- Stock of the extended parts (U1, U2, U4, D3, D4, C6/C10).

Regenerate after a layout change (from `schematic/keg20/sensor/`):

```bash
K="flatpak run --command=kicad-cli org.kicad.KiCad"   # or plain kicad-cli
$K pcb export gerbers -o jlcpcb/gerber/ -l F.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
   --subtract-soldermask --no-x2 --no-netlist --check-zones sensor.kicad_pcb
$K pcb export drill -o jlcpcb/gerber/ --format excellon --excellon-units mm --drill-origin absolute \
   --excellon-separate-th --generate-map --map-format gerberx2 sensor.kicad_pcb
(cd jlcpcb && rm -f sensor-gerber.zip && zip -j sensor-gerber.zip gerber/*)
python3 jlcpcb/make_jlc.py      # BOM + CPL
```
