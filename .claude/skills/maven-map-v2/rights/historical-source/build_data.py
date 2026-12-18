"""Build the Maven Map Natural Earth, region and country-flag datasets."""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import io
import json
import re
import tempfile
from pathlib import Path
from zipfile import ZipFile

import geopandas as gpd
from PIL import Image
from pyproj import Geod
from resvg_py import svg_to_bytes
import requests
from shapely import make_valid, orient_polygons, set_precision
from shapely.geometry import MultiPolygon, mapping
from shapely.ops import transform

DATA = Path(__file__).resolve().parent.parent
NE = "https://naturalearth.s3.amazonaws.com/10m_cultural/"
CLDR = "https://raw.githubusercontent.com/unicode-org/cldr-json/main/cldr-json/"
UA = {"User-Agent": "MavenMapKit/2 public cartography tool (https://github.com/nvkelso/natural-earth-vector)"}
MAIN = {
    "admin1.zip": NE + "ne_10m_admin_1_states_provinces.zip",
    "cities.zip": NE + "ne_10m_populated_places.zip",
    "flags.zip": "https://codeload.github.com/lipis/flag-icons/zip/refs/heads/main",
    "cldr_ar.json": CLDR + "cldr-localenames-full/main/ar/territories.json",
    "cldr_en.json": CLDR + "cldr-localenames-full/main/en/territories.json",
    "unicode_license.txt": "https://raw.githubusercontent.com/unicode-org/cldr-json/main/LICENSE",
    "cldr_containment.json": CLDR + "cldr-core/supplemental/territoryContainment.json",
}
ARABIC_TARGETS = set("IQ BH KW OM QA SA AE YE IL JO LB PS SY EG IR TR".split())
GEOD = Geod(ellps="WGS84")
IRAQ = {
    "IQ-AN": "الأنبار", "IQ-AR": "أربيل", "IQ-BA": "البصرة", "IQ-BB": "بابل",
    "IQ-BG": "بغداد", "IQ-DA": "دهوك", "IQ-DI": "ديالى", "IQ-DQ": "ذي قار",
    "IQ-KA": "كربلاء", "IQ-MA": "ميسان", "IQ-MU": "المثنى", "IQ-NA": "النجف",
    "IQ-NI": "نينوى", "IQ-QA": "القادسية", "IQ-SD": "صلاح الدين", "IQ-SU": "السليمانية",
    "IQ-TS": "كركوك", "IQ-WA": "واسط",
}


def fetch(cache, name, url):
    path = cache / name
    if not path.is_file():
        res = requests.get(url, headers=UA, timeout=(15, 90))
        res.raise_for_status()
        temp = path.with_suffix(path.suffix + ".part")
        temp.write_bytes(res.content)
        temp.replace(path)
    return path


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    encoded = (payload + "\n").encode("utf-8")
    if len(encoded) >= 15_000_000:
        raise ValueError(f"{path} exceeds the 15 MB budget")
    path.write_bytes(encoded)


def useful(value):
    return value.strip() if isinstance(value, str) and value.strip() not in ("", "-99") else None


def country_code(value):
    code = useful(value)
    return code if code and re.fullmatch(r"[A-Z]{2}", code) else None


def polygons(geometry):
    if geometry.geom_type in ("Polygon", "MultiPolygon"):
        return geometry
    if geometry.geom_type == "GeometryCollection":
        all_polys = []
        for part in geometry.geoms:
            poly = polygons(part)
            if poly.geom_type == "Polygon":
                all_polys.append(poly)
            elif poly.geom_type == "MultiPolygon":
                all_polys.extend(poly.geoms)
        return MultiPolygon(all_polys)
    return MultiPolygon()


def precise(geom, tolerance, grid=0.0001):
    fixed = polygons(make_valid(geom)) if not geom.is_valid else polygons(geom)
    if fixed.is_empty:
        raise ValueError("Source feature has no usable polygon")
    small = fixed.simplify(tolerance, preserve_topology=True)
    for precision in (grid, grid / 10, grid / 100):
        rounded = polygons(set_precision(small, precision))
        if not rounded.is_empty:
            return orient_polygons(rounded)
    return orient_polygons(small)


def centroid(geom):
    # Rejoin split geometry for a meaningful centroid of provinces that straddle 180°.
    if geom.bounds[2] - geom.bounds[0] > 180:
        merged = transform(lambda x, y: ([i + 360 if i < 0 else i for i in x], y), geom)
        c = merged.centroid
        return [round((c.x + 180) % 360 - 180, 5), round(c.y, 5)]
    c = geom.centroid
    return [round(c.x, 5), round(c.y, 5)]


def wikidata_missing(rows, cache):
    labels = {}
    for row in rows:
        code, qid = country_code(row.iso_a2), useful(row.wikidataid)
        if code not in ARABIC_TARGETS or useful(row.name_ar) or not qid:
            continue
        url = f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"
        raw = fetch(cache, f"wikidata_{qid}.json", url)
        item = json.loads(raw.read_bytes())["entities"][qid]
        if "ar" in item.get("labels", {}):
            labels[qid] = item["labels"]["ar"]["value"]
    return labels


def admin1(cache, out):
    table = gpd.read_file(cache / "admin1.zip", engine="pyogrio").to_crs(4326)
    rows = list(table.itertuples())
    translations = wikidata_missing(rows, cache)
    features = []
    raw_geojson_bytes = 0
    for row in rows:
        geom = row.geometry
        raw_geojson_bytes += len(json.dumps(mapping(geom), separators=(",", ":")))
        area = abs(GEOD.geometry_area_perimeter(orient_polygons(geom))[0]) / 1e6
        iso = country_code(row.iso_a2)
        code = useful(row.iso_3166_2)
        en = useful(row.name_en) or useful(row.name) or useful(row.adm1_code)
        ar = useful(row.name_ar) or translations.get(row.wikidataid)
        if code in IRAQ:
            en = "Kirkuk" if code == "IQ-TS" else en
            ar = IRAQ[code]
        props = {"iso_a2": iso, "iso_3166_2": code, "name_en": en, "name_ar": ar,
                 "centroid": centroid(geom), "area_km2": round(area, 3)}
        if iso in ARABIC_TARGETS and not ar:
            props["check"] = True
        result = precise(geom, 0.043)
        # Round JSON's binary-float artifacts after snapping geometry to the grid.
        display = transform(lambda x, y: ([round(v, 6) for v in x], [round(v, 6) for v in y]), result)
        features.append({"type": "Feature", "id": row.adm1_code, "properties": props, "geometry": mapping(display)})
    assert {f["properties"]["iso_3166_2"] for f in features if f["properties"]["iso_a2"] == "IQ"} >= IRAQ.keys()
    write_json(out / "admin1.json", {"type": "FeatureCollection", "features": features})
    print(f"admin1: {len(features)} features; source geometry {raw_geojson_bytes:,} JSON bytes; "
          f"complete output {(out / 'admin1.json').stat().st_size:,} bytes")
    print(f"Priority Arabic labels missing: {[f['id'] for f in features if f['properties'].get('check')]}")


def cities(cache, out):
    table = gpd.read_file(cache / "cities.zip", engine="pyogrio")
    records = []
    for row in table.loc[table.SCALERANK <= 6].itertuples():
        population = int(row.POP_MAX)
        records.append({"name_en": useful(row.NAME_EN) or useful(row.NAMEASCII) or row.NAME,
                        "name_ar": useful(row.NAME_AR), "iso_a2": country_code(row.ISO_A2),
                        "lon": round(float(row.LONGITUDE), 6), "lat": round(float(row.LATITUDE), 6),
                        "pop": population if population >= 0 else None, "is_capital": bool(row.ADM0CAP > 0)})
    write_json(out / "cities.json", records)
    print(f"cities: {len(records)}")


def country_names(cache, lang):
    js = json.loads((cache / f"cldr_{lang}.json").read_bytes())
    return js["main"][lang]["localeDisplayNames"]["territories"]


def colours(svg):
    png = svg_to_bytes(svg_string=svg.decode("utf-8-sig"), width=120)
    pixels = Image.open(io.BytesIO(png)).convert("RGBA")
    histogram = Counter(rgb[:3] for rgb in pixels.getdata() if rgb[3] >= 230)
    solids = []
    for rgb, count in histogram.most_common():
        if count < max(30, pixels.width * pixels.height * 0.011):
            break
        if all(sum((a-b)**2 for a,b in zip(rgb, existing)) >= 38**2 for existing in solids):
            solids.append(rgb)
        if len(solids) == 5:
            break
    if not solids:
        raise ValueError("Empty flag palette")
    return ["#" + "".join(f"{v:02X}" for v in rgb) for rgb in solids]


def flags(cache, out):
    directory = out / "flags"
    directory.mkdir(parents=True, exist_ok=True)
    en, ar = country_names(cache, "en"), country_names(cache, "ar")
    metadata = {}
    with ZipFile(cache / "flags.zip") as archive:
        index_path = next(p for p in archive.namelist() if p.endswith("/country.json"))
        prefix = index_path.removesuffix("country.json")
        records = json.loads(archive.read(index_path))
        for record in records:
            code = record["code"].upper()
            if not record["iso"] or not re.fullmatch(r"[A-Z]{2}", code):
                continue
            svg = archive.read(prefix + record["flag_4x3"])
            (directory / f"{code.lower()}.svg").write_bytes(svg)
            metadata[code] = {"name_en": en.get(code) or record["name"],
                              "name_ar": ar[code], "colours": colours(svg)}
        (out / "flags-MIT.txt").write_bytes(archive.read(prefix + "LICENSE"))
    (out / "unicode-LICENSE.txt").write_bytes((cache / "unicode_license.txt").read_bytes())
    write_json(out / "flags.json", dict(sorted(metadata.items())))
    print(f"flags: {len(metadata)} ISO 3166-1 assets")


def regions(cache, out):
    cldr = json.loads((cache / "cldr_containment.json").read_bytes())["supplemental"]["territoryContainment"]
    valid = set(json.loads((out / "flags.json").read_bytes()))

    def territory(code):
        return {code} if code in valid else {
            item for child in cldr.get(code, {}).get("_contains", []) for item in territory(child)
        }

    wc = "https://unstats.un.org/unsd/methodology/m49/"
    un_arab = "https://digitallibrary.un.org/record/4058601/files/1413333-EN.pdf#page=9"
    opec = "https://www.opec.org/member-countries.html"
    definitions = [
        ("middle_east", "Middle East", "الشرق الأوسط", "#C97946", "BH CY EG IR IQ IL JO KW LB OM PS QA SA SY TR AE YE", "Editorial map grouping"),
        ("gcc", "Gulf (GCC)", "الخليج (مجلس التعاون)", "#237A68", "BH KW OM QA SA AE", "https://www.gcc-sg.org/en/AboutUs/Pages/FoundingDay.aspx"),
        ("levant", "Levant", "بلاد الشام", "#9A5756", "IL JO LB PS SY", "Editorial map grouping"),
        ("maghreb", "Maghreb", "المغرب العربي", "#CB9658", "DZ LY MR MA TN", "Editorial map grouping"),
        ("north_africa", "North Africa", "شمال أفريقيا", "#C28B45", "015", wc),
        ("central_asia", "Central Asia", "آسيا الوسطى", "#518A86", "143", wc),
        ("south_asia", "South Asia", "جنوب آسيا", "#BC7850", "034", wc),
        ("east_asia", "East Asia", "شرق آسيا", "#B8545C", "030 TW", wc),
        ("southeast_asia", "Southeast Asia", "جنوب شرق آسيا", "#499567", "035", wc),
        ("northern_asia", "Northern Asia", "شمال آسيا", "#5C89A7", "RU", "Editorial ISO-level grouping; entire Russian Federation"),
        ("western_europe", "Western Europe", "أوروبا الغربية", "#5779AF", "155", wc),
        ("eastern_europe", "Eastern Europe", "أوروبا الشرقية", "#805F9B", "151", wc),
        ("scandinavia", "Scandinavia", "إسكندنافيا", "#538D9E", "DK NO SE", "Editorial geographic grouping"),
        ("balkans", "Balkans", "البلقان", "#A76D70", "AL BA BG HR GR ME MK RO RS SI TR", "Editorial map grouping including transcontinental countries at ISO level"),
        ("caucasus", "Caucasus", "القوقاز", "#75945B", "AM AZ GE RU", "Editorial grouping including the North Caucasus via RU"),
        ("sub_saharan_africa", "Sub-Saharan Africa", "أفريقيا جنوب الصحراء", "#AA7747", "202", wc),
        ("horn_of_africa", "Horn of Africa", "القرن الأفريقي", "#9E6E54", "DJ ER ET SO", "Editorial core geographic grouping"),
        ("latin_america", "Latin America", "أمريكا اللاتينية", "#467E62", "AR BO BR CL CO CR CU DO EC SV GT HT HN MX NI PA PY PE PR UY VE", "Editorial language-based grouping"),
        ("caribbean", "Caribbean", "الكاريبي", "#4C9BB1", "029", wc),
        ("arab_league", "Arab League", "جامعة الدول العربية", "#387957", "DZ BH KM DJ EG IQ JO KW LB LY MR MA OM PS QA SA SO SD SY TN AE YE", un_arab),
        ("eu", "EU", "الاتحاد الأوروبي", "#436BA6", "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE", "https://european-union.europa.eu/principles-countries-history/eu-countries_en"),
        ("nato", "NATO", "حلف شمال الأطلسي", "#4E6693", "AL BE BG CA HR CZ DK EE FI FR DE GR HU IS IT LV LT LU ME NL MK NO PL PT RO SK SI ES SE TR GB US", "https://www.nato.int/en/about-us/organization/nato-member-countries"),
        ("opec", "OPEC", "منظمة أوبك", "#A17A43", "DZ CG GQ GA IR IQ KW LY NG SA VE", opec),
    ]
    groups = {}
    for key, name_en, name_ar, colour, terms, source in definitions:
        codes = set().union(*(territory(code) for code in terms.split()))
        assert codes, key
        details = {"name_en": name_en, "name_ar": name_ar, "colour": colour, "iso_a2": sorted(codes),
                   "source": source}
        if key == "opec":
            details["source_note"] = "UAE withdrawal effective 2026-05-01; the OPEC overview still lists the UAE."
            details["update_source_url"] = "https://www.e.gov.kw/sites/kgoenglish/Pages/ApplicationPages/NewsDetail.aspx?nid=34684897"
        groups[key] = details
    write_json(out / "regions.json", groups)
    print(f"regions: {len(groups)}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path, default=Path(tempfile.gettempdir()) / "maven-map-v2-data")
    p.add_argument("--output", type=Path, default=DATA)
    p.add_argument("--only", nargs="+", choices=("admin1", "cities", "flags", "regions"),
                   default=("admin1", "cities", "flags", "regions"))
    args = p.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    selected = set(args.only)
    wanted_assets = {
        "admin1.zip": "admin1", "cities.zip": "cities", "flags.zip": "flags", "cldr_ar.json": "flags",
        "cldr_en.json": "flags", "unicode_license.txt": "flags", "cldr_containment.json": "regions",
    }
    with ThreadPoolExecutor(max_workers=7) as pool:
        tasks = [pool.submit(fetch, args.cache, k, url) for k, url in MAIN.items()
                 if wanted_assets[k] in selected]
        for task in tasks:
            task.result()
    for fn in (admin1, cities, flags, regions):
        if fn.__name__ in selected:
            fn(args.cache, args.output)


if __name__ == "__main__":
    main()

