"""Tiny REST client for the Gemini API (text, JSON, image and speech)."""
import base64
import json
import time

import requests

from . import config

BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def _call(model: str, body: dict, retries: int = 4) -> dict:
    if not config.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not set")
    url = f"{BASE}/{model}:generateContent"
    for attempt in range(retries):
        r = requests.post(url, params={"key": config.GEMINI_API_KEY}, json=body, timeout=180)
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 503) and attempt < retries - 1:
            time.sleep(15 * (attempt + 1))
            continue
        raise RuntimeError(f"Gemini {model} error {r.status_code}: {r.text[:500]}")
    raise RuntimeError("unreachable")


def _parts(resp: dict) -> list:
    try:
        return resp["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        raise RuntimeError(f"Gemini returned no content: {json.dumps(resp)[:500]}")


def text(prompt: str, json_mode: bool = False, temperature: float = 0.9) -> str:
    cfg = {"temperature": temperature}
    if json_mode:
        cfg["responseMimeType"] = "application/json"
    resp = _call(config.TEXT_MODEL, {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": cfg})
    return "".join(p.get("text", "") for p in _parts(resp))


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
    resp = _call(config.IMAGE_MODEL, body)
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
    resp = _call(config.TTS_MODEL, body)
    for p in _parts(resp):
        data = p.get("inlineData") or p.get("inline_data")
        if data and data.get("data"):
            return base64.b64decode(data["data"])
    raise RuntimeError("Gemini TTS returned no audio")
