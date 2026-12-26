"""EP03 The ABC Train: animatic ≈3:58 con paneles v3, canción editada (165 s) y marcas de audio faltante.
Uso: python3 make_animatic.py <dir_paneles> <song.mp3> <fuente_titulos.ttf> <salida.mp4>
Cada letra + palabra aparece como tarjeta en el momento en que se canta (tiempos de la transcripción Scribe).
La tira A–Z es solo indicador de progreso. Rojo = audio que falta grabar; naranja = desajuste.
"""
import os, sys, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

PAN, SONG, TFONT, OUT = sys.argv[1:5]
W, H, FPS = 1280, 720, 12
BODY = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NAVY, LIME, YEL, RED, ORA = (27, 42, 94), (163, 214, 47), (255, 206, 46), (220, 50, 47), (240, 140, 20)
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# (plano, inicio, duración, cobertura) — cobertura: qué toma existe para ese plano
SHOTS = [('A1', 0, 6, ''), ('A2', 6, 6, ''), ('A3', 12, 8, 'toma A3: solo 3.5–6.5 s con recorte'),
         ('B1', 20, 6, ''), ('B2', 26, 6, ''), ('B3', 32, 16, 'toma B3: solo 5.0–8.5 s con recorte'),
         ('C1', 48, 12, 'toma C1: inserto 2–9 s (Tomi + manzana)'), ('C1b', 60, 8, ''), ('C2', 68, 20, ''),
         ('C3', 88, 28, ''), ('C4', 116, 14, ''), ('C5', 130, 12, 'toma C5: no utilizable'), ('C6', 142, 9, ''),
         ('D1', 151, 6, ''), ('D2', 157, 5, 'toma D2: solo 3.0–4.2 s (salto)'), ('D3', 162, 8, ''),
         ('D4', 170, 5, ''), ('D5', 175, 5, ''), ('D6', 180, 5, ''),
         ('E1', 185, 26, 'toma E1: 0–12 s recorte Lorry + Tomi'), ('E2', 211, 6, ''),
         ('F1', 217, 7, ''), ('F2', 224, 6, ''), ('F3', 230, 8, '')]
END = 238

# Edición de la canción: (inicio en episodio, entrada, salida en la canción, ganancia dB)
# Camas instrumentales de la canción: 0–12.5, 28.6–37.6, 53.7–68.8, 101.6–122.0
SEG = [(0, 0.0, 12.5, 0), (12.5, 28.6, 36.1, 0),            # A: intro instrumental
       (20, 101.8, 113.8, -6),                               # B1-B2: cama bajo diálogos
       (32, 12.5, 28.5, 0),                                  # B3: coro 1
       (48, 35.6, 45.7, 0), (58.1, 113.8, 115.7, -6),        # C1: A–D
       (60, 53.8, 61.8, -9),                                 # C1b: parada "Can you find B?"
       (68, 45.7, 53.9, 0), (76.2, 61.8, 68.6, -9), (83, 115.7, 120.7, -9),  # C2: E–H + "What comes after C?"
       (88, 65.9, 93.9, 0),                                  # C3: coro 2 + I–L
       (116, 93.9, 101.8, 0), (123.9, 120.7, 122.0, -4), (125.2, 28.6, 33.4, -4),  # C4: M–P
       (130, 118.2, 130.2, 0),                               # C5: Q–T
       (142, 130.2, 136.9, 0), (148.7, 104.0, 106.3, -6),    # C6: U–W
       (151, 136.9, 138.1, 0), (152.2, 106.3, 111.1, -9),    # D1: "X is for… hmm"
       (157, 138.1, 138.9, 0), (157.8, 111.1, 115.3, -9),    # D2: "let's find…"
       (162, 138.9, 142.6, 0), (165.7, 115.3, 119.6, -9),    # D3: F-O-X
       (170, 142.7, 144.8, 0), (172.1, 54.0, 56.9, -9),      # D4: Y
       (175, 144.8, 146.8, 0), (177, 57.0, 60.0, -9),        # D5: Z (defectuosa)
       (180, 60.0, 65.0, -6),                                # D6: 26/26
       (185, 146.8, 165.0, 0), (203.2, 0.0, 7.8, -4),        # E1: repaso + coro final + relleno
       (211, 102.0, 108.0, -6), (217, 28.6, 35.6, -6),       # E2, F1
       (224, 108.0, 114.0, -6), (230, 155.0, 163.0, -3)]     # F2, F3

# Letras cantadas (tiempo en la canción) → tarjeta
LETTERS = [('A', 'apple', 37.6), ('B', 'ball', 39.66), ('C', 'cat', 41.72), ('D', 'dog', 43.82),
           ('E', 'egg', 45.98), ('F', 'fish', 48.18), ('G', 'goat', 50.08), ('H', 'hat', 52.62),
           ('I', 'igloo', 85.66), ('J', 'juice', 87.62), ('K', 'kite', 89.72), ('L', 'lion', 92.02),
           ('M', 'moon', 94.12), ('N', 'nest', 96.12), ('O', 'octopus', 98.16), ('P', 'pig', 100.16),
           ('Q', 'queen', 122.06), ('R', 'robot', 124.54), ('S', 'sun', 126.38), ('T', 'train', 128.34),
           ('U', 'umbrella', 130.5), ('V', 'van', 132.56), ('W', 'watermelon', 134.76),
           ('X', 'FOX', 138.96), ('Y', 'yo-yo', 143.08), ('Z', 'zebra', 145.02)]

# Audio que falta (rojo) y desajustes (naranja): (inicio, fin, texto)
MISSING = [(0.5, 5.5, 'TOMI: "Can we go now?"'), (6.3, 9, 'RITTER: "The board is empty!"'),
           (9, 11.8, 'LORRY (off): "Let\'s find the letters!"'), (14, 17, 'TODOS: "A!"'), (17, 19.8, 'LORRY: "Ready?"'),
           (20.5, 25.5, 'LORRY: "All aboard!" + silbato'), (26.5, 31.5, 'TOMI: "Let\'s go!"'),
           (60.3, 63, 'RITTER: "Can you find B?"'), (63, 66, '(pausa 3 s · tic-tac)'), (66, 67.9, 'RITTER: "B! Ball!"'),
           (76.4, 79.5, 'LORRY: "What comes after C?"'), (79.5, 82.5, '(pausa 3 s · tic-tac)'), (82.5, 84.5, 'TODOS: "D!"'),
           (140.2, 142, 'TOMI: "T! Train!"'), (157.2, 161.8, 'DUNNI: "Let\'s find out!"'),
           (180.3, 184.8, 'TODOS: "Twenty-six! We did it!"'), (211.3, 216.8, 'LORRY: "Ha-ha, Mago!" + ladrido'),
           (217.5, 223.5, 'LORRY: "Great job!"'), (224.3, 227.5, 'DUNNI: "Dunno? Let\'s find out!"'),
           (227.5, 229.8, 'PÍO: "Tweet-tweet!"'), (230.5, 237.5, 'DUNNI (off): "Next time: Ten Little Balloons!"')]
MISMATCH = [(116, 130, 'M–P se canta en 7.9 s (no más lento); el resto es cama instrumental'),
            (151, 157, 'La canción canta "X is for, hmm"; el guion lo pone en voz de Ritter'),
            (157, 162, 'La canción dice "let\'s find" (falta "out") y no es la voz de Dunni'),
            (175, 180, 'Z MAL CANTADA: se oye "Z, oh, gone" en vez de "Z is for zebra" (zee)'),
            (185, 193, 'Repaso A–Z rápido (7.5 s), no lento y claro como pide el guion'),
            (203.2, 211, 'Plano de 26 s; la canción da 18 s: relleno instrumental')]

def song_to_ep(ts):
    for ep, a, b, g in SEG:
        if g == 0 and a <= ts < b:
            return ep + ts - a
    return None

CARDS = [(l, w, song_to_ep(t)) for l, w, t in LETTERS]
CARDS = [c for c in CARDS if c[2] is not None]
REVIEW = (185 + 147.18 - 146.8, 185 + 154.66 - 146.8)

def f(p, s): return ImageFont.truetype(p, s)
FT = {k: f(TFONT, s) for k, s in (('card', 210), ('word', 56), ('id', 34), ('strip', 22))}
FB = {k: f(BOLD, s) for k, s in (('tag', 20), ('ban', 22))}

imgs = {}
for sid, *_ in SHOTS:
    im = Image.open(os.path.join(PAN, sid + '.png')).convert('RGB').resize((int(W * 1.1), int(H * 1.1)), Image.LANCZOS)
    imgs[sid] = im

def board(d, n, lit_all=False, blink=None):
    cw = (W - 40) / 26; y0 = H - cw - 16
    d.rounded_rectangle((12, y0 - 6, W - 12, H - 8), 8, fill=(27, 42, 94, 215))
    for i, ch in enumerate(ABC):
        x = 20 + i * cw; on = i < n
        col = YEL if (lit_all and on) or blink == ch else (LIME if on else (60, 74, 120))
        d.rounded_rectangle((x + 2, y0, x + cw - 2, y0 + cw), 4, fill=col)
        if on or blink == ch:
            tw = d.textlength(ch, font=FT['strip'])
            d.text((x + cw / 2 - tw / 2, y0 + 3), ch, font=FT['strip'], fill=NAVY)

def frame(t):
    sh = next(s for s in SHOTS if s[1] <= t < s[1] + s[2]) if t < END else SHOTS[-1]
    sid, t0, dur, cov = sh
    p = (t - t0) / dur; z = 1.1 - 0.08 * p
    im = imgs[sid]; cw, ch = int(W * z), int(H * z)
    ox = (im.width - cw) // 2; oy = (im.height - ch) // 2
    fr = im.crop((ox, oy, ox + cw, oy + ch)).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(fr, 'RGBA')
    # encabezado
    m, s = divmod(int(t), 60)
    d.rounded_rectangle((10, 10, 250, 56), 10, fill=(27, 42, 94, 225))
    d.text((22, 13), f'{sid}  {m}:{s:02d}', font=FT['id'], fill=YEL)
    tag = cov if cov else 'SIN ANIMAR · panel fijo'
    tw = d.textlength(tag, font=FB['tag'])
    d.rounded_rectangle((W - tw - 34, 12, W - 10, 46), 8, fill=(20, 120, 60, 225) if cov and 'no utilizable' not in cov else (90, 90, 90, 225))
    d.text((W - tw - 22, 17), tag, font=FB['tag'], fill=(255, 255, 255))
    # tablero de progreso
    shown = [c for c in CARDS if c[2] <= t]
    n = len(shown)
    if t >= 180: n = 26
    blink = 'X' if 151 <= t < 162 else None
    board(d, n, lit_all=REVIEW[0] <= t < REVIEW[1] + 2 or 180 <= t < 185, blink=blink)
    # tarjeta de letra (individual)
    cur = [c for c in CARDS if c[2] <= t < c[2] + 1.9]
    if cur:
        l, w, _ = cur[-1]
        x0, y0 = W - 400, 120
        d.rounded_rectangle((x0, y0, x0 + 360, y0 + 360), 30, fill=(255, 255, 255, 235), outline=NAVY, width=6)
        lw = d.textlength(l, font=FT['card'])
        d.text((x0 + 180 - lw / 2, y0 + 10), l, font=FT['card'], fill=NAVY)
        if w == 'FOX':
            ww = d.textlength('FOX', font=FT['word']); xx = x0 + 180 - ww / 2
            d.text((xx, y0 + 260), 'FO', font=FT['word'], fill=NAVY)
            d.text((xx + d.textlength('FO', font=FT['word']), y0 + 260), 'X', font=FT['word'], fill=RED)
        else:
            ww = d.textlength(w, font=FT['word'])
            d.text((x0 + 180 - ww / 2, y0 + 260), w, font=FT['word'], fill=RED if l == 'Z' else NAVY)
    # banners
    y = 64
    for a, b, txt in MISMATCH:
        if a <= t < b:
            s_ = '⚠ DESAJUSTE: ' + txt; tw = d.textlength(s_, font=FB['ban'])
            d.rounded_rectangle((10, y, 30 + tw, y + 34), 8, fill=ORA + (235,)); d.text((20, y + 5), s_, font=FB['ban'], fill=(0, 0, 0)); y += 40
    for a, b, txt in MISSING:
        if a <= t < b:
            s_ = '● FALTA AUDIO · ' + txt; tw = d.textlength(s_, font=FB['ban'])
            d.rounded_rectangle((10, y, 30 + tw, y + 34), 8, fill=RED + (235,)); d.text((20, y + 5), s_, font=FB['ban'], fill=(255, 255, 255)); y += 40
    return fr

tmp = tempfile.mkdtemp()
# audio
parts = []
for i, (ep, a, b, g) in enumerate(SEG):
    nxt = SEG[i + 1][0] if i + 1 < len(SEG) else END
    dur = nxt - ep
    fn = os.path.join(tmp, f'a{i:02d}.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(dur), '-i', SONG,
                    '-af', f'apad,atrim=0:{dur},volume={g}dB,afade=t=in:d=0.04,afade=t=out:st={max(dur-0.06,0)}:d=0.06',
                    '-ar', '48000', '-ac', '2', fn], check=True)
    parts.append(fn)
lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
aud = os.path.join(tmp, 'aud.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', aud], check=True)
# video
pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                       '-i', '-', '-i', aud, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26', '-pix_fmt', 'yuv420p',
                       '-r', '24', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for k in range(END * FPS):
    pr.stdin.write(frame(k / FPS).tobytes())
pr.stdin.close(); pr.wait()
print('ok', OUT)
