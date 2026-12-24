# film

| File | What it does |
|---|---|
| `render.py` | draws every frame (1080 × 1350, 30 fps, 31 s): black-and-white photo, camera, ruler, hole brackets, air column, fingering chart, verdict. Pipes raw frames to ffmpeg. |
| `sound.py` | cave ambience, ruler ticks, a breathy flute synth (sine harmonics + filtered breath + chiff + vibrato) and a long cave reverb |

```bash
cd film
python sound.py
python render.py out.mp4
```
Run from inside `film/`. Needs the full-size source photo saved as `film/flute.jpg` (see `media/README.md`) and the fonts Oxanium, Orbitron, Chakra Petch and JetBrains Mono.
