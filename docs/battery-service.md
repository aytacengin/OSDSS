# Battery reading and pinout references

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.ar.md)

</div>

The Battery module reads a connected battery through an explicitly selected **CP2112 USB–SMBus adapter**. Its interface, field labels and pinout gallery use the 12 application languages. This is an experimental read-only service; no battery/model/firmware combination has been verified on hardware in OSDSS.

## Start a reading

Install the optional battery dependency alongside the interface dependencies from the repository root:

```bash
python -m pip install ".[boards,board-ui,transport,battery]"
python examples/reference-ui/main.py --language en
```

Open Battery, choose Find adapters, select the actual connected adapter and choose a read profile. Read battery starts one snapshot; Cancel reading stops the read. Selecting a pinout image does not select a read profile or identify the connected battery.

| Read profile | What it reads |
| --- | --- |
| `sbs` (default) | 32 standard SBS fields; no cell-voltage registers. |
| `bq40z50` | The standard fields and four chip-specific cell registers; select only for an independently identified chip. |
| `battery-killer-reference` | The standard fields and four cell-register mappings observed in the supplied reference’s ReadInfo flow; experimental. |

The snapshot includes temperature, pack voltage, signed current, charge/capacity, cycle count, reported manufacturer/device data and status flags. Unknown scaling or units stay unknown; raw values are retained. Cell entries that are missing, zero or positive remain distinct. Four register slots do not prove the physical cell count.

Derived results include reported full-charge/design-capacity ratio, voltage × signed current, and maximum-minus-minimum of at least two positive cell readings. These are calculations from reported measurements, not a battery-health verdict. Firmware is unavailable: the standard read has no firmware-version field, and the reference’s separate ReadFW handler was empty.

## Results and reports

Read outcomes are `success`, `partial`, `failed` or `cancelled`; `success` describes reading completeness, not battery health. Each field keeps its actual value/unit/raw data or error. Transport calls have bounded timeouts; a native call still awaiting cleanup prevents another open of the same adapter until it returns.

`battery_service.read_battery(adapter, gauge_profile="sbs", timeout=2.0)` is the Python API; `battery_transport.discover_adapters()` returns selectable adapters. Local `export_battery_report(result, path)` and `export_battery_csv(result, path)` preserve the observation timestamp and data without overwriting an existing file. CSV text is escaped against spreadsheet formulas. Local reports may contain serial numbers; operation logs contain the read outcome and errors, not the measurement report.

[Five original connector diagrams](../assets/battery-pinouts/README.md) cover DJI Mavic 2 Pro / Zoom, Mavic Air, Air 2, Mini 2 and Mavic Mini. The source UI tab/control bindings, image hashes and both source EXE hashes are recorded in the manifest. The original PNG bytes are unchanged; diagram associations do not establish compatibility with every battery revision. Check the model and connector orientation against the actual battery.

The module does not implement chip unlocking, protection changes or resets. Source binaries were inspected statically, not executed. Automated tests use simulated adapter data and real local image files; they do not replace hardware verification.

## CP2112 connection overview

![CP2112 connection overview](../assets/battery-pinouts/cp2112-connection.svg)

The original OSDSS diagram shows USB → CP2112 and the SDA/SCL/GND signal connections. It is a schematic illustration, not a photograph or physical pin-order drawing. Verify actual pins against the adapter labels and the battery-specific diagram. The logic/pull-up level must suit the battery; built-in pull-ups on the Silicon Labs evaluation board must not be assumed on every adapter. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

The panel has four tabs: Measurements, Reading history, Battery connections and CP2112 connection guide. History keeps the last 200 manually requested readings in the current session and can be cleared; changing the adapter or read profile clears it. A disconnected battery may have been replaced, so this is not a persistent battery identity/history database. The current snapshot can be saved with the JSON or CSV buttons.

The connection guide also offers eight battery variants with manufacturer-source links, nominal voltage and charging-voltage limits. These are specifications, not external power-supply settings. Every external-supply value remains unverified (`null`); the Mini 2 source discrepancy is recorded explicitly. Match the exact battery label and revision; do not apply a listed charging limit directly to the terminals. [battery-specs.json](../assets/battery-pinouts/battery-specs.json).
