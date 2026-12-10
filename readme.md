# 🎸 firmo holanda, personal portfolio

![html](https://img.shields.io/badge/html-1d1d1f?logo=html5&logoColor=ffe800&style=flat-square)
![css](https://img.shields.io/badge/css-0066cc?logo=css3&logoColor=white&style=flat-square)
![javascript](https://img.shields.io/badge/javascript-ffe800?logo=javascript&logoColor=1d1d1f&style=flat-square)
![python build](https://img.shields.io/badge/build-python3-6e6e73?logo=python&logoColor=white&style=flat-square)
![github pages](https://img.shields.io/badge/hosted-github%20pages-a1a1a6?logo=github&logoColor=1d1d1f&style=flat-square)
![dependencies](https://img.shields.io/badge/runtime%20deps-0-1d1d1f?style=flat-square)

🌐 static portfolio site, live at https://firmoholanda.github.io (github pages, branch `main`).

🧱 plain html, css and a little javascript. no framework, no runtime dependencies.

💡 mind the blinking *i* in firmo. it blinks on purpose, like an idea.

## 🗂️ layout

| path | what it is |
| --- | --- |
| 📄 `index.html` | the page. the project tiles between the `projects:` markers are generated, do not edit them by hand. |
| 📎 `assets/resume-firmo-holanda.pdf` | the current resume, linked from the page. replace this file to update it; `git log --follow -- assets/resume-firmo-holanda.pdf` is the version history. |
| 🧩 `data/projects.json` | single source of truth for every project tile (name, description, chips, links, media). |
| ⚙️ `scripts/build.py` | validates the data, renders the tiles into `index.html` and stamps the css/js urls with a content hash. |
| 🧪 `scripts/test_build.py` | unit tests for the build script, plus checks on the real page (nav, resume link, local references). |
| 🔬 `scripts/test_site.py` | whole-project checks: head/seo metadata, page structure, assets, css/js sanity, project data, readme paths and build helpers. |
| 🎨 `css/style.css` | styles. spacing, type scale and proportions follow the golden ratio (see the header comment). the last section (*how i code*) fills the viewport so the next heading never peeks in under the nav. |
| ✨ `js/site.js` | eased nav scroll with a section animation and current-section marker, the blinking i and the light bulb easter egg. |
| 🖼️ `img/`, `img/projects/` | images and videos. the build warns about files nothing references. `img/source/` holds original masters and is ignored by that warning. |
| 🌊 `echo/echo-ripple.tsx` | standalone react native tap-ripple component ("echoes" tribute), linked from the page footer. not part of the site build. |

## ➕ add or change a project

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

## 👀 preview locally

```
python3 -m http.server 8000
```

run it from the project root (otherwise you get a directory listing of that folder), then open http://localhost:8000.

---

<sub>🌀 built lo-fi, kept rigorous. echoes in the details.</sub>
