"""Stage 4 — assembly with ffmpeg: intro card, animated scenes with captions, voice + music mix."""
import subprocess

from PIL import Image, ImageDraw

from . import config
from .media import _font

INTRO_S, OUTRO_S = 3.0, 4.0


def _card(text: str, sub: str, path: str) -> None:
    img = Image.new("RGB", (config.WIDTH, config.HEIGHT), (46, 160, 67))
    d = ImageDraw.Draw(img)
    logo = config.ASSETS / "logo.png"
    if logo.exists():
        lg = Image.open(logo).convert("RGBA").resize((520, 520))
        img.paste(lg, ((config.WIDTH - 520) // 2, 120), lg)
        y = 760
    else:
        y = 470
    d.text((config.WIDTH / 2, y), text, font=_font(140), fill=(255, 213, 0), anchor="mm",
           stroke_width=12, stroke_fill=(20, 70, 20))
    d.text((config.WIDTH / 2, y + 150), sub, font=_font(60), fill=(255, 255, 255), anchor="mm")
    img.save(path)


def _caption(src: str, caption: str, dst: str) -> None:
    img = Image.open(src).convert("RGB")
    d = ImageDraw.Draw(img)
    d.text((config.WIDTH / 2, config.HEIGHT - 120), caption, font=_font(84), fill=(255, 255, 255),
           anchor="mm", stroke_width=9, stroke_fill=(25, 25, 25))
    img.save(dst)


def run(plan: dict, scene_paths: list[str], voice_path: str, voice_s: float, music_path: str) -> str:
    total = INTRO_S + voice_s + OUTRO_S
    per_scene = voice_s / len(scene_paths)

    frames: list[tuple[str, float]] = []
    intro = str(config.OUT / "intro.png")
    _card(config.CHANNEL_NAME, plan["title"][:60], intro)
    frames.append((intro, INTRO_S))
    for i, (p, sc) in enumerate(zip(scene_paths, plan["scenes"])):
        dst = str(config.OUT / f"cap_{i:02d}.png")
        _caption(p, sc["caption"], dst)
        frames.append((dst, per_scene))
    outro = str(config.OUT / "outro.png")
    _card("¡Suscríbete!", "Nuevas canciones con Coco y Tuki cada semana", outro)
    frames.append((outro, OUTRO_S))

    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for path, _ in frames:
        cmd += ["-i", path]          # single still frame; zoompan expands it to d frames
    cmd += ["-i", voice_path, "-i", music_path]

    filters = []
    for i, (_, dur) in enumerate(frames):
        n = max(int(dur * config.FPS), 1)
        filters.append(
            f"[{i}:v]scale={config.WIDTH * 2}:{config.HEIGHT * 2},"
            f"zoompan=z='min(zoom+0.0008,1.12)':d={n}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"s={config.WIDTH}x{config.HEIGHT}:fps={config.FPS},setsar=1,format=yuv420p[v{i}]"
        )
    filters.append("".join(f"[v{i}]" for i in range(len(frames))) + f"concat=n={len(frames)}:v=1:a=0[vout]")
    vi, mi = len(frames), len(frames) + 1
    filters.append(f"[{vi}:a]adelay={int(INTRO_S * 1000)}|{int(INTRO_S * 1000)},volume=1.6[voice]")
    filters.append(f"[{mi}:a]volume=0.30[bg]")
    filters.append("[voice][bg]amix=inputs=2:duration=longest:dropout_transition=0,"
                   f"atrim=0:{total:.2f},loudnorm=I=-14:TP=-1.5[aout]")

    out = str(config.OUT / "video.mp4")
    cmd += ["-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.2f}", out]
    subprocess.run(cmd, check=True)
    print(f"[assemble] {out} ({total:.1f}s)")
    return out


def duration(path: str) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                        "default=nw=1:nk=1", path], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())
