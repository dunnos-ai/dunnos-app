"""Foto de perfil del canal (800x800, se ve en círculo). Uso: python3 make_perfil.py <salida_dunni.png> <salida_logo.png>"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import endcard
from PIL import Image, ImageDraw
S = 800
NAVY, LIME, YELLOW, PINK = endcard.NAVY, endcard.LIME, endcard.YELLOW, endcard.PINK


def base():
    im = Image.new('RGBA', (S, S), NAVY + (255,))
    d = ImageDraw.Draw(im)
    for a, r, col in [(200, 18, YELLOW), (250, 12, PINK), (320, 14, LIME), (20, 16, YELLOW), (60, 11, PINK), (140, 12, LIME)]:
        x = S / 2 + 330 * math.cos(math.radians(a)); y = S / 2 + 330 * math.sin(math.radians(a))
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    return im


# A: Dunni
im = base()
d = ImageDraw.Draw(im)
d.ellipse((130, 130, 670, 670), fill=LIME)
dun = Image.open(os.path.join(HERE, '..', 'short01', 'dunni_recorte.png')).convert('RGBA')
dun = dun.crop(dun.getbbox())
h = 500
dun = dun.resize((round(dun.width * h / dun.height), h), Image.LANCZOS)
im.alpha_composite(dun, ((S - dun.width) // 2 + 10, (S - h) // 2 + 10))
im.save(sys.argv[1])
# B: logo
im = base()
logo = endcard._logo('logo_dunnos_kids', 600)
im.alpha_composite(logo, ((S - logo.width) // 2, (S - logo.height) // 2))
im.save(sys.argv[2])
