# Source and desktop releases

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/releases.ar.md)

</div>

Alpha.6 lists every USB device reported by USB Nexus without a DJI vendor filter. Select the device explicitly, even when only one is listed; Refresh reloads the list. A missing selection never switches to another device. USB serial adapters may appear as their underlying USB device; a COM port alone is not a shareable USB device. Windows devices absent from the USB Nexus inventory cannot be shared through this list. Device listing does not establish DJI service compatibility. Sharing still requires approval of the selected technician.

Alpha.5 adds the shared OSDSS drone icon to both Windows executables, window titles and taskbar entries. The original SVG, PNG and multi-resolution ICO live in `assets/branding`; the application still has 12 UI languages and documentation has five.


The project includes the Python library, a native Qt technician application and the single-file Windows x64 customer application **`customer.exe`**. The technician uses the main OSDSS package; the customer downloads and opens only `customer.exe`. USB support preparation may require Windows administrator approval or a restart. Experimental artifacts are distributed through [GitHub Releases](https://github.com/aytacengin/OSDSS/releases); check the matching version's assets and validation notes. These are not stable releases or hardware-compatibility evidence. See the [USB Bridge guide](usb-bridge.md).

The configured customer download address is [djiservicetool.com/api/download/customer.exe](https://djiservicetool.com/api/download/customer.exe). GitHub Releases hosts the EXE and corresponding source artifacts. See the [USB Bridge guide](usb-bridge.md) for website deployment and validation.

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
