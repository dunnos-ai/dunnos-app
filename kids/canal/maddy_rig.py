"""Rig 2D de Maddy (animación por piezas, sin IA de video).

A partir del recorte `short01/maddy_recorte.png` separa el antebrazo con la mano
levantada para que salude girando desde el codo, y dibuja párpados para que
parpadee. Coordenadas en píxeles del recorte ya ajustado a su contorno (733x1244).
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ELBOW = (165, 437)                     # pivote del saludo
FOREARM_DIR = (-90, -130)              # del codo hacia la muñeca
JOINT_R = 34                           # disco que tapa la unión del codo
EYES = [((359, 167), 28, 22), ((457, 176), 28, 22)]   # (centro, semieje x, semieje y) de ojo + pestaña
NAVY = (7, 42, 119, 255)


def _load():
    im = Image.open(f'{HERE}/short01/maddy_recorte.png').convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())


def _forearm_mask(size, offset=-2):
    """Semiplano del lado de la muñeca, limitado a la zona del brazo (sin pelo ni cuerpo)."""
    w, h = size
    nx, ny = FOREARM_DIR
    n = math.hypot(nx, ny)
    nx, ny = nx / n, ny / n
    m = Image.new('L', size, 0)
    px = m.load()
    for y in range(120, 470):
        for x in range(0, 215):
            if (x - ELBOW[0]) * nx + (y - ELBOW[1]) * ny > offset:
                px[x, y] = 255
    return m


def _closed_eyes(img):
    """Copia con los ojos cerrados: párpado del color de la piel + línea marina curva."""
    out = img.copy()
    d = ImageDraw.Draw(out)
    for (cx, cy), rx, ry in EYES:
        skin = img.getpixel((cx, cy + ry + 8))[:3]
        d.ellipse((cx - rx, cy - ry - 4, cx + rx, cy + ry + 3), fill=skin + (255,))
    soft = out.filter(ImageFilter.GaussianBlur(1.5))
    mask = Image.new('L', out.size, 0)
    md = ImageDraw.Draw(mask)
    for (cx, cy), rx, ry in EYES:
        md.ellipse((cx - rx - 2, cy - ry - 6, cx + rx + 2, cy + ry + 5), fill=255)
    out.paste(soft, (0, 0), mask.filter(ImageFilter.GaussianBlur(2)))
    S = 4                                   # se dibuja a 4x y se reduce: líneas suaves
    lines = Image.new('RGBA', (out.width * S, out.height * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    for i, ((cx, cy), rx, ry) in enumerate(EYES):
        # ojo cerrado feliz: arco hacia abajo, con una pestañita hacia afuera
        w = rx - 8
        d.arc(((cx - w) * S, (cy - 11) * S, (cx + w) * S, (cy + 11) * S), start=12, end=168, fill=NAVY, width=6 * S)
        side = -1 if i == 0 else 1
        x0 = cx + side * (w - 1)
        d.line((x0 * S, (cy + 2) * S, (x0 + side * 8) * S, (cy - 5) * S), fill=NAVY, width=5 * S)
    out.alpha_composite(lines.resize(out.size, Image.LANCZOS))
    return out


class MaddyRig:
    def __init__(self):
        import numpy as np
        full = _load()
        self.size = full.size
        a = np.asarray(full).astype(float)
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        nx, ny = FOREARM_DIR
        n = math.hypot(nx, ny)
        dist = (xx - ELBOW[0]) * nx / n + (yy - ELBOW[1]) * ny / n      # >0 lado de la muñeca
        rgb = a[..., :3]
        skin = (rgb.max(2) - rgb.min(2) < 45) & (rgb.min(2) > 120)       # piel blanca/gris, sin manga rosa
        zone = (xx < 215) & (yy > 120) & (yy < 470)
        arm = zone & skin
        alpha = a[..., 3]
        # pieza que gira: todo el antebrazo desde un poco antes del codo
        fa = np.where(arm & (dist > -8), alpha, 0)
        # cuerpo: el antebrazo se desvanece suave en 12 px pasando el codo
        ramp = np.clip(1 - dist / 12, 0, 1)
        ba = np.where(arm, alpha * ramp, np.where(zone & (dist > 12) & ~skin & (xx < 200), 0, alpha))
        fore = a.copy(); fore[..., 3] = fa
        base = a.copy(); base[..., 3] = ba
        self.forearm = Image.fromarray(fore.astype(np.uint8), 'RGBA')
        base = Image.fromarray(base.astype(np.uint8), 'RGBA')
        self.base_open = base
        self.base_closed = _closed_eyes(base)

    def sprite(self, wave=0.0, blink=False):
        """wave: grados de giro del antebrazo (+ hacia afuera). blink: ojos cerrados."""
        # el antebrazo va DETRÁS del cuerpo: el borde que se ve (codo) no gira y no deja costura
        img = self.forearm.copy() if abs(wave) < 0.05 else self.forearm.rotate(wave, resample=Image.BICUBIC, center=ELBOW)
        img.alpha_composite(self.base_closed if blink else self.base_open)
        return img


def blink_at(t, seed=0.0):
    """Parpadeo natural: ~cada 2.6–3.8 s, dura 4 frames (0.13 s)."""
    period = 3.2 + 0.6 * math.sin(seed + 1.7 * math.floor((t + seed) / 3.2))
    ph = (t + seed) % period
    return ph < 0.13


def wave_at(t, amp=1.0, speed=2.4):
    """Ángulo del saludo: vaivén desde el codo, de -15° (hacia la cabeza) a +5° (hacia afuera)."""
    return amp * (-5.0 + 10.0 * math.sin(2 * math.pi * speed * t))
