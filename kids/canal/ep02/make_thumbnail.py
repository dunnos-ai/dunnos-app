"""Miniatura 1280×720 del EP02: Ritter con la mano en la frente (¡Oops!), título en español a la izquierda."""
import sys
sys.path.insert(0, '/home/user/dunnos-app/kids/canal')
import endcard
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
F = '/tmp/claude-0/s/679665189250/scratchpad/fonts/baloo800.ttf'
EM = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
W, H = 1280, 720
NAVY, YELLOW, WHITE, PINK, LIME = endcard.NAVY, endcard.YELLOW, endcard.WHITE, endcard.PINK, endcard.LIME
src = Image.open(sys.argv[1]).convert('RGB').resize((W, H), Image.LANCZOS)
src = ImageEnhance.Contrast(ImageEnhance.Color(src).enhance(1.2)).enhance(1.06)
im = Image.new('RGBA', (W, H))
im.paste(src.filter(ImageFilter.GaussianBlur(30)))
im.paste(src.crop((0, 0, W - 330, H)), (330, 0))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for x in range(0, 760):
    gd.line((x, 0, x, H), fill=NAVY + (int(235 * (1 - x / 760) ** 0.9),))
im.alpha_composite(g)


def emoji(ch, size):
    e = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(e).text((80, 80), ch, font=ImageFont.truetype(EM, 109), embedded_color=True, anchor='mm')
    e = e.crop(e.getbbox())
    return e.resize((size, int(e.height * size / e.width)), Image.LANCZOS)


b = emoji('💥', 330)
im.alpha_composite(b, (1000 - b.width // 2, 150 - b.height // 2))
d = ImageDraw.Draw(im)
d.text((1000, 150), 'OOPS!', font=ImageFont.truetype(F, 92), fill=WHITE, anchor='mm', stroke_width=9, stroke_fill=PINK)
logo = endcard._logo('logo_dunnos_kids', 300)
im.alpha_composite(logo, (38, 34))
d.rounded_rectangle((44, 128, 190, 188), radius=30, fill=PINK, outline=WHITE, width=5)
d.text((117, 160), 'EP.2', font=ImageFont.truetype(F, 44), fill=WHITE, anchor='mm')
d.text((40, 330), '¡HOLA!', font=ImageFont.truetype(F, 150), fill=YELLOW, anchor='lm', stroke_width=14, stroke_fill=NAVY)
d.text((40, 470), '¿CÓMO TE', font=ImageFont.truetype(F, 104), fill=WHITE, anchor='lm', stroke_width=11, stroke_fill=NAVY)
d.text((40, 575), 'LLAMAS?', font=ImageFont.truetype(F, 104), fill=WHITE, anchor='lm', stroke_width=11, stroke_fill=NAVY)
fp = ImageFont.truetype(F, 38)
tw = int(d.textlength("Hello, what's your name?", font=fp))
d.rounded_rectangle((40, 632, 40 + tw + 56, 700), radius=34, fill=LIME, outline=NAVY, width=6)
d.text((40 + (tw + 56) // 2, 667), "Hello, what's your name?", font=fp, fill=NAVY, anchor='mm')
wave = emoji('👋', 120)
im.alpha_composite(wave, (470, 240))
ii = endcard._logo('logo_ingles_individual', 230)
d.rounded_rectangle((W - ii.width - 48, H - ii.height - 44, W - 12, H - 10), radius=24, fill=NAVY)
im.alpha_composite(ii, (W - ii.width - 30, H - ii.height - 26))
im.convert('RGB').save(sys.argv[2], quality=92)
