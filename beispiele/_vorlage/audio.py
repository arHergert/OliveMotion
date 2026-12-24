"""Beats zaehlen ab Filmanfang. M.start['s1_titel'] ist der Startbeat einer Szene."""
from motion.synth import *
def build(M):
    t = M.start['s1_titel']
    for i, m in enumerate((62, 66, 69, 73, 74)): M.put('mus', t + .25 + .15 * i, marimba(m), .6, -.4 + .2 * i)
    M.put('mus', t + 1.5, stab((62, 66, 69, 73), 1.5, 3000), .6); M.put('drum', t + 1.5, kick(), .8); M.kick(t + 1.5)
