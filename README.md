# Neurosurgery Research Listserv – Video Library

A searchable database and topic index of every video on the
[Neurosurgery Research Listserv YouTube channel](https://www.youtube.com/@naren1705).

**Live site:** https://rasan17.github.io/neurosurgery_listserv_videos/

**Curated by Dr G Narenthiran** MB ChB FEBNS FRCS(SN)  
Moderator-in-Chief, Neurosurgery Research Listserv  
[www.neurotips.org](https://www.neurotips.org) · [g.narenthiran@gmail.com](mailto:g.narenthiran@gmail.com)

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
- **Profile view:** click any video to see all of its fields, play it in place, or open it on
  YouTube. Speaker, chair, moderator and event names are links to their other videos.
  Use ← and → to move through the list, and Esc to close.
- **Shareable links:** every search, category and video has its own URL
  (for example `…/#v=VIDEO_ID` or `…/#cat=Hydrocephalus`).

## Files

| File | Purpose |
|---|---|
| `index.html` | Page structure |
| `style.css` | Styling |
| `app.js` | Search, index and profile logic |
| `data/videos.csv` | Source data (edit this) |
| `data/videos.js` | Data used by the page, generated from the CSV |
| `build_data.py` | Regenerates `data/videos.js` from `data/videos.csv` |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are |

## Publish on GitHub Pages

1. Create a new repository on GitHub called **neurosurgery_listserv_videos** (public).
2. Upload all of these files, keeping the `data/` folder. You can drag the whole unzipped
   folder onto *Add file → Upload files*.
3. Go to **Settings → Pages**. Under *Build and deployment*, choose **Deploy from a branch**,
   then branch **main** and folder **/ (root)**, and save.
4. After a minute or two the site is live at `https://<your-github-username>.github.io/neurosurgery_listserv_videos/`.

## Updating the video list

1. Replace `data/videos.csv` with the new export. Keep the same column headings, and use
   `;` to separate categories, for example `Paediatric; Neurooncology`.
2. Run `python3 build_data.py` (Python 3 only, no extra packages).
3. Commit both `data/videos.csv` and `data/videos.js`.

Note: Excel sometimes turns video IDs that begin with `-` into `#NAME?`. `build_data.py`
recovers the correct ID from the URL column automatically.
