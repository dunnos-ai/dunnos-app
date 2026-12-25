"""Hoja de storyboard EP02 (8 paneles, uno por toma)."""
from PIL import Image, ImageDraw, ImageFont, ImageOps
import os
D = os.path.dirname(os.path.abspath(__file__))
S = '/tmp/claude-0/s/679665189250/scratchpad/sb/'
FONT = '/tmp/claude-0/s/679665189250/scratchpad/fonts/baloo800.ttf'
NAVY, LIME, PINK, YELLOW, WHITE = (27,35,80), (190,230,60), (240,90,150), (255,205,40), (255,255,255)

def norm(src, dst):
    im = Image.open(src).convert('RGB'); g = im.convert('L'); w, h = g.size
    dr = [y for y in range(h) if sum(g.getpixel((x, y)) for x in range(0, w, 16)) / (w/16) < 12]
    dc = [x for x in range(w) if sum(g.getpixel((x, y)) for y in range(0, h, 16)) / (h/16) < 12]
    t = max([y for y in dr if y < h/2] + [-1]) + 1; b = min([y for y in dr if y > h/2] + [h])
    l = max([x for x in dc if x < w/2] + [-1]) + 1; r = min([x for x in dc if x > w/2] + [w])
    im = im.crop((l, t, r, b))
    im = ImageOps.fit(im, (1920, 1080), Image.LANCZOS)
    im.save(dst, quality=90); return im

P = [('A', 'Amanecer', '0:00', 'Rosita canta en la ventana; Dunni rebota en el cojín. "Dunno? Who\'s coming today?"', 'notas musicales · BOING! · globo ?'),
     ('B', 'Keen prepara el Hello Day', '0:30', 'Brazo larguísimo cuelga la manta; gafetes de estrella.', 'brillos · HELLO DAY! · gafete Keen'),
     ('C', '¡Llega Stella!', '0:50', 'Entra bailando con Lili y saluda exagerado.', 'manita · estrellas · gafete Stella'),
     ('D', 'Ritter tímido', '1:05', 'Se asoma con Bobi; Keen se arrodilla: "It\'s okay!"', 'globo ? · corazones'),
     ('E', 'Oops, Bobi!', '1:50', '"My name is… Bobi!" ¡Oops! Lo intenta otra vez: "Ritter!"', 'OOPS! · gafete Ritter · estrellas'),
     ('F', 'How old are you?', '2:30', 'Pastel con velitas: "I\'m five!" "I\'m six!"', 'pastel · números 5 y 6 · dedos'),
     ('G', 'Pop the balloons!', '2:55', 'Saltan con piernas largas y revientan globos 1-2-3.', 'POP! POP! POP! · confeti'),
     ('H', 'Bye-bye!', '3:55', 'Los tres saltan de la mano; Rosita sale volando libre.', 'confeti · corazones · notas musicales'),]
SRC = {1:'p1.png',2:'p2.png',3:'p3.png',4:'p4.png',5:'p5.png',6:'p6.png',7:'p7.png',8:'p8.png'}

if __name__ == '__main__':
    panels = [norm(S + SRC[i+1], os.path.join(D, 'paneles', f'panel_{p[0]}.jpg')) for i, p in enumerate(P)]
    W, H = 3000, 1640; cols, rows = 4, 2
    sheet = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(sheet)
    f_t = ImageFont.truetype(FONT, 78); f_s = ImageFont.truetype(FONT, 38)
    f_h = ImageFont.truetype(FONT, 40); f_b = ImageFont.truetype(FONT, 27)
    d.text((70, 45), 'EP.2 · ¡Hola! ¿Cómo te llamas?', font=f_t, fill=WHITE)
    d.text((72, 145), 'Storyboard · 8 tomas · ~5:00 · estilo cine Pixar', font=f_s, fill=LIME)
    m, top = 60, 240; cw = (W - m*(cols+1)) // cols; ph = cw * 9 // 16
    for k, (p, im) in enumerate(zip(P, panels)):
        c, r = k % cols, k // cols
        x = m + c*(cw+m); y = top + r*(ph + 300 + 50)
        d.rounded_rectangle((x-6, y-6, x+cw+6, y+ph+6), 18, fill=LIME)
        sheet.paste(im.resize((cw, ph), Image.LANCZOS), (x, y))
        d.rounded_rectangle((x+14, y+14, x+96, y+80), 14, fill=PINK)
        d.text((x+55, y+47), p[0], font=f_h, fill=WHITE, anchor='mm')
        d.rounded_rectangle((x+cw-130, y+14, x+cw-14, y+70), 14, fill=NAVY)
        d.text((x+cw-72, y+42), p[2], font=f_b, fill=WHITE, anchor='mm')
        d.text((x, y+ph+22), p[1], font=f_h, fill=YELLOW)
        # wrap
        words, line, ly = p[3].split(), '', y+ph+80
        for w_ in words:
            t = (line + ' ' + w_).strip()
            if d.textlength(t, font=f_b) > cw: d.text((x, ly), line, font=f_b, fill=WHITE); ly += 38; line = w_
            else: line = t
        d.text((x, ly), line, font=f_b, fill=WHITE); ly += 46
        d.text((x, ly), 'VFX: ' + p[4], font=f_b, fill=LIME)
    sheet.save(os.path.join(D, 'storyboard_ep02.jpg'), quality=88)
    print('ok')
