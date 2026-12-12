# Nezha robots

Three robots built from the Elecfreaks Nezha brick, Nezha motors, 80 mm wheel hubs and
LEGO Technic parts. All are first drafts (2026-12-11) from photos of real robots.

| Robot | File | What |
|---|---|---|
| Classic | `robots/classic.scad` | Two 11 × 19 plates with the motors between them, the brick over the wheels, reflectance sensor in front, the EV3 ball caster on a printed caster drop plate ahead of it |
| Gripper | `robots/gripper.scad` | The same chassis with the 9 g servo gripper (ring jaws) on the front |
| Portal | `robots/portal.scad` | A student design: two panels, the brick under two printed U supports, cube-paddle gripper, caster at the back |

## Files

| Path | What |
|---|---|
| `robots/lib.scad` | Places every part in robot coordinates: plates, motors, wheels, brick, sensors, caster, pins |
| `robots/*.scad` | One robot each; `show="<component>"` draws one component, `show="all"` the robot |
| `lib/` | LEGO and plate modules (`lego.scad`, `robot_plate.scad`, `reflectance_sensor.scad`, `caster_post.scad`, `caster_drop_plate.scad`) and the libraries they use |
| `parts/<part>/` | Part meshes, in each part's own coordinates: `nezha_brick`, `nezha_motor`, `wheel_hub_80mm`, `reflectance_sensor`, `colour_sensor` |
| `parts/two_plate/`, `parts/two_plate_cube/` | The gripper's pieces (ring jaws, cube paddles), already placed |
| `build.py` | Exports `stl/<robot>/`, renders `img/<robot>.png`, packs `view/<robot>.html`, writes `index.html` |

Robot coordinates: x across (0 on the plates' centre column), y back from the plates'
front edge, z up from the bottom of the bottom plate; the ground is at z = −24.6. LEGO holes
are on the 8 mm grid.

## Making a variant

Copy a robot file, change its layout (rows, turns, which plate is cut), and add an entry
to `ROBOTS` in `build.py` with its components' colours. Then `uv run design/nezha/build.py <slug>`.

The part meshes in `parts/` are generated in the CAD repo (`nezha_parts/build.py`, and
`gripper/two_plate.scad` for the gripper pieces). To change a part, change it there and
copy its STLs here.
