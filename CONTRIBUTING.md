# Contributing packs

Thanks for helping grow the library. A pack is read by security teams who make
decisions from it, so a review here cares most about sources and accuracy.

Packs for Precogly v0.6.0 live on the `v0.6.0` branch: open your pull request
against it. A merged pull request is released at once: every Precogly v0.6 install
sees the change on its Libraries page within minutes. Review is the only gate.

The project's [security policy](https://github.com/precogly/precogly/blob/main/SECURITY.md)
applies here. Report a security problem in a pack (for example a file that should
not pass the checks) the way the security policy says, not in a public issue.

The app's own [contributing guide](https://github.com/precogly/precogly/blob/main/CONTRIBUTING.md)
also applies: human review of everything you submit, conventional commit PR
titles, and the Contributor License Agreement, which CLA Assistant asks you to
accept on your first pull request.

## What a review looks for

- **Sources.** Each new or changed threat, countermeasure, requirement and
  mapping cites where it comes from. A link in the PR description is fine.
- **Licence.** Say what licence or terms the source has, and that they allow
  this use.
- **Checkable mappings.** A reviewer must be able to check a mapping (threat to
  CWE, countermeasure to ASVS) against the cited source.
- **Full mappings only.** Link a control to a requirement only when it fully
  meets it.
- **Only known fields.** The app refuses a field it does not know.
- **No `version` in `pack.yaml`.** The release tool sets it from the release in
  which the pack last changed.
- **One pack per PR** where possible. It keeps reviews short.
- **No `demo-` slugs.** That prefix is reserved for the packs bundled with the app.

The [authoring guide](docs/authoring-guide.md) describes every file and field.

## What CI checks

The `Validate` workflow runs on every pull request:

1. **`files`**
   - the tests of the tools in `tools/`,
   - `tools/check_pack_files.py`: only `.yaml`, `.yml`, `.svg` and `.md`
     files, no symlinks, YAML that parses, no script or external links in SVG,
     files up to 2 MB and packs up to 20 MB, packs at
     `packs/<folder>/<slug>/` in the folder for their type, the slug equal to the
     folder name, unique slugs, `links_to` naming exactly the packs the join files
     point at, no `pack.version`, and framework `kind` values from the known list.
2. **`validate`** (required): builds the packs as a release would, imports every
   one, in dependency order, into a pinned version of the Precogly app and runs
   its validator. Errors and warnings both fail.

## Running the checks locally

You need [uv](https://docs.astral.sh/uv/). It installs PyYAML for each script.

```
uv run tools/check_pack_files.py
uvx --with 'pyyaml>=6,<7' --from 'pytest>=8,<9' pytest tools/tests
```

`check_pack_files.py` reads the files git tracks, so `git add` new or moved files
first.

To run the app's validator, clone `precogly/precogly` next to this repo. The app
needs `pack.version`, so it checks built packs, not the source files. In this repo:

```
uv run tools/build_release.py --tag v0000.00.00.0 --packs-dir packs --output-dir dist
for archive in dist/*.tar.gz; do
  folder=$(basename "$archive"); folder=${folder%%__*}
  mkdir -p "dist/built/packs/$folder"
  tar -xzf "$archive" -C "dist/built/packs/$folder"
done
```

Then in the app clone:

```
docker compose -f docker-compose.dev.yml up -d db
docker compose -f docker-compose.dev.yml run --rm \
  -e LIBRARIES_PATH=/packs-under-test \
  -v "$PWD/../library-packs/dist/built:/packs-under-test:ro" \
  backend python -m pytest apps/packs/test_shipped_packs_validate.py
```

To see your pack in the app, follow "Trying a pack locally" in the [README](README.md).
