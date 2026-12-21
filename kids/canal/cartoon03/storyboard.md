# Cartoon 03 · "Spin, Lola!"

Se hace con el skill `.claude/skills/cartoon-animation`, con el prompt DUNNO y el movimiento ágil tipo Pixar. Formato 9:16 (1080×1920), 12 s, 30 fps. Al final va la tarjeta de marca con `../cartoon01/render_final.py`.

- **Personajes:**
  - **Lulú:** la bailarina, DUNNO. Lleva dos chonguitos navy, blusa roja de estrellas y falda navy. Referencias: `../img/kids6.jpg` y `../img/kid5.jpg`.
  - **Lola:** su poodle toy rescatada, color crema con orejas durazno y moño rosa. Es floja: casi siempre está echada. Referencia: `../img/gen/lola.jpg`.
  - **Dunni:** el peluche naranja de Lulú.
- **Locación:** el cuarto de juguetes (`fondo_cuarto`).
- **Palabras en inglés:** *Dance! Spin! Jump!*
- **Gag:** Lulú le enseña pasos de baile a Lola, que no le hace caso y sigue echada. Lulú intenta un giro gigante y se enreda como pretzel. Entonces Lola se levanta y hace una pirueta perfecta.
- **Mensaje de rescate:** Lola llegó al refugio junto con Camilo. Se cuenta con la frase final "Together is better!" y el baile juntas.
- **Higgsfield:**

  | Asset | ID |
  |---|---|
  | Frame clave | job `f7af28a5-909b-4002-ad43-b7113eaff563` |
  | Lola | media `1f112117-8112-4df8-a5de-89e10eb1d31e` |
  | Dunni | media `4ab11a2a-3324-4bda-82f7-8307b89ec144` |
  | Especie DUNNO | media `3b6a6015-e4b2-41dc-adcd-f63d38195d5e` |

- **Storyboard:** hoja `Storyboard_Spin_Lola.jpg` y paneles en `paneles/plano1-6.jpg`.

## Planos (12 s)

| # | Tiempo | Acción | Diálogo / SFX |
|---|---|---|---|
| 1 · ¿Bailamos? | 0–2 s | Lulú, de puntitas y con los brazos arriba; Lola echada en el tapete alza una ceja | Lulú: **"Lola, let's dance!"** |
| 2 · Spin | 2–4 s | Lulú gira rapidísimo sobre una pierna larguísima; Lola solo rueda de lado, aburrida | Lulú: **"Spin!"**, whoosh |
| 3 · Jump | 4–6 s | Lulú da un salto en split gigante; Lola da un saltito mínimo mientras bosteza | Lulú: **"Jump!"**, boing chiquito |
| 4 · ¡Pretzel! | 6–8 s | Lulú intenta un giro enorme, se enreda de piernas y brazos y cae en los cojines; Dunni sale volando | Bonk, estrellitas |
| 5 · ¡Wow! | 8–10 s | Lola se para en dos patas y hace una pirueta perfecta con brillitos; Lulú, boquiabierta | Lulú: **"Wow, Lola!"**, ding |
| 6 · Juntas | 10–12 s | Lulú toma las patitas de Lola y bailan juntas en círculo | Lulú: **"Together is better!"**, ladrido feliz |

## Prompt de video (Seedance 2.5, un solo multi-shot)

```
Pixar-style 3D animated slapstick comedy short for preschool kids with fast cuts and very lively, agile, exaggerated cartoon acting: strong anticipation, squash and stretch, overshoot, bouncy follow-through, snappy timing, expressive faces. Same Lulú, same Lola the fluffy cream toy poodle with peach curly ears and pink bow, same orange plush Dunni, same cozy kids bedroom as the first reference image. Lulú is the DUNNO species in every shot, exactly like the references: toy-like stylized 3D figure, pure white paper-matte skin, no blush, small navy dot eyes, very short torso, very long stilt-like legs, very long arms reaching her knees, big five-fingered hands, big round navy shoes, always TWO navy hair buns, red sleeveless top with white stars, navy skirt; she is a dancer and uses her long limbs for big, bendy, graceful poses. Only one Lola.
Shot 1 (0-2s): full-body shot, Lulú on tiptoe with long arms up; Lola lies lazily on the rug and raises one eyebrow. Lulú says: "Lola, let's dance!"
Shot 2 (2-4s): Lulú spins super fast on one long leg, skirt flaring, swirl lines; Lola just rolls lazily onto her side. Lulú says: "Spin!"
Shot 3 (4-6s): Lulú leaps into a giant split jump with her very long legs; Lola does a tiny lazy hop while yawning. Lulú says: "Jump!"
Shot 4 (6-8s): Lulú tries a huge spin, her long legs and arms tangle like a pretzel and she topples onto the window seat cushions, dizzy stars around her head; the plush Dunni bounces into the air. Bonk!
Shot 5 (8-10s): Lola stands up on her hind legs and does a perfect graceful pirouette with sparkles, ears flying; Lulú sits on the cushions, jaw dropped, hands on her cheeks. Lulú says: "Wow, Lola!"
Shot 6 (10-12s): Lulú bends down on her long legs and holds Lola's front paws; they dance together in a circle, laughing, little hearts. Lulú says: "Together is better!" Lola gives a happy bark.
Sound: whoosh, tiny boing, cartoon bonk, sparkle ding, happy bark, clear friendly kid-directed English voice. No music, no text, no logos.
```

## Resultado

Una sola toma de Seedance (job `c1c428c7-1315-428c-9533-cfc7608ad891`, 192 créditos): `toma1.mp4`. Versión final con tarjeta de marca: `spin_lola.mp4`.
