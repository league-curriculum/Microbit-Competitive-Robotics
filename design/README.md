# Robot models

3D models of the class robots, for pictures and 3D viewers that show students what
they are building. Copied on 2026-12-11 from Eric's CAD repo (`proj/CAD/gears`),
where the measuring and part modelling is done; the model source is here so the
robots can be changed and rebuilt from this repo alone.

| Folder | What |
|---|---|
| `nezha/` | Three Nezha robots: Classic, Gripper, Portal ([nezha/README.md](nezha/README.md)) |
| `cutebot/` | The Elecfreaks Cutebot Pro and Cutebot ([cutebot/README.md](cutebot/README.md)) |
| `viewer/` | The 3D viewer: `pack.py` packs a robot's STLs into one HTML page |
| `index.html` | Every robot's picture, linked to its 3D viewer |
| `site/` | `build.py` makes the course site's Robots and Parts pages' files (`just robots`) |

## Look at them

The viewer pages have to come from a web server, not a file:

    python3 -m http.server 8790 --bind 127.0.0.1 --directory design

then open http://127.0.0.1:8790/.

## Rebuild

Needs [OpenSCAD](https://openscad.org) (2025 or later, for the Manifold backend; set
`OPENSCAD=/path/to/openscad` if it isn't in /Applications) and [uv](https://docs.astral.sh/uv/).

    uv run design/nezha/build.py [classic gripper portal]
    uv run design/cutebot/build.py [pro cutebot]
    uv run design/cutebot/assemble.py pro      # one-file models: cutebot/model/pro.3mf, .glb, .stl

Each writes `stl/` (one STL per component, not kept in git), `img/<robot>.png` and
`view/<robot>.html`.

## On the course site

Each robot and part is a page, `site/content/robots/<n>-<slug>.md`; its front matter names
the meshes to show (`model.robot`, with `only`/`except`, or `model.pieces`) and the STL
files to offer (`downloads`). `just robots` (`uv run design/site/build.py [slug ...]`) writes
`site/static/robots/<slug>/` and `site/data/robots/`, which are committed, because the Pages
build only runs Hugo. Run the robot builds above first: it reads their `stl/` folders.

## Licences of the copied parts

- `nezha/lib/Technic.scad`: Christopher Finke, MIT (`Technic.LICENSE`).
- `nezha/lib/BallBearingSmall_1905_offset_4.scad`: SquareD on Thingiverse, CC BY-SA (`BallBearingSmall.LICENSE.txt`).
- `cutebot/parts/`: KiCad 3D library parts (CC BY-SA 4.0 with KiCad's exception) and
  Kitronik's micro:bit V1.5 model (`microbit_*`; free to use in your own designs, no formal
  licence). Check Kitronik's terms before this repo is pushed anywhere public.
- Everything else is ours.
