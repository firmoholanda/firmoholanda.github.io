# firmo holanda, personal portfolio

static portfolio site, live at https://firmoholanda.github.io (github pages, branch `main`).
plain html, css and a little javascript. no framework, no runtime dependencies.

## layout

| path | what it is |
| --- | --- |
| `index.html` | the page. the project tiles between the `projects:` markers are generated, do not edit them by hand. |
| `assets/resume-firmo-holanda.pdf` | the current resume, linked from the page. replace this file to update it; `git log --follow -- assets/resume-firmo-holanda.pdf` is the version history. |
| `data/projects.json` | single source of truth for every project tile (name, description, chips, links, media). |
| `scripts/build.py` | validates the data, renders the tiles into `index.html` and stamps the css/js urls with a content hash. |
| `scripts/test_build.py` | unit tests for the build script. |
| `css/style.css` | styles. spacing, type scale and proportions follow the golden ratio (see the header comment). |
| `js/site.js` | eased nav scroll with a section animation and current-section marker. |
| `img/`, `img/projects/` | images and videos. the build warns about files nothing references. `img/source/` holds original masters and is ignored by that warning. |
| `echo/echo-ripple.tsx` | standalone react native tap-ripple component ("echoes" tribute), linked from the page footer. not part of the site build. |

## add or change a project

1. put the screenshot, gif or video in `img/projects/`.
2. add or edit an entry in `data/projects.json`. use `"code": null` for a private repo (no code link is shown, and the media opens the `live` page instead, or is not clickable when there is none) and `"wide": true` for the single featured tile.
3. build and test:

```
python3 scripts/build.py
python3 -m unittest discover -s scripts
```

the build fails with a message naming the project if a field is missing, a link is not `https`, or a media file is missing or empty.
run `python3 scripts/build.py --check` to see whether `index.html` is out of date (exit code 1 if so).

when you change `css/style.css` or `js/site.js`, run the build again: it updates the `?v=` hash so browsers never keep a stale copy (github pages caches files for 10 minutes).

## preview locally

```
python3 -m http.server 8000
```

then open http://localhost:8000.
