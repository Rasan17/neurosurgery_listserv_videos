# How to update the video library

The data passes through three stages:

| Stage | Script (in this repository) | Produces |
|---|---|---|
| 1. Pull everything from YouTube | `pipeline/export_channel_full.py` | `pipeline/naren1705_videos_full.csv` (raw: titles, dates, views, likes, descriptions, chapters, transcripts) |
| 2. Tidy and enrich | `pipeline/build_youtube_database.py` | `pipeline/naren1705_all_videos.csv` (one row per video), plus the Excel workbook, the SQLite database and the multi-lecture list |
| 3. Build the website data | `build_data.py` | `data/videos.csv` and `data/videos.js` (what the website shows) |

The categories are kept separately in **`data/categories.csv`** (Video_ID, Title, Categories).
Stages 1 and 2 never touch that file, so re-running them can't wipe the categories.

---

## One-time setup on the Mac

1. Get a copy of this repository on your Mac. Either:
   - use **GitHub Desktop** → *File → Clone repository* → `Rasan17/neurosurgery_listserv_videos`, or
   - in Terminal: `git clone https://github.com/Rasan17/neurosurgery_listserv_videos.git`
2. Install the Python packages that the scripts need:
   ```
   python3 -m pip install --user -U yt-dlp pandas openpyxl
   ```
   (If you get an "externally-managed-environment" error, add `--break-system-packages` to the end.)

## Each time you update

Open Terminal in the repository folder (`cd neurosurgery_listserv_videos`), then:

1. **Refresh yt-dlp.** YouTube changes often and old versions stop working:
   `python3 -m pip install --user -U yt-dlp`
2. **Pull from YouTube.** This takes a while: it visits every video, with pauses so YouTube doesn't block it.
   ```
   cd pipeline
   python3 export_channel_full.py
   ```
3. **Tidy and enrich.**
   `python3 build_youtube_database.py`
   - If a **new long multi-lecture recording** was added, list its talks in the `MULTI_LECTURES`
     section of `build_youtube_database.py` first, so each talk becomes searchable.
   - If a new video's speaker, chair or type comes out wrong, correct it in `MANUAL_OVERRIDES`.
4. **Build the website data.**
   ```
   cd ..
   python3 build_data.py
   ```
   It lists any **new videos that have no categories yet**; these show as "Uncategorised" on the site.
5. **Add the categories.** Open `data/categories.csv`. New videos are at the top with Categories blank.
   Type the categories separated by `; `, for example `Paediatric; Neurooncology`.
   You can reuse existing names or invent new ones, and a new name appears on the site automatically.
   Then run `python3 build_data.py` again.
6. **Publish.** Commit and push, with GitHub Desktop or:
   ```
   git add -A
   git commit -m "Update video list"
   git push
   ```
   The live site updates within a couple of minutes:
   https://rasan17.github.io/neurosurgery_listserv_videos/

### The quick alternative

Do steps 1–3, then give Claude `pipeline/naren1705_all_videos.csv` and ask it to
"update the Listserv video library". It can suggest categories for the new videos, rebuild and push.

---

## Notes

- **Adding a few videos by hand.** Add a row to `data/manual_additions.csv` (same columns as
  `data/videos.csv`, dates as dd/mm/yyyy, speakers with their title, e.g. "Prof Nobuhito Morota"),
  then run `python3 build_data.py`. These rows are kept when the YouTube export is re-run; if a video
  is in both, the values you entered by hand win.

- **Linking parts to a full recording.** If a long recording is also uploaded in parts, list the parts in
  `data/manual_talks.csv` (Parent_Video_ID = the full recording, Lecture_Order, Title, speaker, URL of the
  part). The full recording's page then lists the parts. Add a Start_Timestamp if you know it.
- **People index.** Built automatically from the Speaker, Chair and Moderators columns, and from the
  talks listed in `pipeline/naren1705_multi_lectures.csv`. Spellings of the same person are merged
  when they differ only in title, middle initial or post-nominals (e.g. "Dr George Jallo" and
  "Prof George I Jallo"). If one person still appears twice, add a row to `data/people_aliases.csv`
  (`Variant,Canonical`, e.g. `Prof Di Rocco,Prof Federico Di Rocco`) and run `python3 build_data.py`.
  Group labels such as "Session Co-Chair" or "WNWC-2021 Day 2 Faculty" are left out.

- `export_channel_csv.py` is an older version that reads only the *Videos* tab.
  Use `export_channel_full.py`, which also reads *Live* and *Shorts*.
- Personal and travel clips (type "Personal / Travel Recording") are left off the website automatically.
- Excel turns video IDs that start with "-" into `#NAME?`. `build_data.py` repairs these from the URL,
  so it doesn't matter if a file has been opened and saved in Excel.
- `pipeline/naren1705_videos_full.csv` (the raw pull, with transcripts) is large and is not stored
  in the repository. It is recreated each time by stage 1.
