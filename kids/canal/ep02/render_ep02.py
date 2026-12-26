"""EP02 · "Hello, What's Your Name?" — capítulo largo 16:9 (1920×1080, 30 fps, H.264 + AAC), ~5 min.

Uso: python3 render_ep02.py <fuente.ttf> <salida.mp4>

Partes: historia (tomas A–D con su propio audio) → título → canción con karaoke (tomas en
silencio) → "Repeat after Stella" (frases de la canción con pausas) → práctica con Keen
(voz ElevenLabs y pausas para contestar) → "Sing again!" (segunda vuelta del coro) →
final con Rosita (toma H) → cierre de Dunni con adelanto del EP.3 → tarjeta de marca.
Encima van los efectos para enganchar (íconos Noto Color Emoji animados, palabras
BOING!/OOPS!/POP!, gafetes con nombres, números) y subtítulos de lo que se dice.
"""
import json, math, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
CANAL = os.path.join(HERE, '..')
sys.path.insert(0, CANAL)
import endcard  # noqa: E402

FONT, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1920, 1080, 30
SONG, BED = f'{HERE}/cancion_ep02.mp3', f'{HERE}/fondo_musical_ep02.mp3'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
NAVY, LIME, PINK, YELLOW, WHITE = endcard.NAVY, endcard.LIME, endcard.PINK, endcard.YELLOW, endcard.WHITE
tmp = tempfile.mkdtemp()
V = f'{HERE}/voces'


def P(name):
    return os.path.join(HERE, name)


# ── Línea de tiempo ───────────────────────────────────────────────────
SEGS, AUD, SONGWIN = [], [], []   # SONGWIN: (T inicio, s0, s1) de la canción con karaoke
T = 0.0


def seg(dur, kind, src=None, **o):
    global T
    SEGS.append((T, T + dur, kind, src, o))
    T += dur
    return T - dur


def aud(path, at, ss=0.0, dur=None, gain=0.0, norm=False):
    AUD.append(dict(path=path, at=at, ss=ss, dur=dur, gain=gain, norm=norm))


# 1. Historia (cada toma con su audio)
for t_ in 'A':
    aud(P('toma_A.mp4'), seg(12, 'clip', 'toma_A.mp4'), norm=True)
T_TITLE = seg(7, 'still', 'paneles/fondo_salon.jpg', z0=1.0, z1=1.1)
for t_ in 'BCD':
    aud(P(f'toma_{t_}.mp4'), seg(12, 'clip', f'toma_{t_}.mp4'), norm=True)
T_STORY_END = T
aud(BED, 0.0, dur=T_STORY_END, gain=-17)

# 2. La canción (0–130 s), tomas en silencio
T_SONG = T
SONG_PLAN = [(10.2, 'still', 'paneles/fondo_salon.jpg', dict(z0=1.1, z1=1.0)),
             (12.0, 'clip', 'toma_C.mp4', {}), (8.0, 'laststill', 'toma_C.mp4', dict(z0=1.0, z1=1.12)),
             (5.3, 'still', 'paneles/panel_B.jpg', dict(z0=1.12, z1=1.0)), (12.0, 'clip', 'toma_B.mp4', {}),
             (5.4, 'still', 'paneles/panel_C.jpg', dict(z0=1.0, z1=1.1)), (12.0, 'clip', 'toma_E.mp4', {}),
             (5.1, 'laststill', 'toma_E.mp4', dict(z0=1.1, z1=1.0)), (8.5, 'clip', 'toma_D.mp4', {}),
             (12.0, 'clip', 'toma_G.mp4', {}), (5.0, 'laststill', 'toma_G.mp4', dict(z0=1.0, z1=1.1)),
             (12.0, 'clip', 'toma_F.mp4', {}), (5.5, 'laststill', 'toma_F.mp4', dict(z0=1.1, z1=1.0)),
             (12.0, 'clip', 'toma_H.mp4', {}), (5.0, 'laststill', 'toma_H.mp4', dict(z0=1.0, z1=1.12))]
for d_, k_, s_, o_ in SONG_PLAN:
    seg(d_, k_, s_, **o_)
SONG_LEN = T - T_SONG
aud(SONG, T_SONG, 0.0, SONG_LEN)
SONGWIN.append((T_SONG, 0.0, SONG_LEN))

# 3. Repeat after Stella: frases de la canción + pausa para repetir
PHRASES = [("What's your name?", 35.85, 37.6), ('My name is Stella!', 44.4, 46.2),
           ('Nice to meet you!', 48.7, 50.45), ('How old are you?', 95.55, 97.45), ('I am five!', 97.6, 98.65)]
PAUSE = 3.2
REP = []   # (t0 relativo, t1, texto, fase)
t = 5.2
for txt, s0, s1 in PHRASES:
    REP.append((t, t + (s1 - s0), txt, 'listen'))
    REP.append((t + (s1 - s0), t + (s1 - s0) + PAUSE, txt, 'say'))
    t += (s1 - s0) + PAUSE
REP_LEN = t + 1.8
T_REP = seg(REP_LEN, 'practice', 'paneles/panel_C.jpg', events='rep')
aud(f'{V}/keen_repeat.mp3', T_REP + 0.4, gain=3)
for (t0, t1, txt, ph), (_, s0, s1) in zip([r for r in REP if r[3] == 'listen'], PHRASES):
    aud(SONG, T_REP + t0, s0, s1 - s0)
aud(BED, T_REP, 10.0, REP_LEN, gain=-20)

# 4. Práctica con Keen
PRA = [(0.3, 'keen_turno', 3.4), (4.2, 'keen_name', 1.65), (10.0, 'keen_old', 2.85), (17.0, 'keen_nice', 2.77)]
PRA_LEN = 21.5
T_PRA = seg(PRA_LEN, 'practice', 'LAST:toma_B.mp4', events='pra')
for t0, name, _ in PRA:
    aud(f'{V}/{name}.mp3', T_PRA + t0, gain=3)
aud(BED, T_PRA, 40.0, PRA_LEN, gain=-20)

# 5. Sing again! (coros y puente: 78.5–130)
T_AGAIN = T
for d_, k_, s_, o_ in [(12.0, 'clip', 'toma_C.mp4', {}), (5.0, 'still', 'paneles/panel_A.jpg', dict(z0=1.0, z1=1.12)),
                       (12.0, 'clip', 'toma_G.mp4', {}), (5.5, 'still', 'paneles/panel_F.jpg', dict(z0=1.12, z1=1.0)),
                       (12.0, 'clip', 'toma_E.mp4', {}), (5.0, 'laststill', 'toma_E.mp4', dict(z0=1.0, z1=1.1))]:
    seg(d_, k_, s_, **o_)
aud(SONG, T_AGAIN, 78.5, T - T_AGAIN)
SONGWIN.append((T_AGAIN, 78.5, 78.5 + T - T_AGAIN))

# 6. Final con Rosita (toma H con su audio) y cierre de Dunni
T_FIN = seg(12, 'clip', 'toma_H.mp4')
aud(P('toma_H.mp4'), T_FIN, norm=True)
aud(BED, T_FIN, 60.0, 12, gain=-20)
T_DUNNI = seg(8, 'laststill', 'toma_A.mp4', z0=1.0, z1=1.15)
aud(f'{V}/dunni_next.mp3', T_DUNNI + 0.6, gain=3)
aud(BED, T_DUNNI, 72.0, 8, gain=-18)
CARD = 3.0
T_CARD = seg(CARD, 'card')
TOTAL = T


# ── Utilidades ────────────────────────────────────────────────────────
_fc = {}


def f(size):
    size = max(4, int(size))
    if size not in _fc:
        _fc[size] = ImageFont.truetype(FONT, size)
    return _fc[size]


_em = {}


def emoji(ch):
    if ch not in _em:
        fe = ImageFont.truetype(EMOJI, 109)
        im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((80, 80), ch, font=fe, embedded_color=True, anchor='mm')
        _em[ch] = im.crop(im.getbbox())
    return _em[ch]


def run(*a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)


def enc(out):
    return ['-r', str(FPS), '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-an', out]


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def pipe(n, frame, out):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *enc(out)], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg falló: ' + out)


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def kenburns(img, dur, z0, z1, out):
    base = cover(img.convert('RGB'), W, H).resize((W * 2, H * 2), Image.LANCZOS)

    def fr(t):
        z = z0 + (z1 - z0) * ease(t / dur)
        cw, ch = W * 2 / z, H * 2 / z
        x, y = (W * 2 - cw) / 2, (H * 2 - ch) / 2
        return base.resize((W, H), Image.BILINEAR, box=(x, y, x + cw, y + ch))
    pipe(round(dur * FPS), fr, out)


def last_frame(src):
    p = f'{tmp}/last_{os.path.basename(src)}.png'
    if not os.path.exists(p):
        run('-sseof', '-0.15', '-i', src, '-frames:v', '1', p)
    return Image.open(p)


def star(d, x, y, s, fill=YELLOW):
    pts = [(x + (s if j % 2 == 0 else s * 0.45) * math.cos(j * math.pi / 5 - math.pi / 2),
            y + (s if j % 2 == 0 else s * 0.45) * math.sin(j * math.pi / 5 - math.pi / 2)) for j in range(10)]
    d.polygon(pts, fill=fill, outline=NAVY)


def mic(d, cx, cy, s, col):
    d.rounded_rectangle((cx - 34 * s, cy - 80 * s, cx + 34 * s, cy + 20 * s), radius=34 * s, fill=col)
    d.arc((cx - 58 * s, cy - 40 * s, cx + 58 * s, cy + 50 * s), 0, 180, fill=col, width=int(12 * s))
    d.line((cx, cy + 50 * s, cx, cy + 90 * s), fill=col, width=int(12 * s))
    d.line((cx - 40 * s, cy + 90 * s, cx + 40 * s, cy + 90 * s), fill=col, width=int(12 * s))


def pill(im, text, cx, cy, size, fill, fg=NAVY, k=1.0, outline=NAVY):
    if k < 0.03:
        return
    d = ImageDraw.Draw(im)
    ft = f(size * k)
    tw = d.textlength(text, font=ft)
    hw, hh = tw / 2 + 0.55 * size * k, 0.72 * size * k
    d.rounded_rectangle((cx - hw, cy - hh, cx + hw, cy + hh), radius=hh, fill=fill, outline=outline, width=max(2, int(7 * k)))
    d.text((cx, cy + 0.06 * size * k), text, font=ft, fill=fg, anchor='mm')


# ── Escenas de práctica (fondo + tarjeta con el personaje + textos) ───
def practice(dur, src, mode, out):
    img = last_frame(P(src[5:])) if src.startswith('LAST:') else Image.open(P(src))
    img = img.convert('RGB')
    bg = cover(img, W, H).filter(ImageFilter.GaussianBlur(26))
    bg = Image.blend(bg, Image.new('RGB', (W, H), (255, 214, 90) if mode == 'rep' else (150, 220, 120)), 0.45).convert('RGBA')
    cw, ch = 820, 600
    card = cover(img, cw - 24, ch - 24)
    frame = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rounded_rectangle((0, 0, cw - 1, ch - 1), radius=48, fill=WHITE)
    mask = Image.new('L', (cw - 24, ch - 24), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 25, ch - 25), radius=38, fill=255)
    frame.paste(card, (12, 12), mask)
    beat = 60 / 112
    RX = 1390

    def fr(lt):
        im = bg.copy()
        b = abs(math.sin(math.pi * lt / beat))
        k_in = endcard._back_out(lt / 0.5)
        s = 0.96 + 0.04 * b
        fw = frame.resize((int(cw * s * k_in) or 1, int(ch * s * k_in) or 1))
        im.alpha_composite(fw, (int(520 - fw.width / 2), int(560 - fw.height / 2 - 14 * b)))
        d = ImageDraw.Draw(im)
        if mode == 'rep':
            k = endcard._back_out((lt - 0.2) / 0.45)
            d.text((RX, 150), 'Repeat after Stella!', font=f(84 * k), fill=NAVY, anchor='mm', stroke_width=7, stroke_fill=WHITE)
            for t0, t1, txt, ph in REP:
                if t0 <= lt < t1:
                    kk = endcard._back_out((lt - t0) / 0.35)
                    if ph == 'listen':
                        im.alpha_composite(emoji_scaled('👂', 120 * kk), (int(RX - 60 * kk), int(300 - 60 * kk)))
                        pill(im, txt, RX, 560, 78, YELLOW, k=kk)
                    else:
                        pill(im, txt, RX, 560, 78, WHITE, k=1.0)
                        d.text((RX, 360), 'Your turn!', font=f(96 * kk), fill=PINK, anchor='mm', stroke_width=8, stroke_fill=WHITE)
                        mic(d, RX, 820, 1.0 + 0.12 * math.sin(lt * 12), PINK)
            if lt > REP_LEN - 1.8:
                kk = endcard._back_out((lt - (REP_LEN - 1.8)) / 0.4)
                pill(im, 'Great job!', RX, 560, 100, PINK, fg=WHITE, k=kk, outline=WHITE)
                for i in range(7):
                    a = i / 7 * 2 * math.pi + lt
                    star(d, RX + 360 * math.cos(a), 560 + 200 * math.sin(a), 28 * kk)
        else:
            k = endcard._back_out((lt - 0.3) / 0.45)
            d.text((RX, 150), 'Your turn!', font=f(110 * k), fill=NAVY, anchor='mm', stroke_width=8, stroke_fill=WHITE)
            if 4.2 <= lt < 10.0:
                kk = endcard._back_out((lt - 4.2) / 0.35)
                pill(im, "What's your name?", RX, 420, 76, YELLOW, k=kk)
                if lt >= 5.9:
                    k2 = endcard._back_out((lt - 5.9) / 0.35)
                    pill(im, 'My name is ____!', RX, 640, 70, WHITE, k=k2)
                    mic(d, RX, 870, 1.0 + 0.12 * math.sin(lt * 12), PINK)
            if 10.0 <= lt < 17.0:
                kk = endcard._back_out((lt - 10.0) / 0.35)
                if lt < 11.4:
                    pill(im, 'Great!', RX, 420, 90, PINK, fg=WHITE, k=kk, outline=WHITE)
                else:
                    pill(im, 'How old are you?', RX, 420, 76, YELLOW, k=endcard._back_out((lt - 11.4) / 0.35))
                if lt >= 12.9:
                    k2 = endcard._back_out((lt - 12.9) / 0.35)
                    pill(im, "I'm ___!", RX - 120, 660, 76, WHITE, k=k2)
                    hand = emoji_scaled('🖐️', 170 * k2)
                    im.alpha_composite(hand, (int(RX + 210 - hand.width / 2), int(660 - hand.height / 2 + 10 * math.sin(lt * 8))))
                    mic(d, RX, 900, 0.85 + 0.1 * math.sin(lt * 12), PINK)
            if lt >= 17.0:
                kk = endcard._back_out((lt - 17.0) / 0.4)
                pill(im, 'Wonderful!', RX, 440, 96, PINK, fg=WHITE, k=kk, outline=WHITE)
                pill(im, 'Nice to meet you!', RX, 660, 70, YELLOW, k=endcard._back_out((lt - 18.2) / 0.4))
                for i in range(6):
                    a = i / 6 * 2 * math.pi + lt * 1.3
                    e = emoji_scaled('⭐' if i % 2 else '❤️', 70 * kk)
                    im.alpha_composite(e, (int(RX + 380 * math.cos(a) - e.width / 2), int(550 + 260 * math.sin(a) - e.height / 2)))
        return im
    pipe(round(dur * FPS), fr, out)


def emoji_scaled(ch, size):
    e = emoji(ch)
    size = max(2, int(size))
    return e.resize((size, max(1, int(e.height * size / e.width))), Image.LANCZOS)


def card16(lt):
    c = Image.new('RGBA', (W, H), NAVY + (255,))
    d = ImageDraw.Draw(c)
    for i, (x, y, r, col) in enumerate(endcard.DOTS):
        x, y = x * W / 1080, y * H / 1920
        k = endcard._back_out((lt - 0.05 * i) / 0.4)
        y += 10 * math.sin(lt * 3 + i)
        rr = r * k
        if rr > 0.5:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col)
    endcard._paste_scaled(c, endcard._logo('logo_dunnos_kids', 820), W / 2, 380, endcard._back_out((lt - 0.15) / 0.45))
    endcard._paste_scaled(c, endcard._logo('logo_ingles_individual', 480), W / 2, 660, endcard._back_out((lt - 0.55) / 0.4))
    k = endcard._back_out((lt - 0.95) / 0.4)
    if k > 0.01:
        pill(c, '¡Suscríbete!', W / 2, 880, 76, PINK, fg=WHITE, k=k * (1 + 0.04 * math.sin(lt * 7)), outline=WHITE)
    fo = min(1.0, (CARD - lt) / 0.35)
    if fo < 1:
        c = Image.blend(Image.new('RGBA', (W, H), (255, 255, 255, 255)), c, max(0.0, fo))
    return c


# ── 1. Base de imagen ─────────────────────────────────────────────────
parts = []
for i, (a, b, kind, src, o) in enumerate(SEGS):
    dur, out = b - a, f'{tmp}/seg{i:02d}.mp4'
    print(f'{a:6.1f}–{b:6.1f} {kind} {src or ""}', flush=True)
    if kind == 'clip':
        run('-i', P(src), '-t', str(dur), '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,tpad=stop_mode=clone:stop_duration=2', '-t', str(dur), *enc(out))
    elif kind == 'still':
        kenburns(Image.open(P(src)), dur, o['z0'], o['z1'], out)
    elif kind == 'laststill':
        kenburns(last_frame(P(src)), dur, o['z0'], o['z1'], out)
    elif kind == 'practice':
        practice(dur, src, o['events'], out)
    elif kind == 'card':
        pipe(round(dur * FPS), card16, out)
    parts.append(out)
with open(f'{tmp}/list.txt', 'w') as fh:
    fh.writelines(f"file '{p}'\n" for p in parts)
base = f'{tmp}/base.mp4'
run('-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', base)

# ── 2. Audio: mezcla de tomas, canción, voces y fondo ─────────────────
ins, flt = [], []
for i, a in enumerate(AUD):
    ins += ['-i', a['path']]
    ch = f'[{i}:a]atrim=start={a["ss"]}' + (f':duration={a["dur"]}' if a['dur'] else '') + ',asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo'
    if a['norm']:
        ch += ',loudnorm=I=-16:TP=-2:LRA=11,aresample=48000'
    if a['dur'] and a['path'] == BED:
        ch += f',afade=t=in:d=0.6,afade=t=out:st={max(0, a["dur"] - 0.8)}:d=0.8'
    ch += f',volume={a["gain"]}dB,adelay={int(a["at"] * 1000)}|{int(a["at"] * 1000)}[a{i}]'
    flt.append(ch)
flt.append(''.join(f'[a{i}]' for i in range(len(AUD))) + f'amix=inputs={len(AUD)}:normalize=0:dropout_transition=0,apad=whole_dur={TOTAL},atrim=duration={TOTAL},'
           'loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[mix]')
mix = f'{tmp}/mix.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-stream_loop', '0', *ins, '-filter_complex', ';'.join(flt), '-map', '[mix]', mix], check=True)

# ── 3. Capa de efectos, karaoke y subtítulos ──────────────────────────
words = json.load(open(P('letra_tiempos.json')))['words']
for i, w in enumerate(words):
    nxt = words[i + 1]['start'] if i + 1 < len(words) else w['start'] + 0.8
    w['end'] = min(nxt, w['start'] + 0.9)
lines, cur = [], []
for w in words:
    if cur and w['start'] - cur[-1]['end'] > 1.0:
        lines.append(cur)
        cur = []
    cur.append(w)
    if w['text'][-1] in '.!?':
        lines.append(cur)
        cur = []
if cur:
    lines.append(cur)
LF = f(66)


def song_time(t):
    for t0, s0, s1 in SONGWIN:
        if t0 <= t < t0 + (s1 - s0):
            return s0 + t - t0
    return None


def karaoke(im, t):
    st = song_time(t)
    if st is None:
        return
    for k, ln in enumerate(lines):
        a, b = ln[0]['start'] - 0.35, ln[-1]['end'] + 0.5
        if k + 1 < len(lines):
            b = min(b, lines[k + 1][0]['start'] - 0.35)
        if a <= st < b:
            break
    else:
        return
    d = ImageDraw.Draw(im)
    texts = [w['text'] for w in ln]
    sp = d.textlength(' ', font=LF)
    ws = [d.textlength(x, font=LF) for x in texts]
    total = sum(ws) + sp * (len(ws) - 1)
    a_in = ease((st - a) / 0.2)
    y = 975 + 30 * (1 - a_in)
    over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    od.rounded_rectangle((W / 2 - total / 2 - 44, y - 58, W / 2 + total / 2 + 44, y + 54), radius=56, fill=NAVY + (int(215 * a_in),))
    x = W / 2 - total / 2
    for w, ww in zip(ln, ws):
        on, now = w['start'] <= st, w['start'] <= st < w['end']
        col = YELLOW if now else (WHITE if on else (170, 185, 225))
        lift = -9 * math.sin(min(1, (st - w['start']) / 0.25) * math.pi) if now else 0
        od.text((x, y + lift), w['text'], font=LF, fill=col + (int(255 * a_in),), anchor='lm')
        x += ww + sp
    im.alpha_composite(over)


# Subtítulos de lo que dicen en las tomas (aprox. por la coreografía pedida)
SUBS = [(9.0, 12.0, "Dunno? Who's coming today?"), (T_TITLE + 7 + 9.8, T_TITLE + 7 + 12, 'Today is Hello Day!'),
        (31.0 + 3.0, 31.0 + 6.5, 'Hello! My name is Stella!'), (43.0 + 6.0, 43.0 + 9.2, "It's okay! Come in!"),
        (T_FIN + 7.0, T_FIN + 10.0, 'Tweet! Bye-bye!'), (T_FIN + 10.0, T_FIN + 12.0, 'Bye-bye!'),
        (T_DUNNI + 0.6, T_DUNNI + 2.6, "Dunno? What's next?"), (T_DUNNI + 4.6, T_DUNNI + 7.8, 'See you next time! Bye-bye!')]


def subs(im, t):
    for a, b, txt in SUBS:
        if a <= t < b:
            k = ease((t - a) / 0.2) * ease((b - t) / 0.2)
            d = ImageDraw.Draw(im)
            tw = d.textlength(txt, font=LF)
            over = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            od = ImageDraw.Draw(over)
            od.rounded_rectangle((W / 2 - tw / 2 - 44, 917, W / 2 + tw / 2 + 44, 1029), radius=56, fill=NAVY + (int(215 * k),))
            od.text((W / 2, 975), txt, font=LF, fill=WHITE + (int(255 * k),), anchor='mm')
            im.alpha_composite(over)


S = T_SONG
# (inicio, fin, tipo, valor, x, y, tamaño)
FX = [
    (0.8, 3.6, 'emoji', '🎵', 260, 330, 110), (1.6, 4.0, 'emoji', '🎶', 420, 250, 90),
    (7.0, 8.8, 'word', 'BOING!', 1000, 300, 150), (9.4, 12.0, 'emoji', '❓', 1500, 260, 160),
    (T_TITLE + 7 + 9.4, T_TITLE + 7 + 12, 'word', 'HELLO DAY!', 960, 210, 130),
    (T_TITLE + 7 + 9.6, T_TITLE + 7 + 12, 'emoji', '✨', 520, 200, 110),
    (31 + 3.0, 31 + 5.8, 'emoji', '👋', 1450, 320, 170), (31 + 9.0, 31 + 12, 'emoji', '⭐', 1580, 250, 120),
    (31 + 9.3, 31 + 12, 'emoji', '⭐', 330, 300, 90), (43 + 1.0, 43 + 3.8, 'emoji', '❓', 1450, 230, 120),
    (43 + 7.0, 43 + 10.5, 'emoji', '❤️', 960, 220, 140),
    # canción
    (S + 10.5, S + 13.0, 'emoji', '👋', 1550, 300, 160), (S + 21.2, S + 23.5, 'emoji', '👋', 380, 300, 160),
    (S + 44.4, S + 46.4, 'tag', 'Stella', 960, 200, 90), (S + 46.5, S + 48.6, 'tag', 'Ritter', 960, 200, 90),
    (S + 48.8, S + 52.3, 'emoji', '❤️', 1600, 260, 120),
    (S + 55.9, S + 57.3, 'tag', 'Bobi?', 1400, 220, 90), (S + 57.3, S + 59.6, 'word', 'OOPS!', 960, 260, 180),
    (S + 63.7, S + 66.0, 'tag', 'Ritter!', 960, 210, 100), (S + 65.9, S + 69.8, 'emoji', '⭐', 1500, 260, 130),
    (S + 66.3, S + 69.8, 'emoji', '⭐', 420, 260, 110),
    (S + 78.7, S + 81.0, 'emoji', '🎉', 1600, 260, 140), (S + 82.0, S + 83.3, 'word', 'POP!', 700, 280, 140),
    (S + 84.1, S + 85.4, 'word', 'POP!', 1250, 250, 140), (S + 86.2, S + 87.6, 'word', 'POP!', 960, 330, 160),
    (S + 95.5, S + 98.0, 'emoji', '🎂', 1580, 300, 170), (S + 97.9, S + 100.0, 'num', '5', 960, 420, 330),
    (S + 102.2, S + 104.3, 'num', '6', 960, 420, 330), (S + 105.4, S + 108.6, 'emoji', '🖐️', 1550, 330, 170),
    (S + 106.6, S + 107.9, 'num', '1', 520, 330, 200), (S + 107.1, S + 108.4, 'num', '2', 760, 300, 200),
    (S + 107.6, S + 108.9, 'num', '3', 1000, 330, 200),
    (S + 113.0, S + 116.0, 'emoji', '🎉', 360, 260, 140), (S + 113.4, S + 116.0, 'emoji', '🎉', 1560, 260, 140),
    (S + 119.4, S + 122.5, 'emoji', '❤️', 960, 230, 150),
    (S + 121.8, S + 130.0, 'word', 'Tweet! Bye-bye!', 960, 380, 130), (S + 122.2, S + 130.0, 'emoji', '🎵', 420, 230, 110),
    (S + 122.6, S + 130.0, 'emoji', '🐦', 1500, 230, 130),
    # Sing again
    (T_AGAIN, T_AGAIN + 3.2, 'tag', 'Sing again!', 960, 200, 110), (T_AGAIN + 0.3, T_AGAIN + 3.2, 'emoji', '🎤', 1500, 210, 130),
    (T_AGAIN + 17.0 + 0.2, T_AGAIN + 17.0 + 2.6, 'emoji', '🎉', 1600, 260, 140),
    (T_AGAIN + 17.0 + 3.5, T_AGAIN + 17.0 + 4.8, 'word', 'POP!', 700, 280, 140),
    (T_AGAIN + 17.0 + 5.6, T_AGAIN + 17.0 + 6.9, 'word', 'POP!', 1250, 250, 140),
    (T_AGAIN + 17.0 + 7.7, T_AGAIN + 17.0 + 9.1, 'word', 'POP!', 960, 330, 160),
    (T_AGAIN + 34.5 + 0.0, T_AGAIN + 34.5 + 3.0, 'emoji', '🎉', 360, 260, 140),
    (T_AGAIN + 34.5 + 6.4, T_AGAIN + 34.5 + 9.5, 'emoji', '❤️', 960, 230, 150),
    (T_AGAIN + 34.5 + 9.0, T_AGAIN + 51.5, 'emoji', '⭐', 1560, 250, 120),
    # final
    (T_FIN + 4.2, T_FIN + 6.8, 'emoji', '🙌', 1500, 280, 150), (T_FIN + 7.0, T_FIN + 10.0, 'emoji', '🎵', 1350, 220, 110),
    (T_FIN + 7.3, T_FIN + 10.0, 'emoji', '🐦', 560, 220, 120), (T_FIN + 10.0, T_FIN + 12.0, 'emoji', '👋', 1550, 300, 170),
    (T_DUNNI + 0.4, T_DUNNI + 2.4, 'emoji', '❓', 1500, 260, 170),
    (T_DUNNI + 2.4, T_DUNNI + 8.0, 'tag', 'Next: EP.3 · The ABC Train', 960, 210, 84),
    (T_DUNNI + 2.6, T_DUNNI + 8.0, 'emoji', '🚂', 1620, 330, 170),
]


def fx(im, t):
    for a, b, kind, val, x, y, sz in FX:
        if not a <= t < b:
            continue
        k = endcard._back_out((t - a) / 0.38) * ease((b - t) / 0.25)
        if k < 0.03:
            continue
        bob = 12 * math.sin((t - a) * 5)
        if kind == 'emoji':
            e = emoji_scaled(val, sz * k)
            rot = 12 * math.sin((t - a) * 6) if val in '👋🖐️🙌' else 0
            if rot:
                e = e.rotate(rot, resample=Image.BICUBIC, expand=True)
            im.alpha_composite(e, (int(x - e.width / 2), int(y + bob - e.height / 2)))
        elif kind == 'word':
            burst = emoji_scaled('💥', sz * 2.1 * k) if val in ('BOING!', 'OOPS!', 'POP!') else None
            if burst:
                im.alpha_composite(burst, (int(x - burst.width / 2), int(y - burst.height / 2)))
            ImageDraw.Draw(im).text((x, y + bob * 0.4), val, font=f(sz * k), fill=YELLOW if burst is None else WHITE,
                                    anchor='mm', stroke_width=max(2, int(sz * k / 12)), stroke_fill=NAVY if burst is None else PINK)
        elif kind == 'tag':
            tag = emoji_scaled('🏷️', sz * 1.1 * k) if not val.startswith(('Sing', 'Next')) else None
            pill(im, val, x, y, sz, LIME if val != 'OOPS!' else PINK, k=k)
            if tag:
                d = ImageDraw.Draw(im)
                tw = d.textlength(val, font=f(sz * k))
                im.alpha_composite(tag, (int(x - tw / 2 - 0.55 * sz * k - tag.width * 0.7), int(y - tag.height / 2 - 20)))
        elif kind == 'num':
            ImageDraw.Draw(im).text((x, y + bob * 0.5), val, font=f(sz * k), fill=YELLOW, anchor='mm',
                                    stroke_width=max(3, int(sz * k / 14)), stroke_fill=NAVY)


def titles(im, t):
    a = T_TITLE
    if a <= t < a + 7:
        lt = t - a
        fo = ease((7 - lt) / 0.5)
        im.alpha_composite(Image.new('RGBA', (W, H), NAVY + (int(110 * fo),)))
        endcard._paste_scaled(im, endcard._logo('logo_dunnos_kids', 560), W / 2, 250, endcard._back_out((lt - 0.2) / 0.5) * fo)
        k2 = endcard._back_out((lt - 0.9) / 0.5) * fo
        if k2 > 0.02:
            d = ImageDraw.Draw(im)
            d.text((W / 2, 520), '¡Hola! ¿Cómo te llamas?', font=f(112 * k2), fill=WHITE, anchor='mm', stroke_width=10, stroke_fill=NAVY)
            pill(im, "Hello, What's Your Name?", W / 2, 690, 64, LIME, k=k2)
            pill(im, 'EP.2', W / 2, 840, 56, YELLOW, k=endcard._back_out((lt - 1.5) / 0.4) * fo)
            for i, ch in enumerate('👋🏷️'):
                e = emoji_scaled(ch, 150 * endcard._back_out((lt - 1.8 - 0.2 * i) / 0.4) * fo)
                xx = 150 if i == 0 else W - 150
                im.alpha_composite(e, (int(xx - e.width / 2), int(560 - e.height / 2 + 14 * math.sin(lt * 4 + i))))
    s0 = T_SONG
    if s0 + 0.4 <= t < s0 + 10.0:
        lt = t - s0
        fo = ease((10.0 - lt) / 0.4)
        k = endcard._back_out((lt - 0.4) / 0.5) * fo
        if k > 0.02:
            pill(im, "Let's sing!", W / 2, 330, 90, PINK, fg=WHITE, k=k, outline=WHITE)
            ImageDraw.Draw(im).text((W / 2, 560), "Hello, What's Your Name?", font=f(120 * k), fill=YELLOW, anchor='mm', stroke_width=10, stroke_fill=NAVY)
            for i in range(3):
                e = emoji_scaled('🎵🎶🎤'[i], 110 * k)
                im.alpha_composite(e, (int(420 + 540 * i - e.width / 2), int(780 - e.height / 2 + 16 * math.sin(lt * 5 + i))))


dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
encp = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-i', mix, '-map', '0:v', '-map', '1:a', '-t', str(TOTAL), '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                         '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3:
        break
    t = n / FPS
    if t < T_CARD:
        im = Image.frombytes('RGB', (W, H), buf).convert('RGBA')
        titles(im, t)
        fx(im, t)
        karaoke(im, t)
        subs(im, t)
        buf = im.convert('RGB').tobytes()
    encp.stdin.write(buf)
    n += 1
    if n % 900 == 0:
        print('overlay', round(t), flush=True)
encp.stdin.close()
encp.wait()
dec.wait()
json.dump(dict(T_TITLE=T_TITLE, T_SONG=T_SONG, T_REP=T_REP, T_PRA=T_PRA, T_AGAIN=T_AGAIN, T_FIN=T_FIN, T_DUNNI=T_DUNNI, TOTAL=TOTAL),
          open(P('tiempos_ep02.json'), 'w'), indent=1)
print(OUT, n / FPS)
