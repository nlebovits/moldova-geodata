# Repository instructions

## Repository purpose

This repository contains metadata for `moldova-geodata`, a cloud-native copy of
Moldova’s national geoportal at [geodata.gov.md](https://geodata.gov.md). Data
belongs to the Agenția Geodezie, Cartografie și Cadastru (AGCC), with Î.S.
INGEOCAD as technical operator. This is not an official AGCC publication.

## Publishing

Use `tools/publish.py`. Do not run `portolan push` in this repository.

The two publishers use incompatible comparison methods. `portolan push` tracks
SHA-256 values in `versions.json`. `tools/publish.py` compares local size and
MD5 values with the remote listing and keeps no state.

The `portolan-thumbnails` skill assumes `portolan push`. If that skill creates a
thumbnail, publish it with `tools/publish.py`.

Only `catalog/` is published. Do not move scratch files into it and do not add
paths outside `publish_dir` to the publisher. Everything under `catalog/` is
public; everything outside it is excluded.

## Generated documentation

`catalog/README.md` and `catalog/AGENTS.md` are hand-written.

Collection READMEs are generated from `.portolan/metadata.yaml` by `portolan
readme`. Edit the metadata and regenerate the README. Do not edit a generated
collection README directly. Scope the command to one collection, or run it from
the collection directory with `--no-recursive`; an unscoped command can replace
the hand-written catalog README.

Collection `AGENTS.md` files are different. The CLI creates a stub and does not
update it. A remaining stub is a defect.

`tools/write_readme_intro.py` and `tools/write_agents_intro.py` own the
Romanian/Russian/English identity block at the start of each collection guide.
Change those scripts or the language metadata instead of editing that block.

After changing a documented file that is also a STAC asset, run:

```bash
.venv/bin/python tools/refresh_asset_digests.py
```

## Languages

Romanian is the reference language for catalog documentation. Russian and
English are supporting translations and must not add claims absent from the
Romanian text.

Canonical STAC fields still preserve the source language. The `maps` workspace
uses English canonical titles; other workspaces use Romanian. Keep this
variation.

Alternate fields use the STAC Language Extension: `title:ro`, `title:ru`,
`title:en`, and matching description fields. Portolan tools do not consume this
extension. Treat these fields as documentation for people, not as a client
contract.

Every translated string is derived. Each collection’s `processing_notes` must
state that Romanian is authoritative.

## Data and evidence

Never commit GeoParquet, COG, PMTiles, Zarr, or COPC files. Generate any bytes
needed by CI during the CI run. Removing a committed binary later does not
remove it from git history.

Every statement in `catalog/**/AGENTS.md` must be quoted from a source or
measured from the data. Do not infer join keys, column meanings, or code lists.

`ACCEPTED` in `tests/test_conformance.py` must remain empty unless the same
change adds a row to `docs/conformance.md` with the rule, location, reason, and
issue tracking its removal.

## Open specification question

Do not add a repository self-link by convention. The encoding is unresolved and
three forms are in use. See
[portolan-spec#145](https://github.com/portolan-sdi/portolan-spec/issues/145).
