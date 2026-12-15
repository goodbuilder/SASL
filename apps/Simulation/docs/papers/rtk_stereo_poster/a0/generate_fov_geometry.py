#!/usr/bin/env python3
"""Recreate/check the poster's nominal G0 ENU frusta from frozen intrinsics.

The finite illustration uses optical-forward depth, not ray/slant range.
These checks do not validate observed tracking, detection or hardware accuracy.
"""
from pathlib import Path
import hashlib
import json
import math

HERE = Path(__file__).resolve().parent
SIMULATION = HERE.parents[3]
SPEC = SIMULATION / 'recordings/stereo_v1_1/paper1_v1_2_001/frozen_protocol/v1_2_specification.json'
OUT = HERE / 'fov_geometry.json'


def generate():
    spec = json.loads(SPEC.read_text(encoding='utf-8-sig'))
    camera = spec['camera']
    rotation = spec['coordinates']['R_WC_nominal']
    a = camera['image_width_px'] / (2 * camera['fx_px'])
    b = camera['image_height_px'] / (2 * camera['fy_px'])
    depth = 650.0
    baseline = camera['baseline_m']
    near = baseline / (2 * a)

    def world(q, center):
        return [center[i] + sum(rotation[i][j] * q[j] for j in range(3)) for i in range(3)]

    def optical(point, center):
        return [sum(rotation[j][i] * (point[j] - center[j]) for j in range(3)) for i in range(3)]

    def inside(point, center):
        x, y, z = optical(point, center)
        return -1e-9 <= z <= depth + 1e-9 and abs(x) <= a * z + 1e-9 and abs(y) <= b * z + 1e-9

    cameras = []
    for side in ('left', 'right'):
        center = camera[f'{side}_center_world_m']
        corners = []
        for x, y in [(-a, -b), (a, -b), (a, b), (-a, b)]:
            point = world([depth * x, depth * y, depth], center)
            q = optical(point, center)
            assert abs(q[2] - depth) < 1e-10
            u = camera['fx_px'] * q[0] / q[2] + camera['cx_px']
            v = camera['fy_px'] * q[1] / q[2] + camera['cy_px']
            assert min(abs(u), abs(u - camera['image_width_px'])) < 1e-8
            assert min(abs(v), abs(v - camera['image_height_px'])) < 1e-8
            corners.append(point)
        cameras.append({'side': side, 'center_world_enu_m': center, 'far_corners_world_enu_m': corners})

    midpoint = [0.0, 0.0, 0.1]
    half_common_width = a * depth - baseline / 2
    near_line = [world([0.0, yy * b * near, near], midpoint) for yy in (-1, 1)]
    far = [world([xx * half_common_width, yy * b * depth, depth], midpoint)
           for xx, yy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    assert all(inside(point, c['center_world_enu_m']) for point in near_line + far for c in cameras)
    count = 0
    for name in ('P0', 'P1', 'P2', 'P3', 'P4', 'V0'):
        amplitude = {'P0': 0, 'P1': 3, 'P2': 6, 'P3': 3, 'P4': 6, 'V0': 0}[name]
        for i in range(101):
            t = i / 100
            north = 600 - 200 * t if name == 'V0' else 400 - 100 * t
            east = amplitude * (math.sin(math.pi * t) ** 2 if name in ('P1', 'P2') else math.sin(2 * math.pi * t) ** 3)
            point = [east, north, north * math.tan(math.radians(20))]
            assert all(inside(point, c['center_world_enu_m']) for c in cameras)
            count += 1
    horizontal, vertical = 2 * math.atan(a), 2 * math.atan(b)
    assert abs(horizontal - camera['horizontal_fov_rad']) < 1e-12
    return {
        'scope': 'G0 nominal rendered camera geometry, not estimated RPY poses and not G1',
        'source': str(SPEC.relative_to(SIMULATION)),
        'source_sha256': hashlib.sha256(SPEC.read_bytes()).hexdigest(),
        'frame': 'world ENU metres; optical RDF unnormalized corner ray q=(±W/(2fx),±H/(2fy),1); P=C+d R_WC q',
        'horizontal_fov_deg': math.degrees(horizontal), 'vertical_fov_deg': math.degrees(vertical),
        'intrinsics': {k: camera[k] for k in ('image_width_px', 'image_height_px', 'fx_px', 'fy_px', 'cx_px', 'cy_px')},
        'optical_forward_depth_drawn_m': depth, 'configured_clip_far_m': camera['clip_far_m'],
        'R_WC': rotation, 'cameras': cameras,
        'overlap_start_optical_depth_m': near,
        'overlap_near_segment_world_enu_m': near_line, 'overlap_far_corners_world_enu_m': far,
        'overlap_far_width_m': 2 * half_common_width,
        'nominal_path_samples_checked_in_both_fovs': count,
        'limit': 'Checks are nominal geometry only, not detection rate, measured tracking, sensor accuracy, or physical deployment validation.',
    }


if __name__ == '__main__':
    result = generate()
    if OUT.exists():
        assert json.loads(OUT.read_text()) == result, 'Existing geometry differs; inspect before replacing it.'
        print('Existing FOV geometry reproduced exactly; optical corners and overlap verified.')
    else:
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
        print(f'Created {OUT.name}')
