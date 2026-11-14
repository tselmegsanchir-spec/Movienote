# Drama & Movie Log

A personal website for tracking the K-dramas, C-dramas and movies I watch, with my own dates, ratings and reviews (Mongolian plus English). Each title has its own page, and the home page supports search, filters and sorting, grouped by status (watching, coming soon, finished).

This project is built around [AGENTS.md](AGENTS.md). The rules in it let an AI assistant add a new title consistently: copy the template, verify the facts, ask me for anything only I know, write the page, rebuild, and log the change.

## Add a title

1. Copy `templates/show-template.md` to `data/shows/<title>-<year>.md` and fill it in (or ask an AI assistant to read `AGENTS.md` and do it).
2. Optional: save a poster as `assets/covers/<title>-<year>.jpg`.
3. Run `python3 build.py` and open `index.html`.

## Publish with GitHub Pages

1. Push this folder to a GitHub repository (see section 15 of `AGENTS.md` for what to leave out).
2. Open the repository's Settings, then Pages.
3. Under Build and deployment, choose Deploy from a branch, select `main` and the `/ (root)` folder, then save.
4. The site will be available at `https://<username>.github.io/<repository>/` within a few minutes.

## Project files

See section 2 of [AGENTS.md](AGENTS.md) for the full structure.
