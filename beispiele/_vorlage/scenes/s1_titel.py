"""0-8: Platzhalter, damit die Vorlage sofort laeuft. Beim ersten echten Projekt ersetzen."""
from motion import *
from common import *
WORT, HOCH, GAP = 'TITEL', 420, 18
BREIT = [unit(ch, DISPLAY)[1] * HOCH for ch in WORT]
def draw(c, b, S):
    bg(c, 'bg'); x = 960 - (sum(BREIT) + GAP * (len(WORT) - 1)) / 2
    for i, ch in enumerate(WORT):
        h = HOCH * spring((b - .25 - .15 * i) * SPB, 13, 7)
        box(c, unit(ch, DISPLAY)[0], x, 640 - h, BREIT[i], h, P('accent')); x += BREIT[i] + GAP
    reveal(c, 'Untertitel', 960, 760, font(TEXT, 56), eo5(seg(b, 1.5, 3)), align=.5)
