"""Projekt laden, Bilder rechnen, Szenen zwischenspeichern, Film zusammensetzen."""
import ast, hashlib, importlib, json, math, multiprocessing as mp, os, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
# Eigene Projekte liegen neben dem Repository, Showreel und Vorlage darin
PROJEKTE = os.path.abspath(os.environ.get('OLIVEMOTION_PROJEKTE') or os.path.join(os.path.dirname(ROOT), 'OliveMotion-Projekte')); BEISPIELE = os.path.join(ROOT, 'beispiele')
def projekt_pfad(p):
    return os.path.abspath(next((d for d in (os.path.join(PROJEKTE, p), os.path.join(BEISPIELE, p), p) if os.path.isfile(os.path.join(d, 'project.py'))), os.path.join(PROJEKTE, p)))
CORE = ['core.py', 'ease.py', 'draw.py']
def ffmpeg():
    p = shutil.which('ffmpeg')
    if p: return p
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

class Scene: pass
class Project:
    def __init__(s, path):
        path = projekt_pfad(path)
        if not os.path.isfile(os.path.join(path, 'project.py')): raise SystemExit(f'Kein Projekt: {path}')
        from . import draw
        s.path = draw.PROJECT[0] = path
        if path not in sys.path: sys.path.insert(0, path)
        m = importlib.import_module('project'); s.name = os.path.basename(path); s.W, s.H, s.FPS, s.BPM = m.W, m.H, m.FPS, m.BPM; s.spb = 60 / s.BPM
        s.overlay, s.audio = getattr(m, 'OVERLAY', None), getattr(m, 'AUDIO', None); s.scenes = []; b = 0.
        fr = lambda x: math.ceil(round(x * s.spb * s.FPS, 6))
        for i, (n, d) in enumerate(m.SCENES): c = Scene(); c.i, c.name, c.start, c.dur, c.a, c.z = i, n, b, d, fr(b), fr(b + d); b += d; s.scenes.append(c)
        s.beats = b; s.frames = s.scenes[-1].z; s.sec = s.frames / s.FPS
    def out(s, *p): d = os.path.join(s.path, 'out', *p); os.makedirs(os.path.dirname(d), exist_ok=True); return d
    def cache(s, *p): d = os.path.join(s.path, '.cache', *p); os.makedirs(os.path.dirname(d), exist_ok=True); return d
    def scene(s, q):
        for c in s.scenes:
            if q == c.name or q == str(c.i + 1) or c.name.startswith(q + '_'): return c
        raise SystemExit(f'Szene "{q}" gibt es nicht. Vorhanden: ' + ', '.join(f'{c.i + 1}={c.name}' for c in s.scenes))
    # ---- welche Dateien bestimmen das Ergebnis eines Moduls?
    def deps(s, file, seen=None):
        seen = {} if seen is None else seen; file = os.path.normpath(file)
        if file in seen or not os.path.isfile(file): return seen
        raw = open(file, 'rb').read(); seen[file] = hashlib.sha1(raw.replace(b'\r\n', b'\n') if file.endswith(('.py', '.c', '.glsl')) else raw).hexdigest()
        if not file.endswith('.py'): return seen
        inside = os.path.dirname(file) == HERE; t = ast.parse(raw); mods = set()
        for n in ast.walk(t):
            if isinstance(n, ast.Import): mods |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                base = ('motion.' if n.level and inside else '') + (n.module or ''); base = base.rstrip('.'); mods.add(base); mods |= {f'{base}.{a.name}' for a in n.names}
            elif isinstance(n, ast.Constant) and isinstance(n.value, str) and 2 < len(n.value) < 200 and '\n' not in n.value:
                if inside:
                    if n.value.endswith(('.c', '.glsl')): s.deps(os.path.join(HERE, n.value), seen)
                    continue
                for d in ('assets', 'assets/fonts', '', os.path.join(ROOT, 'fonts')):
                    for e in ('', '.ttf', '.otf'): s.deps(os.path.join(s.path, d, n.value + e), seen)
        for m in mods:
            for root in (s.path, ROOT):
                f = os.path.join(root, *m.split('.')) + '.py'
                if os.path.isfile(f) and os.path.basename(f) not in ('project.py', '__main__.py', 'review.py', 'rueckblick.py') + (('synth.py',) if inside else ()): s.deps(f, seen)
        return seen
    def key(s, c, q):
        d = s.deps(os.path.join(s.path, 'scenes', c.name + '.py')); c.gpu = os.path.join(HERE, 'gl.py') in d
        for f in CORE: s.deps(os.path.join(HERE, f), d)
        v = [q, s.W, s.H, s.FPS, s.BPM, c.dur, c.z - c.a, round((c.a / s.FPS - c.start * s.spb) * 1e6), sorted((os.path.basename(k), h) for k, h in d.items())]
        if c.gpu:
            from . import gl
            v.append(gl.renderer() if gl.hardware() else 'cpu')
        if s.overlay: v += [c.start, sorted((os.path.basename(k), h) for k, h in s.deps(os.path.join(s.path, s.overlay + '.py')).items())]
        return hashlib.sha1(json.dumps(v).encode()).hexdigest()[:12]
    def file(s, c, q): return s.cache(q, f'{c.name}-{s.key(c, q)}.mp4')

QUALITY = {'final': (1.0, 16, ['-preset', 'veryfast', '-crf', '12']), 'draft': (.5, 5, ['-preset', 'ultrafast', '-crf', '20'])}
class Shot:
    """Kontext S einer Szene: b/t lokaler Beat/Sekunde, u Fortschritt 0..1, dur, g Beat ab Filmanfang, w/h Ausgabepixel, px Massstab, final"""
    def __init__(s, pr, c, q):
        k, s.sub, _ = QUALITY[q]; s.final = q == 'final'; s.W, s.H, s.fps, s.spb, s.dur, s.scene, s.pr = pr.W, pr.H, pr.FPS, pr.spb, c.dur, c, pr
        s.w, s.h = round(pr.W * k / 2) * 2, round(pr.H * k / 2) * 2; s.px = s.w / pr.W
    def seek(s, frame): s.frame = frame - s.scene.a; s.t = frame / s.fps - s.scene.start * s.spb; s.b = max(0, s.t / s.spb); s.u = min(1, s.b / s.dur); s.g = frame / s.fps / s.spb
    def shutter(s, f): return max(0, min(s.dur - 1e-4, (s.t + f * .5 / s.fps) / s.spb))   # f 0..1 im 180-Grad-Shutter

class Painter:
    # Puffer in BGRA: nur dafuer hat Skia auf der CPU schnelle Wege, Bilder zeichnen in RGBA dauert rund 40-mal so lange
    def __init__(s, pr, c, q):
        import skia, cv2
        from . import kernels as K
        cv2.setNumThreads(1); s.S = S = Shot(pr, c, q); s.K = K; s.m = importlib.import_module('scenes.' + c.name); s.ov = importlib.import_module(pr.overlay) if pr.overlay else None
        s.buf = np.zeros((S.h, S.w, 4), np.uint8); s.sf = skia.Surface(s.buf, colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType); s.cv = s.sf.getCanvas(); s.acc = np.zeros((S.h, S.w, 4), np.uint16); s.keep = np.zeros_like(s.buf)
    def sub(s, fn, *a):
        c = s.cv; n = c.save(); c.scale(s.S.px, s.S.px)
        try: fn(c, *a)
        finally: c.restoreToCount(n)
        s.sf.flushAndSubmit()
    def frame(s, n):
        S, K = s.S, s.K; S.seek(n)
        if hasattr(s.m, 'frame'): s.buf[:, :, :3] = np.clip(s.m.frame(S) + .5, 0, 255).astype(np.uint8)[:, :, ::-1]; s.buf[:, :, 3] = 255
        else:
            k = getattr(s.m, 'BLUR', S.sub) if S.final else S.sub; order = [0, k - 1, k // 2] + [i for i in range(1, k - 1) if i != k // 2]; s.acc[:] = 0
            for j, i in enumerate(order[:k]):                # erst Anfang, Ende, Mitte: steht das Bild, reicht eins
                s.sub(s.m.draw, S.shutter(i / k), S)
                if j == 0: s.keep[:] = s.buf
                elif j == 1: still = np.array_equal(s.keep, s.buf)
                elif j == 2 and still and np.array_equal(s.keep, s.buf): break
                if j == 1: K.acc_add(s.keep, s.acc)
                if j: K.acc_add(s.buf, s.acc)
            else:
                if k > 1: K.acc_div(s.acc, s.buf, k)
            s.buf[:, :, 3] = 255
        if s.ov: s.sub(s.ov.draw, S.g)
        return s.buf

_P = {}
def painter(path, i, q):
    if (i, q) not in _P: pr = Project(path); _P[i, q] = Painter(pr, pr.scenes[i], q)
    return _P[i, q]
def encoder(S, q, out): return subprocess.Popen([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{S.w}x{S.h}', '-r', str(S.fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:v', 'libx264', *QUALITY[q][2], '-threads', '1', '-video_track_timescale', '15360', out], stdin=subprocess.PIPE)
def chunk(path, i, q, a, z, out, threads):
    from . import kernels as K
    K.THREADS[0] = threads; p = painter(path, i, q); ff = encoder(p.S, q, out); t = time.time()
    try:
        for n in range(a, z): ff.stdin.write(memoryview(p.frame(n)))
    finally: ff.stdin.close()
    if ff.wait(): raise RuntimeError('ffmpeg fehlgeschlagen: ' + out)
    return time.time() - t
def one(path, i, q, n, out, threads=1):
    import cv2
    from . import kernels as K
    K.THREADS[0] = threads; cv2.imencode('.png' if out.endswith('.png') else '.jpg', cv2.cvtColor(painter(path, i, q).frame(n), cv2.COLOR_BGRA2BGR))[1].tofile(out); return out

def cores(): return max(1, int(os.environ.get('MOTION_WORKERS', 0)) or min(60, (os.cpu_count() or 2) - (1 if (os.cpu_count() or 2) > 2 else 0)))
class Pools:
    """CPU-Szenen auf alle Kerne, Grafikkarten-Szenen in zwei eigene Prozesse"""
    def __init__(s):
        from . import kernels
        kernels.lib(); s.c, s.p = mp.get_context('spawn'), {}
    def get(s, gpu):
        from . import gl
        g = gpu and gl.hardware()
        if g not in s.p: s.p[g] = ProcessPoolExecutor(2 if g else cores(), s.c)
        return s.p[g], (max(2, cores() // 2) if g else 1), (2 if g else cores())
    def close(s):
        for p in s.p.values(): p.shutdown(cancel_futures=True)
def concat(files, out, extra=(), maps=()):
    l = out + '.txt'; open(l, 'w', encoding='utf-8').write(''.join("file '%s'\n" % f.replace('\\', '/').replace("'", "'\\''") for f in files))
    tmp = out + '.tmp.mp4'; subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', l, *extra, '-c:v', 'copy', *maps, '-movflags', '+faststart', tmp], check=True); os.replace(tmp, out); os.remove(l)
def brief(pr, e):
    """Fehler aus einem Render-Prozess auf die Zeilen des Projekts kuerzen"""
    l = str(e.__cause__ or '').splitlines(); own = [i for i, x in enumerate(l) if x.strip().startswith('File "') and pr.path in x]
    return '\n'.join([f'{l[i].strip()}\n      {l[i + 1].strip()}' for i in own[-3:]] + [f'{type(e).__name__}: {e}'])
def render(pr, q='final', only=None):
    """Rechnet nur, was sich geaendert hat. Liefert je Szene die fertige Datei."""
    t0 = time.time(); todo, files, bad = [], {}, {}
    for c in pr.scenes:
        f = files[c.name] = pr.file(c, q); c.cpu = None
        if only and c not in only: continue
        if os.path.exists(f): os.utime(f); print(f'  {c.i + 1} {c.name:<16} unveraendert')
        else: todo.append((c, f))
    if todo:
        P, jobs = Pools(), {}
        try:
            for c, f in sorted(todo, key=lambda x: not x[0].gpu):
                ex, th, n = P.get(c.gpu); tot = c.z - c.a; k = min(max(1, tot // 6), n * (1 if len(todo) >= n else 2)); e = [c.a + round(tot * j / k) for j in range(k + 1)]; c.parts = [f'{f[:-4]}.{j}.mp4' for j in range(k)]; c.left = k; c.cpu = 0
                for j in range(k): jobs[ex.submit(chunk, pr.path, c.i, q, e[j], e[j + 1], c.parts[j], th)] = (c, f)
            for r in as_completed(jobs):
                c, f = jobs[r]; c.left -= 1
                try: c.cpu += r.result()
                except Exception as e: bad.setdefault(c.name, brief(pr, e))
                if c.name in bad: continue
                if not c.left:
                    concat(c.parts, f); [os.remove(x) for x in c.parts]; print(f'  {c.i + 1} {c.name:<16} fertig nach {time.time() - t0:5.1f}s  ({c.z - c.a} Bilder, {c.cpu / (c.z - c.a) * 1000:.0f} ms/Bild)', flush=True)
                    old = sorted((x for x in os.scandir(os.path.dirname(f)) if x.name.startswith(c.name + '-')), key=lambda x: -x.stat().st_mtime)[6:]; [os.remove(x.path) for x in old]
        finally:
            P.close(); [os.remove(x) for c, _ in todo for x in getattr(c, 'parts', ()) if os.path.exists(x)]
    if bad: raise SystemExit('\n'.join(f'FEHLER in {n}:\n{m}' for n, m in bad.items()))
    return files
def audio(pr):
    if not pr.audio: return None
    src = os.path.join(pr.path, pr.audio + '.py'); d = pr.deps(src); pr.deps(os.path.join(HERE, 'synth.py'), d)
    st = {c.name: c.start for c in pr.scenes}; k = hashlib.sha1(json.dumps([pr.BPM, pr.frames, pr.FPS, st, sorted(d.values())]).encode()).hexdigest()[:12]; f = pr.cache('audio', k + '.wav')
    if not os.path.exists(f):
        from .synth import Mix
        M = Mix(pr.sec, pr.BPM, st); importlib.import_module(pr.audio).build(M); M.master(f + '.tmp'); os.replace(f + '.tmp', f)
    return f
def film(pr, q='final'):
    from . import rueckblick
    t = time.time(); files = render(pr, q); w = audio(pr); out = pr.out(pr.name + ('' if q == 'final' else '-entwurf') + '.mp4')
    concat([files[c.name] for c in pr.scenes], out, ['-i', w] if w else [], ['-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '256k', '-t', f'{pr.sec:.6f}'] if w else [])
    print(f'{out}  ({pr.sec:.1f}s Film, {time.time() - t:.1f}s gebraucht)'); rueckblick.nach_film(pr, q, out, [files[c.name] for c in pr.scenes], w, time.time() - t); return out
def stills(pr, spots, q='final', dest=None):
    """spots: [(Szene, Bildnummer)] -> Bilddateien"""
    P = Pools(); r = []
    try:
        for c, n in spots: pr.key(c, q); ex, th, _ = P.get(c.gpu); r.append(ex.submit(one, pr.path, c.i, q, n, dest(c, n), th))
        for x, (c, _) in zip(r, spots):
            if x.exception(): raise SystemExit(f'FEHLER in {c.name}:\n' + brief(pr, x.exception()))
        return [x.result() for x in r]
    finally: P.close()
