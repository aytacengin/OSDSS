"""Standard SBS diagnostics and a separate restricted normal TI Device Reset.

The default profile reads Smart Battery Data Specification 1.1 values. The
explicit ``bq40z50`` gauge profile adds the four cell-voltage read registers
documented by TI (SLUUA43A). The explicit ``battery-killer-reference`` profile
uses the same four register mappings observed in the supplied ReadInfo flow.
No profile identifies a DJI aircraft/battery
model, physical wiring or firmware compatibility. The firmware version is
unknown because SBS 1.1 does not define a standard firmware-version field.
The explicit reset service reads fresh TI bq40z50-R2 identity/access metadata;
it neither opens service access nor modifies protections.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
import csv
import json
from pathlib import Path

from .battery_transport import (
    BatteryCancelled, BatteryTransportError, GAUGE_PROFILES, SBSReadError,
    open_adapter,
)

# Read BatteryMode first: capacity and AtRate units depend on CAPACITY_MODE.
_WORDS = (
    ("battery_mode", 0x03, "bitfield"),
    ("specification_info", 0x1A, "bitfield"),
    ("remaining_capacity_alarm", 0x01, "capacity"),
    ("remaining_time_alarm", 0x02, "min"),
    ("at_rate", 0x04, "rate"),
    ("at_rate_time_to_full", 0x05, "time"),
    ("at_rate_time_to_empty", 0x06, "time"),
    ("at_rate_ok", 0x07, "bool"),
    ("temperature", 0x08, "degC"),
    ("voltage", 0x09, "mV"),
    ("current", 0x0A, "mA"),
    ("average_current", 0x0B, "mA"),
    ("max_error", 0x0C, "%"),
    ("relative_state_of_charge", 0x0D, "%"),
    ("absolute_state_of_charge", 0x0E, "%"),
    ("remaining_capacity", 0x0F, "capacity"),
    ("full_charge_capacity", 0x10, "capacity"),
    ("run_time_to_empty", 0x11, "time"),
    ("average_time_to_empty", 0x12, "time"),
    ("average_time_to_full", 0x13, "time"),
    ("charging_current", 0x14, "mA_unsigned"),
    ("charging_voltage", 0x15, "mV"),
    ("battery_status", 0x16, "bitfield"),
    ("cycle_count", 0x17, "cycles"),
    ("design_capacity", 0x18, "capacity"),
    ("design_voltage", 0x19, "mV"),
    ("manufacture_date", 0x1B, "date"),
    ("serial_number", 0x1C, None),
)
_BLOCKS = (("manufacturer_name", 0x20), ("device_name", 0x21), ("device_chemistry", 0x22), ("manufacturer_data", 0x23))
_STATUS_BITS = {
    15: "over_charged_alarm", 14: "terminate_charge_alarm",
    12: "over_temperature_alarm", 11: "terminate_discharge_alarm",
    9: "remaining_capacity_alarm", 8: "remaining_time_alarm",
    7: "initialized", 6: "discharging", 5: "fully_charged", 4: "fully_discharged",
}


def _signed(raw):
    return raw - 65536 if raw & 0x8000 else raw


def _analysis(measurements, cells):
    """Ratios of reported values, without health/threshold interpretations."""
    result = {
        "capacity_ratio_percent": None, "reported_power_w": None,
        "reported_cell_spread_mv": None,
        "valid_cell_count": sum(value is not None and value > 0 for value in cells),
        "missing_cell_count": sum(value is None for value in cells),
        "inactive_cell_count": sum(value == 0 for value in cells),
        "cell_register_count": len(cells),
    }
    full = measurements.get("full_charge_capacity", {})
    design = measurements.get("design_capacity", {})
    if (full.get("unit") in ("mAh", "10mWh") and full.get("unit") == design.get("unit")
            and full.get("value") is not None and design.get("value") is not None
            and full["value"] > 0 and design["value"] > 0):
        result["capacity_ratio_percent"] = round(full["value"] / design["value"] * 100, 2)
    voltage = measurements.get("voltage", {})
    current = measurements.get("current", {})
    if (voltage.get("unit") == "mV" and current.get("unit") == "mA"
            and voltage.get("value") is not None and current.get("value") is not None):
        result["reported_power_w"] = round(voltage["value"] * current["value"] / 1_000_000, 6)
    positive = [value for value in cells if value is not None and value > 0]
    if len(positive) >= 2:
        result["reported_cell_spread_mv"] = max(positive) - min(positive)
    return result


def _measurement(raw, kind, command, battery_mode, specification_info):
    value, unit = raw, kind
    note = None
    if kind == "capacity":
        if battery_mode is None:
            unit = None
            note = "BatteryMode unavailable; capacity unit is unknown"
        else:
            unit = "10mWh" if battery_mode & 0x8000 else "mAh"
    elif kind == "rate":
        value = _signed(raw)
        if battery_mode is None:
            unit = None
            note = "BatteryMode unavailable; AtRate unit is unknown"
        else:
            unit = "10mW" if battery_mode & 0x8000 else "mA"
    elif kind == "mA":
        value = _signed(raw)
    elif kind == "mA_unsigned":
        unit = "mA"
    elif kind == "degC":
        value = round(raw / 10 - 273.15, 2)
    elif kind == "time":
        unit = "min"
        if raw == 65535:
            value, note = None, "SBS time estimate unavailable (0xffff)"
    elif kind == "bool":
        value, unit = bool(raw), None
    elif kind == "date":
        try:
            value = date(1980 + (raw >> 9), (raw >> 5) & 15, raw & 31).isoformat()
        except ValueError:
            value, note = None, "Invalid or unavailable packed SBS manufacture date"
        unit = None
    # SBS 1.1 SpecificationInfo voltage/current scaling excludes the requested
    # ChargingVoltage/ChargingCurrent values. Gauge-specific cells are mV.
    scales = []
    if command in (0x09, 0x19):
        scales = [8]
    elif kind in ("mA", "capacity", "rate"):
        scales = [12]
        if kind == "rate" and battery_mode is not None and battery_mode & 0x8000:
            scales.append(8)
    multiplier = 1
    if scales:
        exponents = [] if specification_info is None else [(specification_info >> shift) & 15 for shift in scales]
        if not exponents or any(exponent > 3 for exponent in exponents):
            value, unit = None, None
            note = "SpecificationInfo scaling unavailable or invalid; raw register retained"
        else:
            multiplier = 10 ** sum(exponents)
            if value is not None:
                value *= multiplier
    result = {"value": value, "unit": unit, "raw": raw, "command": f"0x{command:02x}"}
    if scales and value is not None:
        result["scale"] = multiplier
    if note:
        result["note"] = note
    return result


def read_battery(adapter, *, gauge_profile="sbs", timeout=2.0,
                 cancelled=None, on_progress=None, hid_module=None):
    """Read a fresh snapshot, closing the bridge on every exit path.

    ``timeout`` is per SMBus transaction (a block uses two transactions).
    ``cancelled`` is a zero-argument predicate. ``on_progress`` receives
    (completed, total, field_name); callbacks run on the caller's thread.
    Opening/configuration errors raise; completed bus-read errors are reported
    per field and reading continues. Fatal transport errors stop the snapshot.
    ``ok`` describes reading completeness, never battery health or flight safety.
    Raw values and serials belong in an explicitly saved local report, not logs.
    """
    if gauge_profile not in GAUGE_PROFILES:
        raise ValueError("Unknown gauge profile")
    result = {
        "schema_version": 1, "operation": "battery-read", "status": "failed", "ok": False,
        "observed_at": datetime.now(timezone.utc).isoformat(), "gauge_profile": gauge_profile,
        "adapter": {"label": adapter.label, "vid": adapter.vid, "pid": adapter.pid},
        "firmware_version": None, "firmware_status": "unavailable",
        "firmware_source": "SBS 1.1 has no standard firmware-version field",
        "measurements": {}, "raw_words": {}, "raw_blocks": {}, "errors": [],
        "cell_voltages_mv": [], "hardware_verified": False,
        "capacity_mode": None, "cancelled": False, "cleanup_pending": False,
        "battery_status_flags": [], "battery_status_error_code": None,
    }
    fields = [(name, command, kind, "word") for name, command, kind in _WORDS]
    fields += [(name, command, "text", "block") for name, command in _BLOCKS]
    if gauge_profile != "sbs":
        fields += [(f"cell_{cell}_voltage", 0x40 - cell, "mV", "word") for cell in range(1, 5)]
        result["cell_voltages_mv"] = [None] * 4
    result["analysis"] = _analysis({}, result["cell_voltages_mv"])
    if cancelled and cancelled():
        result.update(status="cancelled", cancelled=True)
        return result
    try:
        transport = open_adapter(adapter, timeout=timeout, hid_module=hid_module, cancelled=cancelled)
    except BatteryCancelled:
        result.update(status="cancelled", cancelled=True)
        return result
    completed = 0
    battery_mode = None
    specification_info = None
    try:
        with transport:
            for name, command, kind, read_kind in fields:
                if cancelled and cancelled():
                    result["cancelled"] = True
                    break
                try:
                    if read_kind == "word":
                        raw = transport.read_word(command, gauge_profile=gauge_profile, cancelled=cancelled)
                        result["raw_words"][name] = raw
                        if name == "battery_mode":
                            battery_mode = raw
                            result["capacity_mode"] = "energy" if raw & 0x8000 else "charge"
                        if name == "specification_info":
                            specification_info = raw
                        result["measurements"][name] = _measurement(raw, kind, command, battery_mode, specification_info)
                        if name == "battery_status":
                            result["battery_status_flags"] = [label for bit, label in _STATUS_BITS.items() if raw & (1 << bit)]
                            result["battery_status_error_code"] = raw & 15
                        if name.startswith("cell_"):
                            result["cell_voltages_mv"][int(name.split("_")[1]) - 1] = raw
                    else:
                        raw = transport.read_block(command, cancelled=cancelled)
                        result["raw_blocks"][name] = raw.hex()
                        result["measurements"][name] = {
                            "value": raw.hex() if name == "manufacturer_data" else raw.decode("ascii", errors="replace"),
                            "unit": "hex" if name == "manufacturer_data" else None,
                            "raw": raw.hex(), "command": f"0x{command:02x}",
                        }
                except BatteryCancelled:
                    result["cancelled"] = True
                    break
                except BatteryTransportError as error:
                    result["errors"].append({"field": name, "command": f"0x{command:02x}",
                                             "error": str(error), "type": type(error).__name__})
                    if not isinstance(error, SBSReadError):
                        break
                completed += 1
                if on_progress:
                    on_progress(completed, len(fields), name)
    except BatteryTransportError as error:
        result["errors"].append({"field": "connection_close", "error": str(error), "type": type(error).__name__})
    result["cleanup_pending"] = transport.cleanup_pending
    result["analysis"] = _analysis(result["measurements"], result["cell_voltages_mv"])
    if result["cancelled"]:
        result["status"] = "cancelled"
    elif result["errors"] or completed < len(fields):
        result["status"] = "partial" if result["measurements"] else "failed"
    else:
        result.update(status="success", ok=True)
    return result


def reset_battery_chip(adapter, *, gauge_profile="bq40z50", confirmed=False,
                       timeout=2.0, cancelled=None, hid_module=None):
    """Request one documented reset of a reported bq40z50-R2, then close.

    Confirmation and profile are checked before enumeration/open or any MAC
    selector. On the same exclusive connection the backend checks DeviceType,
    R2 FirmwareVersion and existing service access before one reset request.
    Firmware minor/build are observations, not certified compatibility lists.
    ``request_sent`` means the HID request was submitted (None is uncertain),
    while ``transport_status`` separately describes the SMBus completion.
    No returned USB/SMBus ACK or later response independently proves a reboot:
    ``ok`` and ``reset_verified`` remain False. Cancellation after submission
    stops observation only and never reports that the device reset was undone.
    """
    result = {
        "schema_version": 1, "operation": "battery-reset", "status": "blocked",
        "ok": False, "reason_code": "confirmation_required", "gauge_profile": gauge_profile,
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "request_sent": False, "transport_status": "not_started", "reset_verified": False,
        "identity": None, "post_reset_observation": {"status": "not_attempted"},
        "cancelled": False, "observation_cancelled": False, "cleanup_pending": False,
        "errors": [], "hardware_verified": False, "device_context": {},
    }
    if gauge_profile != "bq40z50":
        result["reason_code"] = "unsupported_profile"
        return result
    if confirmed is not True:
        return result
    if cancelled and cancelled():
        result.update(status="cancelled", reason_code="cancelled_before_request", cancelled=True)
        return result
    transport = None
    try:
        transport = open_adapter(adapter, timeout=timeout, hid_module=hid_module, cancelled=cancelled)
        with transport:
            result.update(transport.reset_bq40z50_r2(confirmed=True, cancelled=cancelled))
    except BatteryCancelled as error:
        result.update(status="cancelled" if result["request_sent"] is False else "unknown",
                      reason_code="cancelled_before_request" if result["request_sent"] is False
                      else "reset_observation_cancelled",
                      cancelled=result["request_sent"] is False,
                      observation_cancelled=result["request_sent"] is not False)
        result["errors"].append({"type": type(error).__name__, "error": str(error)})
    except BatteryTransportError as error:
        if result["request_sent"] is False:
            result.update(status="failed", reason_code="transport_error")
        result["errors"].append({"type": type(error).__name__, "error": str(error)})
    finally:
        if transport is not None:
            result["cleanup_pending"] = transport.cleanup_pending
    identity = result["identity"]
    if identity is not None and identity.get("identity_status") == "matched_r2":
        result["device_context"] = {
            "model_name": identity["reported_family"],
            "model_code": f"0x{identity['device_type']:04x}", "profile_id": None,
            "firmware_version": identity["firmware_version"], "firmware_status": "read",
            "firmware_source": identity["source"], "firmware_observed_at": identity["observed_at"],
        }
    elif identity is not None:
        # Unsupported raw observations stay in the explicit local result.
        # Do not label an R0/R1/custom response parsed as R2 as a valid version.
        result["device_context"] = {"firmware_status": "unavailable"}
    return result


def export_battery_report(result, destination):
    """Save the actual snapshot locally, preserving raw values; never overwrite."""
    if not isinstance(result, dict) or result.get("schema_version") != 1 or result.get("operation") != "battery-read":
        raise ValueError("A battery-read result is required")
    content = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    path = Path(destination)
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        try:
            handle.write(content)
        except BaseException:
            handle.close()
            path.unlink(missing_ok=True)
            raise
    return path


def _csv_value(value):
    if value is None:
        return ""
    # Untrusted text from the battery may be opened in a spreadsheet. Leave
    # genuine numeric negatives numeric; prefix only potentially active text.
    if isinstance(value, str):
        stripped = value.lstrip()
        if (stripped and stripped[0] in "=+-@") or value.startswith(("\t", "\r", "\n")):
            return "'" + value
    return value


def export_battery_csv(result, destination):
    """Export one snapshot and its derived values; refuse an existing path."""
    if not isinstance(result, dict) or result.get("schema_version") != 1 or result.get("operation") != "battery-read":
        raise ValueError("A battery-read result is required")
    metadata = [result.get("observed_at"), result.get("gauge_profile"), result.get("status")]
    rows = []
    for name, measurement in result.get("measurements", {}).items():
        rows.append([name, measurement.get("value"), measurement.get("unit"),
                     measurement.get("raw"), measurement.get("command"), *metadata])
    units = {"capacity_ratio_percent": "%", "reported_power_w": "W", "reported_cell_spread_mv": "mV"}
    for name, value in result.get("analysis", {}).items():
        rows.append(["analysis." + name, value, units.get(name, "count"), None, None, *metadata])
    rows.append(["firmware_version", result.get("firmware_version"), None, None, None, *metadata])
    for error in result.get("errors", []):
        rows.append(["error." + str(error.get("field", "unknown")), error.get("error"), None,
                     None, error.get("command"), *metadata])
    path = Path(destination)
    with path.open("x", encoding="utf-8-sig", newline="") as handle:
        try:
            writer = csv.writer(handle)
            writer.writerow(["field", "value", "unit", "raw", "command", "observed_at", "gauge_profile", "status"])
            writer.writerows([[_csv_value(value) for value in row] for row in rows])
        except BaseException:
            handle.close()
            path.unlink(missing_ok=True)
            raise
    return path
