# Cartoon 02 · "Fetch, Clementina!"

Se hace con el skill `.claude/skills/cartoon-animation`, que incluye el prompt DUNNO perfeccionado y la guía de movimiento ágil. Formato 9:16 (1080×1920), 12 s, 30 fps. Al final va la tarjeta de marca con `../cartoon01/render_final.py`.

- **Personajes:**
  - **Pia:** DUNNO; dos trenzas navy y vestido rosa de lunares rojos. Referencia: `../img/kids6.jpg`.
  - **Clementina:** su chihuahua rescatada con cara de galgo. Referencia: `../img/gen/clementina.jpg`.
  - **Nani:** el peluche lima de Pia. Referencia: `../img/gen/nani.jpg`.
- **Locación:** el parque soleado (`../short01/fondo_parque.jpg`).
- **Palabra en inglés:** *Fetch!*
- **Gag:** Clementina es rapidísima, pero trae todo menos la pelota: primero el zapato de Pia, luego a Nani.
- **Mensaje de rescate:** Clementina llegó flaquita y asustada; ahora corre feliz con su familia. Se cuenta con el final feliz, sin texto.
- **Estado que persiste:** desde el plano 3, Pia tiene un solo zapato navy (pie izquierdo). El otro queda en el pasto.
- **Higgsfield:**
  - Frame clave: job `445e7c54-1887-43fe-b641-6ac611052f62`.
  - Clementina: media `cd1f9739-9b16-42df-b879-43226200de68`.
  - Nani: media `5e0d5d91-d09d-4fdb-88a4-e2254fa91820`.
  - Especie DUNNO: media `3b6a6015-e4b2-41dc-adcd-f63d38195d5e`.
- **Storyboard:** hoja `Storyboard_Fetch_Clementina.jpg` y paneles en `paneles/plano1-6.jpg`.

## Planos (12 s)

| # | Tiempo | Acción | Diálogo / SFX |
|---|---|---|---|
| 1 · ¿Lista? | 0–2 s | Pia echa hacia atrás su brazo larguísimo con la pelota roja; Clementina tiembla agachada de emoción; Nani en el pasto | Pia: **"Clementina, fetch!"** |
| 2 · ¡Cohete! | 2–4 s | Pia lanza con un giro de molino; Clementina sale disparada dejando una nube de polvo | Swoosh + ladrido |
| 3 · ¿Mi zapato? | 4–6.5 s | Clementina regresa con el zapato navy de Pia en el hocico; Pia brinca en un pie | Pia: **"No! The ball!"** |
| 4 · ¿Nani? | 6.5–8.5 s | Clementina sale otra vez y vuelve con Nani agarrado del chonguito; Pia se agarra la cabeza riéndose | Pia: **"The BALL!"**, squeak |
| 5 · ¡La pelota! | 8.5–10.5 s | Clementina se sienta orgullosa con la pelota en el hocico; Pia se dobla con sus brazos abiertos | **"Woof!"**, boing |
| 6 · Good girl | 10.5–12 s | Pia se sienta en el pasto y la abraza con sus brazos larguísimos; Clementina le lame la cara | Pia: **"Good girl!"** |

## Prompt de video (Seedance 2.5, un solo multi-shot)

```
Pixar-style 3D animated slapstick comedy short for preschool kids with fast cuts and very lively, agile, exaggerated cartoon acting: strong anticipation, squash and stretch, overshoot, bouncy follow-through, snappy timing, expressive faces. Same Pia, same Clementina the slim black greyhound-faced chihuahua with green harness, same Nani the round lime plush, same sunny park as the first reference image. Pia is the DUNNO species in every shot, exactly like the references: toy-like stylized 3D figure, pure white paper-matte skin, no blush, small navy dot eyes, very short torso, very long stilt-like legs, very long arms reaching her knees, big five-fingered hands, big round navy shoes, two navy braids, pink polka-dot dress; she uses her long limbs for big, bendy, energetic poses. Clementina is super fast: she zooms like a rocket with motion blur and dust puffs.
Shot 1 (0-2s): medium full-body shot, Pia winds her very long arm far back with a red ball; Clementina crouches, trembling with excitement. Pia says: "Clementina, fetch!"
Shot 2 (2-4s): Pia throws with a giant windmill spin of her long arm; Clementina launches off like a rocket, leaving a dust cloud. Swoosh, happy bark.
Shot 3 (4-6.5s): Clementina zooms back with one of Pia's big navy shoes in her mouth; Pia hops on one long leg with one bare white foot. Pia says: "No! The ball!"
Shot 4 (6.5-8.5s): Clementina zooms off and back again carrying Nani the lime plush by its white bun; Pia grabs her head with both long hands, laughing. Pia says: "The BALL!"
Shot 5 (8.5-10.5s): Clementina skids to a stop and sits proudly with the red ball in her mouth, tail wagging; Pia bends her long body down with arms wide open. "Woof!"
Shot 6 (10.5-12s): closer, Pia sits on the grass and wraps her very long arms around Clementina in a big hug; Clementina licks her cheek. Pia says: "Good girl!"
Once Clementina takes Pia's shoe, Pia stays with one shoe until the end.
Sound: rocket swoosh, happy barks, skid, plush squeak, cartoon boing, clear friendly kid-directed English voice. No music, no text, no logos.
```

## Resultado

Se hicieron 2 tomas de Seedance. **El usuario eligió la toma 1** (`fetch_clementina_toma1.mp4`).
