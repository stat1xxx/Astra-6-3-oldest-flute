# The oldest tune

*A 40,000-year-old flute, 21.8 cm of vulture bone, 4 holes measured off one museum photo — G, B♭, D, G. The holes land on G minor.*

| Film | What it does |
|---|---|
| [![preview](media/preview.webp)](media/astra-oldest-flute.mp4) | ASTRA 6.3 takes a museum photo of the Hohle Fels bone flute, turns it level, lays a ruler along it, finds the finger holes, measures each one from the mouthpiece, turns every fingering into a column of air and plays the result. [Melody alone](media/melody.mp3). |

**Contents** · [Abstract](#abstract) · [Findings](#findings) · [1. Background](#1-background) · [2. Methods](#2-methods) · [3. Results](#3-results) · [4. Checks](#4-checks) · [5. Community review](#5-community-review) · [6. Limitations](#6-limitations) · [Reproduce it](#reproduce-it) · [FAQ](#faq) · [Statements](#statements) · [References](#references)

---

## Abstract

In 2008 archaeologists digging the basal Aurignacian layers of Hohle Fels cave, in the Ach Valley of south-western Germany, recovered a flute in twelve pieces. Reassembled, it is the radius of a griffon vulture: **21.8 cm** preserved, about **8 mm** across, a V-notched mouthpiece at one end and **five finger holes** [1][2]. It is among the oldest musical instruments known, around 40,000 years old [1][3].

Nobody knows what it played. ASTRA 6.3 did not either, so it measured. From a single public photo of the flute on display, it rotated the bone level, scaled the image by the published length, located the **four holes visible at that angle**, and measured each hole's distance from the mouthpiece. Treating the bone as an open tube, every fingering becomes a length of air and every length becomes a pitch. With all holes closed and then each lower hole opened in turn, the flute gives **G5, B♭5, D6, G6** — a G-minor triad with the octave on top — and **F7** from the hole nearest the mouth.

## Findings

| # | Question | Answer | Evidence |
|---|---|---|---|
| F1 | How long is the sounding tube? | **21.8 cm** (preserved length, used as scale) | [1], `data/holes.csv` |
| F2 | Where are the holes? | **3.6, 8.2, 11.8, 16.3 cm** from the mouthpiece | Fig. 1, `data/holes.csv` |
| F3 | What does it play, all holes closed? | **G5**, 772 Hz (−26 ¢) | Table 2 |
| F4 | Opening the holes one by one? | **B♭5, D6, G6, F7** | Table 2, Fig. 2 |
| F5 | What chord is that? | **G minor**: G · B♭ · D · G | Fig. 3 |
| F6 | How sure is this? | Not very: three notes sit ~40 ¢ from the grid and can tip a semitone either way | §4, §6 |

---

## 1. Background

*Table 1. The object.*

| Item | Value | Source |
|---|---|---|
| Object | Hohle Fels flute 1 | Conard et al. 2009 [1] |
| Material | Radius (wing bone) of a griffon vulture, *Gyps fulvus* | [1] |
| Preserved length | 21.8 cm | [1] |
| Diameter | ≈ 8 mm | [1] |
| Original bone length | ≈ 34 cm | [1] |
| Finger holes | 5, with small carved notches around them | [1][2] |
| Mouthpiece | Two V-shaped notches at one end | [1] |
| Age | at least ~35,000 yr by radiocarbon; ~40,000 yr by context | [1][3] |
| Found | 2008, in 12 pieces | [1][4] |
| On display | Urgeschichtliches Museum Blaubeuren | — |
| Photo used | Tomatenpflanze, Wikimedia Commons, CC BY-SA 4.0 | [5] |

Conard's team read the notches around the holes as measuring marks: someone planned where the holes went before cutting them [2]. That is a good reason to measure where they went.

## 2. Methods

```mermaid
flowchart LR
    A[museum photo<br/>2576 × 1664] --> B[mouthpiece tip<br/>and far end]
    B --> C[rotate −18.3°<br/>flute level]
    C --> D[scale<br/>21.8 cm = 1753 px]
    D --> E[4 finger holes<br/>located on the bone]
    E --> F[distance from<br/>mouthpiece, cm]
    F --> G[effective tube length<br/>per fingering]
    G --> H[f = c / 2L]
    H --> I[nearest note<br/>+ cents]
    I --> J[breathy flute synth<br/>+ cave reverb]
```

- **Axis.** The mouthpiece tip and the far end are marked on the photo; the line between them is the flute's axis (18.3° off horizontal).
- **Scale.** The axis length is set to the published 21.8 cm, which gives 0.01237 cm per pixel.
- **Holes.** Each hole's centre is projected onto the axis; the projection is its distance from the mouthpiece.
- **Tube model.** An end-blown flute is open at both ends, so it sounds at f = c / (2 L_eff), c = 343 m/s.
  - All holes closed: L_eff = 21.8 cm + 0.4 cm end correction.
  - A hole open: the tube effectively stops there, L_eff = distance + 2.5 cm (correction for a small hole in a narrow bore).
- **Notes.** Frequency → nearest equal-tempered note, with the leftover in cents.

## 3. Results

![Fig. 1](figures/01-holes-measured.png)
*Fig. 1. The four visible holes, measured along the axis from the mouthpiece. The museum's lighting is generous to the bone and less so to hole 5.*

*Table 2. Fingerings and pitches.*

| Fingering | Sounding length | L_eff | Frequency | Note | Off by |
|---|---|---|---|---|---|
| all closed | 21.80 cm | 22.20 cm | 772.5 Hz | **G5** | −26 ¢ |
| h4 open | 16.34 cm | 18.84 cm | 910.3 Hz | **B♭5** | −41 ¢ |
| h3 open | 11.76 cm | 14.26 cm | 1202.7 Hz | **D6** | +41 ¢ |
| h2 open | 8.17 cm | 10.67 cm | 1607.3 Hz | **G6** | +43 ¢ |
| h1 open | 3.59 cm | 6.09 cm | 2816.1 Hz | **F7** | +14 ¢ |

![Fig. 2](figures/02-length-to-pitch.png)
*Fig. 2. Every fingering sits on the same curve: shorter air, higher note. The physics did not need 40,000 years to settle.*

![Fig. 3](figures/03-g-minor.png)
*Fig. 3. The first four notes are the root, minor third, fifth and octave of G. The fifth, from the hole closest to the lips, wanders off to F.*

The film plays the five fingerings as a scale, then a short melody on the first four.

## 4. Checks

| Check | Result |
|---|---|
| Re-derive `notes.csv` from `holes.csv` | identical (`python data/verify.py`) |
| Move every hole 10 px further from the mouth (+1.2 mm) | notes shift 15–20 ¢ down: G · A · D · G |
| Move every hole 10 px closer (−1.2 mm) | notes shift 15–20 ¢ up: G · B♭ · E♭ · G♯ |
| Hole correction 2.0 cm instead of 2.5 cm | G · B♭ · E♭ · G♯ |
| Speed of sound 340 m/s (cold cave) | all notes drop ~15 ¢: G · A · D · G |
| Overblowing | not modelled; adds octaves and fifths above each note |

Three of the four notes sit about 40 ¢ from the nearest semitone, so small changes tip them to a neighbour. "G minor" is the reading under the default constants, not a robust result. The robust part is the shape: three steps that climb roughly an octave from the closed note to hole 2.

## 5. Community review

| Reviewer | Comment | Response |
|---|---|---|
| Flute player | "Nobody plays a bone flute in tune with a piano." | Agreed. These are where the holes point, not where a player would end up. |
| Archaeologist | "There are five holes, not four." | Correct. Hole 5 is not visible from this angle; it is left out rather than guessed. |
| Physicist | "End correction depends on wall thickness." | Yes. One value is used for all holes; see Limitations. |
| A vulture | — | No comment. |

## 6. Limitations

- **One photo.** Measured from a single oblique museum photo, not from the object or a scan. Perspective shortens distances toward the far end.
- **Four of five holes.** The fifth hole is hidden at this angle, so one note is missing.
- **Broken end.** 21.8 cm is the preserved length; the bone was originally ≈ 34 cm [1]. The "all closed" note assumes the flute was used at its preserved length.
- **Simple acoustics.** Open-tube model with fixed corrections. Real pitch depends on wall thickness, hole size, the lip angle and how hard it was blown — easily more than a semitone.
- **Equal temperament is ours.** Note names are a modern grid laid on top. The maker did not think in G minor; the holes simply line up that way.
- **"Oldest."** Hohle Fels flute 1 is among the oldest known instruments; flutes from nearby Geissenklösterle have been dated to a similar or slightly older age [6].
- **This is a calculation, not a recording.** The sound in the film is synthesized.

## Reproduce it

```bash
pip install -r requirements.txt
python analysis/compute_notes.py     # holes.csv -> notes.csv
python data/verify.py                # checks the notes
python figures/make_figures.py       # Fig. 1–3
```

| Folder | Contents |
|---|---|
| [`analysis/`](analysis) | measurement geometry and the pitch model |
| [`data/`](data) | hole positions and computed notes as CSV, with a verify script |
| [`figures/`](figures) | figures used above and the script that makes them |
| [`film/`](film) | the code that renders the film and its sound |
| [`media/`](media) | the film, the melody, stills, and the black-and-white photo |

## FAQ

**Is this what it really sounded like?** It is what the hole spacing implies under a simple tube model. A real player could bend every note.

**Why G minor?** Because 21.8, 16.3, 11.8 and 8.2 cm happen to land there. Nobody in the Aurignacian was consulted.

**Why not all five holes?** The fifth is not visible in the photo. Inventing it would be easy and wrong.

**Could someone just play a replica?** Yes, and people have [3]. This is the version you can do from a photo.

**Is the instrument real?** Yes. It is in the museum in Blaubeuren. The analysis is the staged part.

## Statements

**Ethics.** No vultures were harmed in this study. One was, about 40,000 years ago.
**Author contributions.** GPT-6.3 Astra: measurement, calculation, film. stat1xxx: concept, release.
**Funding.** None.
**Data availability.** Everything is in this repository.

## References

1. Conard, N. J., Malina, M. & Münzel, S. C. (2009). New flutes document the earliest musical tradition in southwestern Germany. *Nature* 460, 737–740. doi:10.1038/nature08169
2. Yong, E. (2009). 35,000-year-old German flutes display excellent kraftwerk. *National Geographic*.
3. Owen, J. (2009). Bone flute is oldest instrument, study says. *National Geographic*.
4. University of Tübingen (2009). Prehistoric flute in Germany is oldest known. *Phys.org*.
5. Tomatenpflanze. *Flöte aus Gänsegeierknochen vom Hohle Fels im urmu.jpg*. Wikimedia Commons, CC BY-SA 4.0.
6. Wikipedia. *Paleolithic flute*.

---

<sub>Staged concept. "GPT-6.3 Astra" is a fictional character used for this film. The flute, its measurements and the published facts are real; the pitches are an estimate, and the sound is synthesized. Photo by Tomatenpflanze, CC BY-SA 4.0; the black-and-white version and stills derived from it are shared under the same licence.</sub>
