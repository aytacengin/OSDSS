# Battery reading and pinout references

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/battery-service.ar.md)

</div>

The Battery module reads a connected battery through an explicitly selected **CP2112 USB–SMBus adapter**. Its interface, field labels and pinout gallery use the 12 application languages. Standard readings are read-only; a separate, explicitly confirmed R2 chip-restart operation is available. These services are experimental; no battery/model/firmware combination has been verified on hardware in OSDSS.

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

Derived results include reported full-charge/design-capacity ratio, voltage × signed current, and maximum-minus-minimum of at least two positive cell readings. These are calculations from reported measurements, not a battery-health verdict. The standard snapshot has no firmware-version field; the reference’s separate ReadFW handler was empty. The separate restart precheck reads the BMS firmware identity.

## Results and reports

Read outcomes are `success`, `partial`, `failed` or `cancelled`; `success` describes reading completeness, not battery health. Each field keeps its actual value/unit/raw data or error. Transport calls have bounded timeouts; a native call still awaiting cleanup prevents another open of the same adapter until it returns.

`battery_service.read_battery(adapter, gauge_profile="sbs", timeout=2.0)` is the Python API; `battery_transport.discover_adapters()` returns selectable adapters. Local `export_battery_report(result, path)` and `export_battery_csv(result, path)` preserve the observation timestamp and data without overwriting an existing file. CSV text is escaped against spreadsheet formulas. Local reports may contain serial numbers; operation logs contain the read outcome and errors, not the measurement report.

[Five original connector diagrams](../assets/battery-pinouts/README.md) cover DJI Mavic 2 Pro / Zoom, Mavic Air, Air 2, Mini 2 and Mavic Mini. The source UI tab/control bindings, image hashes and both source EXE hashes are recorded in the manifest. The original PNG bytes are unchanged; diagram associations do not establish compatibility with every battery revision. Check the model and connector orientation against the actual battery.

The module does not implement Unseal, Clear PF or protection changes. The R2 restart explicitly confirmed by the user and described below is its only chip-restart operation. Source binaries were inspected statically, not executed. Automated tests use simulated adapter data and real local image files; they do not replace hardware verification.

## CP2112 connection overview

![CP2112 connection overview](../assets/battery-pinouts/cp2112-connection.svg)

The original OSDSS diagram shows USB → CP2112 and the SDA/SCL/GND signal connections. It is a schematic illustration, not a photograph or physical pin-order drawing. Verify actual pins against the adapter labels and the battery-specific diagram. The logic/pull-up level must suit the battery; built-in pull-ups on the Silicon Labs evaluation board must not be assumed on every adapter. [CP2112 datasheet](https://www.silabs.com/documents/public/data-sheets/cp2112-datasheet.pdf) · [CP2112-EK](https://www.silabs.com/documents/public/user-guides/CP2112-EK.pdf).

The panel has four tabs: Measurements, Reading history, Battery connections and CP2112 connection guide. History keeps the last 200 manually requested readings in the current session and can be cleared; changing the adapter or read profile clears it. A disconnected battery may have been replaced, so this is not a persistent battery identity/history database. The current snapshot can be saved with the JSON or CSV buttons.

The connection guide also offers eight battery variants with manufacturer-source links, nominal voltage and charging-voltage limits. These are specifications, not external power-supply settings. Every external-supply value remains unverified (`null`); the Mini 2 source discrepancy is recorded explicitly. Match the exact battery label and revision; do not apply a listed charging limit directly to the terminals. [battery-specs.json](../assets/battery-pinouts/battery-specs.json).

<a id="normal-bms-restart"></a>

## Conditional R2 BMS restart

`battery_service.reset_battery_chip(adapter, gauge_profile="bq40z50", confirmed=False, ...)` is separate from reading. In the interface, **Restart BMS chip** requires an explicitly selected adapter, the `bq40z50` profile and a confirmation whose default is No. No automatic restart runs when the module opens or after a reading.

Before requesting a restart, the same newly opened connection reads DeviceType, FirmwareVersion and OperationStatus. DeviceType and the firmware DeviceNumber must consistently identify `0x4500`; the response must follow the R2 format with firmware major version 2, and the chip must already report unsealed or full-access state. Sealed, unknown or unsupported identities, firmware or access states block the request. There is no automatic Unseal, PF clearing, key sequence or security-state write.

The implementation sends at most one restart request and never retries it automatically. `request_sent` records HID-request submission: `False`, `True` or `None` when uncertain; `transport_status` separately records SMBus completion. A timeout can therefore leave `request_sent=True` with unknown completion. Cancellation after submission stops observation, not the chip operation. Results distinguish `blocked`, `failed`, `cancelled`, `unverified` and `unknown`; `reset_verified` remains `False`. A transfer acknowledgment proves neither a restart nor its completion. Firmware minor data is retained as raw hexadecimal; custom firmware reporting the same identity cannot be distinguished by these checks. This chip profile is not a DJI battery-model compatibility claim.

Operation logs use `battery-reset` with the observed BMS/firmware context; adapter paths, serial numbers and fixed write data are excluded. Interface text has 12 languages and this guide has five. Validation uses simulated I/O; no hardware verification has been performed. The identity format follows the [TI bq40z50-R2 reference, section 14.1.3](https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf).

<a id="battery-killer-service-review"></a>

## BatteryKiller source-operation findings

Static inspection of the supplied 13 June and 26 June 2021 binaries found non-empty, matching bodies for five battery-operation handlers; the separate adapter Reset is listed for comparison. Neither binary was executed. These observations describe the source code, not a verified battery outcome. [Source identities and migration scope](reference-migration.md#battery-reference).

| Source control | Handler | Observed body |
| --- | --- | --- |
| Unseal | `button2_Click` | Writes embedded fixed data. |
| Unseal 2 | `unseal_old_button_Click` | A separate non-empty unseal implementation; the body matches between versions. |
| Clear PF | `button3_Click` | Writes and checks the transfer result. |
| Clear PF 2 | `button5_Click_1` | Reads, writes and produces diagnostics; no check tied to the expected PF outcome was found. |
| Reset Chip | `button6_Click` | A single SMBus write, separate from the access/protection flows. |
| Reset | Separate adapter control | Resets the CP2112 bridge and closes the connection; it is distinct from Reset Chip. |

The selected bodies contain no model/chip/firmware, voltage or temperature gate, and no readback confirming the expected final device state. A successful transfer alone does not demonstrate unsealing, PF clearing or a successful restart. In particular, the Clear PF 2 reads are not proof of a verified PF result. The reviewed startup/connection bodies only open and configure the CP2112; no chip/firmware read or model selection was found in those bodies.

**Unseal and Clear PF remain unimplemented in OSDSS.** Standard battery reading remains read-only; the separate R2 restart API adds fresh identity/access checks rather than copying the unchecked reference handler. The source’s adapter Reset is not implemented as a separate UI action. A populated reference handler does not establish model compatibility.

The TI reference distinguishes access level, device reset and PF-data reset as separate concepts; that chip-specific description does not establish compatibility with all DJI batteries. [TI bq40z50-R2 reference](https://www.ti.com/lit/ug/sluubk0b/sluubk0b.pdf).
