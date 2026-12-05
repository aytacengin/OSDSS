# Architecture

The project is a Python library with command-line tools. Its primary reference is the maintainer's DJI Service Tool project.

```text
Python API / command-line tools
        |
        +-- Device profiles: exact model and per-operation capabilities
        +-- Service modules: independent functional domains
        +-- Local board-document catalog
        +-- Translation catalogs
        |
Future model-specific adapters
        |
Future USB / serial / battery transport layer
```

## Implemented foundation

The profile loader validates explicit module/operation declarations. The module registry contains immutable operation definitions. The command line inspects this catalog. Board-document commands index local filenames and metadata. Translation catalogs cover module titles and status labels.

No live drone or battery transport is implemented. Service module definitions are API planning boundaries, not working device operations.

## Separation rules

1. A module describes an area of work; a profile describes what is known for a particular model.
2. Model-specific implementations belong in future adapters, not UI code or global condition chains.
3. Reading and writing remain distinct capabilities.
4. Physical identity must be established independently of a changing USB address or COM name.
5. Connection restoration, command acknowledgement and operation completion are distinct observations.
6. Battery compatibility needs a battery model/controller profile. An aircraft model alone is insufficient.
7. Board documents need an explicit model, board identifier and revision mapping. Filename matches are suggestions for review.

## Future implementation contract

An implementation should return a structured result containing the operation, model, firmware, observed outcome and a report reference. Timeouts and unknown outcomes must not become success. Cancellation and reconnect behavior need their own tests.

Device-changing procedures need an explicit model-specific implementation and a documented validation procedure. A `verified` metadata value alone never dispatches a device command.
