# data

| File | Columns |
|---|---|
| `holes.csv` | hole, x_px, y_px, distance_px, distance_cm (from the mouthpiece along the axis) |
| `notes.csv` | fingering, sounding_length_cm, effective_length_cm, frequency_hz, note, cents, midi |
| `verify.py` | re-derives `notes.csv` from `holes.csv` and checks it |

```bash
python data/verify.py
```
