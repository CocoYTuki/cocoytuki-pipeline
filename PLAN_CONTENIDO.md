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
- Créditos: Flow tiene 1.000 al mes (AI Pro). Una canción usa unos 192 (8 clips Omni Flash 720p).
  Si quedan menos de 200, no se generan clips y se avisa.
- Nada que cobre dinero. Nunca activar facturación ni prepago.
- Cada canción en un tema distinto (para cumplir la política de contenido auténtico de YouTube).
- Recopilaciones: orden distinto cada semana, empezando por la canción más nueva.
- Una recopilación de 12+ min pesa más de 100 MB: NO se guarda en la PC (el límite de copia es 25 MB, y esto reemplaza la instrucción de guardarla).
  Se sube directo desde el contenedor a YouTube en partes de 3.6 MB (unas 30-45 partes). Anota en la notificación el orden de canciones usado.
- Jefferson publica él mismo desde Studio. Si un video ya está Público, no lo toques.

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
