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

## stac-check

`tests/test_stac_valid.py` passes on every object. An earlier version of this
file waived a stac-validator crash on the Portolan schema URI
([portolan-spec#157](https://github.com/portolan-sdi/portolan-spec/issues/157)).
That issue is closed, and stac-check 2.1.0 validates all 77 objects, so the
waiver is gone.

## Versions

rashid 0.5.2, applying Portolan v0.3.0, with 0 errors and 0 warnings. CI and
`tests/test_conformance.py` pin the same version. The 67 remaining findings
are PTL-PRO-002 at info severity: no collection has a `rel: canonical` link,
because geodata.gov.md publishes no STAC catalog of its own to point at.
