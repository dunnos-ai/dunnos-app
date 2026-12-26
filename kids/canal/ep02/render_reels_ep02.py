"""Reels/Shorts 9:16 del EP02 (1080×1920, 30 fps, H.264 + AAC), cortados del capítulo ya montado.

Uso: python3 render_reels_ep02.py <fuente.ttf> [número de reel…]

Cada reel toma uno o más tramos del capítulo (con su audio, karaoke e íconos), los pone
grandes al centro sobre el mismo video desenfocado, con banda superior (logo + título)
y una frase grande abajo; cierra con la tarjeta de marca de endcard.py.
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
import endcard  # noqa: E402

FONT = sys.argv[1]
ONLY = [int(x) for x in sys.argv[2:]]
EP = f'{HERE}/hello_whats_your_name_ep02.mp4'
T = json.load(open(f'{HERE}/tiempos_ep02.json'))
W, H, FPS = 1080, 1920, 30
FW, FH = 1350, 760          # el 16:9 escalado; se recorta al centro a 1080 de ancho
FY = 560
NAVY, LIME, PINK, YELLOW, WHITE = endcard.NAVY, endcard.LIME, endcard.PINK, endcard.YELLOW, endcard.WHITE
S, PRA, REP, FIN = T['T_SONG'], T['T_PRA'], T['T_REP'], T['T_FIN']

REELS = [
    ('reel01_oops_bobi', 'Oops! My name is…', 'Try again!', [(S + 52.4, S + 70.0), (PRA + 4.0, PRA + 10.0)]),
    ('reel02_hola_soy_stella', "Hello! I'm Stella!", 'Say hello!', [(31.0, 43.0), (S + 10.0, S + 27.0)]),
    ('reel03_how_old_are_you', 'How old are you?', "I'm five! I'm six!", [(S + 95.2, S + 108.8), (PRA + 10.0, PRA + 17.0)]),
    ('reel04_pop_the_balloons', 'Pop the balloons!', 'One, two, three!', [(S + 78.4, S + 95.2)]),
    ('reel05_repeat_after_stella', 'Repeat after Stella!', 'Your turn!', [(REP, PRA)]),
    ('reel06_bye_bye_rosita', 'Bye-bye, Rosita!', 'Nice to meet you!', [(S + 112.8, S + 130.0), (FIN + 6.5, FIN + 12.0)]),
]

FIT = {'reel05_repeat_after_stella'}   # se muestra el cuadro 16:9 completo (texto a la derecha)


def f(size):
    return ImageFont.truetype(FONT, max(4, int(size)))


def run(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


TOP = Image.new('RGBA', (W, H), (0, 0, 0, 0))
_d = ImageDraw.Draw(TOP)
for y in range(FY):
    _d.line((0, y, W, y), fill=NAVY + (int(215 * (1 - y / FY) ** 0.5),))
for y in range(FY + FH, H):
    _d.line((0, y, W, y), fill=NAVY + (int(200 * ((y - FY - FH) / (H - FY - FH)) ** 0.6),))


def overlay(im, lt, title, tag):
    im.alpha_composite(TOP)
    d = ImageDraw.Draw(im)
    endcard._paste_scaled(im, endcard._logo('logo_dunnos_kids', 420), W / 2, 150, endcard._back_out(lt / 0.5))
    k = endcard._back_out((lt - 0.3) / 0.5)
    if k > 0.02:
        ft = f(92 * k)
        while d.textlength(title, font=ft) > W - 80:
            ft = f(ft.size - 4)
        d.text((W / 2, 390), title, font=ft, fill=WHITE, anchor='mm', stroke_width=8, stroke_fill=NAVY)
    k = endcard._back_out((lt - 0.8) / 0.5) * (1 + 0.04 * math.sin(lt * 6))
    if k > 0.02:
        ft = f(84 * k)
        tw = d.textlength(tag, font=ft)
        hw, hh = tw / 2 + 50 * k, 66 * k
        d.rounded_rectangle((W / 2 - hw, 1560 - hh, W / 2 + hw, 1560 + hh), radius=hh, fill=YELLOW, outline=WHITE, width=6)
        d.text((W / 2, 1566), tag, font=ft, fill=NAVY, anchor='mm')
        d.text((W / 2, 1720), 'Dunnos Kids · Inglés para niños', font=f(44), fill=WHITE, anchor='mm')


for idx, (name, title, tag, cuts) in enumerate(REELS, 1):
    if ONLY and idx not in ONLY:
        continue
    tmp = tempfile.mkdtemp()
    parts = []
    for i, (a, b) in enumerate(cuts):
        out = f'{tmp}/c{i}.mp4'
        run('-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', EP, '-filter_complex',
            f'[0:v]fps={FPS},split[x][y];[x]scale=-2:{H},crop={W}:{H},boxblur=30:3,eq=brightness=-0.08:saturation=1.2[bg];' +
            (f'[y]scale={W}:608,setsar=1[fg];[bg][fg]overlay=0:{FY + 76},setsar=1[v];' if name in FIT else
             f'[y]scale={FW}:{FH},crop={W}:{FH},setsar=1[fg];[bg][fg]overlay=0:{FY},setsar=1[v];') +
            f'[0:a]afade=t=in:d=0.15,afade=t=out:st={max(0, b - a - 0.2):.3f}:d=0.2,aresample=48000[au]',
            '-map', '[v]', '-map', '[au]', '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', '-preset', 'fast',
            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out)
        parts.append(out)
    with open(f'{tmp}/l.txt', 'w') as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    base = f'{tmp}/base.mp4'
    run('-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', base)
    run('-i', base, '-vn', '-c:a', 'pcm_s16le', f'{tmp}/a.wav')
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', base]))
    total = dur + endcard.CARD
    OUT = f'{HERE}/reels/{name}.mp4'
    os.makedirs(f'{HERE}/reels', exist_ok=True)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-i', f'{tmp}/a.wav', '-filter_complex', f'[1:a]apad=whole_dur={total}[a]', '-map', '0:v', '-map', '[a]',
                            '-t', f'{total:.3f}', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    n, last = 0, None
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        im = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
        overlay(im, n / FPS, title, tag)
        last = im
        enc.stdin.write(im.convert('RGB').tobytes())
        n += 1
    t0 = n / FPS
    for i in range(round(endcard.CARD * FPS)):
        enc.stdin.write(endcard.compose(t0 + i / FPS, t0, last, FONT).convert('RGB').tobytes())
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(OUT, round(total, 1), flush=True)
