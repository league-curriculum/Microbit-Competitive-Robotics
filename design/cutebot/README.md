# Cutebots

Models of the two Elecfreaks micro:bit robots. No CAD of either is published, so they
are built from Carvera scans, Elecfreaks' top-view render and photos (2026-12-11).

| Robot | File | State |
|---|---|---|
| Cutebot Pro | `cutebot_pro.scad` | Second draft, part by part; checked against the scan (83% within 1 mm) |
| Cutebot | `cutebot.scad` (`robot="cutebot"`) | First draft: envelopes from the scan, nothing under the deck |

Cutebot Pro coordinates: +x the robot's right, +y forward (the micro:bit end), +z up, mm.
The origin is on the ground, on the centreline, on the 8 mm grid row through the middle
pin holes; the axle is at y 0.5, z 25.5. Both decks are 1.6 mm FR4 and every hole is on
the 8 mm LEGO grid.

## Files

| Path | What |
|---|---|
| `cutebot_pro.scad` | The model. `part=` one component or `all`; `hide=[...]` leaves parts out |
| `cutebot.scad` | The round Cutebot |
| `scan/*.scad` | Deck outlines and print, generated in the CAD repo (`cutebots/pro_render.py`, `scan_extract.py`) |
| `scan/*_relief.npz` | The scans' top surfaces, shown in the viewer under **Scan surface** |
| `parts/` | micro:bit (Kitronik) and KiCad component meshes (see ../README.md for licences) |
| `build.py` | `stl/<robot>/`, `img/<robot>.png`, `view/<robot>.html` |
| `assemble.py` | `model/<robot>.3mf`, `.glb`, `.stl`: the whole robot in one file |

Approximate: the caster (from photos, about ±0.5 mm), the heights of the switch, IR
receiver, rear JST, buzzer and chips, the motor lengths (modelled as N20s), and the
micro:bit's back (V1.5).

The measuring scripts and the photos stay in the CAD repo (`proj/CAD/gears/cutebots/`).
To change a deck outline, regenerate `scan/pro_decks.scad` there and copy it here.
