"""Builds the three figures from data/ and the photo. Run from repo root."""
import csv, json, math, pathlib
import numpy as np, cv2, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = pathlib.Path(__file__).resolve().parent.parent
plt.rcParams.update({'figure.facecolor': '#05080d', 'axes.facecolor': '#05080d', 'text.color': '#e6edf3', 'axes.labelcolor': '#9aa7b4',
                     'xtick.color': '#9aa7b4', 'ytick.color': '#9aa7b4', 'axes.edgecolor': '#2b3a4a', 'font.family': 'monospace', 'font.size': 11})
CY, GOLD = '#59d9ff', '#ffcc4d'
holes = list(csv.DictReader(open(R / 'data/holes.csv'))); notes = list(csv.DictReader(open(R / 'data/notes.csv')))
F = json.load(open(R / 'analysis/flute.json')); P = {k: np.array(v) for k, v in F['photo'].items()}

# 1. the measurement on the photo
im = cv2.imread(str(R / 'media/flute-bw.jpg'), 0); s = im.shape[1] / 2576
fig, ax = plt.subplots(figsize=(11, 5.2)); ax.imshow(im, cmap='gray'); ax.axis('off')
m, e = P['mouth'] * s, P['end'] * s
ax.plot(*zip(m, e), color=CY, lw=1.2, ls='--'); ax.scatter(*m, color=GOLD, s=40, zorder=3); ax.text(m[0] - 20, m[1] - 25, 'mouth', color=GOLD, ha='right')
for h in holes:
    p = P[h['hole']] * s; ax.add_patch(plt.Rectangle(p - 12, 24, 24, fill=False, ec=CY, lw=1.5))
    ax.text(p[0], p[1] - 22, f"{h['hole']}  {float(h['distance_cm']):.1f} cm", color=CY, ha='center', fontsize=10)
ax.text(e[0], e[1] + 35, 'end · 21.8 cm', color=CY, ha='center')
fig.tight_layout(); fig.savefig(R / 'figures/01-holes-measured.png', dpi=130); plt.close(fig)

# 2. length -> pitch
fig, ax = plt.subplots(figsize=(9, 5))
L = np.linspace(4, 26, 300); ax.plot(L, 34300 / (2 * L), color='#3a5068', lw=1.5, label='f = c / 2L')
for n in notes:
    Le, f = float(n['effective_length_cm']), float(n['frequency_hz']); col = GOLD if n['note'] != 'F7' else '#9aa7b4'
    ax.scatter(Le, f, color=col, s=60, zorder=3); ax.annotate(f"{n['note']}  {f:,.0f} Hz", (Le, f), xytext=(8, 6), textcoords='offset points', color=col)
ax.set_xlabel('effective air column (cm)'); ax.set_ylabel('frequency (Hz)'); ax.set_yscale('log'); ax.legend(frameon=False)
ax.set_title('Each fingering is a shorter tube', color='#e6edf3', loc='left')
fig.tight_layout(); fig.savefig(R / 'figures/02-length-to-pitch.png', dpi=130); plt.close(fig)

# 3. the notes on a keyboard strip (G5..G7)
fig, ax = plt.subplots(figsize=(11, 2.6)); ax.axis('off')
lo, hi = 79, 103
for k in range(lo, hi + 1):
    black = k % 12 in (1, 3, 6, 8, 10)
    ax.add_patch(plt.Rectangle((k - lo, 0), 0.92, 1, color='#1a2330' if black else '#2b3a4a'))
for n in notes:
    k = int(n['midi']); col = GOLD if n['note'] != 'F7' else '#9aa7b4'
    ax.add_patch(plt.Rectangle((k - lo, 0), 0.92, 1, color=col)); ax.text(k - lo + 0.46, -0.35, n['note'], ha='center', color=col)
ax.text(0, 1.3, 'G minor triad: G · Bb · D · G  (+ F7 from the top hole)', color='#e6edf3')
ax.set_xlim(-0.5, hi - lo + 1.5); ax.set_ylim(-0.7, 1.6)
fig.tight_layout(); fig.savefig(R / 'figures/03-g-minor.png', dpi=130); plt.close(fig)
print('figures ok')
