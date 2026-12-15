"""Raw PX4 topic, field and definition contracts; no ROS node or estimator."""
from __future__ import annotations

import hashlib
import inspect
import json
import math
from collections.abc import Mapping
from numbers import Integral, Real
from pathlib import Path

PX4_NAMESPACES = {"target": "", "camera_left": "/camera_left", "camera_right": "/camera_right"}
PX4_MESSAGES = {
    "vehicle_local_position": ("vehicle_local_position_v1", "VehicleLocalPosition"),
    "vehicle_attitude": ("vehicle_attitude", "VehicleAttitude"),
    "timesync_status": ("timesync_status", "TimesyncStatus"),
}
PX4_TIMESTAMP_DOMAIN = "px4_published_message_microseconds; simulation mapping not assumed"


def topic_specs():
    return [
        {"device_id": device, "message_name": name, "message_class": cls,
         "ros_message_type": "px4_msgs/msg/" + cls,
         "topic": prefix + "/fmu/out/" + suffix,
         "stream": "px4_" + device,
         "jsonl_filename": f"px4_{device}_{name}.jsonl"}
        for device, prefix in PX4_NAMESPACES.items()
        for name, (suffix, cls) in PX4_MESSAGES.items()
    ]


def px4_message_types():
    from px4_msgs.msg import TimesyncStatus, VehicleAttitude, VehicleLocalPosition
    return {"VehicleLocalPosition": VehicleLocalPosition, "VehicleAttitude": VehicleAttitude,
            "TimesyncStatus": TimesyncStatus}


def field_types(message_or_type):
    fields = message_or_type.get_fields_and_field_types()
    if not isinstance(fields, dict) or not fields:
        raise ValueError("raw PX4 message must expose its complete ROS field schema")
    return dict(fields)


def message_fields(message):
    """Preserve every ROS field; JSON null plus a tag preserves nonfinite meaning."""
    nonfinite = {}

    def convert(value, path):
        if value is None or isinstance(value, (str, bool)):
            return value
        if isinstance(value, Integral):
            return int(value)
        if isinstance(value, Real):
            number = float(value)
            if math.isfinite(number):
                return number
            nonfinite[path] = "nan" if math.isnan(number) else ("+inf" if number > 0 else "-inf")
            return None
        if hasattr(value, "get_fields_and_field_types"):
            return {name: convert(getattr(value, name), f"{path}.{name}" if path else name)
                    for name in field_types(value)}
        if isinstance(value, Mapping):
            return {str(k): convert(v, f"{path}.{k}") for k, v in value.items()}
        if hasattr(value, "tolist"):
            value = value.tolist()
        if isinstance(value, (bytes, bytearray, list, tuple)) or hasattr(value, "__iter__"):
            return [convert(v, f"{path}[{i}]") for i, v in enumerate(value)]
        raise TypeError(f"unsupported raw ROS field {path}: {type(value).__name__}")

    return convert(message, ""), nonfinite


def raw_message_row(message, spec, *, receive_monotonic_ns=None,
                    receive_timestamp_ns=None, receive_time_domain=None,
                    latest_clock_timestamp_ns=None, latest_clock_receive_monotonic_ns=None,
                    clock_context_receive_timestamp_ns=None, simulation_epoch=None,
                    definition_sha256=None, original_reference=None):
    fields, nonfinite = message_fields(message)
    return {
        "schema_version": "raw_px4_message_v1", "stream": "px4",
        "device_id": spec["device_id"], "message_name": spec["message_name"],
        "topic": spec["topic"], "ros_message_type": spec["ros_message_type"],
        "message_fields": fields, "nonfinite_fields": nonfinite,
        "message_definition_sha256": definition_sha256,
        "source_timestamp_us": fields.get("timestamp"),
        "source_timestamp_sample_us": fields.get("timestamp_sample"),
        "timestamp_sample_in_schema": "timestamp_sample" in fields,
        "source_timestamp_domain": PX4_TIMESTAMP_DOMAIN,
        "simulation_timestamp_ns": None,
        "simulation_epoch": simulation_epoch,
        "simulation_epoch_role": "clock_reception_context_only",
        "latest_clock_timestamp_ns": latest_clock_timestamp_ns,
        "latest_clock_receive_monotonic_ns": latest_clock_receive_monotonic_ns,
        "clock_context_receive_timestamp_ns": clock_context_receive_timestamp_ns,
        "clock_mapping_status": "NOT_ASSUMED; raw TimesyncStatus is preserved separately",
        "receive_monotonic_ns": receive_monotonic_ns,
        "receive_timestamp_ns": receive_timestamp_ns,
        "receive_time_domain": receive_time_domain,
        "original_reference": original_reference,
        "axis_contract": ("position/velocity: device-local NED north,east,down; attitude: "
                          "device-local NED from device body FRD, q WXYZ; native fields retained"),
    }


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot_message_definitions(attempt_dir, message_types, package_share=None):
    """State recorder exclusively owns this snapshot, created before subscriptions."""
    if set(message_types) != {x[1] for x in PX4_MESSAGES.values()}:
        raise ValueError("all three PX4 message definitions are required")
    if package_share is None:
        from ament_index_python.packages import get_package_share_directory
        package_share = get_package_share_directory("px4_msgs")
    package_share = Path(package_share)
    prepared = {}
    for name, cls in message_types.items():
        definitions = {name + suffix: (package_share / "msg" / (name + suffix)).read_bytes()
                       for suffix in (".msg", ".idl")
                       if (package_share / "msg" / (name + suffix)).is_file()}
        if not definitions:
            raise ValueError(f"missing installed PX4 .msg/.idl definition: {name}")
        schema = {"ros_message_type": "px4_msgs/msg/" + name, "fields": field_types(cls),
                  "field_order": list(field_types(cls)),
                  "definition_files_sha256": {n: _sha(data) for n, data in definitions.items()}}
        generated = Path(inspect.getfile(cls))
        if generated.is_file():
            generated_name = name + ".generated.py"
            definitions[generated_name] = generated.read_bytes()
            schema["generated_python_file"] = generated_name
            schema["generated_python_sha256"] = _sha(definitions[generated_name])
        schema_bytes = (json.dumps(schema, sort_keys=True, indent=2) + "\n").encode()
        prepared[name] = (definitions, schema, schema_bytes)
    destination = Path(attempt_dir) / "px4_message_definitions"
    destination.mkdir(exist_ok=False)
    manifest = {"schema_version": "raw_px4_definition_snapshot_v1",
                "source_package_share_historical": str(package_share), "messages": {}}
    for name, (definitions, schema, schema_bytes) in prepared.items():
        for filename, data in definitions.items():
            with (destination / filename).open("xb") as handle:
                handle.write(data)
        with (destination / (name + ".schema.json")).open("xb") as handle:
            handle.write(schema_bytes)
        manifest["messages"][name] = {"schema_file": name + ".schema.json",
                                       "schema_sha256": _sha(schema_bytes), **schema}
    with (destination / "manifest.json").open("x", encoding="utf-8") as handle:
        json.dump(manifest, handle, sort_keys=True, indent=2)
        handle.write("\n")
    return manifest


def verify_message_definitions(attempt_dir, message_types):
    directory = Path(attempt_dir) / "px4_message_definitions"
    manifest_bytes = (directory / "manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    capture_summary = Path(attempt_dir) / "state_capture_summary.json"
    if capture_summary.is_file():
        recorded = json.loads(capture_summary.read_text()).get("message_definitions")
        if recorded is None or recorded.get("sha256") != _sha(manifest_bytes):
            raise ValueError("PX4 definition manifest differs from the state-capture receipt")
    if set(manifest.get("messages", {})) != set(message_types):
        raise ValueError("PX4 definition snapshot does not contain the required three types")
    for name, cls in message_types.items():
        entry = manifest["messages"][name]
        if entry["ros_message_type"] != "px4_msgs/msg/" + name:
            raise ValueError(f"PX4 definition message type mismatch: {name}")
        if entry["fields"] != field_types(cls) or entry["field_order"] != list(field_types(cls)):
            raise ValueError(f"PX4 decoder field schema differs from recorded definition: {name}")
        files = {entry["schema_file"]: entry["schema_sha256"], **entry["definition_files_sha256"]}
        if "generated_python_file" in entry:
            files[entry["generated_python_file"]] = entry["generated_python_sha256"]
        for filename, expected in files.items():
            if Path(filename).name != filename or _sha((directory / filename).read_bytes()) != expected:
                raise ValueError(f"PX4 message definition snapshot checksum mismatch: {name}/{filename}")
    return manifest
