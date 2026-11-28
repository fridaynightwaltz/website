# Friday Night Waltz

This repository contains the website source. GitHub Actions builds a static copy
for GitHub Pages using Python's standard library; no package installation is needed.

## Enable GitHub Pages

1. Push this repository (this `website/` directory is the repository root) to
   the `fridaynightwaltz` GitHub account.
2. In the repository's **Settings → Pages → Build and deployment**, select
   **GitHub Actions** as the source.
3. Push to the default branch or run **Build and deploy GitHub Pages** manually
   from the Actions tab. The deployment reports the published URL.

The workflow tests and builds pushes and pull requests. Only the default branch
deploys. It detects the default branch automatically, so either `main` or `master`
works. No personal access token is needed.

For a repository named `fridaynightwaltz.github.io`, the site URL is
`https://fridaynightwaltz.github.io/`. Other repository names use
`https://fridaynightwaltz.github.io/REPOSITORY/`. No custom domain is configured here.

## Build and preview locally

From this repository root, with Python 3.9 or later:

```sh
python3 -m unittest discover -s tests
python3 scripts/build_pages.py
python3 -m http.server 8000 --directory _site
```

Open `http://localhost:8000/`. The output directory must not already exist;
remove the previous generated `_site` directory before rebuilding, or specify
a fresh destination with `--output /path/to/new-directory`.

The builder recursively expands `include file` and `include virtual` directives,
preserving `.shtml` filenames and all links, query strings, and fragments.
It also copies the expanded `index.shtml` to `index.html` when no `index.html`
source exists, so the site root opens correctly on GitHub Pages.
Missing includes, cycles, paths outside the site, and unsupported SSI directives
fail the build. Source files remain unchanged, including generated `history.shtml`.

Images, stylesheets, PDFs, and other supported static assets are copied. Dotfiles
(including Apache `.htaccess`), scripts, tests, and README files are excluded.
New asset types may need adding to `ASSETS` in the builder.
Existing `.shtml` links continue to target the same filenames. The source remains
compatible with the existing Apache host and its SSI configuration.

GitHub's setup documentation:
https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
