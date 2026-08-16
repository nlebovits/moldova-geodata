# moldova-geodata

Metadata for a cloud-native mirror of Moldova's national geoportal,
[geodata.gov.md](https://geodata.gov.md). The catalog publishes to
[source.coop/nlebovits/moldova-geodata](https://source.coop/nlebovits/moldova-geodata).

This repository holds the STAC metadata and the tools that publish it. The data
lives in object storage and never enters git.

## What is mirrored

The geoportal is run by Î.S. INGEOCAD for the Agenția Geodezie, Cartografie și
Cadastru (AGCC), under Law 254/2016 on the national spatial data infrastructure
and HG 212/2022.

Its GeoServer answers WFS 2.0.0 on a per-workspace basis, covering 181 vector
layers: cadastral parcels, buildings, addresses, the 2017 base map, CORINE land
cover for 2000, 2018, and 2023, the state forest fund, flood and dam-break
models, water and sewer networks, the geodetic network, map grids, and
Chișinău's historic core.

Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026), which is projected and metric. Reprojection to Web Mercator
happens only in the PMTiles, which need it to render.

## What is not mirrored

Roughly 144 layers cannot be downloaded from the public endpoints, and appear
in the catalog as links to the live WMS rather than as data:

- `midr` — about 50 vector layers on national water and sanitation planning.
  WFS is disabled for the workspace.
- `atlase` and `rdgeografic` — thematic atlas layers and geographic names.
  WFS is disabled.
- `orthophoto` and `DTM` — 53 orthophoto layers from 2007 through 2021, and 22
  terrain and hillshade layers. WCS is disabled server-wide, so no raster can
  be retrieved at source resolution.

The global WFS endpoint at `/geoserver/ows` reports `Service WFS is disabled`.
Only workspace-scoped endpoints respond.

## Licensing

The catalog is published under CC-BY-4.0, attributed to AGCC and Î.S.
INGEOCAD.

The source declares `Fees: NONE` and `AccessConstraints: NONE` in its
GetCapabilities response and publishes no license text anywhere. CC-BY-4.0 is
therefore this mirror's assertion, not AGCC's. Each collection records that gap
in its `processing_notes`. Confirmation has been requested from AGCC, and the
license will be corrected if they state different terms.

The INDS logo identifies the national spatial data infrastructure the source
portal belongs to. It does not indicate that AGCC endorses this mirror.

## Working on this repository

```bash
python3 -m venv .venv
.venv/bin/pip install 'rashid==0.1.6' stac-check
python3 tests/run_all.py
python3 tools/publish.py             # dry run, uploads nothing
python3 tools/publish.py --confirm   # needs AWS credentials
```

Pin the same `rashid` version CI uses. Version 0.1.4 lacks four rules that
0.1.6 enforces, so an older validator will pass a catalog that CI rejects.

Corrections are welcome as pull requests, including to metadata you believe is
wrong about the source data.
