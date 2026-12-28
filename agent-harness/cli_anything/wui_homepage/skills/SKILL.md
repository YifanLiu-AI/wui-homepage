---
name: cli-anything-wui-homepage
description: Edit, inspect, undo, and build the wui.me Jekyll academic homepage through structured profile, experience, news, and research-interest commands.
---

# CLI-Anything WUI Homepage

Use `cli-anything-wui-homepage` whenever an agent or user needs to inspect or
edit the `wui.me` academic homepage. It edits the site's native YAML sources,
records exact undo/redo snapshots, and invokes the real Jekyll backend.
The public root redirects to https://yifanliu-ai.github.io/. Use this project
for the original academic homepage. Confirm the target repository before
editing a different site.

## Prerequisites

- Python 3.10+
- For HTML builds only, Ruby, Bundler and the gems installed with `bundle install`
- A homepage repository containing `_config.yml`, `index.md`, `Gemfile`, and the
  structured `_data/experience.yml`, `_data/news.yml`, and
  `_data/interests.yml` files

Install the CLI in a virtual environment from the repository root.

```bash
python -m pip install ./agent-harness
```

## Global Syntax

```bash
cli-anything-wui-homepage \
  --project /absolute/path/to/homepage \
  [--json] [--dry-run] COMMAND
```

Global options must appear before the command group. Use `--json` for every
programmatic call. Use `--dry-run` before mutations when the requested change is
ambiguous or needs review.

## Commands

| Group | Commands | Purpose |
|---|---|---|
| `project` | `info` | Inspect site metadata, backend, and content counts |
| `profile` | `show`, `set` | Read or update profile, links, images, and SEO fields |
| `experience` | `list`, `add`, `update`, `remove` | Manage laboratory and research appointments |
| `news` | `list`, `add`, `update`, `remove` | Manage dated homepage updates |
| `interest` | `list`, `add`, `update`, `remove` | Manage research-interest topic/detail pairs |
| `site` | `status`, `build` | Check the workspace, build the academic page, or pass `--published` for the redirect |
| `history` | `list`, `undo`, `redo` | Inspect or restore persisted file snapshots |
| `repl` | | Enter the interactive editor; also the default with no command |

List indices are one-based. All `remove` commands require `--yes`.

## Common Workflows

Inspect before editing:

```bash
cli-anything-wui-homepage --project /path/to/homepage --json project info
cli-anything-wui-homepage --project /path/to/homepage --json experience list
```

Update an existing research appointment:

```bash
cli-anything-wui-homepage --project /path/to/homepage --json \
  experience update 1 \
  --role "Research Assistant (RA)" \
  --period "2026.07 - Present"
```

Add news safely, then build:

```bash
cli-anything-wui-homepage --project /path/to/homepage --dry-run --json \
  news add --date "2026.08" --text "Released a new research project."
cli-anything-wui-homepage --project /path/to/homepage --json \
  news add --date "2026.08" --text "Released a new research project."
cli-anything-wui-homepage --project /path/to/homepage --json site build
```

Recover from an incorrect edit:

```bash
cli-anything-wui-homepage --project /path/to/homepage --json history list
cli-anything-wui-homepage --project /path/to/homepage --json history undo
cli-anything-wui-homepage --project /path/to/homepage --json history redo
```

## Agent Rules

1. Call the relevant `show`, `list`, `info`, or `status` command before mutation.
2. Pass an absolute `--project` path; do not depend on the working directory.
3. Parse stdout as JSON only when `--json` is present.
4. Treat a nonzero exit code as failure and read stderr before retrying.
5. Use `--dry-run` when content or the target index is uncertain.
6. Run `--json site build` after editing and verify `layout` is `homepage`.
   Check the modified content in the file returned as `index`.
7. Do not claim deployment from `site build`; it validates local Jekyll output
   and does not push Git or GitHub Pages.

## Preview and public builds

Use `--json --dry-run site build` for a read-only plan. The default build uses
a bundled Jekyll plugin to select the academic layout in memory. Keep the
`redirect-home` front matter in `index.md` unchanged.

Use `--json site build --published` to check the public redirect. It should
return `layout: redirect-home`. Use `node agent-harness/check-redirect.mjs --built`
from the project root to verify the public page under `_site/`. Both modes use
this destination by default. Choose separate output folders with
`--destination` to keep both builds.

## Version

1.0.0
