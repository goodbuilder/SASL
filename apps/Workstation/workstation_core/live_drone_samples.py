"""Live sample numerical contracts. No BIN/file-input or GUI workflow."""
from __future__ import annotations
import math
from typing import Callable

class CalibrationCancelled(RuntimeError):
    pass


def checkpoint(cancel: Callable[[], bool] | None) -> None:
    if cancel is not None and cancel():
        raise CalibrationCancelled('보정 작업이 취소되었습니다.')


def local_ned(lat: float, lon: float, msl: float, origin: dict) -> tuple[float, float, float]:
    """First-order ellipsoidal horizontal metric, explicit MSL height differences."""
    if not (-90 <= float(lat) <= 90 and -180 <= float(lon) <= 180 and -90 <= float(origin['latitude_deg']) <= 90 and -180 <= float(origin['longitude_deg']) <= 180):
        raise ValueError('GNSS 위도·경도 범위가 잘못됐습니다.')
    phi = math.radians(float(origin['latitude_deg']))
    ecc2 = 6.69437999014e-3
    q = 1.0 - ecc2 * math.sin(phi) ** 2
    meridian = 6378137.0 * (1.0 - ecc2) / q ** 1.5
    prime = 6378137.0 / math.sqrt(q)
    values = ((math.radians(float(lat)) - phi) * meridian,
              math.radians(float(lon) - float(origin['longitude_deg'])) * prime * math.cos(phi),
              -(float(msl) - float(origin['altitude_m'])))
    if not all(math.isfinite(v) for v in values):
        raise ValueError('GNSS position must be finite')
    return values

def interpolate_track(track: dict, times, *, max_gap_s=1.0):
    """Never extrapolate or bridge gaps exceeding the declared admission budget."""
    import numpy as np
    source = np.asarray(track['times'], dtype=float)
    points = np.asarray(track['points_ned_m'], dtype=float)
    query = np.atleast_1d(np.asarray(times, dtype=float))
    indices = np.searchsorted(source, query)
    clipped = np.clip(indices, 1, len(source) - 1)
    exact = (indices < len(source)) & (source[np.minimum(indices, len(source) - 1)] == query)
    valid = np.isfinite(query) & (query >= source[0]) & (query <= source[-1])
    valid &= exact | ((source[clipped] - source[clipped - 1]) <= max_gap_s)
    result = np.column_stack([np.interp(query, source, points[:,axis]) for axis in range(3)])
    return result, valid

