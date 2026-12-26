# EP03 · Plan de tomas: presupuesto completo (aprobado, 3,616 créditos)

**Parámetros de todas las tomas**
- Modelo: Seedance 2.5, modo `omni_reference`.
- Formato: 1080p, 16:9, `generate_audio` apagado (el audio se pone en edición).
- Costo: 16 créditos por segundo.

**Referencias de cada toma**
- `start_image`: panel v3 del plano. `end_image`: panel siguiente, solo cuando el plano continúa en él.
- `image_references` de personajes: Lorry, Tomi, Ritter, Bobi, Dunni y Mago.
- Además, el bloque ADN DUNNO: brazos y piernas largos.

**Reglas fijas en cada prompt**
- Una sola locomotora azul marino, SIN cara, con techo y chimenea amarillos.
- Detrás va el vagón de madera con el tablero (Dunni en el borde). Vagón 2: Ritter y Bobi. Vagón 3: Tomi y Mago. Vagón 4: vacío.
- Lorry es el único conductor y siempre lleva la gorra azul marino.
- Ritter: pelo negro liso y rayas verticales. Tomi: pelo en picos y rayas horizontales.
- Bobi azul rey con lentes; Dunni naranja con estrella.
- Nadie sube, baja ni salta con el tren en marcha. El tren siempre avanza de izquierda a derecha.
- Sin utilería extra (pizarrones ni bancas con personajes). Sin barras negras.

| # | Plano(s) | Duración | Inicio → fin | Acción clave | Créditos |
|---|---|---|---|---|---|
| 1 | A1–A2 | 12 s | A1 → A2 | Lorry revisa la rueda y Tomi espera impaciente. Ritter descubre el tablero vacío. Faro APAGADO | 192 |
| 2 | A3 | 8 s | A2 → A3 | Ritter coloca la A: el tablero y el faro se encienden. Tomi brinca | 128 |
| 3 | B1–B2 | 12 s | B1 → B2 | "All aboard!": abordaje con el tren detenido, todos a su vagón | 192 |
| 4 | B3 | 16 s | B3 | El tren arranca con vapor, todos saludan sentados y Pío vuela libre | 256 |
| 5 | C1 | 12 s | C1 | Pasan junto al manzano. Tomi señala la manzana SENTADO | 192 |
| 6 | C1b | 8 s | C1b | Parada en el estanque: Ritter baja con el tren detenido y muestra las tarjetas | 128 |
| 7 | C2 | 20 s | C2 | Primer plano de Lorry, con gorra, cantando y preguntando a cámara | 320 |
| 8 | C3 | 28 s | C3 | Grúa sobre la pradera con el papalote; coro con todos sentados | 448 |
| 9 | C4 | 14 s | C4 | Lateral con luz de tarde y el nido en la rama, ritmo tranquilo | 224 |
| 10 | C5 | 12 s | C5 | Cruzan el puente con un solo conductor. Tomi señala la locomotora | 192 |
| 11 | C6 | 9 s | C6 | Regreso a la estación: frenan y el tren queda detenido | 144 |
| 12 | D1 | 6 s | D1 | Ritter se rasca la cabeza frente a la casilla de la X | 96 |
| 13 | D2 | 5 s | D1 → D2 | Dunni brinca DESDE el borde del vagón y levanta la manita | 80 |
| 14 | D3 | 8 s | D3 | Lorry muestra la tarjeta del zorro; los niños reaccionan | 128 |
| 15 | D4–D5 | 10 s | D4 → D5 | Tomi juega con el yo-yo; Lorry levanta la cebra | 160 |
| 16 | D6 | 5 s | D6 | Ritter toca la última casilla y el tablero brilla completo | 80 |
| 17 | E1b | 14 s | E1 | Baile bajo el arco con Ritter y Bobi (completa el recorte de E1) | 224 |
| 18 | E2 | 6 s | E2 | Mago, con el tren detenido, gira persiguiendo el confeti | 96 |
| 19 | F1–F2 | 13 s | F1 → F2 | "Great job!"; Ritter abraza a Bobi. Despedida al atardecer y Pío sale volando | 208 |
| 20 | F3 | 8 s | F3 | Diez globos suben al cielo | 128 |
| | **Total** | **226 s** | | | **3,616** |

**Se reutiliza con edición:** el recorte de E1 (0–12 s, Lorry y Tomi) y, de reserva, los fragmentos de A3, B3 y C1 que marca `revision_tomas/README.md`.

**ElevenLabs (aparte):**
- 21 diálogos y la línea "Z is for zebra" con voz de personaje: unos 400–800 créditos.
- Volver a generar el repaso lento A–Z: unos 200 créditos.

**Orden de lanzamiento:** en lotes de 4 a 5 tomas, con revisión entre lotes. Si un lote sale con defectos, se corrige el prompt antes del siguiente.
