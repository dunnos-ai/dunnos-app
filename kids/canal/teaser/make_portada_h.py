"""Portada horizontal (1280x720) del teaser para YouTube. Uso: python3 make_portada_h.py <fuente.ttf> <salida.jpg>"""
import os, sys, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import endcard
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
F, OUT = sys.argv[1], sys.argv[2]
W, H = 1280, 720
NAVY, YELLOW, WHITE, LIME = endcard.NAVY, endcard.YELLOW, endcard.WHITE, endcard.LIME
fr = os.path.join(tempfile.mkdtemp(), 'f.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '3', '-i', f'{HERE}/clip_coro.mp4', '-frames:v', '1', fr], check=True)
src = Image.open(fr).convert('RGB').resize((1080, 1920), Image.LANCZOS)
src = ImageEnhance.Color(src).enhance(1.2)
# fondo: el pueblo desenfocado
bg = src.crop((0, 300, 1080, 908)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14))
bg = Image.blend(bg, Image.new('RGB', (W, H), NAVY), 0.45).convert('RGBA')
# personajes: recorte vertical a la derecha
fg = src.crop((0, 560, 1080, 1580)).resize((762, H), Image.LANCZOS).convert('RGBA')
mask = Image.new('L', fg.size, 255)
md = ImageDraw.Draw(mask)
for x in range(120):
    md.line((x, 0, x, H), fill=int(255 * x / 120))
fg.putalpha(mask)
bg.alpha_composite(fg, (W - fg.width, 0))
im = bg
logo = endcard._logo('logo_dunnos_kids', 420)
im.alpha_composite(logo, (40, 50))
d = ImageDraw.Draw(im)
d.text((40, 250), '¡SOMOS', font=ImageFont.truetype(F, 116), fill=WHITE, anchor='lm', stroke_width=11, stroke_fill=NAVY)
d.text((40, 370), 'DUNNOS', font=ImageFont.truetype(F, 116), fill=YELLOW, anchor='lm', stroke_width=11, stroke_fill=NAVY)
d.text((40, 490), 'KIDS!', font=ImageFont.truetype(F, 116), fill=YELLOW, anchor='lm', stroke_width=11, stroke_fill=NAVY)
fp = ImageFont.truetype(F, 42)
tw = d.textlength('We are Dunnos Kids!', font=fp)
d.rounded_rectangle((40, 575, 40 + tw + 60, 645), radius=35, fill=LIME, outline=NAVY, width=6)
d.text((70 + tw / 2, 611), 'We are Dunnos Kids!', font=fp, fill=NAVY, anchor='mm')
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((W - 290, H - 78, W - 14, H - 14), radius=30, fill=NAVY + (190,))
im.alpha_composite(sh)
ii = endcard._logo('logo_ingles_individual', 240)
im.alpha_composite(ii, (W - 270, H - 46 - ii.height // 2))
im.convert('RGB').save(OUT, quality=92)
