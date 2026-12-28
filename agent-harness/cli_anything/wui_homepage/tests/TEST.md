# Reproduce the homepage checks

Run the commands from a complete checkout. The tests edit copies of the current YAML, never the author's profile. Counts, dates and rendered news come from the same source files that Jekyll reads.

## Editor and build planning

Use Python 3.10+ in an activated virtual environment. The installed-command tests launch the executable from the environment's `PATH`.

```bash
python -m pip install ./agent-harness pytest
CLI_ANYTHING_FORCE_INSTALLED=1 python -m pytest -q agent-harness/cli_anything/wui_homepage/tests -k "not jekyll"
```

- [Core tests](test_core.py) check project resolution, editing, file preservation and history.
- [Build checks](test_build.py) check the arguments passed to Bundler and the layout validator against local fixtures. They also check that a build cannot clean the project root or its source folders.
- [CLI tests](test_full_e2e.py) exercise help, structured output, editing from outside the checkout with `--project`, read-only build plans, undo and redo.

## Full suite with Jekyll

Use Ruby 3.1, Bundler 2.5.23 and the repository's Gemfile to match the [CI job](../../../../.github/workflows/bookmarks.yml). The first install downloads dependencies.

```bash
bundle config set --local path vendor/bundle
bundle install
CLI_ANYTHING_FORCE_INSTALLED=1 python -m pytest -q agent-harness/cli_anything/wui_homepage/tests
```

The Jekyll tests render the academic page, a changed biography, a new appointment and the public redirect. The academic checks compare visible news text after stripping inline emphasis and check the profile, experience and research interests. They verify existing logos and advisor links, then check that an appointment with only required fields shows the institution, lab and advisor without an empty link. The public check verifies the canonical URL, immediate refresh, script and fallback link. Every build must preserve the original `index.md`.

The test site contains the source configuration, data, layouts, includes and Sass. It reuses `Gemfile.lock`, `vendor/` and `.bundle/config` only when those exist in the checkout.

## Check the whole repository

These commands build both layouts and use Node.js 24 for the bookmark and animation tests. Use a fresh directory for the academic preview and the default `_site` for the published layout.

```bash
preview="$(mktemp -d)"
cli-anything-wui-homepage --json site build --destination "$preview"
cli-anything-wui-homepage --json site build --published
node agent-harness/check-redirect.mjs --built
node --test agent-harness/redirect.test.mjs agent-harness/letter-retry.test.mjs
git diff --exit-code -- index.md _config.yml _data _layouts/redirect-home.html CNAME
```

The final comparison assumes those tracked files were clean at the start. These checks run locally or in CI without deploying or probing the live domain.
