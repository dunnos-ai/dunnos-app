"""Short vertical del coro del EP01 "Good Morning, Sun!" (1080×1920, 30 fps, H.264 + AAC).

Uso: python3 render_short_coro.py <fuente.ttf> <salida.mp4>

Toma la parte final de la canción (94.6 s → 120 s: coro, coro, "Your turn! Good morning, sun!")
y la cubre con las tomas del EP01 en un cuadro central 1:1 sobre el mismo video desenfocado.
Encima: título, letra karaoke y el gran "Good morning, sun!". Cierra con la tarjeta de marca.
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import endcard  # noqa: E402

FONT, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
S0, S1 = 94.6, 120.0          # tramo de la canción
CARD = endcard.CARD
NAVY, LIME, PINK, YELLOW, WHITE = endcard.NAVY, endcard.LIME, endcard.PINK, endcard.YELLOW, endcard.WHITE
tmp = tempfile.mkdtemp()
FY = 400                      # arriba del cuadro central 1080×1080

# (inicio en la canción, fin, toma, segundo dentro de la toma)
SEGS = [(94.6, 106.6, 'toma_cocina.mp4', 0.0),
        (106.6, 112.9, 'toma_nico.mp4', 4.2),
        (112.9, 120.0, 'toma_despertar.mp4', 4.6)]


def f(size):
    return ImageFont.truetype(FONT, size)


def run(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


parts = []
for i, (a, b, src, ss) in enumerate(SEGS):
    out = f'{tmp}/s{i}.mp4'
    run('-ss', str(ss), '-i', f'{HERE}/{src}', '-filter_complex',
        f'[0:v]fps={FPS},tpad=stop_mode=clone:stop_duration=4,split[a][b];'
        f'[a]scale=-2:{H},crop={W}:{H},boxblur=30:3,eq=brightness=-0.06:saturation=1.2[bg];'
        f'[b]crop=1080:1080:420:0,setsar=1[fg];[bg][fg]overlay=0:{FY},setsar=1[v]',
        '-map', '[v]', '-t', str(b - a), '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', '-preset', 'fast',
        '-pix_fmt', 'yuv420p', '-an', out)
    parts.append(out)
with open(f'{tmp}/l.txt', 'w') as fh:
    fh.writelines(f"file '{p}'\n" for p in parts)
base = f'{tmp}/base.mp4'
run('-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', base)

# Letra en líneas (cortes en . / !)
words = [w for w in json.load(open(f'{HERE}/letra_tiempos.json'))['words'] if w['start'] >= S0 - 0.5]
for i, w in enumerate(words):
    nxt = words[i + 1]['start'] if i + 1 < len(words) else w['start'] + 0.8
    w['end'] = min(nxt, w['start'] + 0.9)
lines, cur = [], []
for w in words:
    if cur and w['start'] - cur[-1]['end'] > 1.0:
        lines.append(cur)
        cur = []
    cur.append(w)
    if w['text'][-1] in '.!':
        lines.append(cur)
        cur = []
if cur:
    lines.append(cur)
LF = f(78)
BIG_AT = 112.9


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def karaoke(im, t):
    if t >= BIG_AT:
        return
    for k, ln in enumerate(lines):
        a, b = ln[0]['start'] - 0.35, ln[-1]['end'] + 0.5
        if k + 1 < len(lines):
            b = min(b, lines[k + 1][0]['start'] - 0.35)
        if a <= t < b:
            break
    else:
        return
    d = ImageDraw.Draw(im)
    sp = d.textlength(' ', font=LF)
    ws = [d.textlength(w['text'], font=LF) for w in ln]
    # parte la línea en dos renglones si no cabe
    rows, row, wd = [], [], 0
    for w, ww in zip(ln, ws):
        if row and wd + sp + ww > W - 140:
            rows.append(row)
            row, wd = [], 0
        wd += (sp if row else 0) + ww
        row.append((w, ww))
    rows.append(row)
    a_in = ease((t - a) / 0.2)
    for r, row in enumerate(rows):
        total = sum(ww for _, ww in row) + sp * (len(row) - 1)
        y = 1640 + r * 104 + 30 * (1 - a_in)
        d.rounded_rectangle((W / 2 - total / 2 - 40, y - 56, W / 2 + total / 2 + 40, y + 52), radius=54, fill=NAVY)
        x = W / 2 - total / 2
        for w, ww in row:
            now = w['start'] <= t < w['end']
            col = YELLOW if now else (WHITE if w['start'] <= t else (170, 185, 225))
            lift = -8 * math.sin(min(1, (t - w['start']) / 0.25) * math.pi) if now else 0
            d.text((x, y + lift), w['text'], font=LF, fill=col, anchor='lm')
            x += ww + sp


TOPBAND = Image.new('RGBA', (W, H), (0, 0, 0, 0))
_td = ImageDraw.Draw(TOPBAND)
for _y in range(FY):
    _td.line((0, _y, W, _y), fill=NAVY + (int(200 * (1 - _y / FY) ** 0.6),))


def overlay(im, t):
    lt = t - S0
    im.alpha_composite(TOPBAND)
    d = ImageDraw.Draw(im)
    endcard._paste_scaled(im, endcard._logo('logo_dunnos_kids', 420), W / 2, 130, endcard._back_out(lt / 0.5))
    k = endcard._back_out((lt - 0.3) / 0.5)
    if k > 0.02:
        d.text((W / 2, 300), 'Good Morning, Sun!', font=f(int(96 * k)), fill=WHITE, anchor='mm', stroke_width=8, stroke_fill=NAVY)
    karaoke(im, t)
    if t >= BIG_AT:
        k = endcard._back_out((t - BIG_AT) / 0.5)
        pulse = 1 + 0.05 * math.sin((t - BIG_AT) * 8)
        if k > 0.02:
            d.text((W / 2, 1620), 'Good morning,', font=f(int(120 * k * pulse)), fill=YELLOW, anchor='mm', stroke_width=10, stroke_fill=NAVY)
            d.text((W / 2, 1760), 'sun!', font=f(int(150 * k * pulse)), fill=YELLOW, anchor='mm', stroke_width=12, stroke_fill=NAVY)


total = (S1 - S0) + CARD
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-ss', str(S0), '-i', f'{HERE}/cancion_good_morning_sun.mp3', '-filter_complex',
                       f'[1:a]afade=t=in:d=0.3,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={total}[a]',
                       '-map', '0:v', '-map', '[a]', '-t', str(total), '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                       '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n, last = 0, None
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    im = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
    overlay(im, S0 + n / FPS)
    last = im
    enc.stdin.write(im.convert('RGB').tobytes())
    n += 1
t0 = n / FPS
for i in range(round(CARD * FPS)):
    t = t0 + i / FPS
    enc.stdin.write(endcard.compose(t, t0, last, FONT).convert('RGB').tobytes())
enc.stdin.close()
enc.wait()
dec.wait()
print(OUT, (n + round(CARD * FPS)) / FPS)
