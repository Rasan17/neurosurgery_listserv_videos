import csv
import html
import json
import re
import time
import urllib.request
from pathlib import Path
import yt_dlp

CHANNEL_TABS = [
    ("videos", "https://www.youtube.com/@naren1705/videos"),
    ("streams", "https://www.youtube.com/@naren1705/streams"),
    ("shorts", "https://www.youtube.com/@naren1705/shorts"),
]

OUTPUT_CSV = "naren1705_videos_full.csv"
LANG_PREFERENCES = ["en", "en-orig", "en-GB", "en-US"]


def build_watch_url(video_id: str | None, fallback_url: str | None = None) -> str:
    if video_id:
        return f"https://www.youtube.com/watch?v={video_id}"
    if fallback_url and fallback_url.startswith("http"):
        return fallback_url
    return ""


def format_duration(seconds: int | float | None) -> str:
    if seconds is None:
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

    selected = None
    for ext in ("vtt", "json3"):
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


def format_chapters(chapters: list | None) -> str:
    if not chapters:
        return ""
    parts = []
    for ch in chapters:
        start = format_duration(ch.get("start_time"))
        title = (ch.get("title") or "").strip()
        parts.append(f"{start} - {title}".strip(" -"))
    return " | ".join(parts)


def collect_channel_entries() -> list[dict]:
    list_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": "in_playlist",
        "skip_download": True,
    }

    unique_entries: dict[str, dict] = {}
    ordered_ids: list[str] = []

    with yt_dlp.YoutubeDL(list_opts) as ydl:
        for tab_name, tab_url in CHANNEL_TABS:
            print(f"Scanning {tab_name} tab: {tab_url}")
            try:
                playlist_info = ydl.extract_info(tab_url, download=False)
            except Exception as exc:
                print(f"  Warning: could not read {tab_name} ({exc})")
                continue

            entries = playlist_info.get("entries") or []
            print(f"  Found {len(entries)} entries on {tab_name}")

            for entry in entries:
                vid = entry.get("id")
                watch_url = build_watch_url(vid, entry.get("url"))
                dedup_key = vid or watch_url
                if not dedup_key:
                    continue

                if dedup_key not in unique_entries:
                    unique_entries[dedup_key] = {
                        "video_id": vid or "",
                        "url": watch_url,
                        "title": entry.get("title") or "",
                        "duration": entry.get("duration"),
                        "view_count": entry.get("view_count"),
                        "source_tabs": [tab_name],
                    }
                    ordered_ids.append(dedup_key)
                else:
                    if tab_name not in unique_entries[dedup_key]["source_tabs"]:
                        unique_entries[dedup_key]["source_tabs"].append(tab_name)

    return [unique_entries[k] for k in ordered_ids]


def main() -> None:
    entries = collect_channel_entries()
    print(f"\nTotal unique videos across all tabs: {len(entries)}")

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
        "source_tabs",
        "publish_date",
        "duration_seconds",
        "duration_hms",
        "over_one_hour",
        "view_count",
        "like_count",
        "channel",
        "uploader",
        "chapters",
        "description",
        "auto_transcript",
    ]

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        with yt_dlp.YoutubeDL(detail_opts) as ydl:
            for idx, item in enumerate(entries, start=1):
                vid = item["video_id"]
                url = build_watch_url(vid, item["url"])
                tabs_str = ", ".join(item["source_tabs"])
                title = item["title"] or vid or url
                print(f"[{idx}/{len(entries)}] ({tabs_str}) {title} -> {url}")

                try:
                    info = ydl.extract_info(url, download=False)
                except Exception as exc:
                    writer.writerow(
                        {
                            "video_id": vid,
                            "title": item["title"],
                            "url": url,
                            "source_tabs": tabs_str,
                            "publish_date": "",
                            "duration_seconds": item["duration"] if item["duration"] is not None else "",
                            "duration_hms": format_duration(item["duration"]),
                            "over_one_hour": "",
                            "view_count": item["view_count"] if item["view_count"] is not None else "",
                            "like_count": "",
                            "channel": "",
                            "uploader": "",
                            "chapters": "",
                            "description": f"[Metadata error: {exc}]",
                            "auto_transcript": "",
                        }
                    )
                    f.flush()
                    continue

                resolved_vid = info.get("id") or vid
                resolved_url = build_watch_url(resolved_vid, info.get("webpage_url") or url)
                duration_sec = info.get("duration")
                over_1hr = (
                    "Yes"
                    if isinstance(duration_sec, (int, float)) and duration_sec > 3600
                    else "No"
                )

                row = {
                    "video_id": resolved_vid,
                    "title": info.get("title") or item["title"],
                    "url": resolved_url,
                    "source_tabs": tabs_str,
                    "publish_date": format_date(info.get("upload_date")),
                    "duration_seconds": duration_sec if duration_sec is not None else "",
                    "duration_hms": format_duration(duration_sec),
                    "over_one_hour": over_1hr,
                    "view_count": info.get("view_count") if info.get("view_count") is not None else "",
                    "like_count": info.get("like_count") if info.get("like_count") is not None else "",
                    "channel": info.get("channel") or "",
                    "uploader": info.get("uploader") or "",
                    "chapters": format_chapters(info.get("chapters")),
                    "description": info.get("description") or "",
                    "auto_transcript": fetch_auto_caption(info),
                }
                writer.writerow(row)
                f.flush()
                time.sleep(0.5)

    print(f"\nDone. Saved to {Path(OUTPUT_CSV).resolve()}")


if __name__ == "__main__":
    main()
