import shutil
import subprocess
import time
from pathlib import Path


class BackendError(RuntimeError):
    pass


def find_bundle() -> str:
    executable = shutil.which("bundle")
    if executable:
        return executable
    raise BackendError(
        "Bundler is not installed. Install Ruby and run: gem install bundler"
    )


def site_status(root: Path) -> dict:
    required = [
        "_config.yml",
        "index.md",
        "_data/experience.yml",
        "_data/news.yml",
        "_data/interests.yml",
        "Gemfile",
    ]
    files = {relative: (root / relative).is_file() for relative in required}
    try:
        git = subprocess.run(
            ["git", "status", "--short", "--branch"],
            cwd=root,
            text=True,
            capture_output=True,
            check=True,
        ).stdout.strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        git = None
    return {
        "project": str(root),
        "valid": all(files.values()),
        "files": files,
        "bundle": shutil.which("bundle"),
        "git": git,
    }


def verify_site(html: str, *, published: bool) -> None:
    if published:
        target = "https://yifanliu-ai.github.io/"
        expected = {
            "canonical": f'rel="canonical" href="{target}"',
            "refresh": f'http-equiv="refresh" content="0;url={target}"',
            "link": f'<a href="{target}"',
            "redirect": f'window.location.replace("{target}" + window.location.search + window.location.hash)',
        }
    else:
        if "window.location.replace(" in html:
            raise BackendError("Expected the academic homepage, got the public redirect")
        expected = {
            "academic layout": 'class="homepage-content"',
            "News": "News",
            "Experience": "Experience",
            "Research Interests": "Research Interests",
        }
    missing = [label for label, fragment in expected.items() if fragment not in html]
    if missing:
        raise BackendError(f"Generated homepage is missing: {', '.join(missing)}")


def build_directory(root: Path, destination: str | Path | None = None) -> Path:
    """Jekyll cleans its destination. Keep source files out of that directory."""
    root = root.resolve()
    output = (Path(destination).expanduser() if destination else root / "_site").resolve()
    if output == root or output in root.parents:
        raise BackendError("Choose a build directory separate from the project and its parents")
    source_dirs = {
        "_data", "_includes", "_layouts", "_sass", "assets", "agent-harness",
        "skills", "docs", ".git", ".github", ".wui-cli",
    }
    if output.is_relative_to(root) and output.relative_to(root).parts[0] in source_dirs:
        raise BackendError("Choose a separate build directory outside the source folders")
    return output


def build_site(
    root: Path, destination: str | Path | None = None, *, published: bool = False
) -> dict:
    output = build_directory(root, destination)
    bundle = find_bundle()
    command = [
        bundle,
        "exec",
        "jekyll",
        "build",
        "--source",
        str(root),
        "--destination",
        str(output),
    ]
    if not published:
        # This plugin belongs to the installed CLI. GitHub Pages never loads it.
        plugins = Path(__file__).resolve().parent / "preview"
        if not (plugins / "homepage.rb").is_file():
            raise BackendError("The local preview plugin is missing. Reinstall the CLI from agent-harness.")
        command.extend(["--plugins", str(plugins)])
    started = time.monotonic()
    result = subprocess.run(command, cwd=root, text=True, capture_output=True)
    duration = time.monotonic() - started
    if result.returncode != 0:
        message = (result.stderr or result.stdout).strip()
        raise BackendError(f"Jekyll build failed ({result.returncode}):\n{message}")

    index = output / "index.html"
    if not index.is_file() or index.stat().st_size == 0:
        raise BackendError(f"Jekyll exited successfully but did not create {index}")
    html = index.read_text(encoding="utf-8")
    verify_site(html, published=published)
    return {
        "layout": "redirect-home" if published else "homepage",
        "backend": "jekyll",
        "command": command,
        "destination": str(output),
        "index": str(index),
        "index_size": index.stat().st_size,
        "duration_seconds": round(duration, 3),
        "stdout": result.stdout.strip(),
    }
