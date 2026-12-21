"""Manual de personajes DUNNOS: lineamientos + elenco completo + fichas, en un solo PDF.

Uso: python3 manual_personajes.py <salida.pdf>
Reutiliza los datos y la ficha de fichas_personajes.py.
"""
import os, sys
from reportlab.lib.pagesizes import letter
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fichas_personajes import P, ficha, IMG, HERE, NAVY, LIME, PINK, GRAY  # noqa: E402

W, H = letter
TXT = HexColor('#1E2433')
ST = ParagraphStyle('t', fontName='Helvetica', fontSize=9.6, leading=13, textColor=TXT)
STM = ParagraphStyle('m', fontName='Courier', fontSize=7.6, leading=9.6, textColor=TXT)
page_no = [0]

MASTER = ('Create one original DUNNO character using the attached DUNNO reference and these immutable design rules. '
          'DUNNO is a surreal stylized 3D character species, not a realistic human. Skin base color is pure white #FFFFFF, '
          'like white paper, with neutral gray shading only: no Caucasian skin, peach, beige, pink blush, tan or reddish '
          'subsurface scattering. Very short compact torso, long legs, unusually long gently curved arms, match the approved '
          'reference limb lengths precisely. Large elegant hands with five elongated fingers including an opposable thumb. '
          'Sculptural navy hair, navy expressive eyes, simplified nose and ears, rounded oversized navy footwear. Preserve a '
          'sophisticated friendly silhouette, not baby proportions. Matte skin, subtle fabric texture, restrained sculptural '
          'hair detail, premium animated-feature lighting, neutral soft key light, clean contact shadows. Character identity: '
          '[IDENTITY]. Clothing: [OUTFIT]. Action: [POSE]. Full body, all fingers and shoes visible, neutral light gray studio '
          'background. Prioritize species anatomy over realistic likeness. No text, logo or watermark. Keep the exact same face, '
          'proportions, outfit colors and pattern placement across all related images.')
NEG = ('Avoid human skin tones, pink ears, skin pores, photorealism, normal human limb ratios, long torso, short legs, short '
       'fingers, baby face, enormous eyes, shiny vinyl, horror hands, fused fingers, extra fingers or limbs, changing costume, '
       'drifting patterns, heavy outlines, cropped hands or feet, illegible generated logos.')
VIDEO = ('Pixar-style 3D animated slapstick comedy short for preschool kids with fast cuts and very lively, agile, exaggerated '
         'cartoon acting: strong anticipation, squash and stretch, overshoot, bouncy follow-through, snappy timing, expressive '
         'faces. DUNNO characters: pure white #FFFFFF matte paper skin, no blush, navy dot eyes, very short torso, VERY LONG '
         'stilt legs, very long arms reaching the knees, big five-fingered hands, big round navy shoes. Prioritize DUNNO anatomy. '
         'No black bars, no text.')


def header(c, title, sub=''):
    c.setFillColor(NAVY)
    c.rect(0, H - 70, W, 70, fill=1, stroke=0)
    c.setFillColor(LIME)
    c.rect(0, H - 74, W, 4, fill=1, stroke=0)
    c.setFillColor(white)
    c.setFont('Helvetica-Bold', 20)
    c.drawString(40, H - 44, title)
    if sub:
        c.setFont('Helvetica', 10)
        c.drawRightString(W - 40, H - 42, sub)


def footer(c):
    page_no[0] += 1
    c.setFont('Helvetica', 7.5)
    c.setFillColor(GRAY)
    c.drawCentredString(W / 2, 14, f'DUNNOS · Manual de personajes · {page_no[0]}')
    c.showPage()


def para(c, text, x, y, w, st=ST, gap=5):
    p = Paragraph(text, st)
    _, h = p.wrap(w, 900)
    p.drawOn(c, x, y - h)
    return y - h - gap


def h2(c, text, y):
    c.setFillColor(PINK)
    c.rect(40, y - 14, 5, 16, fill=1, stroke=0)
    c.setFillColor(NAVY)
    c.setFont('Helvetica-Bold', 13)
    c.drawString(52, y - 11, text)
    return y - 26


def text_page(c, title, sub, blocks):
    header(c, title, sub)
    y = H - 100
    for kind, val in blocks:
        if kind == 'h':
            if y < 120:
                footer(c)
                header(c, title, sub + ' (cont.)')
                y = H - 100
            y = h2(c, val, y)
        elif kind == 'p':
            y = para(c, val, 40, y, W - 80)
        elif kind == 'm':
            y = para(c, val, 40, y, W - 80, STM, 8)
        elif kind == 'sw':
            x = 40
            for name, col in val:
                c.setFillColor(HexColor(col))
                c.setStrokeColor(HexColor('#9AA3B5'))
                c.roundRect(x, y - 46, 64, 40, 6, fill=1)
                c.setFillColor(TXT)
                c.setFont('Helvetica-Bold', 7.5)
                c.drawString(x, y - 56, name)
                c.setFont('Helvetica', 7)
                c.drawString(x, y - 65, col)
                x += 76
            y -= 78
    footer(c)


def portada(c):
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    for x, y, r, col in [(80, 700, 10, '#FFEE15'), (520, 730, 13, '#FFEE15'), (470, 640, 8, '#FF1D1D'), (120, 560, 7, '#64D722'),
                         (560, 470, 8, '#64D722'), (60, 420, 9, '#FF1D1D'), (540, 260, 7, '#FF5F94'), (90, 180, 8, '#FFEE15'),
                         (500, 120, 11, '#BBF000'), (300, 80, 7, '#FF5F94')]:
        c.setFillColor(HexColor(col))
        c.circle(x, y, r, fill=1, stroke=0)
    logo = os.path.join(HERE, '..', 'marcas', 'logo_dunnos_kids.png')
    ir = ImageReader(logo)
    w0, h0 = ir.getSize()
    c.drawImage(ir, W / 2 - 160, 470, 320, 320 * h0 / w0, mask='auto')
    c.setFillColor(white)
    c.setFont('Helvetica-Bold', 30)
    c.drawCentredString(W / 2, 400, 'Manual de personajes')
    c.setFont('Helvetica', 13)
    c.drawCentredString(W / 2, 374, 'Lineamientos de la especie DUNNO · elenco completo · fichas')
    ii = os.path.join(HERE, '..', 'marcas', 'logo_ingles_individual.png')
    ir = ImageReader(ii)
    w0, h0 = ir.getSize()
    c.drawImage(ir, W / 2 - 90, 200, 180, 180 * h0 / w0, mask='auto')
    c.setFont('Helvetica', 9)
    c.setFillColor(HexColor('#AFC0E8'))
    c.drawCentredString(W / 2, 60, f'{len(P)} personajes · documento interno de producción y registro')
    footer(c)


def indice(c):
    text_page(c, 'Contenido', '', [
        ('p', '<b>1. Lineamientos de la especie DUNNO</b> — anatomía, rostro, material y lo que nunca se hace.'),
        ('p', '<b>2. Paleta de color</b> — colores de marca y cómo se usan en vestuario.'),
        ('p', '<b>3. Excepciones a la especie</b> — peluches, perritos y pajaritos.'),
        ('p', '<b>4. Animación y estilo</b> — movimiento tipo Pixar, mundo alrededor, formatos.'),
        ('p', '<b>5. Valores y mensajes</b> — lo que cada historia siembra.'),
        ('p', '<b>6. Reglas de marca</b> — logos, lenguaje, uso de IA.'),
        ('p', '<b>7. Elenco completo</b> — los personajes en una sola vista.'),
        ('p', '<b>8. Fichas de personaje</b> — una por personaje, con imagen, rasgos, personalidad, frase, colores y origen del diseño. Las marcadas como desarrolladas con apoyo de IA se revisan y aprueban por el titular.'),
        ('p', '<b>9. Prompts maestros</b> — textos base para generar imágenes y video.'),
    ])


def lineamientos(c):
    text_page(c, '1. La especie DUNNO', 'Lineamientos', [
        ('p', 'Los DUNNOS son una especie de personajes 3D estilizados y surrealistas, <b>no son humanos realistas</b>. '
              'Todos los personajes de persona del universo (maestros, niños y familia) comparten esta anatomía. '
              'El <b>cuerpo se respeta al 100 %</b>; solo el rostro puede ser hasta un 20 % más expresivo para la animación.'),
        ('h', 'Anatomía (inamovible)'),
        ('p', '• <b>Piel:</b> blanco puro #FFFFFF, mate como papel, con sombras grises neutras. Nunca tono de piel humana, '
              'durazno, beige, rubor rosa ni orejas rosadas.<br/>'
              '• <b>Tronco:</b> muy corto y compacto.<br/>'
              '• <b>Piernas:</b> muy largas, tipo zancos. Son el rasgo que más se reconoce.<br/>'
              '• <b>Brazos:</b> muy largos y suavemente curvos; <b>llegan a las rodillas</b>.<br/>'
              '• <b>Manos:</b> grandes y elegantes, cinco dedos alargados con pulgar oponible.<br/>'
              '• <b>Pies:</b> zapatos redondos, grandes, siempre azul marino.<br/>'
              '• <b>Silueta:</b> sofisticada y amigable; nunca proporciones de bebé, ni siquiera en Nico (3 años).'),
        ('h', 'Rostro y cabello'),
        ('p', '• Ojos de punto azul marino, expresivos, nunca enormes.<br/>'
              '• Nariz y orejas simplificadas.<br/>'
              '• Cabello escultórico azul marino, con poco detalle; cada personaje tiene un peinado propio que no cambia '
              '(chongo alto de Keen, chongos rizados de Stella, trenzas de Pia, copete de Ritter…).<br/>'
              '• Para animar: expresión hasta 20 % más marcada (sonrisas, cejas, sorpresa), sin deformar el diseño.'),
        ('h', 'Material y luz'),
        ('p', 'Piel mate, textura sutil de tela en la ropa, iluminación de película animada premium con luz suave y sombras '
              'de contacto limpias. Sin brillo de vinil ni contornos gruesos.'),
        ('h', 'Consistencia'),
        ('p', 'Cada personaje conserva siempre el mismo rostro, proporciones, colores de ropa y posición de los estampados. '
              'El vestuario de su ficha es su vestuario oficial; solo cambia cuando la historia lo pide (pijama, suéter, '
              'disfraz) y vuelve después.'),
        ('h', 'Nunca'),
        ('p', 'Tonos de piel humana · orejas rosadas · poros · fotorrealismo · proporciones humanas normales · tronco largo · '
              'piernas cortas · dedos cortos · cara de bebé · ojos enormes · vinil brillante · manos deformes, dedos de más o '
              'fusionados · cambiar el vestuario sin motivo · estampados que se mueven · contornos gruesos · manos o pies '
              'cortados en plano completo · logos generados por IA.'),
    ])
    text_page(c, '2. Paleta de color', 'Lineamientos', [
        ('p', 'La paleta sale del brandbook DUNNO. La piel siempre es blanca y el cabello, ojos y zapatos siempre marinos; '
              'el color de cada personaje vive en su ropa.'),
        ('sw', [('Navy', '#072A77'), ('Blanco', '#FFFFFF'), ('Lima', '#BBF000'), ('Rosa', '#FF5F94'),
                ('Amarillo', '#FFEE15'), ('Rojo', '#FF1D1D'), ('Verde', '#64D722')]),
        ('p', '• <b>Navy #072A77</b>: cabello, ojos, zapatos, textos. También es “el negro DUNNO” (por ejemplo, el pelo de Mago).<br/>'
              '• <b>Lima #BBF000</b>: color firma de la marca; píldora “KIDS”, acentos y etiquetas.<br/>'
              '• <b>Rosa, amarillo, rojo, verde</b>: vestuario y confeti. Máximo dos o tres colores por atuendo.<br/>'
              '• Los peluches tienen su propio color de cuerpo (ver fichas) para distinguirse a primera vista.'),
        ('h', '3. Excepciones a la especie'),
        ('p', '<b>Peluches</b> (Dunni, Mimi, Bobi, Lili, Tiki, Nani, Popi, Chiqui, Coco): juguetes dentro del mundo DUNNO. '
              'Silueta redonda de pera, fieltro mate, ojos de punto marino con brillo, mejillas rosadas, bracitos y patitas '
              'cortitas. Cada uno pertenece a un personaje y cobra vida cuando hay una pregunta. Dunni es el anfitrión del canal.'),
        ('p', '<b>Perritos rescatados</b> (Camilo, Lola, Mago, Ramoncito, Rosendo, Clementina, Bolo): animales 3D estilizados, '
              'muy tiernos, pelo en mechones redondeados tipo algodón (no hebras realistas), ojos oscuros grandes y suaves. '
              'Cada uno tiene su accesorio fijo (collar, moño, paliacate, suéter o arnés). Siempre un solo perro de cada uno en '
              'escena. Siempre adoptados, felices y bien cuidados; nunca tristes, heridos ni en jaula.'),
        ('p', '<b>Pajaritos</b> (Pío, Rosita, Kiwi): redondos, mate, plumas simplificadas. <b>Siempre libres</b>: entran y salen '
              'volando, visitan el comedero del jardín. <b>Nunca en jaula.</b>'),
        ('h', '4. Animación y estilo'),
        ('p', '• <b>Cuerpo DUNNO 100 %, rostro +20 % de expresión, mundo alrededor estilo Pixar</b> (fondos cálidos, luz suave, '
              'objetos con volumen).<br/>'
              '• Actuación ágil y exagerada de caricatura: anticipación, squash &amp; stretch, overshoot, follow-through rebotón, '
              'timing rápido. Las piernas y brazos largos se aprovechan en los gags (pasos enormes, alcanzar cosas lejanas).<br/>'
              '• Comedia física amable: nadie se lastima, nadie se burla de nadie.<br/>'
              '• Formatos: Shorts/Reels 9:16 1080×1920; episodios 16:9 1920×1080; 30 fps, MP4 H.264 + AAC.'),
    ])
    text_page(c, '5. Valores y mensajes', 'Lineamientos', [
        ('p', '• <b>Adoptar y rescatar:</b> los perritos cuentan, siempre con final feliz, cómo encontraron su casa. '
              '“Every pup deserves a home.”<br/>'
              '• <b>Cuidar a los animales sin encerrarlos:</b> los pájaros viven libres.<br/>'
              '• <b>Intentarlo otra vez sin frustración:</b> equivocarse es parte de aprender (Ritter, “Can I try again?”).<br/>'
              '• <b>Familia y amistad:</b> abrazos, ayudar, celebrar al otro.<br/>'
              '• <b>Aprender jugando:</b> el inglés se practica cantando, repitiendo y moviéndose.'),
        ('h', '6. Reglas de marca'),
        ('p', '• <b>Logos:</b> “dunnos KIDS” e “Inglés Individual” solo desde los archivos oficiales (carpeta marcas/), '
              'añadidos en edición. <b>Nunca se generan con IA</b> ni se dibujan dentro de una escena generada.<br/>'
              '• <b>Lenguaje:</b> Inglés Individual no da “clases”: se habla de <b>práctica</b> y <b>entrenamiento</b>, '
              'en grupos de máximo 6 personas.<br/>'
              '• <b>Cierre:</b> cada video termina con la tarjeta de marca (logos oficiales + “¡Suscríbete!”).<br/>'
              '• <b>Títulos:</b> español primero, frase en inglés del video, emoji; nunca prometer algo que el video no enseña.<br/>'
              '• <b>Uso de IA:</b> la IA anima y desarrolla escenas a partir de los diseños originales. Los diseños base, nombres, '
              'historias y lineamientos son del titular; los personajes nuevos se revisan y aprueban por el titular antes de usarse.<br/>'
              '• <b>Privacidad:</b> no se publican fotos personales (por ejemplo, las fotos reales de los perros).'),
        ('h', 'Marca registrada'),
        ('p', 'DUNNOS es marca registrada ante el IMPI (México). Los personajes se protegen además con registro de obra y reserva '
              'de derechos ante INDAUTOR (ver fichas).'),
    ])


def elenco(c):
    groups = []
    for d in P:
        if not groups or groups[-1][0] != d[0]:
            groups.append((d[0], []))
        groups[-1][1].append(d)
    header(c, '7. Elenco completo', f'{len(P)} personajes')
    y = H - 92
    for g, items in groups:
        n = len(items)
        cols = min(n, 9)
        rows = (n + cols - 1) // cols
        cw = (W - 80) / 9
        ch = 84 if g in ('Maestros fundadores', 'Dunnos Kids', 'Familia en casa') else 60
        need = 18 + rows * (ch + 16)
        if y - need < 30:
            footer(c)
            header(c, '7. Elenco completo', '(cont.)')
            y = H - 92
        c.setFillColor(NAVY)
        c.setFont('Helvetica-Bold', 10)
        c.drawString(40, y - 10, g)
        y -= 18
        for i, d in enumerate(items):
            r, k = divmod(i, cols)
            x0, y0 = 40 + k * cw, y - r * (ch + 16)
            c.setFillColor(HexColor('#F2F4F8'))
            c.roundRect(x0 + 2, y0 - ch, cw - 4, ch, 6, fill=1, stroke=0)
            path = os.path.join(IMG, d[3])
            if os.path.exists(path):
                ir = ImageReader(path)
                w0, h0 = ir.getSize()
                s = min((cw - 10) / w0, (ch - 6) / h0)
                c.drawImage(ir, x0 + (cw - w0 * s) / 2, y0 - ch + 3 + (ch - 6 - h0 * s) / 2, w0 * s, h0 * s)
            c.setFillColor(TXT)
            c.setFont('Helvetica-Bold', 7.5)
            c.drawCentredString(x0 + cw / 2, y0 - ch - 10, d[1])
        y -= rows * (ch + 16) + 6
    footer(c)


def fichas(c):
    for i in range(0, len(P), 2):
        ficha(c, H - 30, P[i])
        if i + 1 < len(P):
            ficha(c, H / 2 - 4, P[i + 1])
        footer(c)


def prompts(c):
    text_page(c, '9. Prompts maestros', 'Producción', [
        ('p', 'Textos base en inglés para generar imágenes y video con IA. Se reemplazan [IDENTITY], [OUTFIT] y [POSE] con '
              'los datos de la ficha y se adjunta siempre la imagen de referencia aprobada del personaje.'),
        ('h', 'Personaje DUNNO (imagen)'),
        ('m', MASTER),
        ('h', 'Negativo (lo que se evita)'),
        ('m', NEG),
        ('h', 'Video (animación estilo Pixar)'),
        ('m', VIDEO),
        ('p', 'Agregar al final de cada prompt de video: “Only one [nombre del perro]” cuando aparece un perrito, y '
              '“always free, never in a cage” cuando aparecen pájaros.'),
    ])


out = sys.argv[1]
c = canvas.Canvas(out, pagesize=letter)
c.setTitle('DUNNOS · Manual de personajes')
portada(c)
indice(c)
lineamientos(c)
elenco(c)
fichas(c)
prompts(c)
c.save()
print(out, page_no[0], 'páginas')
