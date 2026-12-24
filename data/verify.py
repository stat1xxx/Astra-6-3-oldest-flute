"""Re-derive notes.csv from holes.csv and check every row matches."""
import csv, subprocess, sys, pathlib
here = pathlib.Path(__file__).resolve().parent
before = (here / 'notes.csv').read_text()
subprocess.run([sys.executable, str(here.parent / 'analysis' / 'compute_notes.py')], check=True, capture_output=True)
after = (here / 'notes.csv').read_text()
rows = list(csv.DictReader(open(here / 'notes.csv')))
assert before == after, 'notes.csv does not match holes.csv'
assert [r['note'] for r in rows] == ['G5', 'Bb5', 'D6', 'G6', 'F7'], rows
print('OK: 5 fingerings, G5 Bb5 D6 G6 F7 - first four spell G minor (G Bb D G)')
