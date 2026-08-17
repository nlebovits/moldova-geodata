#!/usr/bin/env python3
"""Give every WMS reference item trilingual metadata and a thumbnail.

The eight WMS collections carry trilingual titles and descriptions. Their 147
items did not: each held one Romanian title copied from the capabilities
document and nothing else. A reader who filters this catalog to Russian sees
eight collections and 147 untranslated rows inside them, which is not a
trilingual catalog.

Titles come from `docs/terms.json`. Two shapes are composed from a pattern,
because 38 orthoimagery titles and 9 topographic plans differ only by place and
year, and a wording fix should land once rather than 47 times. The remaining 100
are listed whole. A title matching neither falls back to the source string in
all three languages, which is visibly untranslated rather than invented, and is
reported so it can be added.

Romanian is authoritative. Russian and English are derived, and the item's
`processing_notes` says so, matching what every collection here already claims.

Thumbnails are fetched from the same `GetMap` URL the item already advertises as
its preview. That server answers failures with an XML ServiceException under
HTTP 200, so the response is checked for the PNG magic number, and the image is
then checked for having any content at all — one collection's thumbnail was a
uniformly white 3,906-byte PNG that every validator accepted.

Usage:
    python3 tools/translate_wms_items.py --dry-run
    python3 tools/translate_wms_items.py
    python3 tools/translate_wms_items.py --skip-thumbnails
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog"
TERMS = json.loads((REPO / "docs" / "terms.json").read_text())

LANGUAGE_SCHEMA = "https://stac-extensions.github.io/language/v1.0.0/schema.json"

NO_DATA = {
    "ro": ("Strat publicat de geodata.gov.md doar prin WMS. Nu există date "
           "descărcabile: se pot obține numai imagini randate prin GetMap."),
    "ru": ("Слой, публикуемый geodata.gov.md только через WMS. Загружаемых "
           "данных нет: доступны только изображения, отрисованные через GetMap."),
    "en": ("A layer published by geodata.gov.md over WMS only. There is no "
           "downloadable data: only images rendered through GetMap."),
}

DERIVED_NOTE = (
    "Romanian is authoritative and is the title the source publishes. Russian "
    "and English are derived translations, recorded in docs/terms.json and "
    "correctable by pull request."
)


def translate(title: str) -> tuple[dict[str, str], str]:
    """Three forms of one title, and how it was obtained."""
    whole = TERMS["wms_titles"].get(title)
    if whole:
        return {k: v for k, v in whole.items()
                if k in ("ro", "ru", "en")}, "listed"

    for name, rule in TERMS["wms_patterns"].items():
        if name == "_about":
            continue
        match = re.match(rule["match"], title)
        if not match:
            continue
        parts = match.groupdict()
        return {lang: rule[lang].format(**parts) for lang in ("ro", "ru", "en")}, name

    return {"ro": title, "ru": title, "en": title}, "UNMATCHED"


# OGC's standardised pixel size. A scale denominator is defined against it, so
# it is what turns a bbox and an image width into the scale GeoServer compares
# against a layer's limits.
OGC_PIXEL_M = 0.00028
SCALE_MARGIN = 0.8

_SCALE_CACHE: dict[str, dict[str, float]] = {}


def max_scales(workspace: str) -> dict[str, float]:
    """`MaxScaleDenominator` per layer, from the workspace's WMS capabilities.

    Eight of this catalog's WMS layers draw nothing when asked for their whole
    extent, and it is not the server being flaky: they declare a maximum scale
    denominator between 20 000 and 50 000, and a request coarser than that is
    correctly answered with an empty image. The scanned 1:5 000 sheets are the
    clearest case — they exist to be looked at closely, and asking for the
    country returns exactly what the publisher configured.

    Note that a workspace-scoped endpoint publishes layer names without the
    workspace prefix, so these are keyed on the leaf name.
    """
    if workspace in _SCALE_CACHE:
        return _SCALE_CACHE[workspace]

    import xml.etree.ElementTree as ET

    url = (f"https://geodata.gov.md/geoserver/{workspace}/wms"
           "?service=WMS&version=1.3.0&request=GetCapabilities")
    out: dict[str, float] = {}
    try:
        with urllib.request.urlopen(url, timeout=120) as response:
            root = ET.fromstring(response.read())
        tag = "{http://www.opengis.net/wms}"
        for layer in root.iter(tag + "Layer"):
            name = (layer.findtext(tag + "Name") or "").split(":")[-1]
            value = layer.findtext(tag + "MaxScaleDenominator")
            if name and value:
                out[name] = float(value)
    except Exception as error:  # noqa: BLE001 - a missing limit is not fatal
        print(f"    could not read scale limits for {workspace}: {error}")

    _SCALE_CACHE[workspace] = out
    return out


def framed_getmap(item: dict, width: int = 900) -> str | None:
    """A GetMap URL over the item's own extent, framed 3:2.

    The `preview` asset the extractor wrote asks for the whole country on every
    layer. That is right for a national orthophoto and useless for a 1:2 000
    town plan: `maps_calarasi_2k` covers 0.05° by 0.03°, so at national extent
    it renders about nine pixels of content and the image comes back blank.
    Thirteen of the 147 failed exactly that way.
    """
    bbox = item.get("bbox")
    if not bbox or len(bbox) < 4:
        return None
    west, south, east, north = bbox[0], bbox[1], bbox[2], bbox[3]

    # Pad, then grow the short axis to 3:2. Latitude is scaled by cos(lat) so
    # the frame is 3:2 on screen rather than 3:2 in degrees.
    pad_x, pad_y = (east - west) * 0.05, (north - south) * 0.05
    west, east, south, north = west - pad_x, east + pad_x, south - pad_y, north + pad_y
    mid = math.radians((south + north) / 2)
    span_x = (east - west) * math.cos(mid)
    span_y = north - south
    if span_x <= 0 or span_y <= 0:
        return None
    if span_x / span_y < 1.5:
        grow = (span_y * 1.5 - span_x) / math.cos(mid) / 2
        west, east = west - grow, east + grow
    else:
        grow = (span_x / 1.5 - span_y) / 2
        south, north = south - grow, north + grow

    layers = next((link.get("wms:layers") for link in item.get("links", [])
                   if link.get("rel") == "wms"), None)
    if not layers:
        return None
    name = layers[0] if isinstance(layers, list) else layers

    # Shrink to fit the layer's declared maximum scale. The scanned sheet
    # series exist to be read closely: `harta_topografica_5k_sc1942` stops
    # drawing past 1:25 000, so a request for its whole extent is answered with
    # an empty image, correctly and with no error. Zooming in until the scale
    # is legal is the difference between a thumbnail and a blank.
    workspace = name.split(":")[0] if ":" in name else ""
    limit = max_scales(workspace).get(name.split(":")[-1]) if workspace else None
    if limit:
        ground_m = (east - west) * 111_320 * math.cos(mid)
        denominator = ground_m / (width * OGC_PIXEL_M)
        if denominator > limit:
            shrink = (limit * SCALE_MARGIN) / denominator
            cx, cy = (west + east) / 2, (south + north) / 2
            half_x, half_y = (east - west) * shrink / 2, (north - south) * shrink / 2
            west, east, south, north = cx - half_x, cx + half_x, cy - half_y, cy + half_y

    params = {
        "service": "WMS", "version": "1.1.1", "request": "GetMap",
        "layers": name, "styles": "",
        # GetMap on this server takes x,y for WGS84, unlike its own WFS, which
        # requires y,x for a URN-form CRS.
        "srs": "EPSG:4326",
        "bbox": f"{west:.6f},{south:.6f},{east:.6f},{north:.6f}",
        "width": width, "height": int(width / 1.5), "format": "image/png",
    }
    return "https://geodata.gov.md/geoserver/ows?" + urllib.parse.urlencode(params)


def blank(path: Path) -> bool:
    """True when every pixel is the same colour, so the image shows nothing."""
    result = subprocess.run(
        ["identify", "-format", "%[standard-deviation]", str(path)],
        capture_output=True, text=True,
    )
    try:
        return float(result.stdout.strip().split()[0]) == 0.0
    except (ValueError, IndexError):
        return False


def fetch_thumbnail(url: str, out: Path, attempts: int = 5) -> str:
    """Save a GetMap PNG, retrying while the server returns a blank one.

    A blank response here is not a verdict about the layer. The same request,
    byte for byte, returns a uniformly transparent 10,625-byte PNG twice and
    475,466 bytes of orthophoto on the third try. The server degrades to an
    empty image under load instead of reporting an error, so a single blank
    result proves nothing and retrying is the only way to tell an empty layer
    from a busy one.

    This is the third silent failure mode found on this server, after deep WFS
    offsets that time out rather than refuse and page caps below the requested
    count. Nothing here can be trusted to fail loudly.
    """
    verdict = "FAIL-unknown"
    for attempt in range(attempts):
        if attempt:
            time.sleep(2 * attempt)
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                body = response.read()
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            verdict = f"FAIL-{error.__class__.__name__}"
            continue

        # The service reports failures as an XML ServiceException under HTTP
        # 200, so the status code proves nothing and the magic number is the
        # only check that means anything.
        if not body.startswith(b"\x89PNG\r\n\x1a\n"):
            verdict = "FAIL-not-png"
            continue

        out.write_bytes(body)
        if not blank(out):
            return "ok"
        out.unlink()
        verdict = "FAIL-blank"
    return verdict


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-thumbnails", action="store_true")
    parser.add_argument("--refetch", action="store_true",
                        help="re-fetch thumbnails that already exist. Needed "
                             "after a change to how the request is framed")
    parser.add_argument("--attempts", type=int, default=5,
                        help="how many times to ask for a thumbnail before "
                             "accepting that the layer renders nothing")
    args = parser.parse_args()

    unmatched: list[str] = []
    how: dict[str, int] = {}
    thumbs: dict[str, int] = {}
    touched = 0

    for path in sorted(CATALOG.glob("wms_*/items/*.json")):
        doc = json.loads(path.read_text())
        properties = doc.setdefault("properties", {})
        # Look up on the verbatim capabilities Title, recorded once and never
        # rewritten. Keying on `title` instead makes this destructive on the
        # second run: the first pass replaces `title` with the translated
        # Romanian, which no longer matches the terms.json key, so every entry
        # falls through to the identity fallback and Russian and English
        # collapse into Romanian. That happened to 41 items before this field
        # existed.
        source_title = properties.get("wms:source_title") or properties.get("title", "")
        properties["wms:source_title"] = source_title
        titles, source = translate(source_title)
        how[source] = how.get(source, 0) + 1
        if source == "UNMATCHED":
            unmatched.append(f"{path.parent.parent.name}: {source_title}")

        if args.dry_run:
            continue

        for lang in ("ro", "ru", "en"):
            properties[f"title:{lang}"] = titles[lang]
            properties[f"description:{lang}"] = f"{titles[lang]}. {NO_DATA[lang]}"
        # The canonical pair stays Romanian, matching the source and the rest of
        # this catalog, rather than switching language at the item level.
        properties["title"] = titles["ro"]
        properties["description"] = f"{titles['ro']}. {NO_DATA['ro']}"
        properties["processing_notes"] = DERIVED_NOTE

        extensions = doc.setdefault("stac_extensions", [])
        if LANGUAGE_SCHEMA not in extensions:
            extensions.append(LANGUAGE_SCHEMA)
        # Required by the Language Extension: the language this metadata is in.
        properties["language"] = {"code": "ro", "name": "Română"}
        properties["languages"] = [
            {"code": "ro", "name": "Română"},
            {"code": "ru", "name": "Русский"},
            {"code": "en", "name": "English"},
        ]

        assets = doc.setdefault("assets", {})
        if not args.skip_thumbnails and ("thumbnail" not in assets or args.refetch):
            # Two requests, in order of quality. The framed one shows the layer
            # at a useful size and is right whenever the declared extent is.
            #
            # It is not always. `orthophoto_ortochis_2014` declares a bounding
            # box of [1.95, 1.72, 2.31, 2.04], which is in the Gulf of Guinea,
            # and the Edineț and Rîșcani orthophotos are declared tens of
            # kilometres from the towns they are named after. Framing on those
            # renders empty ground. The national view is coarse but covers the
            # real location, so it is the fallback rather than the default.
            national = assets.get("preview", {}).get("href")
            candidates = [url for url in (framed_getmap(doc), national) if url]
            if candidates:
                out = path.parent / f"{doc['id']}.thumb.png"
                if args.refetch and out.exists():
                    out.unlink()
                verdict = "ok" if out.exists() else "FAIL-blank"
                for index, url in enumerate(candidates):
                    if out.exists():
                        break
                    verdict = fetch_thumbnail(url, out, args.attempts)
                    if verdict == "ok" and index:
                        print(f"  {doc['id']}: framed request was empty, "
                              "fell back to the national extent")
                thumbs[verdict] = thumbs.get(verdict, 0) + 1
                if verdict == "ok":
                    assets["thumbnail"] = {
                        "href": f"./{out.name}",
                        "type": "image/png",
                        "title": f"Thumbnail for {titles['ro']}",
                        "roles": ["thumbnail"],
                        "file:size": out.stat().st_size,
                    }
                else:
                    # Drop a thumbnail asset left by an earlier run. A blank
                    # response deletes the file but used to leave the asset
                    # pointing at it, so five items advertised a thumbnail that
                    # was not there — a broken href that no gate caught,
                    # because the checkers that resolve local paths skip image
                    # suffixes under CI_LIGHT.
                    assets.pop("thumbnail", None)
                    print(f"  {doc['id']}: thumbnail {verdict}")

        # A stale asset can also survive a run that never reached the fetch,
        # so verify the file every time rather than only on failure.
        thumb = (doc.get("assets") or {}).get("thumbnail")
        if thumb and not (path.parent / thumb["href"].lstrip("./")).is_file():
            doc["assets"].pop("thumbnail")

        path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
        touched += 1

    print(f"\n{touched} item(s) {'inspected' if args.dry_run else 'updated'}")
    print("titles by source:", ", ".join(f"{k}={v}" for k, v in sorted(how.items())))
    if thumbs:
        print("thumbnails:", ", ".join(f"{k}={v}" for k, v in sorted(thumbs.items())))
    if unmatched:
        print(f"\n{len(unmatched)} title(s) with no entry in docs/terms.json:")
        for line in unmatched:
            print("   ", line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
