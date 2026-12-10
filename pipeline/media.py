"""Stage 3 — media: character sheet, scene images, thumbnail, voice and music."""
import asyncio
import io
import random
import subprocess
import time
import urllib.parse
import wave

import requests

from PIL import Image, ImageDraw, ImageFont

from . import config, gemini, music

SHEET = config.ASSETS / "characters.png"


def _font(size: int) -> ImageFont.FreeTypeFont:
    for f in (config.ASSETS / "font.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(str(f), size)
        except OSError:
            continue
    return ImageFont.load_default()


def _fit(png: bytes, w: int, h: int) -> Image.Image:
    img = Image.open(io.BytesIO(png)).convert("RGB")
    scale = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1))
    left, top = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((left, top, left + w, top + h))


STYLE = ("cute 2D cartoon for toddlers, children's picture book illustration, soft outlines, "
         "bright cheerful colors, simple background, no text, no letters, no watermark")
_last_free = 0.0


def _free_image(prompt: str, w: int, h: int, seed: int) -> bytes:
    """Free fallback (Pollinations, no key). Anonymous tier allows ~1 request / 15 s."""
    global _last_free
    wait = 16 - (time.time() - _last_free)
    if wait > 0:
        time.sleep(wait)
    url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(f"{prompt}. {STYLE}")
    params = {"width": w, "height": h, "seed": seed, "nologo": "true", "model": "flux", "safe": "true"}
    for attempt in range(3):
        _last_free = time.time()
        r = requests.get(url, params=params, timeout=180)
        if r.status_code == 200 and r.headers.get("content-type", "").startswith("image"):
            return r.content
        time.sleep(20)
    raise RuntimeError(f"free image service error {r.status_code}")


def _image(prompt: str, ref: bytes | None, w: int, h: int, seed: int) -> Image.Image:
    try:
        return _fit(gemini.image(prompt, ref), w, h)
    except Exception as e:  # noqa: BLE001
        print(f"[media] gemini image unavailable ({str(e)[:120]}); using free generator")
        return _fit(_free_image(prompt, w, h, seed), w, h)


def _placeholder(text: str, w: int, h: int, i: int = 0) -> Image.Image:
    """Used only when image generation is unavailable, so the run still finishes and you can review it."""
    palette = [(46, 160, 67), (255, 196, 0), (255, 122, 0), (64, 156, 255)]
    img = Image.new("RGB", (w, h), palette[i % 4])
    d = ImageDraw.Draw(img)
    d.ellipse((w * 0.3, h * 0.25, w * 0.7, h * 0.85), fill=(255, 255, 255))
    d.text((w / 2, h / 2), text, font=_font(int(h / 12)), fill=(30, 30, 30), anchor="mm")
    return img


def character_sheet() -> bytes | None:
    if SHEET.exists():
        return SHEET.read_bytes()
    try:
        png = gemini.image(
            "Character reference sheet on a plain white background: " + config.CHARACTERS +
            " Show both characters full body, front view, side by side, friendly poses."
        )
        SHEET.write_bytes(png)
        print("[media] new character sheet created (commit assets/characters.png to keep them consistent)")
        return png
    except Exception as e:  # noqa: BLE001
        print(f"[media] character sheet failed: {e}")
        return None


def images(plan: dict) -> tuple[list[str], str, bool]:
    ref = character_sheet()
    seed = random.Random(plan["topic"]).randint(1, 10**6)  # same seed per video = more consistent look
    paths, fallback = [], False
    for i, scene in enumerate(plan["scenes"]):
        prompt = (f"Use exactly these two characters from the reference image. {config.CHARACTERS} "
                  f"Scene: {scene['image_prompt']}. Wide 16:9 composition, no text, no letters.")
        try:
            img = _image(prompt, ref, config.WIDTH, config.HEIGHT, seed)
        except Exception as e:  # noqa: BLE001
            print(f"[media] scene {i} image failed ({e}); using placeholder")
            img, fallback = _placeholder(scene["caption"], config.WIDTH, config.HEIGHT, i), True
        p = config.OUT / f"scene_{i:02d}.png"
        img.save(p)
        paths.append(str(p))

    try:
        thumb = _image(f"{config.CHARACTERS} {plan['thumbnail_prompt']} Very bold colors, "
                       "big happy expressions, 16:9, no text.", ref, 1280, 720, seed)
    except Exception as e:  # noqa: BLE001
        print(f"[media] thumbnail failed ({e}); using placeholder")
        thumb, fallback = _placeholder(plan["thumbnail_text"], 1280, 720), True
    d = ImageDraw.Draw(thumb)
    d.text((640, 600), plan["thumbnail_text"].upper(), font=_font(96), fill=(255, 255, 255),
           anchor="mm", stroke_width=10, stroke_fill=(20, 20, 20))
    tpath = config.OUT / "thumbnail.jpg"
    thumb.save(tpath, quality=90)
    return paths, str(tpath), fallback


def voice(plan: dict) -> tuple[str, float]:
    script = (
        "Lee esto con voz muy alegre, cálida y cantarina, como un personaje animado para niños pequeños, "
        "con ritmo marcado y pausas al final de cada verso:\n\n"
        f"{plan['narration_intro']}\n\n{plan['lyrics']}"
    )
    path = config.OUT / "voice.wav"
    try:
        pcm = gemini.speech(script)
    except Exception as e:  # noqa: BLE001
        print(f"[media] gemini voice unavailable ({str(e)[:120]}); using free voice")
        return _free_voice(f"{plan['narration_intro']}\n\n{plan['lyrics']}", path)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(pcm)
    seconds = len(pcm) / 2 / 24000
    print(f"[media] voice {seconds:.1f}s")
    return str(path), seconds


def backing(plan: dict, seconds: float) -> str:
    path = config.OUT / "music.wav"
    music.generate(str(path), seconds, plan.get("tempo_bpm", 100), seed=plan["topic"])
    return str(path)


def _free_voice(text: str, path) -> tuple[str, float]:
    """Free fallback: Microsoft Edge neural voices (edge-tts, no key)."""
    import edge_tts  # noqa: PLC0415

    mp3 = config.OUT / "voice.mp3"
    comm = edge_tts.Communicate(text, config.FREE_VOICE, rate="-5%", pitch="+15Hz")
    asyncio.run(comm.save(str(mp3)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", "24000",
                    "-sample_fmt", "s16", str(path)], check=True)
    with wave.open(str(path)) as w:
        seconds = w.getnframes() / w.getframerate()
    print(f"[media] voice (free) {seconds:.1f}s")
    return str(path), seconds
