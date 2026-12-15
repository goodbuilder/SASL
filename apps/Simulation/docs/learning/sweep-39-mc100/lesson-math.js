/* Exact parallel-camera teaching geometry. World ENU; optical RDF. */
(function (root) {
  "use strict";
  function stereoExample(north, data) {
    if (!Number.isFinite(north) || north < 300 || north > 600) throw new RangeError("전방 거리는 300~600 m입니다.");
    const f = data.intrinsics.fx_px;
    const cx = data.intrinsics.cx_px;
    const alpha = data.elevation_deg * Math.PI / 180;
    const depth = north / Math.cos(alpha);
    const left = cx + f * data.baseline_m / (2 * depth);
    const right = cx - f * data.baseline_m / (2 * depth);
    const disparity = left - right;
    const reconstructedDepth = f * data.baseline_m / disparity;
    return {north, depth, left, right, disparity,
      recoveredNorth: reconstructedDepth * Math.cos(alpha),
      up: data.camera_centers_world_enu_m.left[2] + north * Math.tan(alpha)};
  }
  const api = {stereoExample};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.SweepLessonMath = api;
})(typeof window !== "undefined" ? window : globalThis);
