# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pyyaml", "pillow", "trimesh"]
# ///
"""Build the files behind the course site's Robots section (site/content/robots/).

    uv run design/site/build.py [SLUG ...]

Every robot and every part is one page, site/content/robots/<file>.md. Its front matter
says what to show (README.md has the fields). For each page this script writes, into
site/static/robots/<slug>/ (committed: the Pages build only runs Hugo)

  model.js     the packed model, for the page's turntable and the full viewer
  viewer.html  the full 3D viewer (design/viewer/template.html)
  iso.webp     the picture on the cards, drawn in headless Chrome
  files/       a part's STL downloads, each with a small picture, and <slug>.zip of them all

and site/data/robots/<slug>.json (sizes and file sizes) for the templates.

It reads the STLs the robot builds made (design/nezha/stl/, design/cutebot/stl/; not in git:
run design/nezha/build.py and design/cutebot/build.py first) and the part meshes in
design/*/parts/. Pictures are cached in design/site/.cache.
"""
import base64, hashlib, importlib.util, io, json, os, re, shutil, struct, subprocess, sys, tempfile, zipfile
import concurrent.futures as cf
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parent
REPO = DESIGN.parent
SITE = REPO / 'site'
CONTENT, STATIC, DATA = SITE / 'content/robots', SITE / 'static/robots', SITE / 'data/robots'
CACHE = HERE / '.cache'
CHROME = os.environ.get('CHROME', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
ISO = [-1.0, -1.55, 1.05]
SITE_URL = 'https://league-curriculum.github.io/Microbit-Competitive-Robotics/robots/'


def die(msg):
    sys.exit(f'build: {msg}')


# ---------- meshes ----------
def read_stl(path):
    path = DESIGN / path
    if not path.exists():
        die(f'missing {path} (run the robot builds first: design/README.md)')
    b = path.read_bytes()
    if len(b) >= 84 and len(b) == 84 + 50 * struct.unpack('<I', b[80:84])[0]:
        rec = np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
        return np.frombuffer(b, dtype=rec, offset=84)['v'].astype(np.float64)
    v = re.findall(rb'vertex\s+(\S+)\s+(\S+)\s+(\S+)', b)
    if not v:
        die(f'{path}: no triangles')
    return np.array(v, dtype=np.float64).reshape(-1, 3, 3)


def read_all(paths):
    paths = [paths] if isinstance(paths, str) else paths
    return np.concatenate([read_stl(p) for p in paths])


def stl_bytes(t, title):
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rec = np.zeros(len(t), dtype=[('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')])
    rec['n'], rec['v'] = n, t
    return f'{title}, millimetres'.encode()[:80].ljust(80) + struct.pack('<I', len(t)) + rec.tobytes()


def on_bed(t):
    """Centred on x and y, standing on z = 0: how a download opens in a slicer."""
    v = t.reshape(-1, 3)
    lo, hi = v.min(0), v.max(0)
    return t - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])


def size_text(t):
    d = np.ptp(t.reshape(-1, 3), axis=0)
    return ' × '.join(f'{x:.1f}'.removesuffix('.0') for x in d)


# ---------- the packed model (as design/viewer/pack.py) ----------
def b64(b):
    s = base64.b64encode(b).decode()
    return ' '.join(s[i:i + 16] for i in range(0, len(s), 16))   # atob skips the spaces


def pack(meshes):
    big = max(np.abs(t).max() for t in meshes.values())
    q = 0.004 if big < 131 else 0.01 if big < 327 else 0.02
    out = {}
    for name, t in meshes.items():
        uniq, inv = np.unique(np.round(t.reshape(-1, 3) / q).astype(np.int32), axis=0, return_inverse=True)
        idx = inv.reshape(-1).astype('<u2' if len(uniq) < 65536 else '<u4')
        out[name] = {'p': b64(uniq.astype('<i2').tobytes()), 'i': b64(idx.tobytes()), 'w': idx.itemsize}
    return q, out


def model_js(title, sub, groups, meshes, iso, axes=(), ends=('Left', 'Right')):
    """groups: [{'name', 'items': [{'id', 'label', 'note', 'mode'?, 'move'?, 'meshes': [[mesh, colour]]}]}]."""
    shown = [m for g in groups for it in g['items'] if it.get('mode') != 'off' for m, _ in it['meshes']]
    allv = np.concatenate([meshes[m].reshape(-1, 3) for m in shown])
    lo, hi = allv.min(0), allv.max(0)
    view = {'target': ((lo + hi) / 2).round(2).tolist(), 'lo': lo.round(2).tolist(), 'hi': hi.round(2).tolist(),
            'dist': round(2.0 * float(np.linalg.norm(hi - lo)), 1), 'axes': list(axes), 'ends': list(ends),
            'variant': '', 'title': title, 'sub': sub, 'iso': iso,
            'dims': f'{size_text(allv)} mm outside (x × y × z)', 'groups': groups}
    q, packed = pack(meshes)
    return (f'const MESH_Q={q:g};const VIEW={json.dumps(view, ensure_ascii=False)};'
            f'const MESHES={json.dumps(packed, separators=(",", ":"))};'), size_text(allv)


def viewer_page(title):
    """The Robot Garage viewer, loading this site's copy of three.js and the page's model.js."""
    page = (DESIGN / 'viewer/template.html').read_text()
    swaps = [
        (r'<script src="https://cdn[^"]*three\.min\.js">', '<script src="../../vendor/three-0.147.0.min.js">'),
        (r'<script src="https://cdn[^"]*OrbitControls\.js">', '<script src="../../vendor/OrbitControls-0.147.0.js">'),
        (r'<script>/\*DATA\*/</script>', '<script src="model.js"></script>'),
        (r'<a href="\./">All views</a>', '<a href="./" target="_top">Back to the page</a>'),
        (r'iso:   \[[^\]]*\]', 'iso: VIEW.iso'),
        (r'/\*TITLE\*/', title),
        (r'\n<!-- The Robot Garage 3D viewer.*?-->', ''),
    ]
    for pat, new in swaps:
        page, n = re.subn(pat, lambda _: new, page, flags=re.S)
        if not n:
            die(f'design/viewer/template.html changed: {pat!r} not found')
    return page


# ---------- pictures ----------
STILL = """<!doctype html><meta charset="utf-8">
<style>html, body { margin: 0; height: 100%; background: transparent; } canvas { display: block; }</style>
<canvas id="c"></canvas>
<script src="@STATIC@/vendor/three-0.147.0.min.js"></script>
<script src="model.js"></script>
<script src="@STATIC@/js/scene.js"></script>
<script>
  window.STILL = true;
  const [W, H] = location.hash.slice(1).split(',').map(Number), c = document.getElementById('c');
  c.style.width = W + 'px'; c.style.height = H + 'px';
  const s = partScene(c);
  s.renderer.setPixelRatio(devicePixelRatio);
  s.size(W, H); s.stillView(); s.draw();
</script>
"""


def picture(js, out, w=880, h=660):
    """Draw a model.js with headless Chrome (scene.js, as the turntable does); cached on what it draws."""
    scene = (SITE / 'static/js/scene.js').read_text()
    cached = CACHE / 'pic' / (hashlib.sha256(f'{w}x{h}{STILL}{scene}{js}'.encode()).hexdigest()[:20] + '.webp')
    if not cached.exists():
        cached.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
            t = Path(t)
            (t / 'model.js').write_text(js)
            (t / 'still.html').write_text(STILL.replace('@STATIC@', (SITE / 'static').as_uri()))
            W = max(w, 640)   # Chrome crops the picture below about 500 wide
            subprocess.run([CHROME, '--headless=new', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                            '--allow-file-access-from-files', '--hide-scrollbars', '--no-first-run', f'--user-data-dir={t}/profile',
                            '--default-background-color=00000000', '--force-device-scale-factor=2', '--virtual-time-budget=20000',
                            f'--window-size={W},{W * h // w}', f'--screenshot={t}/shot.png',
                            (t / 'still.html').as_uri() + f'#{W},{W * h // w}'], capture_output=True, timeout=240)
            if not (t / 'shot.png').exists():
                die(f'Chrome drew no picture for {out}')
            im = Image.open(t / 'shot.png').convert('RGBA')
            if im.getchannel('A').getextrema()[1] == 0:
                die(f'the picture for {out} is empty')
            im.resize((w, h), Image.LANCZOS).save(cached, quality=86, method=6)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(cached, out)


# ---------- robots: the components the robot builds export ----------
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def robot_groups(ref):
    """'nezha/<slug>' or 'cutebot/<slug>': the viewer groups and the STL path of each mesh."""
    family, slug = ref.split('/')
    files, groups = {}, []
    if family == 'nezha':
        r = next(r for r in load(DESIGN / 'nezha/build.py', 'nezha_build').ROBOTS if r['slug'] == slug)
        for g, cs in r['groups']:
            items = []
            for n, colour, label, note in cs:
                files[n] = f'nezha/stl/{slug}/{n}.stl'
                items.append({'id': n, 'label': label, 'note': note, 'meshes': [[n, colour]]})
            groups.append({'name': g, 'items': items})
        return groups, files, r['axes']
    if family == 'cutebot':
        mod = load(DESIGN / 'cutebot/build.py', 'cutebot_build')
        R = mod.ROBOTS[slug]
        cols = mod.colours(R['scad'])
        for g, its in R['groups'].items():
            items = []
            for parts, label, note, move in its:
                parts = [parts] if isinstance(parts, str) else parts
                for p in parts:
                    files[p] = f'cutebot/stl/{slug}/{p}.stl'
                it = {'id': parts[0], 'label': label, 'note': note, 'meshes': [[p, cols[p]] for p in parts]}
                if move:
                    it['move'] = move
                items.append(it)
            groups.append({'name': g, 'items': items})
        axes = [['x', "across; +x the robot's right"], ['y', 'along; +y forward, the micro:bit end'],
                ['z', 'up; 0 the ground']]
        return groups, files, axes
    die(f'unknown robot {ref}')


def pick(groups, only, drop):
    """A part cut out of a robot: keep the meshes in `only` (all when None), less those in `drop`."""
    out = []
    for g in groups:
        items = []
        for it in g['items']:
            ms = [m for m in it['meshes'] if (only is None or m[0] in only) and m[0] not in drop]
            if ms:
                items.append({**it, 'meshes': ms})
        if items:
            out.append({**g, 'items': items})
    return out


def part_groups(pieces):
    """A part's `model.pieces`: each piece one item, grouped by `group`."""
    files, groups = {}, {}
    for i, p in enumerate(pieces):
        pid = p.get('id', f'piece{i}')
        files[pid] = p['stl']
        item = {'id': pid, 'label': p.get('label', pid), 'note': p.get('note', ''), 'meshes': [[pid, p['color']]]}
        for k in ('mode', 'move'):
            if k in p:
                item[k] = p[k]
        groups.setdefault(p.get('group', 'Part'), []).append(item)
    return [{'name': n, 'items': i} for n, i in groups.items()], files


# ---------- a page ----------
def front_matter(path):
    m = re.match(r'---\n(.*?)\n---\n', path.read_text(), re.S)
    return yaml.safe_load(m.group(1)) if m else die(f'{path}: no front matter')


LICENSE = """{title}
{url}

Models made for the League's Competitive Robotics class, from measurements and
photos of the real thing. They are close, not exact: check a fit before you print
a lot of anything.

{notes}
"""


def build_page(path):
    fm = front_matter(path)
    slug = fm.get('slug', path.stem)
    model = fm.get('model', {})
    iso = model.get('iso', ISO)
    if 'robot' in model:
        groups, files, axes = robot_groups(model['robot'])
        groups = pick(groups, model.get('only'), model.get('except', []))
        files = {m: files[m] for g in groups for it in g['items'] for m, _ in it['meshes']}
    else:
        groups, files = part_groups(model['pieces'])
        axes = model.get('axes', [])
    meshes = {k: read_stl(f) for k, f in files.items()}
    out = STATIC / slug
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    js, size = model_js(fm['title'], fm.get('description', ''), groups, meshes, iso, axes)
    (out / 'model.js').write_text(js)
    (out / 'viewer.html').write_text(viewer_page(fm['title']))
    picture(js, out / 'iso.webp')
    data = {'size': fm.get('size') or size, 'model_bytes': (out / 'model.js').stat().st_size, 'files': []}

    if fm.get('downloads'):
        (out / 'files').mkdir()
        zpath = out / f'{slug}.zip'
        with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
            for d in fm['downloads']:
                t = on_bed(read_all(d['stl']))
                b = stl_bytes(t, d['title'])
                (out / 'files' / f"{d['name']}.stl").write_bytes(b)
                z.writestr(f"{slug}/{d['name']}.stl", b)
                one = [{'name': '', 'items': [{'id': 'p', 'label': '', 'meshes': [['p', d.get('color', '#e8c547')]]}]}]
                pjs, _ = model_js('', '', one, {'p': t}, d.get('iso', iso))
                picture(pjs, out / 'files' / f"{d['name']}.webp", 320, 240)
                data['files'].append({'name': d['name'], 'size': size_text(t), 'bytes': len(b)})
            z.writestr(f'{slug}/README.txt', LICENSE.format(title=fm['title'], url=SITE_URL + slug + '/',
                                                             notes=fm.get('license', '')).strip() + '\n')
        data['zip_bytes'] = zpath.stat().st_size
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / f'{slug}.json').write_text(json.dumps(data) + '\n')
    total = sum(f.stat().st_size for f in out.rglob('*') if f.is_file())
    print(f'{slug}: {data["size"]} mm, {len(meshes)} meshes, {len(data["files"])} files, {total / 1e6:.1f} MB')
    return slug


def main():
    want = set(sys.argv[1:])
    paths = sorted(p for p in CONTENT.glob('*.md') if p.stem != '_index')
    if want:
        paths = [p for p in paths if front_matter(p).get('slug', p.stem) in want]
    else:
        shutil.rmtree(STATIC, ignore_errors=True)
        shutil.rmtree(DATA, ignore_errors=True)
    with cf.ThreadPoolExecutor(6) as ex:
        for f in [ex.submit(build_page, p) for p in paths]:
            f.result()
    total = sum(f.stat().st_size for f in STATIC.rglob('*') if f.is_file())
    print(f'site/static/robots: {total / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
