# pgtgeo-old

![features](https://img.shields.io/badge/features-blue) ![pgtgeolist](https://img.shields.io/badge/pgtgeolist-blue)

Ghid pentru agenți / Руководство для агентов / Agent guide: [AGENTS.md](https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo_old/AGENTS.md)

## Despre date / О данных / About the data

**RO.** pgtgeo-old. Conține 36 673 puncte extrase din spațiul de lucru `rgn`
al serverului geodata.gov.md prin WFS 2.0.0 la data de 2026-08-16.
Coordonatele sunt păstrate în sistemul sursă MOLDREF99 / Moldova TM
(EPSG:4026).

**RU.** pgtgeo-old. Содержит 36 673 точек, извлечённых из рабочего
пространства `rgn` сервера geodata.gov.md через WFS 2.0.0 от 2026-08-16.
Координаты сохранены в исходной системе MOLDREF99 / Moldova TM (EPSG:4026).

**EN.** pgtgeo-old. Holds 36 673 points extracted from the `rgn` workspace of
geodata.gov.md over WFS 2.0.0 on 2026-08-16. Coordinates are kept in the
source system, MOLDREF99 / Moldova TM (EPSG:4026).

## Spatial Coverage

- **Bounding Box**: [26.567012162198324, 45.411243782983725, 30.258433088923738, 48.52302569795719]

## Temporal Coverage

The source publishes no vintage for this layer. It was extracted on 2026-08-16.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| idpct | int64 | 36,673 distinct values. |
| nrserv | string | 19,573 distinct values. |
| denumpropr | string | 1,636 distinct values. |
| nrmarc | string | 1,370 distinct values. |
| tipcent | string | 159 distinct values. |
| starea | string | 5 distinct values. |
| clasa | string | 34 distinct values. |
| locatia | string | 11,632 distinct values. |
| abris | string | 11,731 distinct values. |
| e | double | 31,318 distinct values. |
| n | double | 31,958 distinct values. |
| hn | double | 30,647 distinct values. |
| codclasniv | int64 | 24 distinct values. |
| codlucru | int64 | 9,542 distinct values. |
| n99 | double | 35,731 distinct values. |
| e99 | double | 35,578 distinct values. |
| he | double | 22,166 distinct values. |
| hemet | int64 | 3 distinct values. |
| codclasne9 | int64 | 32 distinct values. The source publishes no code list, so the meaning is unknown. |
| registerda | string | 144 distinct values. |
| username | string | 5 distinct values. |
| lastchange | string | 82 distinct values. |
| lastchan_1 | string | 5 distinct values. |
| name | string | 561 distinct values. |
| note | string | 899 distinct values. |
| nrserv_ucase | string | 19,494 distinct values. |
| denumpropr_ucase | string | 1,635 distinct values. |
| description | string | 36,672 distinct values. |
| geometry | binary | Geometry in the source CRS, MOLDREF99 / Moldova TM (EPSG:4026), projected, in metres. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in EPSG:4026, the GeoParquet 1.1 covering column. Filter on it before an exact spatial predicate. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./rgn_pgtgeo_old.parquet | 5.1 MB | c0093ca0ede6... |
| ./styles/default.json | - | - |
| ./legends/source.png | - | - |
| ./rgn_pgtgeo_old.pmtiles | - | - |
| ./rgn_pgtgeo_old.thumb.jpg | - | - |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet("https://data.source.coop/nlebovits/moldova-geodata/rgn/pgtgeo_old/rgn_pgtgeo_old.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://geodata.gov.md/geoserver/rgn/wfs?service=WFS&request=GetFeature&typename=rgn%3Apgtgeo-old](https://geodata.gov.md/geoserver/rgn/wfs?service=WFS&request=GetFeature&typename=rgn%3Apgtgeo-old)

## Processing Notes

Extracted from the workspace-scoped WFS 2.0.0 endpoint for `rgn:pgtgeo-old` on 2026-08-16. The global WFS endpoint at `/geoserver/ows` is disabled. Use the workspace-specific endpoint. GeoParquet keeps MOLDREF99 / Moldova TM (EPSG:4026). PMTiles use Web Mercator. The service declares `Fees: NONE` and `AccessConstraints: NONE` but publishes no license text. CC-BY-4.0 is the mirror’s assertion, not AGCC’s. Romanian is authoritative. Russian and English are translations based on [`docs/terms.json`](https://github.com/nlebovits/moldova-geodata/blob/main/docs/terms.json).

## Attribution

Agenția Geodezie, Cartografie și Cadastru (AGCC); operator tehnic Î.S. INGEOCAD

## License

CC-BY-4.0

## Contact

Nissim Lebovits <nlebovits@pm.me>

## Known Issues

The GeoServer backends return inconsistent metadata. One `GetCapabilities` response is not a complete inventory. The catalog was built from the union of repeated polls. The service publishes no code lists. Coded values are preserved without interpretation. WFS is disabled for `midr`, `atlase`, and `rdgeografic`, and WCS is disabled server-wide, so 147 layers are served only as WMS images and are not in this catalog. [`docs/wms-only-layers.json`](https://github.com/nlebovits/moldova-geodata/blob/main/docs/wms-only-layers.json) lists them.

---

*Generated by [Portolan](https://github.com/portolan-sdi/portolan-cli) from STAC metadata and .portolan/metadata.yaml*
