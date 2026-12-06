# Device profiles

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/device-profiles.ar.md)

</div>

Profiles are stored under `src/drone_service/profiles/`, one JSON file per model. Use an exact profile id, such as `mini-3-pro`; the library does not guess from a similar name.

Schema 2 profiles have `schema_version`, `id`, `name`, `model_code`, `manufacturer`, `device_kind`, `reference_source_ids`, `transport_hints` and `modules`. Every catalog module and operation must be declared. The current scope accepts aircraft only. This pre-release schema replaces schema 1; external profile files need explicit migration. A typical operation entry is:

```json
{
  "status": "planned",
  "firmware_versions": [],
  "evidence": [],
  "notes": "Hardware implementation and validation are pending.",
  "required_mode": "unknown",
  "reference": {
    "state": "unmapped",
    "source_ids": [],
    "notes": "No exact model-specific reference mapping established."
  }
}
```

| Status | Meaning |
| --- | --- |
| `planned` | A candidate operation; no support claim |
| `experimental` | Work in progress with documented limitations |
| `verified` | Reviewed evidence exists for the explicitly listed firmware versions |
| `unsupported` | Unavailable for this profile, with an explanation |

The loader rejects missing operations, unknown module/operation names, duplicate JSON keys and unsupported schema versions. `verified` requires firmware versions and evidence. These checks validate structure; maintainers still have to review whether the cited evidence is genuine and sufficient.

Empty version lists do not mean all firmware versions. Wildcard verification is not accepted. An operation on one firmware must be evaluated separately on another.

## Add a model

The [inventory](model-matrix.md) preserves 59 aircraft code records, including alternative legacy codes. This is not 59 verified supported products. Controllers are intentionally excluded. Codes remain separate where sources disagree.

Copy the structure of an existing JSON profile, choose a unique id and replace all model-specific data. Start with `planned` or a justified `unsupported` status. Document the origin of the model metadata. Do not copy another model's verified status.

Run `python -m drone_service check-profiles` and the unit suite. Include the changed profile and its tests in a pull request.

## Hardware and board information

The current schema deliberately does not contain guessed USB endpoints or hardware commands. Future transport mappings must include mode, firmware, identity evidence and reconnect behavior.

Board files are cataloged separately. A folder label such as Mini 3 does not establish a correct PCB revision.

The implemented CP2112/SBS battery diagnostic backend is separate from aircraft profiles. Generic `sbs` read-only diagnostics do not require a verified DJI battery/controller profile. The explicit `bq40z50` and `battery-killer-reference` reading profiles add four cell-voltage reads; selecting one does not detect the BMS, battery model, firmware or wiring. Broader model-specific parameter writes require a separate exact battery/BMS/firmware mapping and hardware validation. Battery parameter writes, Unseal and PF clearing are not implemented. See [battery services](battery-service.md).

The separate experimental restart checks fresh `DeviceType` and firmware device identity against `0x4500`, the TI bq40z50-R2 response format and firmware major version 2. It requires the selected `bq40z50` profile, explicit confirmation and existing UNSEALED/FULL ACCESS in `OperationStatus`; sealed, unknown or unsupported states send no request. It sends one request without automatic retries. Transport acknowledgment yields `unverified`, not a verified restart; an uncertain outcome is `unknown`. Actual firmware response data are recorded for this check, while generic SBS readings still report firmware as unavailable. No automatic Unseal, PF clearing or key transfer occurs. Simulated tests are not hardware validation; self-reported identity cannot distinguish custom firmware reporting the same identity or prove DJI battery compatibility.

## Reference declarations are a separate axis

`reference.state` is `declared`, `excluded` or `unmapped`: what the inspected source declares, not what OSDSS can execute. Known `source_ids` link to the bundled reference catalog. Bulk flags, recognition tables and source comments must not become OSDSS hardware verification.

For `advanced_gimbal_calibration.calibrate`, this state describes the **primary desktop route**, not a combined verdict on every reference method. Android recognition and shared dispatch are recorded separately in `reference_catalog.json` under `advanced_calibration_review`. The [English](model-matrix.md) and [Turkish](model-matrix.md) tables show both methods side by side. A desktop exclusion does not exclude the Android route, and a shared Android route does not establish successful hardware support.

`required_mode` is `unknown`, `normal`, `factory`, `bootloader` or `any`. Unknown does not authorize a default. `transport_hints` preserves explicit reference preferences; it is not proof that a driver or firmware combination works.

Use `python -m drone_service matrix device_modes`, `python -m drone_service matrix advanced_gimbal_calibration` and `python -m drone_service references` to inspect both axes. Profiles contain no command packets or executable imports.
