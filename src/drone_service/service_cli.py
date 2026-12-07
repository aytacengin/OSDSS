"""Explicit-device entry points for the normal service implementations."""

from dataclasses import asdict, is_dataclass
import json
import math
from pathlib import Path
import sys

from .profiles import load_profile


def json_value(value):
    if callable(getattr(value, "to_dict", None)):
        return value.to_dict()
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f"Cannot serialize {type(value).__name__}")


def _number(text):
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("Expected a JSON number") from exc
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Expected a numeric parameter value")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Parameter value must be finite")
    return value


def add_parser(commands):
    service = commands.add_parser("service", help="Normal device services; explicit endpoint and model required")
    actions = service.add_subparsers(dest="service_action", required=True)
    devices = actions.add_parser("devices", help="List endpoints without opening a service session")
    devices.add_argument("--kind", choices=("serial", "libusb"), required=True)
    devices.add_argument("--baudrate", type=int, default=115200)

    def operation(name, help_text):
        command = actions.add_parser(name, help=help_text)
        command.add_argument("--kind", choices=("serial", "libusb"), required=True)
        command.add_argument("--locator", required=True, help="Exact locator returned by service devices")
        command.add_argument("--profile", required=True, help="Exact OSDSS aircraft profile ID")
        command.add_argument("--baudrate", type=int, default=115200)
        command.add_argument("--timeout", type=float, default=2.0)
        return command

    operation("info", "Read and check the aircraft model")
    operation("camera-serial", "Read camera identity on Air 2 or Air 2S")
    operation("parameters-count", "Read the device parameter count")
    reading = operation("parameters-read", "Read one indexed parameter and its definition")
    reading.add_argument("index", type=int)
    listing = operation("parameters-list", "Read a bounded list of indexed parameters")
    listing.add_argument("--limit", type=int, default=100)
    backup = operation("parameters-backup", "Save a bounded JSON parameter backup")
    backup.add_argument("output", type=Path)
    backup.add_argument("--limit", type=int, default=100)
    writing = operation("parameters-write", "Write one supported numeric parameter and verify readback")
    writing.add_argument("index", type=int)
    writing.add_argument("value", help="JSON number within the device-reported bounds")
    writing.add_argument("--expected", required=True, help="Expected current value as a JSON number")
    writing.add_argument("--confirm-write", action="store_true", required=True)
    center = operation("gimbal-center", "Request zero-point centering after the gimbal accepts entry")
    center.add_argument("--confirm-motion", action="store_true", required=True)
    classic = operation("gimbal-classic", "Experimental reference Joint/Linear steps; completion remains unverified")
    classic.add_argument("--selection", choices=("joint", "linear", "both"), default="both")
    classic.add_argument("--calibration-timeout", type=float, default=80.0,
                         help="Total calibration observation deadline in seconds")
    classic.add_argument("--confirm-motion", action="store_true", required=True)
    advanced = actions.add_parser("advanced-gimbal", help="Experimental Android-reference workflow over an existing local controller relay")
    advanced.add_argument("--profile", required=True, help="Exact experimental aircraft profile ID")
    advanced.add_argument("--timeout", type=float, default=180.0, help="Total workflow deadline in seconds")
    advanced.add_argument("--confirm-motion", action="store_true", required=True)
    advanced.add_argument("--confirm-controller-relay", action="store_true", required=True,
                          help="Confirm this environment already provides the reference localhost relay")


def _backend(args):
    from .live_transport import LibUSBBackend, SerialBackend
    if args.kind == "serial":
        return SerialBackend(baudrate=args.baudrate)
    return LibUSBBackend()


def dispatch(args, *, context_callback=None):
    """Run a service and expose freshly read identity before its operation.

    context_callback(context) runs in the caller's worker thread. A callback
    error aborts before the service action. Subsequent exceptions preserve their
    type and carry device_context; callers can record it even on a failed action.
    """
    context = {}

    def capture(value):
        context.update(value)
        if context_callback is not None:
            context_callback(dict(context))

    try:
        return _dispatch(args, context_callback=capture)
    except Exception as error:
        if context:
            error.device_context = dict(context)
        raise


def _dispatch(args, *, context_callback):
    if args.service_action == "devices":
        return {"endpoints": _backend(args).discover(), "device_opened": False}, 0

    if not math.isfinite(args.timeout) or args.timeout <= 0:
        raise ValueError("Timeout must be positive and finite")
    if hasattr(args, "index") and not 0 <= args.index <= 65535:
        raise ValueError("Parameter index must be in the range 0..65535")
    if hasattr(args, "limit") and args.limit <= 0:
        raise ValueError("List limit must be positive")
    profile = load_profile(args.profile)
    if profile.device_kind != "aircraft":
        raise ValueError("Only aircraft profiles are in scope")
    if args.service_action == "advanced-gimbal":
        return _advanced_dispatch(args, profile)
    if args.service_action == "camera-serial" and profile.model_code not in {"WM231", "WM232"}:
        raise ValueError("Camera identity helpers currently cover WM231 and WM232")
    if args.service_action.startswith("parameters-"):
        operation = "write" if args.service_action == "parameters-write" else "read"
        if profile.capability("parameters", operation).status not in {"experimental", "verified"}:
            raise ValueError("Parameter operation is not enabled for this aircraft profile")
    if args.service_action == "gimbal-center":
        if profile.capability("gimbal_calibration", "center").status not in {"experimental", "verified"}:
            raise ValueError("Centering is not enabled for this aircraft profile")
    if args.service_action == "gimbal-classic":
        if profile.capability("gimbal_calibration", "calibrate").status not in {"experimental", "verified"}:
            raise ValueError("Classic calibration is not enabled for this aircraft profile")
        if not args.confirm_motion:
            raise ValueError("Explicit gimbal-motion confirmation is required")
        if args.selection not in {"joint", "linear", "both"}:
            raise ValueError("Select joint, linear or both")
        if not math.isfinite(args.calibration_timeout) or args.calibration_timeout <= 0:
            raise ValueError("Calibration timeout must be positive and finite")
    if args.service_action == "parameters-write":
        value, expected = _number(args.value), _number(args.expected)
    if args.service_action == "parameters-backup" and args.output.exists():
        raise FileExistsError("Backup output already exists; choose another path")

    from .live_transport import LegacyTransportAdapter, select_endpoint
    from .identity import read_aircraft_identity
    from .firmware_identity import read_firmware_identity, unavailable_firmware, endpoint_usb_pid

    backend = _backend(args)
    endpoint = select_endpoint(backend.discover(), args.locator)
    connection = backend.open(endpoint, timeout=args.timeout)
    with connection:
        legacy = LegacyTransportAdapter(connection, timeout=min(args.timeout, 0.5))
        if profile.reported_codes:
            from .identity import detect_aircraft_identity, IdentityError
            identity = detect_aircraft_identity(legacy, timeout=args.timeout)
            if not profile.matches_model(identity.model_code):
                raise IdentityError("Aircraft model differs from the selected profile")
        else:
            identity = read_aircraft_identity(legacy, expected_model=profile.model_code, timeout=args.timeout)
        try:
            firmware = read_firmware_identity(
                LegacyTransportAdapter(connection, timeout=min(args.timeout, .1)),
                expected_model=identity.model_code, usb_pid=endpoint_usb_pid(endpoint),
                timeout=min(5.0, args.timeout * 4))
        except Exception as error:
            firmware = unavailable_firmware(error=error)
        device_context = {"profile_id": profile.id, "model_code": identity.model_code,
                          "endpoint_kind": endpoint.kind, "endpoint_locator": endpoint.locator,
                          **firmware}
        context_callback(device_context)
        status = 0
        if args.service_action == "info":
            result = identity
        elif args.service_action == "camera-serial":
            from .camera_service import air2, air2s
            camera = air2 if profile.model_code == "WM231" else air2s
            result = {"camera_serial": camera.read_camera_serial(legacy, timeout=args.timeout)}
        elif args.service_action == "gimbal-center":
            from .classic_gimbal_service import check_gimbal_presence
            from .gimbal_service import center_gimbal
            check_gimbal_presence(legacy, expected_model=profile.model_code)
            result = center_gimbal(legacy)
            status = 0 if result.get("ok") else 3
        elif args.service_action == "gimbal-classic":
            from .classic_gimbal_service import calibrate_classic_gimbal
            from .classic_gimbal_service import check_gimbal_presence
            check_gimbal_presence(legacy, expected_model=profile.model_code)
            result = calibrate_classic_gimbal(
                legacy, expected_model=profile.model_code, selection=args.selection,
                usb_pid=endpoint_usb_pid(endpoint), timeout=args.calibration_timeout,
                on_observation=getattr(args, "progress_listener", None))
            result["hardware_verified_in_osdss"] = profile.capability("gimbal_calibration", "calibrate").verified_for(firmware.get("firmware_version"))
            status = 0 if result.get("ok") else 3
        else:
            from .parameter_service import ParameterClient
            client = ParameterClient(legacy, timeout=args.timeout)
            if args.service_action == "parameters-count":
                result = {"parameter_count": client.count()}
            elif args.service_action == "parameters-read":
                result = client.read(args.index)
            elif args.service_action == "parameters-list":
                result = list(client.read_all(limit=args.limit))
            elif args.service_action == "parameters-backup":
                result = client.backup_json(args.output, limit=args.limit)
                if result is None:
                    result = {"output": str(args.output)}
            elif args.service_action == "parameters-write":
                current = client.read(args.index)
                if current.value != expected:
                    raise ValueError("Current parameter value differs from --expected; nothing was written")
                result = client.write(args.index, value, expected=current)
            else:
                raise ValueError("Unknown service action")
        return {"profile": profile.id, "model_code": profile.model_code,
                "hardware_verified_in_osdss": bool(isinstance(result, dict) and result.get("hardware_verified_in_osdss")), "device_context": device_context,
                "result": result}, status


def _advanced_dispatch(args, profile):
    if not args.confirm_motion or not args.confirm_controller_relay:
        raise ValueError("Explicit motion and existing-controller-relay confirmation are required")
    from .advanced_gimbal_service import RECOGNIZED_MODEL_CODES
    if (profile.model_code not in RECOGNIZED_MODEL_CODES or
            profile.capability("advanced_gimbal_calibration", "calibrate").status not in {"experimental", "verified"}):
        raise ValueError("The Android-reference workflow is not enabled for this aircraft profile")
    from .controller_relay import open_controller_relay
    from .advanced_gimbal_service import calibrate_advanced_gimbal

    def event_callback(event):
        listener = getattr(args, "progress_listener", None)
        if listener is not None:
            listener(event)
            return
        print(json.dumps({"event": event}, ensure_ascii=False, default=json_value),
              file=sys.stderr, flush=True)

    with open_controller_relay() as connection:
        result = calibrate_advanced_gimbal(
            connection, expected_model=profile.model_code, confirm_motion=True,
            on_event=event_callback, timeout=args.timeout)
    exit_code = 0 if result.ok else (130 if result.status == "cancelled" else 3)
    return {"profile": profile.id, "model_code": profile.model_code,
            "transport": "existing local controller relay 127.0.0.1:40007",
            "hardware_verified_in_osdss": False, "result": result}, exit_code
