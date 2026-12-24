"""Rueckblick: misst jeden Lauf, prueft den fertigen Film und zeigt, ob die Auswertung noch offen ist.
verlauf.jsonl im Projekt sammelt die Messwerte, RUECKBLICK.md die Auswertung (Ueberschrift '## Lauf 3')."""
import hashlib, json, os, platform, re, subprocess, time
import numpy as np
from . import core
W, H = 160, 90
def verlauf(pr):
    try: return [json.loads(x) for x in open(os.path.join(pr.path, 'verlauf.jsonl'), encoding='utf-8') if x.strip()]
    except FileNotFoundError: return []
def fertige(v): return [x for x in v if x['q'] == 'final']
def offen(pr):
    """Nummer des letzten fertigen Laufs, wenn er in RUECKBLICK.md noch fehlt, sonst None"""
    n = len(fertige(verlauf(pr))); f = os.path.join(pr.path, 'RUECKBLICK.md'); t = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
    return n if n and not re.search(rf'^## Lauf {n}\b', t, re.M) else None
def hinweis(pr):
    n = offen(pr)
    if n: print(f'RUECKBLICK OFFEN: Lauf {n}. Jetzt "rueckblick {os.path.basename(pr.path)}" ausfuehren und nach Skill motion-video, Abschnitt "Rueckblick", auswerten.')
def nach_film(pr, q, out, files, ton, sek):
    """Von core.film nach jedem Film aufgerufen. Ein Fehler hier darf den Film nie verderben."""
    try:
        sig = hashlib.sha1(json.dumps([os.path.basename(f) for f in [*files, ton or '']]).encode()).hexdigest()[:12]; v = verlauf(pr)
        if not next((x['sig'] == sig for x in reversed(v) if x['q'] == q), False):        # derselbe Film noch einmal zaehlt nicht
            e = dict(zeit=time.strftime('%Y-%m-%d %H:%M'), q=q, film=os.path.basename(out), sig=sig, laenge=round(pr.sec, 2), sek=round(sek, 1), rechner=f'{platform.system()} {platform.machine()}, {core.cores()} Prozesse',
                     szenen=[dict(name=c.name, bilder=c.z - c.a, ms=None if c.cpu is None else round(c.cpu / (c.z - c.a) * 1000)) for c in pr.scenes])
            with open(os.path.join(pr.path, 'verlauf.jsonl'), 'a', encoding='utf-8', newline='\n') as f: f.write(json.dumps(e, ensure_ascii=False) + '\n')
        if q == 'final': hinweis(pr)
    except Exception as e: print(f'Rueckblick nicht aufgezeichnet: {type(e).__name__}: {e}')
def strecken(m, fps, ab):
    """Zusammenhaengende Stellen in einer Ja/Nein-Reihe, mindestens ab Sekunden lang -> [(Beginn, Dauer)]"""
    k = np.flatnonzero(np.diff(np.r_[0, np.asarray(m, np.int8), 0])); return [(a / fps, (z - a) / fps) for a, z in zip(k[::2], k[1::2]) if (z - a) / fps >= ab]
def pruefen(film, fps):
    r = subprocess.run([core.ffmpeg(), '-v', 'error', '-i', film, '-an', '-vf', f'scale={W}:{H}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True)
    f = np.frombuffer(r.stdout, np.uint8).reshape(-1, H, W, 3).astype(np.int16); d = np.array([np.abs(f[i + 1] - f[i]).mean() for i in range(len(f) - 1)])
    blitz = [i / fps for i in range(1, len(f) - 1) if min(d[i - 1], d[i]) > 6 and np.abs(f[i + 1] - f[i - 1]).mean() < .3 * min(d[i - 1], d[i])]
    leer = strecken([x.reshape(-1, 3).std(0).max() < 1.5 for x in f], fps, .3); steht = strecken(d < .02, fps, 2)
    t = subprocess.run([core.ffmpeg(), '-hide_banner', '-i', film, '-vn', '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    return dict(bilder=len(f), blitz=blitz, leer=leer, steht=steht, ton={k: float(x) for k, x in re.findall(r'(mean|max)_volume: (-?[\d.]+) dB', t)})
def bericht(pr):
    v = verlauf(pr); fi = fertige(v)
    if not fi: raise SystemExit('Noch kein fertiger Film aufgezeichnet. Erst "render" ohne --draft.')
    e, alt = fi[-1], fi[-2] if len(fi) > 1 else None; i = v.index(e); j = v.index(alt) if alt else -1
    print(f'Lauf {len(fi)}: {e["film"]}, {e["zeit"]}, {e["laenge"]} s Film in {e["sek"]} s, {e["rechner"]}')
    print(f'Entwuerfe davor: {sum(x["q"] == "draft" for x in v[j + 1:i])}')
    vor = {}
    for x in fi[:-1]:
        if x['rechner'] == e['rechner']: vor.update({s['name']: s['ms'] for s in x['szenen'] if s['ms']})
    print('\nTempo (ms Rechenzeit je Bild):')
    for s in e['szenen']: print(f'  {s["name"]:<18}' + ('unveraendert' if s['ms'] is None else f'{s["ms"]:>5}' + (f'  vorher {vor[s["name"]]}' if s['name'] in vor else '') + ('  LANGSAM' if s['ms'] > 1000 else '')))
    f = pr.out(e['film'])
    if not os.path.exists(f): print(f'\nFilm fehlt, Bildpruefung entfaellt: {f}')
    else:
        p = pruefen(f, pr.FPS); ort = lambda t: next((f'{c.name} bei {t - c.a / pr.FPS:.2f}s' for c in pr.scenes if t < c.z / pr.FPS), 'Ende'); li = lambda l: ', '.join(f'{ort(t)} ({d:.1f}s)' for t, d in l) or 'keine'
        print(f'\nFilm:\n  Bilder: {p["bilder"]}' + ('' if p['bilder'] == pr.frames else f'  ABWEICHUNG, erwartet {pr.frames}'))
        print('  Einzelne Fehlbilder: ' + (', '.join(map(ort, p['blitz'][:10])) or 'keine')); print('  Leere Flaeche ab 0,3 s: ' + li(p['leer'])); print('  Stillstand ab 2 s: ' + li(p['steht']))
        print('  Ton: ' + (f'Mittel {p["ton"]["mean"]} dB, Spitze {p["ton"]["max"]} dB' + ('  UEBERSTEUERT' if p['ton']['max'] >= 0 else '') if len(p['ton']) == 2 else 'keiner'))
    print(); hinweis(pr) if offen(pr) else print(f'Lauf {len(fi)} ist ausgewertet.')
