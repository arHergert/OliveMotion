"""Zeitleiste. Laengen in Beats; Szenen verschieben sich automatisch, wenn eine laenger wird."""
W, H, FPS = 1920, 1080, 30
BPM = 128
SCENES = [
    ('s1_name', 5),
    ('s2_pattern', 4),
    ('s3_type', 4),
    ('s4_pins', 4),
    ('s5_runner', 4),
    ('s6_particles', 4),
    ('s7_cuts', 3),
    ('s8_card', 4),
]
OVERLAY = 'overlay'      # optional: draw(c, b) ueber allen Szenen, b ab Filmanfang
AUDIO = 'audio'          # optional: build(M)
