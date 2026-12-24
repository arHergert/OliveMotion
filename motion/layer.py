"""2D-Zeichnung ueber fertige Bilder (3D, Partikel, Shader) legen."""
import numpy as np, skia
def over(img, S, fn, alpha=1.):
    """fn(canvas) zeichnet in logischen Koordinaten; Ergebnis liegt mit alpha ueber img (0..255)"""
    b = np.zeros((S.h, S.w, 4), np.uint8); sf = skia.Surface(b, colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    c = sf.getCanvas(); c.scale(S.px, S.px); fn(c); sf.flushAndSubmit()
    return img * (1 - b[:, :, 3:] * (alpha / 255.)) + b[:, :, 2::-1] * np.float32(alpha)
