"""Review-Seite: jede Szene als Schleife mit Ton, Notizen mit Zeitstempel, ein Knopf kopiert alles fuer Claude."""
import base64, html, json, os, subprocess, time
from . import core
MARKE = os.path.join(core.ROOT, 'marke')
def marke(n): return open(os.path.join(MARKE, n), encoding='utf-8').read()
def uri(n): return 'data:image/svg+xml;base64,' + base64.b64encode(marke(n).encode()).decode()
PAGE = '''<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>@N@ · OliveMotion</title><link rel="icon" href="@LOGO@"><style>
:root{color-scheme:light dark;--b:light-dark(#fff,#000);--h:light-dark(#ffffffd9,#000000d0);--f:light-dark(#1d1d1f,#f5f5f7);--m:light-dark(#6e6e73,#a1a1a6);--k:light-dark(#f5f5f7,#1c1c1e);--k2:light-dark(#e8e8ed,#2c2c2e);--a:light-dark(#5c6a22,#b4c465);--at:light-dark(#fff,#1d1d1f)}
*{box-sizing:border-box}html{scroll-padding-top:76px}body{margin:0;background:var(--b);color:var(--f);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI Variable Text","Segoe UI",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
header{position:sticky;top:0;z-index:1;background:var(--h);-webkit-backdrop-filter:saturate(180%) blur(20px);backdrop-filter:saturate(180%) blur(20px)}.n{max-width:1328px;margin:auto;padding:10px 24px;display:flex;gap:8px 14px;align-items:center;flex-wrap:wrap}
.w{display:flex;align-items:center;gap:9px;margin-right:auto;font-weight:600}.w img{width:26px;height:26px;display:block}
main{max-width:1328px;margin:auto;padding:0 24px 120px;display:grid;gap:88px}h1{font-size:clamp(32px,5vw,56px);font-weight:600;letter-spacing:-.022em;line-height:1.08;margin:72px 0 -32px;overflow-wrap:anywhere}h2{font-size:24px;font-weight:600;letter-spacing:-.012em;line-height:1.2;margin:0;overflow-wrap:anywhere}
section{display:grid;grid-template-columns:minmax(0,2.1fr) minmax(260px,1fr);gap:32px}video{width:100%;max-height:75vh;background:var(--k);border-radius:12px;display:block;box-shadow:0 0 0 1px var(--k2)}.r{display:flex;flex-direction:column;gap:6px;min-width:0}small{font-size:14px;color:var(--m)}
textarea{flex:1;min-height:130px;width:100%;margin:12px 0 8px;font:inherit;padding:14px 16px;border:0;border-radius:12px;background:var(--k);color:inherit;resize:vertical}textarea::placeholder{color:var(--m);opacity:1}
button{font:inherit;font-size:14px;padding:8px 15px;border-radius:99px;border:0;background:var(--k);color:inherit;cursor:pointer}button:hover{background:var(--k2)}button.p{background:var(--a);color:var(--at)}button.p:hover{opacity:.88}:focus-visible{outline:2px solid var(--a);outline-offset:2px}.row{display:flex;gap:8px;flex-wrap:wrap}
@media(max-width:800px){section{grid-template-columns:minmax(0,1fr);gap:18px}main{gap:64px;padding:0 16px 72px}h1{margin:40px 0 -28px}.n{padding:10px 16px}}</style>
<header><div class="n"><div class="w"><img src="@LOGO@" alt="">OliveMotion</div><small id="s" role="status"></small><button class="p" id="c">Notizen kopieren</button></div></header><main><h1>@N@</h1>@S@</main><script>
const N=@J@,K='review-'+N,$=(q,e=document)=>[...e.querySelectorAll(q)],ls={get(k){try{return localStorage.getItem(k)||''}catch{return''}},set(k,v){try{localStorage.setItem(k,v)}catch{}}};
$('section').forEach(s=>{const v=$('video',s)[0],t=$('textarea',s)[0];if(t){t.value=ls.get(K+s.id);t.oninput=()=>ls.set(K+s.id,t.value)}
$('[data-t]',s).forEach(b=>b.onclick=()=>{v.pause();t.value+=(t.value&&!t.value.endsWith('\\n')?'\\n':'')+'bei '+v.currentTime.toFixed(2)+'s: ';t.oninput();t.focus()});
$('[data-f]',s).forEach(b=>b.onclick=()=>{v.pause();v.currentTime=Math.max(0,v.currentTime+(+b.dataset.f)/@F@)})});
document.getElementById('c').onclick=async()=>{const o=$('section').map(s=>{const t=$('textarea',s)[0];return t&&t.value.trim()?s.dataset.n+'\\n'+t.value.trim():''}).filter(Boolean),m=document.getElementById('s');if(!o.length){m.textContent='Noch keine Notizen.';return}
const x='Review '+N+' (Zeiten ab Szenenbeginn)\\n\\n'+o.join('\\n\\n');try{await navigator.clipboard.writeText(x)}catch{const a=document.createElement('textarea');a.value=x;document.body.append(a);a.select();document.execCommand('copy');a.remove()}m.textContent='Kopiert. Jetzt bei Claude einfügen.'}
</script></html>'''
def poster(pr, src, sek, name):
    """Vorschaubild: Szenen beginnen oft leer"""
    subprocess.run([core.ffmpeg(), '-y', '-loglevel', 'error', '-ss', f'{sek:.3f}', '-i', src, '-frames:v', '1', '-q:v', '3', pr.out('review', name)], check=True); return name
def build(pr, film, q):
    c = pr.scenes[-1]; poster(pr, film, (c.a + .8 * (c.z - c.a)) / pr.FPS, 'film.jpg')
    w = core.audio(pr); st = int(time.time()); rows = [f'<section id="film" data-n="Film"><div><video src="../{html.escape(os.path.basename(film))}?{st}" poster="film.jpg?{st}" controls preload="metadata"></video></div><div class="r"><h2>Ganzer Film</h2><small>{pr.sec:.1f} s{" · Entwurf in halber Auflösung" if q == "draft" else ""}</small><textarea aria-label="Notizen zum ganzen Film" placeholder="Allgemeines: Tempo, Farben, Musik"></textarea><div class="row"><button data-t>Zeitpunkt einfügen</button></div></div></section>']
    for c in pr.scenes:
        o = pr.out('review', f'{c.i + 1:02d}_{c.name}.mp4'); a = c.a / pr.FPS; d = (c.z - c.a) / pr.FPS
        subprocess.run([core.ffmpeg(), '-y', '-loglevel', 'error', '-i', pr.file(c, q), *(['-ss', f'{a:.4f}', '-t', f'{d:.4f}', '-i', w, '-map', '0:v', '-map', '1:a', '-c:a', 'aac'] if w else []), '-c:v', 'copy', '-movflags', '+faststart', o], check=True)
        poster(pr, o, .75 * d, f'{c.i + 1:02d}_{c.name}.jpg')
        rows.append(f'<section id="{c.name}" data-n="Szene {c.i + 1} ({c.name})"><div><video src="{os.path.basename(o)}?{st}" poster="{os.path.basename(o)[:-4]}.jpg?{st}" controls loop preload="metadata"></video></div><div class="r"><h2>Szene {c.i + 1}: {html.escape(c.name)}</h2><small>{d:.2f} s · im Film {a:.2f}–{a + d:.2f} s</small><textarea aria-label="Notizen zu Szene {c.i + 1}" placeholder="Was soll anders werden?"></textarea><div class="row"><button data-t>Zeitpunkt einfügen</button><button data-f="-1" aria-label="Ein Bild zurück">− 1 Bild</button><button data-f="1" aria-label="Ein Bild vor">+ 1 Bild</button></div></div></section>')
    p = pr.out('review', 'index.html'); open(p, 'w', encoding='utf-8').write(PAGE.replace('@S@', '\n'.join(rows)).replace('@N@', html.escape(pr.name)).replace('@J@', json.dumps(pr.name)).replace('@F@', str(pr.FPS)).replace('@LOGO@', uri('olive.svg'))); print(p); return p
