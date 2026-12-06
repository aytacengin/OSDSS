"""Reproduce the offline location subset from downloaded, pinned data files.

No network calls. Input is the source directory recorded in provenance.json:
CSC v5.2.0-export.1 combined JSON gzip, release notices/LICENSE/README, and CLDR
48.0.0 territories JSON for the 12 UI locales. Output data remains ODbL-1.0;
country translations retain their Unicode-3.0 notice. Do not execute inputs.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from drone_service.locations import normalize_search

CSC_TAG = "v5.2.0-export.1"
CSC_COMMIT = "9b255c45fc53e02a8dff547d88558d4fe91784d5"
CSC_ASSET = "json-countries+states+cities.json.gz"
CSC_SHA256 = "d748ee4faf6c8bda6c9f7f30e9126b14cb9e5fb0b6c187162a083e715479475d"
CLDR_TAG = "48.0.0"
CLDR_COMMIT = "4d06be52b51bb2f75688d0abe55c52a66afed790"
LANGUAGES = {"en": "en", "tr": "tr", "zh": "zh", "hi": "hi", "ar": "ar", "de": "de",
             "fr": "fr", "it": "it", "ru": "ru", "sw": "sw", "th": "th", "zh_tw": "zh-Hant"}


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode("utf-8")


def build(source, output):
    source, output = Path(source), Path(output)
    asset = source / CSC_ASSET
    if checksum(asset) != CSC_SHA256:
        raise ValueError("CSC source does not match the pinned release asset SHA256")
    data = json.loads(gzip.decompress(asset.read_bytes()))
    countries, inputs = [], [{"path": CSC_ASSET, "sha256": CSC_SHA256,
        "size_bytes": asset.stat().st_size,
        "url": f"https://github.com/dr5hn/countries-states-cities-database/releases/download/{CSC_TAG}/json-countries%2Bstates%2Bcities.json.gz"}]
    territory_labels = {}
    for language, locale in LANGUAGES.items():
        path = source / "cldr" / (locale + ".json")
        document = json.loads(path.read_text(encoding="utf-8"))
        territory_labels[language] = document["main"][locale]["localeDisplayNames"]["territories"]
        inputs.append({"path": "cldr/" + path.name, "sha256": checksum(path), "size_bytes": path.stat().st_size,
            "url": f"https://raw.githubusercontent.com/unicode-org/cldr-json/{CLDR_COMMIT}/cldr-json/cldr-localenames-full/main/{locale}/territories.json"})
    output.mkdir(parents=True, exist_ok=True)
    (output / "cities").mkdir(exist_ok=True)
    total_cities = total_regions = duplicates = 0
    country_choice_overrides = {}
    all_ids = set()
    fallback_names = {language: [] for language in LANGUAGES}
    for country in sorted(data, key=lambda value: value["iso2"]):
        code = country["iso2"]
        regions = [[region["id"], region["name"], region.get("iso2") or ""] for region in country["states"]]
        source_rows = [(city, region) for region in country["states"] for city in region["cities"]]
        source_rows += [(city, None) for city in country.get("cities", [])]
        if code == "TR":
            # The registration selector's Turkish "city" means an il (province),
            # not the source's mixed city/town/district records. Keep this policy
            # local to Turkey; do not classify settlements in other countries.
            if len(regions) != 81 or {region[2] for region in regions} != {f"{number:02}" for number in range(1, 82)}:
                raise ValueError("Turkey's province source must contain exactly codes 01..81")
            country_choice_overrides[code] = {
                "selection_kind": "province", "choice_count": 81,
                "source_city_records_replaced": len(source_rows),
                "source": "CSC Turkey state/province records",
                "id_rule": "Negative source state ID; other countries retain positive source city IDs",
                "label_rule": "Province name only, without district or repeated region suffix"}
            source_rows = [({"id": -region["id"], "name": region["name"]}, region) for region in country["states"]]
        base_labels = [(city, region, city["name"] + (" — " + region["name"] if region and code != "TR" else "")) for city, region in source_rows]
        counts = Counter(normalize_search(label) for _, _, label in base_labels)
        cities = []
        for city, region, label in base_labels:
            identity = city["id"]
            if identity in all_ids:
                raise ValueError(f"Duplicate source city ID: {identity}")
            all_ids.add(identity)
            if counts[normalize_search(label)] > 1:
                label += f" [#{identity}]"
                duplicates += 1
            if len(label) > 120:
                raise ValueError(f"City label exceeds the registration field limit: {identity}")
            cities.append([identity, city["name"], region["id"] if region else None, label])
        cities.sort(key=lambda row: (normalize_search(row[3]), row[0]))
        if len(country["name"]) > 80:
            raise ValueError(f"Country name exceeds the registration field limit: {code}")
        translations = {}
        for language in LANGUAGES:
            translations[language] = territory_labels[language].get(code) or country["name"]
            if code not in territory_labels[language]:
                fallback_names[language].append(code)
        aliases = tuple(dict.fromkeys([code, country["name"], country.get("native") or "",
            *(country.get("translations") or {}).values(), *translations.values()]))
        countries.append({"code": code, "name": country["name"], "native": country.get("native") or "",
                          "translations": translations, "aliases": aliases, "city_count": len(cities)})
        target = output / "cities" / (code + ".json.gz")
        target.write_bytes(gzip.compress(encoded({"schema_version": 1, "country_code": code,
                                                "regions": regions, "cities": cities}), compresslevel=9, mtime=0))
        total_cities += len(cities)
        total_regions += len(regions)
    (output / "countries.json").write_bytes(encoded({"schema_version": 1, "countries": countries}))
    notices = {"LICENSE": "LICENSE-ODbL-1.0.txt", "README.md": "UPSTREAM-README.txt",
               "cldr/LICENSE.txt": "LICENSE-Unicode-3.0.txt"}
    notices.update({path.name: path.name for path in source.glob("NOTICE-*.txt")})
    for relative, name in notices.items():
        path = source / relative
        shutil.copyfile(path, output / name)
        if relative.startswith("cldr/"):
            url = f"https://raw.githubusercontent.com/unicode-org/cldr-json/{CLDR_COMMIT}/LICENSE"
        elif relative.startswith("NOTICE-"):
            url = f"https://github.com/dr5hn/countries-states-cities-database/releases/download/{CSC_TAG}/{relative}"
        else:
            url = f"https://raw.githubusercontent.com/dr5hn/countries-states-cities-database/{CSC_COMMIT}/{relative}"
        inputs.append({"path": relative, "sha256": checksum(path), "size_bytes": path.stat().st_size, "url": url})
    provenance = {"schema_version": 1, "database_license": "ODbL-1.0", "country_labels_license": "Unicode-3.0",
        "attribution": "Data by Countries States Cities Database — https://github.com/dr5hn/countries-states-cities-database | ODbL v1.0. Country display labels from Unicode CLDR 48.0.0, Copyright © 2015-2024 Unicode, Inc.",
        "source_release": CSC_TAG, "source_commit": CSC_COMMIT, "country_labels_version": CLDR_TAG,
        "country_labels_commit": CLDR_COMMIT, "country_count": len(countries), "region_count": total_regions,
        "city_count": total_cities, "disambiguated_city_count": duplicates,
        "country_choice_overrides": country_choice_overrides,
        "countries_without_cities": [item["code"] for item in countries if item["city_count"] == 0],
        "country_label_fallbacks": fallback_names,
        "adaptation": "Country names/codes/aliases retained; city names/IDs/region labels retained outside Turkey. Turkey's mixed settlement choices are replaced by its 81 source provinces, using negative source state IDs and province-only labels. Coordinates, population, postcodes, phone/currency/timezone data omitted. Unicode CLDR labels overlay display translations. Country gzip files are sorted; repeated normalized city+region labels receive their stable source ID. This derivative database remains ODbL-1.0.",
        "coverage": "Community-maintained snapshot of countries/territories and cities/towns/districts outside Turkey; Turkey offers only 81 provinces. Not every settlement. Source geographical associations are retained without claiming boundary authority.",
        "reproduction": "python tools/build_location_catalog.py --source-dir <downloaded inputs> --output src/drone_service/location_data",
        "inputs": inputs,
        "files": [{"path": path.relative_to(output).as_posix(), "sha256": checksum(path), "size_bytes": path.stat().st_size}
                  for path in sorted(output.rglob("*")) if path.is_file() and path.name != "provenance.json"]}
    (output / "provenance.json").write_bytes((json.dumps(provenance, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return provenance


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "src/drone_service/location_data")
    options = parser.parse_args()
    result = build(options.source_dir, options.output)
    print(json.dumps({key: result[key] for key in ("source_release", "country_count", "region_count", "city_count", "disambiguated_city_count", "countries_without_cities", "country_label_fallbacks")}, ensure_ascii=True))
