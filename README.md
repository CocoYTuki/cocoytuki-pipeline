# Coco y Tuki — pipeline automático de videos

Cada **lunes y jueves** (07:17, hora de Costa Rica) GitHub Actions ejecuta:

1. **Investigación** — YouTube Data API: videos infantiles en español de los últimos 30 días, ordenados por vistas por hora.
2. **Planificación** — Gemini: tema original y educativo, letra, escenas, título, descripción, etiquetas y miniatura (sin repetir temas del historial).
3. **Creación** — imágenes de Coco y Tuki con hoja de personajes fija (Gemini), voz (Gemini TTS) y música original sintetizada por código (sin derechos de terceros).
4. **Montaje** — ffmpeg: intro, escenas animadas con texto, cierre, mezcla de voz y música normalizada.
5. **Revisión de monetización** — marcas prohibidas, duración, título, y revisión IA de políticas de YouTube para contenido infantil. Si algo falla, **no sube**.
6. **Subida y verificación** — video **privado**, marcado *hecho para niños* y con aviso de contenido IA; miniatura; espera a que YouTube lo procese. Tú lo revisas y lo pasas a **Público**.

El video, la miniatura y los reportes quedan como *artifact* de cada ejecución (14 días).

## Secretos (Settings → Secrets and variables → Actions)

| Secreto | De dónde sale |
|---|---|
| `GEMINI_API_KEY` | aistudio.google.com/apikey |
| `YOUTUBE_API_KEY` | Google Cloud → Credenciales → Clave de API (YouTube Data API v3 habilitada) |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | Cliente OAuth "App de escritorio" + `python get_token.py client_secret.json` |

Sin los secretos de YouTube el flujo igual genera el video (modo prueba) y lo deja como artifact.

## Ejecutar a mano

Actions → **Coco y Tuki - video semanal** → *Run workflow* (marca *dry_run* para no subir).

## Personalizar

- Personajes y bloqueos de marcas: `pipeline/config.py`
- Modelos de Gemini: variables `GEMINI_TEXT_MODEL`, `GEMINI_IMAGE_MODEL`, `GEMINI_TTS_MODEL`
- Logo en la intro: sube `assets/logo.png`
