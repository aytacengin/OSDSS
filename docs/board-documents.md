# Board schematics and PCB references

The current module can **index local PDF/PCB files and search their paths**. It records file size and filename-derived board-code/revision hints. These hints are not verified model mappings.

```bash
python -m drone_service board-index "path/to/your/board-collection"
python -m drone_service board-index "path/to/your/board-collection" --query PP003675
```

Documents stay on the user's computer. The command does not upload them, launch a viewer or change their contents. It excludes executables and reports relative paths.

## Different kinds of evidence

A PDF may be an image of a board, a repair note or an electrical schematic. A `.pcb` extension does not identify one universal format. This foundation does not decode PCB nets/components or render PDF pages. Use a suitable existing viewer for the actual file format.

The next step is a reviewed document catalog recording aircraft model, board identifier, hardware revision, document type, author/source, license and permitted distribution. Incorrect board revision matches must remain unresolved rather than silently selecting a nearby match.

The repository includes no third-party board drawings or viewer executables. Public document contributions need a clear redistribution basis and attribution. Local users may index their own collections without publishing them.
