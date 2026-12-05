# Device profiles

Profiles are stored under `src/drone_service/profiles/`, one JSON file per model. Use an exact profile id, such as `mini-3-pro`; the library does not guess from a similar name.

Each profile has `schema_version`, `id`, `name`, `model_code` and `modules`. Every catalog module and operation must be declared. A typical operation entry is:

```json
{
  "status": "planned",
  "firmware_versions": [],
  "evidence": [],
  "notes": "Hardware implementation and validation are pending."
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

Copy the structure of an existing JSON profile, choose a unique id and replace all model-specific data. Start with `planned` or a justified `unsupported` status. Document the origin of the model metadata. Do not copy another model's verified status.

Run `python -m drone_service check-profiles` and the unit suite. Include the changed profile and its tests in a pull request.

## Hardware and board information

The current schema deliberately does not contain guessed USB endpoints or hardware commands. Future transport mappings must include mode, firmware, identity evidence and reconnect behavior.

Board files are cataloged separately. A folder label such as Mini 3 does not establish a correct PCB revision. Battery support also requires a separate battery/controller profile before implementation.
