"""Stage 6 — upload to YouTube (private, made for kids, AI disclosure) and verify processing."""
import json
import os
import time

import requests

from . import config

TOKEN_URL = "https://oauth2.googleapis.com/token"
UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
API = "https://www.googleapis.com/youtube/v3"


def _access_token() -> str:
    r = requests.post(TOKEN_URL, data={
        "client_id": config.YT_CLIENT_ID, "client_secret": config.YT_CLIENT_SECRET,
        "refresh_token": config.YT_REFRESH_TOKEN, "grant_type": "refresh_token"}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def _metadata(plan: dict, synthetic_flag: bool) -> dict:
    description = (
        f"{plan['description']}\n\n"
        f"🎵 Aprendemos: {plan['learning_goal']}\n\n"
        f"🎤 Letra:\n{plan['lyrics']}\n\n"
        "Coco y Tuki: canciones infantiles originales para cantar, bailar y aprender. "
        "¡Suscríbete para una canción nueva cada semana!"
    )
    status = {"privacyStatus": config.PRIVACY, "selfDeclaredMadeForKids": True, "embeddable": True,
              "license": "youtube"}
    if synthetic_flag:
        status["containsSyntheticMedia"] = True
    return {
        "snippet": {"title": plan["title"][:100], "description": description[:4900],
                    "tags": plan["tags"][:15], "categoryId": config.CATEGORY_ID,
                    "defaultLanguage": config.LANGUAGE, "defaultAudioLanguage": config.LANGUAGE},
        "status": status,
    }


def _insert(token: str, meta: dict, video_path: str) -> str:
    size = os.path.getsize(video_path)
    init = requests.post(UPLOAD_URL, params={"uploadType": "resumable", "part": "snippet,status"},
                         headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                                  "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                         data=json.dumps(meta), timeout=60)
    if init.status_code >= 400:
        raise RuntimeError(f"{init.status_code}: {init.text[:400]}")
    with open(video_path, "rb") as f:
        r = requests.put(init.headers["Location"], data=f,
                         headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4"}, timeout=1800)
    r.raise_for_status()
    return r.json()["id"]


def run(plan: dict, video_path: str, thumb_path: str) -> dict:
    if config.DRY_RUN or not config.YT_REFRESH_TOKEN:
        print("[upload] DRY_RUN or no OAuth secrets — video kept as an artifact only")
        return {"uploaded": False, "reason": "dry run / missing credentials"}

    token = _access_token()
    try:
        vid = _insert(token, _metadata(plan, True), video_path)
    except RuntimeError as e:
        if "containsSyntheticMedia" not in str(e):
            raise
        print("[upload] API rejected AI-disclosure field; retrying without it (set it in Studio)")
        vid = _insert(token, _metadata(plan, False), video_path)

    result = {"uploaded": True, "video_id": vid, "url": f"https://youtu.be/{vid}", "thumbnail": False}
    with open(thumb_path, "rb") as f:
        t = requests.post(f"{UPLOAD_URL.replace('/videos', '/thumbnails/set')}", params={"videoId": vid},
                          headers={"Authorization": f"Bearer {token}", "Content-Type": "image/jpeg"}, data=f, timeout=120)
    result["thumbnail"] = t.status_code == 200
    if not result["thumbnail"]:
        print(f"[upload] thumbnail not set ({t.status_code}); the channel may need phone verification")

    # Verify: poll until YouTube finishes processing (max ~15 min)
    for _ in range(30):
        info = requests.get(f"{API}/videos", params={"part": "status,processingDetails", "id": vid},
                            headers={"Authorization": f"Bearer {token}"}, timeout=30).json()
        items = info.get("items", [])
        if items:
            st = items[0]["status"]["uploadStatus"]
            proc = items[0].get("processingDetails", {}).get("processingStatus", "")
            result.update(upload_status=st, processing=proc, privacy=items[0]["status"]["privacyStatus"],
                          made_for_kids=items[0]["status"].get("madeForKids"))
            if st in ("processed", "rejected", "failed") or proc in ("succeeded", "failed"):
                break
        time.sleep(30)

    if result.get("upload_status") in ("rejected", "failed"):
        raise RuntimeError(f"YouTube rejected the upload: {result}")
    print(f"[upload] {result}")
    return result
