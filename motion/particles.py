"""Leuchtende Partikel mit Lichtspuren. Positionen rechnet die Szene mit NumPy (Beat rein, Nx3 raus)."""
import numpy as np, cv2
from . import kernels as K
from .draw import lin, tpath, image, rgb
def glow(x, bg='ink', exposure=1.0, bloom=(.30, .28)):
    """additives Licht (linear) -> fertiges Bild 0..255 mit Bloom; Farben bleiben satt"""
    h, w = x.shape[:2]; s = w / 1920; x = x * exposure; q = cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    x = x + cv2.resize(cv2.GaussianBlur(q, (0, 0), 5 * s) * bloom[0] + cv2.GaussianBlur(q, (0, 0), 22 * s) * bloom[1], (w, h))
    m = x.max(2, keepdims=True) + 1e-6; x = .8 * x * (1 - np.exp(-1.25 * m)) / m + .2 * (1 - np.exp(-x)); x = x + np.clip((m - 3) / 14, 0, .55) * (1 - x)
    x = x + lin(bg) * (1 - x); return np.clip(1.055 * np.clip(x, 0, 1) ** (1 / 2.4) - .055, 0, 1).astype(np.float32) * 255
def render(S, pos, col, bg='ink', exposure=1.0, sub=12, cam=1300., focus=0., dof=.0045):
    """pos(b) -> Nx3 (x, y, z in Pixeln um die Bildmitte, z nach hinten), col Nx3 linear. Liefert Bild 0..255."""
    pad = 24; W, H = S.w + 2 * pad, S.h + 2 * pad; e = []
    for f in (0, 1):
        p = pos(S.shutter(f)); z = cam / np.maximum(cam + p[:, 2], 60); e.append(np.stack([W / 2 + p[:, 0] * z * S.px, H / 2 + p[:, 1] * z * S.px, np.abs(p[:, 2] - focus) * dof * z * S.px], 1).astype(np.float32))
    buf = np.zeros((H, W, 3), np.float32); col = np.ascontiguousarray(col, np.float32)
    K.lib().splat(W, H, len(col), sub, K.fp(np.ascontiguousarray(e[0])), K.fp(np.ascontiguousarray(e[1])), K.fp(col), K.fp(buf))
    return glow(np.ascontiguousarray(buf[pad:-pad, pad:-pad]) * S.px ** 2 * (400000 / len(col)), bg, exposure)
def morph(a, b, k):
    """a -> b mit eigenem Fortschritt je Partikel (k: Array 0..1)"""
    k = np.clip(k, 0, 1); k = k * k * (3 - 2 * k); return a + (b - a) * k[:, None]
def from_mask(mask, n, width, seed=0, depth=12):
    ys, xs = np.nonzero(mask > .5); r = np.random.default_rng(seed); i = r.integers(0, len(xs), n); h, w = mask.shape; s = width / w
    return np.stack([(xs[i] + r.random(n) - w / 2) * s, (ys[i] + r.random(n) - h / 2) * s, r.normal(0, depth, n)], 1).astype(np.float32), (xs[i], ys[i])
def from_text(s, face, n, width, seed=0, depth=12):
    """Partikelziel in Form eines Textes, width Pixel breit, mittig"""
    import skia
    p, _ = tpath(s, face, 400); b = p.computeTightBounds(); a = np.zeros((int(b.height()) + 4, int(b.width()) + 4, 4), np.uint8); sf = skia.Surface(a); c = sf.getCanvas(); c.translate(2 - b.left(), 2 - b.top()); c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); sf.flushAndSubmit() if hasattr(sf, 'flushAndSubmit') else None
    return from_mask(a[:, :, 3] / 255., n, width, seed, depth)[0]
def from_image(name, n, width, seed=0, depth=12):
    """Partikelziel aus einem Bild mit Transparenz -> (Positionen, lineare Farben)"""
    a = image(name).toarray(colorType=__import__('skia').kRGBA_8888_ColorType); p, (x, y) = from_mask(a[:, :, 3] / 255., n, width, seed, depth); c = a[y, x, :3] / 255.
    return p, np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
