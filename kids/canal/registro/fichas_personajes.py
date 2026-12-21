"""Fichas de personajes de Dunnos Kids para la reserva de derechos (INDAUTOR, México).

Uso: python3 fichas_personajes.py <salida.pdf>
Genera una portada con instrucciones y una ficha por personaje (2 por página), con imagen,
descripción física, personalidad, frase, colores y origen del diseño.
"""
import os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', 'img')
NAVY, LIME, PINK, GRAY = HexColor('#072A77'), HexColor('#BBF000'), HexColor('#FF5F94'), HexColor('#5B6479')

ESPECIE = ('Especie DUNNO: piel blanco puro (#FFFFFF) mate como papel, tronco muy corto, piernas y brazos '
           'muy largos (los brazos llegan a las rodillas), manos grandes de cinco dedos alargados, cabello '
           'escultórico y ojos color azul marino, nariz y orejas simplificadas, zapatos redondos marinos.')
PELUCHE = ('Peluche redondo con silueta de pera, textura de fieltro mate, ojos de punto marino con brillo '
           'blanco, mejillas rosadas, bracitos y patitas cortitas. Es un juguete dentro del mundo DUNNO.')

ORIG = 'Diseño original del titular (brandbook DUNNO / Dunnos Kids Club).'
ORIG_N = 'Diseño original del titular (Dunnos Kids Club); nombre asignado en la biblia del canal.'
NUEVO = ('Personaje nuevo del universo DUNNO, desarrollado con apoyo de IA a partir del estilo del titular. '
         'Revisar y completar el aporte creativo humano antes de presentar.')
RESCATE = ('Inspirado en un perro real del titular y su historia de rescate; imagen desarrollada con apoyo '
           'de IA en el estilo DUNNO. Revisar y completar el aporte creativo humano antes de presentar.')

# (grupo, nombre, rol, imagen, especie/base, descripción física, personalidad, frase, colores, origen)
P = [
 ('Maestros fundadores', 'Keen', 'Maestra guía', 'keen.jpg', ESPECIE,
  'Mujer adulta. Cabello largo azul marino con chongo alto en la coronilla. Blusa corta lima con arcos '
  'blancos, pantalón rosa ancho de tiro alto, zapatos marinos.',
  'Serena y amable; acompaña todos los días y abre los episodios de rutina.',
  'Ready? Let’s practice together!', ['#FFFFFF', '#072A77', '#BBF000', '#FF5F94'], ORIG),
 ('Maestros fundadores', 'Lorry', 'Maestro guía', 'lorry.jpg', ESPECIE,
  'Hombre adulto. Copete azul marino y bigote marino rizado. Camisa amarilla abierta sobre playera roja, '
  'pantalón lima, zapatos marinos.',
  'Chistoso e ingenioso; lo explica todo con humor. Presenta los números y los juegos.',
  'Easy peasy, lemon squeezy!', ['#FFFFFF', '#072A77', '#FFEE15', '#FF1D1D', '#BBF000'], ORIG),
 ('Dunnos Kids', 'Maddy', 'La curiosa', 'kid2.jpg', ESPECIE,
  'Niña. Cabello marino corto estilo bob con fleco. Blusa rosa con corazones, short lima.',
  'Le encanta descubrir palabras nuevas; protagonista de los episodios de colores.',
  'What’s that? Let’s find out!', ['#FFFFFF', '#072A77', '#FF5F94', '#BBF000'], ORIG),
 ('Dunnos Kids', 'Ritter', 'El preguntón', 'kid3.jpg', ESPECIE,
  'Niño. Copete marino hacia arriba. Playera polo de rayas verticales lima y marino con bolsillo amarillo, '
  'pantalón amarillo.',
  'Pregunta y lo intenta una y otra vez; modela el “try again” sin frustración.',
  'Can I try again?', ['#FFFFFF', '#072A77', '#BBF000', '#FFEE15'], ORIG),
 ('Dunnos Kids', 'Stella', 'La cantante', 'kid0.jpg', ESPECIE,
  'Niña. Dos chongos grandes de rizos marinos. Playera marina con estrellas amarillas, short lima.',
  'Dirige los coros y los “repeat after me”.',
  'Sing it with me!', ['#FFFFFF', '#072A77', '#FFEE15', '#BBF000'], ORIG_N),
 ('Dunnos Kids', 'Tomi', 'El que no se está quieto', 'kid1.jpg', ESPECIE,
  'Niño. Cabello marino en picos. Playera lima con franjas marinas, pantalón amarillo.',
  'Corre, salta y baila; dueño de las canciones de acciones y deportes.',
  'Jump! Run! Go, go, go!', ['#FFFFFF', '#072A77', '#BBF000', '#FFEE15'], ORIG_N),
 ('Dunnos Kids', 'Pia', 'La artista', 'kid4.jpg', ESPECIE,
  'Niña. Dos trenzas marinas largas. Vestido rosa con lunares rojos.',
  'Dibuja, cuida a los animales y explica los sentimientos.',
  'I feel happy today!', ['#FFFFFF', '#072A77', '#FF5F94', '#FF1D1D'], ORIG_N),
 ('Dunnos Kids', 'Lulú', 'La bailarina', 'kid5.jpg', ESPECIE,
  'Niña. Dos chonguitos marinos redondos. Blusa roja con estrellas blancas, falda marina.',
  'Hermana de Maddy; inventa los pasos de cada coro.',
  'Shake, shake, shake!', ['#FFFFFF', '#072A77', '#FF1D1D'], ORIG_N),
 ('Familia en casa', 'Mamá Dana', 'Mamá', 'gen/dana.jpg', ESPECIE,
  'Mujer adulta. Cabello marino a los hombros con diadema lima. Suéter rosa corto de punto, pantalón '
  'marino ancho de tiro alto.',
  'Cálida y paciente.', 'Good morning, sweetie!', ['#FFFFFF', '#072A77', '#FF5F94', '#BBF000'], NUEVO),
 ('Familia en casa', 'Papá Leo', 'Papá', 'gen/leo.jpg', ESPECIE,
  'Hombre adulto, sin bigote. Cabello marino corto y despeinado. Camisa verde de manga corta, pantalón '
  'amarillo de tiro alto.',
  'Juguetón; cocinero de hot cakes.', 'Pancakes for everybody!', ['#FFFFFF', '#072A77', '#64D722', '#FFEE15'], NUEVO),
 ('Familia en casa', 'Abuela Bea', 'Abuela', 'gen/bea.jpg', ESPECIE,
  'Mujer mayor. Chongo bajo marino con un mechón blanco, lentes redondos marinos. Cárdigan amarillo sobre '
  'blusa rosa, falda marina.',
  'Hornea galletas y cuenta cuentos.', 'Cookies are ready!', ['#FFFFFF', '#072A77', '#FFEE15', '#FF5F94'], NUEVO),
 ('Familia en casa', 'Abuelo Gus', 'Abuelo', 'gen/gus.jpg', ESPECIE,
  'Hombre mayor. Cejas grandes, barba corta redonda marina. Chaleco lima sobre camisa roja, pantalón '
  'marino, gorra plana marina.',
  'Jardinero y fan del fútbol.', 'Look at my tomatoes!', ['#FFFFFF', '#072A77', '#BBF000', '#FF1D1D'], NUEVO),
 ('Familia en casa', 'Nico', 'Hermanito (3 años)', 'gen/nico.jpg', ESPECIE,
  'Niño pequeño con proporciones DUNNO. Un rizo marino en la frente. Overol corto amarillo sobre playera '
  'verde de rayas.',
  'El más chiquito; repite una palabra por episodio.', 'Ball! Ball!', ['#FFFFFF', '#072A77', '#FFEE15', '#64D722'], NUEVO),
]
PEL = [('Dunni', 'Peluche de Lulú, anfitrión del canal', 'dunni', 'naranja (#FC652E) con panza durazno, signo “?” marino en la panza y estrellita amarilla arriba',
        'Cobra vida cuando hay una pregunta y cierra cada Short.', 'Dunno? Let’s find out!', ['#FC652E', '#FFD9C2', '#072A77', '#FFEE15']),
       ('Mimi', 'Peluche de Maddy', 'mimi', 'rosa (#FF8FB8) con panza rosa pálido y moño magenta',
        'Guía de los colores; se pinta de un color distinto en cada Short.', 'Pink! Pink! I love pink!', ['#FF8FB8', '#FFD6E5', '#C2187A']),
       ('Bobi', 'Peluche de Ritter', 'bobi', 'azul rey (#01539D) con panza azul claro y lentes redondos marinos',
        'Cuenta todo lo que ve; el de los números.', 'One, two, three… count with me!', ['#01539D', '#A9D2F5', '#072A77']),
       ('Lili', 'Peluche de Stella', 'lili', 'morado (#9B7BFF) con panza lila y dos coletas amarillas',
        'Canta los coros con Stella.', 'La la la, sing along!', ['#9B7BFF', '#DCD0FF', '#FFEE15']),
       ('Tiki', 'Peluche de Tomi', 'tiki', 'menta (#5ED6A6) con panza menta pálido y gorra naranja',
        'No se está quieto; el de las acciones.', 'Jump, jump, jump!', ['#5ED6A6', '#CFF5E6', '#FF8A00']),
       ('Nani', 'Peluche de Pia', 'nani', 'lima (#C9D77F) con panza lima pálido y chonguito blanco',
        'Le encanta la comida; el de food.', 'Yummy, yummy apple!', ['#C9D77F', '#EEF3D2', '#FFFFFF']),
       ('Popi', 'Peluche del Abuelo Gus', 'popi', 'celeste (#7FD3FF) con panza azul pálido y bigote blanco',
        'Cuenta del clima y las estaciones.', 'Is it sunny or rainy?', ['#7FD3FF', '#D8F1FF', '#FFFFFF']),
       ('Chiqui', 'Peluche de Nico', 'chiqui', 'amarillo (#FFD23F) con panza crema y chupón azul',
        'Dice una sola palabra por episodio, igual que Nico.', 'Ball!', ['#FFD23F', '#FFF3C9', '#01539D']),
       ('Coco', 'Peluche de Clementina', 'coco', 'café (#D9A066) con panza beige y orejas largas café oscuro',
        'Hace los sonidos de los animales.', 'Woof! Moo! Quack!', ['#D9A066', '#F1DDBF', '#6B4226'])]
for n, rol, img, look, pers, say, cols in PEL:
    P.append(('Peluches', n, rol, f'gen/{img}.jpg', PELUCHE, f'Cuerpo {look}. Sin ropa.', pers, say, cols, NUEVO))
PERROS = [('Camilo', 'Poodle blanco', 'camilo', 'Poodle blanco de pelo esponjado tipo osito, orejas largas rizadas, cola arriba. Collar lima con placa de corazón marino.',
           'Lo encontraron en un parque buscando a su familia; lo adoptaron Maddy y Lulú. Guardián de la puerta.', 'Woof! Welcome home!', ['#FFFFFF', '#072A77', '#BBF000']),
          ('Lola', 'Poodle toy', 'lola', 'Poodle pequeña color crema con tono durazno en las orejas, orejas largas esponjadas. Moño rosa en una oreja.',
           'Llegó al refugio con Camilo y los adoptaron juntos. Coqueta, le encanta bailar con Lulú.', 'Together is better!', ['#FFF3E2', '#072A77', '#FF5F94']),
          ('Mago', 'Poodle negro', 'mago', 'Poodle de rizos azul marino profundo (el negro DUNNO) con brillo blanco en los ojos. Paliacate amarillo con estrellas.',
           'Nadie lo adoptaba por ser negro y tímido; Lorry lo eligió. Aparece en cada truco de magia.', 'Abracadabra… woof!', ['#072A77', '#FFEE15', '#FFFFFF']),
          ('Ramoncito', 'Chihuahua peludo', 'ramoncito', 'Chihuahua diminuto de pelo largo blanco, orejas grandes con flecos. Suéter rojo tejido.',
           'Vivía en la calle con frío; ahora duerme junto al Abuelo Gus.', 'Brrr… now I’m warm!', ['#FFFFFF', '#072A77', '#FF1D1D']),
          ('Rosendo', 'Poodle gordito', 'rosendo', 'Poodle blanco regordete, pelo esponjado como algodón, cabeza redonda. Paliacate amarillo.',
           'Adoptado ya grandecito; el más tranquilo, siempre en siesta, espera sus galletas con la Abuela Bea.', 'Is that a dog cookie?', ['#FFFFFF', '#072A77', '#FFEE15']),
          ('Clementina', 'Chihuahua con cara de galgo', 'clementina', 'Pequeña, negra y delgada, hocico largo de galgo, orejas grandes con interior café, manchita blanca en el pecho. Arnés verde.',
           'Llegó flaquita y asustada; con paciencia aprendió a confiar. La más rápida; vive con Pia.', 'I’m small but I’m fast!', ['#1B1B22', '#FFFFFF', '#64D722']),
          ('Bolo', 'Perrito de la casa', 'bolo', 'Cachorro blanco mate en el lenguaje DUNNO, orejas marinas caídas, patas largas. Collar lima con placa “?”.',
           'El primero de la casa; jefe de la manada de rescatados.', 'Woof woof!', ['#FFFFFF', '#072A77', '#BBF000'])]
for n, rol, img, look, pers, say, cols in PERROS:
    P.append(('Perritos rescatados', n, rol, f'gen/{img}.jpg', 'Animal estilizado (no es de la especie DUNNO).',
              look, pers, say, cols, RESCATE if n != 'Bolo' else NUEVO))
AVES = [('Pío', 'Canario', 'pio', 'Canario redondo amarillo mate, plumas simplificadas, ojos marinos, piquito rosa.',
         'El primero en despertar; canta el “good morning” desde la ventana.', 'Tweet! Good morning!', ['#FFEE15', '#072A77', '#FF5F94']),
        ('Rosita', 'Pajarita rosa', 'rosita', 'Pajarita redonda rosa con panza más clara y copete, ojos marinos, pico amarillo.',
         'Curiosa y parlanchina; repite las palabras en inglés.', 'Tweet! Say it again!', ['#FF5F94', '#072A77', '#FFEE15']),
        ('Kiwi', 'Periquito rescatado', 'kiwi', 'Periquito redondo lima con alas verdes, ojos marinos, pico amarillo.',
         'Se cayó del nido, Pia lo cuidó y lo dejó ir libre; regresa a saludar.', 'Tweet! Thank you, Pia!', ['#BBF000', '#64D722', '#072A77'])]
for n, rol, img, look, pers, say, cols in AVES:
    P.append(('Pajaritos (siempre libres)', n, rol, f'gen/{img}.jpg', 'Ave estilizada que vive libre en el jardín.',
              look, pers, say, cols, NUEVO))

ST = ParagraphStyle('b', fontName='Helvetica', fontSize=8.6, leading=11, textColor=HexColor('#1E2433'))
W, H = letter


def para(c, text, x, y, w):
    p = Paragraph(text, ST)
    _, h = p.wrap(w, 400)
    p.drawOn(c, x, y - h)
    return y - h - 4


def ficha(c, y0, d):
    grupo, n, rol, img, base, fis, pers, say, cols, origen = d
    hgt = H / 2 - 36
    c.setStrokeColor(HexColor('#D9DDE6'))
    c.roundRect(28, y0 - hgt, W - 56, hgt, 10)
    c.setFillColor(NAVY)
    c.roundRect(28, y0 - 34, W - 56, 34, 10, fill=1, stroke=0)
    c.rect(28, y0 - 34, W - 56, 12, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont('Helvetica-Bold', 16)
    c.drawString(44, y0 - 23, n)
    c.setFont('Helvetica', 9.5)
    c.drawRightString(W - 44, y0 - 22, f'{grupo} · {rol}')
    # imagen
    path = os.path.join(IMG, img)
    ix, iy, iw, ih = 40, y0 - hgt + 14, 150, hgt - 62
    if os.path.exists(path):
        ir = ImageReader(path)
        w0, h0 = ir.getSize()
        s = min(iw / w0, ih / h0)
        c.drawImage(ir, ix + (iw - w0 * s) / 2, iy + (ih - h0 * s) / 2, w0 * s, h0 * s)
    x, w = 205, W - 205 - 44
    y = y0 - 48
    for lab, txt in (('Tipo de personaje', 'Personaje ficticio / simbólico de la serie animada “Dunnos Kids”.'),
                     ('Base de diseño', base), ('Descripción física', fis), ('Personalidad y papel', pers),
                     ('Frase característica', f'“{say}”'), ('Origen del diseño', origen)):
        y = para(c, f'<b>{lab}:</b> {txt}', x, y, w)
    c.setFont('Helvetica-Bold', 8.6)
    c.setFillColor(HexColor('#1E2433'))
    c.drawString(x, y - 10, 'Colores:')
    cx = x + 44
    for col in cols:
        c.setFillColor(HexColor(col))
        c.setStrokeColor(HexColor('#9AA3B5'))
        c.rect(cx, y - 14, 14, 14, fill=1)
        c.setFillColor(GRAY)
        c.setFont('Helvetica', 7)
        c.drawString(cx + 17, y - 10, col)
        cx += 62


def portada(c):
    c.setFillColor(NAVY)
    c.rect(0, H - 170, W, 170, fill=1, stroke=0)
    logo = os.path.join(HERE, '..', 'marcas', 'logo_dunnos_kids.png')
    if os.path.exists(logo):
        c.drawImage(ImageReader(logo), 40, H - 120, 230, 230 * 0.3, mask='auto', preserveAspectRatio=True)
    c.setFillColor(white)
    c.setFont('Helvetica-Bold', 22)
    c.drawString(40, H - 150, 'Fichas de personajes · Reserva de derechos')
    y = H - 205
    txt = [
        '<b>Trámite:</b> INDAUTOR-02-001, modalidad A: personajes ficticios o simbólicos (México).',
        '<b>Titular:</b> ____________________________________________ (persona física o moral dueña de la marca DUNNOS).',
        '<b>Autor(es) del diseño original:</b> ____________________________________________',
        '<b>Fecha de creación del diseño original:</b> ______________ &nbsp; <b>Primera difusión pública:</b> ______________',
        '<b>Obra donde aparecen:</b> serie animada y canal de YouTube “Dunnos Kids”; brandbook DUNNO; manual Dunnos Kids Club.',
        '',
        '<b>Cómo usar este documento</b>',
        '1. Cada ficha resume lo que identifica al personaje: nombre, rasgos físicos, personalidad, frase y colores. '
        'Es la base para la solicitud de cada reserva (una solicitud por personaje).',
        '2. <b>Prioridad 1 – diseños originales del titular</b> (Keen, Lorry, Maddy, Ritter, Stella, Tomi, Pia, Lulú): '
        'adjunta los archivos originales del brandbook y del Kids Club con su fecha. Si los hizo un diseñador o agencia, '
        'adjunta el contrato de obra por encargo o la cesión de derechos.',
        '3. <b>Personajes nuevos</b> (familia, peluches, perritos, pajaritos): se desarrollaron con apoyo de IA. En México, '
        'la SCJN (2025) resolvió que lo generado solo por IA no es registrable, así que antes de presentarlos el titular '
        'debe revisar, corregir y hacer suyas las descripciones (nombres, historia, personalidad, rasgos), o encargar a un '
        'diseñador una hoja de personaje oficial. Guarda borradores y fechas como prueba del aporte humano.',
        '4. Los perritos están inspirados en los perros reales del titular y sus historias de rescate: esa historia y '
        'sus nombres son aporte propio. No adjuntes fotos personales a menos que sea necesario.',
        '5. Confirma requisitos y costos vigentes en indautor.gob.mx o con tu abogado de propiedad intelectual antes de pagar.',
        '',
        f'<b>Total de personajes:</b> {len(P)} · 8 originales del titular · {len(P) - 8} nuevos del universo DUNNO.',
    ]
    for t in txt:
        y = para(c, t, 40, y, W - 80) - (6 if t else 8)


if __name__ == '__main__':
    out = sys.argv[1]
    c = canvas.Canvas(out, pagesize=letter)
    c.setTitle('Dunnos Kids · Fichas de personajes para reserva de derechos')
    portada(c)
    c.showPage()
    for i in range(0, len(P), 2):
        ficha(c, H - 30, P[i])
        if i + 1 < len(P):
            ficha(c, H / 2 - 4, P[i + 1])
        c.setFont('Helvetica', 7.5)
        c.setFillColor(GRAY)
        c.drawCentredString(W / 2, 14, f'Dunnos Kids · Fichas de personajes · {i // 2 + 2}')
        c.showPage()
    c.save()
    print(out, len(P), 'personajes')
