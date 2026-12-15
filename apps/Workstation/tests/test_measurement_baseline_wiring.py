from types import SimpleNamespace

import pytest

from Workstation.measurement.boundary import MeasurementBoundary
from Workstation.measurement.composition import compose_measurement


@pytest.mark.parametrize("reverse", [False, True])
@pytest.mark.parametrize("use_package", [False, True])
def test_reverse_ui_setting_is_frozen_and_used_by_composed_geometry(reverse, use_package):
    from Workstation.controllers.settings_controller import WorkstationSettingsController

    # A real host class exercises production wiring, rather than the
    # SimpleNamespace compatibility adapter used by older controller tests.
    class Host:
        def __init__(self):
            self._measurement_id = ""
            self._workstation_setting_overrides = {}
            self.settings = SimpleNamespace(measurement_baseline_yaw_reverse=False)
            self.optical = SimpleNamespace(
                _candidates={},
                _intrinsics_snapshot=lambda **kw: {},
                operating_intrinsics_profile_for_geometry=lambda: None,
            )

        def _workstation_setting(self, key, default=None):
            return self._workstation_setting_overrides.get(key, default)

        def _optical_pose_controller(self):
            return self.optical

    host = Host()
    services = compose_measurement(MeasurementBoundary(host))
    controller = WorkstationSettingsController(host)
    controller.apply_baseline_yaw90_settings({"measurement_baseline_yaw_reverse": reverse})
    assert services.methods._measurement_baseline_yaw_reverse() is reverse
    metadata = services.methods.measurement_method_config_for_new_measurement()
    assert metadata["measurement_baseline_yaw_reverse"] is reverse
    host._measurement_id = "run-reverse-regression"
    if use_package:
        host._measurement_package = SimpleNamespace(snapshot=lambda: {"metadata": metadata})
    else:
        host._measurement_run_metadata = metadata

    # Changing a global default after admission must not alter this run.
    host._workstation_setting_overrides["measurement_baseline_yaw_reverse"] = not reverse
    assert services.methods._measurement_baseline_yaw_reverse() is reverse
    p1 = SimpleNamespace(has_position=True, latitude_deg=36.0,
                         longitude_deg=128.0, altitude_m=100.0)
    p2 = SimpleNamespace(has_position=True, latitude_deg=36.0,
                         longitude_deg=128.001, altitude_m=100.0)
    attitude = SimpleNamespace(yaw_deg=0.0, timestamp_s=0.0)
    selection, _, _ = services.geometry._baseline_yaw_selection_preview(
        left_gps=p1, right_gps=p2, left_attitude=attitude, right_attitude=attitude,
    )
    assert selection.reverse is reverse
    assert selection.selected_yaw_deg == pytest.approx(180.0 if reverse else 0.0)
    assert selection.mode == ("auto_reverse" if reverse else "auto")

    # The next measurement picks up the newly selected UI value.
    host._measurement_id = ""
    assert services.methods._measurement_baseline_yaw_reverse() is not reverse


def test_baseline_refresh_publishes_to_owner_and_keeps_consumers_read_only(monkeypatch):
    from Workstation.measurement import presentation

    baseline = object()
    observed = []
    host = SimpleNamespace(
        latest_rtk_baseline=None,
        _selected_baseline_gps_states=lambda: (None, None),
    )

    class Refreshed(Exception):
        pass

    def refresh_body():
        observed.append(host.latest_rtk_baseline)
        raise Refreshed

    host._refresh_p1_body_frd_baseline = refresh_body
    monkeypatch.setattr(presentation, "estimate_rtk_baseline", lambda *a, **kw: baseline)
    services = compose_measurement(MeasurementBoundary(host))
    with pytest.raises(Refreshed):
        services.presentation._refresh_rtk_baseline()
    assert observed == [baseline]
    assert services.geometry.inputs.latest_rtk_baseline.get() is baseline
    with pytest.raises(TypeError, match="read-only"):
        services.geometry.inputs.latest_rtk_baseline.set(None)
