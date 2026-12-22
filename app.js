/* Neurosurgery Research Listserv – Video Library
   Plain JavaScript, no dependencies. Data comes from data/videos.js (window.VIDEOS). */
(function () {
  "use strict";

  // ---------- field definitions ----------
  const FIELDS = [
    ["Date", "Date"],
    ["Title", "Title"],
    ["Name of the Speaker or Presenter", "Speaker / presenter"],
    ["Type of Video", "Type of video"],
    ["Recording of What", "Recording of / event"],
    ["Chair", "Chair"],
    ["Moderators", "Moderators"],
    ["Length", "Length"],
    ["URL", "URL"],
    ["Likes", "Likes"],
    ["Views", "Views"],
    ["Video_ID", "Video ID"],
    ["Source_Tab", "Source (channel tab)"],
    ["Duration_Seconds", "Duration (seconds)"],
    ["Over_1_Hour", "Over 1 hour"],
    ["Multi_Lecture_Video", "Multi-lecture video"],
    ["Extracted_Lectures", "Lectures in recording"],
    ["Age_Restricted_Recovered", "Age-restricted (recovered)"],
    ["Categories", "Categories"],
  ];
  const LABEL = Object.fromEntries(FIELDS);
  const NUMERIC = new Set(["Likes", "Views", "Duration_Seconds", "Extracted_Lectures"]);
  const PAGE = 50;

  // ---------- helpers ----------
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const norm = (s) => String(s ?? "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const fmtN = (n) => (n == null ? "–" : n.toLocaleString("en-GB"));
  const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const fmtDate = (v) => (v._d ? `${v._d.getDate()} ${MONTHS[v._d.getMonth()]} ${v._d.getFullYear()}` : v.Date);
  const fmtLen = (v) => (v.Length || "").replace(/^00:/, "").replace(/^0(\d:)/, "$1");
  const thumb = (v, q = "mqdefault") => `https://i.ytimg.com/vi/${encodeURIComponent(v.Video_ID)}/${q}.jpg`;

  function catColour(name) {
    let h = 0;
    for (const ch of name) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
    const hue = (h * 137.508) % 360;
    return { c: `hsl(${hue} 55% 42%)`, bg: `hsl(${hue} 60% 94%)`, fg: `hsl(${hue} 55% 25%)`, bd: `hsl(${hue} 45% 82%)` };
  }
  function chip(cat, extra = "", attrs = "") {
    const k = catColour(cat);
    return `<button type="button" class="chip ${extra}" data-cat="${esc(cat)}" style="--cbg:${k.bg};--cfg:${k.fg};--cbd:${k.bd}" ${attrs}>${esc(cat)}</button>`;
  }

  // ---------- data prep ----------
  const DATA = (window.VIDEOS || []).map((v, i) => {
    const [d, m, y] = (v.Date || "").split("/").map(Number);
    const _d = y ? new Date(y, m - 1, d) : null;
    const _cats = (v.Categories || "").split(";").map((s) => s.trim()).filter(Boolean);
    const _hay = norm(FIELDS.map(([k]) => v[k]).join(" \u0001 "));
    return { ...v, _i: i, _d, _t: _d ? _d.getTime() : 0, _y: y || null, _cats, _hay };
  });
  const byId = new Map(DATA.map((v) => [v.Video_ID, v]));
  const TALKS = window.TALKS || {};
  const PEOPLE = window.PEOPLE || [];
  // talks inside long recordings are searchable through their parent video
  DATA.forEach((v) => { (TALKS[v.Video_ID] || []).forEach((t) => (v._hay += " \u0001 " + norm(t.t + " " + t.sp))); });
  const personById = new Map(PEOPLE.map((p) => [p.id, p]));
  const personByVariant = new Map();
  PEOPLE.forEach((p) => p.variants.forEach((n) => personByVariant.set(n.trim(), p)));
  PEOPLE.forEach((p) => {
    p._n = { Speaker: 0, Chair: 0, Moderator: 0 };
    p.items.forEach((e) => p._n[e.r]++);
    p._total = p.items.length;
    p._hay = norm(p.name + " " + p.variants.join(" "));
    p._letter = (p.sort[0] || "#").toUpperCase();
  });
  function splitPeople(field) {
    let s = String(field || "").trim();
    const m = s.match(/^Multiple Speakers\s*\((.*)\)\s*$/i);
    if (m) s = m[1];
    return s.split(/;|\s&\s|\s\/\s/).map((x) => x.trim()).filter(Boolean);
  }
  function personLinks(field) {
    const parts = splitPeople(field);
    if (!parts.length) return esc(field);
    const linked = parts.map((raw) => {
      const p = personByVariant.get(raw);
      return p ? `<button class="link-btn" data-person="${esc(p.id)}" title="See all videos with ${esc(p.name)}">${esc(p.name)}</button>` : esc(raw);
    });
    return linked.join("; ");
  }
  const CATS = (() => {
    const m = new Map();
    DATA.forEach((v) => v._cats.forEach((c) => m.set(c, (m.get(c) || 0) + 1)));
    return [...m].map(([name, n]) => ({ name, n })).sort((a, b) => a.name.localeCompare(b.name));
  })();

  const SORTERS = {
    date: (a, b) => a._t - b._t,
    title: (a, b) => a.Title.localeCompare(b.Title),
    speaker: (a, b) => (a["Name of the Speaker or Presenter"] || "").localeCompare(b["Name of the Speaker or Presenter"] || ""),
    views: (a, b) => (a.Views || 0) - (b.Views || 0),
    len: (a, b) => (a.Duration_Seconds || 0) - (b.Duration_Seconds || 0),
  };

  // ---------- header stats ----------
  const totalViews = DATA.reduce((s, v) => s + (v.Views || 0), 0);
  const totalHours = Math.round(DATA.reduce((s, v) => s + (v.Duration_Seconds || 0), 0) / 3600);
  const years = DATA.map((v) => v._y).filter(Boolean);
  const yMin = Math.min(...years), yMax = Math.max(...years);
  $("#stats").textContent = `${DATA.length} videos · ${CATS.length} categories · ${fmtN(totalHours)} hours of content · ${fmtN(totalViews)} views · ${yMin}–${yMax}`;

  // ---------- tabs ----------
  let currentView = "index";
  function showView(name) {
    currentView = name;
    $$(".tab").forEach((t) => {
      const on = t.dataset.view === name;
      t.classList.toggle("active", on);
      t.setAttribute("aria-selected", on);
    });
    $$(".view").forEach((v) => (v.hidden = v.id !== "view-" + name));
  }
  $$(".tab").forEach((t) => t.addEventListener("click", () => {
    showView(t.dataset.view);
    if (t.dataset.view === "search") { runSearch(); setHash(searchHash()); }
    else if (t.dataset.view === "people") { openPerson(null); }
    else setHash(indexState.cat ? "cat=" + encodeURIComponent(indexState.cat) : "");
  }));

  // =====================================================
  //                       INDEX
  // =====================================================
  const indexState = { cat: null, sort: "alpha", filter: "" };

  function renderCatList() {
    const f = norm(indexState.filter);
    const list = [...CATS].filter((c) => norm(c.name).includes(f));
    if (indexState.sort === "count") list.sort((a, b) => b.n - a.n || a.name.localeCompare(b.name));
    $("#cat-list").innerHTML =
      `<li><button data-cat="" class="${indexState.cat ? "" : "active"}"><span>All categories</span><span class="count">${DATA.length}</span></button></li>` +
      list.map((c) => `<li><button data-cat="${esc(c.name)}" class="${c.name === indexState.cat ? "active" : ""}"><span><span class="dot" style="background:${catColour(c.name).c}"></span>${esc(c.name)}</span><span class="count">${c.n}</span></button></li>`).join("");
  }
  $("#cat-list").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-cat]");
    if (b) openCategory(b.dataset.cat || null);
  });
  $("#cat-sort").addEventListener("change", (e) => { indexState.sort = e.target.value; renderCatList(); renderOverview(); });
  $("#cat-filter").addEventListener("input", (e) => { indexState.filter = e.target.value; renderCatList(); renderOverview(); });

  function renderOverview() {
    const f = norm(indexState.filter);
    const list = [...CATS].filter((c) => norm(c.name).includes(f));
    if (indexState.sort === "count") list.sort((a, b) => b.n - a.n || a.name.localeCompare(b.name));
    $("#index-overview").innerHTML =
      `<p class="overview-intro muted">Choose a category to see its videos. A video can belong to more than one category, so the counts add up to more than ${DATA.length}.</p>` +
      `<div class="overview-grid">` +
      list.map((c) => {
        const top = DATA.filter((v) => v._cats.includes(c.name)).sort((a, b) => b._t - a._t).slice(0, 3);
        return `<button class="tile" data-cat="${esc(c.name)}" style="--c:${catColour(c.name).c}">
          <h3>${esc(c.name)}</h3><span class="count">${c.n} video${c.n === 1 ? "" : "s"}</span>
          <ul>${top.map((v) => `<li>${esc(v.Title)}</li>`).join("")}</ul></button>`;
      }).join("") + `</div>`;
  }
  $("#index-overview").addEventListener("click", (e) => {
    const t = e.target.closest(".tile");
    if (t) openCategory(t.dataset.cat);
  });

  let catContext = [];
  function openCategory(cat, push = true) {
    indexState.cat = cat || null;
    showView("index");
    renderCatList();
    $("#index-overview").hidden = !!cat;
    $("#index-category").hidden = !cat;
    if (cat) {
      $("#cat-title").innerHTML = `<span class="dot" style="background:${catColour(cat).c};width:13px;height:13px"></span>${esc(cat)}`;
      $("#cat-inner-search").value = "";
      renderCategoryVideos();
      // related categories (co-occurring)
      const co = new Map();
      DATA.filter((v) => v._cats.includes(cat)).forEach((v) => v._cats.forEach((c) => c !== cat && co.set(c, (co.get(c) || 0) + 1)));
      const rel = [...co].sort((a, b) => b[1] - a[1]).slice(0, 8);
      $("#cat-related").innerHTML = rel.length
        ? "Often combined with: " + rel.map(([c, n]) => chip(c, "", `data-combine="1" title="Show videos in both ${esc(cat)} AND ${esc(c)}"`).replace("</button>", `<span class="n">${n}</span></button>`)).join(" ")
        : "";
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
    if (push) setHash(cat ? "cat=" + encodeURIComponent(cat) : "");
  }
  $("#back-overview").addEventListener("click", () => openCategory(null));
  $("#cat-inner-search").addEventListener("input", renderCategoryVideos);
  $("#cat-inner-sort").addEventListener("change", renderCategoryVideos);
  $("#cat-to-search").addEventListener("click", () => {
    resetSearch(false);
    searchState.cats = new Set([indexState.cat]);
    goSearch();
  });
  $("#cat-related").addEventListener("click", (e) => {
    const b = e.target.closest(".chip");
    if (!b) return;
    resetSearch(false);
    searchState.cats = new Set([indexState.cat, b.dataset.cat]);
    searchState.catMode = "AND";
    goSearch();
  });

  function renderCategoryVideos() {
    const cat = indexState.cat;
    const q = $("#cat-inner-search").value;
    const matcher = buildTextMatcher(q);
    let list = DATA.filter((v) => v._cats.includes(cat) && matcher(v));
    const [key, dir] = $("#cat-inner-sort").value.split("-");
    list.sort((a, b) => (dir === "asc" ? 1 : -1) * SORTERS[key](a, b) || b._t - a._t);
    catContext = list;
    const terms = highlightTerms(q);
    $("#cat-videos").innerHTML = list.length
      ? list.map((v, i) => `<li class="vcard" tabindex="0" data-i="${i}">
          <div class="thumb"><img loading="lazy" src="${thumb(v)}" alt=""><span class="dur">${esc(fmtLen(v))}</span></div>
          <div><h3>${hl(v.Title, terms)}</h3>
            <div class="meta">${hl(v["Name of the Speaker or Presenter"], terms)} · ${esc(fmtDate(v))} · ${fmtN(v.Views)} views</div>
            <div class="meta">${hl(v["Recording of What"], terms)}</div>
            <div class="chips">${v._cats.map((c) => chip(c, c === cat ? "sel" : "")).join("")}</div></div></li>`).join("")
      : `<li class="empty">No videos match.</li>`;
  }
  $("#cat-videos").addEventListener("click", (e) => {
    const c = e.target.closest(".chip");
    if (c) { e.stopPropagation(); openCategory(c.dataset.cat); return; }
    const card = e.target.closest(".vcard");
    if (card) openProfile(catContext, +card.dataset.i);
  });
  $("#cat-videos").addEventListener("keydown", (e) => {
    const card = e.target.closest(".vcard");
    if (card && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); openProfile(catContext, +card.dataset.i); }
  });

  // =====================================================
  //                       PEOPLE
  // =====================================================
  const ROLE_LABEL = { Speaker: ["talk", "talks"], Chair: ["chaired", "chaired"], Moderator: ["moderated", "moderated"] };
  function roleSummary(p) {
    return ["Speaker", "Chair", "Moderator"].filter((r) => p._n[r]).map((r) => {
      const n = p._n[r], w = r === "Speaker" ? (n === 1 ? "talk" : "talks") : ROLE_LABEL[r][0];
      return `<span class="role-tag ${r}">${n} ${w}</span>`;
    }).join("");
  }
  const nSpeakers = PEOPLE.filter((p) => p._n.Speaker).length;
  $("#people-thanks").innerHTML = `With thanks to the <b>${PEOPLE.length}</b> colleagues who contributed to these meetings: <b>${nSpeakers}</b> speakers and lecturers, and the chairs and moderators who made the sessions possible. Select a name to see all of that person’s talks and sessions.`;
  const peopleState = { q: "", role: "", sort: "alpha", person: null };
  function renderPeople() {
    const q = norm(peopleState.q), role = peopleState.role;
    let list = PEOPLE.filter((p) => (!q || p._hay.includes(q)) && (!role || p._n[role]));
    if (peopleState.sort === "count") list = [...list].sort((a, b) => (role ? b._n[role] - a._n[role] : b._total - a._total) || a.sort.localeCompare(b.sort));
    const card = (p) => `<button class="pcard" data-person="${esc(p.id)}"><span class="nm">${esc(p.name)}</span><span class="rl">${roleSummary(p)}</span></button>`;
    const letters = [...new Set(list.map((p) => p._letter))];
    if (peopleState.sort === "alpha") {
      const groups = {};
      list.forEach((p) => (groups[p._letter] = groups[p._letter] || []).push(p));
      $("#people-grid").innerHTML = Object.keys(groups).sort().map((L) =>
        `<h3 class="letter-head" id="letter-${L}">${L}</h3><div class="people-grid">${groups[L].map(card).join("")}</div>`).join("") || `<p class="empty">No one matches.</p>`;
    } else {
      $("#people-grid").innerHTML = list.length ? `<div class="people-grid">${list.map(card).join("")}</div>` : `<p class="empty">No one matches.</p>`;
    }
    const all = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");
    $("#people-letters").innerHTML = peopleState.sort === "alpha"
      ? all.map((L) => `<button data-letter="${L}" ${letters.includes(L) ? "" : "disabled"}>${L}</button>`).join("") : "";
  }
  $("#people-q").addEventListener("input", (e) => { peopleState.q = e.target.value; renderPeople(); });
  $("#people-role").addEventListener("change", (e) => { peopleState.role = e.target.value; renderPeople(); });
  $("#people-sort").addEventListener("change", (e) => { peopleState.sort = e.target.value; renderPeople(); });
  $("#people-letters").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-letter]");
    if (b) document.getElementById("letter-" + b.dataset.letter)?.scrollIntoView({ behavior: "smooth" });
  });
  $("#people-grid").addEventListener("click", (e) => {
    const b = e.target.closest("[data-person]");
    if (b) openPerson(b.dataset.person);
  });

  let personContext = [];
  function openPerson(id, push = true) {
    const p = id ? personById.get(id) : null;
    peopleState.person = p ? p.id : null;
    showView("people");
    $("#people-list").hidden = !!p;
    $("#person-page").hidden = !p;
    if (!p) { renderPeople(); if (push) setHash("view=people"); return; }
    $("#person-name").textContent = p.name;
    const other = p.variants.filter((n) => n.replace(/\s*\(.*?\)/g, "").trim() !== p.name);
    $("#person-summary").innerHTML = roleSummary(p) + (other.length ? `<br><span class="ack">Also listed as: ${other.map(esc).join(" · ")}</span>` : "");
    personContext = [];
    const sections = [["Speaker", "Talks and lectures"], ["Chair", "Sessions chaired"], ["Moderator", "Sessions moderated"]];
    $("#person-sections").innerHTML = sections.map(([role, label]) => {
      const items = p.items.filter((e) => e.r === role && byId.has(e.v))
        .map((e) => ({ e, v: byId.get(e.v) }))
        .sort((a, b) => b.v._t - a.v._t || (+a.e.n || 0) - (+b.e.n || 0));
      if (!items.length) return "";
      return `<section class="psec"><h3>${label} <span class="count">(${items.length})</span></h3><ul class="plist">` +
        items.map(({ e, v }) => {
          personContext.push(v);
          const i = personContext.length - 1;
          const title = e.t ? esc(e.t) : esc(v.Title);
          const within = e.t ? `<div class="meta">Part of: ${esc(v.Title)}</div>` : "";
          const start = e.s ? ` · <a class="ts" href="${esc(e.u)}" target="_blank" rel="noopener" title="Open on YouTube at the start of this talk">▶ starts at ${esc(e.s)}</a>` : (e.u ? ` · <a class="ts" href="${esc(e.u)}" target="_blank" rel="noopener">▶ watch this part</a>` : "");
          return `<li class="pitem" tabindex="0" data-i="${i}">
            <div class="thumb"><img loading="lazy" src="${thumb(v)}" alt=""><span class="dur">${esc(fmtLen(v))}</span></div>
            <div><h4>${title}</h4>${within}
              <div class="meta">${esc(fmtDate(v))} · ${esc(v["Recording of What"])}${start}</div>
              <div class="chips">${v._cats.map((c) => chip(c)).join("")}</div></div></li>`;
        }).join("") + `</ul></section>`;
    }).join("");
    window.scrollTo({ top: 0, behavior: "smooth" });
    if (push) setHash("person=" + encodeURIComponent(p.id));
  }
  $("#person-back").addEventListener("click", () => openPerson(null));
  $("#person-sections").addEventListener("click", (e) => {
    if (e.target.closest("a")) return;
    const c = e.target.closest(".chip");
    if (c) { openCategory(c.dataset.cat); return; }
    const li = e.target.closest(".pitem");
    if (li) openProfile(personContext, +li.dataset.i);
  });
  $("#person-sections").addEventListener("keydown", (e) => {
    const li = e.target.closest(".pitem");
    if (li && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); openProfile(personContext, +li.dataset.i); }
  });

  // =====================================================
  //                       SEARCH
  // =====================================================
  const searchState = { q: "", cats: new Set(), catMode: "AND", conds: [], condMode: "AND", type: "", y1: "", y2: "", len: "", multi: false, sort: "date", dir: "desc", page: 0 };
  let results = [];

  // --- quick-search parser: AND by default, OR keyword, "phrases", -exclusions ---
  function tokenize(q) {
    const out = [];
    const re = /(-?)"([^"]*)"|(\S+)/g;
    let m;
    while ((m = re.exec(q))) {
      if (m[2] !== undefined) { if (m[2].trim()) out.push({ neg: !!m[1], t: norm(m[2].trim()) }); }
      else if (m[3] === "OR" || m[3] === "|") out.push("OR");
      else if (m[3] === "AND" || m[3] === "&") continue;
      else {
        const neg = m[3].startsWith("-") && m[3].length > 1;
        out.push({ neg, t: norm(neg ? m[3].slice(1) : m[3]) });
      }
    }
    return out;
  }
  function buildTextMatcher(q) {
    const toks = tokenize(q || "");
    if (!toks.length) return () => true;
    // groups of ORed terms, groups ANDed together
    const groups = [];
    let cur = null, pendingOr = false;
    for (const t of toks) {
      if (t === "OR") { pendingOr = true; continue; }
      if (pendingOr && cur && !t.neg) cur.push(t);
      else { cur = [t]; groups.push(cur); }
      pendingOr = false;
    }
    return (v) => groups.every((g) => g.some((t) => (t.neg ? !v._hay.includes(t.t) : v._hay.includes(t.t))));
  }
  function highlightTerms(q) {
    return tokenize(q || "").filter((t) => t !== "OR" && !t.neg && t.t.length > 1).map((t) => t.t);
  }
  function hl(text, terms) {
    text = String(text ?? "");
    if (!terms || !terms.length || !text) return esc(text);
    const n = norm(text);
    const marks = [];
    terms.forEach((t) => { let i = 0; while ((i = n.indexOf(t, i)) > -1) { marks.push([i, i + t.length]); i += t.length; } });
    if (!marks.length) return esc(text);
    marks.sort((a, b) => a[0] - b[0]);
    let out = "", pos = 0;
    for (const [s, e] of marks) {
      if (s < pos) continue;
      out += esc(text.slice(pos, s)) + "<mark>" + esc(text.slice(s, e)) + "</mark>";
      pos = e;
    }
    return out + esc(text.slice(pos));
  }

  // --- condition builder ---
  const OPS_TEXT = [["contains", "contains"], ["not", "does not contain"], ["equals", "is exactly"], ["starts", "starts with"], ["empty", "is empty"], ["notempty", "is not empty"]];
  const OPS_NUM = [["gt", ">"], ["gte", "≥"], ["lt", "<"], ["lte", "≤"], ["eq", "="]];
  const OPS_DATE = [["after", "on or after"], ["before", "on or before"], ["contains", "contains"]];
  function opsFor(field) { return NUMERIC.has(field) ? OPS_NUM : field === "Date" ? OPS_DATE : OPS_TEXT; }

  function renderConditions() {
    const box = $("#conditions");
    box.innerHTML = searchState.conds.map((c, i) => {
      const ops = opsFor(c.field);
      const ph = c.field === "Date" ? "dd/mm/yyyy" : NUMERIC.has(c.field) ? "number" : "text";
      const hideVal = c.op === "empty" || c.op === "notempty";
      return `<div class="cond" data-i="${i}">
        <span class="join">${i === 0 ? "" : searchState.condMode}</span>
        <select class="c-field" aria-label="Field">${["*"].concat(FIELDS.map((f) => f[0])).map((k) => `<option value="${esc(k)}" ${k === c.field ? "selected" : ""}>${k === "*" ? "Any field" : esc(LABEL[k])}</option>`).join("")}</select>
        <select class="c-op" aria-label="Operator">${ops.map(([k, l]) => `<option value="${k}" ${k === c.op ? "selected" : ""}>${l}</option>`).join("")}</select>
        <input type="text" class="c-val" placeholder="${ph}" value="${esc(c.val)}" ${hideVal ? "hidden" : ""} aria-label="Value" list="${c.field === "Categories" ? "dl-cats" : c.field === "Type of Video" ? "dl-types" : ""}">
        <button class="rm" title="Remove condition" aria-label="Remove condition">×</button></div>`;
    }).join("");
  }
  // datalists for helpful autocompletion
  document.body.insertAdjacentHTML("beforeend",
    `<datalist id="dl-cats">${CATS.map((c) => `<option value="${esc(c.name)}">`).join("")}</datalist>` +
    `<datalist id="dl-types">${[...new Set(DATA.map((v) => v["Type of Video"]))].sort().map((t) => `<option value="${esc(t)}">`).join("")}</datalist>`);

  $("#add-cond").addEventListener("click", () => {
    searchState.conds.push({ field: "*", op: "contains", val: "" });
    renderConditions();
    $$("#conditions .c-val").pop()?.focus();
  });
  $("#conditions").addEventListener("input", (e) => {
    const row = e.target.closest(".cond"); if (!row) return;
    const c = searchState.conds[+row.dataset.i];
    if (e.target.classList.contains("c-val")) { c.val = e.target.value; update(); }
  });
  $("#conditions").addEventListener("change", (e) => {
    const row = e.target.closest(".cond"); if (!row) return;
    const c = searchState.conds[+row.dataset.i];
    if (e.target.classList.contains("c-field")) {
      c.field = e.target.value;
      if (!opsFor(c.field).some(([k]) => k === c.op)) c.op = opsFor(c.field)[0][0];
      renderConditions();
    } else if (e.target.classList.contains("c-op")) { c.op = e.target.value; renderConditions(); }
    update();
  });
  $("#conditions").addEventListener("click", (e) => {
    if (!e.target.classList.contains("rm")) return;
    searchState.conds.splice(+e.target.closest(".cond").dataset.i, 1);
    renderConditions(); update();
  });

  function parseDMY(s) {
    const m = String(s).trim().match(/^(\d{1,2})[\/.-](\d{1,2})[\/.-](\d{4})$/);
    if (m) return new Date(+m[3], +m[2] - 1, +m[1]).getTime();
    const y = String(s).trim().match(/^(\d{4})$/);
    return y ? new Date(+y[1], 0, 1).getTime() : NaN;
  }
  function condMatch(v, c) {
    const val = (c.val || "").trim();
    if (!val && !["empty", "notempty"].includes(c.op)) return null; // incomplete -> ignored
    const raw = c.field === "*" ? null : v[c.field];
    const hay = c.field === "*" ? v._hay : norm(raw);
    const nv = norm(val);
    if (NUMERIC.has(c.field)) {
      const x = raw ?? 0, y = Number(val);
      if (isNaN(y)) return null;
      return { gt: x > y, gte: x >= y, lt: x < y, lte: x <= y, eq: x === y }[c.op];
    }
    if (c.field === "Date" && (c.op === "after" || c.op === "before")) {
      const t = parseDMY(val); if (isNaN(t)) return null;
      return c.op === "after" ? v._t >= t : v._t <= t;
    }
    if (c.field === "Categories" && c.op === "equals") return v._cats.some((k) => norm(k) === nv);
    switch (c.op) {
      case "contains": return hay.includes(nv);
      case "not": return !hay.includes(nv);
      case "equals": return c.field === "*" ? FIELDS.some(([k]) => norm(v[k]) === nv) : hay === nv;
      case "starts": return c.field === "*" ? FIELDS.some(([k]) => norm(v[k]).startsWith(nv)) : hay.startsWith(nv);
      case "empty": return c.field === "*" ? false : !String(raw ?? "").trim();
      case "notempty": return c.field === "*" ? true : !!String(raw ?? "").trim();
    }
    return null;
  }

  // --- category chips ---
  function renderCatChips() {
    $("#cat-chips").innerHTML = CATS.map((c) => chip(c.name, searchState.cats.has(c.name) ? "sel" : "", `aria-pressed="${searchState.cats.has(c.name)}"`).replace("</button>", `<span class="n">${c.n}</span></button>`)).join("");
  }
  $("#cat-chips").addEventListener("click", (e) => {
    const b = e.target.closest(".chip"); if (!b) return;
    const c = b.dataset.cat;
    searchState.cats.has(c) ? searchState.cats.delete(c) : searchState.cats.add(c);
    renderCatChips(); update();
  });
  $("#clear-cats").addEventListener("click", () => { searchState.cats.clear(); renderCatChips(); update(); });
  $$('input[name="catmode"]').forEach((r) => r.addEventListener("change", (e) => { searchState.catMode = e.target.value; update(); }));
  $$('input[name="condmode"]').forEach((r) => r.addEventListener("change", (e) => { searchState.condMode = e.target.value; renderConditions(); update(); }));

  // --- simple filters ---
  const types = [...new Set(DATA.map((v) => v["Type of Video"]).filter(Boolean))].sort();
  $("#f-type").insertAdjacentHTML("beforeend", types.map((t) => `<option>${esc(t)}</option>`).join(""));
  const yrs = []; for (let y = yMin; y <= yMax; y++) yrs.push(y);
  $("#f-y1").innerHTML = `<option value="">Any</option>` + yrs.map((y) => `<option>${y}</option>`).join("");
  $("#f-y2").innerHTML = `<option value="">Any</option>` + yrs.map((y) => `<option>${y}</option>`).join("");
  [["#f-type", "type"], ["#f-y1", "y1"], ["#f-y2", "y2"], ["#f-len", "len"]].forEach(([sel, k]) =>
    $(sel).addEventListener("change", (e) => { searchState[k] = e.target.value; update(); }));
  $("#f-multi").addEventListener("change", (e) => { searchState.multi = e.target.checked; update(); });
  let qTimer;
  $("#q").addEventListener("input", (e) => { searchState.q = e.target.value; clearTimeout(qTimer); qTimer = setTimeout(update, 120); });

  function resetSearch(render = true) {
    Object.assign(searchState, { q: "", cats: new Set(), catMode: "AND", conds: [], condMode: "AND", type: "", y1: "", y2: "", len: "", multi: false, page: 0 });
    if (render) { syncSearchUI(); update(); }
  }
  $("#reset-all").addEventListener("click", () => resetSearch());

  function syncSearchUI() {
    $("#q").value = searchState.q;
    $(`input[name="catmode"][value="${searchState.catMode}"]`).checked = true;
    $(`input[name="condmode"][value="${searchState.condMode}"]`).checked = true;
    $("#f-type").value = searchState.type; $("#f-y1").value = searchState.y1; $("#f-y2").value = searchState.y2;
    $("#f-len").value = searchState.len; $("#f-multi").checked = searchState.multi;
    if (searchState.conds.length) $("#adv").open = true;
    renderCatChips(); renderConditions();
  }

  function goSearch() { showView("search"); syncSearchUI(); update(); window.scrollTo({ top: 0 }); }

  // --- run ---
  function runSearch() {
    const s = searchState;
    const text = buildTextMatcher(s.q);
    const cats = [...s.cats];
    const conds = s.conds;
    results = DATA.filter((v) => {
      if (!text(v)) return false;
      if (cats.length) {
        const ok = s.catMode === "AND" ? cats.every((c) => v._cats.includes(c)) : cats.some((c) => v._cats.includes(c));
        if (!ok) return false;
      }
      if (conds.length) {
        const r = conds.map((c) => condMatch(v, c)).filter((x) => x !== null);
        if (r.length && !(s.condMode === "AND" ? r.every(Boolean) : r.some(Boolean))) return false;
      }
      if (s.type && v["Type of Video"] !== s.type) return false;
      if (s.y1 && (v._y || 0) < +s.y1) return false;
      if (s.y2 && (v._y || 9999) > +s.y2) return false;
      const d = v.Duration_Seconds || 0;
      if (s.len === "short" && d >= 600) return false;
      if (s.len === "mid" && (d < 600 || d > 3600)) return false;
      if (s.len === "long" && d <= 3600) return false;
      if (s.multi && !/^yes/i.test(v.Multi_Lecture_Video || "")) return false;
      return true;
    });
    const dir = s.dir === "asc" ? 1 : -1;
    results.sort((a, b) => dir * SORTERS[s.sort](a, b) || b._t - a._t);
    renderResults();
  }
  function update() { searchState.page = 0; runSearch(); setHash(searchHash(), true); }

  function renderResults() {
    const s = searchState;
    const terms = highlightTerms(s.q).concat(s.conds.filter((c) => c.op === "contains" && c.val.trim().length > 1).map((c) => norm(c.val.trim())));
    const start = s.page * PAGE, pageRows = results.slice(start, start + PAGE);
    $("#result-count").textContent = `${results.length} of ${DATA.length} videos`;
    const parts = [];
    if (s.cats.size) parts.push(`categories: ${[...s.cats].join(s.catMode === "AND" ? " AND " : " OR ")}`);
    if (s.conds.some((c) => c.val || c.op.includes("empty"))) parts.push(`${s.conds.length} field condition${s.conds.length > 1 ? "s" : ""} (${s.condMode})`);
    $("#active-summary").textContent = parts.join(" · ");
    $$("#results th[data-sort]").forEach((th) => {
      th.classList.toggle("sorted", th.dataset.sort === s.sort);
      th.classList.toggle("asc", th.dataset.sort === s.sort && s.dir === "asc");
    });
    $("#results tbody").innerHTML = pageRows.length
      ? pageRows.map((v, i) => `<tr tabindex="0" data-i="${start + i}">
          <td class="date">${esc(fmtDate(v))}</td>
          <td class="title">${hl(v.Title, terms)}</td>
          <td>${hl(v["Name of the Speaker or Presenter"], terms)}</td>
          <td><div class="chips">${v._cats.map((c) => chip(c, s.cats.has(c) ? "sel" : "")).join("")}</div></td>
          <td class="num">${esc(fmtLen(v))}</td>
          <td class="num">${fmtN(v.Views)}</td></tr>`).join("")
      : `<tr><td colspan="6" class="empty">No videos match these criteria. Try OR instead of AND, or remove a filter.</td></tr>`;
    const pages = Math.ceil(results.length / PAGE);
    $("#pager").innerHTML = pages > 1
      ? `<button class="link-btn" data-p="${s.page - 1}" ${s.page === 0 ? "disabled" : ""}>← Previous</button>
         <span class="muted">Page ${s.page + 1} of ${pages}</span>
         <button class="link-btn" data-p="${s.page + 1}" ${s.page >= pages - 1 ? "disabled" : ""}>Next →</button>`
      : "";
  }
  $("#pager").addEventListener("click", (e) => {
    const b = e.target.closest("button[data-p]"); if (!b || b.disabled) return;
    searchState.page = +b.dataset.p; renderResults(); $("#results").scrollIntoView({ behavior: "smooth" });
  });
  $("#results thead").addEventListener("click", (e) => {
    const th = e.target.closest("th[data-sort]"); if (!th) return;
    const k = th.dataset.sort;
    if (searchState.sort === k) searchState.dir = searchState.dir === "asc" ? "desc" : "asc";
    else { searchState.sort = k; searchState.dir = k === "title" || k === "speaker" ? "asc" : "desc"; }
    runSearch();
  });
  $("#results tbody").addEventListener("click", (e) => {
    const c = e.target.closest(".chip");
    if (c) { e.stopPropagation(); const k = c.dataset.cat; searchState.cats.has(k) ? searchState.cats.delete(k) : searchState.cats.add(k); renderCatChips(); update(); return; }
    const tr = e.target.closest("tr[data-i]"); if (tr) openProfile(results, +tr.dataset.i);
  });
  $("#results tbody").addEventListener("keydown", (e) => {
    const tr = e.target.closest("tr[data-i]");
    if (tr && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); openProfile(results, +tr.dataset.i); }
  });

  // --- export & share ---
  $("#export-csv").addEventListener("click", () => {
    const cols = FIELDS.map((f) => f[0]);
    const q = (x) => { x = String(x ?? ""); return /[",\n]/.test(x) ? `"${x.replace(/"/g, '""')}"` : x; };
    const csv = "\ufeff" + [cols.join(","), ...results.map((v) => cols.map((k) => q(v[k])).join(","))].join("\r\n");
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    a.download = "listserv_videos_search.csv";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  });
  $("#copy-link").addEventListener("click", async (e) => {
    const url = location.href;
    try { await navigator.clipboard.writeText(url); e.target.textContent = "Link copied ✓"; }
    catch { prompt("Copy this link:", url); }
    setTimeout(() => (e.target.textContent = "Copy link to search"), 1800);
  });

  // =====================================================
  //                       PROFILE
  // =====================================================
  let pList = [], pIdx = 0, lastFocus = null;
  function openProfile(list, i, push = true) {
    pList = list; pIdx = i;
    const v = list[i]; if (!v) return;
    if ($("#profile").hidden) lastFocus = document.activeElement;
    $("#profile").hidden = false;
    document.body.style.overflow = "hidden";
    $("#p-title").textContent = v.Title;
    $("#p-cats").innerHTML = v._cats.map((c) => chip(c)).join("");
    $("#p-url").href = v.URL;
    $("#p-player").innerHTML = `<img src="${thumb(v, "hqdefault")}" alt="Thumbnail: ${esc(v.Title)}">
      <button class="play" aria-label="Play video here">▶</button>
      <div class="note">Plays here; if the video is age-restricted or embedding is off, use “Watch on YouTube”.</div>`;
    $("#p-fields").innerHTML = FIELDS.filter(([k]) => k !== "Title" && k !== "Categories").map(([k, label]) => {
      let val = v[k];
      if (val == null || val === "") return "";
      if (k === "URL") val = `<a href="${esc(v.URL)}" target="_blank" rel="noopener">${esc(v.URL)}</a>`;
      else if (k === "Date") val = `${esc(fmtDate(v))} <span class="muted">(${esc(v.Date)})</span>`;
      else if (NUMERIC.has(k)) val = fmtN(val);
      else if (k === "Name of the Speaker or Presenter" || k === "Chair" || k === "Moderators")
        val = personLinks(val);
      else if (k === "Recording of What")
        val = `<button class="link-btn" data-find="${esc(k)}" data-val="${esc(val)}" title="Find other videos with this ${esc(label.toLowerCase())}">${esc(val)}</button>`;
      else val = esc(val);
      return `<dt>${esc(label)}</dt><dd>${val}</dd>`;
    }).join("");
    const tk = TALKS[v.Video_ID] || [];
    $("#p-talks").innerHTML = tk.length
      ? `<h3>Talks in this recording (${tk.length})</h3><ul class="talks">` + tk.map((t) => {
          const pp = personByVariant.get(t.sp);
          const sp = pp ? `<button class="link-btn" data-person="${esc(pp.id)}">${esc(pp.name)}</button>` : esc(t.sp);
          return `<li><a class="ts" href="${esc(t.u)}" target="_blank" rel="noopener" title="Open this talk on YouTube">▶ ${esc(t.s || "Part " + t.n)}</a><div>${esc(t.t)}<div class="sp">${sp}</div></div></li>`;
        }).join("") + `</ul>`
      : "";
    $("#p-pos").textContent = list.length > 1 ? `${i + 1} of ${list.length}` : "";
    $("#p-prev").disabled = i === 0;
    $("#p-next").disabled = i >= list.length - 1;
    $("#p-close").focus();
    if (push) setHash("v=" + encodeURIComponent(v.Video_ID), true, true);
  }
  function closeProfile() {
    $("#profile").hidden = true;
    $("#p-player").innerHTML = "";
    document.body.style.overflow = "";
    setHash(currentView === "search" ? searchHash()
      : currentView === "people" ? (peopleState.person ? "person=" + encodeURIComponent(peopleState.person) : "view=people")
      : indexState.cat ? "cat=" + encodeURIComponent(indexState.cat) : "", true);
    lastFocus?.focus?.();
  }
  $("#p-close").addEventListener("click", closeProfile);
  $("#profile").addEventListener("click", (e) => { if (e.target.id === "profile") closeProfile(); });
  $("#p-prev").addEventListener("click", () => pIdx > 0 && openProfile(pList, pIdx - 1));
  $("#p-next").addEventListener("click", () => pIdx < pList.length - 1 && openProfile(pList, pIdx + 1));
  $("#p-player").addEventListener("click", (e) => {
    if (!e.target.closest(".play")) return;
    const v = pList[pIdx];
    $("#p-player").innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(v.Video_ID)}?autoplay=1&rel=0" title="${esc(v.Title)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe>`;
  });
  $("#p-cats").addEventListener("click", (e) => {
    const c = e.target.closest(".chip"); if (!c) return;
    $("#profile").hidden = true; $("#p-player").innerHTML = ""; document.body.style.overflow = "";
    openCategory(c.dataset.cat);
  });
  function profileToPerson(e) {
    const b = e.target.closest("[data-person]"); if (!b) return false;
    $("#profile").hidden = true; $("#p-player").innerHTML = ""; document.body.style.overflow = "";
    openPerson(b.dataset.person);
    return true;
  }
  $("#p-talks").addEventListener("click", profileToPerson);
  $("#p-fields").addEventListener("click", (e) => {
    if (profileToPerson(e)) return;
    const b = e.target.closest("[data-find]"); if (!b) return;
    $("#profile").hidden = true; $("#p-player").innerHTML = ""; document.body.style.overflow = "";
    resetSearch(false);
    searchState.conds = [{ field: b.dataset.find, op: "equals", val: b.dataset.val }];
    goSearch();
  });
  document.addEventListener("keydown", (e) => {
    if ($("#profile").hidden) return;
    if (e.key === "Escape") closeProfile();
    else if (e.key === "ArrowLeft" && e.target.tagName !== "INPUT") $("#p-prev").click();
    else if (e.key === "ArrowRight" && e.target.tagName !== "INPUT") $("#p-next").click();
    else if (e.key === "Tab") { // keep focus inside the dialog
      const f = $$("#profile button:not([disabled]), #profile a[href], #profile iframe");
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });

  // =====================================================
  //               URL hash (shareable links)
  // =====================================================
  function searchHash() {
    const s = searchState, p = new URLSearchParams();
    p.set("view", "search");
    if (s.q) p.set("q", s.q);
    if (s.cats.size) { p.set("cats", [...s.cats].join("|")); p.set("cm", s.catMode); }
    const conds = s.conds.filter((c) => c.val || c.op.includes("empty"));
    if (conds.length) { p.set("cond", JSON.stringify(conds.map((c) => [c.field, c.op, c.val]))); p.set("xm", s.condMode); }
    ["type", "y1", "y2", "len"].forEach((k) => s[k] && p.set(k, s[k]));
    if (s.multi) p.set("multi", "1");
    return p.toString();
  }
  let hashLock = false;
  function setHash(h, replace = false) {
    const target = h ? "#" + h : location.pathname + location.search;
    if (("#" + h) === location.hash || (!h && !location.hash)) return;
    hashLock = true;
    (replace ? history.replaceState : history.pushState).call(history, null, "", target);
    setTimeout(() => (hashLock = false), 0);
  }
  function readHash() {
    const p = new URLSearchParams(location.hash.slice(1));
    if (p.get("view") === "search") {
      resetSearch(false);
      const s = searchState;
      s.q = p.get("q") || "";
      if (p.get("cats")) s.cats = new Set(p.get("cats").split("|").filter((c) => CATS.some((k) => k.name === c)));
      s.catMode = p.get("cm") === "OR" ? "OR" : "AND";
      try { s.conds = JSON.parse(p.get("cond") || "[]").map(([field, op, val]) => ({ field, op, val })); } catch { s.conds = []; }
      s.condMode = p.get("xm") === "OR" ? "OR" : "AND";
      ["type", "y1", "y2", "len"].forEach((k) => (s[k] = p.get(k) || ""));
      s.multi = p.get("multi") === "1";
      showView("search"); syncSearchUI(); runSearch();
    } else if (p.get("person") || p.get("view") === "people") {
      openPerson(p.get("person"), false);
    } else if (p.get("cat")) {
      openCategory(p.get("cat"), false);
    } else if (!p.get("v")) {
      openCategory(null, false);
    }
    if (p.get("v")) {
      const v = byId.get(p.get("v"));
      if (v) openProfile([v], 0, false);
    } else if (!$("#profile").hidden) {
      $("#profile").hidden = true; $("#p-player").innerHTML = ""; document.body.style.overflow = "";
    }
  }
  window.addEventListener("hashchange", () => { if (!hashLock) readHash(); });
  window.addEventListener("popstate", () => { if (!hashLock) readHash(); });

  // ---------- init ----------
  renderCatList();
  renderOverview();
  renderCatChips();
  renderConditions();
  readHash();
})();
