# Advanced gimbal calibration

<div dir="ltr">

**English** · [Türkçe](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.tr.md) · [简体中文](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.zh.md) · [हिन्दी](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.hi.md) · [العربية](https://github.com/aytacengin/OSDSS/blob/main/docs/advanced-gimbal.ar.md)

</div>

The 23 aircraft profiles recognized by the Android reference share its orientation guide. A vertical-position request from the aircraft starts the nose-up animation. The picture on the right shows the position to hold. The progress estimate uses the stages reported by the aircraft. This preview replays a device event.

![Advanced calibration orientation guide](images/calibration/advanced-gimbal-en.png)

`advanced_gimbal_service` ports the Android reference's shared calibration workflow into a callable Python engine. It is separate from `gimbal_service.center_gimbal` and is **experimental, with no OSDSS hardware or firmware verification**. It does not implement 10016 repair. [Model records](model-matrix.md) distinguish reference recognition from implementation and test evidence.

## The connection environment matters

The Android reference talks to an existing controller relay at **`127.0.0.1:40007`**. That address means the machine running the client: it is not a drone connected to a PC COM port or direct USB. Running the command on an ordinary PC does not make the controller relay appear there. The appropriate local relay environment must already exist; OSDSS does not install the relay or create remote forwarding.

The controller is a transport intermediary for servicing the aircraft. No controller service profile is added. The engine accepts raw DUML frames through an already-open adapter; the relay transport handles its TCP envelope. This workflow does not automatically enter factory mode, reconnect through a mode change or inherit the separate 40021 repair's mode requirements.

## Command-line entry point

Run only in the existing controller-relay environment described above. This separate command does not take `--kind` or `--locator`:

```bash
python -m drone_service service advanced-gimbal --profile mini-3-pro --confirm-motion --confirm-controller-relay --timeout 180
```

The Android-derived advanced calibration workflow is available for the 23 aircraft codes recognized by the Android app. Open Advanced gimbal calibration with the authorized local controller relay running at `127.0.0.1:40007`. Follow the position prompts. Spark is absent from that Android table. Physical model and firmware validation is still pending.

`--confirm-motion` acknowledges physical movement; `--confirm-controller-relay` acknowledges the required local relay environment. `--timeout` is a positive finite total time in seconds (default 180). Events are emitted immediately as JSON lines on stderr; the final result is one JSON object on stdout. Exit status is 0 for success, 3 for an unsuccessful operation and 130 for cancellation. Ctrl+C cancels monitoring only.

The relay uses Python's standard-library socket support; no additional pip dependency is needed. Android USB-host drivers and permission handling for RC-N1 are not ported. Before starting, close DJI Fly, keep the linked aircraft flat, level and still, stop its motors and keep the gimbal clear, as required by the source workflow.

## Python API and physical prompts

Use the selected aircraft's exact model code. `confirm_motion=False` or an unrecognized expected code raises `ValueError` before any I/O. Before triggering calibration, the engine reads the aircraft identity and requires an exact `expected_model` match; this is not authentication or firmware compatibility validation. The transport must have bounded `read(size)` / `write(frame)` and a working `drain_input()` or `reset_input_buffer()` method, and must not be shared with concurrent readers.

The example opens the existing local relay through a context manager. Calling it requests physical movement; the host must present the prompts to the person handling the aircraft.

```python
from drone_service.advanced_gimbal_service import calibrate_advanced_gimbal
from drone_service.controller_relay import open_controller_relay

def report(event):
    print(event.kind, event.message, event.progress_percent)

with open_controller_relay() as transport:
    result = calibrate_advanced_gimbal(
        transport,
        expected_model="WM162",
        confirm_motion=True,
        on_event=report,
        cancelled=lambda: False,
        timeout=180.0,
    )
print(result.to_dict())
```

`on_event` receives `AdvancedGimbalEvent` with `kind`, `message`, `stage`, `state` and `progress_percent`; the last three may be `None`. Events include `detecting`, `starting`, `running`, `vertical_required`, `keep_still` and `completed`. At `vertical_required`, show the source's instruction to position the aircraft vertically/up; at `keep_still`, show the instruction to keep it still. These callbacks replace the Android screen prompts. A printed event alone does not move or verify the aircraft's orientation.

`cancelled()` and Ctrl+C stop monitoring. **No device Stop command is sent, and cancellation is not confirmation that the gimbal has stopped.** The result keeps `device_stop_confirmed=False`; if the trigger may have been sent, `calibration_may_continue` reports the remaining uncertainty. A callback failure can also end monitoring while calibration may continue.

## Results and tests

`AdvancedGimbalResult.to_dict()` includes `ok`, `status`, `expected_model`, `model_code`, `trigger_sent`, `ack_received`, `ack_code`, `calibration_completed`, `device_stop_confirmed`, `calibration_may_continue`, `progress_percent`, `stage`, `state`, `message` and `elapsed_seconds`, plus raw identity/state evidence fields. Review and redact identifying data before sharing these results publicly.

Success requires a fresh running state followed by completion. An idle/completed packet, movement or vertical-position prompt alone is insufficient. The default total timeout is 180 seconds; waiting states do not extend it indefinitely. Other outcomes include `cancelled`, `model_mismatch`, `identity_timeout`, `start_timeout`, `link_lost`, `movement_timeout`, `timeout`, `device_failed`, `transport_error` and `callback_error`.

Offline tests exercise simulated frames, prompts, completion, cancellation and failures. They do not establish successful calibration on an aircraft. CLI messages and callback messages currently use English; this guide is maintained in five languages.

## Source identity and model boundaries

The supplied APK matches `android/digitech-gimbal/inceleme/original.apk`: package `com.openfcc.advcali121v3`, version `1.21.4`, 25,060 bytes, SHA-256 `620c88c1d2c011198406a30ad9bfeb9a4b171efdd019663b631379904243d942`. The current source manifest is `com.digitech.gimbal`, version `1.25.3`; it is a different version, not proof of a reproducible build of that APK. The Python engine ports the reviewed workflow; it does not bundle the Android UI or APK.

The APK DEX, saved Java and current smali contain 23 named recognition entries and a shared workflow. Model branches primarily change the displayed name; the original source can continue for an unknown responding device. OSDSS requires an explicitly recognized expected code. These 23 records are not a hardware compatibility allowlist, and an absent source record does not prove incompatibility.

The separate desktop implementation excludes ten aircraft codes, including Air 2, Air 2S and Mini 3 Pro, and selects JointCoarse for six registered Mavic 3 codes; other enabled primary codes use DevMode. Those desktop decisions do not define the Android relay workflow's support. Source reports of WM265E success on 2026-09-03 and WA151 failure on 2026-09-04 are historical observations without exact firmware and reviewed raw logs; they are not OSDSS verification.

Keep the Mini 4K `WA1617` / Android `WM1617` difference unresolved; there is no automatic alias. Mini 3 Pro `WM162` is recognized by Android despite the desktop exclusion. Lito 1 `WA152` is an Android-only source record. Detailed source locations, hashes and method findings remain in `advanced_calibration_review` in the [reference catalog](../src/drone_service/reference_catalog.json).
