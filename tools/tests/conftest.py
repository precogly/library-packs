"""Shared helpers for the tool tests. No network, no Django."""

from __future__ import annotations

import sys
from pathlib import Path
from textwrap import dedent

import pytest

TOOLS_DIR = Path(__file__).resolve().parent.parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from build_release import FOLDER_BY_PACK_TYPE  # noqa: E402

TYPE_BY_FOLDER = {folder: pack_type for pack_type, folder in FOLDER_BY_PACK_TYPE.items()}


def write_pack(
    packs_dir: Path,
    category: str,
    slug: str,
    *,
    version: str | None = None,
    pack_slug: str | None = None,
    pack_type: str | None = None,
    extra_pack_lines: str = "",
) -> Path:
    """Write a minimal pack at packs_dir/<folder>/<slug> and return its folder."""
    pack_dir = packs_dir / category / slug
    pack_dir.mkdir(parents=True, exist_ok=True)
    pack_type = pack_type or TYPE_BY_FOLDER.get(category, "components")
    version_line = f"  version: {version}\n" if version else ""
    (pack_dir / "pack.yaml").write_text(
        dedent(
            f"""\
            pack:
              schema_version: 1
              slug: {pack_slug or slug}
              name: {slug.title()}
              pack_type: {pack_type}
            """
        )
        + version_line
        + extra_pack_lines,
        encoding="utf-8",
    )
    return pack_dir


@pytest.fixture
def packs_dir(tmp_path: Path) -> Path:
    folder = tmp_path / "packs"
    folder.mkdir()
    return folder
