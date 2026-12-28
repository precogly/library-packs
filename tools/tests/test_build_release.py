from __future__ import annotations

import hashlib
import json
import tarfile
from pathlib import Path

import pytest
import yaml
from build_release import build_release, content_digest, main, set_pack_version
from conftest import write_pack


def make_component_library(packs_dir: Path) -> Path:
    pack_dir = write_pack(
        packs_dir,
        "component-libraries",
        "aws",
        extra_pack_lines=(
            "  description: A small test pack.\n"
            "  author: Tester\n"
            "  depends_on:\n"
            "    - component-libraries/ai\n"
            "  links_to:\n"
            "    - taxonomies/stride-taxonomy\n"
            "    - cwe\n"
        ),
    )
    (pack_dir / "components.yaml").write_text(
        "components:\n  - id: s3\n  - id: lambda\n  - id: sqs\n"
    )
    (pack_dir / "threats.yaml").write_text("threats:\n  - id: t1\n  - id: t2\n")
    (pack_dir / "countermeasures.yaml").write_text("countermeasures:\n  - id: c1\n")
    (pack_dir / "icons").mkdir()
    (pack_dir / "icons" / "s3.svg").write_text("<svg/>")
    (pack_dir / ".DS_Store").write_bytes(b"\x00")
    return pack_dir


def test_catalog_fields_and_counts(packs_dir: Path, tmp_path: Path):
    make_component_library(packs_dir)
    taxonomy_dir = write_pack(packs_dir, "taxonomies", "stride-taxonomy")
    (taxonomy_dir / "taxonomy.yaml").write_text(
        "taxonomies:\n  - slug: stride\n    entries: []\n"
    )
    output_dir = tmp_path / "dist"

    catalog = build_release("v2026.11.0", packs_dir, output_dir)

    written_catalog = json.loads((output_dir / "catalog.json").read_text())
    assert written_catalog == catalog
    assert catalog["catalogVersion"] == 1
    assert catalog["release"] == "v2026.11.0"
    assert [entry["path"] for entry in catalog["packs"]] == [
        "component-libraries/aws",
        "taxonomies/stride-taxonomy",
    ]
    aws_entry, stride_entry = catalog["packs"]
    expected_subset = {
        "slug": "aws",
        "name": "Aws",
        "description": "A small test pack.",
        "version": "2026.11.0",
        "packType": "components",
        "schemaVersion": 1,
        "author": "Tester",
        "componentCount": 3,
        "threatCount": 2,
        "countermeasureCount": 1,
        "taxonomyCount": 0,
        "dependsOn": ["component-libraries/ai"],
        "linksTo": ["taxonomies/stride-taxonomy", "cwe"],
        "archive": "component-libraries__aws-2026.11.0.tar.gz",
    }
    assert {key: aws_entry[key] for key in expected_subset} == expected_subset
    assert stride_entry["taxonomyCount"] == 1
    assert stride_entry["dependsOn"] == []
    assert stride_entry["linksTo"] == []
    assert "tags" not in aws_entry


def test_defaults_match_the_app(packs_dir: Path, tmp_path: Path):
    pack_dir = packs_dir / "requirements" / "bare"
    pack_dir.mkdir(parents=True)
    (pack_dir / "pack.yaml").write_text("pack:\n  slug: bare\n  pack_type: requirements\n")
    catalog = build_release("v1", packs_dir, tmp_path / "dist")
    entry = catalog["packs"][0]
    assert entry["name"] == "bare"
    assert entry["description"] == ""
    assert entry["version"] == "1"
    assert entry["packType"] == "requirements"
    assert entry["schemaVersion"] == 1
    assert entry["author"] == ""
    assert entry["archive"] == "requirements__bare-1.tar.gz"


@pytest.mark.parametrize("pack_type", ["requirements", "full"])
def test_a_pack_in_the_wrong_folder_is_refused(
    packs_dir: Path, tmp_path: Path, pack_type: str
):
    write_pack(packs_dir, "taxonomies", "cwe", pack_type=pack_type)
    with pytest.raises(ValueError, match="does not belong in the folder taxonomies/"):
        build_release("v1", packs_dir, tmp_path / "dist")


def test_every_hash_and_size_matches_its_archive(packs_dir: Path, tmp_path: Path):
    make_component_library(packs_dir)
    write_pack(packs_dir, "taxonomies", "cwe")
    output_dir = tmp_path / "dist"
    catalog = build_release("v1", packs_dir, output_dir)
    assert len(catalog["packs"]) == 2
    for entry in catalog["packs"]:
        archive_bytes = (output_dir / entry["archive"]).read_bytes()
        assert entry["archiveSize"] == len(archive_bytes)
        assert entry["sha256"] == hashlib.sha256(archive_bytes).hexdigest()
    written_files = sorted(path.name for path in output_dir.iterdir())
    assert written_files == sorted(
        ["catalog.json"] + [entry["archive"] for entry in catalog["packs"]]
    )


def test_an_archive_unpacks_to_the_slug_folder(packs_dir: Path, tmp_path: Path):
    make_component_library(packs_dir)
    output_dir = tmp_path / "dist"
    build_release("v1", packs_dir, output_dir)
    with tarfile.open(output_dir / "component-libraries__aws-1.tar.gz") as archive:
        members = archive.getmembers()
        member_names = [member.name for member in members]
        assert member_names == sorted(member_names)
        assert all(name.split("/")[0] == "aws" for name in member_names)
        assert ".DS_Store" not in " ".join(member_names)
        assert all(member.isfile() or member.isdir() for member in members)
        assert all(member.uid == 0 and member.uname == "" for member in members)
        unpack_dir = tmp_path / "unpacked"
        archive.extractall(unpack_dir, filter="data")
    assert (unpack_dir / "aws" / "pack.yaml").is_file()
    assert (unpack_dir / "aws" / "icons" / "s3.svg").read_text() == "<svg/>"


def test_main_writes_the_output(packs_dir: Path, tmp_path: Path):
    write_pack(packs_dir, "taxonomies", "cwe")
    output_dir = tmp_path / "dist"
    assert (
        main(
            [
                "--tag",
                "v2026.11.0",
                "--packs-dir",
                str(packs_dir),
                "--output-dir",
                str(output_dir),
            ]
        )
        == 0
    )
    assert (output_dir / "catalog.json").exists()
    assert main(["--tag", "v1", "--packs-dir", str(tmp_path / "missing")]) == 1


def test_counts_for_requirements_taxonomies_and_templates(packs_dir: Path, tmp_path: Path):
    standard_dir = write_pack(
        packs_dir,
        "requirements",
        "cra",
        extra_pack_lines=(
            "frameworks:\n"
            "- slug: cra-2024\n"
            "  requirements:\n"
            "  - {section_code: A1}\n"
            "  - {section_code: A2}\n"
            "- slug: cra-annex\n"
            "  requirements:\n"
            "  - {section_code: B1}\n"
        ),
    )
    taxonomy_dir = write_pack(packs_dir, "taxonomies", "cwe")
    (taxonomy_dir / "taxonomy.yaml").write_text(
        "taxonomies:\n"
        "  - slug: cwe\n"
        "    entries: [{external_id: CWE-1}, {external_id: CWE-2}, {external_id: CWE-3}]\n"
    )
    library_dir = write_pack(packs_dir, "component-libraries", "aws")
    (library_dir / "dfd-templates").mkdir()
    (library_dir / "dfd-templates" / "one.yaml").write_text("template: {slug: one}\n")
    (library_dir / "dfd-templates" / "two.yaml").write_text("template: {slug: two}\n")
    assert standard_dir.exists()

    catalog = build_release("v1", packs_dir, tmp_path / "dist")
    counts = {
        entry["slug"]: (
            entry["frameworkCount"],
            entry["requirementCount"],
            entry["taxonomyEntryCount"],
            entry["templateCount"],
        )
        for entry in catalog["packs"]
    }

    assert counts == {
        "cra": (2, 3, 0, 0),
        "cwe": (0, 0, 3, 0),
        "aws": (0, 0, 0, 2),
    }


def archived_pack_yaml(output_dir: Path, entry: dict) -> str:
    with tarfile.open(output_dir / entry["archive"]) as archive:
        return archive.extractfile(f"{entry['slug']}/pack.yaml").read().decode("utf-8")


def test_versions_follow_content(packs_dir: Path, tmp_path: Path):
    write_pack(packs_dir, "taxonomies", "cwe")
    library_dir = make_component_library(packs_dir)
    source_pack_yaml = (library_dir / "pack.yaml").read_text()
    first_dir = tmp_path / "first"
    first_catalog = build_release("v2026.12.27.1", packs_dir, first_dir)
    assert {entry["version"] for entry in first_catalog["packs"]} == {"2026.12.27.1"}

    (library_dir / "threats.yaml").write_text("threats:\n  - id: t1\n")
    second_dir = tmp_path / "second"
    assert (
        main(
            [
                "--tag",
                "v2026.12.28.1",
                "--packs-dir",
                str(packs_dir),
                "--output-dir",
                str(second_dir),
                "--previous-catalog",
                str(first_dir / "catalog.json"),
            ]
        )
        == 0
    )
    second_catalog = json.loads((second_dir / "catalog.json").read_text())
    changed_entry, unchanged_entry = second_catalog["packs"]
    assert unchanged_entry["version"] == "2026.12.27.1"
    assert unchanged_entry["contentDigest"] == first_catalog["packs"][1]["contentDigest"]
    assert changed_entry["version"] == "2026.12.28.1"
    assert changed_entry["contentDigest"] != first_catalog["packs"][0]["contentDigest"]
    for entry in second_catalog["packs"]:
        assert entry["archive"].endswith(f"-{entry['version']}.tar.gz")
        archived_pack = yaml.safe_load(archived_pack_yaml(second_dir, entry))["pack"]
        assert archived_pack["version"] == entry["version"]
    assert (library_dir / "pack.yaml").read_text() == source_pack_yaml


def test_content_digest_ignores_only_the_pack_version(packs_dir: Path):
    pack_dir = write_pack(
        packs_dir,
        "requirements",
        "cra",
        extra_pack_lines="frameworks:\n- slug: cra-2024\n  version: '2024'\n",
    )
    pack_yaml = pack_dir / "pack.yaml"
    digest_without_version = content_digest(pack_dir)
    pack_yaml.write_text(set_pack_version(pack_yaml.read_text(), "2026.12.27.1"))
    assert content_digest(pack_dir) == digest_without_version
    pack_yaml.write_text(pack_yaml.read_text().replace("'2024'", "'2025'"))
    assert content_digest(pack_dir) != digest_without_version


def test_setting_the_version_keeps_comments_and_other_versions():
    source_text = (
        "# top\npack:\n  slug: a  # why\n  version: 1.0.0\n\n"
        "frameworks:\n- slug: f\n  version: '2'\n"
    )
    assert set_pack_version(source_text, "2026.12.27.1") == (
        "# top\npack:\n  version: '2026.12.27.1'\n  slug: a  # why\n\n"
        "frameworks:\n- slug: f\n  version: '2'\n"
    )
