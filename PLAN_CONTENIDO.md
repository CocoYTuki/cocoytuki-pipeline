# Plan de contenido de Coco y Tuki

Las tareas programadas leen este archivo en cada ejecución. Para saber qué canciones ya existen,
revisan la lista de videos del canal en YouTube Studio; no anotan nada aquí.

## Calendario semanal (hora de Costa Rica)
- **Lunes:** canción nueva (la siguiente de la lista que todavía no esté en el canal).
- **Miércoles:** Short vertical del coro de la canción más nueva que todavía no tenga Short.
- **Viernes:** recopilación de 12 minutos o más con las canciones del canal. Si todavía no hay suficientes
  canciones para llegar a 12 minutos, se hace otra canción nueva en su lugar.

## Reglas fijas
- Personajes: solo los de `assets/personajes` (Coco = monito café, Tuki = tucán negro con pico naranja).
- Imágenes y video: solo Google Flow (Nano Banana / Omni / Veo). Nunca Pollinations ni otros generadores.
- Música: Google Flow Music. Letra original escrita para cada canción.
- Revisar cada clip con `tools/revisar_clip.py` (cuadros + audio) antes de usarlo. Cualquier imagen dudosa
  para niños se descarta y se regenera.
- El audio propio de los clips se quita; suena solo la canción.
- Todo se sube como PRIVADO y marcado como contenido creado para niños. Jefferson aprueba antes de publicar.
- Créditos: ver la sección "Presupuesto de créditos" (manda sobre cualquier otra instrucción).
- Nada que cobre dinero. Nunca activar facturación ni prepago.
- Cada canción en un tema distinto (para cumplir la política de contenido auténtico de YouTube).
- Recopilaciones: orden distinto cada semana, empezando por la canción más nueva.
- Una recopilación de 12+ min pesa más de 100 MB: NO se guarda en la PC (el límite de copia es 25 MB, y esto reemplaza la instrucción de guardarla).
  Se sube directo desde el contenedor a YouTube en partes de 3.6 MB (unas 30-45 partes). Anota en la notificación el orden de canciones usado.
- Jefferson publica él mismo desde Studio. Si un video ya está Público, no lo toques.

## Presupuesto de créditos (cuenta estudiantil AI Pro, la única que se usa)
ESTAS REGLAS MANDAN sobre las instrucciones de la tarea programada si dicen otra cosa.
- 1.000 créditos por ciclo. El ciclo se renueva el día 17 de cada mes (08:17 UTC). Pregúntale al agente de Flow
  "¿cuántos créditos me quedan y cuándo se renuevan?" al empezar cada tarea.
- Cada canción usa 8 clips mezclando modelos (unos 122 créditos):
  * 3 clips con Coco Y Tuki juntos (gancho, baile de coro, despedida) -> Omni 1.2 Flash 720p (24 c/u = 72).
  * 5 clips de conceptos con UN solo personaje (Coco o Tuki, alternando) -> Veo 3.1 Lite 720p (10 c/u = 50).
    Veo Lite solo acepta un personaje de referencia; si una escena necesita a los dos, usa Omni.
  * Reserva unos 40 créditos por canción para regenerar clips malos. Cuenta ~160 por canción.
- Nunca empieces una canción con menos de 160 créditos. Avisa y espera la renovación.
- Créditos que sobran al final del ciclo se pierden: si la renovación es en 3 días o menos y quedan 160 o más,
  la tarea de ese día hace además una canción extra (después de su tarea normal).
- Shorts y recopilaciones no gastan créditos.

## Reparto esperado
- Hasta tener 7 canciones (lo que hace falta para 12 min): canción los lunes Y los viernes.
  * 11-dic (vie) y 14-dic (lun): canciones 2 y 3. 16-dic (mié): Short + canción extra (créditos por vencer).
  * Ciclo 17-dic a 16-ene: 18-dic, 21-dic, 25-dic y 28-dic -> se llega a 7-8 canciones.
  * Primera recopilación: viernes 1-ene-2027.
- Desde ahí, cada ciclo: ~4-5 canciones de lunes (~700 créditos) + 1-2 extra con el sobrante al final del ciclo,
  4 Shorts (miércoles) y 4 recopilaciones (viernes), cada una con orden y selección distinta.

## Optimización de cada video (para que gane vistas) — hacer SIEMPRE al subir
- Título: empieza con lo que buscan los papás: "Canción de <tema> para Niños 🐒🦜 <conceptos> | Coco y Tuki".
- Descripción: 1ª línea con palabras clave, para quién es (2-6 años, preescolar, kinder), capítulos 0:00..., coro de la letra, invitación a suscribirse, 4-5 hashtags.
- Mostrar configuración avanzada: Etiquetas (10-12 de búsqueda: "canción de <tema>", "<tema> para niños", "canciones infantiles", "canciones para niños", "música infantil", "canciones educativas", "canciones infantiles en español", "preescolar", "coco y tuki"...), Idioma del video = Español (Latinoamérica), Categoría = Educación.
- Playlist: agrega el video a "Canciones Infantiles de Coco y Tuki 🐒🦜 Aprende Jugando" (Shorts no).
- Subtítulos: en Subtítulos > Español, edita y reemplaza el texto por la letra exacta (YouTube la sincroniza sola) y Publicar.
- Traducciones de título y descripción: Inglés y Portugués (Brasil) en Subtítulos > Agregar idioma > columna Título y descripción.
- Miniatura personalizada: hacer una 1280x720 (personajes grandes + título corto en amarillo con borde, fuente Poppins Bold) con Pillow.
  Se sube solo cuando el canal esté verificado por teléfono; si sale "Verifica tu número", no subas y menciónalo en la notificación.
- Short: tools/hacer_short.py ya acerca el video al 150% para que los personajes se vean grandes.

## Lista de canciones (en orden)
1. Los Opuestos (arriba/abajo, grande/pequeño, lento/rápido, día/noche). PUBLICADA EN PRIVADO 10-dic-2026.
2. Los Colores de la Selva (rojo, amarillo, azul, verde, naranja: frutas, flores y animales).
3. Contamos con Coco y Tuki (números del 1 al 10 con plátanos, mariposas, ranitas...).
4. Los Sonidos de los Animales (mono, tucán, rana, león, pato, vaca).
5. Las Partes del Cuerpo (cabeza, hombros, rodillas, pies, ojos, nariz; baile).
6. Las Formas (círculo, cuadrado, triángulo, estrella, corazón en la selva).
7. Buenos Hábitos: Lavarse las Manos y los Dientes.
8. Las Emociones (feliz, triste, enojado, sorprendido, calma).
9. El Clima (sol, lluvia, viento, arcoíris).
10. Los Días de la Semana.
11. Las Frutas Tropicales (piña, mango, banano, papaya, coco).
12. A Dormir, Canción de Cuna de Coco y Tuki (suave, lenta).

## Estructura de cada canción (ya probada)
- Duración de 1:45 a 2:15, unos 120 BPM. Saludo cantado en el segundo 0 (gancho inmediato).
- Coro de 4 líneas repetido 3 o 4 veces, con 4 versos de 2 líneas (uno por concepto).
- 8 clips de 8 s en Flow: 1 gancho/saludo, 1 baile para coros, 4-5 de conceptos, 1 despedida.
- Pedir a Gemini (gemini.google.com, cuenta Pro) el segundo de inicio de cada sección; no transcribe letras.
- Montaje: `tools/montar_video.py` con un plan JSON (ejemplo: `plantillas/plan_opuestos.json`).
