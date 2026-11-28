# firmo holanda, personal portfolio

Static portfolio site, live at https://firmoholanda.github.io (GitHub Pages, branch `main`).
Plain HTML, CSS and a little JavaScript. No framework, no runtime dependencies.

## Layout

| Path | What it is |
| --- | --- |
| `index.html` | The page. The project tiles between the `projects:` markers are generated, do not edit them by hand. |
| `resume-firmo-holanda.pdf` | The current resume, linked from the page. Replace this file to update it; `git log -- resume-firmo-holanda.pdf` is the version history. |
| `data/projects.json` | Single source of truth for every project tile (name, description, chips, links, media). |
| `scripts/build.py` | Validates the data, renders the tiles into `index.html` and stamps the CSS/JS URLs with a content hash. |
| `scripts/test_build.py` | Unit tests for the build script. |
| `css/style.css` | Styles. Spacing, type scale and proportions follow the golden ratio (see the header comment). |
| `js/site.js` | Eased nav scroll with a section animation and current-section marker. |
| `img/`, `img/projects/` | Images and videos. The build warns about files nothing references. |

## Add or change a project

1. Put the screenshot, gif or video in `img/projects/`.
2. Add or edit an entry in `data/projects.json`. Use `"code": null` for a private repo (no code link is shown, and the media opens the `live` page instead, or is not clickable when there is none) and `"wide": true` for the single featured tile.
3. Build and test:

```
python3 scripts/build.py
python3 -m unittest discover -s scripts
```

The build fails with a message naming the project if a field is missing, a link is not `https`, or a media file is missing or empty.
Run `python3 scripts/build.py --check` to see whether `index.html` is out of date (exit code 1 if so).

When you change `css/style.css` or `js/site.js`, run the build again: it updates the `?v=` hash so browsers never keep a stale copy (GitHub Pages caches files for 10 minutes).

## Preview locally

```
python3 -m http.server 8000
```

then open http://localhost:8000.
