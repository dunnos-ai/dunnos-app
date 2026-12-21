# Cartoon 06 · "Cookie, Rosendo!"

Se hace con el skill `.claude/skills/cartoon-animation`, con el prompt DUNNO y el movimiento ágil tipo Pixar. Formato 9:16 (1080×1920), 12 s, 30 fps. Al final va la tarjeta de marca con `../cartoon01/render_final.py`.

- **Personajes:**
  - **Abuela Bea:** DUNNO, con chongo navy con mechón blanco, lentes redondos navy, cárdigan amarillo, blusa rosa y falda navy. Referencias: `../img/gen/bea.jpg` y `../img/kids6.jpg`.
  - **Rosendo:** su poodle blanco gordito rescatado, con paliacate amarillo. Es dormilón. Referencia: `../img/gen/rosendo.jpg`.
- **Locación:** la cocina de la abuela, con frasco de galletas de hueso, mecedora y cojín (nueva, generada en el frame clave).
- **Palabras en inglés:** *Cookie time! One, two, three!*
- **Gag:** Rosendo siempre está dormido, pero el "pop" del frasco lo despierta de golpe. Corre rapidísimo para ser tan gordito, derrapa hasta los zapatos de Bea y rebota como pelota mientras ella cuenta con el brazo larguísimo estirado hasta el techo.
- **Mensaje de rescate:** a Rosendo lo adoptaron ya grandecito: los perros grandes también merecen una casa. Se planta con el final tierno en la mecedora y "I love you, Rosendo!".
- **Higgsfield:**

  | Asset | ID |
  |---|---|
  | Frame clave | job `cd2ec681-ca2b-4b70-a206-c4bb8c9f4fc2` |
  | Abuela Bea | media `dbe4a4b0-5f7c-4841-ae6d-27661c07219e` |
  | Rosendo | media `2e63a90b-edd8-49e5-b1c3-872c362e2bdb` |
  | Especie DUNNO | media `3b6a6015-e4b2-41dc-adcd-f63d38195d5e` |

- **Storyboard:** hoja `Storyboard_Cookie_Rosendo.jpg` y paneles en `paneles/plano1-6.jpg`.

## Planos (12 s)

| # | Tiempo | Acción | Diálogo / SFX |
|---|---|---|---|
| 1 · Siesta | 0–2 s | Rosendo ronca panza arriba en su cojín; Bea toma el frasco con un dedo en los labios | Ronquidos + Bea (susurro): **"Cookie time!"** |
| 2 · ¡Pop! | 2–3.5 s | Bea destapa el frasco; Rosendo brinca del cojín con los ojos abiertos y las orejas volando | Pop! |
| 3 · Derrape | 3.5–5.5 s | Rosendo corre rapidísimo, rebotando gordito, y derrapa hasta los zapatos de Bea, con ojitos de súplica | Zoom, derrape |
| 4 · Contar | 5.5–8 s | Bea sube la galleta hasta el techo con su brazo larguísimo y cuenta con los dedos; Rosendo rebota como pelota | Bea: **"One… two…"**, boing boing |
| 5 · ¡Ñam! | 8–10 s | Bea suelta la galleta, Rosendo la atrapa en el aire y vuelan migajas; Bea aplaude | Bea: **"Three!"**, chomp |
| 6 · Mecedora | 10–12 s | Bea en la mecedora con Rosendo dormido en su regazo, los dos sonriendo | Bea: **"I love you, Rosendo!"**, ronquidito |

## Prompt de video (Seedance 2.5, un solo multi-shot)

```
Pixar-style 3D animated slapstick comedy short for preschool kids with fast cuts and very lively, agile, exaggerated cartoon acting: strong anticipation, squash and stretch, overshoot, bouncy follow-through, snappy timing, expressive faces. Same Abuela Bea, same Rosendo the extra chubby round fluffy white curly poodle with yellow bandana, same cozy grandma kitchen with a glass jar of bone-shaped dog cookies and a rocking chair as the first reference image. Abuela Bea is the DUNNO species in every shot, exactly like the references: toy-like stylized 3D grandma figure, pure white paper-matte skin, no blush, small navy dot eyes behind round navy glasses, navy bun with a white streak, very short torso, very long stilt-like legs, very long arms reaching her knees, big five-fingered hands, big round navy shoes, yellow cardigan, pink top, navy skirt; she uses her long limbs for big, bendy, playful poses. Only one Rosendo.
Shot 1 (0-2s): full-body shot, Rosendo snores belly-up on his cushion; Bea picks up the cookie jar with a finger on her lips. Bea whispers: "Cookie time!"
Shot 2 (2-3.5s): pop! Bea opens the jar lid; Rosendo springs straight up into the air from his cushion, eyes wide open, ears flying.
Shot 3 (3.5-5.5s): chubby Rosendo zooms across the floor surprisingly fast, his round body bouncing, and skids to a stop at Bea's navy shoes, looking up with huge pleading eyes.
Shot 4 (5.5-8s): Bea stretches her very long arm up to the ceiling holding one bone cookie and counts on her fingers; Rosendo bounces up and down like a bouncy ball. Bea says: "One... two..."
Shot 5 (8-10s): Bea drops the cookie and Rosendo catches it mid-air with a big happy chomp, crumbs flying; Bea claps. Bea says: "Three!"
Shot 6 (10-12s): Bea sits in the rocking chair with a blanket, chubby Rosendo asleep in her lap with a crumb on his nose; she hugs him with her long arms, golden light, little hearts. Bea says softly: "I love you, Rosendo!"
Sound: soft snoring, jar pop, zoom and skid, boing boing, crunchy chomp, happy bark, clear warm grandma English voice. No music, no text, no logos.
```

## Resultado

Una sola toma de Seedance (job `b7f1e5c6-12c4-4fba-a363-4c97dab6e5be`, 192 créditos): `toma1.mp4`. Versión final con tarjeta de marca: `cookie_rosendo.mp4`.
