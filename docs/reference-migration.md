# Primary reference and migration

The primary technical reference is the maintainer's existing **DJI Service Tool** project. It contains separate connection/protocol code, a central model registry, gimbal work and a parameter editor, alongside the original application.

The initial open-source foundation uses the reference's model names/codes as catalog metadata and its architectural lessons. It does not import or execute the original application.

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
