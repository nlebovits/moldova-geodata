# Portolan Conformance

Conformance means passing [rashid](https://github.com/portolan-sdi/rashid),
not claiming to conform, so it runs in CI:

```bash
python3 tests/test_conformance.py
```

That gate fails on any error-severity finding whose rule is not listed below.
The list starts empty and it must never grow without a row here. A known
deviation with an issue number is a debt someone can pay off. A silently
widened allow-list is a false claim about what this catalog conforms to.

## Accepted deviations

None.

<!--
When you accept one, add a row and a section explaining it, like this:

| Rule | Where | Why accepted | Tracking |
|---|---|---|---|
| PTL-VIZ-001 | all thumbnails | WebP is not yet permitted; the size saving is 4x | portolan-spec#121 |

Then add the rule id to ACCEPTED in tests/test_conformance.py. Both, or
neither.
-->

## Waiver: stac-check fails on the Portolan schema itself

**Status:** open upstream, [portolan-spec#157](https://github.com/portolan-sdi/portolan-spec/issues/157)

`tests/test_stac_valid.py` reports this on every collection:

```
'list' object has no attribute 'get'
[Schema: https://schemas.portolan-sdi.org/portolan/v0.1.1/schema.json].
Error in Extensions.
```

It is not a defect in this catalog. #157 reports that stac-check delegates to
stac-validator, which raises while walking the profile schema, and that the
reference catalog in portolan-spec fails identically.

Confirmed here as well: a minimal collection carrying no extension except the
Portolan schema reproduces it, and bisecting the extension list on a real
collection shows projection, table, file, language, and web-map-links all
validate cleanly on their own and together. Only the Portolan URI triggers it.

The bind is that `rashid` **requires** that URI under PTL-CNF-001, so a
conforming catalog cannot satisfy both validators until the upstream issue is
resolved.

`rashid check catalog/` passes with zero errors, and rashid is the Portolan
gate; stac-check is advisory. `tests/test_conformance.py`, which runs rashid,
is unmodified and its `ACCEPTED` set is still empty.

It reports 294 warnings, and they are all one thing: PTL-AST-003 on the
`preview` asset of each of the 147 WMS items, which has neither `file:size` nor
`file:checksum`. Those assets are live `GetMap` URLs. The service renders them
per request and returns different bytes for the same query, so any size or
digest recorded here would be an assertion about bytes that do not persist.
Every asset backed by a file this catalog publishes carries both fields;
`tools/refresh_asset_digests.py` recomputes them after anything edits a
described file.

Revisit when portolan-spec#157 closes. Nothing in this repository works around
the problem: no schema URI is dropped, and no finding is added to any
allow-list.

Versions at time of writing: rashid 0.1.6, stac-check 1.14.0, stac-valid 4.2.2.
