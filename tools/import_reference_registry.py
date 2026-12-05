"""Extract catalog metadata from a local reference without importing its code.

Usage: python tools/import_reference_registry.py path/to/cihaz_profilleri.py
The output contains names and reference declarations, never device commands.
"""

import argparse
import ast
import hashlib
import json
from pathlib import Path


def extract_registry(source: str) -> dict:
    tree = ast.parse(source)
    assignments = {
        target.id: node.value
        for node in tree.body if isinstance(node, ast.Assign)
        for target in node.targets if isinstance(target, ast.Name)
    }
    names = ast.literal_eval(assignments["_MODEL_NAMES"])
    if not isinstance(names, dict) or not all(
        isinstance(code, str) and isinstance(name, str) for code, name in names.items()
    ):
        raise ValueError("Expected a literal model-name registry")
    names = {code: name for code, name in names.items() if code != "RC2"}

    def literal_set(name):
        node = assignments[name]
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id != "frozenset" or len(node.args) != 1 or node.keywords:
                raise ValueError(f"Unsupported declaration: {name}")
            node = node.args[0]
        value = ast.literal_eval(node)
        if not isinstance(value, (set, tuple, list)) or not all(isinstance(x, str) for x in value):
            raise ValueError(f"Expected literal model codes: {name}")
        return sorted(code for code in value if code != "RC2")

    firmware = assignments["FIRMWARE_PROFILE_SPECS"]
    if not isinstance(firmware, ast.Dict):
        raise ValueError("Expected firmware profile declarations")
    routes = []
    for key, call in zip(firmware.keys, firmware.values):
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name) or call.func.id != "_firmware_profile":
            raise ValueError("Unexpected firmware profile declaration")
        # Deliberately ignore addresses, command parameters, packages and endpoints.
        routes.append({"key": ast.literal_eval(key), "name": ast.literal_eval(call.args[0]),
                       "codes": list(ast.literal_eval(call.args[1])), "line": call.lineno})
    updates = []
    for node in tree.body:
        if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)):
            continue
        call = node.value
        if not isinstance(call.func, ast.Name) or call.func.id != "_update":
            continue
        entry = {"code": ast.literal_eval(call.args[0]), "line": call.lineno}
        if entry["code"] == "RC2":
            continue
        for kw in call.keywords:
            if kw.arg == "features":
                entry["features"] = {
                    key: value for key, value in ast.literal_eval(kw.value).items()
                    if key in {"factory_mode", "factory_state_telemetry", "gimbal_40021", "vision_serials", "vision_live"}
                    and type(value) is bool
                }
            elif kw.arg == "connection":
                entry["preferred_transport"] = ast.literal_eval(kw.value).get("preferred")
        if len(entry) > 2:
            updates.append(entry)
    return {
        "models": names,
        "factory_mode_excluded": literal_set("_FACTORY_MODE_UNSUPPORTED"),
        "advanced_gimbal_excluded": literal_set("_ADVANCED_DEVTOOL_UNSUPPORTED"),
        "joint_coarse_models": literal_set("MAVIC3_JOINT_COARSE_CODES"),
        "phantom_usb_firmware_excluded": literal_set("PHANTOM_FIRMWARE_CODES"),
        "firmware_routes": routes,
        "explicit_updates": updates,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    raw = args.source.read_bytes()
    result = extract_registry(raw.decode("utf-8-sig"))
    result["source_sha256"] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(result, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
