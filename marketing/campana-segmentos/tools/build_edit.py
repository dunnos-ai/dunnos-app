#!/usr/bin/env python3
"""Edición estilo "reel con efectos" sobre un video de Dunno ya animado.

Uso:  python3 build_edit.py <spec.json> <salida.mp4>

El spec describe un video (ver specs/01_ingeniero.json):
  video       mp4 animado (HeyGen); su audio se usa tal cual
  words       transcripción con tiempos por palabra (ElevenLabs Scribe, campo `words`)
  headlines   titulares de arriba: partes "dark"/"green" que entran con pop en su tiempo
  icons       insignias circulares (íconos Lucide) a izquierda/derecha
  cards       cortinillas a pantalla completa estilo plano (blueprint) con ícono grande
  brand       ventana en que aparece el wordmark arriba
  end         tarjeta final (CTA) que se agrega al terminar el audio
  assets      carpeta con Anton.ttf, DMSans-Bold.ttf, SpaceMono-Bold.ttf,
              wordmark_black.png, wordmark_white.png y lucide/icons/*.svg

Cada cuadro se compone en PIL y se codifica con ffmpeg; el audio del video original
se conserva, y la tarjeta final se rellena con silencio.
"""
import io, json, math, os, re, subprocess, sys

import cairosvg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30

spec = json.load(open(sys.argv[1]))
OUT = sys.argv[2]

# ---------- Formato Dunno Reel v1: zona segura y reglas ----------
SAFE = (60, 220, 960, 1500)  # x0, y0, x1, y1 — fuera quedan los botones/textos de TikTok y Reels

def lint(spec):
    errs = []
    for h in spec["headlines"]:
        n = sum(len(p["text"].split()) for p in h["parts"])
        if n > 4: errs.append(f"titular de {n} palabras (máx. 4): {[p['text'] for p in h['parts']]}")
    for h in spec["headlines"]:
        ics = [i for i in spec.get("icons", []) if h["t0"] <= i["t0"] < h["t1"]]
        if len(ics) > 2 or (len(ics) == 2 and {i["side"] for i in ics} != {"L", "R"}):
            errs.append(f"más de 1 ícono por titular en {h['t0']}s")
    if len(spec.get("cards", [])) > 2: errs.append("más de 2 cortinillas")
    for c in spec.get("cards", []):
        if len(c["title"].split()) > 1: errs.append(f"título de cortinilla de más de 1 palabra: {c['title']}")
        if len(c.get("sub", "").split()) > 5: errs.append(f"subtítulo de cortinilla de más de 5 palabras: {c['sub']}")
    if errs and not spec.get("ignore_format"):
        sys.exit("Fuera del Formato Dunno Reel v1:\n- " + "\n- ".join(errs))

lint(spec)
SPEC_DIR = os.path.dirname(os.path.abspath(sys.argv[1]))
A = os.path.expanduser(spec["assets"])
C = {k: tuple(v) for k, v in spec.get("colors", {}).items()}
GREEN = C.get("green", (0, 156, 76))
DARK = C.get("dark", (13, 17, 32))
PURPLE = C.get("purple", (104, 122, 214))
CREAM = C.get("cream", (238, 237, 231))
BP = C.get("blueprint", (24, 40, 84))
WHITE = (255, 255, 255)

_fonts = {}
def font(name, size):
    k = (name, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(A, name), size)
    return _fonts[k]

def path(p):
    return p if os.path.isabs(p) else os.path.join(SPEC_DIR, p)

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def out_back(x, s=1.9):
    x = clamp(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2
def out_cubic(x): return 1 - (1 - clamp(x)) ** 3

# ---------- piezas gráficas (cacheadas) ----------
_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def icon_img(name, size, color=WHITE, stroke=2.2):
    def mk():
        svg = open(os.path.join(A, "lucide", "icons", name + ".svg")).read()
        svg = svg.replace('stroke="currentColor"', 'stroke="#%02x%02x%02x"' % color)
        svg = re.sub(r'stroke-width="[\d.]+"', f'stroke-width="{stroke}"', svg)
        png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
        return Image.open(io.BytesIO(png)).convert("RGBA")
    return cached(("icon", name, size, color, stroke), mk)

def label(text, bg, size=118, padx=30, pady=16, fg=WHITE, radius=18):
    """Rótulo condensado (Anton) sobre caja redondeada con sombra."""
    def mk():
        f = font("Anton.ttf", size)
        l, t, r, b = f.getbbox(text)
        tw, th = r - l, b - t
        bw, bh = tw + 2 * padx, th + 2 * pady
        sh = 14
        im = Image.new("RGBA", (bw + 2 * sh, bh + 2 * sh), (0, 0, 0, 0))
        s = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle((sh, sh + 8, sh + bw, sh + bh + 8), radius, fill=(0, 0, 0, 110))
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(9)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((sh, sh, sh + bw, sh + bh), radius, fill=bg + (255,))
        d.text((sh + padx - l, sh + pady - t), text, font=f, fill=fg)
        return im
    return cached(("label", text, bg, size, padx, pady, fg), mk)

def badge(name, color, d=150):
    def mk():
        sh = 16
        im = Image.new("RGBA", (d + 2 * sh, d + 2 * sh), (0, 0, 0, 0))
        s = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).ellipse((sh, sh + 8, sh + d, sh + d + 8), fill=(0, 0, 0, 120))
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)))
        dr = ImageDraw.Draw(im)
        dr.ellipse((sh, sh, sh + d, sh + d), fill=WHITE + (255,))
        ring = max(5, d // 26)
        dr.ellipse((sh + ring, sh + ring, sh + d - ring, sh + d - ring), fill=color + (255,))
        ic = icon_img(name, int(d * 0.56))
        im.alpha_composite(ic, (sh + (d - ic.width) // 2, sh + (d - ic.height) // 2))
        return im
    return cached(("badge", name, color, d), mk)

def blueprint_bg():
    def mk():
        im = Image.new("RGB", (W, H), BP)
        # resplandor central
        glow = Image.new("L", (W, H), 0)
        ImageDraw.Draw(glow).ellipse((-200, 300, W + 200, H - 300), fill=70)
        glow = glow.filter(ImageFilter.GaussianBlur(220))
        im = Image.composite(Image.new("RGB", (W, H), tuple(min(255, c + 22) for c in BP)), im, glow)
        d = ImageDraw.Draw(im, "RGBA")
        for x in range(0, W + 1, 90):
            d.line((x, 0, x, H), fill=(140, 170, 230, 70 if x % 270 == 0 else 34), width=2 if x % 270 == 0 else 1)
        for y in range(0, H + 1, 90):
            d.line((0, y, W, y), fill=(140, 170, 230, 70 if y % 270 == 0 else 34), width=2 if y % 270 == 0 else 1)
        return im.convert("RGBA")
    return cached("bp", mk)

def dashed_ring(r, rot):
    im = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = 44
    for i in range(n):
        a0 = rot + i * 360 / n
        d.arc((4, 4, 2 * r + 4, 2 * r + 4), a0, a0 + 360 / n * 0.55, fill=(225, 232, 245, 220), width=4)
    return im

def wordmark(color, width):
    def mk():
        im = Image.open(os.path.join(A, f"wordmark_{color}.png")).convert("RGBA")
        return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return cached(("wm", color, width), mk)

def paste_scaled(dst, im, cx, cy, s, alpha=1.0, rot=0.0):
    if s <= 0.01 or alpha <= 0.01: return
    w, h = max(1, int(im.width * s)), max(1, int(im.height * s))
    t = im.resize((w, h), Image.BILINEAR) if (w, h) != im.size else im
    if rot: t = t.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        t = t.copy(); t.putalpha(t.getchannel("A").point(lambda v: int(v * alpha)))
    dst.alpha_composite(t, (int(cx - t.width / 2), int(cy - t.height / 2)))

# ---------- subtítulos ----------
words = [w for w in json.load(open(path(spec["words"]))) if not w["text"].startswith("[") and not w["text"].endswith("]")]
groups, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or re.search(r"[.,?!]$", w["text"]):
        groups.append(cur); cur = []
if cur: groups.append(cur)
SUB_F = font("DMSans-Bold.ttf", spec.get("subs_size", 58))

def draw_subs(fr, t, y=spec.get("subs_y", 470)):
    g = next((g for i, g in enumerate(groups)
              if g[0]["start"] - 0.05 <= t < (groups[i + 1][0]["start"] - 0.05 if i + 1 < len(groups) else g[-1]["end"] + 0.4)), None)
    if not g: return
    toks = [w["text"].rstrip(",") for w in g]
    sp = SUB_F.getlength(" ")
    widths = [SUB_F.getlength(s) for s in toks]
    total = sum(widths) + sp * (len(toks) - 1)
    x = (W - total) / 2
    layer = Image.new("RGBA", (W, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for w, s, wd in zip(g, toks, widths):
        if w["start"] - 0.03 <= t:
            if t < w["end"] + 0.12 or w is g[-1] and t < w["end"] + 0.4:
                d.rounded_rectangle((x - 10, 20, x + wd + 10, 98), 12, fill=GREEN + (255,))
        x += wd + sp
    x = (W - total) / 2
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for s, wd in zip(toks, widths):
        ds.text((x, 26), s, font=SUB_F, fill=(0, 0, 0, 200)); x += wd + sp
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 3)); out.alpha_composite(layer)
    x = (W - total) / 2; d = ImageDraw.Draw(out)
    for s, wd in zip(toks, widths):
        d.text((x, 26), s, font=SUB_F, fill=WHITE); x += wd + sp
    fr.alpha_composite(out, (0, y - 60))

# ---------- capas ----------
def draw_headline(fr, t, h):
    if not (h["t0"] <= t < h["t1"]): return
    parts = h["parts"]
    gap = -14
    size = h.get("size", 112)
    while True:
        ims = [label(p["text"], DARK if p["style"] == "dark" else GREEN, size=size) for p in parts]
        if sum(i.width for i in ims) + gap * (len(ims) - 1) <= SAFE[2] - SAFE[0] or size <= 70: break
        size -= 6
    rows = [ims]
    exit_k = clamp((h["t1"] - t) / 0.12)
    y = h.get("y", 300)
    k = 0
    for row in rows:
        tw = sum(i.width for i in row) + gap * (len(row) - 1)
        x = (W - tw) / 2
        for im in row:
            p = parts[k]; k += 1
            ta = p.get("at", h["t0"])
            if t >= ta:
                e = out_back((t - ta) / 0.28)
                rot = p.get("rot", -2.0 if p["style"] == "green" else 1.2)
                paste_scaled(fr, im, x + im.width / 2, y, (0.55 + 0.45 * e) * exit_k, alpha=clamp((t - ta) / 0.08) * exit_k, rot=rot)
            x += im.width + gap
        y += rows[0][0].height - 26

def draw_icon(fr, t, ic):
    if not (ic["t0"] <= t < ic["t1"]): return
    e = out_back((t - ic["t0"]) / 0.32, 2.4) * clamp((ic["t1"] - t) / 0.15)
    b = badge(ic["icon"], PURPLE if ic.get("color") == "purple" else GREEN, ic.get("d", 150))
    cx = SAFE[0] + 85 if ic["side"] == "L" else SAFE[2] - 85  # dentro de la zona segura
    cy = ic.get("y", spec.get("icons_y", 800)) + 8 * math.sin((t - ic["t0"]) * 3.2)
    paste_scaled(fr, b, cx, cy, e)

def card_frame(t, c):
    fr = blueprint_bg().copy()
    lt = t - c["t0"]
    e = out_back(lt / 0.35, 1.6)
    ring = dashed_ring(320, lt * 40)
    paste_scaled(fr, ring, W / 2, 780, 0.8 + 0.2 * out_cubic(lt / 0.3))
    paste_scaled(fr, badge(c["icon"], PURPLE if c.get("color") == "purple" else GREEN, 520), W / 2, 780, e)
    tf = font("Anton.ttf", c.get("title_size", 230))
    l, tp, r, b = tf.getbbox(c["title"])
    tl = Image.new("RGBA", (r - l + 40, b - tp + 40), (0, 0, 0, 0))
    ImageDraw.Draw(tl).text((20 - l, 20 - tp), c["title"], font=tf, fill=WHITE)
    ty = 1360 + 60 * (1 - out_cubic((lt - 0.08) / 0.3))
    paste_scaled(fr, tl, W / 2, ty, 1, alpha=clamp((lt - 0.08) / 0.15))
    if c.get("sub"):
        ss = c.get("sub_size", 84)
        while True:
            sb = label(c["sub"], GREEN, size=ss, padx=26, pady=10, radius=14)
            if sb.width - 28 <= SAFE[2] - SAFE[0] or ss <= 40: break
            ss -= 4
        paste_scaled(fr, sb, W / 2, 1530, out_back((lt - 0.18) / 0.3), alpha=clamp((lt - 0.18) / 0.1))
    return fr

def whip(base, k, direction=1):
    """Desenfoque de movimiento horizontal (barrido)."""
    if k <= 0.02: return base
    r = int(60 * k)
    sm = base.resize((W // 6, H // 6), Image.BILINEAR)
    acc = None
    for i in range(-3, 4):
        sh = Image.new("RGBA", sm.size); sh.paste(sm, (i * r // 18 * direction, 0))
        acc = sh if acc is None else Image.blend(acc, sh, 1 / (i + 5))
    return acc.resize((W, H), Image.BILINEAR)

def end_frame(lt, e):
    fr = Image.new("RGBA", (W, H), CREAM + (255,))
    big = font("Anton.ttf", e.get("size", 190))
    def text_img(s, fill):
        l, tp, r, b = big.getbbox(s)
        im = Image.new("RGBA", (r - l + 40, b - tp + 40), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((20 - l, 20 - tp), s, font=big, fill=fill)
        return im
    l1 = cached(("e1", e["l1"]), lambda: text_img(e["l1"], (15, 15, 15)))
    l3 = cached(("e3", e["l3"]), lambda: text_img(e["l3"], (15, 15, 15)))
    paste_scaled(fr, l1, W / 2, 520, 1.6 - 0.6 * out_cubic(lt / 0.22), alpha=clamp(lt / 0.12))
    paste_scaled(fr, label(e["stamp"], GREEN, size=e.get("size", 190) - 40, padx=34, pady=18), W / 2, 700,
                 out_back((lt - 0.30) / 0.3, 2.2), rot=-4)
    paste_scaled(fr, l3, W / 2, 885, 1.6 - 0.6 * out_cubic((lt - 0.62) / 0.22), alpha=clamp((lt - 0.62) / 0.12))
    paste_scaled(fr, wordmark("black", 440), W / 2, 1095, 1, alpha=clamp((lt - 0.95) / 0.3))
    url = e.get("url", "")
    n = int(len(url) * clamp((lt - 1.2) / 0.6))
    if n:
        ImageDraw.Draw(fr).text((W / 2, 1240), url[:n], font=font("SpaceMono-Bold.ttf", 44), fill=(20, 20, 20), anchor="mm")
    return fr

def _pill():
    wm = wordmark("black", 420)
    im = Image.new("RGBA", (wm.width + 120, wm.height + 90), (0, 0, 0, 0))
    s = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((14, 22, im.width - 14, im.height - 6), 36, fill=(0, 0, 0, 110))
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).rounded_rectangle((14, 14, im.width - 14, im.height - 14), 36, fill=WHITE + (255,))
    im.alpha_composite(wm, ((im.width - wm.width) // 2, (im.height - wm.height) // 2))
    return im

# ---------- render ----------
src = path(spec["video"])
probe = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", src]))
vdur = float(probe["format"]["duration"])
audio_end = max(words[-1]["end"] + 0.25, vdur)
END = spec["end"]
total = audio_end + END["dur"]
nfr = int(round(total * FPS))

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-vf", f"fps={FPS},scale={W}:{H}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                        "-r", str(FPS), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a",
                        "-af", f"apad=whole_dur={total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}",
                        "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)

punches = sorted(h["t0"] for h in spec["headlines"])
last = None
for i in range(nfr):
    t = i / FPS
    raw = dec.stdout.read(W * H * 3)
    if len(raw) == W * H * 3:
        last = Image.frombytes("RGB", (W, H), raw)
    if t >= audio_end:
        lt = t - audio_end
        fr = end_frame(lt, END)
        if lt < 0.18:  # entrada con barrido desde el último cuadro
            prev = last.convert("RGBA")
            fr = Image.blend(whip(prev, 1), fr, clamp(lt / 0.18))
    else:
        # "punch" de zoom: alterna 1.00 / 1.07 en cada cambio de titular
        k = sum(1 for p in punches if p <= t)
        z = 1.07 if k % 2 == 0 else 1.0
        base = last
        if z != 1.0:
            cw, ch = int(W / z), int(H / z)
            base = last.crop(((W - cw) // 2, int((H - ch) * 0.35), (W - cw) // 2 + cw, int((H - ch) * 0.35) + ch)).resize((W, H), Image.BILINEAR)
        dy = spec.get("shift_y", 0)
        if dy:
            top = base.crop((0, 0, W, 60)).resize((W, dy + 60), Image.BILINEAR).filter(ImageFilter.GaussianBlur(14))
            moved = Image.new("RGB", (W, H)); moved.paste(top, (0, 0)); moved.paste(base, (0, dy))
            base = moved
        fs = spec.get("fit_scale")
        if fs:  # reduce el video anclado abajo (pies completos) y rellena con el mismo cuadro desenfocado
            bw, bh = int(W * fs), int(H * fs)
            bg = base.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR)
            bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.15)
            small = base.resize((bw, bh), Image.LANCZOS)
            mask = Image.new("L", (bw, bh), 0); ImageDraw.Draw(mask).rectangle((18, 18, bw - 18, bh), fill=255)
            bg.paste(small, ((W - bw) // 2, H - bh), mask.filter(ImageFilter.GaussianBlur(12)))
            base = bg
        fr = base.convert("RGBA")
        card = next((c for c in spec.get("cards", []) if c["t0"] - 0.12 <= t < c["t1"] + 0.12), None)
        if card and card["t0"] <= t < card["t1"]:
            fr = card_frame(t, card)
            if t - card["t0"] < 0.12: fr = whip(fr, 1 - (t - card["t0"]) / 0.12)
            if card["t1"] - t < 0.12: fr = whip(fr, 1 - (card["t1"] - t) / 0.12, -1)
        else:
            if card:  # justo antes/después de la cortinilla: barrido del video
                kk = 1 - min(abs(t - card["t0"]), abs(t - card["t1"])) / 0.12
                fr = whip(fr, kk)
            for ic in spec.get("icons", []): draw_icon(fr, t, ic)
            br = spec.get("brand")
            if br and br["t0"] <= t < br["t1"]:
                pill = cached("pill", _pill)
                paste_scaled(fr, pill, W / 2, 300, out_back((t - br["t0"]) / 0.3) * clamp((br["t1"] - t) / 0.12))
            for h in spec["headlines"]: draw_headline(fr, t, h)
            draw_subs(fr, t)
    enc.stdin.write(fr.convert("RGB").tobytes())

enc.stdin.close(); enc.wait(); dec.kill()

# ---------- audio: "whoosh" sintetizado en cada cortinilla y en la tarjeta final ----------
hits = [c["t0"] - 0.12 for c in spec.get("cards", [])] + [audio_end - 0.12]
if spec.get("whoosh", True) and hits:
    tmp = OUT + ".tmp.mp4"; os.replace(OUT, tmp)
    fc = ["[0:a]volume=1[v]"]
    for k, h in enumerate(hits):
        fc.append(f"anoisesrc=d=0.45:c=pink:r=48000,highpass=f=500,lowpass=f=5000,"
                  f"afade=t=in:d=0.18,afade=t=out:st=0.18:d=0.27,volume=0.35,adelay={int(max(0, h) * 1000)}:all=1[w{k}]")
    mix = "[v]" + "".join(f"[w{k}]" for k in range(len(hits)))
    music = spec.get("music")
    ins = ["-i", tmp]
    if music:
        ins += ["-stream_loop", "-1", "-i", path(music)]
        fc.append(f"[1:a]volume={spec.get('music_gain', 0.12)},afade=t=out:st={total - 1:.2f}:d=1[m]"); mix += "[m]"
    n_in = len(hits) + 1 + (1 if music else 0)
    fc.append(f"{mix}amix=inputs={n_in}:duration=first:normalize=0[a]")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", OUT])
    os.remove(tmp)
print("ok", OUT, f"{total:.2f}s")
