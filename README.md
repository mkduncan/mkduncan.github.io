# mkduncan.github.io

Personal projects showcase, served by GitHub Pages at https://mkduncan.github.io.

Plain static HTML/CSS/JS — no build step.

## Adding a project

Append an entry to `projects.json`:

```json
[
  {
    "name": "Project Name",
    "description": "One or two sentences about it.",
    "repo": "https://github.com/mkduncan/project-name",
    "demo": "https://mkduncan.github.io/project-name/",
    "tags": ["C#", "WPF"],
    "image": "images/project-name.png"
  }
]
```

Only `name` is required. Projects render in the order listed. Commit and push; Pages redeploys in about a minute.

## Previewing locally

`fetch()` doesn't work from `file://`, so serve the folder:

```
python -m http.server 8000
```

then open http://localhost:8000.
