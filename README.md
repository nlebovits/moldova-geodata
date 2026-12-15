# moldova-geodata

Metadata for a cloud-native copy of Moldova’s national geoportal,
[geodata.gov.md](https://geodata.gov.md). Published data is available from
[Source Cooperative](https://source.coop/nlebovits/moldova-geodata).

**RO.** Româna este limba principală a catalogului. Textele în rusă și engleză
sunt traduceri. Acesta este un proiect independent, nu o publicație oficială a
Agenției Geodezie, Cartografie și Cadastru (AGCC).

**RU.** Румынский язык является основным языком каталога. Русский и английский
тексты — переводы. Это независимый проект, а не официальная публикация
Агентства геодезии, картографии и кадастра (AGCC).

**EN.** Romanian is the catalog’s primary language. Russian and English are
translations. This is an independent project, not an official AGCC publication.

The repository contains STAC metadata and publishing tools. Data files are
stored outside git.

## Catalog contents

The catalog contains 67 collections in nine thematic subcatalogs. Downloadable
vector data comes from workspace-specific WFS 2.0.0 endpoints. It includes
cadastral data, the 2017 base map, CORINE land cover, forestry data, flood
models, utility networks, map grids, and the national geodetic network.

Source coordinates are preserved as MOLDREF99 / Moldova TM (EPSG:4026).
PMTiles are reprojected to Web Mercator for display.

The portal also serves 147 layers only as WMS images. WFS is disabled for their
workspaces and WCS is disabled across the server, so they cannot be mirrored.
[docs/wms-only-layers.json](docs/wms-only-layers.json) lists them.

## License and attribution

The catalog uses CC-BY-4.0 and attributes AGCC as the data owner and Î.S.
INGEOCAD as the technical operator.

The source service declares `Fees: NONE` and `AccessConstraints: NONE`, but it
does not publish license text. CC-BY-4.0 is therefore the mirror’s assertion,
not a license statement from AGCC. See [known issues](docs/known-issues.md).

The INDS logo identifies the national spatial data infrastructure. It does not
indicate endorsement of this mirror.

## Development

```bash
python3 -m venv .venv
.venv/bin/pip install 'rashid==0.5.2' 'stac-check==2.1.0'
python3 tests/run_all.py
python3 tools/publish.py             # dry run
python3 tools/publish.py --confirm   # requires AWS credentials
```

Use the same `rashid` version as CI. Do not use `portolan push`; this catalog is
published by `tools/publish.py`.

Corrections are welcome as pull requests.
