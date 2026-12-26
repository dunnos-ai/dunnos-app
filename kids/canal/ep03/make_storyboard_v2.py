"""EP03 The ABC Train: storyboard v2 en hojas por secuencia (3 columnas, notas fuera de la imagen).
Uso: python3 make_storyboard_v2.py <dir_paneles_fuente> <fuente_titulos.ttf>
Escribe ep03/paneles/v2/*.jpg y ep03/storyboard_v2/secuencia_X.jpg
"""
import os, sys, textwrap
from PIL import Image, ImageDraw, ImageFont

SRC, TFONT = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__))
OUTP = os.path.join(HERE, 'paneles', 'v2'); OUTS = os.path.join(HERE, 'storyboard_v2')
os.makedirs(OUTP, exist_ok=True); os.makedirs(OUTS, exist_ok=True)
BODY = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NAVY, LIME, YEL, RED = (27, 42, 94), (163, 214, 47), (255, 206, 46), (232, 72, 61)
ABC = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

# (id, archivo, crop_box o None, inicio, dur, encuadre, acción, diálogo, sfx, tablero(n letras, resaltada), continuidad)
SEQ = {
 'A': ('EL TREN DEL ABECEDARIO', [
  ('A1', 's01', None, '0:00', 6, 'Plano general, estación',
   'Lorry revisa la rueda delantera. Tomi, brazos cruzados, golpea el pie: quiere salir.',
   'TOMI: "Can we go now?"', 'llave inglesa, pajaritos', (0, None),
   'Dunni ya sentado junto al tablero. Mago en vagón 2. Pío vuela. Faro APAGADO.'),
  ('A2', 'r31', None, '0:06', 6, 'Plano medio lateral',
   'Ritter (con Bobi) descubre el tablero vacío. Dunni lo mira.',
   'RITTER: "The board is empty!" / LORRY (off): "Let\'s find the letters!"', 'ding suave', (0, None),
   'Las 26 casillas vacías y oscuras. Ritter sostiene a Bobi con un brazo.'),
  ('A3', 'r03', None, '0:12', 8, 'Plano medio abierto',
   'Ritter coloca la A: la casilla brilla y se enciende el faro. Tomi brinca.',
   'TODOS: "A!"  LORRY: "Ready?"', 'clic + "ding" + faro', (1, 'A'),
   'Bobi pasa al asiento lima. Desde aquí el faro queda ENCENDIDO.'),
 ]),
 'B': ('ALL ABOARD!', [
  ('B1', 's04', None, '0:20', 6, 'Plano general, andén',
   'Tomi salta de emoción. Ritter llega abrazando a Bobi. Lorry hace la invitación.',
   'LORRY: "All aboard!"', 'silbato corto', (1, None),
   'Tren DETENIDO. Faro encendido. Tomi con cabello corto (corregido).'),
  ('B2', 's05', None, '0:26', 6, 'Plano medio',
   'Abordaje con el tren detenido: Ritter sienta a Bobi; Tomi ya sentado junto a Mago.',
   'TOMI: "Let\'s go!"', 'pasos, asiento', (1, None),
   'Bobi queda en el asiento (lo recupera en F1). Lorry entra a la cabina.'),
  ('B3', 'r22', None, '0:32', 16, 'Seguimiento 3/4 frontal',
   'El tren arranca: vapor, todos sentados saludando. Pío vuela libre encima.',
   'CORO: "Choo-choo! Here comes the ABC Train!..."', 'chu-chu + silbato', (1, None),
   'Primer movimiento. Tren siempre izquierda→derecha (eje 180°). Nadie se asoma.'),
 ]),
 'C': ('EL VIAJE A–Z', [
  ('C1', 's07', None, '0:48', 12, 'Lateral en movimiento',
   'Pasan junto al manzano; Tomi señala la manzana DESDE SU ASIENTO.',
   '"A is for apple! B is for ball! C is for cat! D is for dog!"', 'pop por letra', (4, None),
   'Gráfico: 1 letra + 1 objeto a la vez (3 s c/u). Llenan A–D.'),
  ('C1b', 'r09', (206, 122, 1138, 646), '1:00', 8, 'Plano medio, parada',
   'Parada junto al estanque. Ritter baja con el tren detenido y muestra 3 tarjetas (B/H/A en edición).',
   'RITTER: "Can you find B?" (3 s pausa) "B! Ball!"', 'tic-tac 3 s, ¡ding!', (4, 'B'),
   'Bobi espera en el asiento. Tarjetas en blanco: letras en edición.'),
  ('C2', 'r32', None, '1:08', 20, 'Primer plano Lorry',
   'Bloque E–H en marcha (12 s); nueva parada: Lorry pregunta a la cámara.',
   '"E is for egg... H is for hat!" / LORRY: "What comes after C?" (3 s) "D!"', 'tic-tac, ¡ding!', (8, 'D'),
   'NOTA: la IA omitió la gorra; en la animación se fuerza con la ref de Lorry.'),
  ('C3', 'r10', None, '1:28', 28, 'Grúa abierta, pradera',
   'Coro 2 sobre la pradera + bloque I–L (el papalote acompaña la K).',
   'CORO + "I is for igloo! J is for juice! K is for kite! L is for lion!"', 'viento, papalote', (12, None),
   'Cielo limpio arriba para el gráfico de la letra.'),
  ('C4', 'r24', None, '1:56', 14, 'Contrapicado, anochecer',
   'Pasan bajo la luna junto al nido. Ritmo MÁS LENTO para L-M-N-O-P.',
   '"M is for moon! N is for nest! O is for octopus! P is for pig!"', 'grillos suaves', (16, None),
   '3.5 s por letra (claridad). Gráfico a la izquierda.'),
  ('C5', 'r12', (206, 122, 1138, 646), '2:10', 12, 'Lateral completo, puente',
   'Cruzan el puente; en la T Tomi señala la locomotora.',
   '"Q is for queen! R is for robot! S is for sun!" TOMI: "T! Train!"', 'agua, chu-chu', (20, None),
   'Tren completo en cuadro para la T.'),
  ('C6', 'r25', None, '2:22', 9, 'Plano general, regreso',
   'Llegan a la estación y frenan. Tablero casi lleno.',
   '"U is for umbrella! V is for van! W is for watermelon!"', 'frenado', (23, None),
   'Tren DETENIDO al terminar el plano (para D).'),
 ]),
 'D': ('EL MISTERIO DE LA X', [
  ('D1', 'r13', (0, 74, 1344, 830), '2:31', 6, 'Plano medio',
   'Ritter se rasca la cabeza ante la casilla vacía de la X.',
   'RITTER: "X is for... hmm?"', 'nota de duda', (23, 'X'),
   'Casilla X parpadea (edición). Dunni en su lugar.'),
  ('D2', 'r26', None, '2:37', 5, 'Plano medio',
   'Dunni brinca desde su lugar junto al tablero y levanta la manita.',
   'DUNNI: "Let\'s find out!"', 'boing', (23, 'X'),
   'Dunni se mueve DESDE su sitio de A1 (no aparece de la nada).'),
  ('D3', 'r27', None, '2:42', 13, 'Plano medio, andén',
   'Lorry muestra la tarjeta del zorro ilustrado; arriba aparece FOX con la X final resaltada.',
   'LORRY: "F-O-X. Fox ends with X!"  + "Y is for yo-yo! Z is for zebra (zee)!"', 'pop + ¡ding!', (26, 'X'),
   'Gráfico FOX en edición, X en amarillo. Zorro solo ilustración, no personaje.'),
 ]),
 'E': ('CELEBRACIÓN Y REPASO', [
  ('E1', 'r15', None, '2:55', 26, 'Plano general, arco',
   'Baile bajo el arco de bloques lisos. Repaso A–Z lento; cada letra se ilumina al cantarse.',
   '"A-B-C-D, E-F-G-H, ... X-Y and Z!" + coro final', 'palmas, confeti', (26, 'ALL'),
   'Cada personaje en su espacio. Aquí SÍ hay confeti.'),
  ('E2', 'r34', None, '3:21', 6, 'Plano medio',
   'Mago (ya bajó con el tren detenido) gira persiguiendo el confeti. Todos ríen.',
   'LORRY: "Ha-ha, Mago!"', 'ladrido, risas', (26, None),
   'Lorry con gorra. Bobi en brazos de Ritter.'),
 ]),
 'F': ('DESPEDIDA', [
  ('F1', 's17', None, '3:27', 7, 'Plano medio',
   'Tablero completo. Ritter recupera a Bobi y lo abraza orgulloso; Lorry pulgar arriba.',
   'LORRY: "Great job!"', '¡ding! final', (26, None),
   'Cierra la continuidad de Bobi (B2→F1).'),
  ('F2', 's18', (170, 74, 1174, 695), '3:34', 6, 'Contrapicado, atardecer',
   'Todos se despiden; Pío sale volando libre con notitas.',
   'DUNNI: "Dunno? Let\'s find out!"  PÍO: "Tweet-tweet!"', 'trino', (26, None),
   'Pío libre, nunca enjaulado.'),
  ('F3', 'r29', None, '3:40', 8, 'Cielo, adelanto',
   'Adelanto EP04: diez globos suben al cielo. Wordmark oficial al cierre.',
   'DUNNI (off): "Next time: Ten Little Balloons!"', 'globos, campanita', (26, None),
   'Wordmark y título desde marcas/ (nunca IA). FIN ≈ 3:48.'),
 ]),
}

def fnt(p, s): return ImageFont.truetype(p, s)

def board(img, n, hi):
    """Vista previa del gráfico de edición: tira A–Z en la parte inferior."""
    d = ImageDraw.Draw(img, 'RGBA'); W, H = img.size
    cw = (W - 40) / 26; y0 = H - cw - 24
    d.rounded_rectangle((12, y0 - 8, W - 12, H - 12), 10, fill=(27, 42, 94, 215))
    f = fnt(TFONT, int(cw * .62))
    for i, ch in enumerate(ABC):
        x = 20 + i * cw
        on = i < n; lit = on and (hi == 'ALL' or hi == ch)
        blink = (hi == ch and not on)
        col = YEL if lit or blink else (LIME if on else (60, 74, 120))
        d.rounded_rectangle((x + 2, y0, x + cw - 2, y0 + cw), 5, fill=col + (255,))
        if on or blink:
            tw = d.textlength(ch, font=f)
            d.text((x + cw / 2 - tw / 2, y0 + cw * .08), ch, font=f, fill=NAVY)

PW, PH = 880, 495; GAP = 30; TXT = 360
for key, (title, shots) in SEQ.items():
    rows = (len(shots) + 2) // 3
    W = 3 * PW + 4 * GAP; H = 150 + rows * (PH + TXT + GAP)
    sh = Image.new('RGB', (W, H), (250, 247, 238)); d = ImageDraw.Draw(sh)
    d.rectangle((0, 0, W, 120), fill=NAVY)
    d.text((GAP, 18), f'EP03 · THE ABC TRAIN · SECUENCIA {key} — {title}', font=fnt(TFONT, 64), fill=YEL)
    d.text((W - 820, 46), 'Storyboard v2 · letras y wordmark se ponen en edición', font=fnt(BODY, 26), fill=(255, 255, 255))
    for k, (sid, fn, crop, t0, dur, enc, acc, dia, sfx, (n, hi), cont) in enumerate(shots):
        im = Image.open(os.path.join(SRC, fn + '.png')).convert('RGB')
        if crop: im = im.crop(crop)
        im = im.resize((PW, PH), Image.LANCZOS)
        im.save(os.path.join(OUTP, f'{sid}.jpg'), quality=86)
        board(im, n, hi)
        x = GAP + (k % 3) * (PW + GAP); y = 140 + (k // 3) * (PH + TXT + GAP)
        sh.paste(im, (x, y))
        d.rounded_rectangle((x + 12, y + 12, x + 150, y + 70), 12, fill=RED)
        d.text((x + 26, y + 14), sid, font=fnt(TFONT, 44), fill=(255, 255, 255))
        ty = y + PH + 12
        d.text((x, ty), f'{t0}  ·  {dur} s  ·  {enc}', font=fnt(BOLD, 26), fill=NAVY); ty += 40
        estado = 'vacío' if n == 0 else f'{ABC[0]}–{ABC[n-1]} ({n}/26)'
        for lab, val in (('Acción', acc), ('Audio', dia), ('SFX', sfx), ('Tablero', estado), ('Continuidad', cont)):
            lines = textwrap.wrap(val, 58)
            d.text((x, ty), lab + ':', font=fnt(BOLD, 22), fill=RED if lab == 'Continuidad' else NAVY)
            for ln in lines:
                d.text((x + 178, ty), ln, font=fnt(BODY, 22), fill=(40, 40, 40)); ty += 29
            ty += 6
    sh.save(os.path.join(OUTS, f'secuencia_{key}.jpg'), quality=85)
    print('ok', key, sh.size)
