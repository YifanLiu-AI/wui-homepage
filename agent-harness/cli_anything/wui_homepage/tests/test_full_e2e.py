import json
import os
import shutil
import subprocess
from html import escape
from html.parser import HTMLParser
from pathlib import Path

import pytest


def _resolve_cli(name):
    """Resolve installed CLI command; fall back to the module only for development."""
    force = os.environ.get("CLI_ANYTHING_FORCE_INSTALLED", "").strip() == "1"
    path = shutil.which(name)
    if path:
        print(f"[_resolve_cli] Using installed command: {path}")
        return [path]
    if force:
        raise RuntimeError(f"{name} not found in PATH. Install with: pip install -e .")
    module = "cli_anything.wui_homepage.wui_homepage_cli"
    print(f"[_resolve_cli] Falling back to: {os.sys.executable} -m {module}")
    return [os.sys.executable, "-m", module]


CLI_BASE = _resolve_cli("cli-anything-wui-homepage")


class _PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.chunks = []

    def handle_data(self, data):
        self.chunks.append(data)


def _text(fragment):
    parser = _PageText()
    parser.feed(fragment)
    parser.close()
    return " ".join("".join(parser.chunks).split())


def _run(arguments, check=True):
    result = subprocess.run(CLI_BASE + arguments, text=True, capture_output=True)
    if check and result.returncode:
        raise AssertionError(
            f"Editor exited with {result.returncode} for {arguments!r}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
    return result


def _json(arguments):
    result = _run(["--json", *arguments])
    return json.loads(result.stdout)


def test_installed_help_from_arbitrary_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    result = _run(["--help"])
    assert result.returncode == 0
    assert "experience" in result.stdout
    assert "site" in result.stdout


def test_json_project_info(real_site, source_data):
    result = _json(["--project", str(real_site), "project", "info"])
    assert result["canonical"] == source_data["config"]["canonical"]
    assert result["title"] == source_data["config"]["title"]
    assert result["counts"] == {
        name: len(source_data[name]) for name in ("experience", "news", "interests")
    }
    assert result["backend"] == "bundle exec jekyll build"


def test_explicit_project_from_parent_directory(real_site, source_data, monkeypatch):
    # The README saves the checkout's absolute path before changing directories.
    common = ["--project", str(real_site)]
    monkeypatch.chdir(real_site.parent)
    assert _json([*common, "experience", "list"]) == source_data["experience"]
    result = _json([*common, "--dry-run", "profile", "set", "--bio", "Research in robotics."])
    assert result["dry_run"] is True
    assert not (real_site.parent / ".wui-cli").exists()


def test_dry_run_profile_is_byte_stable(real_site):
    config = real_site / "_config.yml"
    before = config.read_bytes()
    result = _json(
        [
            "--project",
            str(real_site),
            "--dry-run",
            "profile",
            "set",
            "--bio",
            "Proposed biography",
        ]
    )
    assert result["dry_run"] is True
    assert config.read_bytes() == before


def test_experience_add_update_remove_workflow(real_site, source_data):
    common = ["--project", str(real_site)]
    added = _json(
        [
            *common,
            "experience",
            "add",
            "--lab",
            "TEST Lab",
            "--institution",
            "TEST",
            "--institution-name",
            "Test Institute",
            "--period",
            "2027.01 - Present",
            "--advisor",
            "Test Advisor",
            "--role",
            "Research Assistant (RA)",
        ]
    )
    index = len(source_data["experience"]) + 1
    assert added["index"] == index
    updated = _json([*common, "experience", "update", str(index), "--period", "2027.02 - Present"])
    assert updated["experience"]["period"] == "2027.02 - Present"
    removed = _json([*common, "experience", "remove", str(index), "--yes"])
    assert removed["experience"]["lab"] == "TEST Lab"
    listed = _json([*common, "experience", "list"])
    assert listed == source_data["experience"]


def test_news_history_undo_redo_workflow(real_site):
    common = ["--project", str(real_site)]
    before = _json([*common, "news", "list"])
    _json([*common, "news", "add", "--date", "2026.08", "--text", "CLI released."])
    after = _json([*common, "news", "list"])
    assert after == [{"date": "2026.08", "text": "CLI released."}, *before]
    undone = _json([*common, "history", "undo"])
    assert undone["restored"] == "news add: 2026.08"
    assert _json([*common, "news", "list"]) == before
    redone = _json([*common, "history", "redo"])
    assert redone["restored"] == "news add: 2026.08"
    assert _json([*common, "news", "list"]) == after


@pytest.mark.parametrize("options, layout", [([], "homepage"), (["--published"], "redirect-home")])
def test_build_plan_is_read_only(real_site, options, layout):
    destination = real_site.parent / "planned"
    index = real_site / "index.md"
    before = index.read_bytes()
    result = _json([
        "--project", str(real_site), "--dry-run", "site", "build",
        *options, "--destination", str(destination),
    ])
    assert result["layout"] == layout
    assert result["dry_run"] is True
    assert not destination.exists()
    assert index.read_bytes() == before


def test_real_jekyll_build_backend(real_site, source_data):
    destination = real_site.parent / "academic"
    original = (real_site / "index.md").read_bytes()
    result = _json(["--project", str(real_site), "site", "build", "--destination", str(destination)])
    assert (real_site / "index.md").read_bytes() == original
    assert result["backend"] == "jekyll"
    assert result["layout"] == "homepage"
    index = Path(result["index"])
    assert index == destination / "index.html"
    assert result["index_size"] == index.stat().st_size > 1000
    html = index.read_text(encoding="utf-8")
    assert "window.location.replace(" not in html
    text = _text(html)
    for field in ("title", "bio", "affiliation", "position", "location"):
        assert source_data["config"][field] in text
    for entry in source_data["experience"]:
        assert entry["role"] in text
        if entry.get("logo"):
            assert f'src="{entry["logo"]}"' in html
            assert 'class="experience-logo' in html
        if entry.get("advisor_url"):
            assert f'href="{escape(entry["advisor_url"])}"' in html
    for entry in source_data["news"]:
        # Inline emphasis can wrap a lab name, a title or the role itself.
        assert _text(entry["text"]) in text
    for entry in source_data["interests"]:
        assert entry["topic"] in text


def test_real_jekyll_experience_without_logo_or_advisor_url(real_site):
    common = ["--project", str(real_site)]
    original = (real_site / "index.md").read_bytes()
    _json([*common, "news", "add", "--date", "2027.02", "--text", "News with no artwork"])
    _json([*common, "profile", "set", "--position", "Visitor", "--location", "North Campus"])
    lab = "Research & Design Lab"
    institution = "Test Institute <West>"
    advisor = "A. Example"
    _json([
        *common, "experience", "add", "--lab", lab,
        "--institution", "TEST", "--institution-name", institution,
        "--period", "2027.01 - Present", "--advisor", advisor, "--role", "Visiting student",
    ])
    result = _json([*common, "site", "build"])
    html = Path(result["index"]).read_text(encoding="utf-8")
    assert "Visitor" in _text(html)
    assert "North Campus" in _text(html)
    news = html.split('<ul class="news-list">', 1)[1].split("</ul>", 1)[0]
    (plain,) = [row for row in news.split("</li>") if "News with no artwork" in row]
    assert "<img " not in plain
    articles = html.split('<article class="experience-card">')[1:]
    cards = [part.split("</article>", 1)[0] for part in articles]
    (card,) = [part for part in cards if advisor in part]
    visible = _text(card)
    assert f"{institution} · {lab}" in visible
    assert f"Supervisor: {advisor}" in visible
    assert "Visiting student" in visible
    assert "2027.01 - Present" in visible
    assert "<img " not in card
    assert "<a " not in card
    assert (real_site / "index.md").read_bytes() == original


def test_real_jekyll_published_redirect(real_site):
    before = (real_site / "index.md").read_bytes()
    result = _json(["--project", str(real_site), "site", "build", "--published"])
    assert (real_site / "index.md").read_bytes() == before
    assert result["layout"] == "redirect-home"
    assert "--plugins" not in result["command"]
    index = Path(result["index"])
    assert index == real_site / "_site/index.html"
    html = index.read_text(encoding="utf-8")
    target = "https://yifanliu-ai.github.io/"
    assert f'rel="canonical" href="{target}"' in html
    assert f'http-equiv="refresh" content="0;url={target}"' in html
    assert f'<a href="{target}">yifanliu-ai.github.io</a>' in html
    assert f'window.location.replace("{target}" + window.location.search + window.location.hash)' in html
    assert "homepage-content" not in html


def test_profile_mutation_round_trip_through_jekyll(real_site):
    common = ["--project", str(real_site)]
    before = (real_site / "index.md").read_bytes()
    bio = "Research & teaching <local preview>."
    _json([*common, "profile", "set", "--bio", bio])
    destination = real_site.parent / "profile-build"
    result = _json([*common, "site", "build", "--destination", str(destination)])
    html = Path(result["index"]).read_text(encoding="utf-8")
    assert "Research &amp; teaching &lt;local preview&gt;." in html
    assert bio in _text(html)
    assert (real_site / "index.md").read_bytes() == before
