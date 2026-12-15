(function (global) {
  'use strict';
  const M = typeof module !== 'undefined' && module.exports ? require('./simulation-model.js') : global.TriangulationSimulatorModel;
  const { G, V } = M;
  const WORKSTATION_FRAME = 'opencv_optical:RDF(right,down,forward); X_right = R_left_to_right * X_left + T_left_to_right_m';
  function matrix3(value, label) {
    if (!Array.isArray(value) || value.length !== 3 || value.some(row => !Array.isArray(row) || row.length !== 3 || !row.every(Number.isFinite))) throw new TypeError(label + '는 유한한 숫자의 3×3 행렬이어야 합니다.');
    return value.map(row => row.slice());
  }
  function vector3(value, label) {
    const flat = Array.isArray(value) && value.length === 3 && value.every(v => Array.isArray(v) && v.length === 1) ? value.map(v => v[0])
      : Array.isArray(value) && value.length === 1 && Array.isArray(value[0]) ? value[0] : value;
    if (!Array.isArray(flat) || flat.length !== 3 || !flat.every(Number.isFinite)) throw new TypeError(label + '는 세 개의 유한한 수여야 합니다.');
    return flat.slice();
  }
  function cameraInput(value, name) {
    if (!value || typeof value !== 'object') throw new TypeError(name + ' 내부 파라미터가 없습니다.');
    const owns = key => Object.prototype.hasOwnProperty.call(value,key);
    if (owns('model') && !['pinhole', 'brown5', 'brown', 'opencv'].includes(value.model)) throw new TypeError('Brown 핀홀 모델만 지원합니다. fisheye 모델로 해석하지 않습니다.');
    const primary = owns('camera_matrix') ? matrix3(value.camera_matrix,name+' camera_matrix') : null;
    const alias = owns('K') ? matrix3(value.K,name+' K') : null;
    if (primary && alias && JSON.stringify(primary) !== JSON.stringify(alias)) throw new TypeError(name + ' camera_matrix와 K가 서로 다릅니다.');
    const k = primary || alias;
    if (!k) throw new TypeError(name+' K가 없습니다.');
    if (Math.abs(k[0][1]) > 1e-12 || Math.abs(k[1][0]) > 1e-12 || Math.abs(k[2][0]) > 1e-12 || Math.abs(k[2][1]) > 1e-12 || Math.abs(k[2][2] - 1) > 1e-12) throw new TypeError('지원 K 형식은 [[fx,0,cx],[0,fy,cy],[0,0,1]]입니다. skew를 무시하지 않습니다.');
    const normalizeD = raw => {
      let d = raw === null ? [] : raw;
      if (Array.isArray(d) && d.length === 1 && Array.isArray(d[0])) d = d[0];
      if (Array.isArray(d) && [4,5].includes(d.length) && d.every(x=>Array.isArray(x)&&x.length===1)) d=d.map(x=>x[0]);
      return G.distortion5(d);
    };
    const dPrimary = owns('distortion_coefficients') ? normalizeD(value.distortion_coefficients) : null;
    const dAlias = owns('D') ? normalizeD(value.D) : null;
    if (dPrimary && dAlias && JSON.stringify(dPrimary) !== JSON.stringify(dAlias)) throw new TypeError(name+' D와 distortion_coefficients가 서로 다릅니다.');
    const d = dPrimary || dAlias || [0,0,0,0,0];
    return M.validateIntrinsics({ fx: k[0][0], fy: k[1][1], cx: k[0][2], cy: k[1][2], width: value.width, height: value.height, distortion: d }, name);
  }
  function currentCalibration(config, target = 'scene') {
    if (target === 'reconstruction' && config.calibration) return M.clone(config.calibration);
    const left = M.camera(config.left), right = M.camera(config.right), leftFromWorld = G.transpose(left.A);
    return { leftK: left.K, rightK: right.K, R: G.mm(leftFromWorld, right.A), C: G.mv(leftFromWorld, V.sub(right.C, left.C)) };
  }
  function parse(text, options, fallback) {
    const data = typeof text === 'string' ? JSON.parse(text) : M.clone(text);
    if (!data || typeof data !== 'object' || !['opencv', 'right_in_left'].includes(options.convention) || !['m', 'mm'].includes(options.units)) throw new TypeError('파라미터 형식·규약·단위를 확인하세요.');
    if (Object.prototype.hasOwnProperty.call(data,'convention') && data.convention !== options.convention) throw new TypeError('문서의 convention과 선택한 R 규약이 다릅니다.');
    if (Object.prototype.hasOwnProperty.call(data,'translation_units') && data.translation_units !== options.units) throw new TypeError('문서의 translation_units와 선택한 단위가 다릅니다.');
    const hasIntrinsics = data.left !== undefined || data.right !== undefined;
    if (!hasIntrinsics && !fallback) throw new TypeError('현재 K가 없어 외부 파라미터만 적용할 수 없습니다.');
    const leftK = hasIntrinsics ? cameraInput(data.left, 'left') : fallback.leftK, rightK = hasIntrinsics ? cameraInput(data.right, 'right') : fallback.rightK;
    let R, C, hasExtrinsics = true, source = 'direct';
    const profile = data.extrinsics;
    if (profile != null && (typeof profile !== 'object' || Array.isArray(profile))) throw new TypeError('extrinsics는 R/T를 포함한 객체여야 합니다.');
    if (profile) {
      if (['R','T','C'].some(key => Object.prototype.hasOwnProperty.call(data,key))) throw new TypeError('extrinsics와 최상위 R/T/C를 동시에 입력할 수 없습니다.');
      if (options.convention !== 'opencv' || options.units !== 'm') throw new TypeError('Workstation extrinsics의 rotation_left_to_right / translation_left_to_right_m는 OpenCV 규약과 m 단위입니다.');
      if (profile.frame_contract !== undefined && profile.frame_contract !== WORKSTATION_FRAME) throw new TypeError('지원하지 않는 extrinsics 좌표 계약입니다. Workstation optical RDF OpenCV 계약을 사용하세요.');
      const leftToRight = M.validateRotation(matrix3(profile.rotation_left_to_right, 'rotation_left_to_right'));
      const t = vector3(profile.translation_left_to_right_m, 'translation_left_to_right_m');
      R = G.transpose(leftToRight); C = V.scale(G.mv(R, t), -1); source = hasIntrinsics ? 'Workstation intrinsics JSON' : 'Workstation stereo extrinsics JSON';
    } else if (!Object.prototype.hasOwnProperty.call(data, 'R') && !Object.prototype.hasOwnProperty.call(data, 'T') && !Object.prototype.hasOwnProperty.call(data, 'C')) {
      if (!hasIntrinsics) throw new TypeError('내부 또는 외부 파라미터를 입력하세요.');
      if (!fallback) throw new TypeError('외부 파라미터가 없고 유지할 현재 R/C도 없습니다.');
      R = fallback.R; C = fallback.C; hasExtrinsics = false; source = 'intrinsics only; current relative pose retained';
    } else {
      const r = M.validateRotation(matrix3(data.R, 'R'));
      const scale = options.units === 'mm' ? 0.001 : 1;
      if (options.convention === 'opencv') {
        if (data.C !== undefined) throw new TypeError('OpenCV 규약에서는 T를 입력하세요. C와 T를 혼용할 수 없습니다.');
        const t = V.scale(vector3(data.T, 'T'), scale); R = G.transpose(r); C = V.scale(G.mv(R, t), -1);
      } else {
        if (data.T !== undefined) throw new TypeError('오른쪽→왼쪽 규약에서는 C를 입력하세요. T와 C를 혼용할 수 없습니다.');
        R = r; C = V.scale(vector3(data.C, 'C'), scale);
      }
    }
    const normalized = M.validateCalibration({ leftK, rightK, R, C });
    return { ...normalized, hasIntrinsics, hasExtrinsics, source };
  }
  function cameraJSON(k) {
    return { width: k.width, height: k.height, camera_matrix: [[k.fx, 0, k.cx], [0, k.fy, k.cy], [0, 0, 1]], distortion_coefficients: (k.distortion || [0, 0, 0, 0, 0]).slice() };
  }
  function serialize(calibration, options) {
    if (!['opencv', 'right_in_left'].includes(options.convention) || !['m', 'mm'].includes(options.units)) throw new TypeError('지원하는 R 규약과 m/mm 단위를 선택하세요.');
    const c = M.validateCalibration(calibration), scale = options.units === 'mm' ? 1000 : 1;
    const out = { convention: options.convention, translation_units: options.units, left: cameraJSON(c.leftK), right: cameraJSON(c.rightK) };
    if (options.convention === 'opencv') { out.R = G.transpose(c.R); out.T = V.scale(G.mv(out.R, c.C), -scale); }
    else { out.R = c.R; out.C = V.scale(c.C, scale); }
    return JSON.stringify(out, null, 2).replace(/\[\s*[-+0-9eE.,\s]+\]/g, text => JSON.stringify(JSON.parse(text))) + '\n';
  }
  function anglesFromRotation(rotation) {
    const r = M.validateRotation(rotation), pitch = Math.asin(Math.max(-1, Math.min(1, -r[1][2]))), cosine = Math.cos(pitch);
    const yaw = Math.abs(cosine) > 1e-8 ? Math.atan2(r[0][2], r[2][2]) : Math.atan2(-r[2][0], r[0][0]);
    const roll = Math.abs(cosine) > 1e-8 ? Math.atan2(r[1][0], r[1][1]) : 0;
    return [yaw, pitch, roll].map(angle => angle * 180 / Math.PI);
  }
  function assignK(camera, k) {
    return { ...camera, focal: k.fx, fy: k.fy, cx: k.cx, cy: k.cy, width: k.width, height: k.height, distortion: k.distortion.slice() };
  }
  function apply(config, calibration, target) {
    const next = M.clone(config), c = M.validateCalibration(calibration);
    if (target === 'scene') {
      const left = M.camera(config.left);
      next.left = assignK(next.left, c.leftK); next.right = assignK(next.right, c.rightK);
      if (calibration.hasExtrinsics !== false) {
        next.right.position = V.add(left.C, G.mv(left.A, c.C)); next.right.angles = anglesFromRotation(G.mm(left.A, c.R));
      }
      next.calibration = null;
    } else if (target === 'reconstruction') next.calibration = c;
    else throw new TypeError('적용 대상을 선택하세요.');
    next.errors.yawDeg = next.errors.baselinePct = next.errors.focalPct = 0;
    return M.validateConfig(next);
  }
  function inspectDocument(text) {
    const data = JSON.parse(text);
    return data.extrinsics ? { convention: 'opencv', units: 'm' }
      : { convention: data.convention || null, units: data.translation_units || null };
  }
  const api = { cameraInput, currentCalibration, parse, serialize, apply, anglesFromRotation, inspectDocument };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else global.TriangulationCalibrationIO = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
