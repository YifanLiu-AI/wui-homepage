# WUI Homepage CLI

Edit the Jekyll academic homepage in this repository, review changes and build a local preview. The editor works directly on the existing YAML files. You can still open those files in a text editor and inspect changes with Git.

[Project guide](../../../README.md) · [Agent instructions](skills/SKILL.md) · [Tests](tests/TEST.md)

The public root at [wui.me](https://wui.me/) redirects readers to [Yi Fan’s current homepage](https://yifanliu-ai.github.io/). Edits here apply to this checkout. The current site is maintained in a [separate repository](https://github.com/YifanLiu-AI/yifanliu-ai.github.io).

## Install

From the repository root, use Python 3.10 or later on macOS or Linux.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install ./agent-harness
cli-anything-wui-homepage --help
```

Ruby is needed only for HTML builds. The CLI looks for a project in the current directory and its parents. From another directory, pass `--project /path/to/wui-homepage`. Put global options before the command group.

## Read and edit

```bash
cli-anything-wui-homepage project info
cli-anything-wui-homepage profile show
cli-anything-wui-homepage --json experience list
cli-anything-wui-homepage news list
cli-anything-wui-homepage interest list
```

Review the affected entry first. These examples show the proposed result without saving it. Omit `--dry-run` to write your own changes.

```bash
cli-anything-wui-homepage --dry-run profile set --bio "Research in robot learning."
cli-anything-wui-homepage --dry-run experience update 1 --role "Research Assistant"
cli-anything-wui-homepage --dry-run news add --date "2026.08" --text "Demo update."
cli-anything-wui-homepage --dry-run interest add --topic "Planning" --detail "Model-based control"
```

Use `experience add --help` to see all required fields for an appointment. The `experience`, `news` and `interest` groups each support `list`, `add`, `update` and `remove`. Indices start at 1. News is prepended. Experiences and interests are appended. Removing an entry requires an explicit `--yes`.

Without `--logo`, the academic preview shows the institution and lab names in the heading. Without `--advisor-url`, the advisor's name appears as plain text.

## History and interactive editing

```bash
cli-anything-wui-homepage history list
cli-anything-wui-homepage history undo
cli-anything-wui-homepage history redo
cli-anything-wui-homepage repl
```

Each edit stores before and after file contents in `.wui-cli/session.json`. Undo and redo restore complete snapshots. Review any manual edits to the same file first. Saving another edit after undo discards pending redo entries. The history directory is excluded from Git and the site.

Running the program without a command also opens the interactive editor. For scripts, use `--json`, check the exit code and read stderr on failure.

## Build an academic preview

CI uses Ruby 3.1, Bundler 2.5.23 and the repository's [Gemfile](../../../Gemfile). Install the gems once in the checkout. Use a dedicated output directory because Jekyll cleans its destination.

```bash
bundle config set --local path vendor/bundle
bundle install
cli-anything-wui-homepage site status
preview="$(mktemp -d)"
cli-anything-wui-homepage --json site build --destination "$preview"
python -m http.server 4000 --bind 127.0.0.1 --directory "$preview"
```

Visit [the local preview](http://127.0.0.1:4000/) to review the page. Stop the server with `Ctrl+C`. The CLI adds the packaged [homepage plugin](utils/preview/homepage.rb) for this build only. Jekyll switches the root layout in memory and renders the biography, news, experience and research interests using the original templates.

## Build the public entry page

```bash
cli-anything-wui-homepage --json site build --published
node agent-harness/check-redirect.mjs --built
```

The public build uses the original redirect layout. The Node.js check reads `_site/index.html`, verifies link targets and checks that query parameters and fragments survive a script-based redirect. Both modes return the selected layout and output path and leave `index.md` unchanged. Neither command deploys a site.
