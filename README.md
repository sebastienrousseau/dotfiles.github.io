# dotfiles.io

The source of [dotfiles.io](https://dotfiles.io), the product site for
[.dotfiles](https://github.com/sebastienrousseau/dotfiles): chezmoi-managed
dotfiles for macOS, Linux, WSL and PowerShell. The full documentation lives
at [doc.dotfiles.io](https://doc.dotfiles.io/), built from the main
repository's `docs/`.

## Build

The site is built with [ssg](https://static-site-generator.com/) 0.0.63 or
later and its Opensource theme, as [doc.dotfiles.io](https://doc.dotfiles.io/).
`themes/opensource` is byte for byte that of
[ssg-themes.github.io](https://github.com/sebastienrousseau/ssg-themes.github.io)
at commit `d485e31`; the build lays `layouts/` over a copy of it. The
stylesheets there come from the dotfiles repository, where `make colours`
writes them.

```bash
cargo install ssg --locked   # or put an ssg release binary on PATH
make build                   # into _site/, with link and origin checks
make serve                   # build, then http://127.0.0.1:8000/
make validate                # build, then html-validate (needs npx)
```

`scripts/build-site.py` merges the site-wide fields into each page in
`content/`, runs ssg, and fails if an internal link is broken or a page
references a third-party origin. It also serves the not-found page as
`/404.html` (noindex, out of the feeds), writes the one `/sitemap.xml`, and
fails if a sitemap, feed or hreflang URL is not a page in the build.

## Deploy

`.github/workflows/pages.yml` builds every push and pull request with a
pinned, checksum-verified ssg, validates the HTML, and serves `_site/` from
Cloudflare Workers static assets (`worker/wrangler.jsonc`): `main` deploys
production on dotfiles.io, a pushed `feat/**` branch a workers.dev preview,
and a pull request dry-runs both. A missing path gets `/404.html` with a
404 status.

## Layout

| Path | Contents |
|------|----------|
| `content/` | Page sources: home, privacy, accessibility, 404 |
| `themes/opensource/` | The theme, as published |
| `layouts/` | Our colours, terminal mark and icons |
| `scripts/build-site.py` | Build and checks (Python standard library only) |
| `scripts/check-pages.py` | What a page needs for readers and search engines; the same file as in [dotfiles](https://github.com/sebastienrousseau/dotfiles/blob/main/docs/site/PUBLISHING.md) |
| `worker/` | Workers config and the `/404` status handler |

## Licence

Apache-2.0 OR MIT, at your choice.
