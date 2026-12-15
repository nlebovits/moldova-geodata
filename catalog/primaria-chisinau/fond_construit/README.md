# Fond construit, mun. Chișinău / Застроенный фонд, мун. Кишинёв / Built fund, Chișinău municipality

Ghid pentru agenți / Руководство для агентов / Agent guide: [AGENTS.md](https://data.source.coop/nlebovits/moldova-geodata/primaria-chisinau/fond_construit/AGENTS.md)

## Despre date / О данных / About the data

**RO.** Fond construit, mun. Chișinău. Conține 630 poligoane extrase din
spațiul de lucru `primaria_chisinau` al serverului geodata.gov.md prin WFS
2.0.0 la data de 2026-08-16. Coordonatele sunt păstrate în sistemul sursă
MOLDREF99 / Moldova TM (EPSG:4026).

**RU.** Застроенный фонд, мун. Кишинёв. Содержит 630 полигонов, извлечённых из
рабочего пространства `primaria_chisinau` сервера geodata.gov.md через WFS
2.0.0 от 2026-08-16. Координаты сохранены в исходной системе MOLDREF99 /
Moldova TM (EPSG:4026).

**EN.** Built fund, Chișinău municipality. Holds 630 polygons extracted from
the `primaria_chisinau` workspace of geodata.gov.md over WFS 2.0.0 on
2026-08-16. Coordinates are kept in the source system, MOLDREF99 / Moldova TM
(EPSG:4026).

## Spatial Coverage

- **Bounding Box**: [28.822265555267222, 47.010136342365776, 28.842535284754774, 47.030768957623]

## Temporal Coverage

The source publishes no vintage for this layer. It was extracted on 2026-08-16.

## Schema

| Column | Type | Description |
|--------|------|-------------|
| fid | int64 | 630 distinct values. |
| codcadastr | string | 309 distinct values. |
| nr_constru | double | 18 distinct values. |
| aria | string | 213 distinct values. |
| perioada | string | 4 distinct values. |
| nivele_supraterane | int64 | 13 distinct values. |
| nivele_subterane | int64 | 2 distinct values. |
| tip_acoperis | string | 5 distinct values. |
| amplasament_parcela | string | 4 distinct values. |
| functie | string | 12 distinct values. |
| apartenenta_stilistica | string | 8 distinct values. |
| valoare_accent | string | 3 distinct values. |
| calitati_imateriale | string | 3 distinct values. |
| integrare_context | string | 4 distinct values. |
| terenul_monumentului | string | 2 distinct values. |
| sursa | string | 3 distinct values. |
| lastmodifieddatetime | timestamp[us] | 82 distinct values. |
| stare_generala | string | 2 distinct values. |
| stare_acoperis | string | 4 distinct values. |
| stare_fatade | string | 4 distinct values. |
| note | string | Empty in every row. The source publishes the column and no values. |
| componenta_artistica | string | 2 distinct values. |
| imprejmuire | string | 2 distinct values. |
| uuid | string | 563 distinct values. |
| zona_urbana | string | A single value throughout: `None`. |
| geometry | binary | Geometry in the source CRS, MOLDREF99 / Moldova TM (EPSG:4026), projected, in metres. |
| bbox | struct<xmin: double, ymin: double, xmax: double, ymax: double> | Per-row bounding box (xmin, ymin, xmax, ymax) in EPSG:4026, the GeoParquet 1.1 covering column. Filter on it before an exact spatial predicate. |

## Files

| File | Size | Checksum |
|------|------|----------|
| ./primaria_chisinau_fond_construit.parquet | 91.9 KB | 407870331dee... |
| ./styles/default.json | - | - |
| ./legends/source.png | - | - |
| ./sources/fond_construit.sld | - | - |
| ./primaria_chisinau_fond_construit.pmtiles | - | - |
| ./primaria_chisinau_fond_construit.thumb.jpg | - | - |

## Quick Start

```python
import geopandas as gpd

gdf = gpd.read_parquet("https://data.source.coop/nlebovits/moldova-geodata/primaria-chisinau/fond_construit/primaria_chisinau_fond_construit.parquet")
print(gdf.head())
```

## STAC Metadata

- **root**: `../../catalog.json`
- **parent**: `../catalog.json`

## Source

[https://geodata.gov.md/geoserver/primaria_chisinau/wfs?service=WFS&request=GetFeature&typename=primaria_chisinau%3Afond_construit](https://geodata.gov.md/geoserver/primaria_chisinau/wfs?service=WFS&request=GetFeature&typename=primaria_chisinau%3Afond_construit)

## Processing Notes

Extracted from the workspace-scoped WFS 2.0.0 endpoint for `primaria_chisinau:fond_construit` on 2026-08-16. The global WFS endpoint at `/geoserver/ows` is disabled. Use the workspace-specific endpoint. GeoParquet keeps MOLDREF99 / Moldova TM (EPSG:4026). PMTiles use Web Mercator. The service declares `Fees: NONE` and `AccessConstraints: NONE` but publishes no license text. CC-BY-4.0 is the mirror’s assertion, not AGCC’s. Romanian is authoritative. Russian and English are translations based on [`docs/terms.json`](https://github.com/nlebovits/moldova-geodata/blob/main/docs/terms.json).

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
