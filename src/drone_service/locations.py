"""Offline location choices with stable source IDs and separate display names.

Countries/settlements: Countries States Cities Database, ODbL-1.0.
Localized country labels: Unicode CLDR 48, Unicode-3.0. Original notices and
snapshot provenance are packaged in location_data. Coverage is a community
snapshot, not every settlement or a guarantee of current political boundaries.
No device location, hostname, network or geolocation service is consulted.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
import gzip
import io
import json
from importlib.resources import files
from pathlib import Path
from types import MappingProxyType
from typing import Mapping
import unicodedata


def normalize_search(value: str) -> str:
    """Case/width/accent-insensitive Latin search without removing Indic vowels."""
    if not isinstance(value, str):
        raise TypeError("Search text must be a string")
    value = unicodedata.normalize("NFKD", value.casefold()).translate(str.maketrans({
        "ı": "i", "ø": "o", "ł": "l", "đ": "d", "æ": "ae", "œ": "oe"}))
    result, latin = [], False
    for character in value:
        if unicodedata.category(character).startswith("M"):
            if not latin:
                result.append(character)
            continue
        latin = "LATIN" in unicodedata.name(character, "")
        result.append(character if character.isalnum() else " ")
    return " ".join("".join(result).split())


@dataclass(frozen=True)
class Country:
    code: str
    name: str
    native: str
    translations: Mapping[str, str]
    aliases: tuple[str, ...] = ()
    city_count: int = 0

    def display_name(self, language="en") -> str:
        return self.translations.get(language) or self.name


@dataclass(frozen=True)
class City:
    id: int
    name: str
    region: str
    region_code: str
    country_code: str
    label: str


class LocationCatalog:
    """Read countries once; lazily load/cache at most eight countries' cities."""
    def __init__(self, directory=None):
        self._root = Path(directory) if directory is not None else files("drone_service").joinpath("location_data")
        value = json.loads(self._root.joinpath("countries.json").read_text(encoding="utf-8"))
        if value.get("schema_version") != 1:
            raise ValueError("Unsupported location catalog")
        countries = []
        for row in value["countries"]:
            countries.append(Country(row["code"], row["name"], row["native"],
                MappingProxyType(dict(row["translations"])), tuple(row.get("aliases", ())), row["city_count"]))
        self._countries = tuple(countries)
        self._by_code = {country.code: country for country in countries}
        if len(self._countries) != len(self._by_code):
            raise ValueError("Duplicate country code in location catalog")

    def countries(self, language="en") -> tuple[Country, ...]:
        return tuple(sorted(self._countries, key=lambda item: (normalize_search(item.display_name(language)), item.code)))

    def country(self, code: str) -> Country:
        if not isinstance(code, str):
            raise KeyError(code)
        return self._by_code[code.upper()]

    @lru_cache(maxsize=8)
    def _city_records(self, code):
        country = self.country(code)
        compressed = self._root.joinpath("cities", country.code + ".json.gz").read_bytes()
        with gzip.GzipFile(fileobj=io.BytesIO(compressed)) as stream:
            raw = stream.read(16 * 1024 * 1024 + 1)
        if len(raw) > 16 * 1024 * 1024:
            raise ValueError("Country location data exceeds its size limit")
        value = json.loads(raw)
        if value.get("schema_version") != 1 or value.get("country_code") != country.code:
            raise ValueError("Country location data does not match its catalog entry")
        regions = {int(row[0]): (row[1], row[2]) for row in value["regions"]}
        records = []
        for identity, name, region_id, label in value["cities"]:
            region, region_code = regions[region_id] if region_id is not None else ("", "")
            records.append(City(identity, name, region, region_code, country.code, label))
        if len(records) != country.city_count or len({record.id for record in records}) != len(records):
            raise ValueError("Country location records do not match their expected count/IDs")
        return tuple((record, normalize_search(record.label)) for record in records)

    def cities(self, country_code, query="", limit=None) -> tuple[City, ...]:
        code = self.country(country_code).code  # Reject unknown/path-like keys before reading any file.
        if limit is not None and (type(limit) is not int or limit < 0):
            raise ValueError("City result limit must be a nonnegative integer or None")
        query = normalize_search(query)
        records = self._city_records(code)
        if not query:
            selected = tuple(record for record, _ in records)
        else:
            words = query.split()
            selected = tuple(record for record, search in records if all(word in search for word in words))
        return selected if limit is None else selected[:limit]
