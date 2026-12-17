"""Build the People index (speakers, chairs, moderators) for the website.

Called by build_data.py. Name variants of the same person are merged:
  - titles (Dr, Prof, Mr...), middle initials, post-nominals and notes such as
    "(Convener)" or "et al." are ignored when matching;
  - entries with only a surname ("Dr Segura") are kept as they are, because they may be someone else;
  - data/people_aliases.csv (Variant, Canonical) handles anything else, e.g. a
    nickname or a misspelling. Add a row there to merge two entries, then rebuild.
"""
import csv, re, collections

TITLES = {"dr": "Dr", "prof": "Prof", "professor": "Prof", "mr": "Mr", "mrs": "Mrs", "ms": "Ms", "miss": "Miss"}
TITLE_RANK = {"Prof": 3, "Dr": 2, "Mr": 1, "Mrs": 1, "Ms": 1, "Miss": 1}
POSTNOMINALS = re.compile(r"\b(MD|PhD|FRCS(\(SN\))?|MBBS|MB BS|MBA|FACS|FAANS|FAAP|MS|MEd|MPH|FACR|IFAANS|FEBNS)\b\.?", re.I)
NOT_PEOPLE = re.compile(
    r"^(not specified|session co-?chairs?|symposium faculty|free paper presenter|invited|endoscopy invited|"
    r"kenyan|italian|russian|us paediatric|penn state|spina bifida speaker|stream clip|neurosurgery research listserv|"
    r"multiple speakers|faculty|kenya)", re.I)


def split_people(field):
    """Turn one Speaker/Chair/Moderators value into a list of raw person strings."""
    s = (field or "").strip()
    if not s:
        return []
    m = re.match(r"Multiple Speakers\s*\((.*)\)\s*$", s, re.I)
    if m:
        s = m.group(1)
    out = []
    for part in re.split(r";|\s&\s|\s/\s", s):
        part = part.strip()
        if not part or "AI Avatar" in part:
            continue
        out.append(part)
    return out


def clean(raw):
    """Return (title, core name) or None if this is not a person."""
    s = re.sub(r"\(.*?\)", "", raw)              # (Convener), (Stream Clip), (Malaga)...
    s = re.sub(r"['\u2018\u2019]\w+['\u2018\u2019]", "", s)  # 'Mim'
    s = re.sub(r"\bet al\.?", "", s, flags=re.I)
    s = POSTNOMINALS.sub("", s)
    s = re.sub(r"\s+", " ", s).strip(" ,.")
    if not s or NOT_PEOPLE.match(s):
        return None
    toks = s.split(" ")
    title = TITLES.get(toks[0].lower().rstrip("."))
    if not title:
        return None                               # group labels such as "WNWC-2021 Day 2 Faculty"
    toks = toks[1:]
    if not toks or NOT_PEOPLE.match(" ".join(toks)):
        return None
    return title, " ".join(toks)


def match_key(core):
    """Key for matching: first-name initial + surname, ignoring middle initials."""
    allt = core.split(" ")
    toks = [t for t in allt if not re.fullmatch(r"[A-Z]\.?|[A-Z][a-z]?\.", t)]
    if not toks:
        toks = allt
    sur = toks[-1].lower()
    if len(toks) == 1:
        first = allt[0] if len(allt) > 1 else ""
        return (first[0].lower() if first else "") + "|" + sur   # e.g. "A. Mejdoubi" vs "M. Mejdoubi"
    return toks[0][0].lower() + "|" + sur


def build(videos, lectures, alias_path):
    """videos: list of site rows; lectures: rows of naren1705_multi_lectures.csv (parents on the site only)."""
    aliases = {}
    try:
        with open(alias_path, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("Variant") and r.get("Canonical"):
                    aliases[r["Variant"].strip()] = r["Canonical"].strip()
    except FileNotFoundError:
        pass

    credits = []   # (raw name, role, video_id, lecture or None)
    ROLES = (("Name of the Speaker or Presenter", "Speaker"), ("Chair", "Chair"), ("Moderators", "Moderator"))
    lect_by_parent = collections.defaultdict(list)
    for L in lectures:
        lect_by_parent[L["Parent_Video_ID"]].append(L)
    for v in videos:
        for field, role in ROLES:
            for raw in split_people(v.get(field)):
                credits.append((raw, role, v["Video_ID"], None))
    for pid, ls in lect_by_parent.items():
        for L in ls:
            for field, role in ROLES:
                for raw in split_people(L.get(field)):
                    credits.append((raw, role, pid, L))

    # resolve each raw string to a cleaned (title, core)
    def resolve(raw):
        raw = aliases.get(raw, raw)
        c = clean(raw)
        if c and (c[0] + " " + c[1]).strip() in aliases:
            c = clean(aliases[(c[0] + " " + c[1]).strip()])
        return c

    resolved = [(resolve(r), role, vid, L, r) for r, role, vid, L in credits]
    resolved = [x for x in resolved if x[0]]

    # group by key; fold surname-only keys into a unique full-name key with that surname
    groups = collections.defaultdict(list)
    for (title, core), role, vid, L, raw in resolved:
        groups[match_key(core)].append((title, core, role, vid, L, raw))
    merges = []

    people = []
    for k, items in groups.items():
        cores = collections.Counter(x[1] for x in items)
        # display: the longest name variant (most complete), then the most used
        core = max(cores, key=lambda c: (len([t for t in c.split() if len(t.rstrip('.')) > 1]), cores[c], len(c)))
        titles = [x[0] for x in items if x[0]]
        title = max(titles, key=lambda t: TITLE_RANK.get(t, 0)) if titles else ""
        name = (title + " " + core).strip()
        surname = core.split(" ")[-1]
        seen, entries = set(), []
        for _t, _c, role, vid, L, raw in items:
            key = (role, vid, L["Lecture_Order"] if L else "")
            if key in seen:
                continue
            seen.add(key)
            e = {"r": role, "v": vid}
            if L:
                e.update({"t": L["Title"], "s": L["Start_Timestamp"], "u": L["URL"], "n": L["Lecture_Order"]})
            entries.append(e)
        # a speaker credit on a whole recording is dropped when the same person has a specific talk in it
        talk_parents = {e["v"] for e in entries if e["r"] == "Speaker" and "t" in e}
        entries = [e for e in entries if not (e["r"] == "Speaker" and "t" not in e and e["v"] in talk_parents)]
        # chair/moderator credits on sub-lectures repeat the parent's: keep one per video and role
        seen2, final = set(), []
        for e in entries:
            if e["r"] != "Speaker":
                kk = (e["r"], e["v"])
                if kk in seen2:
                    continue
                seen2.add(kk)
                e = {"r": e["r"], "v": e["v"]}
            final.append(e)
        variants = sorted({x[5] for x in items})
        people.append({"id": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
                       "name": name, "sort": surname.lower() + " " + core.lower(),
                       "variants": variants, "items": final})
    people.sort(key=lambda p: p["sort"])
    return people, merges
