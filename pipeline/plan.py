"""Stage 2 — planning: pick an original, educational topic and write the full video plan."""
import json

from . import config, gemini

HISTORY = config.STATE / "history.json"

PROMPT = """Eres el guionista y director creativo del canal infantil de YouTube "Coco y Tuki"
(niños de 2 a 6 años, español latino neutro). Personajes fijos:
- Coco: un monito café, juguetón y curioso.
- Tuki: un tucán alegre de pico naranja, que siempre canta.

OBJETIVO: un video ORIGINAL que maximice retención y que cumpla las políticas de monetización
de YouTube (nada de contenido reutilizado, repetitivo ni engañoso) y los principios de calidad
para contenido infantil (valor educativo, amabilidad, nada de consumismo ni sustos).

DATOS DE TENDENCIA (videos infantiles en español que más crecen ahora; úsalos solo como
inspiración de TEMA y FORMATO, nunca copies letras, melodías, nombres ni personajes):
{trends}

TEMAS YA USADOS EN EL CANAL (no repetir): {history}

Reglas:
- Letra 100% original, sencilla, con estribillo repetible y pegajoso, 2 estrofas + estribillo x3.
- Un aprendizaje claro (colores, números, animales, hábitos, emociones, etc.).
- Ningún nombre de marca, personaje famoso ni canción conocida.
- 6 a 8 escenas; cada escena con descripción visual en INGLÉS para generar la imagen
  (incluye a Coco y/o Tuki, escenario selvático luminoso, sin texto dentro de la imagen).
- Título de 40-70 caracteres, atractivo para padres, sin clickbait engañoso ni MAYÚSCULAS excesivas.

Responde SOLO con este JSON:
{{
  "topic": "...",
  "learning_goal": "...",
  "title": "...",
  "description": "3-5 frases para padres + qué aprende el niño",
  "tags": ["10-15 etiquetas"],
  "lyrics": "letra completa con saltos de línea",
  "narration_intro": "frase corta de bienvenida de Coco y Tuki (máx 20 palabras)",
  "scenes": [{{"caption": "texto corto en pantalla (máx 6 palabras)", "image_prompt": "english visual description"}}],
  "thumbnail_prompt": "english description of a bold, colorful thumbnail with Coco and Tuki, no text",
  "thumbnail_text": "2-4 palabras para la miniatura",
  "tempo_bpm": 100,
  "mood": "alegre|tranquilo|enérgico"
}}"""


def run(research: dict) -> dict:
    history = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
    trends = [
        f"- {v['title']} ({v['channel']}, {v['views_per_hour']} vistas/hora, dur {v['duration']})"
        for v in research.get("videos", [])[:15]
    ] or ["(sin datos en vivo; elige un tema educativo infantil de alta demanda y atemporal)"]
    prompt = PROMPT.format(trends="\n".join(trends), history=", ".join(h["topic"] for h in history[-30:]) or "ninguno")
    plan = gemini.json_call(prompt)
    plan["scenes"] = plan["scenes"][:8]
    (config.OUT / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    print(f"[plan] topic='{plan['topic']}' title='{plan['title']}' scenes={len(plan['scenes'])}")
    return plan


def remember(plan: dict, video_id: str | None) -> None:
    history = json.loads(HISTORY.read_text()) if HISTORY.exists() else []
    history.append({"topic": plan["topic"], "title": plan["title"], "video_id": video_id})
    HISTORY.write_text(json.dumps(history, ensure_ascii=False, indent=2))
