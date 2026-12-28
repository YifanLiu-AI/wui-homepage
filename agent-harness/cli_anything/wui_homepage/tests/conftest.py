"""Homepages for tests are disposable copies of the checked-in YAML and templates."""
from pathlib import Path
import shutil

import pytest
from ruamel.yaml import YAML


ROOT = Path(__file__).resolve().parents[4]


@pytest.fixture
def source_data():
    yaml = YAML(typ="safe")
    data = {"config": yaml.load(ROOT / "_config.yml")}
    for name in ("experience", "news", "interests"):
        data[name] = yaml.load(ROOT / "_data" / f"{name}.yml") or []
    return data


@pytest.fixture
def site_root(tmp_path):
    root = tmp_path / "homepage"
    root.mkdir()
    for relative in ("_config.yml", "index.md", "Gemfile"):
        shutil.copy2(ROOT / relative, root / relative)
    shutil.copytree(ROOT / "_data", root / "_data")
    return root


@pytest.fixture
def real_site(site_root):
    for relative in ("_layouts", "_includes", "_sass"):
        shutil.copytree(ROOT / relative, site_root / relative)
    if (ROOT / "Gemfile.lock").is_file():
        shutil.copy2(ROOT / "Gemfile.lock", site_root / "Gemfile.lock")
    if (ROOT / "vendor").is_dir():
        (site_root / "vendor").symlink_to(ROOT / "vendor", target_is_directory=True)
    if (ROOT / ".bundle/config").is_file():
        (site_root / ".bundle").mkdir()
        shutil.copy2(ROOT / ".bundle/config", site_root / ".bundle/config")
    return site_root
