"""Zeichen-Helfer auf Skia. Koordinaten sind immer die logischen Projektmasse (z. B. 1920x1080)."""
import math, os, functools, contextlib
import numpy as np, skia
from .ease import mix, cl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = {}
PROJECT = [None]                                             # setzt core.load()

# ---- Farben
def palette(**kw): C.update(kw)
def rgb(n):
    if not isinstance(n, str): return tuple(n)
    h = C.get(n, n).lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def cmix(a, b, t): return tuple(mix(x, y, t) for x, y in zip(rgb(a), rgb(b)))
def P(n, a=1.0, stroke=0, cap=True):
    c = rgb(n)
    p = skia.Paint(AntiAlias=True, Color=skia.Color(int(c[0]), int(c[1]), int(c[2]), int(255 * cl(a))))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeJoin(skia.Paint.kRound_Join)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap)
    return p
def bg(cv, n): cv.clear(skia.Color(*[int(v) for v in rgb(n)]))
def lin(c):                                                  # sRGB 0..255 -> linear 0..1 (fuer 3D/Partikel)
    c = np.array(rgb(c)) / 255.; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
def srgb(x):                                                 # linear 0..1 -> sRGB 0..255
    x = np.clip(x, 0, 1); return (np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055) * 255).astype(np.float32)

# ---- Geometrie
LTRB = skia.Rect.MakeLTRB; XYWH = skia.Rect.MakeXYWH; Pt = skia.Point
@contextlib.contextmanager
def at(cv, x=0, y=0, rot=0, sx=1, sy=None):
    """with at(c, 960, 540, rot=20, sx=1.2): ... zeichnet lokal um 0,0"""
    cv.save(); cv.translate(x, y)
    if rot: cv.rotate(rot)
    if sx != 1 or sy is not None: cv.scale(sx, sx if sy is None else sy)
    try: yield cv
    finally: cv.restore()
def ball(cv, x, y, r, sx=1, sy=1, ang=0, paint=None):
    cv.save(); cv.translate(x, y); cv.rotate(ang); cv.scale(sx, sy); cv.drawCircle(0, 0, r, paint or P('tomato')); cv.restore()
def bend(cv, pts, paint, k=.62):
    """weich geknickter Strich ueber 3 Punkte: Arme, Beine, Kabel"""
    (x0, y0), (x1, y1), (x2, y2) = pts; p = skia.Path(); p.moveTo(x0, y0)
    p.lineTo(mix(x0, x1, k), mix(y0, y1, k)); p.quadTo(x1, y1, mix(x1, x2, 1 - k), mix(y1, y2, 1 - k)); p.lineTo(x2, y2); cv.drawPath(p, paint)
def ik(dx, dy, l1, l2):
    """Zweigelenk: Winkel des ersten Glieds (von senkrecht) und Beugung"""
    d = min(l1 + l2 - 1, math.hypot(dx, dy)); a = math.atan2(dx, dy); k = math.acos(cl((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
    return a + k, math.pi - math.acos(max(-1, min(1, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2))))
def ticks(cv, x, y, t, n=7, r=70, grow=170, length=70, a0=1.08, a1=1.92, flat=.7, paint='white', w=9):
    """Aufprall-Striche, t 0..1; Winkel in Vielfachen von pi"""
    if not 0 < t < 1: return
    e = 1 - (1 - t) ** 3
    for k in range(n):
        a = math.pi * mix(a0, a1, k / (n - 1)); r0 = r + grow * e; r1 = r0 + length * (1 - t)
        cv.drawLine(x + r0 * math.cos(a), y + r0 * flat * math.sin(a), x + r1 * math.cos(a), y + r1 * flat * math.sin(a), P(paint, 1, w * (1 - t) + .1))

# ---- Schrift
def find(name, *subs):
    """Datei im Projekt (assets, Wurzel) oder in OliveMotion/fonts"""
    for d in ([os.path.join(PROJECT[0], s) for s in ('assets', 'assets/fonts', '')] if PROJECT[0] else []) + [os.path.join(ROOT, 'fonts')]:
        p = os.path.join(d, name)
        if os.path.isfile(p): return p
@functools.lru_cache(None)
def face(name):
    for e in ('', '.ttf', '.otf'):
        p = find(name + e)
        if p: return skia.Typeface.MakeFromFile(p)
    t = skia.FontMgr().matchFamilyStyle(name, skia.FontStyle.Normal())
    if t is None: raise FileNotFoundError(f'Schrift "{name}" weder in assets/, fonts/ noch im System gefunden')
    return t
@functools.lru_cache(None)
def font(name, size):
    f = skia.Font(face(name), size); f.setSubpixel(True); f.setHinting(skia.FontHinting.kNone); f.setEdging(skia.Font.Edging.kAntiAlias); return f
def width(s, f): return f.measureText(s)
def text(cv, s, x, y, f, paint='ink', align=0):
    """align 0 links, .5 mittig, 1 rechts; y ist die Grundlinie"""
    cv.drawString(s, x - align * f.measureText(s), y, f, paint if isinstance(paint, skia.Paint) else P(paint))
def reveal(cv, s, x, y, f, k, paint='ink', align=0):
    """Zeile schiebt sich mit k 0..1 hinter einer Kante hoch"""
    if k <= 0: return
    z = f.getSize(); cv.save(); cv.clipRect(LTRB(-1e5, y - z * 1.1, 1e5, y + z * .38)); text(cv, s, x, y + z * 1.7 * (1 - k), f, paint, align); cv.restore()
def tpath(s, tf, size, track=0):
    f = skia.Font(face(tf) if isinstance(tf, str) else tf, size); p = skia.Path(); x = 0; g = f.textToGlyphs(s)
    for i, w in zip(g, f.getWidths(g)):
        q = f.getPath(i)
        if q is not None: p.addPath(q, x, 0)
        x += w + track
    return p, x - track
@functools.lru_cache(None)
def unit(s, tf, track=0):
    """Text als Pfad im Einheitsquadrat plus Seitenverhaeltnis b/h: beliebig dehnbar mit box()"""
    p, _ = tpath(s, tf, 1000, track); b = p.computeTightBounds(); m = skia.Matrix(); m.setRectToRect(b, skia.Rect.MakeWH(1, 1), skia.Matrix.kFill_ScaleToFit)
    q = skia.Path(); p.transform(m, q); return q, b.width() / b.height()
def box(cv, path, x, y, w, h, paint):
    if h <= .5 or w <= .5: return
    m = skia.Matrix(); m.setScaleTranslate(w, h, x, y); q = skia.Path(); path.transform(m, q); cv.drawPath(q, paint)
def contours(path, w=1800, h=500, step=5):
    """Einheitspfad -> Liste Nx2-Punktzuege zum freien Verformen, danach poly()"""
    m = skia.Matrix(); m.setScale(w, h); q = skia.Path(); path.transform(m, q); c = skia.PathMeasure(q, False); out = []
    while True:
        L = c.getLength(); n = max(8, int(L / step)); pts = [c.getPosTan(L * i / n)[0] for i in range(n)]
        out.append(np.array([(a.x() / w, a.y() / h) for a in pts]))
        if not c.nextContour(): return out
def poly(cv, cs, fx, paint):
    p = skia.Path()
    for c in cs: p.addPoly([skia.Point(float(a), float(d)) for a, d in fx(c)], True)
    cv.drawPath(p, paint)
def trim(path, a, b):
    """Strich zeichnet sich auf: Teilstueck a..b (0..1) des Pfads"""
    m = skia.PathMeasure(path, False); L = m.getLength(); q = skia.Path(); m.getSegment(a * L, b * L, q, True); return q

# ---- Assets
@functools.lru_cache(None)
def image(name):
    p = find(name)
    if not p: raise FileNotFoundError(f'Asset "{name}" fehlt in {PROJECT[0]}/assets')
    return skia.Image.open(p)
def _halb(img):
    w, h = max(1, img.width() // 2), max(1, img.height() // 2); return img.resize(w, h, skia.SamplingOptions(skia.FilterMode.kLinear))
@functools.lru_cache(4)
def _stufen(img, n): return (img,) if n == 0 else _stufen(img, n - 1) + (_halb(_stufen(img, n - 1)[-1]),)
@functools.lru_cache(None)
def _stufen_datei(name, n): return (image(name),) if n == 0 else _stufen_datei(name, n - 1) + (_halb(_stufen_datei(name, n - 1)[-1]),)
def pic(cv, img, x, y, w=None, h=None, alpha=1, radius=0):
    """Bild mittig auf x,y; w oder h genuegt, Seitenverhaeltnis bleibt"""
    name = img if isinstance(img, str) else None
    if name: img = image(name)
    ar = img.width() / img.height(); w = w or (h * ar if h else img.width()); h = h or w / ar; r = XYWH(x - w / 2, y - h / 2, w, h)
    cv.save()
    if radius: cv.clipRRect(skia.RRect.MakeRectXY(r, radius, radius), skia.ClipOp.kIntersect, True)
    # Verkleinern: zwei Halbierungsstufen selbst mischen. Skias MipmapMode.kLinear sieht praktisch gleich aus (.5 = dessen Schaerfe), ist auf der CPU aber rund 50-mal langsamer
    m = cv.getTotalMatrix(); k = math.hypot(m.getScaleX(), m.getSkewY()) * w / img.width(); s = max(0., min(8., -math.log2(max(k, 1e-6)) - .5)); n = math.ceil(s - 1e-3); f = s - n + 1 if n else 0.
    st = _stufen_datei(name, n) if name else _stufen(img, n); a = cl(alpha); lin_ = skia.SamplingOptions(skia.FilterMode.kLinear)
    if n and f < .999: cv.drawImageRect(st[n - 1], r, lin_, skia.Paint(AntiAlias=True, Alphaf=a * (1 - f) / max(1e-6, 1 - a * f)))
    cv.drawImageRect(st[n], r, lin_, skia.Paint(AntiAlias=True, Alphaf=a * f if n else a)); cv.restore()
@functools.lru_cache(None)
def _svg(name):
    p = find(name)
    if not p: raise FileNotFoundError(f'Asset "{name}" fehlt in {PROJECT[0]}/assets')
    import re, xml.etree.ElementTree as E
    raw = open(p, 'rb').read(); a = E.fromstring(raw).attrib; num = lambda k: re.fullmatch(r'\s*([\d.]+)(px)?\s*', a.get(k, ''))
    if num('width') and num('height'): w, h = float(num('width')[1]), float(num('height')[1])
    elif 'viewBox' in a: w, h = [float(v) for v in re.split(r'[\s,]+', a['viewBox'].strip())[2:]]
    else: raise ValueError(f'{name}: SVG braucht viewBox oder width und height')
    d = skia.SVGDOM.MakeFromStream(skia.MemoryStream.MakeCopy(raw)); d.setContainerSize(skia.Size(w, h)); return d, w, h
def svg(cv, name, x, y, w):
    """SVG scharf in jeder Groesse, mittig auf x,y, Breite w (Texte im SVG vorher in Pfade wandeln)"""
    d, sw, sh = _svg(name); k = w / sw; cv.save(); cv.translate(x - w / 2, y - sh * k / 2); cv.scale(k, k); d.render(cv); cv.restore()
_clips = {}
def clip(name, sec):
    """Bild eines Video-Assets zum Zeitpunkt sec, zeichnen mit pic()"""
    import cv2
    st = _clips.get(name)
    if st is None:
        cap = cv2.VideoCapture(find(name) or name)
        if not cap.isOpened(): raise FileNotFoundError(f'Video-Asset "{name}" fehlt')
        st = _clips[name] = [cap, cap.get(cv2.CAP_PROP_FPS) or 30, -1, None]
    cap, fps, cur, im = st[:4]; n = max(0, int(sec * fps + 1e-6))
    if n != cur:
        if n < cur or n > cur + 30: cap.set(cv2.CAP_PROP_POS_FRAMES, n); cur = n - 1
        while cur < n:
            ok, f = cap.read()
            if not ok: break
            cur += 1; im = f
        if im is None: raise RuntimeError(f'Video-Asset "{name}" liefert bei {sec}s kein Bild')
        st[2] = n; st[3] = im; st[4:] = [skia.Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2BGRA), colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kOpaque_AlphaType)]
    return st[4]
