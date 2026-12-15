"""Derived Google Earth 3D target export from one frozen Measurement snapshot.

Saved geographic results remain authoritative. KML coordinates are longitude,
latitude, EGM96 geoid-relative metres with absolute altitude. Local camera FRD
and horizontal FRD are descriptive fields only, never geographic coordinates.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from Workstation.workstation_core.geoid import Egm96Geoid, finite_number, geographic_degrees
from Workstation.workstation_core.measurement_methods import MEASUREMENT_METHOD_LABELS
from Workstation.workstation_core.measurement_record import MeasurementSnapshot
from Workstation.workstation_core.strict_jsonl import fsync_directory


KML_NAMESPACE = "http://www.opengis.net/kml/2.2"
KML_SCHEMA = "measurement-kml-v1"
_COLORS = ("ffff9933", "ff3399ff", "ff66cc66", "ffff66cc", "ff33ccff", "ffcc66ff", "ffcccc33", "ff7777ff", "ffffff66", "ffcc9966")
_LOCAL_FIELDS = (
    "forward_m", "right_m", "down_m", "range_m", "target_level_forward_m",
    "target_level_right_m", "target_level_down_m", "target_level_range_m",
)
_IDENTITY_FIELDS = ("solver_id", "solver_config_id", "solver_run_id", "batch_id", "observation_set_id", "pose_solution_id")


def _text(parent, tag, value):
    # ElementTree escapes XML markup; strip characters forbidden by XML 1.0.
    value = "".join(c for c in str(value) if c in "\t\n\r" or 0x20 <= ord(c) <= 0xD7FF or 0xE000 <= ord(c) <= 0xFFFD or 0x10000 <= ord(c) <= 0x10FFFF)
    element = ET.SubElement(parent, tag)
    element.text = value
    return element


def _data(parent, values):
    element = ET.SubElement(parent, "ExtendedData")
    _fill_data(element, values)
    return element


def _fill_data(element, values):
    for name, value in values.items():
        if value is not None:
            item = ET.SubElement(element, "Data", name=str(name))
            _text(item, "value", value)


def _atomic_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temporary = Path(temporary)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        fsync_directory(path.parent)
    finally:
        temporary.unlink(missing_ok=True)


def _variant(row):
    return (row.method_id, row.solver_id, row.solver_config_id, row.solver_run_id)


def _utc_timestamp(unix_ns):
    if not isinstance(unix_ns, int) or isinstance(unix_ns, bool) or unix_ns <= 0:
        return None
    try:
        seconds, fraction = divmod(unix_ns, 1_000_000_000)
        return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + f".{fraction:09d}Z"
    except (OverflowError, OSError, ValueError):
        return None


def _track(folder, coordinates, style_id, index):
    if len(coordinates) < 2:
        return
    placemark = ET.SubElement(folder, "Placemark")
    _text(placemark, "name", f"Trajectory {index} (calculated)")
    _text(placemark, "styleUrl", f"#{style_id}")
    line = ET.SubElement(placemark, "LineString")
    _text(line, "altitudeMode", "absolute")
    _text(line, "coordinates", " ".join(coordinates))


def write_measurement_kml(snapshot: MeasurementSnapshot, path: Path, *, geoid=None) -> dict:
    """Atomically publish saved target points; throw on unavailable height conversion.

    Invalid/missing geographic results are counted and omitted, not moved to
    ground level. Missing rows/statuses split trajectories. Solver runs never
    share a line. The geoid is loaded lazily only if an exportable point exists.
    """
    path = Path(path)
    root = ET.Element("kml", xmlns=KML_NAMESPACE)
    document = ET.SubElement(root, "Document")
    _text(document, "name", f"{snapshot.file_prefix} · calculated targets · EGM96")
    _text(document, "description", "Calculated WGS84 target positions. Absolute altitude is metres above the EGM96 geoid, not height above terrain. Missing coordinates are omitted; original measurement fields are unchanged.")
    groups = defaultdict(list)
    for row in snapshot.method_results:
        groups[_variant(row)].append(row)
    styles = {}
    for index, key in enumerate(sorted(groups)):
        style_id = f"method-{index}"
        styles[key] = style_id
        style = ET.SubElement(document, "Style", id=style_id)
        icon = ET.SubElement(style, "IconStyle")
        _text(icon, "color", _COLORS[index % len(_COLORS)])
        _text(icon, "scale", "0.7")
        line = ET.SubElement(style, "LineStyle")
        _text(line, "color", _COLORS[index % len(_COLORS)])
        _text(line, "width", "2")
    summary = ET.SubElement(document, "ExtendedData")
    pairs = {pair.pair_id: pair for pair in snapshot.pairs}
    skipped = Counter()
    exported = 0
    for key, rows in sorted(groups.items()):
        folder = ET.SubElement(document, "Folder")
        label = MEASUREMENT_METHOD_LABELS.get(key[0], key[0])
        identity_label = " · ".join(value for value in key[1:] if value)
        _text(folder, "name", str(label) + (f" · {identity_label}" if identity_label else ""))
        _data(folder, dict(zip(("method_id", "solver_id", "solver_config_id", "solver_run_id"), key)))
        segment, previous_sequence, segment_index = [], None, 1
        for row in sorted(rows, key=lambda value: (value.pair_sequence, value.pair_id)):
            derived = row.derived or {}
            reason = ""
            if not row.attempted or row.status not in {"VALID", "ESTIMATED"}:
                reason = "unavailable_result"
            else:
                try:
                    latitude, longitude = geographic_degrees(derived.get("target_latitude_deg"), derived.get("target_longitude_deg"))
                    ellipsoid = finite_number(derived.get("target_altitude_ellipsoid_m"))
                except (ValueError, TypeError, OverflowError):
                    reason = "missing_or_invalid_geographic_coordinate"
            if reason or (previous_sequence is not None and row.pair_sequence != previous_sequence + 1):
                _track(folder, segment, styles[key], segment_index)
                segment, previous_sequence, segment_index = [], None, segment_index + 1
            if reason:
                skipped[reason] += 1
                continue
            if geoid is None:
                geoid = Egm96Geoid()
            undulation = finite_number(geoid.undulation_m(latitude, longitude))
            height = finite_number(ellipsoid - undulation)
            coordinate = f"{longitude:.12f},{latitude:.12f},{height:.6f}"
            placemark = ET.SubElement(folder, "Placemark")
            _text(placemark, "name", f"#{row.pair_sequence} {row.status}")
            pair = pairs.get(row.pair_id)
            timestamp_ns = None if pair is None else pair.created_unix_ns
            timestamp = _utc_timestamp(timestamp_ns)
            if timestamp is not None:
                _text(ET.SubElement(placemark, "TimeStamp"), "when", timestamp)
            _text(placemark, "styleUrl", f"#{styles[key]}")
            _data(placemark, {
                "measurement_id": snapshot.measurement_id, "pair_id": row.pair_id,
                "pair_sequence": row.pair_sequence, "method_id": row.method_id,
                **{name: getattr(row, name) for name in _IDENTITY_FIELDS},
                "status": row.status, "reason": row.reason, "created_unix_ns": timestamp_ns,
                "target_latitude_deg": latitude, "target_longitude_deg": longitude,
                "target_altitude_ellipsoid_m": ellipsoid,
                "recorded_target_altitude_msl_m": derived.get("target_altitude_msl_m"),
                "kml_altitude_egm96_m": height, "geoid_undulation_m": undulation,
                **{name: derived.get(name) for name in _LOCAL_FIELDS},
            })
            point = ET.SubElement(placemark, "Point")
            _text(point, "altitudeMode", "absolute")
            _text(point, "coordinates", coordinate)
            segment.append(coordinate)
            previous_sequence = row.pair_sequence
            exported += 1
        _track(folder, segment, styles[key], segment_index)
    info = {
        "schema": KML_SCHEMA, "state": "READY" if exported else "EMPTY",
        "measurement_id": snapshot.measurement_id, "revision": snapshot.revision,
        "measurement_state": snapshot.state, "path": path.name,
        "coordinate_order": "longitude_deg,latitude_deg,height_egm96_m",
        "altitude_mode": "absolute", "vertical_datum": "EGM96",
        "points": exported, "skipped": dict(skipped),
        "geoid": {} if geoid is None else dict(geoid.metadata),
        "source_raw_read_errors": snapshot.storage.get("raw_read_errors", 0),
        "source_journal_missing_records": snapshot.storage.get("journal_missing_records", 0),
        "error": "",
    }
    _fill_data(summary, {**{name: value for name, value in info.items() if not isinstance(value, dict)},
                         "skipped": json.dumps(dict(skipped), sort_keys=True),
                         "geoid": json.dumps(info["geoid"], sort_keys=True)})
    payload = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    _atomic_bytes(path, payload)
    return {**info, "sha256": hashlib.sha256(payload).hexdigest()}


def publish_measurement_kml(snapshot: MeasurementSnapshot, path: Path, *, geoid=None) -> dict:
    """Companion export with a separate status; never fail original storage.

    XML and JSON publish atomically per file. A failed attempt preserves a
    previous XML, and explicitly marks it stale in the status/event evidence.
    """
    path = Path(path)
    try:
        result = write_measurement_kml(snapshot, path, geoid=geoid)
    except Exception as exc:
        result = {
            "schema": KML_SCHEMA, "state": "FAILED", "path": path.name,
            "measurement_id": snapshot.measurement_id, "revision": snapshot.revision,
            "points": 0, "error": f"{type(exc).__name__}: {exc}",
            "failure_kind": f"xml:{type(exc).__name__}:{getattr(exc, 'errno', None)}",
            "stale_output_preserved": path.is_file(),
        }
    try:
        _atomic_bytes(path.with_suffix(".kml.json"), (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8"))
    except Exception as exc:
        result = {**result, "state": "FAILED",
                  "failure_kind": f"status:{type(exc).__name__}:{getattr(exc, 'errno', None)}",
                  "error": result["error"] + f"; KML status write failed: {type(exc).__name__}: {exc}"}
    return result
