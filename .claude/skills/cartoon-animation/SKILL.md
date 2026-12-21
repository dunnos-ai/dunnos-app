---
name: "cartoon-animation"
description: "Convierte una idea de cartoon de Dunnos Kids en storyboard (Nano Banana) y luego en animación (Seedance 2.5 o Kling 4.5) en Higgsfield, con los personajes DUNNO ya aprobados. Úsalo al pedir un cartoon o short animado estilo Pixar."
---

# Cartoon Animation · Dunnos Kids

Adaptado del skill "skill-cartoon-animation" (guía "Tu historia, en cartoon", @ignaciovasconez) a las reglas de marca de DUNNO y Dunnos Kids. Necesita el conector de **Higgsfield** (`https://mcp.higgsfield.ai/mcp`) activo en la sesión; si no está, prepara solo el storyboard en texto y avisa.

Flujo: **historia en texto → storyboard (con los personajes ya diseñados) → cambios → animación → tarjeta final de marca**.

Respuestas siempre en español latino y concisas. Los diálogos del cartoon van en **inglés sencillo** (el canal enseña inglés). Nunca uses personajes con copyright (Pixar, Disney, etc.): solo el *estilo* de render 3D animado.

---

## Reglas de marca (obligatorias, pesan más que el resto del skill)

- **Personajes DUNNO**: piel blanco puro #FFFFFF y mate, como papel, sin tonos de piel humana ni rubor; tronco muy corto, piernas largas, brazos largos con curva suave; manos grandes de cinco dedos largos; pelo escultórico y ojos azul marino; zapatos grandes azul marino. No son humanos realistas. Prompt maestro y negativos en `kids/canal/index.html` (`MASTER` y `NEG`).
- Nunca escribas "subsurface skin" ni "realistic skin" para un DUNNO. Usa "pure white matte skin like paper, neutral gray shading".
- **Peluches y animales** son la excepción a esas reglas (Dunni, los perritos, los pajaritos).
- Los pajaritos siempre viven **libres, nunca en jaula**. Las historias de rescate siempre tienen **final feliz**.
- **Nunca se genera un logo** con IA. Al final se agrega la tarjeta de marca (dunnos KIDS + Inglés Individual) con `kids/canal/endcard.py`; los logos están en `kids/canal/marcas/`.
- En guiones y textos no se habla de "clases": es **práctica y entrenamiento** en inglés.
- **Formato por defecto: 9:16, 1080×1920, 30 fps, MP4 H.264 + AAC** (Shorts/Reels). Para video largo: 16:9, 1920×1080.

### Prompt DUNNO perfeccionado (aprobado por el usuario, 20 dic 2026)

Con solo "pure white matte skin" y la imagen de Maddy, Nano Banana "humaniza" a los DUNNO. Salen con ojos grandes tipo anime, rubor, brazos y piernas normales, manos chicas, y de rodillas para esconder las piernas. Para que no pase:

1. **Referencias, siempre dos:** la imagen maestra del personaje y la de especie `kids/canal/img/kids6.jpg` (los 6 niños del manual). En Higgsfield la de especie es el media_id `3b6a6015-e4b2-41dc-adcd-f63d38195d5e`. En los paneles, el frame clave va primero y `kids6.jpg` segundo.
2. **Bloque fijo de anatomía**, pegado tal cual en cada prompt de imagen y de video que tenga un DUNNO:

```
[Name] is the DUNNO species exactly like the [name] reference and the six DUNNO kids reference: a surreal stylized toy-like 3D character, NOT a realistic or anime child. Pure white #FFFFFF matte skin like white paper with neutral gray shading only, no blush, no pink cheeks. Small simple navy dot eyes with a tiny highlight, simplified nose, small smile. Very short compact torso, VERY LONG thin stilt-like legs (more than half of the total height), unusually long gently curved arms whose hands reach the knees, large hands with five long elongated fingers, big rounded oversized navy shoes. Prioritize DUNNO species anatomy over realism.
```

3. **Poses que luzcan la silueta:** de pie, inclinado, estirando los brazos, abrazando con los brazos largos. Evita de rodillas o cortado a media pierna. Si se sienta, que sea con las piernas largas cruzadas y bien visibles.
4. **Cuerpo completo**, con zapatos en cuadro: "full body, shoes visible". Agrega "Full-frame 9:16, no black bars".
5. **Negativos** (`NEG` en `kids/canal/index.html`): anime eyes, blush, human skin tones, normal human limb ratios, long torso, short legs, short fingers, baby face.

## 0. Arranque

1. Lee la idea. Si hay videos de referencia, sácales frames (ffmpeg `fps=4,tile=8x8`) y analízalos plano por plano con tiempos. Toma solo el concepto y la estructura, nunca copies a los personajes de la referencia.
2. Pregunta solo lo que falte y cambie el resultado, en una sola pregunta: formato y duración (5–15 s). Si no hay respuesta: **9:16 y 12 s**.
3. Llama `get_memory` y `get_preferences` de Higgsfield una vez.

## 1. Frame clave de personajes (interno, no se presenta solo)

- **Los personajes de Dunnos Kids ya existen**: usa sus imágenes maestras como referencia, no los inventes desde texto. Están en `kids/canal/img/gen/` y en `kids/canal/short0*/` (Maddy: `short01/escena_inicial_maddy_1080x1920.png`; Camilo: `short02/camilo_maestro.png`; Dunni: `short01/dunni_recorte.png`). Fondos aprobados: `short01/fondo_*.jpg`.
- Subir archivos desde el sandbox a Higgsfield suele estar bloqueado. Si hace falta, usa la URL pública `https://raw.githubusercontent.com/dunnos-ai/dunnos-app/<rama>/<ruta>`, o pide al usuario que suba la imagen a Higgsfield, y desde ahí trabaja con job_ids.
- Modelo: `nano_banana`. Genera 2–3 versiones del primer plano con `generate_image_batch` y elige tú la mejor. Ese frame clave fija el look de los personajes y de la locación, y es la referencia de todos los paneles.
- Plantilla de prompt:
  `[Encuadre y POV]. [Personaje con su ficha DUNNO: pelo, ojos, outfit, proporciones]. [Acción y expresión]. [Mascota o segundo personaje al lado y su reacción]. [Locación, color, luz]. 3D animated feature film still, Pixar-style animation render, [formato] cinematic frame, soft global illumination, pure white matte DUNNO skin, detailed hair and fur, shallow depth of field, warm cinematic color grading. No text, no logos.`
- Descarga y revisa las versiones tú mismo (grilla con PIL). Descarta las que tengan bordes negros, marcos raros, cambios de outfit o **piel que no sea blanca**, o proporciones humanas normales.
- Guarda el **job_id** del frame clave elegido y una ficha de texto de cada personaje. No lo muestres como paso aparte: pasa directo al storyboard.

## 2. Guion y storyboard

### Construir la historia
Divide la idea en **4–6 planos** que sumen la duración. Por cada plano define:
- **Tiempo** (por ejemplo, 0–2 s)
- **Encuadre** y POV
- **Acción** de cada personaje
- **Diálogo** entre comillas, en inglés sencillo para peques: unas 2.5 palabras por segundo, nunca más de una línea por plano. Que se repita la palabra que se enseña.
- **SFX**

### Reglas de coherencia (obligatorias)
- **Nadie aparece ni desaparece de la nada.** Si varios personajes comparten el espacio, todos están en cuadro en todos los planos.
- **Los cambios de estado persisten** en los planos siguientes; escríbelos en cada prompt posterior.
- **Las transformaciones son progresivas**, nunca de golpe.
- **Corte en acción**: cada corte continúa el movimiento anterior. Respeta la regla de 180° y la posición relativa de los personajes.
- Nada de planos de espaldas o sobre el hombro si sacan a alguien de cuadro.
- Ritmo: setup, escalada, clímax y remate (la reacción final del personaje secundario es el gag).

### Generar los paneles
- `nano_banana`, `image_references` = job_id del frame clave, mismo formato. Prompt: `Same characters, same [locación], same camera position, lighting and Pixar-style 3D render as the reference image: [fichas]. Everyone stays in frame. [acción del plano]...`
- Encadena estados: genera primero el panel donde ocurre el cambio y úsalo como referencia para los siguientes.
- Máximo 8 jobs simultáneos. Lanza por lotes y espera con `jobs_wait`.
- Revisa cada panel antes de entregarlo (cara y piel DUNNO consistentes, estado correcto, todos en cuadro) y rehaz los que fallen.

### Hoja de storyboard
- Ármala tú con PIL a partir de los paneles (no le pidas la hoja a Nano Banana): fondo `#f4f1ec`, 3 columnas, paneles de 640 px con borde fino, título "Storyboard · [nombre]" y, bajo cada panel, "N · Nombre del plano" y una línea con tiempo, encuadre, acción, diálogo y SFX.
- Guárdala en `kids/canal/cartoonNN/Storyboard_[nombre].png` y envíala con `SendUserFile` (display render). Resume en 2–3 líneas personajes y locación y pide aprobación. **No animes nada sin el visto bueno del storyboard.**

### Cambios
- Cambio de personaje, outfit, mascota o locación: nuevo frame clave y se regeneran todos los paneles.
- Cambio de un solo plano: regenera solo ese panel y rearma la hoja.

## 3. Animación

Pregunta siempre antes de lanzar video, con el costo en créditos, salvo que el usuario ya haya dicho "lánzalo". Opciones:
- **Seedance 2.5** (`seedance_2_5`) por defecto. Nunca Seedance 2.0.
- **Kling 4.5**: busca el id exacto con `models_explore` (search "kling 4.5"). Nunca Kling `motion_control`.

### Parámetros de Seedance 2.5
`mode: omni_reference`, `resolution: 1080p`, `aspect_ratio` del proyecto, `duration` pedida, `generate_audio: true`, `medias: [{role: image_references, value: <job_id del frame clave aprobado>}]`.

### Prompt de video (un solo prompt multi-shot con timestamps)
```
Pixar-style 3D animated comedy short for preschool kids, same [fichas DUNNO], same [mascota], same [locación] as the reference image. DUNNO characters keep pure white matte skin and their long-limbed proportions in every shot. [Secundario] stays right beside her the whole time.
Shot 1 (0-2s): [encuadre], [acción], [reacción]. She says: "[línea en inglés]".
Shot N (...): [remate].
Once [cambio de estado], it stays that way until the end.
Sound: [SFX], clear friendly kid-directed English voices. No music, no text, no logos.
```
### Movimiento ágil tipo Pixar (pedido del usuario, 21 dic 2026)

El usuario quiere personajes **más ágiles y con más movimiento**. Las tomas lentas, con acciones suaves y una sola acción por clip, se ven "tiesas". Por eso:
- **Un solo multi-shot de 12 s con cortes rápidos.** Evita varios clips de 8 s con una sola acción cada uno.
- **Abre el prompt con esto:** `Pixar-style 3D animated slapstick comedy short with fast cuts and very lively, agile, exaggerated cartoon acting: strong anticipation, squash and stretch, overshoot, bouncy follow-through, snappy timing, expressive faces.`
- **Verbos de acción concretos** en cada plano: bounces, snaps, flops, springs up, spins, plops down, bursts out laughing. Evita verbos neutros como "stands" o "looks".
- **Que los DUNNO usen sus extremidades largas:** "uses her long limbs for big, bendy, energetic poses". Por ejemplo, brazos que se estiran, giran y abrazan a todos, y saltos con piernas de zancos.
- **El secundario siempre reacciona:** Camilo, Dunni o quien esté en cuadro.
- **SFX de cartoon:** boing, swoosh, squeak.
- **Clips que acompañan una canción** (Shorts musicales): pide coreografía al ritmo ("on the beat") y cámara en movimiento (orbit, push-in).

- Lanza 2–4 tomas del mismo prompt con `generate_video_batch`.
- Si un job sale `ip_detected`, es un falso positivo: relánzalo una vez.
- Si no hay créditos, llama `show_plans_and_credits` (intent `auto_refill`) y transmite su respuesta tal cual.

## 4. Entrega

- Muestra los resultados con `show_generation_by_ids`. Cuando elijan uno, descarga el original.
- Pégale la tarjeta final de marca con `kids/canal/endcard.py` (3 s, logos dunnos KIDS + Inglés Individual) sin recomprimir más de una vez: H.264 CRF ≤19, AAC 192k, 30 fps.
- Guarda el video en `kids/canal/cartoonNN/` y ofrece iterar: otro formato, otra duración u otra toma.
