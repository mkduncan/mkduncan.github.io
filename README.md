# mkduncan.github.io

Source for my engineering portfolio at <https://mkduncan.github.io/>.

It is a static site: plain HTML, CSS and a small script, with no framework, build step, web fonts or tracking. The page works without JavaScript; the script adds the theme toggle and project filters.

## Layout

| Path | Purpose |
|---|---|
| `index.html` | All page content: open-source projects, mobile apps, experience, expertise and contact. |
| `style.css` | Layout, dark and light themes, print and reduced-motion styles. |
| `app.js` | Theme toggle and project filters. |
| `assets/` | Favicon, social preview image, project screenshots, app artwork and `resume.pdf`. |
| `resume/resume.html` | Source for the résumé PDF. |
| `resume/build.py` | Rebuilds `assets/resume.pdf` from the HTML source. |
| `tools/takx-art.py` | Regenerates `assets/takx.webp`, the spectrogram on the TAKX card (needs NumPy and Pillow). |

## Preview

```sh
python -m http.server 8000
```

Then open <http://localhost:8000/>.

## Rebuilding the résumé

Edit `resume/resume.html`, then run:

```sh
python resume/build.py
```

The script prints the page through headless Edge or Chrome and needs `pypdf` and the Carlito font installed.

## Project figures

Test counts, benchmark results and architecture figures on the project cards are taken from each linked repository's documentation and source as of December 2026. Benchmarks are reported by the projects themselves and are specific to their test corpora and hardware. The two mobile apps have private source; their figures come from each app's own test runs and documentation.

When `style.css` or `app.js` changes, bump the `?v=` query on their links in `index.html` so returning visitors get the new files.
