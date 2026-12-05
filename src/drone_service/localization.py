"""Localized catalog labels; machine-readable ids remain stable across languages."""

import json
from importlib.resources import files
from types import MappingProxyType

SUPPORTED_LANGUAGES = MappingProxyType({
    "tr": "Türkçe", "en": "English", "ru": "Русский", "hi": "हिन्दी",
    "ar": "العربية", "de": "Deutsch", "zh": "简体中文", "fr": "Français",
    "it": "Italiano", "sw": "Kiswahili", "zh_tw": "繁體中文", "th": "ไทย",
})


def catalog_labels(language: str = "en") -> dict:
    if language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unknown language: {language}")
    path = files("drone_service").joinpath("locales", f"{language}.json")
    return json.loads(path.read_text(encoding="utf-8"))
