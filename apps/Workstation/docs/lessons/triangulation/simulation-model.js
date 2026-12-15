(function (global) {
  'use strict';
  const G = typeof module !== 'undefined' && module.exports ? require('./lesson.js') : global.GeneralTriangulation;
  const { V, mv, mm, transpose, rx, ry, rz } = G;
  const clone = (value) => JSON.parse(JSON.stringify(value));
  const WIDTH = 640, HEIGHT = 480, DT = 1 / 30, MAX_INDEX = 1000000000;
  const DEFAULT = {
    schemaVersion: 1,
    left: { position: [0, 0, 0], angles: [0, 0, 0], focal: 900 },
    right: { position: [2, 0, 0], angles: [-Math.atan2(0.6, 0.8) * 180 / Math.PI, 0, 0], focal: 430 },
    target: { position: [1, 2, 10], motion: 'orbit', amplitude: 0.7, period: 8 },
    errors: { sigma: 0, delayMs: 0, yawDeg: 0, baselinePct: 0, focalPct: 0 },
    seed: 20261104,
  };
  const LIMITS = Object.freeze({
    cameraPosition: [-20, 40], targetPosition: [-20, 100],
    angle: [-180, 180], pitch: [-90, 90], focal: [1, 1000000], imageSize: [16, 8192], principal: [-16384, 16384],
    amplitude: [0, 10], period: [1, 60], sigma: [0, 5], delayMs: [0, 500],
    yawDeg: [-5, 5], baselinePct: [-20, 20], focalPct: [-15, 15],
  });
  function number(value, bounds, name) {
    if (!Number.isFinite(value) || value < bounds[0] || value > bounds[1]) throw new RangeError(`${name}: ${bounds[0]}–${bounds[1]} 범위의 숫자가 필요합니다.`);
    return value;
  }
  function validateIntrinsics(value, name = 'K') {
    if (!value || typeof value !== 'object') throw new TypeError(name + ' 내부 파라미터가 없습니다.');
    const k = { fx: value.fx, fy: value.fy, cx: value.cx, cy: value.cy, width: value.width, height: value.height,
      distortion: G.distortion5(value.distortion ?? value.distortion_coefficients ?? []) };
    number(k.fx, LIMITS.focal, name + ' fx'); number(k.fy, LIMITS.focal, name + ' fy');
    number(k.cx, LIMITS.principal, name + ' cx'); number(k.cy, LIMITS.principal, name + ' cy');
    for (const key of ['width', 'height']) { number(k[key], LIMITS.imageSize, name + ' ' + key); if (!Number.isInteger(k[key])) throw new TypeError(name + ' 영상 크기는 정수여야 합니다.'); }
    k.distortion.forEach(v => number(v, [-10, 10], name + ' D'));
    return k;
  }
  function validateRotation(rotation) {
    if (!Array.isArray(rotation) || rotation.length !== 3 || rotation.some(row => !Array.isArray(row) || row.length !== 3 || !row.every(Number.isFinite))) throw new TypeError('R은 유한한 숫자의 3×3 행렬이어야 합니다.');
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) if (Math.abs(V.dot(rotation[i], rotation[j]) - (i === j ? 1 : 0)) > 1e-6) throw new TypeError('R이 직교 회전행렬이 아닙니다 (허용오차 1e-6).');
    if (Math.abs(V.dot(rotation[0], V.cross(rotation[1], rotation[2])) - 1) > 1e-6) throw new TypeError('R의 determinant는 +1이어야 합니다.');
    return rotation.map(row => row.slice());
  }
  function validateCalibration(value) {
    if (!value || !Array.isArray(value.C) || value.C.length !== 3) throw new TypeError('C는 오른쪽 광학 중심의 세 성분이어야 합니다.');
    value.C.forEach(v => number(v, [-1000000, 1000000], 'C (m)'));
    return { leftK: validateIntrinsics(value.leftK, 'K_L'), rightK: validateIntrinsics(value.rightK, 'K_R'), R: validateRotation(value.R), C: value.C.slice() };
  }
  function validateConfig(value) {
    if (!value || value.schemaVersion !== 1) throw new TypeError('지원하는 설정 버전은 1입니다.');
    const out = clone(value);
    for (const key of ['left', 'right']) {
      const camera = out[key];
      if (!camera || !Array.isArray(camera.position) || camera.position.length !== 3 || !Array.isArray(camera.angles) || camera.angles.length !== 3) throw new TypeError('카메라 위치·회전은 세 성분이어야 합니다.');
      camera.position.forEach((v) => number(v, LIMITS.cameraPosition, key + ' 위치'));
      camera.angles.forEach((v, i) => number(v, i === 1 ? LIMITS.pitch : LIMITS.angle, key + ' 회전'));
      number(camera.focal, LIMITS.focal, key + ' 초점거리');
      const k = validateIntrinsics({ fx: camera.focal, fy: camera.fy ?? camera.focal, cx: camera.cx ?? (camera.width ?? WIDTH) / 2, cy: camera.cy ?? (camera.height ?? HEIGHT) / 2,
        width: camera.width ?? WIDTH, height: camera.height ?? HEIGHT, distortion: camera.distortion ?? [] }, key);
      Object.assign(camera, { fy: k.fy, cx: k.cx, cy: k.cy, width: k.width, height: k.height, distortion: k.distortion });
    }
    const target = out.target;
    if (!target || !Array.isArray(target.position) || target.position.length !== 3) throw new TypeError('표적 위치는 세 성분이어야 합니다.');
    target.position.forEach((v) => number(v, LIMITS.targetPosition, '표적 위치'));
    if (!['static', 'line', 'orbit'].includes(target.motion)) throw new TypeError('알 수 없는 표적 궤적입니다.');
    number(target.amplitude, LIMITS.amplitude, '이동 크기'); number(target.period, LIMITS.period, '주기');
    if (!out.errors) throw new TypeError('오차 설정이 없습니다.');
    for (const key of ['sigma', 'delayMs', 'yawDeg', 'baselinePct', 'focalPct']) number(out.errors[key], LIMITS[key], key);
    if (!Number.isInteger(out.seed) || out.seed < 0 || out.seed > 4294967295) throw new RangeError('seed는 0–4294967295의 정수여야 합니다.');
    out.calibration = out.calibration == null ? null : validateCalibration(out.calibration);
    if (out.calibration) for (const side of ['left', 'right']) {
      if (out.calibration[side+'K'].width !== out[side].width || out.calibration[side+'K'].height !== out[side].height) throw new TypeError('복원용 '+side+' K의 영상 크기가 현재 원본 영상과 다릅니다. 장면에 적용하거나 해상도를 먼저 맞추세요.');
    }
    return out;
  }
  function camera(config) {
    return { C: config.position.slice(), A: mm(mm(ry(config.angles[0]), rx(config.angles[1])), rz(config.angles[2])),
      K: { fx: config.focal, fy: config.fy ?? config.focal, cx: config.cx ?? (config.width ?? WIDTH)/2, cy: config.cy ?? (config.height ?? HEIGHT)/2,
        width: config.width ?? WIDTH, height: config.height ?? HEIGHT, distortion: G.distortion5(config.distortion ?? []) } };
  }
  function targetAt(config, time) {
    const base = config.position;
    if (config.motion === 'static') return base.slice();
    const w = 2 * Math.PI / config.period, a = config.amplitude;
    if (config.motion === 'line') return V.add(base, [a * Math.sin(w * time), 0, 0]);
    return V.add(base, [a * Math.sin(w * time), a * 0.35 * Math.sin(2 * w * time), a * 0.6 * (Math.cos(w * time) - 1)]);
  }
  function project(worldPoint, pose) {
    const local = mv(transpose(pose.A), V.sub(worldPoint, pose.C));
    if (!local.every(Number.isFinite) || Math.abs(local[2]) < 1e-10) return { local, pixel: null, visible: false, reason: 'projection_undefined' };
    const normalized = G.distortNormalized([local[0] / local[2], local[1] / local[2]], pose.K.distortion ?? []);
    const pixel = [pose.K.fx * normalized[0] + pose.K.cx, pose.K.fy * normalized[1] + pose.K.cy];
    if (!pixel.every(Number.isFinite)) return { local, pixel: null, visible: false, reason: 'projection_undefined' };
    const inside = inFrame(pixel, pose.K);
    const reason = local[2] <= 0 ? 'behind_camera' : !inside ? 'outside_image' : 'visible';
    return { local, pixel, visible: reason === 'visible', reason };
  }
  function inFrame(pixel, K) {
    return Array.isArray(pixel) && pixel.length === 2 && pixel.every(Number.isFinite) && pixel[0] >= 0 && pixel[0] < K.width && pixel[1] >= 0 && pixel[1] < K.height;
  }
  function validManual(manual, leftK, rightK) {
    return manual && typeof manual === 'object' && ['left', 'right'].every((key) => Object.prototype.hasOwnProperty.call(manual, key) && (manual[key] === null || inFrame(manual[key], key === 'left' ? leftK : rightK)));
  }
  function rng(seed) {
    let value = seed >>> 0;
    return () => { value = (value + 0x6D2B79F5) >>> 0; let t = Math.imul(value ^ value >>> 15, value | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  }
  function normals(seed, count) {
    const next = rng(seed), values = [];
    while (values.length < count) {
      const radius = Math.sqrt(-2 * Math.log(Math.max(next(), Number.EPSILON))), angle = 2 * Math.PI * next();
      values.push(radius * Math.cos(angle), radius * Math.sin(angle));
    }
    return values.slice(0, count);
  }
  function noiseFor(seed, index) {
    return normals((seed ^ Math.imul((index + 1) >>> 0, 0x9E3779B9)) >>> 0, 4);
  }
  function makeObservation(config, time, index, manual = null, noiseOverride = null) {
    const left = camera(config.left), right = camera(config.right);
    const leftTime = time, rightTime = time - config.errors.delayMs / 1000;
    const truthLeft = targetAt(config.target, leftTime), truthRight = targetAt(config.target, rightTime);
    const projections = { left: project(truthLeft, left), right: project(truthRight, right) };
    if (manual && !validManual(manual, left.K, right.K)) throw new TypeError('수동 픽셀 좌표가 잘못되었습니다.');
    const noise = noiseOverride || noiseFor(config.seed, index), sigma = config.errors.sigma;
    const samples = {};
    for (const [name, offset] of [['left', 0], ['right', 2]]) {
      const projection = projections[name], pose = name === 'left' ? left : right;
      const pixel = manual ? manual[name] === null ? null : manual[name].slice() : projection.pixel ? [projection.pixel[0] + sigma * noise[offset], projection.pixel[1] + sigma * noise[offset + 1]] : null;
      const available = manual ? inFrame(pixel, pose.K) : projection.visible && inFrame(pixel, pose.K);
      samples[name] = { ...projection, ideal: projection.pixel, pixel, available,
        reason: manual ? available ? 'manual' : 'manual_not_selected' : projection.visible && !available ? 'noisy_pixel_outside' : projection.reason,
        time: name === 'left' ? leftTime : rightTime };
    }
    return { id: index, time, left, right, truthLeft, truthRight, samples, mode: manual ? 'manual' : 'automatic' };
  }
  function restorationGeometry(config, observation) {
    const leftFromWorld = transpose(observation.left.A);
    const trueR = mm(leftFromWorld, observation.right.A);
    const trueC = mv(leftFromWorld, V.sub(observation.right.C, observation.left.C));
    const base = config.calibration || { leftK: observation.left.K, rightK: observation.right.K, R: trueR, C: trueC };
    return {
      leftK: clone(base.leftK),
      rightK: { ...clone(base.rightK), fx: base.rightK.fx * (1 + config.errors.focalPct / 100), fy: base.rightK.fy * (1 + config.errors.focalPct / 100) },
      R: mm(base.R, ry(config.errors.yawDeg)), C: V.scale(base.C, 1 + config.errors.baselinePct / 100),
    };
  }
  function restorationInput(config, observation) {
    return { leftPixel: observation.samples.left.pixel.slice(), rightPixel: observation.samples.right.pixel.slice(), ...restorationGeometry(config, observation) };
  }
  function solveObservation(config, observation) {
    const geometry = restorationGeometry(config, observation);
    const toWorld = point => V.add(observation.left.C, mv(observation.left.A, point));
    const assumedLeft = { C: observation.left.C.slice(), A: clone(observation.left.A), K: geometry.leftK };
    const assumedRight = { C: toWorld(geometry.C), A: mm(observation.left.A, geometry.R), K: geometry.rightK };
    const available = observation.samples.left.available && observation.samples.right.available;
    if (!available) return { observation, solverInput: null, inverse: null, assumedLeft, assumedRight, pointWorld: null, qLWorld: null, qRWorld: null, error: null, gap: null, status: 'missing_observation' };
    const input = restorationInput(config, observation);
    let inverse;
    try { inverse = G.calculate(input); } catch (error) {
      if (error.code !== 'UNDISTORTION_FAILED') throw error;
      return { observation, solverInput: input, inverse: null, assumedLeft, assumedRight, pointWorld: null, qLWorld: null, qRWorld: null, error: null, gap: null, status: 'undistortion_failed', diagnostic: error.message };
    }
    if (!inverse.point) return { observation, solverInput: input, inverse, assumedLeft, assumedRight, pointWorld: null, qLWorld: null, qRWorld: null, error: null, gap: null, status: inverse.status };
    const pointWorld = toWorld(inverse.point), qLWorld = toWorld(inverse.qL), qRWorld = toWorld(inverse.qR);
    const residuals = [project(pointWorld, assumedLeft), project(pointWorld, assumedRight)];
    const reprojection = residuals.every((r) => r.pixel && r.local[2] > 0)
      ? Math.sqrt((V.dot(V.sub(residuals[0].pixel, input.leftPixel), V.sub(residuals[0].pixel, input.leftPixel)) + V.dot(V.sub(residuals[1].pixel, input.rightPixel), V.sub(residuals[1].pixel, input.rightPixel))) / 2) : null;
    return { observation, solverInput: input, inverse, assumedLeft, assumedRight, pointWorld, qLWorld, qRWorld,
      error: V.norm(V.sub(pointWorld, observation.truthLeft)), gap: inverse.gap, reprojection, status: inverse.status };
  }
  const simulate = (config, time = 0, index = 0, manual = null) => solveObservation(config, makeObservation(config, time, index, manual));
  function lookAt(config, name, point) {
    const out = clone(config), delta = V.sub(point, out[name].position);
    if (V.norm(delta) < 1e-8) throw new RangeError('카메라와 표적이 같은 위치입니다.');
    out[name].angles[0] = Math.atan2(delta[0], delta[2]) * 180 / Math.PI;
    out[name].angles[1] = Math.atan2(-delta[1], Math.hypot(delta[0], delta[2])) * 180 / Math.PI;
    return out;
  }
  function preset(name) {
    let config = clone(DEFAULT), manual = null;
    if (name === 'spatial') {
      config.left = { position: [-1, 0.4, 0.6], angles: [8, -5, 4], focal: 500 };
      config.right = { position: [2, -0.5, 0.2], angles: [-12, -8, -6], focal: 500 };
    } else if (name === 'noisy') { config.errors.sigma = 1; config.errors.delayMs = 120; }
    else if (name === 'biased') { config.errors.yawDeg = 0.5; config.errors.baselinePct = 3; config.errors.focalPct = 2; }
    else if (name === 'far') {
      config.target.position = [1, 1, 60]; config.target.amplitude = 2; config.errors.sigma = 1;
      config.right.position = [1, 0, 0]; config.left.focal = config.right.focal = 900;
      config = lookAt(lookAt(config, 'left', config.target.position), 'right', config.target.position);
    } else if (name === 'outside') { config.target.position = [12, 0, 5]; config.left.angles = config.right.angles = [0, 0, 0]; }
    else if (name === 'parallel') { manual = { left: [140, 240], right: [525.6521739130435, 240] }; }
    else if (name !== 'basic') throw new TypeError('알 수 없는 시나리오입니다.');
    return { config: validateConfig(config), manual };
  }
  function monteCarlo(config, time, index, count = 200, manual = null) {
    if (manual) throw new TypeError('수동 대응점 모드에서는 자동 관측 분포 실험을 실행하지 않습니다.');
    if (!Number.isInteger(count) || count < 10 || count > 500) throw new RangeError('반복 횟수는 10–500입니다.');
    const points = [], errors = [], gaps = [], failures = {};
    // A separate batch stream avoids sharing live samples or sliding overlapping batches.
    const batchNoise = normals((config.seed ^ Math.imul(index + 1, 0x85EBCA6B) ^ 0xA5F1523D) >>> 0, count * 4);
    for (let i = 0; i < count; i++) {
      const sample = solveObservation(config, makeObservation(config, time, index, null, batchNoise.slice(i * 4, i * 4 + 4)));
      if (sample.pointWorld && sample.status === 'forward') { points.push(sample.pointWorld); errors.push(sample.error); gaps.push(sample.gap); }
      else failures[sample.status] = (failures[sample.status] || 0) + 1;
    }
    const sorted = errors.slice().sort((a, b) => a - b), n = points.length;
    return { count, valid: n, failed: count - n, failures, points, time, index, seed: config.seed,
      rms: n ? Math.sqrt(errors.reduce((sum, e) => sum + e * e, 0) / n) : null,
      p95: n ? sorted[Math.max(0, Math.ceil(n * 0.95) - 1)] : null,
      mean: n ? V.scale(points.reduce((sum, p) => V.add(sum, p), [0, 0, 0]), 1 / n) : null,
      meanGap: n ? gaps.reduce((s, e) => s + e, 0) / n : null };
  }
  function exportDocument(state) {
    return { format: 'sasl-triangulation-simulator', version: 1, config: clone(state.config), time: state.time, index: state.index,
      manual: state.manual ? clone(state.manual) : null, view: state.view ? clone(state.view) : null };
  }
  function importDocument(text) {
    const value = JSON.parse(text);
    if (!value || value.format !== 'sasl-triangulation-simulator' || value.version !== 1) throw new TypeError('삼각측량 시뮬레이터 설정 파일이 아닙니다.');
    for (const key of ['config', 'time', 'index', 'manual', 'view']) if (!Object.prototype.hasOwnProperty.call(value, key)) throw new TypeError('필수 저장 필드가 없습니다: ' + key);
    const config = validateConfig(value.config);
    number(value.time, [0, 86400], '시각');
    if (!Number.isInteger(value.index) || value.index < 0 || value.index > MAX_INDEX) throw new RangeError('관측 번호가 잘못되었습니다.');
    let manual = null;
    if (value.manual !== null) {
      if (!validManual(value.manual, camera(config.left).K, camera(config.right).K)) throw new TypeError('수동 픽셀 좌표가 영상 범위 밖입니다.');
      manual = { left: value.manual.left === null ? null : value.manual.left.slice(), right: value.manual.right === null ? null : value.manual.right.slice() };
    }
    let view = null;
    if (value.view) {
      const v = value.view;
      if (!Array.isArray(v.center) || v.center.length !== 3 || !v.center.every(Number.isFinite)) throw new TypeError('시점 중심이 잘못되었습니다.');
      number(v.yaw, [-3600, 3600], '시점 회전'); number(v.elevation, [-85, 85], '시점 높이'); number(v.distance, [1, 400], '시점 거리');
      view = { center: v.center.slice(), yaw: v.yaw, elevation: v.elevation, distance: v.distance };
    }
    return { config, time: value.time, index: value.index, manual, view };
  }
  function historyRow(sample) {
    const o = sample.observation;
    return { id: o.id, time_s: o.time, right_time_s: o.samples.right.time, mode: o.mode, status: sample.status,
      truth_W_m: o.truthLeft.slice(), estimate_W_m: sample.pointWorld ? sample.pointWorld.slice() : null,
      left_pixel_px: o.samples.left.pixel, right_pixel_px: o.samples.right.pixel, error_m: sample.error, gap_m: sample.gap,
      angle_deg: sample.inverse ? sample.inverse.angle : null, reprojection_px: sample.reprojection === undefined ? null : sample.reprojection };
  }
  function csv(rows) {
    const header = ['observation_id', 'time_s', 'right_time_s', 'mode', 'status', 'truth_W_R_m', 'truth_W_D_m', 'truth_W_F_m', 'estimate_W_R_m', 'estimate_W_D_m', 'estimate_W_F_m', 'left_u_px', 'left_v_px', 'right_u_px', 'right_v_px', 'error_to_left_time_truth_m', 'gap_m', 'ray_angle_deg', 'reprojection_rms_px'];
    const scalar = (v) => v === null || v === undefined || typeof v === 'number' && !Number.isFinite(v) ? '' : typeof v === 'string' ? '"' + v.replaceAll('"', '""') + '"' : String(v);
    return [header.join(','), ...rows.map((r) => [r.id, r.time_s, r.right_time_s, r.mode, r.status, ...r.truth_W_m, ...(r.estimate_W_m || [null, null, null]), ...(r.left_pixel_px || [null, null]), ...(r.right_pixel_px || [null, null]), r.error_m, r.gap_m, r.angle_deg, r.reprojection_px].map(scalar).join(','))].join('\n') + '\n';
  }
  const api = Object.freeze({ G, V, WIDTH, HEIGHT, DT, MAX_INDEX, LIMITS, clone, validateIntrinsics, validateRotation, validateCalibration, validateConfig, camera, targetAt, project, inFrame, noiseFor,
    makeObservation, restorationGeometry, restorationInput, solveObservation, simulate, lookAt, preset, monteCarlo, exportDocument, importDocument, historyRow, csv, defaultConfig: () => validateConfig(clone(DEFAULT)) });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else global.TriangulationSimulatorModel = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
