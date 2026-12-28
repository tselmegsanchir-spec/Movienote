# AGENTS.md: Drama & Movie Log

Read this file first. It explains what this project is, how it is organised, and the rules you must follow when adding or changing content. If a casual instruction conflicts with this file, follow this file and tell the owner about the conflict.

## 1. Purpose

A personal website where the owner records K-dramas, C-dramas, J-dramas, other TV series and movies: what they are watching, what they finished, what they dropped, and which hyped titles are coming soon. Each title has its own page with facts, a short synopsis, the owner's dates and rating, and (for finished titles) the owner's review in Mongolian. The home page lets visitors search, filter and sort the titles, grouped by status.

The project grows one title at a time and the owner will keep adding titles for a long time. Every rule below exists to make "add a new title" fast, consistent and honest.

Audience: the owner, classmates and instructors, and any AI assistant continuing the work.

## 2. Project structure

```
AGENTS.md              This file (project rules)
CLAUDE.md              Imports this file for Claude-based tools
README.md              Short human description and publishing steps
build.py               Static site builder (Python 3, standard library only)
log.md                 Append-only history of content changes
data/shows/*.md        SOURCE OF TRUTH: one Markdown file per title
templates/show-template.md   Copy this to start a new title
assets/style.css       The only stylesheet (notebook-paper theme)
assets/covers/         Owner-supplied cover images, named <slug>.jpg (optional, see section 14)
.gitignore             Files that must not be uploaded (see section 15)
.nojekyll              Keeps GitHub Pages from running Jekyll; leave it in the root
index.html             GENERATED home page (never edit by hand)
shows/*.html           GENERATED detail pages (never edit by hand)
```

Generated files are committed so GitHub Pages can serve them without a build step. Change the source in `data/shows/`, then rebuild.

## 3. Standard workflow: add a new title

1. Read `templates/show-template.md` and one existing file in `data/shows/` for the exact format.
2. Look the title up on the web (see section 6, sources). Confirm year, network, episode count, cast, director, premiere date.
3. Create `data/shows/<slug>.md` from the template (naming rules in section 4).
4. Fill every field you can verify. For anything you cannot verify write `Unconfirmed` (or leave the field empty) and list it in `needs_check`. Never guess.
5. Apply the missing-information protocol (section 5) before you finish.
6. Write the synopsis and notes (section 7).
7. Run `python3 build.py`. It validates every entry, regenerates the site and prints OPEN QUESTIONS. Fix errors.
8. Open `index.html` and the new page in a browser and check them.
9. Append one line to `log.md`.
10. Report to the owner: what was added, what is unverified, and the open questions.

To update an existing title (new rating, finished, review, dropped), edit its `.md`, rebuild, and log it. When an upcoming title starts airing, change `status` to `watching`, add `started`, and keep the `premiere` value.

## 4. Naming and placement

- File name: lowercase kebab-case title plus release year: `between-steps-2026.md`. Letters a-z, digits and hyphens only.
- Later seasons: add the season: `all-of-us-are-dead-s2-2027.md`. Each season is its own file and links back with `related`.
- Official English title in `title`; native-script title in `original_title`.
- Source files go only in `data/shows/`. The file name (slug) becomes the URL `shows/<slug>.html`, so do not rename without a reason.

## 5. Missing-information protocol (ask, do not guess)

The owner will often forget to say something (when they started, when they finished, a rating, what they thought). When that happens:

1. Run `python3 build.py` and read its OPEN QUESTIONS list. It names the facts that only the owner knows: start date, finish date, rating, Mongolian review.
2. Ask the owner for them in the chat, in the owner's language, short and concrete. Example: "Between Steps: хэзээ үзэж эхэлсэн, хэзээ дууссан бэ? Сэтгэгдлээ бичих үү?" Ask at most three things at once, and only about things that are actually missing.
3. If the owner is not available, leave the field empty, publish what you do know, and end your report with the unresolved questions. Never fill a date, rating or opinion yourself.
4. When the owner gives a date in free form ("last week", "Oct 20"), convert it to `YYYY-MM-DD` using the current date, and read the result back to confirm if it is ambiguous.
5. Also ask when something is genuinely unclear: two titles with the same name, a remake versus the original, or which season.

## 6. Sources and facts

- Preferred sources: MyDramaList, AsianWiki, HanCinema, the official broadcaster or streamer page, and reputable entertainment news. Use at least two sources for cast, episode count and dates.
- If sources disagree, mark the field `Unconfirmed`, list it in `needs_check`, and explain the conflict under `## Source notes`. Do not pick one silently.
- Upcoming titles ("hype list"): use `status: upcoming`, fill `premiere` (an exact date when confirmed, otherwise text such as `2027 (date to be announced)`), and put unconfirmed items in `needs_check`. Upcoming titles never have a rating.
- Do not use, link to, or copy from unlicensed streaming or piracy sites, even to find release dates.

## 7. Content rules (must follow)

1. **The owner's facts are the owner's.** Never invent or adjust a rating, a date or an opinion. If the owner has not said, leave it empty and write only facts in `My notes` (for example "Currently watching").
2. **Mongolian review.** For every `finished` title, the owner's thoughts go in a `## Миний сэтгэгдэл` section, written in natural, correct Mongolian. The owner may give their thoughts in Mongolian, English or any language: translate for meaning, not word by word. Keep the owner's own meaning and strength of feeling. Do not add opinions, praise or details they did not say. If the wording could change the meaning, ask. Show the owner the Mongolian text so they can correct it. Directly after it, add `## My review (English)` with a faithful English translation of the same text. A finished title missing either section appears in OPEN QUESTIONS. Read ambiguous Mongolian carefully (for example `11-р ангид` means "in grade 11") and show your reading to the owner for confirmation.
3. **Own words.** Synopses are two to four sentences in original wording, with no spoilers beyond the premise. Do not copy text from other websites.
4. **Images.** The AI never downloads, hotlinks or imitates official posters, stills, screenshots or photos of actors. By default every title shows an original illustration generated by `build.py` from its `type`, `slug` and `motif`. If the owner has saved an image themselves as `assets/covers/<slug>.jpg` (or `.png`, `.webp`), `build.py` shows that image instead; the AI only uses files the owner placed there and never fetches them. Name the file exactly like the title's `.md` file. Point to the source page with `source_url` (MyDramaList or AsianWiki only).
5. **Rating only with `finished`.** Ratings are 0 to 10 and come from the owner.
6. **Language.** Site text is English; the Mongolian review is Mongolian; original titles stay in their own script.
7. **Do not delete or overwrite** the owner's existing notes, dates, ratings or reviews. Add or change only what was asked.

## 8. Front matter format

One `key: value` per line between `---` lines, no quotes. Lists are comma-separated on one line. Empty values are allowed.

| Field | Required | Rules |
|---|---|---|
| `title` | yes | Official English title |
| `original_title` | no | Native-script title, optional English gloss in parentheses |
| `type` | yes | `K-drama`, `C-drama`, `J-drama`, `TV series` (Western or other non-Asian series) or `Movie` |
| `year` | yes | Four-digit first release year |
| `country`, `network`, `platform` | no | Plain text. `platform` is where the owner watches or will watch it |
| `episodes` | no | Number. Empty for a movie or when unknown |
| `status` | yes | `watching`, `finished`, `planned`, `upcoming` or `dropped` |
| `started`, `finished` | no | `YYYY-MM-DD`; when the owner only remembers the month or year use `YYYY-MM` or `YYYY` (if both are the same year the page says "Watched 2022"). `finished` also holds the date a title was dropped |
| `premiere` | no | For `upcoming`: `YYYY-MM-DD` or free text |
| `rating` | no | 0 to 10, from the owner, only for watched titles |
| `motif` | no | Cover icon: `rain`, `medical`, `food`, `gear`, `moon`, `stars`, `flame`, `heart` (default `stars`) |
| `source_url` | no | One `https://` link to the title's page on **mydramalist.com or asianwiki.com only** (no other sites: no news, wiki or fan sites). Shown as "More info". Only use a link you actually found; if neither site has a page, leave it empty |
| `genres`, `cast`, `tags` | no | Comma-separated. Main cast first |
| `director` | no | Name, or `Unconfirmed` |
| `needs_check` | no | Field names that are unverified; the page shows "To verify" |
| `related` | no | Original, previous season or source work |

Status meanings: `planned` = the owner wants to watch it; `upcoming` = not released yet (hype list); `watching` = in progress; `finished`; `dropped` = stopped without finishing.

Body sections, in order: `## Synopsis`, `## My notes`, `## Миний сэтгэгдэл` (finished titles), optional `## Source notes`. Allowed Markdown: `## Heading`, paragraphs, `- ` bullets.

Edge cases: a movie has no `episodes`; a rewatch is a bullet in `My notes` with the new date; a title with two possible years uses the first release year.

## 9. Design rules

- Style: a notebook page. Warm ruled paper with a red margin line, serif headings, handwriting-style labels, cards pinned with washi tape, one rust accent colour. Calm and readable.
- All styling is in `assets/style.css`, colours as CSS variables in `:root`. No inline styles, no other stylesheets, no frameworks, no CDN links.
- Covers are inline SVG made by `cover_svg()` in `build.py`. To add a new motif, add it to `MOTIF_SVG` and `MOTIFS` in `build.py` and to the table above.
- A new `type` needs an entry in `TYPES` and in the colour table inside `cover_svg()`.
- The site must work offline with plain HTML, CSS and a small inline script, and must stay usable on a phone.

## 10. Changing the builder or design

Change `build.py` or `assets/style.css` only when the owner asks for a feature or design change. Afterwards rebuild, confirm every existing entry still renders, and update this file if a rule changed. Add no dependencies. When you add a new page type (for example a statistics page), generate it from `build.py` from the same `data/shows/` source, link it from the home page header, and describe it in section 2.

## 11. Definition of done

- `python3 build.py` runs without errors.
- `index.html` shows every file in `data/shows/` under the right status group, and each card opens the right page.
- Search, type filter, status filter and sorting work.
- Every `finished` title has a Mongolian review, or the owner has been asked for it.
- `log.md` has a new line for the change.
- The owner has been told what changed, what is unverified, and what is still open.

## 12. Publishing

The site is published with GitHub Pages from the `main` branch, root folder; the home page is `index.html` and `.nojekyll` stays in the root. The AI cannot publish for the owner: give the exact steps instead. After a push the site updates within a few minutes.

## 13. Starting a new chat

Begin with: "Read AGENTS.md first, then help me add this title: ..." and give the title plus anything you remember: when you started, your rating, your thoughts in any language.

## 14. Cover images (owner-supplied)

The AI never fetches posters. The owner saves them, and the AI organises them:

1. The owner saves poster files anywhere in the project folder, under any file name.
2. Identify which title each image belongs to from the title text printed on it. Never identify anyone from a face. If an image has no readable title, ask the owner.
3. Save a resized copy as `assets/covers/<slug>.jpg` (same slug as the `.md` file). Make the longest side at most 700 px, JPEG quality about 85, and keep each file small (about 100 KB).
4. Run `python3 build.py`. A title without an image keeps its generated illustration.
5. Do not delete or rename the owner's original files. List them as leftovers and let the owner remove them (see section 15).

## 15. Housekeeping and what goes to GitHub

- Upload to GitHub: `AGENTS.md`, `CLAUDE.md`, `README.md`, `build.py`, `log.md`, `index.html`, `.nojekyll`, `.gitignore`, and the folders `assets/`, `data/`, `shows/`, `templates/`.
- Do not upload: `_to_delete/`, `cleanup_move_extra_files.bat`, `Claude outputs/`, `__pycache__/`, and any loose original images in the project root. `.gitignore` lists them.
- The AI may not be able to move or delete files on the owner's computer. In that case prepare a small script or an exact list of files, explain what it will do, and let the owner run it. Never remove anything without telling the owner first.
- Removing a title: delete its `.md` file, its `assets/covers/<slug>.jpg` and its `shows/<slug>.html`, rebuild, and add a line to `log.md`.

## 16. Owner conventions

- "I watched it since it started" means `started` is the premiere date. "I finished when it ended" means `finished` is the date of the final episode (check it and mention it in the report).
- If the owner only remembers a year or a month, store `YYYY` or `YYYY-MM`.
- Ratings use a 0 to 10 scale, and only the owner gives them.
- Chat language: reply in the language the owner writes in (usually Mongolian). Site content and this file stay in English, and the owner's review is stored in Mongolian plus an English translation.
- When the owner mentions a detail that fits an existing field (a trip, a favourite scene, where they watched it), offer to add it under `## My notes` and ask before adding.

