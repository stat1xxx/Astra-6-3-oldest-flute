"""Hole distances -> pitches for the Hohle Fels flute.

Model: open-open tube, f = c / (2 * L_eff).
  all holes closed : L_eff = L_total + 0.4 cm   (end correction)
  hole n open      : L_eff = d_n + 2.5 cm        (small-hole correction)
c = 343 m/s (air at ~20 C).
"""
import csv, math, pathlib
C = 34300.0; END = 0.4; HOLE = 2.5; L_TOTAL = 21.8
NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
ROOT = pathlib.Path(__file__).resolve().parent.parent

def note(f):
    m = 69 + 12 * math.log2(f / 440.0); r = round(m)
    return f'{NAMES[r % 12]}{r // 12 - 1}', round((m - r) * 100), r

def main():
    rows = [('all closed', L_TOTAL, L_TOTAL + END)]
    with open(ROOT / 'data' / 'holes.csv') as fh:
        holes = sorted(csv.DictReader(fh), key=lambda r: -float(r['distance_cm']))
    rows += [(f"{h['hole']} open", float(h['distance_cm']), float(h['distance_cm']) + HOLE) for h in holes]
    out = []
    for fing, d, Le in rows:
        f = C / (2 * Le); n, cents, midi = note(f)
        out.append(dict(fingering=fing, sounding_length_cm=f'{d:.2f}', effective_length_cm=f'{Le:.2f}',
                        frequency_hz=f'{f:.1f}', note=n.replace('A#', 'Bb'), cents=cents, midi=midi))
    with open(ROOT / 'data' / 'notes.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, out[0].keys()); w.writeheader(); w.writerows(out)
    for r in out: print(f"{r['fingering']:<11} {r['sounding_length_cm']:>6} cm  {r['frequency_hz']:>7} Hz  {r['note']:<4} {r['cents']:+d}c")

if __name__ == '__main__': main()
