# Languages and the first check for every update

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/languages.ar.md)

</div>

Every maintained project document and issue form is available in **English, Turkish, Simplified Chinese, Hindi and Arabic**. The language row at the top opens the same page or form in another language. This covers the welcome pages, technical guides, model matrix, contribution/support/security documents, roadmap, changelog, PR templates and project instructions.

## Required workflow

1. Before editing anything, run `python tools/check_languages.py`. Fix existing missing or stale language coverage before publication.
2. Update the English source and all four translations of every affected page in the same change. Keep behavior, counts, examples, prerequisites and limitations equivalent. Update translated issue forms together.
3. Register a new page family in `docs/translation-status.json` with all five paths. Keep the language row near the top and link related documents to their corresponding translation.
4. Review the texts, then run `python tools/record_translation_review.py PAGE_ID` for each changed family (or `form:FORM_ID` for a form). This records hashes; it does not create or verify translations semantically. Do not use it to conceal an unfinished translation.
5. Run the language check again, followed by relevant tests. GitHub Actions runs this check before the package tests. Every publication must keep it passing.

The checker detects missing pages, missing navigation, broken documentation links and files changed since their recorded translation review. Human review is still needed for meaning and translation quality. New translations welcome community review.

## Documentation versus application language

The reference interface and catalog labels have 12 languages: `en`, `tr`, `zh`, `hi`, `ar`, `de`, `fr`, `it`, `ru`, `sw`, `th`, `zh_tw`. GitHub documents/forms have five languages; existing PCB controls support English/Turkish. CLI help remains English; technical logs retain their source language. The default desktop interface lists all available COM and USB/LibUSB connections. Listing or refreshing performs discovery only; it does not send model or firmware queries. Select the exact connection and choose **Connect** to query only that device's model and firmware and match its identity against the 59-profile catalog. A disconnected or missing selection does not fall back to another device. Listing a connection does not establish device support; selecting it does not verify its physical identity or remote origin, or authorize writes or movement. `--demo` stays offline with four fixtures; screenshot/self-check modes do not probe hardware. [Interface guide](../examples/reference-ui/README.md).

Keep module IDs, operation IDs, model codes, status values, commands and filenames stable. Scripts must consume machine-readable keys, not translated labels. Preserve original license texts. Arabic prose uses right-to-left direction where appropriate, with left-to-right commands.

```bash
python tools/check_languages.py
python -m drone_service --language tr modules
python -m drone_service --language fr profile mini-3-pro
```

All twelve catalogs must contain the same module/status keys. Language edits must not change device communication behavior.
