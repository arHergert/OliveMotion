"""python -m motion <befehl>   (oder run.bat / run.sh)"""
import argparse, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from motion import core
def spot(pr, s):
    """'3@1.5' = Szene 3, Beat 1.5 | '4.2s' = Filmsekunde | '9' = Filmbeat"""
    if '@' in s: q, b = s.split('@'); c = pr.scene(q); g = c.start + (float(b[:-1]) / pr.spb if b.endswith('s') else float(b))
    else: g = float(s[:-1]) / pr.spb if s.endswith('s') else float(s)
    n = min(pr.frames - 1, round(g * pr.spb * pr.FPS))
    if '@' in s: n = max(c.a, min(c.z - 1, n))
    return next(c for c in pr.scenes if n < c.z), n
def main():
    for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8', errors='replace')
    a = argparse.ArgumentParser(prog='run', formatter_class=argparse.RawDescriptionHelpFormatter, description=__doc__); s = a.add_subparsers(dest='cmd', required=True)
    p = s.add_parser('new', help='neues Projekt aus der Vorlage'); p.add_argument('name')
    p = s.add_parser('list', help='Szenen und Cache-Stand'); p.add_argument('projekt')
    p = s.add_parser('render', help='Film rechnen (nur geaenderte Szenen)'); p.add_argument('projekt'); p.add_argument('--draft', action='store_true', help='halbe Aufloesung, schnell'); p.add_argument('--scene', help='nur diese Szenen, z. B. 3 oder 2,5')
    p = s.add_parser('review', help='Film rechnen und Review-Seite mit Notizfeldern bauen'); p.add_argument('projekt'); p.add_argument('--draft', action='store_true')
    p = s.add_parser('still', help='Einzelbilder: 3@1.5 (Szene@Beat), 4.2s, 9'); p.add_argument('projekt'); p.add_argument('wo', nargs='+'); p.add_argument('--draft', action='store_true')
    p = s.add_parser('sheet', help='Kontaktbogen zum Pruefen'); p.add_argument('projekt'); p.add_argument('--scene'); p.add_argument('-n', type=int, default=12)
    p = s.add_parser('rueckblick', help='letzten fertigen Film messen und pruefen'); p.add_argument('projekt')
    s.add_parser('doctor', help='Umgebung pruefen')
    o = a.parse_args()
    if o.cmd == 'doctor': from motion import doctor; return doctor.main()
    if o.cmd == 'new':
        if not re.fullmatch(r'[\w-]+', o.name): raise SystemExit('Name bitte nur aus Buchstaben, Ziffern, - und _')
        d = os.path.join(core.PROJEKTE, o.name)
        if os.path.exists(d): raise SystemExit(f'{d} gibt es schon')
        shutil.copytree(os.path.join(core.BEISPIELE, '_vorlage'), d, ignore=shutil.ignore_patterns('.cache', 'out', '__pycache__')); os.makedirs(os.path.join(d, 'assets'), exist_ok=True); return print(d)
    pr = core.Project(o.projekt); q = 'draft' if getattr(o, 'draft', False) else 'final'
    if o.cmd == 'list':
        print(f'{pr.name}: {pr.W}x{pr.H}, {pr.FPS} fps, {pr.BPM} bpm, {pr.beats:g} Beats = {pr.sec:.2f}s')
        for c in pr.scenes: print(f'  {c.i + 1} {c.name:<16} Beat {c.start:g}-{c.start + c.dur:g}  {c.a / pr.FPS:.2f}-{c.z / pr.FPS:.2f}s  ' + ' '.join(f'{k}:{"fertig" if os.path.exists(pr.file(c, k)) else "offen"}' for k in ('draft', 'final')))
        from motion import rueckblick; rueckblick.hinweis(pr)
    elif o.cmd == 'render':
        if o.scene: only = [pr.scene(x) for x in o.scene.split(',')]; f = core.render(pr, q, only); [print(f[c.name]) for c in only]
        else: core.film(pr, q)
    elif o.cmd == 'rueckblick': from motion import rueckblick; rueckblick.bericht(pr)
    elif o.cmd == 'review': from motion import review; review.build(pr, core.film(pr, q), q)
    elif o.cmd == 'still':
        r = core.stills(pr, [spot(pr, x) for x in o.wo], q, lambda c, n: pr.out('stills', f'{c.name}_{n:05d}.png')); print(*r, sep='\n')
    elif o.cmd == 'sheet':
        import cv2, numpy as np
        cs = [pr.scene(x) for x in o.scene.split(',')] if o.scene else pr.scenes; tot = sum(c.z - c.a for c in cs); al = [(c, n) for c in cs for n in range(c.a, c.z)]
        sp = [al[min(tot - 1, round((i + .5) * tot / o.n - .5))] for i in range(o.n)]; r = core.stills(pr, sp, 'draft', lambda c, n: pr.cache('sheet', f'{c.name}_{n:05d}.jpg')); im = []
        for f, (c, n) in zip(r, sp):
            x = cv2.imdecode(np.fromfile(f, np.uint8), 1); x = cv2.resize(x, (480, round(480 * pr.H / pr.W)), interpolation=cv2.INTER_AREA); b = n / pr.FPS / pr.spb - c.start
            lab = f'{c.i + 1}@{max(0, b):.2f}  {n / pr.FPS:.2f}s'; cv2.rectangle(x, (0, 0), (len(lab) * 9 + 8, 20), (0, 0, 0), -1); cv2.putText(x, lab, (4, 15), cv2.FONT_HERSHEY_SIMPLEX, .48, (255, 255, 255), 1, cv2.LINE_AA); im.append(x)
        while len(im) % 4: im.append(im[0] * 0)
        out = pr.out('sheet.jpg'); cv2.imencode('.jpg', np.vstack([np.hstack(im[i:i + 4]) for i in range(0, len(im), 4)]), [1, 88])[1].tofile(out); print(out)
if __name__ == '__main__': main()
