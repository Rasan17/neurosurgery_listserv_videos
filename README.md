<img src="assets/listserv-logo.jpg" alt="Neurosurgery Research Listserv logo" width="120" align="right">

# Neurosurgery Research Listserv – Video Library

A searchable database and topic index of every video on the
[Neurosurgery Research Listserv YouTube channel](https://www.youtube.com/@naren1705).

**Live site:** https://rasan17.github.io/neurosurgery_listserv_videos/

**Organised and curated by Dr G Narenthiran** MB ChB FEBNS FRCS(SN)  
Moderator-in-Chief, Neurosurgery Research Listserv  
[www.neurotips.org](https://www.neurotips.org) · [g.narenthiran@gmail.com](mailto:g.narenthiran@gmail.com)

The meetings, webinars, courses and symposia in this library were organised by Dr G Narenthiran on behalf of the Neurosurgery Research Listserv.

It is a static website (plain HTML, CSS and JavaScript, with no server and no dependencies),
so it runs on GitHub Pages or straight from your computer: just open `index.html`.

## Features

- **Index by category:** browse the categories as tiles or from the sidebar. Each category lists
  its videos with thumbnails, a search box, sorting, and a list of the categories it is most often
  combined with. Click one of those to see videos in both categories.
- **Search the database**
  - *Search all fields:* words are combined with AND. Type `OR` between words for either,
    use `"exact phrase"`, and use `-word` to exclude a word.
  - *Categories:* select any number of categories and match them **ALL (AND)** or **ANY (OR)**.
  - *Advanced query builder:* conditions on individual fields (contains, does not contain,
    is exactly, starts with, is empty; >, <, = for likes, views and duration; on or after / on or before
    for dates), combined with AND or OR.
  - Filters for type, year range, length and multi-lecture recordings. Columns can be sorted,
    and the results can be exported to CSV.
- **People:** an index of every speaker, lecturer, chair and moderator, including the speakers of
  individual talks inside long recordings. Each person has a page listing all their talks and sessions,
  with links that start the recording at their talk.
- **Profile view:** click any video to see all of its fields, play it in place, or open it on
  YouTube. Speaker, chair, moderator and event names are links to their other videos.
  Use ← and → to move through the list, and Esc to close.
- **Shareable links:** every search, category and video has its own URL
  (for example `…/#v=VIDEO_ID` or `…/#cat=Hydrocephalus`).

## Files

| File | Purpose |
|---|---|
| `index.html`, `style.css`, `app.js` | The website |
| `data/videos.js` | Data the website reads (generated) |
| `data/videos.csv` | The same data as a spreadsheet (generated) |
| `data/categories.csv` | **Categories for each video** (edit this) |
| `data/manual_additions.csv` | Videos added by hand, kept across YouTube re-exports (edit this) |
| `data/people.js` | People index and talks inside long recordings (generated) |
| `data/people_aliases.csv` | Merges different spellings of the same person (edit this) |
| `people.py` | Builds the People index (used by `build_data.py`) |
| `build_data.py` | Builds `data/videos.*` from the YouTube export + categories |
| `pipeline/` | Scripts that pull the channel from YouTube and tidy it, with their latest outputs (Excel, SQLite, CSV) |
| `UPDATING.md` | **Step-by-step guide to updating the library** |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are |

## Publish on GitHub Pages

Already set up: Settings → Pages → Deploy from branch **main**, folder **/ (root)**.

## Updating the video list

See **[UPDATING.md](UPDATING.md)**.
