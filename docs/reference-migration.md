# Primary reference and migration

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/reference-migration.ar.md)

</div>

The primary technical reference is the maintainer's existing **DJI Service Tool** project. It contains separate connection/protocol code, a central model registry, gimbal work and a parameter editor, alongside the original application.

The initial open-source foundation uses the reference's model names/codes as catalog metadata and its architectural lessons. It does not import or execute the original application.

The expanded inventory contains 57 aircraft codes from the primary registry plus two additional Android recognition codes. Controller records are excluded. Selected declarations are extracted using Python AST literals without importing the reference application. Source fingerprints, unresolved differences and board filename hints are in `reference_catalog.json`; see the [model inventory](model-matrix.md).

This covers the central registry, selected current service components, Android gimbal reference, board archive and battery distribution. It is not an audit of every historical backup, binary or unrelated analysis folder. Exact model mappings that have not been established remain `unmapped`.

## Advanced Android gimbal reference

The source folder `android/digitech-gimbal` and supplied APK are tracked as separate versions. Recognition metadata, shared-workflow control flow and procedure boundaries were inspected. Desktop registry exclusions and source-reported device-test results are recorded separately; see [artifact identity and method-specific findings](advanced-gimbal.md). No Android UI, APK or device-command implementation is imported.

## Review one component at a time

For each proposed component, record:

1. Original file and responsible author/source.
2. License or permission allowing redistribution.
3. Dependencies, including vendor binaries and other projects' code.
4. UI, activation, account or payment dependencies that must be decoupled.
5. Device/model/firmware assumptions.
6. Offline tests and separate hardware evidence.

Keep device command implementations out of a migration until their source, behavior and compatibility have been reviewed. Preserve third-party license notices when permitted code is reused.

## Board-document reference

The maintainer has a local collection of PDF and PCB files. The library indexes such collections in place. The initial repository contains no files from that collection. Its bundled viewer has a separate license; that license does not establish the document authors' permissions.

PDF, board images, PCB layout data and electrical schematics are different document types. File extensions and names are metadata, not proof that a file contains an electrical schematic or a particular board revision.

## Battery reference

An existing DJI Battery Killer distribution was identified as an example supplied by the maintainer. The inspected folder contains an executable and DLLs; no source files were found in the source/documentation inventory. Its behavior, supported batteries and redistribution rights have not been established. No executable, DLL or implementation from it is included here.

## Related open-source work

[o-gs/dji-firmware-tools](https://github.com/o-gs/dji-firmware-tools) is a useful example of a source-based tool collection with both file-oriented and hardware-oriented tools. It is a related reference, not the primary codebase or a dependency of this foundation.
