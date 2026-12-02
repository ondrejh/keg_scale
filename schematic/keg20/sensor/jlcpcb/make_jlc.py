#!/usr/bin/env python3
"""JLCPCB assembly files (BOM + CPL) for the keg20 sensor board.

Assembled: SMD footprints, not DNP, with an LCSC field (top side only).
THT parts (J1 J2 J7 U3) and bare pads (J3-J6, J8, JP*, H*) are left out.

    cd schematic/keg20/sensor && python3 jlcpcb/make_jlc.py
Needs kicad-cli (KiCad flatpak or native) for the position export.
"""
import csv, io, re, shutil, subprocess, sys
from collections import OrderedDict
from pathlib import Path

PCB = Path('sensor.kicad_pcb')
OUT = Path('jlcpcb')

# KiCad -> JLC part-model rotation offsets (degrees, added to the KiCad rotation).
# Check every part in JLC's placement preview anyway.
ROT = [(r'^SOT-23', 180), (r'^SOIC-', 270), (r'^TSSOP-', 270)]


def kicad_cli():
    if shutil.which('kicad-cli'):
        return ['kicad-cli']
    return ['flatpak', 'run', '--command=kicad-cli', 'org.kicad.KiCad']


def footprints():
    s = PCB.read_text()
    out = {}
    for m in re.finditer(r'\n\t\(footprint "([^"]+)"(.*?)\n\t\)', s, re.S):
        b = m.group(2)
        prop = lambda n: (re.search(r'\(property "%s" "([^"]*)"' % n, b) or [None, ''])[1]
        attr = (re.search(r'\(attr ([^)]*)\)', b) or [None, ''])[1].split()
        out[prop('Reference')] = dict(
            fp=m.group(1).split(':')[-1], value=prop('Value'), lcsc=prop('LCSC'),
            smd='smd' in attr, dnp='dnp' in attr,
            layer=re.search(r'\(layer "([^"]+)"', b).group(1))
    return out


def natkey(r):
    m = re.match(r'([A-Z]+)(\d+)', r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)


def main():
    fps = footprints()
    parts = {r: f for r, f in fps.items() if f['smd'] and not f['dnp'] and f['lcsc']}
    skipped = sorted(set(fps) - set(parts), key=natkey)

    pos = subprocess.run(kicad_cli() + ['pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm',
                                        '--side', 'both', '-o', '/dev/stdout', str(PCB)],
                         capture_output=True, text=True, check=True).stdout
    rows = {r['Ref']: r for r in csv.DictReader(io.StringIO(pos[pos.index('Ref'):]))}

    # BOM
    groups = OrderedDict()
    for r in sorted(parts, key=natkey):
        f = parts[r]
        groups.setdefault((f['value'], f['fp'], f['lcsc']), []).append(r)
    with open(OUT / 'sensor-bom.csv', 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
        for (val, fp, lcsc), refs in groups.items():
            w.writerow([val, ','.join(refs), fp, lcsc])

    # CPL
    with open(OUT / 'sensor-cpl.csv', 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        for r in sorted(parts, key=natkey):
            p, f = rows[r], parts[r]
            rot = float(p['Rot'])
            for pat, off in ROT:
                if re.match(pat, f['fp']):
                    rot += off
                    break
            side = 'Top' if p['Side'] == 'top' else 'Bottom'
            w.writerow([r, f"{float(p['PosX']):.4f}mm", f"{float(p['PosY']):.4f}mm", side, f"{rot % 360:g}"])

    print(f'{len(parts)} parts, {len(groups)} BOM lines')
    print('not assembled:', ' '.join(skipped))


if __name__ == '__main__':
    sys.exit(main())
