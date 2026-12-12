#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "trimesh"]
# ///
"""Build the Nezha robot models: each robot's components as STLs, a picture, a 3D viewer, and the index.

    uv run design/nezha/build.py [SLUG ...]

For each robot in ROBOTS: stl/<slug>/<component>.stl (robot coordinates, mm), img/<slug>.png,
view/<slug>.html; then index.html. The robots import the part meshes in parts/ (see README.md).
Copied from the CAD repo's robots/build.py, 2026-12-11.
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
PACK = HERE.parent / "viewer" / "pack.py"
OPENSCAD = os.environ.get("OPENSCAD", "/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD")

AXES = [["x", "across; 0 the plates' centre column"], ["y", "back from the plates' front edge"],
        ["z", "up; 0 the bottom of the bottom plate's cell, the ground at −24.6"]]
YELLOW, PLATE2 = "#f2c40f", "#e8b90c"

MOTORS = ("Motors", [("motor_body", "#f2f2ee", "Motor boxes", "Two Nezha motors between the plates"),
                     ("motor_output", "#e0201b", "Outputs", "The red discs, out the sides"),
                     ("motor_socket", "#a5a8ac", "Motor sockets", "")])


def wheels(colour):
    return ("Wheels", [("wheel_hub", colour, "Hubs", "80 mm hub, the red disc inside its cup"), ("wheel_rim", colour, "Rims", ""),
                       ("wheel_tyre", "#1b1b1d", "Tyres", "O-ring in the rim's groove"),
                       ("wheel_pins", "#2a2a2a", "Hub pins", "2L, in through the hub's floor into the disc")])


BRICK = ("Brick", [("brick_case_top", "#f2f2ee", "Brick top", ""), ("brick_case_base", "#4a4b50", "Brick base", ""),
                   ("brick_sockets", "#9ea2a8", "Brick sockets", ""), ("brick_socket_marks", "#d0502a", "Socket marks", ""),
                   ("brick_microbit", "#202024", "micro:bit", ""), ("brick_microbit_parts", "#c9b98f", "micro:bit LEDs and buttons", "")])

ROBOTS = [
    {
        "slug": "classic", "name": "Classic",
        "what": "Two plates, motors between them, reflectance sensor and ball caster in front",
        "file": HERE / "robots" / "classic.scad",
        "source": "robots/classic.scad (photos: CAD repo ref/nezha_parts/20261211-103548..103618)",
        "status": "FIRST DRAFT, 2026-12-11", "q": 0.005,
        "axes": AXES, "ends": ["Left", "Right"],
        "groups": [
            ("Chassis", [("top_plate", YELLOW, "Top plate", "11 × 19"), ("bottom_plate", PLATE2, "Bottom plate", "11 × 19"),
                         ("spacers", YELLOW, "Corner spacers", "Round 3L connectors at the back corners")]),
            MOTORS, wheels("#f07a1a"), BRICK,
            ("Front", [("rs_pcb", "#00bfff", "Reflectance sensor", "Back up on the bottom plate, out ahead"),
                       ("rs_brackets", "#f2f2ee", "Sensor brackets", ""), ("rs_back_parts", "#4169e1", "Sensor socket", ""),
                       ("rs_sensors", "#222222", "Sensor cans", ""),
                       ("caster_bar", YELLOW, "Caster drop plate", "Printed (3d.busboom.org/caster-drop-plate): on long pins in the plate's front-edge holes, ahead of the sensor"),
                       ("bar_pins", "#ff8a1c", "Bar pins", "Long orange pins: the drop plate 14 ahead of the plate"), ("caster", "#5a5f66", "Ball caster", "EV3")]),
        ],
    },
    {
        "slug": "gripper", "name": "Gripper",
        "what": "The classic chassis with the 9 g servo gripper and ring jaws on the front",
        "file": HERE / "robots" / "gripper.scad",
        "source": "robots/gripper.scad + parts/two_plate (photos: CAD repo ref/nezha_parts/20261211-103703..103724)",
        "status": "FIRST DRAFT, 2026-12-11", "q": 0.005,
        "axes": AXES, "ends": ["Left", "Right"],
        "groups": [
            ("Chassis", [("top_plate", YELLOW, "Top plate", "11 × 19"),
                         ("bottom_plate", PLATE2, "Bottom plate", "11 × 19, pockets for the sensor's cans")]),
            MOTORS, wheels("#c8202a"), BRICK,
            ("Gripper", [("frame", "#8e5bd6", "Servo frame", "Printed (gripper/)"), ("block", "#8e5bd6", "Mount block", "Printed, between the plates"),
                         ("servo", "#3a3d42", "9 g servo", ""), ("spline_arm", "#c8202a", "Driven arm", ""),
                         ("idler_arm", "#c8202a", "Idler arm", ""), ("left_ext", "#f39a2b", "Left jaw", "Can ring"),
                         ("right_ext", "#f39a2b", "Right jaw", "Can ring"), ("axle", "#1b1b1d", "Idler axle", ""),
                         ("post", "#8e5bd6", "Caster post", "Printed"), ("caster", "#5a5f66", "Ball caster", "EV3"),
                         ("pins", "#3a3d42", "Pins", "2L")]),
            ("Sensor", [("pcb", "#00bfff", "Reflectance sensor", "On the bottom plate"), ("brackets", "#f2f2ee", "Sensor brackets", ""),
                        ("back_parts", "#4169e1", "Sensor socket", ""), ("sensors", "#222222", "Sensor cans", "")]),
        ],
    },
    {
        "slug": "portal", "name": "Portal",
        "what": "Student design: two-panel chassis, the brick under two printed supports, cube paddle gripper",
        "file": HERE / "robots" / "portal.scad",
        "source": "robots/portal.scad + parts/two_plate_cube (photos: CAD repo ref/nezha_parts/20261211-103627..103651)",
        "status": "FIRST DRAFT, 2026-12-11", "q": 0.005,
        "axes": AXES, "ends": ["Left", "Right"],
        "groups": [
            ("Chassis", [("deck", "#2456d6", "Deck", "11 × 12 (blue beams in the robot)"),
                         ("bottom_panel", "#8e5bd6", "Bottom panel", "9 × 12"),
                         ("supports", "#2456d6", "Supports", "Two printed U frames over the brick, feet pinned into the deck")]),
            ("Motors", MOTORS[1]), wheels("#8e5bd6"), BRICK,
            ("Gripper", [("block", "#3ad16b", "Mount block", "Printed"), ("frame", "#3ad16b", "Servo frame", "Printed"),
                         ("servo", "#3a3d42", "9 g servo", ""), ("spline_arm", "#3ad16b", "Driven arm", ""),
                         ("idler_arm", "#3ad16b", "Idler arm", ""), ("left_ext", "#2456d6", "Left paddle", "Cube paddle"),
                         ("right_ext", "#2456d6", "Right paddle", "Cube paddle"), ("axle", "#1b1b1d", "Idler axle", "")]),
            ("Back", [("caster_bar", "#2456d6", "Caster bar", "Printed"), ("bar_pins", "#1b1b1d", "Bar pins", "2L"),
                      ("caster", "#5a5f66", "Ball caster", "EV3")]),
        ],
    },
]



def components(r):
    return [c for _, cs in r["groups"] for c in cs]


def run(cmd):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if p.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{p.stderr[-2000:]}")
    return p


def export(r, out):
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.stl"):
        old.unlink()
    for n in [c[0] for c in components(r)]:
        run([OPENSCAD, "-o", out / f"{n}.stl", "--export-format", "binstl", "--backend", "Manifold",
             "-D", f'show="{n}"', r["file"]])
        print(f"  {r['slug']}/{n}")


def bounds(stl_dir, names):
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for n in names:
        b = trimesh.load(stl_dir / f"{n}.stl").bounds
        lo, hi = np.minimum(lo, b[0]), np.maximum(hi, b[1])
    return lo, hi


def render(r, stl_dir, png):
    png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".scad", delete=False) as f:
        for n, colour, _, _ in components(r):
            f.write(f'color("{colour}") import("{stl_dir / (n + ".stl")}");\n')
    run([OPENSCAD, "-o", png, f"--camera={r.get('camera', '0,0,0,55,0,-35,0')}", "--viewall", "--autocenter",
         "--projection=o", "--imgsize=1200,900", "--colorscheme=Tomorrow", f.name])
    Path(f.name).unlink()


def viewer(r, stl_dir, html):
    html.parent.mkdir(parents=True, exist_ok=True)
    cfg = {"title": f"{r['name']}: {r['what']}", "sub": f"{r['status']}. Source: {r['source']}.",
           "stl_dir": str(stl_dir), "size_of": [c[0] for c in components(r)], "q": r.get("q", 0.004),
           "size_note": "outside (x × y × z)", "axes": r["axes"], "ends": r["ends"],
           "groups": [{"name": g, "items": [{"id": n, "label": label, "note": note, "meshes": [[n, colour]]}
                                            for n, colour, label, note in cs]} for g, cs in r["groups"]]}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(cfg, f)
    run(["uv", "run", "--with", "numpy", "python", PACK, f.name, html])
    Path(f.name).unlink()


SHEET = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nezha robots</title>
<style>
:root {{ color-scheme: light dark; --bg: #f6f5f2; --card: #fff; --ink: #1d1d1f; --mute: #6b6b70; --line: #e2e0da; --accent: #c0392b; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg: #17171a; --card: #222226; --ink: #ececee; --mute: #9a9aa2; --line: #333338; }} }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; padding: 32px clamp(16px, 4vw, 48px) 48px; background: var(--bg); color: var(--ink);
       font: 15px/1.45 -apple-system, system-ui, sans-serif; }}
header {{ max-width: 1240px; margin: 0 auto 28px; }}
h1 {{ font-size: 28px; margin: 0 0 6px; letter-spacing: -0.01em; }}
header p {{ margin: 0; color: var(--mute); max-width: 70ch; }}
.grid {{ max-width: 1240px; margin: 0 auto; display: grid; gap: 20px; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); }}
.card {{ background: var(--card); border: 1px solid var(--line); border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; }}
.card img {{ width: 100%; aspect-ratio: 4 / 3; object-fit: cover; background: #f7f7f7; display: block; }}
.body {{ padding: 14px 16px 16px; display: flex; flex-direction: column; gap: 6px; flex: 1; }}
h2 {{ font-size: 18px; margin: 0; }}
.what {{ color: var(--mute); margin: 0; }}
.size {{ font: 13px ui-monospace, SFMono-Regular, Menlo, monospace; }}
.status {{ font-size: 13px; color: var(--mute); }}
.status.draft {{ color: var(--accent); }}
.src {{ font: 12px ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--mute); word-break: break-word; }}
.links {{ margin-top: auto; padding-top: 8px; display: flex; gap: 14px; }}
.links a {{ color: var(--ink); font-weight: 600; text-decoration: none; border-bottom: 2px solid var(--accent); }}
</style></head><body>
<header><h1>Nezha robots</h1>
<p>Robots built from the Nezha brick, motors, 80 mm wheels and LEGO Technic parts. Click a picture for the 3D viewer.
{count} robots · built {date}.</p></header>
<main class="grid">
{cards}
</main></body></html>
"""

CARD = """<article class="card">
<a href="view/{slug}.html"><img src="img/{slug}.png" alt="{name}, isometric view"></a>
<div class="body"><h2>{name}</h2><p class="what">{what}</p>
<div class="size">{size}</div>
<div class="status{draft}">{status}</div>
<div class="src">{source}</div>
<div class="links"><a href="view/{slug}.html">3D viewer</a></div></div>
</article>"""


def main():
    want = set(sys.argv[1:])
    cards = []
    for r in ROBOTS:
        stl_dir = HERE / "stl" / r["slug"]
        if not want or r["slug"] in want:
            export(r, stl_dir)
            render(r, stl_dir, HERE / "img" / f"{r['slug']}.png")
            viewer(r, stl_dir, HERE / "view" / f"{r['slug']}.html")
        lo, hi = bounds(stl_dir, [c[0] for c in components(r)])
        size = " × ".join(f"{d:.0f}" for d in hi - lo) + " mm"
        print(f"{r['slug']}: {size}")
        cards.append(CARD.format(size=size, draft=" draft" if "DRAFT" in r["status"] else "", **r))
    (HERE / "index.html").write_text(SHEET.format(cards="\n".join(cards), count=len(ROBOTS),
                                                  date=datetime.date.today().isoformat()))
    print(f"wrote {HERE / 'index.html'}")


if __name__ == "__main__":
    main()
