"""Tiny REST client for the Gemini API (text, JSON, image and speech).

Model names change often, so the client asks the API which models exist and
picks the best available one for each task (unless a model is forced via env).
The API key travels in a header, never in the URL, so it can't leak into logs.
"""
import base64
import json
import re
import time

import requests

from . import config

ROOT = "https://generativelanguage.googleapis.com/v1beta"
_available: list[str] | None = None
_chosen: dict[str, str] = {}
_dead: dict[str, str] = {}  # task kind -> reason it is unavailable for this key


def _headers() -> dict:
    if not config.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set")
    return {"x-goog-api-key": config.GEMINI_API_KEY, "Content-Type": "application/json"}


def _models() -> list[str]:
    """Names of models that support generateContent, e.g. 'gemini-3.6-flash'."""
    global _available
    if _available is None:
        names, token = [], None
        while True:
            r = requests.get(f"{ROOT}/models", headers=_headers(),
                             params={"pageSize": 1000, **({"pageToken": token} if token else {})}, timeout=60)
            r.raise_for_status()
            data = r.json()
            for m in data.get("models", []):
                if "generateContent" in m.get("supportedGenerationMethods", []):
                    names.append(m["name"].split("/", 1)[1])
            token = data.get("nextPageToken")
            if not token:
                break
        _available = names
        print(f"[gemini] {len(names)} models available")
    return _available


def _version(name: str) -> float:
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    return float(m.group(1)) if m else 0.0


def _rank(kind: str) -> list[str]:
    """Candidate models for a task, best first."""
    forced = {"text": config.TEXT_MODEL, "image": config.IMAGE_MODEL, "tts": config.TTS_MODEL}[kind]
    names = _models()
    if kind == "text":
        pool = [n for n in names if n.startswith("gemini-") and not re.search(
            r"image|tts|live|audio|embed|transcribe|robotics|omni|translate|vision|exp|thinking", n)]
        # Prefer stable "flash" models (fast + cheap), newest first; avoid pro (cost) unless nothing else.
        pool.sort(key=lambda n: ("flash" in n, "lite" not in n, "preview" not in n, _version(n)), reverse=True)
    elif kind == "image":
        pool = [n for n in names if "image" in n]
        pool.sort(key=lambda n: ("lite" not in n, "pro" not in n, "preview" not in n, _version(n)), reverse=True)
    else:
        pool = [n for n in names if "tts" in n]
        pool.sort(key=lambda n: ("flash" in n, "lite" not in n, "preview" not in n, _version(n)), reverse=True)
    out = [forced] if forced else []
    return out + [n for n in pool if n != forced]


def _post(model: str, body: dict, retries: int = 3, timeout: int = 240) -> requests.Response:
    url = f"{ROOT}/models/{model}:generateContent"
    for attempt in range(retries):
        r = requests.post(url, headers=_headers(), json=body, timeout=timeout)
        if r.status_code == 429 and "quota" in r.text.lower():
            return r  # no quota on this key/tier: waiting won't help
        if r.status_code in (429, 500, 503) and attempt < retries - 1:
            time.sleep(10 * (attempt + 1))
            continue
        return r
    return r


def _call(kind: str, body: dict) -> dict:
    if kind in _dead:
        raise RuntimeError(f"Gemini {kind} unavailable: {_dead[kind]}")
    candidates = [_chosen[kind]] if kind in _chosen else _rank(kind)[:6]
    errors = []
    timeout = 120 if kind == "text" else 240
    for model in candidates:
        try:
            r = _post(model, body, timeout=timeout)
        except requests.RequestException as e:  # timeout / connection drop: try the next model
            errors.append(f"{model}: {type(e).__name__}")
            continue
        if r.status_code == 200:
            if kind not in _chosen:
                _chosen[kind] = model
                print(f"[gemini] using {model} for {kind}")
            return r.json()
        errors.append(f"{model}: {r.status_code} {r.text[:200]}")
        # Model missing, not allowed on this key/tier, unsupported modality, or overloaded
        # even after retries: try the next model instead of failing the whole run.
        if r.status_code not in (400, 403, 404, 429, 500, 503):
            break
    if errors and all(" 429 " in e and "quota" in e.lower() for e in errors):
        _dead[kind] = "sin cuota en esta clave (activa la facturacion/creditos en AI Studio)"
        print(f"[gemini] {kind}: {_dead[kind]}")
    raise RuntimeError(f"Gemini {kind} failed: " + " | ".join(e[:160] for e in errors))


def _parts(resp: dict) -> list:
    try:
        return resp["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        raise RuntimeError(f"Gemini returned no content: {json.dumps(resp)[:500]}")


def text(prompt: str, json_mode: bool = False, temperature: float = 0.9) -> str:
    cfg = {"temperature": temperature}
    if json_mode:
        cfg["responseMimeType"] = "application/json"
    resp = _call("text", {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": cfg})
    return "".join(p.get("text", "") for p in _parts(resp) if not p.get("thought"))


def json_call(prompt: str, temperature: float = 0.9) -> dict:
    raw = text(prompt, json_mode=True, temperature=temperature).strip()
    if raw.startswith("```"):
        raw = raw.strip("`").split("\n", 1)[1]
    return json.loads(raw)


def image(prompt: str, reference_png: bytes | None = None) -> bytes:
    parts = []
    if reference_png:
        parts.append({"inlineData": {"mimeType": "image/png", "data": base64.b64encode(reference_png).decode()}})
    parts.append({"text": prompt})
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}
    resp = _call("image", body)
    for p in _parts(resp):
        data = p.get("inlineData") or p.get("inline_data")
        if data and data.get("data"):
            return base64.b64decode(data["data"])
    raise RuntimeError("Gemini image model returned no image")


def speech(script: str, voice: str | None = None) -> bytes:
    """Returns raw PCM: signed 16-bit little-endian, mono, 24 kHz."""
    body = {
        "contents": [{"parts": [{"text": script}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice or config.TTS_VOICE}}},
        },
    }
    resp = _call("tts", body)
    for p in _parts(resp):
        data = p.get("inlineData") or p.get("inline_data")
        if data and data.get("data"):
            return base64.b64decode(data["data"])
    raise RuntimeError("Gemini TTS returned no audio")
