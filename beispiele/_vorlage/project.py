"""Zeitleiste. Laengen in Beats; Szenen verschieben sich automatisch, wenn eine laenger wird."""
W, H, FPS = 1920, 1080, 30
BPM = 120                # 120 bpm: 1 Beat = 0,5 s. Ohne Musik: BPM = 60, dann ist 1 Beat = 1 s
SCENES = [
    ('s1_titel', 8),
]
AUDIO = 'audio'          # build(M); None fuer stummen Film
# OVERLAY = 'overlay'    # draw(c, b) ueber allen Szenen, b ab Filmanfang
