"""Verify command selection and output checks offline, separately from the Ruby tests."""
from pathlib import Path
from subprocess import CompletedProcess

import pytest

from cli_anything.wui_homepage.utils import jekyll_backend as backend


@pytest.mark.parametrize("published", [True, False])
def test_build_command_loads_the_local_plugin_only_for_academic_preview(real_site, monkeypatch, published):
    destination = real_site.parent / "preview directory"
    index = real_site / "index.md"
    original = index.read_bytes()
    monkeypatch.setattr(backend, "find_bundle", lambda: "bundle")

    def record_command(command, *, cwd, text, capture_output):
        assert cwd == real_site
        assert command[:8] == [
            "bundle", "exec", "jekyll", "build", "--source", str(real_site),
            "--destination", str(destination),
        ]
        if published:
            assert "--plugins" not in command
            output = (real_site / "_layouts/redirect-home.html").read_text(encoding="utf-8")
        else:
            assert command[8] == "--plugins"
            assert (Path(command[9]) / "homepage.rb").is_file()
            output = '<section class="homepage-content">News Experience Research Interests</section>'
        destination.mkdir()
        (destination / "index.html").write_text(output, encoding="utf-8")
        return CompletedProcess(command, 0, stdout="", stderr="")

    monkeypatch.setattr(backend.subprocess, "run", record_command)
    result = backend.build_site(real_site, destination, published=published)
    assert result["layout"] == ("redirect-home" if published else "homepage")
    assert index.read_bytes() == original


def test_preview_and_public_homepage_are_distinct(real_site):
    redirect = (real_site / "_layouts/redirect-home.html").read_text(encoding="utf-8")
    with pytest.raises(backend.BackendError, match="public redirect"):
        backend.verify_site(redirect, published=False)
    with pytest.raises(backend.BackendError, match="canonical"):
        backend.verify_site("News Experience Research Interests", published=True)
    with pytest.raises(backend.BackendError, match="redirect"):
        backend.verify_site(redirect.replace(" + window.location.hash", ""), published=True)
    with pytest.raises(backend.BackendError, match="Research Interests"):
        backend.verify_site('<section class="homepage-content">News Experience</section>', published=False)


def test_build_does_not_clean_project_files(real_site, monkeypatch):
    monkeypatch.setattr(backend, "find_bundle", lambda: pytest.fail("Must reject before running Bundler"))
    for path in (real_site, real_site.parent, real_site / "_data", real_site / "_layouts"):
        with pytest.raises(backend.BackendError, match="build directory"):
            backend.build_site(real_site, path)
    (real_site / "_site").symlink_to(real_site, target_is_directory=True)
    with pytest.raises(backend.BackendError, match="build directory"):
        backend.build_site(real_site)
