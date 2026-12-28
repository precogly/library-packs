# Catalog format

This describes the releases for Precogly v0.6.0, made from the `v0.6.0` branch.
Each one publishes a `catalog.json` and one archive per pack.
The Precogly app reads `catalog.json` to list the packs on its Libraries page.
It downloads an archive only when someone previews, validates or imports that pack.

`tools/build_release.py` writes both. The release workflow runs it on every
push to `v0.6.0` that changes `packs/` or `tools/`, and:

1. publishes a new release named by date, `v2026.12.27.1`, then
   `v2026.12.27.2` for a second one that day, holding `catalog.json` and every
   archive;
2. then puts the same `catalog.json` on the fixed release `catalog-v0.6`.

The app reads
`https://github.com/precogly/library-packs/releases/download/catalog-v0.6/catalog.json`.

None of these releases is marked latest. Precogly v0.5 reads the catalog of the
latest release, which must stay a v0.5 one.

## Files in a release

| File | What it is |
| --- | --- |
| `catalog.json` | The list of packs, described below. |
| `<folder>__<slug>-<version>.tar.gz` | One pack. Example: `component-libraries__aws-2026.12.27.1.tar.gz`. |

The fixed release `catalog-v0.6` holds only `catalog.json`. The app takes each
archive from the dated release the catalog names, so a release published between
reading the list and downloading a pack cannot mix two releases:

- For a catalog read from `.../releases/download/catalog-v0.6/catalog.json`, the
  archive comes from `.../releases/download/<release>/<archive>`, with
  `release` taken from the catalog.
- For a copy hosted elsewhere, the archive comes from the same folder as
  `catalog.json`: the app replaces the file name in the address with the
  `archive` value.

## Pack versions

A pack's version is the release in which it last changed: the tag without `v`,
such as `2026.12.27.1`. Pack files in this repo have no `version`.

`contentDigest` is a SHA-256 over the pack's archived files (sorted relative
paths and their bytes), ignoring `pack.version`. The release tool reads the
previous catalog (`--previous-catalog`). A pack with the same slug and digest
keeps its version; any other pack gets this release's. The chosen version is
written into the archive's `pack.yaml`, so the archive name, the catalog entry
and `pack.yaml` agree.

## `catalog.json`

```json
{
  "catalogVersion": 1,
  "release": "v2026.12.28.1",
  "packs": [
    {
      "slug": "azure",
      "path": "component-libraries/azure",
      "name": "Azure Technologies",
      "description": "Microsoft Azure cloud components for threat modeling diagrams",
      "version": "2026.12.27.1",
      "contentDigest": "64 lowercase hex characters",
      "packType": "components",
      "schemaVersion": 1,
      "author": "Precogly",
      "componentCount": 45,
      "threatCount": 0,
      "countermeasureCount": 0,
      "taxonomyCount": 0,
      "dependsOn": [],
      "linksTo": [],
      "archive": "component-libraries__azure-2026.12.27.1.tar.gz",
      "archiveSize": 23456,
      "sha256": "64 lowercase hex characters"
    }
  ]
}
```

### Top-level fields

| Field | Meaning |
| --- | --- |
| `catalogVersion` | The format version. It is `1`. It goes up on any breaking change to this file or to the archives. The app refuses a catalog with a version it does not know. |
| `release` | The release tag the catalog was built for. Letters, digits, `.`, `_` and `-` only, starting with a letter or digit, at most 64 characters. The app refuses anything else. |
| `packs` | One entry per pack, sorted by `path`. |

### Pack fields

| Field | From | Default when `pack.yaml` leaves it out |
| --- | --- | --- |
| `slug` | `pack.slug` | the folder name |
| `path` | `<folder>/<slug>`, the folder under `packs/` | |
| `name` | `pack.name` | the slug |
| `description` | `pack.description` | empty |
| `version` | set by the release tool, see [Pack versions](#pack-versions) | |
| `contentDigest` | see [Pack versions](#pack-versions) | |
| `packType` | `pack.pack_type`: `components`, `requirements` or `taxonomy` | none: the release tool refuses a pack whose type and folder differ |
| `schemaVersion` | `pack.schema_version` | `1` |
| `author` | `pack.author` | empty |
| `componentCount` | length of `components` in `components.yaml` | `0` |
| `threatCount` | length of `threats` in `threats.yaml` | `0` |
| `countermeasureCount` | length of `countermeasures` in `countermeasures.yaml` | `0` |
| `taxonomyCount` | length of `taxonomies` in `taxonomy.yaml` | `0` |
| `taxonomyEntryCount` | total `entries` across the `taxonomies` in `taxonomy.yaml` | `0` |
| `frameworkCount` | length of `frameworks` in `pack.yaml` | `0` |
| `requirementCount` | total `requirements` across those frameworks | `0` |
| `templateCount` | number of `.yaml` files in `dfd-templates/` | `0` |
| `dependsOn` | `pack.depends_on`, unchanged: packs it needs | empty list |
| `linksTo` | `pack.links_to`, unchanged: taxonomy and requirement packs it links to, each a choice when importing | empty list |
| `archive` | the archive's file name | |
| `archiveSize` | the archive's size in bytes | |
| `sha256` | the archive's SHA-256, lowercase hex | |

The defaults and counts are the same ones the app uses when it reads a pack
from disk, so a pack looks the same in the list whichever way it arrives.

`dependsOn` and `linksTo` entries are written as they appear in `pack.yaml`, for example
`taxonomies/stride-taxonomy`. The app uses only the slug, the part after the
last `/`.

There is no timestamp in the file.

## Archives

- A gzip-compressed tar file.
- Every path starts with the pack's slug: `aws/pack.yaml`, `aws/icons/s3.svg`.
- Only folders and regular files. No links.
- Only `.yaml`, `.yml`, `.svg` and `.md` files. Hidden files such as `.DS_Store` are left out.

The app checks each archive before it uses it: the SHA-256 and size must match
the catalog, every path must start with the slug, and the archive may not be
larger than 20 MB. `tools/check_pack_files.py` holds every pack in this repo to
the same 20 MB limit, so a pack that passes here is never refused there.

## Hosting a catalog yourself

For offline sites, or to try a pack before it is released:

1. Build a release: `uv run tools/build_release.py --tag v2026.12.27.1 --packs-dir packs --output-dir dist`,
   or download `catalog.json` and every archive from a published release.
2. Serve the folder over HTTP, for example `python3 -m http.server 8080 --directory dist`.
3. Set `PACK_CATALOG_URL` in the app to the address of `catalog.json`.
