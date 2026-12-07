# Source and desktop releases

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

The project includes the Python library, a native Qt desktop application and an experimental Windows x64 package. The same desktop executable provides the technician workspace and the USB Bridge customer mode through `--customer`; `OSDSS Customer Mode.cmd` opens that mode. Experimental test packages are distributed through [GitHub Releases](https://github.com/aytacengin/OSDSS/releases); check that page for available packages and their validation notes. These packages are not stable releases or evidence of hardware compatibility. See the [USB Bridge guide](usb-bridge.md) for setup and current verification limits.

Keep changes under `Unreleased` in CHANGELOG.md while developing. Create a release only when there is a coherent, tested increment. Early `0.x` versions may change APIs; describe changes explicitly.

Before every change and before a release, run `python tools/check_languages.py` and synchronize all affected pages in the five documentation languages. Before a release, verify installation in a clean environment, the offline suite, bundled profile/translation files and documentation examples. Review the exact commit to be tagged. Hardware claims need their own evidence and model/firmware scope.

## Release-note template

```markdown
# Version <number>

## What changed
- Concrete changes included in this version.

## Available features
- List implemented operations and their scope.

## Device compatibility
- Exact model/firmware combinations and evidence links, or “No hardware operations yet”.

## Validation
- Offline test run link and platform matrix.
- Separate hardware reports, if applicable.

## Known limitations
- Incomplete functionality, untested environments and unresolved issues.

## Upgrade notes
- Required configuration or API changes.

## Contributors
- Credit the people whose work is included.
```

Do not call a source snapshot a tested firmware package. GitHub's automatically generated source ZIP is an archive of repository files, not an executable application.
