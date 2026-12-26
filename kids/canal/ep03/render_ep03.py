"""EP03 · The ABC Train — montaje final (≈4:01 con tarjeta final).

Uso: python3 render_ep03.py <dir_tomas> <dir_audio> <song.mp3> <fuente.ttf> <salida.mp4>
  dir_tomas: T01_A1A2.mp4 … T22_C6v2.mp4, T21_A1.mp4 y E1_old.mp4 (toma vieja, solo recorte Lorry + Tomi)
  dir_audio: lorry.mp3, tomi.mp3, ritter.mp3, dunni.mp3 (ElevenLabs eleven_v4)
Los logos salen de kids/canal/marcas/ vía endcard.py, nunca de IA.
"""
import math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import endcard  # noqa: E402

TK, AU, SONG, TFONT, OUT = sys.argv[1:6]
W, H, FPS = 1920, 1080, 30
NAVY, LIME, PINK, YELLOW, WHITE, RED = endcard.NAVY, endcard.LIME, endcard.PINK, endcard.YELLOW, endcard.WHITE, endcard.RED
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
END = 238.0
CARD = 3.0
TOTAL = END + CARD

# ── Video: (inicio episodio, duración, toma, entrada, salida, recorte) ─────────
# La velocidad se ajusta sola para que (salida-entrada) llene la duración del plano.
V = [
    (0, 6, 'T21_A1', 0, 6, None),
    (6, 6, 'T01_A1A2', 7.0, 12.0, None),
    (12, 8, 'T02_A3', 0, 8, None),
    (20, 12, 'T03_B1B2', 0, 12, None),
    (32, 16, 'T04_B3', 0, 16, None),
    (48, 12, 'T05_C1', 0, 12, None),
    (60, 8, 'T06_C1b', 0, 5.5, None),
    (68, 20, 'T07_C2', 0, 20, (1440, 810, 0, 60)),
    (88, 28, 'T08_C3', 0, 28, None),
    (116, 14, 'T09_C4', 0, 14, None),
    (130, 12, 'T10_C5', 0, 12, None),
    (142, 9, 'T22_C6v2', 0, 9, None),
    (151, 6, 'T12_D1', 0, 6, None),
    (157, 5, 'T13_D2', 0, 3.7, None),
    (162, 8, 'T14_D3', 0, 8, None),
    (170, 10, 'T15_D4D5', 0, 10, None),
    (180, 5, 'T16_D6', 0, 5, None),
    (185, 14, 'T17_E1b', 0, 14, None),
    (199, 12, 'E1_old', 0, 12, (1000, 562, 0, 300)),
    (211, 6, 'T18_E2', 0, 6, None),
    (217, 13, 'T19_F1F2', 0, 13, None),
    (230, 8, 'T20_F3', 0, 8, None),
]

# ── Canción (inicio episodio, entrada, salida, ganancia dB) ─────────────────────
SEG = [(0, 0.0, 12.5, 0), (12.5, 28.6, 36.1, -2),
       (20, 101.8, 113.8, -8), (32, 12.5, 28.5, 0),
       (48, 35.6, 45.7, 0), (58.1, 113.8, 115.7, -6),
       (60, 53.8, 61.8, -10),
       (68, 45.7, 53.9, 0), (76.2, 61.8, 68.6, -10), (83, 115.7, 120.7, -9),
       (88, 65.9, 93.9, 0),
       (116, 93.9, 101.8, 0), (123.9, 120.7, 122.0, -4), (125.2, 28.6, 33.4, -4),
       (130, 118.2, 130.2, 0),
       (142, 130.2, 136.9, 0), (148.7, 104.0, 106.3, -6),
       (151, 105.0, 111.0, -10),            # D1: cama; la línea "X is for… hmm?" la dice Ritter
       (157, 110.3, 115.3, -10),            # D2: cama; "Let's find out!" en voz de Dunni
       (162, 138.9, 142.6, 0), (165.7, 115.3, 119.6, -9),
       (170, 142.7, 144.8, 0), (172.1, 54.0, 56.9, -9),
       (175, 55.0, 60.0, -10),              # D5: Z regrabada (la cantada salía "Z, oh, gone")
       (180, 60.0, 65.0, -8),
       (185, 146.8, 165.0, 0), (203.2, 0.0, 7.8, -4),
       (211, 102.0, 108.0, -8), (217, 28.6, 35.6, -8),
       (224, 108.0, 114.0, -8), (230, 155.0, 165.0, -3)]

# ── Diálogos: (archivo, entrada, salida, en episodio, ganancia dB, texto subtítulo) ──
L = {
    'cango': ('tomi', 0.06, 2.8), 'letsgo': ('tomi', 3.9, 4.9), 'ttrain': ('tomi', 6.06, 7.45),
    'empty': ('ritter', 0.06, 1.55), 'findB': ('ritter', 2.62, 3.85), 'ball': ('ritter', 5.34, 6.72),
    'xhmm': ('ritter', 8.3, 10.35),
    'letters': ('lorry', 0.30, 1.62), 'ready': ('lorry', 2.30, 2.90), 'aboard': ('lorry', 4.30, 5.40),
    'afterC': ('lorry', 6.46, 7.85), 'haha': ('lorry', 14.5, 15.95), 'great': ('lorry', 16.85, 17.95),
    'findout': ('dunni', 0.14, 1.35), 'dunno': ('dunni', 2.62, 4.6), 'next': ('dunni', 5.74, 8.35),
    'tweet': ('dunni', 19.5, 20.24),
}
GROUP = {  # (tomi, ritter, dunni, lorry)
    'A': [('tomi', 8.7, 9.4), ('ritter', 11.5, 12.1), ('dunni', 9.5, 10.1)],
    'D': [('tomi', 10.54, 11.2), ('ritter', 13.18, 14.05), ('dunni', 11.5, 11.9)],
    '26': [('tomi', 12.26, 14.1), ('ritter', 14.86, 16.8), ('dunni', 12.62, 14.9)],
    'Z': [('tomi', 15.7, 17.6), ('ritter', 18.2, 19.8), ('dunni', 16.54, 18.35), ('lorry', 18.94, 20.6)],
}
DIA = [  # (clave, en episodio, subtítulo)
    ('cango', 0.8, 'Can we go now? Come on!'), ('empty', 6.6, 'The board is empty!'),
    ('letters', 9.3, "Let's find the letters!"), ('A', 14.2, 'A!'), ('ready', 17.3, 'Ready?'),
    ('aboard', 21.0, 'All aboard!'), ('letsgo', 27.0, "Let's go!"),
    ('findB', 60.5, 'Can you find B?'), ('ball', 66.1, 'B! Ball!'),
    ('afterC', 76.6, 'What comes after C?'), ('D', 82.6, 'D!'),
    ('ttrain', 140.7, 'T! Train!'), ('xhmm', 151.4, 'X is for… hmm?'), ('findout', 157.4, "Let's find out!"),
    ('Z', 175.4, 'Z is for zebra!'), ('26', 180.6, 'Twenty-six! We did it!'),
    ('haha', 211.6, 'Ha-ha, Mago!'), ('great', 217.8, 'Great job!'),
    ('dunno', 224.3, "Dunno? Let's find out!"), ('tweet', 227.4, 'Tweet-tweet!'),
    ('next', 230.6, 'Next time: Ten Little Balloons!'),
]
TICK = [(63.0, 66.0), (79.5, 82.5)]
DING = [66.0, 82.6, 180.6, 217.8]

# Letras cantadas (tiempo en la canción) → tarjeta en pantalla
LETTERS = [('A', 'apple', 37.6), ('B', 'ball', 39.66), ('C', 'cat', 41.72), ('D', 'dog', 43.82),
           ('E', 'egg', 45.98), ('F', 'fish', 48.18), ('G', 'goat', 50.08), ('H', 'hat', 52.62),
           ('I', 'igloo', 85.66), ('J', 'juice', 87.62), ('K', 'kite', 89.72), ('L', 'lion', 92.02),
           ('M', 'moon', 94.12), ('N', 'nest', 96.12), ('O', 'octopus', 98.16), ('P', 'pig', 100.16),
           ('Q', 'queen', 122.06), ('R', 'robot', 124.54), ('S', 'sun', 126.38), ('T', 'train', 128.34),
           ('U', 'umbrella', 130.5), ('V', 'van', 132.56), ('W', 'watermelon', 134.76),
           ('X', 'fox', 138.96), ('Y', 'yo-yo', 143.08)]
EMO = {'apple': '🍎', 'ball': '⚽', 'cat': '🐱', 'dog': '🐶', 'egg': '🥚', 'fish': '🐟', 'goat': '🐐', 'hat': '🎩',
       'igloo': '🧊', 'juice': '🧃', 'kite': '🪁', 'lion': '🦁', 'moon': '🌙', 'nest': '🪺', 'octopus': '🐙', 'pig': '🐷',
       'queen': '👑', 'robot': '🤖', 'sun': '☀️', 'train': '🚂', 'umbrella': '☂️', 'van': '🚐', 'watermelon': '🍉',
       'fox': '🦊', 'yo-yo': '🪀', 'zebra': '🦓'}


def song_to_ep(ts):
    for ep, a, b, g in SEG:
        if g == 0 and a <= ts < b:
            return ep + ts - a
    return None


CARDS = [(l, w, song_to_ep(t)) for l, w, t in LETTERS]
CARDS = [c for c in CARDS if c[2] is not None] + [('Z', 'zebra', 175.6)]
REVIEW = (185 + 147.18 - 146.8, 185 + 154.66 - 146.8)

tmp = tempfile.mkdtemp()


def run(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


# ── 1. Base de video ───────────────────────────────────────────────────────────
parts = []
for i, (t0, dur, src, a, b, crop) in enumerate(V):
    out = f'{tmp}/v{i:02d}.mp4'
    sp = dur / (b - a)
    vf = (f'crop={crop[0]}:{crop[1]}:{crop[2]}:{crop[3]},' if crop else '') + \
         f'scale={W}:{H}:flags=lanczos,setsar=1,setpts={sp:.5f}*(PTS-STARTPTS),fps={FPS},tpad=stop_mode=clone:stop_duration=1'
    run('-ss', str(a), '-t', str(b - a), '-i', f'{TK}/{src}.mp4', '-vf', vf, '-t', str(dur), '-an',
        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out)
    parts.append(out)
    print('video', src, flush=True)
open(f'{tmp}/v.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
base = f'{tmp}/base.mp4'
run('-f', 'concat', '-safe', '0', '-i', f'{tmp}/v.txt', '-c', 'copy', base)

# ── 2. Audio ───────────────────────────────────────────────────────────────────
song_parts = []
for i, (ep, a, b, g) in enumerate(SEG):
    nxt = SEG[i + 1][0] if i + 1 < len(SEG) else END
    dur = nxt - ep
    fn = f'{tmp}/s{i:02d}.wav'
    fade = f',afade=t=out:st={dur - 1.5}:d=1.5' if i == len(SEG) - 1 else f',afade=t=out:st={max(dur - 0.06, 0)}:d=0.06'
    run('-ss', str(a), '-t', str(dur), '-i', SONG, '-af',
        f'apad,atrim=0:{dur},volume={g}dB,afade=t=in:d=0.04{fade}', '-ar', '48000', '-ac', '2', fn)
    song_parts.append(fn)
open(f'{tmp}/s.txt', 'w').write(''.join(f"file '{p}'\n" for p in song_parts))
songbed = f'{tmp}/song.wav'
run('-f', 'concat', '-safe', '0', '-i', f'{tmp}/s.txt', '-af', f'apad,atrim=0:{TOTAL}', songbed)


def clip(name, a, b, out, pitch=1.0):
    af = f'atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={max(b - a - 0.06, 0)}:d=0.06'
    if pitch != 1.0:
        af += f',asetrate=48000*{pitch},aresample=48000'
    run('-i', f'{AU}/{name}.mp3', '-af', af, '-ar', '48000', '-ac', '2', out)


inputs, filt, k = [], [], 0
duck = []
for key, at, _ in DIA:
    if key in GROUP:
        for j, (n, a, b) in enumerate(GROUP[key]):
            fn = f'{tmp}/d_{key}_{j}.wav'
            clip(n, a, b, fn)
            inputs += ['-i', fn]
            filt.append(f'[{k + 1}]adelay={int((at + 0.02 * j) * 1000)}|{int((at + 0.02 * j) * 1000)},volume=0.8[x{k}]')
            k += 1
        duck.append((at, at + max(b - a for _, a, b in GROUP[key]) + 0.2))
    else:
        n, a, b = L[key]
        fn = f'{tmp}/d_{key}.wav'
        clip(n, a, b, fn, pitch=1.6 if key == 'tweet' else 1.0)
        inputs += ['-i', fn]
        filt.append(f'[{k + 1}]adelay={int(at * 1000)}|{int(at * 1000)},volume=1.5[x{k}]')
        k += 1
        duck.append((at, at + (b - a) + 0.2))
# tic-tac y ding sintetizados (sin samples externos)
for a, b in TICK:
    fn = f'{tmp}/tick_{a}.wav'
    run('-f', 'lavfi', '-i', f"aevalsrc='0.5*sin(2*PI*(if(lt(mod(t,0.5),0.25),1800,1400))*t)*exp(-60*mod(t,0.25))':s=48000:d={b - a}",
        '-ac', '2', fn)
    inputs += ['-i', fn]
    filt.append(f'[{k + 1}]adelay={int(a * 1000)}|{int(a * 1000)},volume=0.6[x{k}]')
    k += 1
for a in DING:
    fn = f'{tmp}/ding_{a}.wav'
    run('-f', 'lavfi', '-i', "aevalsrc='0.4*(sin(2*PI*1568*t)+0.5*sin(2*PI*2349*t))*exp(-4*t)':s=48000:d=1.2", '-ac', '2', fn)
    inputs += ['-i', fn]
    filt.append(f'[{k + 1}]adelay={int(a * 1000)}|{int(a * 1000)},volume=0.7[x{k}]')
    k += 1
# baja la canción 6 dB bajo cada diálogo
vol = '+'.join(f'between(t,{a - 0.15:.2f},{b:.2f})' for a, b in duck)
filt.insert(0, f"[0]volume='if({vol},0.5,1)':eval=frame[song]")
mix_in = '[song]' + ''.join(f'[x{i}]' for i in range(k))
filt.append(f'{mix_in}amix=inputs={k + 1}:normalize=0:dropout_transition=0,alimiter=limit=0.95,atrim=0:{TOTAL}[out]')
mix = f'{tmp}/mix.wav'
run('-i', songbed, *inputs, '-filter_complex', ';'.join(filt), '-map', '[out]', '-ar', '48000', '-ac', '2', mix)
print('audio ok', flush=True)

# ── 3. Gráficos ────────────────────────────────────────────────────────────────
_fc = {}


def F(size, path=TFONT):
    size = max(4, int(size))
    if (path, size) not in _fc:
        _fc[(path, size)] = ImageFont.truetype(path, size)
    return _fc[(path, size)]


EMOJI_FONT = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
_em = {}


def emoji(ch, size):
    key = (ch, int(size))
    if key not in _em:
        try:
            f = ImageFont.truetype(EMOJI_FONT, 109)
            im = Image.new('RGBA', (160, 160))
            ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor='mm')
            im = im.crop(im.getbbox())
        except Exception:
            im = Image.new('RGBA', (1, 1))
        s = max(2, int(size))
        _em[key] = im.resize((s, max(1, int(im.height * s / max(im.width, 1)))), Image.LANCZOS)
    return _em[key]


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def pill(im, text, cx, cy, size, fill, fg=NAVY, k=1.0, outline=NAVY):
    if k <= 0.02:
        return
    d = ImageDraw.Draw(im)
    f = F(size * k)
    w = d.textlength(text, font=f)
    h = size * k * 1.25
    d.rounded_rectangle((cx - w / 2 - 30 * k, cy - h / 2, cx + w / 2 + 30 * k, cy + h / 2), int(h / 2), fill=fill, outline=outline, width=max(2, int(6 * k)))
    d.text((cx, cy + 2 * k), text, font=f, fill=fg, anchor='mm')


def strip(im, n, lit_all=False, blink=None, t=0.0):
    d = ImageDraw.Draw(im, 'RGBA')
    cw = (W - 120) / 26
    y0 = H - cw - 30
    d.rounded_rectangle((44, y0 - 12, W - 44, H - 18), 18, fill=NAVY + (220,))
    for i, ch in enumerate(ABC):
        x = 60 + i * cw
        on = i < n
        col = YELLOW if (lit_all and on) or (blink == ch and int(t * 4) % 2 == 0) else (LIME if on else (40, 64, 140))
        d.rounded_rectangle((x + 3, y0, x + cw - 3, y0 + cw - 6), 8, fill=col)
        if on or blink == ch:
            d.text((x + cw / 2, y0 + cw / 2 - 2), ch, font=F(cw * 0.62), fill=NAVY, anchor='mm')


def letter_card(im, l, w, lt):
    k = endcard._back_out(lt / 0.35) * ease((2.0 - lt) / 0.3)
    if k <= 0.02:
        return
    cx, cy = W - 300, 380
    s = 440 * k
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), int(50 * k), fill=WHITE, outline=NAVY, width=max(3, int(10 * k)))
    d.text((cx - s * 0.18, cy - s * 0.12), l + l.lower(), font=F(190 * k), fill=NAVY, anchor='mm')
    e = emoji(EMO.get(w, ''), 130 * k)
    im.alpha_composite(e, (int(cx + s * 0.27 - e.width / 2), int(cy - s * 0.12 - e.height / 2)))
    if w == 'fox':
        f = F(84 * k)
        ww = d.textlength('fox', font=f)
        d.text((cx - ww / 2, cy + s * 0.33), 'fo', font=f, fill=NAVY, anchor='lm')
        d.text((cx - ww / 2 + d.textlength('fo', font=f), cy + s * 0.33), 'x', font=f, fill=RED, anchor='lm')
    else:
        d.text((cx, cy + s * 0.33), w, font=F(84 * k), fill=PINK if l in 'XYZ' else NAVY, anchor='mm')


def subtitle(im, text, lt, dur):
    k = endcard._back_out(lt / 0.25) * ease((dur - lt) / 0.25)
    pill(im, text, W / 2, H - 175, 58, WHITE, k=k)


def titles(im, t):
    if 0.4 <= t < 5.6:
        lt = t - 0.4
        fo = ease((5.2 - lt) / 0.5)
        im.alpha_composite(Image.new('RGBA', (W, H), NAVY + (int(120 * fo),)))
        endcard._paste_scaled(im, endcard._logo('logo_dunnos_kids', 520), W / 2, 230, endcard._back_out((lt - 0.1) / 0.5) * fo)
        k2 = endcard._back_out((lt - 0.7) / 0.5) * fo
        if k2 > 0.02:
            ImageDraw.Draw(im).text((W / 2, 500), 'El tren del ABC', font=F(130 * k2), fill=WHITE, anchor='mm', stroke_width=10, stroke_fill=NAVY)
            pill(im, 'The ABC Train', W / 2, 670, 70, LIME, k=k2)
            pill(im, 'EP.3', W / 2, 820, 60, YELLOW, k=endcard._back_out((lt - 1.2) / 0.4) * fo)


def card16(lt):
    c = Image.new('RGBA', (W, H), NAVY + (255,))
    d = ImageDraw.Draw(c)
    for i, (x, y, r, col) in enumerate(endcard.DOTS):
        x, y = x * W / 1080, y * H / 1920
        y += 10 * math.sin(lt * 3 + i)
        rr = r * endcard._back_out((lt - 0.05 * i) / 0.4)
        if rr > 0.5:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
    endcard._paste_scaled(c, endcard._logo('logo_dunnos_kids', 820), W / 2, 380, endcard._back_out((lt - 0.15) / 0.45))
    endcard._paste_scaled(c, endcard._logo('logo_ingles_individual', 480), W / 2, 660, endcard._back_out((lt - 0.55) / 0.4))
    k = endcard._back_out((lt - 0.95) / 0.4)
    pill(c, '¡Suscríbete!', W / 2, 880, 76, PINK, fg=WHITE, k=k * (1 + 0.04 * math.sin(lt * 7)), outline=WHITE)
    return c


DUR = {key: (L[key][2] - L[key][1]) if key in L else max(b - a for _, a, b in GROUP[key]) for key, _, _ in DIA}


def overlay(im, t):
    titles(im, t)
    if 12 <= t < 230:
        n = len([c for c in CARDS if c[2] <= t])
        if t >= 180:
            n = 26
        elif 14.2 <= t and n < 1:
            n = 1
        strip(im, n, lit_all=REVIEW[0] <= t < REVIEW[1] + 2 or 180 <= t < 185,
              blink='X' if 151 <= t < 162 else None, t=t)
    for l, w, at in CARDS:
        if at <= t < at + 2.0:
            letter_card(im, l, w, t - at)
    for key, at, text in DIA:
        dur = max(DUR[key] + 0.6, 1.4)
        if at <= t < at + dur and t >= 5.6:
            subtitle(im, text, t - at, dur)


dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
encp = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-i', mix, '-map', '0:v', '-map', '1:a', '-t', str(TOTAL), '-c:v', 'libx264', '-crf', '25', '-preset', 'medium',
                         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    t = n / FPS
    im = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
    overlay(im, t)
    encp.stdin.write(im.convert('RGB').tobytes())
    n += 1
    if n % 900 == 0:
        print('overlay', round(t), flush=True)
dec.wait()
for i in range(int(CARD * FPS)):
    encp.stdin.write(card16(i / FPS).convert('RGB').tobytes())
encp.stdin.close()
encp.wait()
print(OUT, n / FPS + CARD)
