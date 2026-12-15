#!/usr/bin/env python3
"""Index every original image and form unique nominal ≤1 ms stereo pairs.

The input is lossless rosbag2 SQLite from capture_streams.py. Images remain
untouched in their bags. This stage does not claim YOLO detections or a valid
39-run attempt; it writes an auditable source-frame and pair index.
"""

from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import yaml
import zstandard
from rclpy.serialization import deserialize_message
from sensor_msgs.msg import CameraInfo, Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from campaigns.stereo_v1_1.collection_contract import load_collection_contract, validate_collection_contract
from campaigns.stereo_v1_1.raw_px4 import (
    px4_message_types, raw_message_row, topic_specs, verify_message_definitions,
)


PAIR_TOLERANCE_NS = 1_000_000


def _bag_files(path: Path) -> list[Path]:
    def index(member: Path) -> int:
        try:
            return int(member.stem.rsplit("_", 1)[1])
        except (IndexError, ValueError):
            raise ValueError(f"unrecognized rosbag2 split name: {member.name}") from None
    return sorted(path.glob("*.db3"), key=index)


def read_images(attempt_dir: Path, side: str) -> list[dict]:
    """Read raw ROS Image records without altering pixels or time domains."""
    if side not in ("left", "right"):
        raise ValueError("camera side must be left or right")
    bag = attempt_dir / "raw_images_or_lossless_bag" / side
    metadata = yaml.safe_load((bag / "metadata.yaml").read_text(encoding="utf-8"))
    info = metadata["rosbag2_bagfile_information"]
    compression = (info.get("compression_format") or "").lower()
    mode = (info.get("compression_mode") or "").upper()
    if compression and (compression != "zstd" or mode != "MESSAGE"):
        raise ValueError(f"unsupported raw-image compression: {compression}/{mode}")
    decoder = zstandard.ZstdDecompressor() if compression else None
    records: list[dict] = []
    epoch = 0
    last_stamp = None
    for db in _bag_files(bag):
        with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as connection:
            result = connection.execute("PRAGMA integrity_check").fetchone()[0]
            if result != "ok":
                raise ValueError(f"SQLite integrity failed: {db.name}: {result}")
            topic = connection.execute(
                "SELECT id, type FROM topics WHERE name=?", (f"/{side}_camera/image",)
            ).fetchone()
            if topic is None or topic[1] != "sensor_msgs/msg/Image":
                raise ValueError(f"missing raw {side} Image topic in {db.name}")
            for message_id, receive_ns, serialized in connection.execute(
                "SELECT id, timestamp, data FROM messages WHERE topic_id=? ORDER BY timestamp,id",
                (topic[0],),
            ):
                raw = decoder.decompress(serialized) if decoder is not None else serialized
                message = deserialize_message(raw, Image)
                source_stamp = int(message.header.stamp.sec) * 1_000_000_000 + int(message.header.stamp.nanosec)
                if last_stamp is not None and source_stamp < last_stamp:
                    epoch += 1
                last_stamp = source_stamp
                width, height = int(message.width), int(message.height)
                encoding = str(message.encoding)
                pixels = bytes(message.data)
                if width <= 0 or height <= 0 or encoding not in ("rgb8", "bgr8"):
                    raise ValueError(f"unexpected raw {side} image shape or encoding")
                if int(message.step) != width * 3 or len(pixels) != width * height * 3:
                    raise ValueError(f"raw {side} image byte count/step mismatch")
                array = np.frombuffer(pixels, dtype=np.uint8)
                sequence = len(records) + 1
                records.append({
                    "camera_id": side,
                    "frame_id": f"{side}:{epoch}:{source_stamp}:{sequence:06d}",
                    "camera_sequence": sequence,
                    "simulation_epoch": epoch,
                    "image_timestamp_ns": source_stamp,
                    "receive_timestamp_ns": int(receive_ns),
                    "receive_time_domain": "rosbag2_record_utc_ns",
                    "source_header_frame_id": str(message.header.frame_id),
                    "image_width_px": width,
                    "image_height_px": height,
                    "encoding": encoding,
                    "image_bytes": len(pixels),
                    "image_pixels_sha256": hashlib.sha256(pixels).hexdigest(),
                    "uniform_image": bool(array.min() == array.max()),
                    "original_image_reference": f"raw_images_or_lossless_bag/{side}/{db.name}#message_id={message_id}",
                    "pair_id": None,
                })
    expected = next(
        (int(item["message_count"]) for item in info["topics_with_message_count"]
         if item["topic_metadata"]["name"] == f"/{side}_camera/image"),
        None,
    )
    if expected is None or expected != len(records):
        raise ValueError(f"{side} source Image count differs from rosbag metadata")
    if not records:
        raise ValueError(f"{side} raw image bag is empty")
    return records


def read_raw_state(attempt_dir: Path, collection_contract: dict | None = None) -> list[dict]:
    """Deserialize the authoritative raw bag, preserving simulation ns/epoch.

    GT position is world ENU, quaternion XYZW. Clock/header stamps are never
    substituted with rosbag receive time; static camera diagnostics retain the
    last received simulation clock solely as reception context.
    """
    collection_contract = validate_collection_contract(collection_contract)
    from geometry_msgs.msg import PoseStamped
    from rosgraph_msgs.msg import Clock
    from std_msgs.msg import String
    bag = attempt_dir / "raw_images_or_lossless_bag" / "state"
    metadata = yaml.safe_load((bag / "metadata.yaml").read_text(encoding="utf-8"))
    info = metadata["rosbag2_bagfile_information"]
    compression = info.get("compression_format") or ""
    if compression and (compression != "zstd" or str(info.get("compression_mode")).upper() != "MESSAGE"):
        raise ValueError("unsupported state bag compression")
    decoder = zstandard.ZstdDecompressor() if compression else None
    rows, epoch, last_clock = [], 0, None
    types = {"rosgraph_msgs/msg/Clock": Clock, "geometry_msgs/msg/PoseStamped": PoseStamped,
             "std_msgs/msg/String": String}
    for db in _bag_files(bag):
        with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as con:
            if con.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise ValueError("state bag SQLite integrity failure")
            topics = {i: (name, kind) for i, name, kind in con.execute("SELECT id,name,type FROM topics")}
            for message_id, topic_id, receive_ns, serialized in con.execute(
                    "SELECT id,topic_id,timestamp,data FROM messages ORDER BY timestamp,id"):
                topic, kind = topics[topic_id]
                if kind not in types:
                    raise ValueError(f"unsupported raw-state message type: {kind}")
                msg = deserialize_message(decoder.decompress(serialized) if decoder else serialized, types[kind])
                stamp = last_clock
                fields = {}
                if topic == "/clock":
                    stamp = int(msg.clock.sec)*1_000_000_000 + int(msg.clock.nanosec)
                    if last_clock is not None and stamp < last_clock:
                        epoch += 1
                    last_clock = stamp
                elif topic == "/simulation/ground_truth/vehicle_reference_link":
                    stamp = int(msg.header.stamp.sec)*1_000_000_000 + int(msg.header.stamp.nanosec)
                    position = [msg.pose.position.x, msg.pose.position.y, msg.pose.position.z]
                    q = [msg.pose.orientation.x, msg.pose.orientation.y, msg.pose.orientation.z, msg.pose.orientation.w]
                    if (msg.header.frame_id != "gazebo_world_enu"
                            or not all(math.isfinite(v) for v in position+q)
                            or abs(sum(v*v for v in q)-1) > 0.002):
                        raise ValueError("raw GT ENU/XYZW pose contract invalid")
                    fields = {"position_world_enu_m": position, "orientation_world_from_reference_xyzw": q}
                    if collection_contract is not None:
                        fields.update(position_frame="gazebo_world_enu", position_axis_order="east,north,up",
                                      orientation_parent_frame="gazebo_world_enu",
                                      orientation_child_frame="vehicle_reference_link", quaternion_order="xyzw",
                                      reference_link="vehicle_reference_link", source_timestamp_ns=stamp)
                elif topic.startswith("/simulation/camera_pose_diagnostics/"):
                    payload = json.loads(msg.data)
                    if not isinstance(payload, dict):
                        raise ValueError("camera diagnostic payload is not an object")
                    # The complete immutable payload remains in the raw bag.
                    fields = {"diagnostic_payload_valid": True}
                    if collection_contract is not None:
                        fields.update(camera_payload=payload,
                                      source_timestamp_ns=payload.get("gazebo_stamp_ns"),
                                      orientation_parent_frame="gazebo_world_enu",
                                      orientation_child_frame="gazebo_camera_link_flu", quaternion_order="xyzw")
                else:
                    raise ValueError(f"unexpected raw state topic: {topic}")
                rows.append({"topic": topic, "simulation_epoch": epoch,
                             "simulation_timestamp_ns": stamp, "receive_timestamp_ns": receive_ns,
                             "original_reference": f"raw_images_or_lossless_bag/state/{db.name}#message_id={message_id}",
                             **fields})
                if collection_contract is not None:
                    rows[-1].update(stream="state", ros_message_type=kind,
                                    receive_time_domain="rosbag2_record_utc_ns")
    if collection_contract is not None:
        rows.extend(read_raw_px4(attempt_dir, rows))
        rows.sort(key=lambda row: (row["receive_timestamp_ns"], row["original_reference"]))
    return rows


def read_raw_px4(attempt_dir: Path, state_rows: list[dict]) -> list[dict]:
    """Index full native messages; prior bag-clock receipt is context, not sample time."""
    message_types = px4_message_types()
    definitions = verify_message_definitions(attempt_dir, message_types)
    clocks = sorted((r for r in state_rows if r["topic"] == "/clock"),
                    key=lambda r: r["receive_timestamp_ns"])
    clock_times = [r["receive_timestamp_ns"] for r in clocks]
    specs = topic_specs()
    result = []
    for stream in dict.fromkeys(s["stream"] for s in specs):
        expected_specs = {s["topic"]: s for s in specs if s["stream"] == stream}
        bag = attempt_dir / "raw_images_or_lossless_bag" / stream
        info = yaml.safe_load((bag / "metadata.yaml").read_text())["rosbag2_bagfile_information"]
        compression = (info.get("compression_format") or "").lower()
        if compression and (compression != "zstd" or str(info.get("compression_mode")).upper() != "MESSAGE"):
            raise ValueError("unsupported raw PX4 bag compression")
        decoder = zstandard.ZstdDecompressor() if compression else None
        declared = {r["topic_metadata"]["name"]: int(r["message_count"])
                    for r in info["topics_with_message_count"]}
        if set(declared) != set(expected_specs) or any(n <= 0 for n in declared.values()):
            raise ValueError(f"raw PX4 {stream} lacks the three required nonempty topics")
        observed = {name: 0 for name in declared}
        for db in _bag_files(bag):
            with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as connection:
                if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("raw PX4 SQLite integrity failure")
                topics = {i: (name, kind) for i, name, kind in connection.execute("SELECT id,name,type FROM topics")}
                for topic, kind in topics.values():
                    if topic not in expected_specs or kind != expected_specs[topic]["ros_message_type"]:
                        raise ValueError(f"raw PX4 topic/type mismatch: {topic}/{kind}")
                for message_id, topic_id, receive_ns, data in connection.execute(
                        "SELECT id,topic_id,timestamp,data FROM messages ORDER BY timestamp,id"):
                    topic, _ = topics[topic_id]
                    spec = expected_specs[topic]
                    message = deserialize_message(decoder.decompress(data) if decoder else data,
                                                  message_types[spec["message_class"]])
                    clock_index = bisect.bisect_right(clock_times, receive_ns) - 1
                    clock = clocks[clock_index] if clock_index >= 0 else None
                    row = raw_message_row(
                        message, spec, receive_timestamp_ns=receive_ns,
                        receive_time_domain="rosbag2_record_utc_ns",
                        simulation_epoch=clock["simulation_epoch"] if clock else None,
                        latest_clock_timestamp_ns=clock["simulation_timestamp_ns"] if clock else None,
                        clock_context_receive_timestamp_ns=clock["receive_timestamp_ns"] if clock else None,
                        definition_sha256=definitions["messages"][spec["message_class"]]["schema_sha256"],
                        original_reference=f"raw_images_or_lossless_bag/{stream}/{db.name}#message_id={message_id}",
                    )
                    result.append(row)
                    observed[topic] += 1
        if observed != declared:
            raise ValueError(f"raw PX4 {stream} row counts differ from rosbag metadata")
    return result


def read_camera_info(attempt_dir: Path, side: str) -> dict:
    """Summarize recorded optical RDF CameraInfo; K is row-major pixel units.

    No world/body conversion is performed. Missing metadata is explicit so old
    captures remain readable while v1.2 QC can reject missing camera contracts.
    """
    bag = attempt_dir / "raw_images_or_lossless_bag" / side
    metadata = yaml.safe_load((bag / "metadata.yaml").read_text(encoding="utf-8"))
    info = metadata["rosbag2_bagfile_information"]
    decoder = zstandard.ZstdDecompressor() if info.get("compression_format") == "zstd" else None
    variants = {}
    count = 0
    for db in _bag_files(bag):
        with sqlite3.connect(f"file:{db}?mode=ro", uri=True) as connection:
            topic = connection.execute("SELECT id,type FROM topics WHERE name=?",
                                       (f"/{side}_camera/camera_info",)).fetchone()
            if topic is None:
                continue
            if topic[1] != "sensor_msgs/msg/CameraInfo":
                raise ValueError("CameraInfo topic has an incorrect ROS type")
            for (serialized,) in connection.execute("SELECT data FROM messages WHERE topic_id=?", (topic[0],)):
                msg = deserialize_message(decoder.decompress(serialized) if decoder else serialized, CameraInfo)
                value = {"width": int(msg.width), "height": int(msg.height),
                         "k": [float(x) for x in msg.k], "d": [float(x) for x in msg.d],
                         "distortion_model": str(msg.distortion_model),
                         "frame_id": str(msg.header.frame_id)}
                variants[json.dumps(value, sort_keys=True, allow_nan=False)] = value
                count += 1
    return {"message_count": count, "variants": list(variants.values()),
            "axis_contract": "opencv_optical_rdf:right,down,forward; K row-major pixels"}


def pair_frames(left: list[dict], right: list[dict], tolerance_ns: int = PAIR_TOLERANCE_NS) -> list[dict]:
    """Pair each source frame at most once within one epoch and ≤tolerance."""
    if tolerance_ns < 0:
        raise ValueError("pair tolerance must be nonnegative")
    candidates = []
    right_by_epoch = defaultdict(list)
    for ri, row in enumerate(right):
        right_by_epoch[row["simulation_epoch"]].append((int(row["image_timestamp_ns"]), ri))
    for records in right_by_epoch.values():
        records.sort()
    for li, lrow in enumerate(left):
        matched_epoch = right_by_epoch.get(lrow["simulation_epoch"], ())
        stamp = int(lrow["image_timestamp_ns"])
        start = bisect.bisect_left(matched_epoch, (stamp - tolerance_ns, -1))
        for index in range(start, len(matched_epoch)):
            right_stamp, ri = matched_epoch[index]
            if right_stamp > stamp + tolerance_ns:
                break
            delta = right_stamp - stamp
            candidates.append((abs(delta), max(stamp, right_stamp), li, ri, delta))
    candidates.sort()
    used_left, used_right = set(), set()
    pairs = []
    for _, _, li, ri, delta in candidates:
        if li in used_left or ri in used_right:
            continue
        used_left.add(li)
        used_right.add(ri)
        lrow, rrow = left[li], right[ri]
        pairs.append({
            "simulation_epoch": lrow["simulation_epoch"],
            "left_frame_id": lrow["frame_id"],
            "right_frame_id": rrow["frame_id"],
            "left_image_timestamp_ns": lrow["image_timestamp_ns"],
            "right_image_timestamp_ns": rrow["image_timestamp_ns"],
            "pair_delta_ns": delta,
            "pair_midpoint_timestamp_ns": lrow["image_timestamp_ns"] + delta // 2,
        })
    pairs.sort(key=lambda row: (row["simulation_epoch"], row["pair_midpoint_timestamp_ns"],
                                row["left_frame_id"], row["right_frame_id"]))
    for index, pair in enumerate(pairs, start=1):
        pair_id = f"pair-{index:06d}"
        pair["pair_id"] = pair_id
    by_frame = {pair["left_frame_id"]: pair["pair_id"] for pair in pairs}
    by_frame.update({pair["right_frame_id"]: pair["pair_id"] for pair in pairs})
    for row in (*left, *right):
        row["pair_id"] = by_frame.get(row["frame_id"])
    return pairs


def _stats(rows: list[dict]) -> dict:
    gaps = [b["image_timestamp_ns"] - a["image_timestamp_ns"]
            for a, b in zip(rows, rows[1:])
            if a["simulation_epoch"] == b["simulation_epoch"]]
    duration = rows[-1]["image_timestamp_ns"] - rows[0]["image_timestamp_ns"]
    return {
        "frame_count": len(rows),
        "unique_frame_id_count": len({row["frame_id"] for row in rows}),
        "duplicate_source_stamp_count": len(rows) - len({(row["simulation_epoch"], row["image_timestamp_ns"]) for row in rows}),
        "paired_frame_count": sum(row["pair_id"] is not None for row in rows),
        "unmatched_frame_count": sum(row["pair_id"] is None for row in rows),
        "uniform_image_count": sum(row["uniform_image"] for row in rows),
        "first_source_timestamp_ns": rows[0]["image_timestamp_ns"],
        "last_source_timestamp_ns": rows[-1]["image_timestamp_ns"],
        "observed_source_hz": (len(rows) - 1) * 1e9 / duration if duration > 0 else None,
        "max_source_gap_ns": max(gaps) if gaps else None,
        "simulation_epoch_count": 1 + max(row["simulation_epoch"] for row in rows),
    }


def index_attempt(attempt_dir: Path, run_id: str, attempt_id: str,
                  pair_tolerance_ns: int = PAIR_TOLERANCE_NS,
                  collection_contract: dict | None = None) -> dict:
    capture = json.loads((attempt_dir / "raw_capture_summary.json").read_text(encoding="utf-8"))
    recorded_contract = validate_collection_contract(capture.get("collection_contract"))
    collection_contract = validate_collection_contract(collection_contract)
    if collection_contract is not None and collection_contract != recorded_contract:
        raise ValueError("CollectionContract differs from the recorded raw capture")
    collection_contract = recorded_contract
    if collection_contract is not None and capture.get("protocol_version") != "1.2":
        raise ValueError("CollectionContract raw_only requires recorded protocol 1.2")
    if capture["status"] != "CAPTURE_COMPLETE":
        raise ValueError("raw capture was not finalized successfully")
    if capture.get("protocol_version") == "1.2":
        raw_state = read_raw_state(attempt_dir, collection_contract)
        with (attempt_dir / "raw_state_index.jsonl").open("x", encoding="utf-8") as handle:
            for row in raw_state:
                handle.write(json.dumps(row, sort_keys=True, allow_nan=False) + "\n")
    left = read_images(attempt_dir, "left")
    right = read_images(attempt_dir, "right")
    pairs = pair_frames(left, right, tolerance_ns=pair_tolerance_ns)
    index = sorted((*left, *right),
                   key=lambda row: (row["simulation_epoch"], row["image_timestamp_ns"], row["camera_id"], row["camera_sequence"]))
    for row in index:
        row["run_id"] = run_id
        row["attempt_id"] = attempt_id
    for pair in pairs:
        pair["run_id"] = run_id
        pair["attempt_id"] = attempt_id
    for filename, rows in (("image_index.jsonl", index), ("pair_index.jsonl", pairs)):
        with (attempt_dir / filename).open("x", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n")
    summary = {
        "schema_version": "stereo_v1_1_image_index_v1",
        "status": "INDEX_ONLY",
        "run_id": run_id,
        "attempt_id": attempt_id,
        "pair_tolerance_ns": pair_tolerance_ns,
        "pair_count": len(pairs),
        "exact_pair_count": sum(pair["pair_delta_ns"] == 0 for pair in pairs),
        "maximum_abs_pair_delta_ns": max((abs(pair["pair_delta_ns"]) for pair in pairs), default=None),
        "left": _stats(left),
        "right": _stats(right),
        "camera_info": {side: read_camera_info(attempt_dir, side) for side in ("left", "right")},
        "detection_processing_status": "NOT_RUN",
    }
    if collection_contract is not None:
        px4_rows = [r for r in raw_state if r.get("stream") == "px4"]
        summary.update(collection_contract=collection_contract,
                       raw_px4_message_count=len(px4_rows),
                       raw_px4_topic_counts={s["topic"]: sum(r["topic"] == s["topic"] for r in px4_rows)
                                             for s in topic_specs()},
                       ground_truth_error_processing_status="NOT_RUN",
                       attitude_calibration_status="NOT_RUN")
    (attempt_dir / "image_index_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt-dir", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--attempt-id", required=True)
    parser.add_argument("--pair-tolerance-s", type=float, default=PAIR_TOLERANCE_NS / 1_000_000_000)
    parser.add_argument("--collection-contract-json", type=Path)
    args = parser.parse_args()
    if not math.isfinite(args.pair_tolerance_s) or args.pair_tolerance_s < 0:
        parser.error("--pair-tolerance-s must be finite and nonnegative")
    result = index_attempt(args.attempt_dir, args.run_id, args.attempt_id,
                           pair_tolerance_ns=round(args.pair_tolerance_s * 1_000_000_000),
                           collection_contract=load_collection_contract(args.collection_contract_json))
    print(json.dumps({"status": result["status"], "pair_count": result["pair_count"],
                      "exact_pair_count": result["exact_pair_count"],
                      "left": result["left"]["frame_count"],
                      "right": result["right"]["frame_count"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
