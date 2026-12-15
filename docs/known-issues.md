# Known issues

What a reader should know before trusting this catalog, and what to check
before trusting the live service behind it.

Two kinds of problem appear here. Some belong to the source and are recorded
so you can judge the data. Some belong to the tools that built the catalog and
are recorded so the next person does not spend an afternoon rediscovering
them.

## The source

### The server does not answer the same question twice

`geodata.gov.md` answers from several GeoServer backends whose configurations
disagree. Identical requests, seconds apart, return different metadata.

`primaria_chisinau:nucleul_istoric` returns the title `Nucleul Istoric mun.
Chisinau` on some requests and `Nucleul istoric min. Chisinau` on others.
Sampling all 181 layers four times each, it is the only title affected, and
this catalog carries the `mun.` form.

The layer list varies too, which matters more. `moldsilva:specii_de_baza_mod`
appeared in four of six capability requests one minute and none of eight the
next. Asking for it directly still alternates between 82,664 features and
`Feature type moldsilva:specii_de_baza_mod unknown`.

Feature counts are stable. `UAT2` and `fond_construit` returned identical
counts on six consecutive requests, and every extracted layer matches the
server's own `resultType=hits`. The instability is in metadata and in layer
visibility, not in the data.

A single `GetCapabilities` response is therefore a sample, not an inventory.
The build used the union of repeated polls, but that union was never committed,
and it cannot be rebuilt while WFS answers 403.

### WMS returns a blank image instead of an error

`GetMap` answers about half of all requests with a uniformly transparent PNG,
under HTTP 200, with no ServiceException and nothing else to distinguish it
from a correct response. Asking six times for the same orthophoto tile —
identical URL, identical bbox, seconds apart — returned 10,625 blank bytes
three times and 475,466 bytes of imagery three times.

A blank result is therefore not evidence that a layer is empty. It is evidence
of nothing at all, and only repetition separates an empty layer from a busy
server. When this catalog still listed the WMS-only layers, retrying until
pixels arrived produced previews for 133 of the 147.

Ten of the other 14 are empty at the source: probing
`harta_topografica_5k_sc1942` at nine positions across its own declared
extent, at a scale inside its declared limit, returned content at none of them.
Four declare a bounding box in the wrong place, which the next section covers.

This is the third silent failure mode on this server, alongside deep WFS
offsets that time out rather than refuse and pages that cap below the requested
count. Nothing here fails loudly. Check what you received; the status code will
not tell you.

### One layer returns HTTP 500

`maps:archeological_sites` fails with `WFS request failed with HTTP 500`. The
sibling layer `maps:vw_archeological_sites` is a view over the same material
and may serve as a substitute, though this catalog does not assert that the
two are equivalent.

### No license is published anywhere

The service declares `Fees: NONE` and `AccessConstraints: NONE` in its
capabilities and publishes no license text on the portal, in the metadata, or
in the catalog record. This catalog asserts CC-BY-4.0 with attribution to AGCC
and Î.S. INGEOCAD. **That assertion is this mirror's, not AGCC's.** Written
confirmation has been requested. If AGCC states different terms, the license
here will be corrected.

The service's contact metadata is still the GeoServer default, "Claudius
Ptolomaeus" of "The Ancient Geographers", so the publisher cannot be reached
through the service itself.

### Whole services are switched off

The global WFS endpoint at `/geoserver/ows` reports `Service WFS is disabled`.
Only workspace-scoped endpoints respond, which is why every URL in this catalog
names a workspace.

WCS is disabled server-wide, and WFS is disabled for the `midr`, `atlase`, and
`rdgeografic` workspaces. 147 layers can therefore be looked at and not
retrieved, including 53 orthophoto layers, 12 terrain layers, and 43 layers of
national water and sanitation planning. They are not collections in this
catalog, because a Portolan collection must refer to data a client can fetch
(PORTO-CORE-082). `docs/wms-only-layers.json` names each one.

On 2026-12-15 every WFS request this project sent, workspace-scoped ones
included, returned `403 Forbidden` with `Request forbidden by administrative
rules`. WMS still answered. The catalog cannot be re-extracted until WFS
access returns.

### Coded columns have no code lists

The service publishes no data dictionaries. Columns whose values are codes,
including `layer_code` across the base map, are carried through undecoded
rather than guessed at.

Where a style reveals a column's values, this catalog reports the values and
not their meaning. `fond_construit.perioada` takes the values `ante 44`,
`44-91`, `post 91`, and `incert`, verified against the data. The source does
not define them, so this catalog does not either.

### The source is inconsistent with itself

Diacritics vary between layers of the same workspace: `Inundații cu
probabilitatea de 1%` sits beside `Inundatii la ruperea barajelor`. Titles
carry typos, including `Bulildings_polygon`, `building brige`, and
`Combatere daunatorilio`. Canonical titles preserve all of this verbatim.
Only the Romanian, Russian, and English alternates are spelled correctly.

### Five WMS layers declare a bounding box in the wrong place

The extent a layer advertises is not always the extent it covers. Three of the
147 WMS-only layers point off the continent, and two name a town and describe
somewhere else:

| Item | Declared | Actual |
|---|---|---|
| `orthophoto_ortochis_2014` | `[1.95, 1.72, 2.31, 2.04]` | Gulf of Guinea |
| `atlase_ruteaerienesegmente` | `[0.69, 0.68, 2.87, 3.32]` | Gulf of Guinea |
| `atlase_spatiuaerian` | `[0, 0, 0, 0]` | nowhere |
| `orthophoto_edinet_2007_20cm` | 47.52–47.60 N | Edineț is at 48.16 N, 70 km north |
| `orthophoto_riscani_2007_20cm` | 28.09–28.19 E | Rîșcani is at 27.56 E, 40 km west |

`docs/wms-only-layers.json` keeps the declared values unchanged, because they
are what the service publishes and correcting them would mean inventing an
extent.

The last two were found by matching each `Ortoimagini <place>` title against
this catalog's own `cadastru_data_uat1`, which carries 895 localities with
geometry. 47 named items could be located that way and 45 were consistent. Note
that Moldova has three settlements called Taraclia, so a name alone does not
identify a place: check every candidate before concluding a box is wrong.

### One geodetic point sits in the Arctic Ocean

`rgn_pgtgeo` declares a northern edge of 77.078° N. Exactly one of its 45,259
points carries that latitude; the rest fall between 45.4 and 48.5, where
Moldova is. A single corrupt row stretches the collection's bounding box across
3,000 km.

The row is kept and the bounding box still covers it, because STAC requires an
extent that contains the data and dropping the point would be a repair this
catalog cannot justify. Filter on latitude before using this collection's
extent for anything.

## What this catalog leaves out

This is a curated selection, not a one-to-one mirror. `docs/layer-inventory.json`
records every layer of the `maps` workspace with its status and the reason.

Two omissions are large enough to name here.

**Contour labels, 12.4 million features.** `maps:layer_2001_text` and its three
siblings hold points whose columns are `objectid`, `text_angle`, `text_size`,
and `textstring`, where `textstring` is an elevation rendered as a string such
as `216.00`. A row is a label placement for a renderer: a position, a rotation,
and a font size. The elevation is already in the contour lines beside it and in
the DTM. These layers instruct a cartographic pipeline rather than describing
the ground.

**Linemap 2011, 3.9 million features.** The 2011 edition of the linework that
the 2017 base map supersedes. The same ground is covered by a newer survey in
this catalog.

**Roof outlines, 3.3 million features.** `maps:lm17_line_roof_outline` is the
boundary of `maps:lm17_area_roof_area`, which this catalog does carry. That was
measured rather than assumed: the outlines total 115,855,383 m of length
against 115,897,178 m of polygon perimeter, a ratio of 1.000. Anyone needing
the lines can write `ST_Boundary(geometry)` against the roof polygons.

### Features with no geometry cannot be mirrored

Some layers were fetched as bounding-box tiles, because the server cannot page
them (see the toolchain section). A bbox query never returns a feature that has
no geometry, so those features are absent here and the shortfall is recorded
per collection. `maps:lm17_area_roof_area` is the clearest case: the server
counts 3,293,478 features, and a bounding box spanning -1,000,000 to 2,000,000
in both axes returns 3,293,472. The six missing carry no location at all.

The parcel layer has no such gap. It holds zero null geometries, so its
bbox-reachable count and its true count are the same 5,206,686.

The 90 `lm17_*` layers are published here as one collection partitioned on
`layer_name`, not as 90 collections. They share the schema `gid, layer, z,
medium, layer_name` and differ only by feature class, so the split is how
GeoServer publishes a CAD drawing rather than how the data is modelled.

## Spatial layout

Every collection is Hilbert-ordered, carries a `bbox` struct column, and
declares GeoParquet 1.1 covering metadata linking the two. Row groups hold at
most 150,000 rows and everything is ZSTD-compressed.

**A bounding-box predicate is not optional if you care about speed.** DuckDB
does not use the covering metadata automatically, even though it is correct and
readable. Measured on the parcel layer, the same query returning the same
12,330 rows:

| Query | Time |
|---|---|
| `ST_Within` alone | 0.78 s |
| `bbox` predicate, then `ST_Within` | 0.05 s |

That is 15.6x, and the gain grows with collection size. The catalog and
per-collection agent guides show the pattern.

One deliberate choice worth recording. `gpio` recommends GeoParquet 2.0, whose
native `geo_bbox` row-group statistics would give readers pushdown without
writing the predicate by hand. The Portolan spec permits 1.1 and 2.0 alike.
This catalog uses 1.1 throughout, because the extractor produces 1.1 and a
catalog split between two versions is worse for a consumer than one that is
uniformly older. Moving to 2.0 is a reasonable future change, provided every
collection moves together.

## The toolchain

Filed upstream during this build. Each is reproducible.

| Issue | What happens |
|---|---|
| [portolan-cli#765](https://github.com/portolan-sdi/portolan-cli/issues/765) | `extract wfs` segfaults in the auto-tile path. `--no-auto-tile` succeeds and returns the layer complete. |
| [portolan-cli#766](https://github.com/portolan-sdi/portolan-cli/issues/766) | `file:checksum` is written as `sha256:<hex>`, which rashid rejects under PTL-AST-004. It must be multihash. |
| [portolan-cli#767](https://github.com/portolan-sdi/portolan-cli/issues/767) | Extracting into an existing catalog writes the data and styles, then aborts before `collection.json`. |
| [portolan-cli#768](https://github.com/portolan-sdi/portolan-cli/issues/768) | Layer patterns match the full `workspace:layer` name, so `--exclude-layers terenuri` silently matches nothing. |
| [portolan-cli#769](https://github.com/portolan-sdi/portolan-cli/issues/769) | `--bbox` is accepted and never applied. A request for X 185357-213794 returned features spanning 125439-289324. |
| [portolan-skills#25](https://github.com/portolan-sdi/portolan-skills/issues/25) | The bootstrap skill lists `--license` for `extract`, which `extract wfs` does not accept. |

Three of these shape how this catalog is built, and the shape survives even
after they are fixed.

The largest layers are not extracted by the CLI at all. This server does not
reject a deep `startIndex`, it slows down: 25,000 features return in 3.4 s at
offset 0 and 105 s at offset 4,000,000, until a request exceeds the gateway
timeout and returns HTTP 504. Auto-tiling exists for exactly this and never
engages, because its probe waits for a rejection that never arrives, and
`--bbox` would be the manual workaround but is ignored. `tools/fetch_tiled_wfs.py`
therefore talks to the WFS directly for those layers, one administrative unit
at a time.

That path has its own trap, recorded here because it cost hours. WFS 2.0.0
mandates **(y, x) axis order** for a URN-form CRS, and these layers declare
`urn:ogc:def:crs:EPSG::4026`. A bounding box in (x, y) order returns zero
features and no error. A silent zero is the worst failure mode a spatial
filter can have.

Extraction runs with `--no-auto-tile`, so a capped WFS response would be short
rather than failed. `tools/verify_counts.py` therefore checks every layer
against the server's own `resultType=hits` and refuses to treat a zero exit
code as proof. Every published layer matches.

The extractor crashes on roughly half of all multi-page fetches. Of the 45
`lm17` layers needing more than one request, 21 died with SIGSEGV and 24
succeeded; of the 45 that fit in a single request, none failed. The server caps
a response at 5,000 features, so that is where the boundary sits, and the
smallest casualty holds 7,170.

It is a coin-flip rather than an inability. The same extractor pulled
`cadastru_data_cladiri` at 1,838,203 features across 19 pages without
complaint. Three collections here genuinely required a different path:
`terenuri`, `lm17_area_roof_area`, and `lm17_line_fence`, where paging failed
for a separate reason (deep offsets time out on this server).

The 21 casualties are fetched by `tools/fetch_tiled_wfs.py`, which pages over
plain HTTP into DuckDB and has pulled 32 layers this way without a crash.

The extractor also crashes under load that is not its own. Concurrency raises the failure rate rather than causing it: the same 21 layers
crash when run entirely alone, one process at a time, with nothing else
touching the machine. That is why the failure counts moved between runs of this
build, and why an early reading of the crash as concurrency-driven was wrong.

`tools/promote.py` re-encodes checksums to multihash on the way into
`catalog/`. The digest is never recomputed, only reframed.

## Reporting something else

Open an issue at
[github.com/nlebovits/moldova-geodata/issues](https://github.com/nlebovits/moldova-geodata/issues).
Corrections to metadata are welcome as pull requests, including corrections to
the Romanian, Russian, and English term table in `docs/terms.json`.
