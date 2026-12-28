# /// script
# requires-python = ">=3.12"
# dependencies = ["pyyaml>=6,<7"]
# ///
"""Build a release: one archive per pack plus catalog.json.

The app reads catalog.json to list the packs, then downloads one archive when a
user previews or imports that pack. The format is described in
docs/catalog-format.md.

Pack files in this repo carry no version. A pack's version is the release in
which its content last changed, and is written into the archive's pack.yaml.

Usage:
    uv run tools/build_release.py --tag v2026.12.27.1 --packs-dir packs --output-dir dist \
        [--previous-catalog previous/catalog.json]

Run tools/check_pack_files.py first. This script trusts the layout it checks.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import sys
import tarfile
from pathlib import Path

import yaml

CATALOG_VERSION = 1
CATALOG_FILE_NAME = "catalog.json"

# The folder each type of pack sits in.
FOLDER_BY_PACK_TYPE = {
    "components": "component-libraries",
    "requirements": "requirements",
    "taxonomy": "taxonomies",
}


def _list_length(file_path: Path, key: str) -> int:
    """Count the items under one key, the way the app counts them.

    Mirrors _count_items_in_file in the app's apps/packs/services.py: a missing
    or unreadable file counts as 0.
    """
    if not file_path.exists():
        return 0
    try:
        document = yaml.safe_load(file_path.read_text(encoding="utf-8")) or {}
        return len(document.get(key, []))
    except Exception:
        return 0


def _read_yaml(file_path: Path) -> dict:
    if not file_path.exists():
        return {}
    try:
        return yaml.safe_load(file_path.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def _nested_count(document: dict, outer_key: str, inner_key: str) -> tuple[int, int]:
    """(number of outer items, total of their inner lists), e.g. frameworks and requirements."""
    outer_items = document.get(outer_key) or []
    if not isinstance(outer_items, list):
        return 0, 0
    inner_total = sum(
        len(item.get(inner_key) or []) for item in outer_items if isinstance(item, dict)
    )
    return len(outer_items), inner_total


def find_pack_dirs(packs_dir: Path) -> list[Path]:
    """Every packs/<folder>/<slug> folder that holds a pack.yaml, sorted."""
    return sorted(pack_yaml.parent for pack_yaml in packs_dir.glob("*/*/pack.yaml"))


def _archive_member_filter(member: tarfile.TarInfo) -> tarfile.TarInfo:
    """Drop the builder's user and group, and set plain permissions."""
    member.uid = 0
    member.gid = 0
    member.uname = ""
    member.gname = ""
    member.mode = 0o755 if member.isdir() else 0o644
    return member


def _files_to_archive(pack_dir: Path) -> list[Path]:
    """The pack folder's subfolders and files, sorted, without hidden entries."""
    entries = []
    for entry in sorted(pack_dir.rglob("*")):
        relative_parts = entry.relative_to(pack_dir).parts
        if any(part.startswith(".") for part in relative_parts):
            continue
        if entry.is_dir() or entry.is_file():
            entries.append(entry)
    return entries


def _split_pack_section(pack_yaml_text: str) -> tuple[list[str], int, int, str]:
    """(lines, first and end index of the keys under `pack:`, their indentation).

    Edits are made to the text so comments and formatting survive.
    """
    lines = pack_yaml_text.splitlines(keepends=True)
    for header_index, line in enumerate(lines):
        if re.match(r"pack:\s*(#.*)?$", line):
            break
    else:
        raise ValueError("pack.yaml needs a `pack:` section written as a block")
    start_index = header_index + 1
    end_index = start_index
    indentation = ""
    while end_index < len(lines):
        content = lines[end_index].strip()
        if content and not content.startswith("#"):
            if not lines[end_index][0].isspace():
                break
            if not indentation:
                indentation = re.match(r"\s*", lines[end_index]).group()
        end_index += 1
    return lines, start_index, end_index, indentation


def set_pack_version(pack_yaml_text: str, pack_version: str | None) -> str:
    """pack.yaml with pack.version set to the given value, or removed for None."""
    lines, start_index, end_index, indentation = _split_pack_section(pack_yaml_text)
    kept_lines = [
        line
        for line in lines[start_index:end_index]
        if not line.startswith(f"{indentation}version:")
    ]
    if pack_version is not None:
        kept_lines.insert(0, f"{indentation}version: '{pack_version}'\n")
    return "".join(lines[:start_index] + kept_lines + lines[end_index:])


def content_digest(pack_dir: Path) -> str:
    """SHA-256 over the archived files' paths and bytes, ignoring pack.version."""
    digest = hashlib.sha256()
    for entry in _files_to_archive(pack_dir):
        if not entry.is_file():
            continue
        relative_path = entry.relative_to(pack_dir).as_posix()
        content = entry.read_bytes()
        if relative_path == "pack.yaml":
            content = set_pack_version(content.decode("utf-8"), None).encode("utf-8")
        digest.update(f"{relative_path}\0{len(content)}\0".encode("utf-8"))
        digest.update(content)
    return digest.hexdigest()


def write_pack_archive(pack_dir: Path, archive_path: Path, pack_version: str) -> None:
    """Write a .tar.gz whose paths start at the pack folder (aws/pack.yaml).

    The archived pack.yaml carries pack_version; the source file is not touched.
    """
    with tarfile.open(archive_path, "w:gz") as archive:
        archive.add(
            pack_dir,
            arcname=pack_dir.name,
            recursive=False,
            filter=_archive_member_filter,
        )
        for entry in _files_to_archive(pack_dir):
            archive_name = f"{pack_dir.name}/{entry.relative_to(pack_dir).as_posix()}"
            if entry == pack_dir / "pack.yaml":
                content = set_pack_version(
                    entry.read_text(encoding="utf-8"), pack_version
                ).encode("utf-8")
                member = archive.gettarinfo(entry, arcname=archive_name)
                member.size = len(content)
                archive.addfile(_archive_member_filter(member), io.BytesIO(content))
                continue
            archive.add(
                entry,
                arcname=archive_name,
                recursive=False,
                filter=_archive_member_filter,
            )


def _sha256_of(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as archive_file:
        for chunk in iter(lambda: archive_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def catalog_entry_for(
    pack_dir: Path,
    packs_dir: Path,
    output_dir: Path,
    release_version: str,
    previous_entries_by_slug: dict[str, dict],
) -> dict:
    """Build one pack's archive and return its catalog entry.

    Field defaults match _discover_pack in the app's apps/packs/services.py.
    """
    pack_document = yaml.safe_load((pack_dir / "pack.yaml").read_text(encoding="utf-8"))
    pack_meta = (pack_document or {}).get("pack") or {}
    pack_slug = pack_meta.get("slug", pack_dir.name)
    pack_type = pack_meta.get("pack_type")
    if FOLDER_BY_PACK_TYPE.get(pack_type) != pack_dir.parent.name:
        raise ValueError(
            f"{pack_dir.relative_to(packs_dir)}: pack_type {pack_type!r} does not "
            f"belong in the folder {pack_dir.parent.name}/"
        )
    pack_digest = content_digest(pack_dir)
    previous_entry = previous_entries_by_slug.get(pack_slug) or {}
    pack_version = release_version
    if previous_entry.get("contentDigest") == pack_digest:
        pack_version = previous_entry["version"]
    category = pack_dir.parent.name
    archive_name = f"{category}__{pack_slug}-{pack_version}.tar.gz"
    archive_path = output_dir / archive_name

    write_pack_archive(pack_dir, archive_path, pack_version)
    framework_count, requirement_count = _nested_count(pack_document or {}, "frameworks", "requirements")
    _, taxonomy_entry_count = _nested_count(
        _read_yaml(pack_dir / "taxonomy.yaml"), "taxonomies", "entries"
    )
    template_count = len(list((pack_dir / "dfd-templates").glob("*.yaml")))

    return {
        "slug": pack_slug,
        "path": pack_dir.relative_to(packs_dir).as_posix(),
        "name": pack_meta.get("name", pack_slug),
        "description": pack_meta.get("description", ""),
        "version": pack_version,
        "contentDigest": pack_digest,
        "packType": pack_type,
        "schemaVersion": pack_meta.get("schema_version", 1),
        "author": pack_meta.get("author", ""),
        "componentCount": _list_length(pack_dir / "components.yaml", "components"),
        "threatCount": _list_length(pack_dir / "threats.yaml", "threats"),
        "countermeasureCount": _list_length(
            pack_dir / "countermeasures.yaml", "countermeasures"
        ),
        "taxonomyCount": _list_length(pack_dir / "taxonomy.yaml", "taxonomies"),
        "taxonomyEntryCount": taxonomy_entry_count,
        "frameworkCount": framework_count,
        "requirementCount": requirement_count,
        "templateCount": template_count,
        "dependsOn": pack_meta.get("depends_on") or [],
        "linksTo": pack_meta.get("links_to") or [],
        "archive": archive_name,
        "archiveSize": archive_path.stat().st_size,
        "sha256": _sha256_of(archive_path),
    }


def build_release(
    release_tag: str,
    packs_dir: Path,
    output_dir: Path,
    previous_catalog: dict | None = None,
) -> dict:
    """Write every pack archive and catalog.json into output_dir. Returns the catalog."""
    release_version = release_tag.removeprefix("v")
    previous_entries_by_slug = {
        entry["slug"]: entry for entry in (previous_catalog or {}).get("packs", [])
    }
    packs_dir = packs_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    catalog_entries = [
        catalog_entry_for(
            pack_dir, packs_dir, output_dir, release_version, previous_entries_by_slug
        )
        for pack_dir in find_pack_dirs(packs_dir)
    ]
    catalog_entries.sort(key=lambda entry: entry["path"])
    catalog = {
        "catalogVersion": CATALOG_VERSION,
        "release": release_tag,
        "packs": catalog_entries,
    }
    (output_dir / CATALOG_FILE_NAME).write_text(
        json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return catalog


def main(argument_list: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--tag", required=True, help="release tag, for example v2026.12.27.1")
    parser.add_argument("--packs-dir", type=Path, default=Path("packs"))
    parser.add_argument("--output-dir", type=Path, default=Path("dist"))
    parser.add_argument(
        "--previous-catalog",
        type=Path,
        help="catalog.json of the last release; unchanged packs keep its version",
    )
    arguments = parser.parse_args(argument_list)
    if not arguments.packs_dir.is_dir():
        print(f"packs folder not found: {arguments.packs_dir}")
        return 1
    previous_catalog = None
    if arguments.previous_catalog is not None:
        previous_catalog = json.loads(
            arguments.previous_catalog.read_text(encoding="utf-8")
        )
    catalog = build_release(
        arguments.tag, arguments.packs_dir, arguments.output_dir, previous_catalog
    )
    print(
        f"Wrote {len(catalog['packs'])} pack archives and {CATALOG_FILE_NAME} "
        f"to {arguments.output_dir}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
