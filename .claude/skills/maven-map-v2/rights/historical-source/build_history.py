"""Extract attributed historical overlays and digitize published map outlines."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

import numpy as np
from shapely import make_valid, orient_polygons, transform, union_all
from shapely.geometry import LineString, Polygon, mapping, shape

from build_data import DATA, fetch, polygons, precise, write_json

HIST_COMMIT = "2bc211ee968eef5706857a171e68c199ae47c80f"
HIST = f"https://raw.githubusercontent.com/aourednik/historical-basemaps/{HIST_COMMIT}/"
HIST_PAGE = f"https://github.com/aourednik/historical-basemaps/blob/{HIST_COMMIT}/geojson/"
AWMC = "https://raw.githubusercontent.com/AWMC/geodata/7ecf8bccea2efe1e1e9df2daf6001942de73fb87/"
ROMAN_PATH = "Cultural-Data/political_shading/roman_empire_ce_117_extent/roman_empire_ce_117_extent.geojson"
SHEPHERD = "https://maps.lib.utexas.edu/maps/historical/shepherd_1911/"
SYKES = "https://www.loc.gov/item/2014587996/"
SYKES_IMAGE = "https://tile.loc.gov/image-services/iiif/service:gmd:gmd7:g7421:g7421s:ct011955/full/!1400,1400/0/default.jpg"


def feature(geometry, name_en, name_ar, year, source_year, source_url, license_id, **extra):
    coordinates = transform(geometry, lambda coord: np.round(coord, 6))
    return {"type": "Feature", "properties": {"name_en": name_en, "name_ar": name_ar, "year": year,
            "source_year": source_year, "source_url": source_url, "license": license_id, **extra},
            "geometry": mapping(coordinates)}


def from_atlas(cache, year_key, year, source_year, assignments, check=False):
    name = f"world_{year_key}.geojson"
    raw = fetch(cache, name, HIST + "geojson/" + name)
    source = json.loads(raw.read_bytes())["features"]
    features = []
    for selected, en, ar in assignments:
        matched = [shape(f["geometry"]) for f in source if f.get("geometry")
                   and f["properties"]["NAME"] in selected]
        if not matched:
            raise ValueError(f"{name}: unknown source entity {selected}")
        geometry = precise(union_all([make_valid(geom) for geom in matched]), .028)
        metadata = {"source_names": list(selected)}
        if check:
            metadata.update({"check": True, "method": "Nearest suitable upstream snapshot; target-year outline is unverified."})
        features.append(feature(geometry, en, ar, year, source_year, HIST_PAGE + name,
                                "GPL-3.0-only", **metadata))
    return features


def model(points, quadratic=False):
    samples = np.array(points, dtype=float)
    centre, scale = samples[:, :2].mean(axis=0), samples[:, :2].std(axis=0)

    def terms(px):
        xs, ys = ((np.array(px) - centre) / scale).T
        base = [np.ones_like(xs), xs, ys]
        if quadratic:
            base += [xs * ys, xs**2, ys**2]
        return np.stack(base, axis=1)

    solution = np.linalg.lstsq(terms(samples[:, :2]), samples[:, 2:], rcond=None)[0]
    return lambda pixels: (terms(pixels) @ solution).tolist()


def trace_umayyad():
    # Manual schematic trace of Shepherd p.53, on its unscaled 1010-pixel-wide plate.
    lookup = model([
        (132, 446, -5.35, 36.14), (208, 389, 2.17, 41.39),
        (272, 472, 10.18, 36.80), (290, 536, 13.19, 32.89),
        (472, 559, 29.92, 31.20), (504, 581, 31.24, 30.04),
        (548, 522, 36.28, 33.51), (660, 529, 44.37, 33.31),
        (680, 556, 47.78, 30.50), (607, 700, 39.83, 21.42),
        (590, 657, 39.61, 24.47), (889, 493, 65.71, 31.63),
        (892, 371, 66.96, 39.65), (813, 396, 64.42, 39.77),
        (536, 463, 35.18, 36.92), (882, 432, 69.17, 34.53),
    ], quadratic=True)
    iberia = [(90, 381), (103, 356), (122, 335), (146, 340), (172, 347), (196, 367),
              (227, 385), (208, 397), (193, 401), (176, 424), (156, 435), (136, 450),
              (109, 451), (105, 437), (91, 426), (82, 418)]
    main = [(105, 451), (128, 453), (156, 461), (192, 460), (218, 458), (245, 468), (273, 474),
            (282, 511), (300, 534), (322, 540), (345, 559), (382, 540), (413, 547), (445, 555),
            (468, 562), (497, 566), (518, 554), (526, 535), (537, 509), (550, 496),
            (576, 478), (588, 447), (588, 426), (604, 410), (635, 410), (657, 425),
            (674, 431), (699, 455), (711, 461), (733, 455), (751, 438),
            (765, 432), (770, 408), (751, 380), (746, 356), (760, 357), (779, 381),
            (806, 385), (824, 369), (843, 366), (865, 340), (893, 334),
            (916, 346), (908, 363), (916, 396), (917, 414), (930, 444),
            (934, 475), (951, 492), (958, 514), (967, 545), (978, 562), (955, 580),
            (928, 563), (896, 571), (862, 580), (828, 592), (791, 593),
            (752, 586), (723, 579), (705, 568), (691, 575), (714, 609),
            (740, 621), (754, 609), (774, 610), (795, 631), (819, 640), (840, 649),
            (836, 673), (812, 700), (789, 720), (765, 748), (701, 774), (640, 798),
            (624, 775), (615, 740), (606, 711), (584, 679), (564, 648), (544, 615), (532, 598),
            (533, 646), (516, 667), (500, 664), (493, 646), (492, 613), (468, 610),
            (429, 605), (381, 598), (344, 607), (326, 626), (302, 642),
            (271, 647), (221, 633), (189, 614), (164, 591), (133, 572), (90, 552),
            (94, 506), (93, 480)]
    geometry = polygons(union_all([make_valid(Polygon(lookup(x))) for x in (main, iberia)]))
    return feature(orient_polygons(geometry), "Umayyad Caliphate", "الخلافة الأموية", 750, 750,
                   SHEPHERD + "shepherd-c-053.jpg", "Public Domain",
                   method="Schematic hand digitization of the 750 CE outline; generalized coastlines and frontiers.")


def trace_babylon():
    # Shepherd p.8, upper panel, reference cities and corresponding modern positions.
    lookup = model([
        (241, 187, 28.98, 41.01), (320, 179, 35.15, 42.03),
        (320, 276, 34.89, 36.92), (309, 335, 35.20, 33.27),
        (331, 335, 36.28, 33.51), (306, 370, 35.22, 31.78),
        (450, 362, 44.42, 32.54), (507, 347, 48.26, 32.19),
        (414, 280, 43.15, 36.36), (464, 307, 48.52, 34.80),
    ], quadratic=False)
    edge = [(294, 364), (310, 338), (324, 309), (333, 286), (345, 274), (362, 266),
            (382, 254), (395, 253), (407, 267), (425, 283), (440, 309), (449, 325),
            (452, 337), (467, 354), (482, 372), (501, 385), (510, 400), (503, 408),
            (485, 405), (470, 397), (447, 388), (428, 368), (415, 352), (395, 340),
            (386, 329), (377, 329), (363, 340), (342, 353), (322, 363), (305, 368)]
    geometry = orient_polygons(Polygon(lookup(edge)))
    return feature(geometry, "Neo-Babylonian Empire", "الإمبراطورية البابلية الحديثة", -580, -600,
                   SHEPHERD + "shepherd-c-008.jpg", "Public Domain", check=True,
                   method="Schematic hand digitization of the Chaldean Empire on the circa 600 BCE plate; 580 BCE outline unverified.")


def trace_sykes():
    lookup = model([
        (122, 262, 24, 40), (455, 282, 32, 40), (781, 281, 40, 40), (1099, 265, 48, 40),
        (80, 469, 24, 36), (428, 493, 32, 36), (774, 491, 40, 36), (1111, 470, 48, 36),
        (417, 709, 32, 32), (776, 706, 40, 32), (1126, 686, 48, 32),
    ], quadratic=True)
    lines = [
        ("Zone A–B demarcation", "خط الفصل بين المنطقتين أ وب",
         [(580, 653), (596, 665), (607, 680), (653, 681), (689, 663), (731, 635),
          (772, 604), (816, 572), (869, 548), (921, 536), (942, 514), (966, 490), (993, 462)]),
        ("French direct zone / zone A", "الحد بين النفوذ الفرنسي المباشر والمنطقة أ",
         [(581, 650), (591, 615), (611, 586), (621, 550), (626, 506), (641, 479), (667, 453),
          (708, 438), (755, 433), (796, 430), (836, 424), (872, 416), (912, 417), (966, 417)]),
        ("British direct zone / zone B", "الحد بين النفوذ البريطاني المباشر والمنطقة ب",
         [(559, 837), (591, 804), (631, 774), (685, 752), (739, 738), (785, 730),
          (823, 727), (854, 730), (902, 750), (946, 771), (991, 796), (1031, 834), (1039, 848)]),
        ("Proposed international zone", "حدود المنطقة الدولية المقترحة",
         [(512, 752), (530, 728), (540, 701), (550, 669), (554, 651), (570, 661), (587, 670),
          (584, 691), (580, 722), (567, 737), (548, 741), (512, 752)]),
    ]
    return [feature(LineString(lookup(points)), en, ar, 1916, 1916, SYKES, "Public historical facts",
                    check=True, source_map_year=1964,
                    method="Generalized hand trace of the proposed 1916 demarcations on the UK Foreign Office map held by LOC.")
            for en, ar, points in lines]


def roman(cache):
    raw = fetch(cache, "awmc_roman_117.geojson", AWMC + ROMAN_PATH)
    data = json.loads(raw.read_bytes())
    geometry = precise(union_all([make_valid(shape(f["geometry"])) for f in data["features"]]), .015)
    return feature(geometry, "Roman Empire", "الإمبراطورية الرومانية", 117, 117,
                   AWMC + ROMAN_PATH, "ODbL-1.0",
                   attribution="Ancient World Mapping Center, UNC–Chapel Hill; Barrington Atlas and OpenStreetMap contributors.")


def build(cache, out):
    gpl = fetch(cache, "historical_gpl_pinned.txt", HIST + "LICENSE")
    odbl = fetch(cache, "awmc_odbl.txt", AWMC + "LICENSE.txt")
    (out / "historical-basemaps-GPL-3.0.txt").write_bytes(gpl.read_bytes())
    (out / "AWMC-ODbL-1.0.txt").write_bytes(odbl.read_bytes())
    layers = {
        "umayyad_750": [trace_umayyad()],
        "abbasid_850": from_atlas(cache, "800", 850, 800,
                                 [(("Abbasid Caliphate",), "Abbasid Caliphate", "الخلافة العباسية")], True),
        "ottoman_1914": from_atlas(cache, "1914", 1914, 1914,
                                  [(("Ottoman Empire",), "Ottoman Empire", "الدولة العثمانية")]),
        "mandates_1920s": from_atlas(cache, "1920", 1920, 1920, [
            (("Mesopotamia (GB)",), "British Mandate for Mesopotamia", "الانتداب البريطاني على العراق"),
            (("Mandatory Palestine (GB)",), "British Mandate for Palestine", "الانتداب البريطاني على فلسطين"),
            (("Syria (France)",), "French Mandate for Syria and Lebanon", "الانتداب الفرنسي على سوريا ولبنان"),
        ]),
        "mongol_1279": from_atlas(cache, "1279", 1279, 1279, [
            (("Great Khanate",), "Great Khanate (Yuan)", "الخاقانية الكبرى (أسرة يوان)"),
            (("Ilkhanate",), "Ilkhanate", "الدولة الإلخانية"),
            (("Chagatai Khanate",), "Chagatai Khanate", "خانية جغتاي"),
            (("Khanate of the Golden Horde",), "Golden Horde", "القبيلة الذهبية"),
        ]),
        "roman_117": [roman(cache)],
        "achaemenid_500bc": from_atlas(cache, "bc500", -500, -500,
                                     [(("Achaemenid Empire",), "Achaemenid Empire", "الإمبراطورية الأخمينية")]),
        "babylon_580bc": [trace_babylon()],
        "sykes_picot_1916": trace_sykes(),
    }
    for name, features in layers.items():
        write_json(out / "history" / f"{name}.geojson", {"type": "FeatureCollection", "features": features})
        print(name, len(features))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path(tempfile.gettempdir()) / "maven-map-v2-data")
    parser.add_argument("--output", type=Path, default=DATA)
    args = parser.parse_args()
    args.cache.mkdir(exist_ok=True, parents=True)
    args.output.mkdir(exist_ok=True, parents=True)
    build(args.cache, args.output)


