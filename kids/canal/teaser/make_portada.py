"""Portada vertical (1080x1920) del teaser "We Are Dunnos Kids". Uso: python3 make_portada.py <fuente.ttf> <salida.jpg>"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import endcard
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
F, OUT = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
NAVY, YELLOW, WHITE, PINK, LIME = endcard.NAVY, endcard.YELLOW, endcard.WHITE, endcard.PINK, endcard.LIME
fr = os.path.join(tempfile.mkdtemp(), 'f.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '3', '-i', f'{HERE}/clip_coro.mp4', '-frames:v', '1', fr], check=True)
im = Image.open(fr).convert('RGB').resize((W, H), Image.LANCZOS)
# acercar un poco a los personajes
im = im.crop((100, 250, 980, 1814)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(1.2).convert('RGBA')
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(0, 430):
    gd.line((0, y, W, y), fill=NAVY + (int(190 * (1 - y / 430) ** 0.8),))
for y in range(1450, H):
    gd.line((0, y, W, y), fill=NAVY + (int(230 * ((y - 1450) / (H - 1450)) ** 1.0),))
im.alpha_composite(g)
logo = endcard._logo('logo_dunnos_kids', 640)
im.alpha_composite(logo, ((W - logo.width) // 2, 80))
d = ImageDraw.Draw(im)
d.text((W // 2, 1625), '¡SOMOS', font=ImageFont.truetype(F, 124), fill=WHITE, anchor='mm', stroke_width=12, stroke_fill=NAVY)
d.text((W // 2, 1750), 'DUNNOS KIDS!', font=ImageFont.truetype(F, 124), fill=YELLOW, anchor='mm', stroke_width=12, stroke_fill=NAVY)
fp = ImageFont.truetype(F, 54)
tw = d.textlength('We are Dunnos Kids!', font=fp)
d.rounded_rectangle((W / 2 - tw / 2 - 40, 300, W / 2 + tw / 2 + 40, 390), radius=45, fill=LIME, outline=NAVY, width=7)
d.text((W / 2, 347), 'We are Dunnos Kids!', font=fp, fill=NAVY, anchor='mm')
ii = endcard._logo('logo_ingles_individual', 260)
im.alpha_composite(ii, (W - ii.width - 36, H - ii.height - 30))
im.convert('RGB').save(OUT, quality=92)
