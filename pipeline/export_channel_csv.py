import csv
import html
import json
import re
import time
import urllib.request
from pathlib import Path
import yt_dlp

CHANNEL_URL = "https://www.youtube.com/@naren1705/videos"
OUTPUT_CSV = "naren1705_videos.csv"
LANG_PREFERENCES = ["en", "en-orig", "en-GB", "en-US"]


def format_duration(seconds: int | float | None) -> str:
    if not seconds and seconds != 0:
        return ""
    total = int(seconds)
    hrs, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    if hrs:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def format_date(yyyymmdd: str | None) -> str:
    if not yyyymmdd or len(yyyymmdd) != 8:
        return yyyymmdd or ""
    return f"{yyyymmdd[:4]}-{yyyymmdd[4:6]}-{yyyymmdd[6:]}"


def parse_json3_transcript(raw_text: str) -> str:
    data = json.loads(raw_text)
    lines = []
    for event in data.get("events", []):
        segs = event.get("segs")
        if not segs:
            continue
        piece = "".join(s.get("utf8", "") for s in segs).strip()
        if piece and piece != "\n":
            lines.append(html.unescape(piece))
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def parse_vtt_transcript(raw_text: str) -> str:
    lines = []
    prev_line = None
    for line in raw_text.splitlines():
        line = line.strip()
        if (
            not line
            or line.startswith("WEBVTT")
            or line.startswith("Kind:")
            or line.startswith("Language:")
            or "-->" in line
            or re.fullmatch(r"\d+", line)
        ):
            continue
        cleaned = re.sub(r"<[^>]+>", "", line)
        cleaned = html.unescape(re.sub(r"\s+", " ", cleaned)).strip()
        if cleaned and cleaned != prev_line:
            lines.append(cleaned)
            prev_line = cleaned
    return " ".join(lines).strip()


def fetch_auto_caption(info: dict) -> str:
    auto_caps = info.get("automatic_captions") or {}
    # Pick preferred English track, or fall back to any available automatic caption track
    chosen_tracks = None
    for lang in LANG_PREFERENCES:
        if lang in auto_caps and auto_caps[lang]:
            chosen_tracks = auto_caps[lang]
            break
    if not chosen_tracks:
        for _, tracks in auto_caps.items():
            if tracks:
                chosen_tracks = tracks
                break
    if not chosen_tracks:
        return ""

    # Prefer json3 (cleaner events), then vtt
    selected = None
    for ext in ("json3", "vtt"):
        for track in chosen_tracks:
            if track.get("ext") == ext and track.get("url"):
                selected = track
                break
        if selected:
            break
    if not selected:
        selected = next((t for t in chosen_tracks if t.get("url")), None)
    if not selected:
        return ""

    try:
        req = urllib.request.Request(
            selected["url"],
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            content = resp.read().decode("utf-8", errors="replace")
        if selected.get("ext") == "json3":
            return parse_json3_transcript(content)
        return parse_vtt_transcript(content)
    except Exception as exc:
        return f"[Caption fetch error: {exc}]"


def main() -> None:
    list_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": "in_playlist",
        "skip_download": True,
    }

    with yt_dlp.YoutubeDL(list_opts) as ydl:
        playlist_info = ydl.extract_info(CHANNEL_URL, download=False)

    entries = playlist_info.get("entries") or []
    print(f"Found {len(entries)} videos on {CHANNEL_URL}")

    detail_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "sleep_interval": 1,
        "max_sleep_interval": 3,
    }

    fieldnames = [
        "video_id",
        "title",
        "url",
        "publish_date",
        "duration_seconds",
        "duration_hms",
        "over_one_hour",
        "view_count",
        "like_count",
        "channel",
        "uploader",
        "description",
        "auto_transcript",
    ]

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        with yt_dlp.YoutubeDL(detail_opts) as ydl:
            for idx, entry in enumerate(entries, start=1):
                video_id = entry.get("id")
                url = entry.get("url") or (
                    f"https://www.youtube.com/watch?v={video_id}" if video_id else ""
                )
                if not url:
                    continue

                print(f"[{idx}/{len(entries)}] Fetching: {entry.get('title') or video_id}")
                try:
                    info = ydl.extract_info(url, download=False)
                except Exception as exc:
                    writer.writerow(
                        {
                            "video_id": video_id or "",
                            "title": entry.get("title") or "",
                            "url": url,
                            "publish_date": "",
                            "duration_seconds": entry.get("duration") or "",
                            "duration_hms": format_duration(entry.get("duration")),
                            "over_one_hour": "",
                            "view_count": entry.get("view_count") or "",
                            "like_count": "",
                            "channel": entry.get("channel") or "",
                            "uploader": entry.get("uploader") or "",
                            "description": f"[Metadata error: {exc}]",
                            "auto_transcript": "",
                        }
                    )
                    continue

                duration_sec = info.get("duration")
                over_1hr = (
                    "Yes" if isinstance(duration_sec, (int, float)) and duration_sec > 3600 else "No"
                )

                row = {
                    "video_id": info.get("id") or video_id or "",
                    "title": info.get("title") or "",
                    "url": info.get("webpage_url") or url,
                    "publish_date": format_date(info.get("upload_date")),
                    "duration_seconds": duration_sec if duration_sec is not None else "",
                    "duration_hms": format_duration(duration_sec),
                    "over_one_hour": over_1hr,
                    "view_count": info.get("view_count") if info.get("view_count") is not None else "",
                    "like_count": info.get("like_count") if info.get("like_count") is not None else "",
                    "channel": info.get("channel") or "",
                    "uploader": info.get("uploader") or "",
                    "description": info.get("description") or "",
                    "auto_transcript": fetch_auto_caption(info),
                }
                writer.writerow(row)
                f.flush()
                time.sleep(0.5)

    print(f"Done. Saved to {Path(OUTPUT_CSV).resolve()}")


if __name__ == "__main__":
    main()
