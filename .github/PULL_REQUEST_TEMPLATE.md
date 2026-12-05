# Pull request template

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/.github/PULL_REQUEST_TEMPLATE.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/.github/PULL_REQUEST_TEMPLATE.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/.github/PULL_REQUEST_TEMPLATE.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/.github/PULL_REQUEST_TEMPLATE.ar.md)

</div>

## Problem and change

Explain what this fixes or adds. Link the related issue.

## Model and module scope

State the affected profile(s), operation(s) and firmware, or “catalog/documentation only”.

## Validation

List commands and actual results. Distinguish offline tests from hardware tests. Link reviewed evidence where applicable.

## Source and attribution

For imported code or data, state its origin and license. Describe any relevant limitations.

## Checklist

- [ ] I checked languages first, updated all five versions of each affected page and recorded the translation review.
- [ ] `python tools/check_languages.py` passes.

- [ ] I ran the relevant offline tests, or explained why they do not apply.
- [ ] Documentation and capability status reflect the actual implementation.
- [ ] I checked the contribution for credentials, private device data and unrelated files.
