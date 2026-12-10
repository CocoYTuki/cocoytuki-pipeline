"""Orchestrator: research → plan → media → assemble → compliance → upload → report."""
import json
import os
import sys

from . import assemble, compliance, config, media, plan, research, upload


def summary(lines: list[str]) -> None:
    text = "\n".join(lines)
    print(text)
    path = os.getenv("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write(text + "\n")


def main() -> int:
    rep = research.run()
    p = plan.run(rep)
    scenes, thumb, placeholders = media.images(p)
    voice_path, voice_s = media.voice(p)
    music_path = media.backing(p, assemble.INTRO_S + voice_s + assemble.OUTRO_S)
    video = assemble.run(p, scenes, voice_path, voice_s, music_path)
    check = compliance.run(p, video, placeholders)

    lines = [f"## 🐵🦜 Coco y Tuki — {p['title']}", "",
             f"**Tema:** {p['topic']}  ·  **Aprendizaje:** {p['learning_goal']}",
             f"**Duración:** {check['duration_s']} s  ·  **Revisión:** {'✅ aprobada' if check['pass'] else '❌ bloqueada'}"]
    lines += [f"- ⛔ {b}" for b in check["blocking"]] + [f"- ⚠️ {w}" for w in check["warnings"]]

    if not check["pass"]:
        summary(lines + ["", "El video NO se subió. Revisa el artefacto `video` y ajusta."])
        return 1

    up = upload.run(p, video, thumb)
    (config.OUT / "upload.json").write_text(json.dumps(up, ensure_ascii=False, indent=2))
    plan.remember(p, up.get("video_id"))
    if up.get("uploaded"):
        lines += ["", f"**Subido (privado):** {up['url']} · estado: {up.get('upload_status')} / "
                      f"{up.get('processing')} · hecho para niños: {up.get('made_for_kids')} · "
                      f"miniatura: {'sí' if up.get('thumbnail') else 'no'}",
                  "", "➡️ Revísalo en YouTube Studio y cámbialo a **Público** cuando lo apruebes."]
    else:
        lines += ["", f"**No se subió:** {up.get('reason')} — descarga el artefacto `video`."]
    summary(lines)
    return 0


if __name__ == "__main__":
    sys.exit(main())
