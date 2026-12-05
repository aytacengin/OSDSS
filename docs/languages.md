# Languages

The foundation preserves the 12 language codes from the primary reference's language configuration:

| Code | Language |
| --- | --- |
| `tr` | Türkçe / Turkish |
| `en` | English |
| `ru` | Русский / Russian |
| `hi` | हिन्दी / Hindi |
| `ar` | العربية / Arabic |
| `de` | Deutsch / German |
| `zh` | 简体中文 / Simplified Chinese |
| `fr` | Français / French |
| `it` | Italiano / Italian |
| `sw` | Kiswahili / Swahili |
| `zh_tw` | 繁體中文 / Traditional Chinese |
| `th` | ไทย / Thai |

**Current translated scope:** module titles and capability-status labels in all 12 languages. The project introduction is available in five languages:

- [English](../README.md)
- [Türkçe / Turkish](../README.tr.md)
- [简体中文 / Simplified Chinese](../README.zh.md)
- [हिन्दी / Hindi](../README.hi.md)
- [العربية / Arabic](../README.ar.md)

Other documentation is currently English and Turkish. Operation descriptions, CLI help and validation errors remain English. The new labels and translated introductions welcome community language review; the original application's full translation set has not been migrated.

When updating a README, keep the project stage, module status, installation commands and language links consistent across the five introductions. Keep code identifiers, command names and filenames unchanged when translating prose. The Arabic page uses right-to-left text with left-to-right command blocks.

```bash
python -m drone_service --language tr modules
python -m drone_service --language fr profile mini-3-pro
```

Machine-readable module ids, operation ids and status values remain unchanged. Scripts should use these stable fields rather than translated labels.

Translations are separate JSON files in `src/drone_service/locales/`. Improve one language at a time and run the tests; all languages must contain the same module and status keys. No language change should modify device communication behavior.

The optional native PCB widget currently has English and Turkish controls. This is separate from the 12-language module/status catalog.
