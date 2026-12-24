"""Kurven. Alles sind reine Funktionen der Zeit: gleiche Eingabe, gleiches Bild."""
import math
D = math.radians
mix = lambda a, b, t: a + (b - a) * t
cl = lambda x: 0.0 if x < 0 else 1.0 if x > 1 else x
seg = lambda b, a, c: cl((b - a) / (c - a))                  # 0..1 zwischen a und c
eo = lambda x: 1 - (1 - cl(x)) ** 3                          # ease out
eo5 = lambda x: 1 - (1 - cl(x)) ** 5                         # ease out, haerter
ei = lambda x: cl(x) ** 3                                    # ease in
def eio(x):                                                  # ease in-out
    x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def back(x, s=1.7):                                          # ease out mit Ueberschwinger
    x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x * x
def spring(t, w=11, d=5):                                    # t in SEKUNDEN, 0 -> 1 mit Nachfedern
    return 0. if t <= 0 else 1 - math.exp(-d * t) * math.cos(w * t)
def wob(t, w=16, d=6):                                       # t in SEKUNDEN, Ausschlag um 0, klingt ab
    return 0. if t <= 0 else math.exp(-d * t) * math.sin(w * t)
def keys(b, *ks, ease=eio):
    """keys(b, (0,10), (2,50), (3,20)) -> interpolierter Wert"""
    if b <= ks[0][0]: return ks[0][1]
    for (b0, v0), (b1, v1) in zip(ks, ks[1:]):
        if b < b1: return mix(v0, v1, ease((b - b0) / (b1 - b0)))
    return ks[-1][1]
