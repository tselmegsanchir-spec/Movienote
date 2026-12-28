#!/usr/bin/env python3
"""Static site builder for Drama & Movie Log.

Reads every data/shows/*.md file and writes:
  - index.html            (home page: search, filters, grouped by status)
  - shows/<slug>.html     (one detail page per entry)

Usage:  python3 build.py
No third-party packages are required.

Besides building, it prints "OPEN QUESTIONS": facts the owner still has to
supply (start date, finish date, rating, Mongolian review). Ask the owner
about them; never invent them.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "shows"
OUT_SHOWS = ROOT / "shows"

TYPES = ["K-drama", "C-drama", "J-drama", "TV series", "Movie"]
STATUSES = ["watching", "finished", "planned", "upcoming", "dropped"]
STATUS_LABEL = {
    "watching": "Watching",
    "finished": "Finished",
    "planned": "Plan to watch",
    "upcoming": "Upcoming",
    "dropped": "Dropped",
}
MOTIFS = ["rain", "medical", "food", "gear", "moon", "stars", "flame", "heart"]
REQUIRED = ["title", "type", "year", "status"]
LIST_FIELDS = ["genres", "cast", "tags", "needs_check"]
MN_HEADING = "Миний сэтгэгдэл"
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PARTIAL = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")  # 2022, 2022-03 or 2022-03-14


def esc(value):
    return html.escape(str(value), quote=True)


# ---------------------------------------------------------------- parsing
def parse_entry(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not match:
        raise ValueError(f"{path.name}: missing front matter block (--- ... ---)")
    meta = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"{path.name}: bad front matter line: {line!r}")
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip()
    for key in REQUIRED:
        if not meta.get(key):
            raise ValueError(f"{path.name}: required field '{key}' is empty")
    if meta["type"] not in TYPES:
        raise ValueError(f"{path.name}: type must be one of {TYPES}")
    if meta["status"] not in STATUSES:
        raise ValueError(f"{path.name}: status must be one of {STATUSES}")
    motif = meta.get("motif") or "stars"
    if motif not in MOTIFS:
        raise ValueError(f"{path.name}: motif must be one of {MOTIFS}")
    meta["motif"] = motif
    for key in ("started", "finished"):
        if meta.get(key) and not PARTIAL.match(meta[key]):
            raise ValueError(f"{path.name}: {key} must look like 2026-11-14, 2026-11 or 2026")
    if meta.get("started") and meta.get("finished") and meta["finished"] < meta["started"][:len(meta["finished"])]:
        raise ValueError(f"{path.name}: finished is earlier than started")
    if meta.get("rating"):
        rating = float(meta["rating"])
        if not 0 <= rating <= 10:
            raise ValueError(f"{path.name}: rating must be between 0 and 10")
        meta["rating"] = rating
    else:
        meta["rating"] = None
    if meta["status"] in ("upcoming", "planned") and meta["rating"] is not None:
        raise ValueError(f"{path.name}: an {meta['status']} title cannot have a rating yet")
    for key in LIST_FIELDS:
        meta[key] = [v.strip() for v in meta.get(key, "").split(",") if v.strip()]
    meta["slug"] = path.stem
    meta["body"] = match.group(2).strip()
    return meta


def open_questions(e):
    """Facts only the owner knows. Returned as short strings."""
    out = []
    if e["status"] == "watching" and not e.get("started"):
        out.append("start date")
    if e["status"] == "finished":
        if not e.get("started"):
            out.append("start date")
        if not e.get("finished"):
            out.append("finish date")
        if e["rating"] is None:
            out.append("rating")
        if f"## {MN_HEADING}" not in e["body"]:
            out.append("Mongolian review")
        elif "## My review (English)" not in e["body"]:
            out.append("English translation of the review")
    if e["status"] == "dropped" and not e.get("finished"):
        out.append("date dropped")
    return out


def date_text(e):
    if e["status"] == "upcoming":
        return f"Premieres {e['premiere']}" if e.get("premiere") else "Premiere date TBA"
    if e.get("started") and e.get("started") == e.get("finished") and e["status"] == "finished":
        return f"Watched {e['started']}"
    parts = []
    if e.get("started"):
        parts.append(f"Started {e['started']}")
    if e.get("finished"):
        label = "Dropped" if e["status"] == "dropped" else "Finished"
        parts.append(f"{label} {e['finished']}")
    return " / ".join(parts)


def premiere_sort(e):
    p = e.get("premiere", "")
    if ISO.match(p):
        return p
    return f"{e['year']}-12-31"


# -------------------------------------------------------------- rendering
def render_body(body):
    """Very small Markdown subset: '## ' headings, '- ' bullets, paragraphs."""
    out, bullets, para = [], [], []
    lang = ""

    def flush():
        nonlocal bullets, para
        if bullets:
            out.append("<ul>" + "".join(f"<li{lang}>{esc(b)}</li>" for b in bullets) + "</ul>")
            bullets = []
        if para:
            out.append(f"<p{lang}>" + esc(" ".join(para)) + "</p>")
            para = []

    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("## "):
            flush()
            heading = stripped[3:]
            lang = ' lang="mn"' if heading == MN_HEADING else ""
            cls = ' class="mn-heading"' if lang else ""
            out.append(f"<h2{cls}>{esc(heading)}</h2>")
        elif stripped.startswith("- "):
            if para:
                flush()
            bullets.append(stripped[2:])
        elif not stripped:
            flush()
        else:
            if bullets:
                flush()
            para.append(stripped)
    flush()
    return "\n".join(out)


def rating_text(e):
    if e["rating"] is not None:
        return f"{e['rating']:g}/10"
    return "Not rated yet" if e["status"] in ("watching", "finished", "dropped") else ""


def sparkle(x, y, s, opacity=0.9):
    return (
        f'<path transform="translate({x} {y}) scale({s})" opacity="{opacity}" fill="#fff" '
        'd="M0,-10 L2.5,-2.5 L10,0 L2.5,2.5 L0,10 L-2.5,2.5 L-10,0 L-2.5,-2.5Z"/>'
    )


MOTIF_SVG = {
    "rain": (
        '<circle cx="100" cy="112" r="26" fill="#fff3bd"/>'
        '<g stroke="#fff" stroke-width="3" stroke-linecap="round" opacity="0.9">'
        '<path d="M62 150l-6 16M84 156l-6 16M106 150l-6 16M128 156l-6 16M150 150l-6 16"/></g>'
    ),
    "medical": (
        '<rect x="82" y="78" width="36" height="104" rx="8" fill="#fff" opacity="0.92"/>'
        '<rect x="48" y="112" width="104" height="36" rx="8" fill="#fff" opacity="0.92"/>'
    ),
    "food": (
        '<circle cx="100" cy="130" r="46" fill="none" stroke="#fff" stroke-width="4"/>'
        '<circle cx="100" cy="130" r="30" fill="#fff" opacity="0.35"/>'
        '<path d="M34 96v70M26 96v22M42 96v22" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
        '<path d="M166 96v70M166 96c-10 8-10 30 0 36" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round"/>'
    ),
    "gear": (
        '<circle cx="100" cy="130" r="36" fill="none" stroke="#fff" stroke-width="16" stroke-dasharray="9 7" opacity="0.92"/>'
        '<circle cx="100" cy="130" r="28" fill="none" stroke="#fff" stroke-width="5"/>'
        '<circle cx="100" cy="130" r="9" fill="#fff"/>'
    ),
    "moon": '<path d="M122 84a46 46 0 1 0 0 92a36 36 0 1 1 0-92z" fill="#fff6d6"/>',
    "stars": sparkle(100, 124, 5) + sparkle(56, 92, 2.2) + sparkle(146, 160, 3),
    "flame": (
        '<path d="M100 78c8 24 34 34 34 66a34 34 0 0 1-68 0c0-18 10-26 16-38c4 10 8 14 12 14c-4-14-2-28 6-42z" fill="#fff4dc" opacity="0.95"/>'
    ),
    "heart": (
        '<path d="M100 172C58 142 52 110 72 96c12-8 24-2 28 10c4-12 16-18 28-10c20 14 14 46-28 76z" fill="#fff" opacity="0.92"/>'
    ),
}


def cover_svg(e):
    """Original generated illustration. Never a copy of an official poster."""
    seed = sum(ord(c) * (i + 1) for i, c in enumerate(e["slug"]))
    base = {"K-drama": 14, "C-drama": 150, "J-drama": 222, "TV series": 200, "Movie": 42}[e["type"]]
    hue = (base + seed % 36 - 18) % 360
    hue2 = (hue + 38) % 360
    gid = "g" + re.sub(r"[^a-z0-9]", "", e["slug"])
    cx1, cx2, cx3 = 30 + seed % 40, 120 + seed % 50, 70 + seed % 60
    clouds = "".join(
        f'<g fill="#fff" opacity="{op}"><ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}"/>'
        f'<ellipse cx="{x + rx * 0.6:.0f}" cy="{y + 4}" rx="{rx * 0.7:.0f}" ry="{ry * 0.8:.0f}"/></g>'
        for x, y, rx, ry, op in [
            (cx1, 48, 30, 10, 0.75),
            (cx2, 80, 36, 11, 0.6),
            (cx3, 214, 40, 12, 0.5),
        ]
    )
    sparks = sparkle(30 + seed % 30, 150 + seed % 40, 1.4, 0.8) + sparkle(168, 40 + seed % 30, 1.8, 0.85)
    return (
        f'<svg class="cover-svg" viewBox="0 0 200 280" xmlns="http://www.w3.org/2000/svg" role="img" '
        f'aria-label="Illustrated cover for {esc(e["title"])}">'
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="hsl({hue2} 70% 78%)"/>'
        f'<stop offset="0.65" stop-color="hsl({hue} 62% 66%)"/>'
        f'<stop offset="1" stop-color="hsl({hue} 50% 52%)"/></linearGradient></defs>'
        f'<rect width="200" height="280" fill="url(#{gid})"/>'
        f"{clouds}{sparks}{MOTIF_SVG[e['motif']]}"
        f'<path d="M0 280V236Q55 208 110 236T200 226V280Z" fill="hsl({hue} 38% 38%)" opacity="0.85"/>'
        f'<path d="M0 280V254Q70 232 130 254T200 248V280Z" fill="hsl({hue} 36% 28%)" opacity="0.9"/>'
        "</svg>"
    )


def cover_html(e, depth):
    """Use an image the owner saved as assets/covers/<slug>.jpg|png|webp,
    otherwise fall back to the generated illustration."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        name = f"{e['slug']}.{ext}"
        if (ROOT / "assets" / "covers" / name).exists():
            return (
                f'<img class="cover-img" src="{"../" * depth}assets/covers/{name}" '
                f'alt="Cover of {esc(e["title"])}" loading="lazy">'
            )
    return cover_svg(e)


def page(title, body_html, depth=0, script=""):
    prefix = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
<div class="sheet">
{body_html}
<footer class="site-footer">
<p>Personal watch log. Ratings and reviews are my own. Cast and episode details come from public sources and may contain mistakes. Covers are original illustrations unless a poster image is shown; posters belong to their respective owners.</p>
</footer>
</div>
{script}
</body>
</html>
"""


def build_detail(e):
    rows = [
        ("Original title", e.get("original_title", "")),
        ("Type", e["type"]),
        ("Year", e["year"]),
        ("Country", e.get("country", "")),
        ("Broadcaster", e.get("network", "")),
        ("Where to watch", e.get("platform", "")),
        ("Episodes", e.get("episodes", "")),
        ("Director", e.get("director", "")),
        ("Premiere", e.get("premiere", "")),
        ("Started", e.get("started", "")),
        ("Finished", e.get("finished", "")),
        ("Related", e.get("related", "")),
    ]
    meta_rows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" for k, v in rows if v)
    url = e.get("source_url", "")
    if url.startswith("https://"):
        host = re.sub(r"^https://(www\.)?", "", url).split("/")[0]
        meta_rows += (
            f'<tr><th>More info</th><td><a href="{esc(url)}" target="_blank" '
            f'rel="noopener noreferrer">{esc(host)}</a></td></tr>'
        )
    cast = ", ".join(e["cast"]) or "-"
    chips = "".join(f'<span class="chip">{esc(g)}</span>' for g in e["genres"] + e["tags"])
    warn = ""
    if e["needs_check"]:
        warn = f'<p class="check">To verify: {esc(", ".join(e["needs_check"]))}</p>'
    score = rating_text(e)
    score_html = f'<span class="score">{esc(score)}</span>' if score else ""
    body = f"""<header class="site-header slim">
<a class="back" href="../index.html">&larr; All titles</a>
</header>
<main class="detail">
<div class="detail-top">
<div class="cover">{cover_html(e, 1)}</div>
<div>
<p class="kicker">{esc(e['type'])} &middot; {esc(e['year'])}</p>
<h1>{esc(e['title'])}</h1>
<p class="status-line"><span class="badge s-{esc(e['status'])}">{esc(STATUS_LABEL[e['status']])}</span>{score_html}</p>
<div class="chips">{chips}</div>
</div>
</div>
<section class="facts"><table>{meta_rows}<tr><th>Cast</th><td>{esc(cast)}</td></tr></table>{warn}</section>
<section class="prose">{render_body(e['body'])}</section>
</main>"""
    return page(f"{e['title']} | Drama & Movie Log", body, depth=1)


INDEX_JS = r"""
const SHOWS = __DATA__;
const STATUS_LABEL = __STATUS_LABEL__;
const ORDER = ["watching", "upcoming", "finished", "planned", "dropped"];
const GROUP_TITLE = {
  watching: "Watching now", upcoming: "Coming soon", finished: "Finished",
  planned: "Plan to watch", dropped: "Dropped"
};
const state = { type: null, status: null, q: "", sort: "year" };
const grid = document.getElementById("grid");
const empty = document.getElementById("empty");

function esc(s) {
  return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
}
function card(s, i) {
  const score = s.rating === null ? "" : `<span class="score">${s.rating}/10</span>`;
  const when = s.date_text ? `<p class="when">${esc(s.date_text)}</p>` : "";
  return `<a class="card tilt${i % 3}" href="shows/${esc(s.slug)}.html">
    <div class="cover">${s.cover}</div>
    <div class="card-body">
      <p class="kicker">${esc(s.type)} &middot; ${esc(s.year)}</p>
      <h3>${esc(s.title)}</h3>
      <p class="meta">${esc(s.genres.slice(0, 3).join(" / "))}</p>
      <p class="status-line"><span class="badge s-${esc(s.status)}">${esc(STATUS_LABEL[s.status])}</span>${score}</p>
      ${when}
    </div></a>`;
}
const SORTS = {
  year: (a, b) => b.year - a.year || a.title.localeCompare(b.title),
  rating: (a, b) => (b.rating ?? -1) - (a.rating ?? -1) || a.title.localeCompare(b.title),
  title: (a, b) => a.title.localeCompare(b.title),
  premiere: (a, b) => a.premiere_sort.localeCompare(b.premiere_sort)
};
function render() {
  const q = state.q.trim().toLowerCase();
  const list = SHOWS.filter(s =>
    (!state.type || s.type === state.type) &&
    (!state.status || s.status === state.status) &&
    (!q || [s.title, s.original_title, ...s.cast, ...s.genres, ...s.tags].join(" ").toLowerCase().includes(q)));
  let html = "";
  ORDER.forEach(st => {
    const items = list.filter(s => s.status === st).sort(SORTS[state.sort]);
    if (!items.length) return;
    html += `<h2 class="group">${GROUP_TITLE[st]} <small>${items.length}</small></h2>` +
            `<div class="grid">${items.map(card).join("")}</div>`;
  });
  grid.innerHTML = html;
  empty.hidden = list.length > 0;
}
function renderStats() {
  const rated = SHOWS.filter(s => s.rating !== null);
  const avg = rated.length ? (rated.reduce((t, s) => t + s.rating, 0) / rated.length).toFixed(1) : "-";
  const n = k => SHOWS.filter(s => s.status === k).length;
  document.getElementById("stats").innerHTML =
    `<div><b>${SHOWS.length}</b><span>Titles</span></div>` +
    `<div><b>${n("watching")}</b><span>Watching</span></div>` +
    `<div><b>${n("finished")}</b><span>Finished</span></div>` +
    `<div><b>${n("upcoming")}</b><span>Coming soon</span></div>` +
    `<div><b>${avg}</b><span>Avg rating</span></div>`;
}
document.querySelectorAll(".filter").forEach(btn => btn.addEventListener("click", () => {
  const g = btn.dataset.group, v = btn.dataset.value;
  state[g] = state[g] === v ? null : v;
  document.querySelectorAll(`.filter[data-group="${g}"]`).forEach(b => b.classList.toggle("on", b.dataset.value === state[g]));
  render();
}));
document.getElementById("q").addEventListener("input", e => { state.q = e.target.value; render(); });
document.getElementById("sort").addEventListener("change", e => { state.sort = e.target.value; render(); });
renderStats();
render();
"""


def build_index(entries):
    public = [
        {
            "slug": e["slug"],
            "title": e["title"],
            "original_title": e.get("original_title", ""),
            "type": e["type"],
            "year": e["year"],
            "status": e["status"],
            "rating": e["rating"],
            "genres": e["genres"],
            "cast": e["cast"],
            "tags": e["tags"],
            "date_text": date_text(e),
            "premiere_sort": premiere_sort(e),
            "cover": cover_html(e, 0),
        }
        for e in entries
    ]
    data_json = json.dumps(public, ensure_ascii=False).replace("</", "<\\/")
    type_buttons = "".join(
        f'<button class="filter" data-group="type" data-value="{t}">{t}</button>' for t in TYPES
    )
    status_buttons = "".join(
        f'<button class="filter" data-group="status" data-value="{s}">{STATUS_LABEL[s]}</button>'
        for s in STATUSES
    )
    body = f"""<header class="site-header">
<p class="kicker">my watch notebook</p>
<h1>Drama &amp; Movie Log</h1>
<p class="lede">K-dramas, C-dramas and movies I am watching, have finished, or am waiting for, with my own dates, ratings and notes.</p>
<div class="stats" id="stats"></div>
</header>
<main>
<section class="controls" aria-label="Filters">
<input id="q" type="search" placeholder="Search title, cast, genre..." aria-label="Search">
<div class="filter-row"><span>Type</span>{type_buttons}</div>
<div class="filter-row"><span>Status</span>{status_buttons}</div>
<div class="filter-row"><span>Sort</span>
<select id="sort" aria-label="Sort order">
<option value="year">Newest year</option>
<option value="rating">Highest rating</option>
<option value="title">Title A-Z</option>
<option value="premiere">Soonest premiere</option>
</select></div>
</section>
<section id="grid" aria-live="polite"></section>
<p id="empty" class="empty" hidden>No titles match these filters.</p>
</main>"""
    script = "<script>" + (
        INDEX_JS.replace("__DATA__", data_json).replace("__STATUS_LABEL__", json.dumps(STATUS_LABEL))
    ) + "</script>"
    return page("Drama & Movie Log", body, depth=0, script=script)


def main():
    files = sorted(DATA.glob("*.md"))
    if not files:
        sys.exit("No entries found in data/shows/")
    entries = [parse_entry(f) for f in files]
    slugs = [e["slug"] for e in entries]
    if len(set(slugs)) != len(slugs):
        sys.exit("Duplicate file names found.")
    OUT_SHOWS.mkdir(exist_ok=True)
    for stale in OUT_SHOWS.glob("*.html"):
        if stale.stem not in slugs:
            stale.unlink()
    for e in entries:
        (OUT_SHOWS / f"{e['slug']}.html").write_text(build_detail(e), encoding="utf-8")
    (ROOT / "index.html").write_text(build_index(entries), encoding="utf-8")
    print(f"Built {len(entries)} entries -> index.html and shows/*.html")
    pending = [(e["title"], open_questions(e)) for e in entries if open_questions(e)]
    if pending:
        print("\nOPEN QUESTIONS (ask the owner, do not guess):")
        for title, items in pending:
            print(f"  - {title}: {', '.join(items)}")


if __name__ == "__main__":
    main()
