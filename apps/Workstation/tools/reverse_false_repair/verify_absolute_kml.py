#!/usr/bin/env python3
"""Independently check corrected KML against saved outcomes and the EGM96 GTX.

Input WGS84: latitude/longitude degrees and ellipsoid height h in metres.
KML output: longitude, latitude, H=h-N (EGM96 geoid-relative metres).
Local NED/FRD/RDF coordinates are never treated as geographic coordinates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

NS = {"k": "http://www.opengis.net/kml/2.2"}
PINNED_GRID_SHA256 = "c02a6eb70a7a78efebe5adf3ade626eb75390e170bb8b3f36136a2c28f5326a0"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fields(parent: ET.Element) -> dict[str, str]:
    return {
        field.attrib["name"]: field.findtext("k:value", default="", namespaces=NS)
        for field in parent.findall("k:ExtendedData/k:Data", NS)
    }


class IndependentGtx:
    """Read GTX big-endian samples and bilinearly interpolate without PROJ."""

    def __init__(self, path: Path):
        self.data = path.read_bytes()
        if digest(self.data) != PINNED_GRID_SHA256:
            raise ValueError("EGM96 grid hash does not match the pinned model")
        self.lat0, self.lon0, self.dlat, self.dlon, self.rows, self.cols = struct.unpack_from(
            ">ddddii", self.data
        )
        if (self.lat0, self.lon0, self.dlat, self.dlon, self.rows, self.cols) != (
            -90.0, -180.0, 0.25, 0.25, 721, 1440
        ) or len(self.data) != 40 + self.rows * self.cols * 4:
            raise ValueError("unexpected EGM96 GTX geometry")

    def height(self, latitude: float, longitude: float) -> float:
        if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
            raise ValueError("invalid WGS84 degrees")
        y = (latitude - self.lat0) / self.dlat
        x = ((longitude - self.lon0) / self.dlon) % self.cols
        row, col = min(int(math.floor(y)), self.rows - 2), int(math.floor(x))
        fy, fx = y - row, x - col

        def sample(r: int, c: int) -> float:
            return struct.unpack_from(">f", self.data, 40 + 4 * (r * self.cols + c % self.cols))[0]

        a, b = sample(row, col), sample(row, col + 1)
        c, d = sample(row + 1, col), sample(row + 1, col + 1)
        return (1 - fy) * ((1 - fx) * a + fx * b) + fy * ((1 - fx) * c + fx * d)


def verify_session(session: Path, grid: IndependentGtx) -> dict:
    prefix = session.name
    manifest = json.loads((session / "repair_manifest.json").read_text())
    journal = session / "raw" / f"{prefix}_method_evaluations.jsonl"
    expected = {}
    with journal.open(encoding="utf-8") as handle:
        for line in handle:
            for outcome in json.loads(line)["outcomes"]:
                if outcome["status"] not in {"VALID", "ESTIMATED"}:
                    continue
                result = outcome["result"]
                key = (outcome["method_id"], outcome["pair_id"])
                if key in expected:
                    raise AssertionError(f"duplicate source point: {key}")
                expected[key] = outcome
                for field in ("target_latitude_deg", "target_longitude_deg", "target_altitude_ellipsoid_m"):
                    assert isinstance(result[field], (int, float)) and math.isfinite(result[field]), (key, field)
    assert len(expected) == 2 * manifest["affected_outcomes"]

    kml = session / f"{prefix}_measurement.kml"
    metadata = json.loads(kml.with_suffix(".kml.json").read_text(encoding="utf-8"))
    payload = kml.read_bytes()
    assert metadata["state"] == "READY" and metadata["sha256"] == digest(payload)
    assert metadata["points"] == len(expected) and metadata["altitude_mode"] == "absolute"
    assert metadata["vertical_datum"] == "EGM96" and metadata["geoid"]["grid_sha256"] == PINNED_GRID_SHA256
    assert not metadata["source_raw_read_errors"] and not metadata["source_journal_missing_records"]
    xml = ET.fromstring(payload)
    seen = set()
    methods = Counter()
    max_altitude_error_m = 0.0
    line_count = 0
    for folder in xml.findall(".//k:Folder", NS):
        folder_method = fields(folder)["method_id"]
        points = []
        tracks = []
        for placemark in folder.findall("k:Placemark", NS):
            point = placemark.find("k:Point", NS)
            line = placemark.find("k:LineString", NS)
            if point is not None:
                assert line is None and point.findtext("k:altitudeMode", namespaces=NS) == "absolute"
                data = fields(placemark)
                key = (data["method_id"], data["pair_id"])
                assert data["method_id"] == folder_method and key in expected and key not in seen
                seen.add(key)
                outcome = expected[key]
                assert data["status"] == outcome["status"]
                assert int(data["pair_sequence"]) == outcome["pair_sequence"]
                result = outcome["result"]
                latitude = float(result["target_latitude_deg"])
                longitude = float(result["target_longitude_deg"])
                ellipsoid = float(result["target_altitude_ellipsoid_m"])
                text = point.findtext("k:coordinates", namespaces=NS)
                assert text is not None
                lon, lat, height = map(float, text.split(","))
                assert abs(lon - longitude) < 6e-13 and abs(lat - latitude) < 6e-13
                assert float(data["target_altitude_ellipsoid_m"]) == ellipsoid
                independent_height = ellipsoid - grid.height(latitude, longitude)
                error = abs(height - independent_height)
                assert error < 0.00000051, (key, height, independent_height)
                assert abs(float(data["geoid_undulation_m"]) - grid.height(latitude, longitude)) < 2e-9
                max_altitude_error_m = max(max_altitude_error_m, error)
                methods[folder_method] += 1
                points.append((outcome["pair_sequence"], text))
            elif line is not None:
                assert line.findtext("k:altitudeMode", namespaces=NS) == "absolute"
                tracks.append((line.findtext("k:coordinates", namespaces=NS) or "").split())
                line_count += 1
            else:
                raise AssertionError("placemark lacks a point or trajectory")
        points.sort()
        segments, segment, previous = [], [], None
        for sequence, coordinate in points:
            if previous is not None and sequence != previous + 1:
                if len(segment) >= 2:
                    segments.append(segment)
                segment = []
            segment.append(coordinate)
            previous = sequence
        if len(segment) >= 2:
            segments.append(segment)
        assert tracks == segments, (session.name, folder_method, "trajectory")
    assert seen == set(expected), (session.name, "missing or extra points")
    assert methods == {
        "pixhawk_rp_gps_baseline_yaw": manifest["affected_outcomes"],
        "pixhawk_rtk_live": manifest["affected_outcomes"],
    }
    return {
        "session": prefix, "file": kml.name, "sha256": digest(payload),
        "points": len(seen), "points_by_method": dict(methods), "trajectories": line_count,
        "max_absolute_height_error_m": max_altitude_error_m, "skipped": metadata["skipped"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="Corrected session root")
    parser.add_argument("--grid", required=True, type=Path, help="Pinned EGM96 GTX")
    args = parser.parse_args()
    grid = IndependentGtx(args.grid)
    # Independent, previously published raw-grid bilinear samples.
    assert abs(grid.height(0, 0) - 17.161579132080078) < 2e-9
    assert abs(grid.height(40, -75) - (-34.040260314941406)) < 2e-9
    assert abs(grid.height(37.5665, 126.978) - 22.897472660827645) < 2e-9
    manifests = sorted(args.root.glob("*/repair_manifest.json"))
    assert len(manifests) == 17
    report = [verify_session(path.parent, grid) for path in manifests]
    assert sum(item["points"] for item in report) == 6456
    summary = {
        "status": "PASS", "sessions": len(report), "points": 6456,
        "altitude_mode": "absolute", "coordinate_order": "longitude,latitude,EGM96 height (m)",
        "grid_sha256": PINNED_GRID_SHA256,
        "height_verification": "independent big-endian GTX bilinear interpolation; H=h-N",
        "max_altitude_error_m": max(item["max_absolute_height_error_m"] for item in report),
        "session_results": report,
    }
    destination = args.root / "KML_검증결과.json"
    destination.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in summary.items() if key != "session_results"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
