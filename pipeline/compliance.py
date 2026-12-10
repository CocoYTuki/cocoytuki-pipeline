"""Stage 5 — monetization & kids-safety gate. Any blocking issue stops the upload."""
import json

from . import assemble, config, gemini

REVIEW_PROMPT = """Eres revisor de políticas de YouTube para un canal infantil (marcado "hecho para niños")
que quiere entrar al Programa de Socios. Revisa este plan de video y detecta riesgos de:
1) contenido reutilizado o parecido a canciones/personajes con derechos de autor,
2) contenido repetitivo o de baja calidad,
3) título/descripción/etiquetas engañosos o clickbait,
4) algo inapropiado para niños de 2-6 años (miedo, violencia, consumismo, peligros imitables),
5) incumplimiento de los principios de calidad de YouTube para contenido infantil.

Plan:
{plan}

Responde SOLO JSON: {{"pass": true/false, "blocking": ["problemas que impiden publicar"], "warnings": ["mejoras opcionales"]}}"""


def run(plan: dict, video_path: str, used_placeholders: bool) -> dict:
    blocking, warnings = [], []

    text_blob = " ".join([plan["title"], plan["description"], " ".join(plan["tags"]), plan["lyrics"]]).lower()
    hits = [t for t in config.BLOCKED_TERMS if t in text_blob]
    if hits:
        blocking.append(f"Menciona marcas/personajes protegidos: {hits}")

    secs = assemble.duration(video_path)
    if not config.MIN_SECONDS <= secs <= config.MAX_SECONDS:
        blocking.append(f"Duración {secs:.0f}s fuera del rango {config.MIN_SECONDS}-{config.MAX_SECONDS}s")
    if not 20 <= len(plan["title"]) <= 100:
        blocking.append(f"Título de {len(plan['title'])} caracteres (YouTube permite máx. 100)")
    caps = sum(c.isupper() for c in plan["title"]) / max(sum(c.isalpha() for c in plan["title"]), 1)
    if caps > 0.5:
        warnings.append("Título con demasiadas mayúsculas")
    if used_placeholders:
        blocking.append("Se usaron imágenes de reemplazo (sin ilustraciones reales): no se sube para proteger la monetización")

    try:
        ai = gemini.json_call(REVIEW_PROMPT.format(plan=json.dumps(plan, ensure_ascii=False)), temperature=0.2)
        if not ai.get("pass", False):
            blocking += [f"Revisión IA: {b}" for b in ai.get("blocking", [])] or ["Revisión IA no aprobó"]
        warnings += [f"Revisión IA: {w}" for w in ai.get("warnings", [])]
    except Exception as e:  # noqa: BLE001
        warnings.append(f"Revisión IA no disponible: {e}")

    report = {"pass": not blocking, "duration_s": round(secs, 1), "blocking": blocking, "warnings": warnings}
    (config.OUT / "compliance.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"[compliance] pass={report['pass']} blocking={len(blocking)} warnings={len(warnings)}")
    return report
