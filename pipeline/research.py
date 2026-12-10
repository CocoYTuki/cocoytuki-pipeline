"""Stage 1 — research: fastest-growing Spanish kids-music videos on YouTube right now."""
import datetime as dt
import json

import requests

from . import config

API = "https://www.googleapis.com/youtube/v3"


def _get(path: str, **params) -> dict:
    # Key in a header (not the URL) so it can never appear in public logs.
    r = requests.get(f"{API}/{path}", params=params, timeout=60,
                     headers={"x-goog-api-key": config.YOUTUBE_API_KEY})
    if r.status_code != 200:
        raise RuntimeError(f"YouTube API {path} error {r.status_code}: {r.text[:300]}")
    return r.json()


def _hours_since(iso: str) -> float:
    published = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return max((dt.datetime.now(dt.timezone.utc) - published).total_seconds() / 3600, 1.0)


def run() -> dict:
    if not config.YOUTUBE_API_KEY:
        print("[research] YOUTUBE_API_KEY missing — skipping live research")
        return {"videos": [], "note": "no API key; plan will rely on evergreen topics"}

    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids: set[str] = set()
    for q in config.SEARCH_QUERIES:
        data = _get("search", part="id", q=q, type="video", order="viewCount", maxResults=25,
                    publishedAfter=since, relevanceLanguage="es", safeSearch="strict")
        ids.update(i["id"]["videoId"] for i in data.get("items", []))

    videos = []
    id_list = list(ids)
    for i in range(0, len(id_list), 50):
        data = _get("videos", part="snippet,statistics,contentDetails", id=",".join(id_list[i:i + 50]))
        for v in data.get("items", []):
            views = int(v["statistics"].get("viewCount", 0))
            hours = _hours_since(v["snippet"]["publishedAt"])
            videos.append({
                "id": v["id"],
                "title": v["snippet"]["title"],
                "channel": v["snippet"]["channelTitle"],
                "published": v["snippet"]["publishedAt"],
                "duration": v["contentDetails"]["duration"],
                "views": views,
                "views_per_hour": round(views / hours, 1),
                "tags": v["snippet"].get("tags", [])[:10],
            })

    videos.sort(key=lambda x: x["views_per_hour"], reverse=True)
    report = {"generated": dt.datetime.now(dt.timezone.utc).isoformat(), "videos": videos[:25]}
    (config.OUT / "research.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"[research] {len(videos)} videos analysed; top: {videos[0]['title'] if videos else '-'}")
    return report
