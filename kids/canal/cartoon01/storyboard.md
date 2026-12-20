# Cartoon 01 · "Sit, Camilo!"

Se hace con el skill `.claude/skills/cartoon-animation`: storyboard con Nano Banana y animación con Seedance 2.5 o Kling 4.5 en Higgsfield. Se respeta el ADN DUNNO: piel blanca pura y mate, tronco corto, extremidades largas, pelo y ojos azul marino. Los logos se agregan en edición con la tarjeta final (`../endcard.py`).

- **Formato:** 9:16 (1080×1920), 12 s, 30 fps
- **Personajes (imágenes maestras como referencia):**
  - Maddy: `../short01/escena_inicial_maddy_1080x1920.png`
  - Camilo, su poodle rescatado: `../short02/camilo_maestro.png`
  - Dunni: `../short01/dunni_recorte.png`
- **Entorno:** el cuarto de juguetes de la casa Dunno, de mañana (`../short01/fondo_cuarto.jpg`). Tapete redondo al centro; Dunni descansa en el tapete desde el primer plano.
- **Palabra en inglés:** *Sit!*
- **Gag:** Camilo hace de todo menos sentarse; al final se sienta… encima de Dunni.
- **Cámara:** siempre del mismo lado (regla de 180°). Maddy a la izquierda, Camilo a la derecha y Dunni entre los dos en el tapete. Los tres en cuadro en todos los planos.

## Historia

Maddy quiere enseñarle a Camilo a sentarse. Dice "Sit!" y Camilo, feliz, se tira panza arriba. Ella lo repite despacito y Camilo da una vuelta persiguiéndose la cola. Maddy se sienta en el tapete para enseñarle; Camilo la imita y se sienta orgulloso… encima de Dunni, que hace "Dunno?". Maddy se ríe: "Good boy!".

## Planos (12 s)

| # | Tiempo | Encuadre | Acción | Diálogo / SFX |
|---|---|---|---|---|
| 1 · La maestra | 0–2 s | Plano medio, los tres en cuadro | Maddy, de rodillas, levanta el dedo índice como maestra; Camilo ladea la cabeza; Dunni quieto en el tapete | Maddy: **"Camilo, sit!"** |
| 2 · Panza arriba | 2–4 s | Mismo plano, cámara un poco más baja | Camilo menea la cola y se tira panza arriba junto a Dunni, patas al aire | Ladrido feliz |
| 3 · Otra vez | 4–6.5 s | Plano medio cerrado sobre Maddy, con Camilo y Dunni en cuadro | Maddy se ríe tapándose la cara y lo repite despacito | Maddy: **"Sit… sit!"** |
| 4 · La vuelta | 6.5–8.5 s | Plano medio | Camilo se levanta y da una vuelta completa persiguiéndose la cola, con las orejas volando | **"Woof!"**, swoosh |
| 5 · El remate | 8.5–10.5 s | Plano medio, los tres | Maddy se sienta en el tapete para enseñarle; Camilo la imita y se sienta muy orgulloso… encima de Dunni | Dunni, voz aplastada: **"Dunno?"** |
| 6 · Good boy | 10.5–12 s | Primer plano de los tres | Maddy se ríe y abraza a Camilo; Dunni asoma la cabeza por debajo | Maddy: **"Good boy!"** |

Después de los 12 s va la tarjeta final de 3 s (dunnos KIDS + Inglés Individual + ¡Suscríbete!).

**Estados que persisten:** desde el plano 5, Camilo está sentado encima de Dunni hasta el final.

## Fichas para los prompts

- **Maddy:** DUNNO character, pure white matte skin like paper, neutral gray shading, navy sculpted bob with bangs, navy expressive eyes, pink tee with red hearts, lime cuffed shorts, big rounded navy shoes, very short torso, long legs, long gently curved arms, large hands with five long fingers.
- **Camilo:** fluffy white poodle with a teddy cotton-like curly coat (no pom-poms), long floppy curly ears, happy expression, lime collar with a small navy heart tag.
- **Dunni:** round orange felt plush with a cream belly showing a navy "?", a small yellow star on top, tiny round arms and feet.
- **Locación:** cozy kids' playroom in the morning, big window with soft sunrise light, pastel shelves with toys, round soft rug on a light wooden floor, accents in navy, lime, pink, yellow and green.

## Prompt de video (Seedance 2.5 o Kling 4.5, un solo multi-shot)

```
Pixar-style 3D animated comedy short for preschool kids, same Maddy, same Camilo the white poodle and same Dunni the orange plush, same playroom as the reference image. Maddy keeps pure white matte DUNNO skin and her long-limbed proportions in every shot. Maddy is on the left, Camilo on the right, Dunni on the rug between them; all three stay in frame the whole time.
Shot 1 (0-2s): medium shot, Maddy kneels and raises her index finger like a teacher, Camilo tilts his head. She says: "Camilo, sit!"
Shot 2 (2-4s): slightly lower angle, Camilo wags his tail and flops onto his back, paws in the air, next to Dunni. Happy bark.
Shot 3 (4-6.5s): closer on Maddy, Camilo and Dunni still in frame, she giggles behind her hand. She says slowly: "Sit... sit!"
Shot 4 (6.5-8.5s): Camilo jumps up and spins in a full circle chasing his tail, ears flying. "Woof!"
Shot 5 (8.5-10.5s): Maddy sits cross-legged on the rug to show him; Camilo copies her and sits proudly right on top of Dunni, who squeaks: "Dunno?"
Shot 6 (10.5-12s): close-up of all three, Maddy laughs and hugs Camilo, Dunni peeks out from under him. She says: "Good boy!"
Once Camilo sits on Dunni, he stays there until the end.
Sound: happy bark, swoosh, plush squeak, clear friendly kid-directed English voices. No music, no text, no logos.
```
