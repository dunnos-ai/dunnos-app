# Cartoon 04 · "Abracadabra, Mago!"

Se hace con el skill `.claude/skills/cartoon-animation`, con el prompt DUNNO y el movimiento ágil tipo Pixar. Formato 9:16 (1080×1920), 12 s, 30 fps. Al final va la tarjeta de marca con `../cartoon01/render_final.py`.

- **Personajes:**
  - **Lorry:** teacher fundador, DUNNO. Lleva bigote y piocha navy, camisa amarilla abierta sobre playera roja, pantalón lima y un sombrero de copa de mago. Referencias: `../img/lorry.jpg` y `../img/kids6.jpg`.
  - **Mago:** su poodle negro rescatado, con paliacate amarillo de estrellas. Referencia: `../img/gen/mago.jpg`.
- **Locación:** la juguetería (`fondo_jugueteria`), con una mesita de show de magia.
- **Palabras en inglés:** *Abracadabra! Where's Mago? I choose you!*
- **Gag:** cada truco de Lorry sale mal porque en lugar del conejo o del pañuelo siempre aparece Mago. Cuando por fin lo "desaparece", Mago está arriba de su cabeza con el sombrero puesto.
- **Mensaje de rescate:** nadie adoptaba a Mago porque era negro y tímido; Lorry lo eligió. Se planta con la frase final "I choose you, Mago!".
- **Higgsfield:**

  | Asset | ID |
  |---|---|
  | Frame clave | job `1c267765-18e3-4f14-9126-53f600a60442` |
  | Mago | media `0a3582ba-9910-4157-8b1d-c739a52bd91f` |
  | Lorry | media `9c915383-ca8f-403c-91f4-c45f1bc9089e` |
  | Especie DUNNO | media `3b6a6015-e4b2-41dc-adcd-f63d38195d5e` |

- **Storyboard:** hoja `Storyboard_Abracadabra_Mago.jpg` y paneles en `paneles/plano1-6.jpg`.

## Planos (12 s)

| # | Tiempo | Acción | Diálogo / SFX |
|---|---|---|---|
| 1 · El show | 0–2 s | Lorry levanta la varita con su brazo larguísimo sobre el sombrero de copa; Mago lo espía junto a la mesa | Lorry: **"Abracadabra!"** |
| 2 · ¿Conejo? | 2–4 s | Del sombrero no sale un conejo sino Mago; Lorry se echa para atrás, sorprendido | Boing + Lorry: **"Mago?!"** |
| 3 · El pañuelo | 4–6 s | Lorry jala un pañuelo rojo esperando palomas y debajo está Mago otra vez; Lorry se da una palmada en la frente | Whoosh, ladrido |
| 4 · ¡Desapareció! | 6–8 s | Lorry cubre a Mago con una tela, la jala y solo quedan brillitos; Lorry busca, doblando su cuerpo largo | Poof + Lorry: **"Where's Mago?"** |
| 5 · ¡Arriba! | 8–10 s | Mago está sentado en la cabeza de Lorry con el sombrero puesto, moviendo la cola; Lorry mira para arriba bizco | **"Woof!"**, ding |
| 6 · Te elijo | 10–12 s | Lorry se arrodilla y abraza a Mago con sus brazos larguísimos; Mago le lame la cara | Lorry: **"I choose you, Mago!"** |

## Prompt de video (Seedance 2.5, un solo multi-shot)

```
Pixar-style 3D animated slapstick comedy short for preschool kids with fast cuts and very lively, agile, exaggerated cartoon acting: strong anticipation, squash and stretch, overshoot, bouncy follow-through, snappy timing, expressive faces. Same Lorry, same Mago the fluffy curly black poodle with yellow star bandana, same colorful toy store with a little round magic table as the first reference image. Lorry is the DUNNO species in every shot, exactly like the references: toy-like stylized 3D adult figure, pure white paper-matte skin, no blush, small navy dot eyes, navy curly mustache and goatee, very short torso, very long stilt-like legs, very long arms reaching his knees, big five-fingered hands, big round navy shoes, open yellow shirt over red t-shirt, lime trousers, black magician top hat; he uses his long limbs for big, bendy, showman poses. Only one Mago.
Shot 1 (0-2s): full-body shot, Lorry raises his magic wand high over an upside-down top hat on the table; Mago peeks from beside the table. Lorry says: "Abracadabra!"
Shot 2 (2-4s): instead of a rabbit, Mago pops out of the top hat with a boing, tongue out; Lorry leans far back on his long legs, eyes wide. Lorry says: "Mago?!"
Shot 3 (4-6s): Lorry whips away a big red silk scarf expecting doves, and Mago is sitting underneath again, grinning; Lorry facepalms, laughing. Whoosh, bark.
Shot 4 (6-8s): Lorry covers Mago with a red cloth and whips it away with a flourish: only sparkles, Mago is gone, poof! Lorry bends his long body, searching, hand over his eyes. Lorry says: "Where's Mago?"
Shot 5 (8-10s): reveal: Mago is sitting on top of Lorry's head wearing his top hat, wagging his tail; Lorry looks up cross-eyed. "Woof!"
Shot 6 (10-12s): Lorry kneels and wraps his very long arms around Mago in a big hug; Mago licks his cheek, sparkles and hearts. Lorry says: "I choose you, Mago!"
Sound: magic sparkle, boing, whoosh, poof, happy barks, clear friendly kid-directed English voice. No music, no text, no logos.
```

## Resultado

Una sola toma de Seedance (job `415bca26-5b00-42c7-93bc-bb4ed87d67ef`, 192 créditos): `toma1.mp4`. Versión final con tarjeta de marca: `abracadabra_mago.mp4`.
