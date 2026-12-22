#!/usr/bin/env python3
"""Build data/videos.csv and data/videos.js (what the website reads).

Two inputs:
  1. The video list. By default pipeline/naren1705_all_videos.csv, the file produced by
     pipeline/build_youtube_database.py. Any CSV with the same columns works,
     e.g.  python3 build_data.py path/to/new_export.csv
  2. data/categories.csv (Video_ID, Title, Categories): the categories for each video.
     They are kept apart from the video list, so re-running the YouTube scripts can never wipe them.

What it does:
  - adds the videos in data/manual_additions.csv (videos entered by hand; where a video is also in
    the export, the values entered by hand win)
  - leaves out "Personal / Travel Recording" videos
  - repairs Video_IDs that Excel turned into "#NAME?" (taken from the URL)
  - writes dates as dd/mm/yyyy whatever format came in
  - joins each video to its categories by Video_ID; if the input already has a
    Categories column, any category it gives is used and saved to categories.csv
  - builds the People index (data/people.js) of speakers, chairs and moderators, including the
    speakers of individual talks inside long recordings (pipeline/naren1705_multi_lectures.csv);
    to merge two spellings of one person add a row to data/people_aliases.csv
  - adds any new video to data/categories.csv with Categories left blank and lists it,
    so you can fill it in (or ask Claude to); until then it shows as "Uncategorised"
"""
import csv, json, re, sys, pathlib, datetime
import people

ROOT = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "pipeline" / "naren1705_all_videos.csv"
CATS = ROOT / "data" / "categories.csv"
OUT_CSV = ROOT / "data" / "videos.csv"
OUT_JS = ROOT / "data" / "videos.js"
LECTURES = ROOT / "pipeline" / "naren1705_multi_lectures.csv"
MANUAL = ROOT / "data" / "manual_additions.csv"
MANUAL_TALKS = ROOT / "data" / "manual_talks.csv"
ALIASES = ROOT / "data" / "people_aliases.csv"
OUT_PEOPLE = ROOT / "data" / "people.js"
EXCLUDE_RECORDING = {"Personal / Travel Recording"}
UNCAT = "Uncategorised"

COLUMNS = ["Date", "Title", "Name of the Speaker or Presenter", "Type of Video", "Recording of What",
           "Chair", "Moderators", "Length", "URL", "Likes", "Views", "Video_ID", "Source_Tab",
           "Duration_Seconds", "Over_1_Hour", "Multi_Lecture_Video", "Extracted_Lectures",
           "Age_Restricted_Recovered", "Categories"]


def video_id(row):
    vid = (row.get("Video_ID") or "").strip()
    if not vid or vid.startswith("#"):
        m = re.search(r"[?&]v=([\w-]{11})", row.get("URL") or "")
        vid = m.group(1) if m else vid
    return vid


def dmy(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%d %H:%M:%S", "%d-%m-%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).strftime("%d/%m/%Y")
        except ValueError:
            pass
    return s


def num(x):
    x = (x or "").strip().replace(",", "")
    try:
        return int(float(x))
    except ValueError:
        return None


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


# --- categories ---
cats = {}
if CATS.exists():
    for r in read_csv(CATS):
        cats[r["Video_ID"]] = r

# --- videos: the export, plus hand-added videos (data/manual_additions.csv) ---
source = read_csv(SRC)
if MANUAL.exists():
    by_id = {video_id(r): r for r in source}
    for m in read_csv(MANUAL):
        mid = video_id(m)
        if mid in by_id:   # already in the export: the hand-entered values win where filled in
            by_id[mid].update({k: v for k, v in m.items() if v})
        else:
            source.append(m)
rows, new = [], []
for r in source:
    if r.get("Recording of What") in EXCLUDE_RECORDING:
        continue
    r["Video_ID"] = video_id(r)
    r["Date"] = dmy(r.get("Date"))
    vid = r["Video_ID"]
    given = r.get("Categories", "")
    if given:  # categories supplied in the input win, and are remembered
        cats[vid] = {"Video_ID": vid, "Title": r["Title"], "Categories": given}
    elif vid not in cats:
        cats[vid] = {"Video_ID": vid, "Title": r["Title"], "Categories": ""}
    c = cats[vid]["Categories"]
    if not c:
        new.append(r)
    r["Categories"] = c or UNCAT
    rows.append(r)

# keep categories.csv sorted and up to date (entries for removed videos are kept, harmlessly)
with open(CATS, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["Video_ID", "Title", "Categories"])
    w.writeheader()
    for k in sorted(cats, key=lambda k: (cats[k]["Categories"] != "", cats[k]["Title"].lower())):
        w.writerow({x: cats[k].get(x, "") for x in ("Video_ID", "Title", "Categories")})

with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)

js_rows = []
for r in rows:
    r = {k: r.get(k, "") for k in COLUMNS}
    for k in ("Likes", "Views", "Duration_Seconds", "Extracted_Lectures"):
        r[k] = num(r[k])
    js_rows.append(r)
OUT_JS.write_text("// Generated by build_data.py - do not edit by hand\nwindow.VIDEOS = "
                  + json.dumps(js_rows, ensure_ascii=False, indent=0) + ";\n", encoding="utf-8")

# --- people index + talks inside long recordings ---
site_ids = {r["Video_ID"] for r in rows}
lects = read_csv(LECTURES) if LECTURES.exists() else []
if MANUAL_TALKS.exists():   # talks entered by hand, e.g. parts of a recording uploaded as separate videos
    lects += read_csv(MANUAL_TALKS)
lects = [L for L in lects if L.get("Parent_Video_ID") in site_ids]
plist, _ = people.build(rows, lects, ALIASES)
talks = {}
for L in sorted(lects, key=lambda L: (L["Parent_Video_ID"], int(L.get("Lecture_Order") or 0))):
    talks.setdefault(L["Parent_Video_ID"], []).append(
        {"n": L["Lecture_Order"], "t": L["Title"], "sp": L["Name of the Speaker or Presenter"],
         "s": L["Start_Timestamp"], "len": L["Length"], "u": L["URL"], "type": L["Type of Video"]})
OUT_PEOPLE.write_text("// Generated by build_data.py - do not edit by hand\nwindow.PEOPLE = "
                      + json.dumps([{k: p[k] for k in ("id", "name", "sort", "variants", "items")} for p in plist], ensure_ascii=False)
                      + ";\nwindow.TALKS = " + json.dumps(talks, ensure_ascii=False) + ";\n", encoding="utf-8")

print(f"Read {SRC.name}: {len(rows)} videos on the site (personal/travel left out).")
print(f"Wrote data/videos.csv and data/videos.js.")
print(f"People index: {len(plist)} contributors; {len(lects)} talks inside long recordings (data/people.js).")
if new:
    print(f"\n{len(new)} video(s) have no categories yet and show as '{UNCAT}'.")
    print("Fill in their Categories in data/categories.csv (separate with '; '), then run this again:")
    for r in new:
        print(f"  {r['Video_ID']}  {r['Title']}")
else:
    print("Every video has categories.")
