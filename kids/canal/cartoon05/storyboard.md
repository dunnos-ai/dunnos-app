# Cartoon 05 · "Brrr, Ramoncito!"

Se hace con el skill `.claude/skills/cartoon-animation`, con el prompt DUNNO y el movimiento ágil tipo Pixar. Formato 9:16 (1080×1920), 12 s, 30 fps. Al final va la tarjeta de marca con `../cartoon01/render_final.py`.

- **Personajes:**
  - **Abuelo Gus:** DUNNO, con barba y boina navy, polo roja, chaleco lima, pantalón navy ancho y bufanda navy. Referencias: `../img/gen/gus.jpg` y `../img/kids6.jpg`.
  - **Ramoncito:** su chihuahua peludo rescatado, color crema, con suéter rojo. Referencia: `../img/gen/ramoncito.jpg`.
- **Locación:** el jardín de la casa nevado, con banca y muñeco de nieve (nueva, generada en el frame clave).
- **Palabras en inglés:** *cold / warm* (opuestos), *Brrr! Oops!*
- **Gag:** el Abuelo Gus le pone el suéter rojo a Ramoncito, pero primero queda al revés (de gorro, tapándole los ojos) y luego Ramoncito se pierde adentro y el suéter camina solo. Cuando por fin queda bien, hacen ángeles de nieve: uno gigante con las extremidades largas de Gus y uno chiquito.
- **Mensaje de rescate:** Ramoncito vivía en la calle y tenía mucho frío. Se planta con el frío del inicio y la frase final "You're home, Ramoncito!".
- **Higgsfield:**

  | Asset | ID |
  |---|---|
  | Frame clave | job `56676d70-9dc8-41b6-8b5a-29cf454551b7` |
  | Abuelo Gus | media `0b7f40f2-1ee4-4eb9-998a-82914d3457c4` |
  | Ramoncito | media `2131a89e-eb9b-46b1-8e95-fb246ecc2d56` |
  | Especie DUNNO | media `3b6a6015-e4b2-41dc-adcd-f63d38195d5e` |

- **Storyboard:** hoja `Storyboard_Brrr_Ramoncito.jpg` y paneles en `paneles/plano1-6.jpg`.

## Planos (12 s)

| # | Tiempo | Acción | Diálogo / SFX |
|---|---|---|---|
| 1 · Frío | 0–2 s | Ramoncito tiembla en la nieve sin suéter; Gus se dobla hacia él con el suéter rojo en la mano | Gus: **"Are you cold?"** · Ramoncito: **"Brrr!"** (dientes castañeando) |
| 2 · Al revés | 2–4 s | El suéter queda de gorro, tapándole los ojos, con las orejas por las mangas; Ramoncito camina a ciegas | Gus, riéndose: **"Oops!"** |
| 3 · Suéter solo | 4–6 s | Ramoncito se pierde dentro del suéter y el bulto rojo camina solo por la nieve; Gus se rasca la barba | Pasitos, squeak |
| 4 · ¡Calientito! | 6–8 s | La cabeza de Ramoncito sale por el cuello, ya con el suéter bien puesto; Gus levanta el pulgar | Pop + Gus: **"Now you're warm!"** |
| 5 · Ángeles | 8–10 s | Los dos acostados hacen ángeles de nieve: uno gigante de Gus y uno chiquito de Ramoncito | Risas, ladrido feliz |
| 6 · En casa | 10–12 s | Gus en la banca con una cobija, abrazando a Ramoncito en su regazo | Gus: **"You're home, Ramoncito!"** |

## Prompt de video (Seedance 2.5, un solo multi-shot)

```
Pixar-style 3D animated slapstick comedy short for preschool kids with fast cuts and very lively, agile, exaggerated cartoon acting: strong anticipation, squash and stretch, overshoot, bouncy follow-through, snappy timing, expressive faces. Same Abuelo Gus, same Ramoncito the tiny fluffy cream long-haired chihuahua, same snowy backyard garden with bench and snowman as the first reference image, gentle falling snow. Abuelo Gus is the DUNNO species in every shot, exactly like the references: toy-like stylized 3D grandpa figure, pure white paper-matte skin, no blush, small navy dot eyes, full navy beard, navy beret, very short torso, very long stilt-like legs, very long arms reaching his knees, big five-fingered hands, big round navy shoes, red polo, lime knitted vest, wide navy trousers, navy scarf; he uses his long limbs for big, bendy, funny poses. Only one Ramoncito.
Shot 1 (0-2s): full-body shot, Ramoncito shivers in the snow without a sweater, teeth chattering; Gus bends his long body down holding a small red knitted sweater. Gus says: "Are you cold?" Ramoncito: "Brrr!"
Shot 2 (2-4s): Gus pulls the sweater on, but it ends up on Ramoncito's head like a floppy hat covering his eyes, ears poking out of the sleeves; Ramoncito stumbles blindly. Gus laughs: "Oops!"
Shot 3 (4-6s): Ramoncito disappears completely inside the sweater and the red sweater lump walks around by itself in the snow; Gus scratches his beard, puzzled.
Shot 4 (6-8s): pop! Ramoncito's head pops out of the neck, now wearing the red sweater perfectly, big happy smile; Gus gives a big thumbs up. Gus says: "Now you're warm!"
Shot 5 (8-10s): high angle from above: both lie on their backs and make snow angels; Gus's very long arms and legs sweep a giant snow angel, Ramoncito makes a tiny one next to him, both laughing.
Shot 6 (10-12s): Gus sits on the bench under a cozy blanket, Ramoncito curled up in his lap, Gus hugs him with his long arms, warm golden window light, little hearts. Gus says: "You're home, Ramoncito!"
Sound: teeth chattering, cartoon pop, tiny footsteps in snow, happy barks, soft giggles, clear warm grandpa English voice. No music, no text, no logos.
```

## Resultado

Una sola toma de Seedance (job `84ba2cc2-3d41-40a2-9eb4-2d04ef96bcea`, 192 créditos): `toma1.mp4`. Versión final con tarjeta de marca: `brrr_ramoncito.mp4`.
