"""Was mehrere Szenen teilen: Farben, Schriften, Masse."""
from motion import *
W, H = 1920, 1080
SPB = 60 / 128
palette(pink='FFB3D1', blue='2B2BE0', tomato='FF4326', green='0B4A38', yellow='FFD02E', ink='120E24', white='FFFDF8', sky='A6DAFF',
        dblue='1C1AA0', dtom='D42E14', mint='1C7A5C', dpink='FF8FBC')
LET = {c: unit(c, 'Anton-Regular') for c in 'CLAUDERO'}      # (Pfad, Seitenverhaeltnis)
INT = 'InterDisplay-SemiBold'
RB = 250                                                     # Ballradius beim Schnitt Typo -> 3D
HR = 84                                                      # Kopfradius des Laeufers
