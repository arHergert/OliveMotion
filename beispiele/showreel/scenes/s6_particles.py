"""21-25: 420.000 Partikel: Explosion -> Kleeblattknoten -> Kugel aus Baendern -> Sog in den Punkt."""
from motion import *
from common import *
import numpy as np
from motion import kernels as K
from motion.particles import glow
from motion.layer import over
from scenes.s5_runner import headpos
PAL = np.concatenate([lin('tomato'), lin('pink'), lin('yellow'), lin((255, 110, 60)), lin((120, 130, 255))]).astype(np.float32)
NP = 420000
def frame(S):
    b, n, pad = S.b + 21, (NP if S.final else NP // 3), 20
    hx, hy = headpos(21.0); w, h, F = S.w + 2 * pad, S.h + 2 * pad, K.F; buf = np.zeros((h, w, 3), np.float32)
    # Kernel rechnet in 1920er-Pixeln; fuer den Entwurf wird ueber die Leinwandgroesse skaliert
    K.load_c('burst.c').particles(w, h, n, 5, F(S.b), F(S.b + .99 / S.fps / S.spb), 14, F(hx - 960), F(hy - 540), F(S.px), K.fp(PAL), K.fp(buf))
    img = glow(np.ascontiguousarray(buf[pad:-pad, pad:-pad]) * 1.9 * S.px ** 2 * (420000 / n), 'ink')
    k = ei(seg(b, 24.35, 25)); o = 1 - seg(b, 21, 21.3)
    if k > 0: img = over(img, S, lambda c: ball(c, 960, 540, 150 * k + .1))
    elif o > 0: img = over(img, S, lambda c: ball(c, hx, hy, HR * (1 + .5 * (1 - o)) * o))
    if S.b < .25:                                            # Blitz zum Start
        X = np.arange(S.w) / S.px - hx; Y = np.arange(S.h) / S.px - hy
        img = img + (255 - img) * .55 * (1 - S.b / .25) * np.exp(-((X ** 2)[None, :] + (Y ** 2)[:, None]) / (2 * (200 + 1600 * S.b) ** 2))[..., None]
    return img
