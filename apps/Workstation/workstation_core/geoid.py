"""Local, verified EGM96 geoid heights for derived geographic exports.

Input: WGS84 latitude/longitude in degrees. Output N: metres above the WGS84
ellipsoid. Orthometric EGM96 height is H = ellipsoid height h - N. No sensor,
live setting, network request, or constant-origin geoid offset is used here.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path


EGM96_GRID_NAME = "egm96_15.gtx"
EGM96_GRID_BYTES = 4_153_000
EGM96_GRID_SHA256 = "c02a6eb70a7a78efebe5adf3ade626eb75390e170bb8b3f36136a2c28f5326a0"
EGM96_GRID_URL = "https://raw.githubusercontent.com/OSGeo/proj-datumgrid/master/egm96_15.gtx"


class GeoidUnavailable(RuntimeError):
    """No verified local geoid operation is available; do not fake MSL."""


def validate_egm96_grid(path: Path) -> Path:
    path = Path(path).expanduser().resolve(strict=True)
    if not path.is_file() or path.stat().st_size != EGM96_GRID_BYTES:
        raise GeoidUnavailable("EGM96 grid has an unexpected size")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != EGM96_GRID_SHA256:
        raise GeoidUnavailable("EGM96 grid SHA-256 does not match the supported OSGeo model")
    return path


def finite_number(value: object) -> float:
    if isinstance(value, bool):
        raise ValueError("boolean coordinate")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("non-finite coordinate")
    return value


def geographic_degrees(latitude: object, longitude: object) -> tuple[float, float]:
    latitude, longitude = finite_number(latitude), finite_number(longitude)
    if not -90.0 <= latitude <= 90.0 or not -180.0 <= longitude <= 180.0:
        raise ValueError("WGS84 latitude/longitude outside their degree ranges")
    return latitude, longitude


def _find_grid() -> Path:
    from Workstation.runtime_paths import WORKSTATION_DATA_ROOT
    from pyproj import datadir

    # The owned grid is portable with the data root. PROJ's installed data is
    # an optional machine-local fallback, never a persisted absolute setting.
    candidates = [WORKSTATION_DATA_ROOT / "geoids" / EGM96_GRID_NAME]
    candidates.extend(Path(folder) / EGM96_GRID_NAME for folder in (
        datadir.get_data_dir(), datadir.get_user_data_dir(create=False),
    ))
    candidates.append(Path("/usr/share/proj") / EGM96_GRID_NAME)
    for path in candidates:
        if path.is_file():
            return validate_egm96_grid(path)
    raise GeoidUnavailable(
        "Local EGM96 grid missing; run apps/Workstation/tools/setup_kml_geoid.py"
    )


class Egm96Geoid:
    def __init__(self, grid_path: Path | None = None) -> None:
        try:
            import pyproj
        except ImportError as exc:
            raise GeoidUnavailable(
                "3D KML requires pyproj; install apps/Workstation/requirements-kml.txt"
            ) from exc
        self.grid_path = _find_grid() if grid_path is None else validate_egm96_grid(grid_path)
        # PROJ uses double quotes, not shell quoting. An explicit positive
        # multiplier evaluates N at z=0; PROJ's historical default is -1.
        grid_text = self.grid_path.as_posix()
        if '"' in grid_text or "," in grid_text:
            raise GeoidUnavailable("EGM96 grid path cannot contain a quote or comma")
        self._transform = pyproj.Transformer.from_pipeline(
            f'+proj=vgridshift +grids="{grid_text}" +multiplier=1'
        )
        self.metadata = {
            "model": "EGM96", "grid_name": EGM96_GRID_NAME,
            "grid_sha256": EGM96_GRID_SHA256, "grid_spacing_arcminutes": 15,
            "interpolation": "PROJ bilinear", "pyproj_version": pyproj.__version__,
            "proj_version": pyproj.proj_version_str,
            "height_formula": "H_egm96_m = h_wgs84_ellipsoid_m - N_egm96_m",
            "source_url": EGM96_GRID_URL, "license": "Public domain (US NGA)",
        }

    def undulation_m(self, latitude_deg: float, longitude_deg: float) -> float:
        latitude, longitude = geographic_degrees(latitude_deg, longitude_deg)
        _, _, height = self._transform.transform(longitude, latitude, 0.0, errcheck=True)
        return finite_number(height)
