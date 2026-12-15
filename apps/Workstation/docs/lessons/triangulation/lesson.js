(function (global) {
  'use strict';
  const V = {
    add: (a, b) => a.map((x, i) => x + b[i]),
    sub: (a, b) => a.map((x, i) => x - b[i]),
    scale: (a, s) => a.map((x) => x * s),
    dot: (a, b) => a.reduce((sum, x, i) => sum + x * b[i], 0),
    cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  };
  V.norm = (a) => Math.sqrt(V.dot(a, a));
  V.unit = (a) => { const n = V.norm(a); if (!Number.isFinite(n) || n <= 0) throw new RangeError('Undefined unit direction.'); return V.scale(a, 1 / n); };
  const mv = (R, p) => R.map((row) => V.dot(row, p));
  const transpose = (R) => R[0].map((_, i) => R.map((row) => row[i]));
  const mm = (A, B) => A.map((row) => transpose(B).map((column) => V.dot(row, column)));
  const rad = (d) => d * Math.PI / 180;
  const rx = (d) => { const c = Math.cos(rad(d)), s = Math.sin(rad(d)); return [[1, 0, 0], [0, c, -s], [0, s, c]]; };
  const ry = (d) => { const c = Math.cos(rad(d)), s = Math.sin(rad(d)); return [[c, 0, s], [0, 1, 0], [-s, 0, c]]; };
  const rz = (d) => { const c = Math.cos(rad(d)), s = Math.sin(rad(d)); return [[c, -s, 0], [s, c, 0], [0, 0, 1]]; };
  const LEFT_K = Object.freeze({ fx: 900, fy: 900, cx: 320, cy: 240, width: 640, height: 480 });
  const RIGHT_K = Object.freeze({ fx: 430, fy: 430, cx: 320, cy: 240, width: 640, height: 480 });
  const TRUTH = Object.freeze([1, 2, 10]);
  const BASE_R = Object.freeze([[0.8, 0, -0.6], [0, 1, 0], [0.6, 0, 0.8]]);
  const DEFAULTS = Object.freeze({ preset: 'basic', turn: 0, roll: 0, noise: 0 });

  function distortion5(values = []) {
    if (!Array.isArray(values) || ![0, 4, 5].includes(values.length) || !values.every(Number.isFinite)) throw new TypeError('왜곡 계수는 0, 4 또는 5개의 유한한 수여야 합니다. D8 이상은 지원하지 않습니다.');
    return values.length ? values.concat(Array(5 - values.length).fill(0)) : [0, 0, 0, 0, 0];
  }
  function distortNormalized(point, coefficients = []) {
    const [x, y] = point, [k1, k2, p1, p2, k3] = distortion5(coefficients);
    const r2 = x * x + y * y, radial = 1 + k1 * r2 + k2 * r2 * r2 + k3 * r2 * r2 * r2;
    return [x * radial + 2 * p1 * x * y + p2 * (r2 + 2 * x * x), y * radial + p1 * (r2 + 2 * y * y) + 2 * p2 * x * y];
  }
  function undistortNormalized(point, coefficients = []) {
    const d = distortion5(coefficients);
    if (d.every(value => Math.abs(value) <= 1e-15)) return point.slice();
    const [xd, yd] = point, [k1, k2, p1, p2, k3] = d;
    let x = xd, y = yd;
    for (let iteration = 0; iteration < 30; iteration++) {
      const projected = distortNormalized([x, y], d), ex = projected[0] - xd, ey = projected[1] - yd;
      const residual = Math.hypot(ex, ey);
      if (residual < 1e-12) return [x, y];
      const r2 = x * x + y * y, radial = 1 + k1 * r2 + k2 * r2 ** 2 + k3 * r2 ** 3;
      const slope = k1 + 2 * k2 * r2 + 3 * k3 * r2 ** 2, dx = 2 * x * slope, dy = 2 * y * slope;
      const a = radial + x * dx + 2 * p1 * y + 6 * p2 * x, b = x * dy + 2 * p1 * x + 2 * p2 * y;
      const c = y * dx + 2 * p1 * x + 2 * p2 * y, e = radial + y * dy + 6 * p1 * y + 2 * p2 * x;
      const determinant = a * e - b * c;
      if (!Number.isFinite(determinant) || determinant <= 1e-14) break;
      const sx = (e * ex - b * ey) / determinant, sy = (-c * ex + a * ey) / determinant;
      let accepted = false;
      for (let factor = 1; factor >= 1 / 128; factor /= 2) {
        const nextX = x - factor * sx, nextY = y - factor * sy, next = distortNormalized([nextX, nextY], d);
        if (Math.hypot(next[0] - xd, next[1] - yd) < residual) { x = nextX; y = nextY; accepted = true; break; }
      }
      if (!accepted) break;
    }
    const error = new RangeError('왜곡 역보정이 수렴하지 않았습니다. D와 영상 좌표를 확인하세요.'); error.code = 'UNDISTORTION_FAILED'; throw error;
  }
  function ray(pixel, K) {
    if (![...pixel, K.fx, K.fy, K.cx, K.cy].every(Number.isFinite) || K.fx <= 0 || K.fy <= 0) throw new TypeError('Invalid pinhole input.');
    const normalized = undistortNormalized([(pixel[0] - K.cx) / K.fx, (pixel[1] - K.cy) / K.fy], K.distortion ?? K.distortion_coefficients ?? []);
    return V.unit([normalized[0], normalized[1], 1]);
  }

  // Port of the inspected closest-line kernel, not the rectified disparity formula.
  // Inputs are raw/distorted pixels, separate K/D, R_left_from_right and C_right_in_left.
  function calculate(input) {
    const { leftPixel, rightPixel, leftK, rightK, R, C } = input;
    if (C.length !== 3 || !C.every(Number.isFinite) || R.length !== 3 || R.some((r) => r.length !== 3 || !r.every(Number.isFinite))) throw new TypeError('Invalid relative pose.');
    const a = ray(leftPixel, leftK);
    const rightLocal = ray(rightPixel, rightK);
    const b = V.unit(mv(R, rightLocal));
    const baseline = V.norm(C);
    const cross = V.cross(a, b);
    const crossNorm = V.norm(cross);
    const k = Math.max(-1, Math.min(1, V.dot(a, b)));
    const common = { leftPixel, rightPixel, leftK, rightK, R, C, a, rightLocal, b, baseline, k, crossNorm };
    if (baseline <= 0) return { ...common, status: 'zero_baseline', point: null, gap: null, range: null };
    if (crossNorm <= 1e-15) return { ...common, status: 'rank_deficient', point: null, gap: null, range: null };
    const w = V.scale(C, -1), hL = V.dot(a, w), hR = V.dot(b, w);
    const denominator = crossNorm * crossNorm;
    const s = (k * hR - hL) / denominator;
    const t = (hR - k * hL) / denominator;
    const qL = V.scale(a, s), qR = V.add(C, V.scale(b, t));
    const point = V.scale(V.add(qL, qR), 0.5);
    const center = V.scale(C, 0.5);
    const delta = V.sub(point, center);
    let forwardAxis = null, rightAxis = null, downAxis = null, publicPoint = null;
    let publicFrameStatus = 'ok';
    try {
      rightAxis = V.unit(C);
      const forwardMean = V.unit(V.add([0, 0, 1], V.unit(mv(R, [0, 0, 1]))));
      forwardAxis = V.unit(V.sub(forwardMean, V.scale(rightAxis, V.dot(forwardMean, rightAxis))));
      downAxis = V.unit(V.cross(forwardAxis, rightAxis));
      publicPoint = [V.dot(forwardAxis, delta), V.dot(rightAxis, delta), V.dot(downAxis, delta)];
    } catch (error) {
      if (!(error instanceof RangeError)) throw error;
      publicFrameStatus = 'undefined_axes';
    }
    return {
      ...common, status: s > 0 && t > 0 ? 'forward' : 'signed_behind',
      w, hL, hR, denominator, s, t, qL, qR, point,
      gap: V.norm(V.sub(qL, qR)),
      center, forwardAxis, rightAxis, downAxis,
      publicPoint, publicFrameStatus,
      range: V.norm(delta), angle: Math.atan2(crossNorm, k) * 180 / Math.PI,
    };
  }

  function project(local, K) {
    return [K.fx * local[0] / local[2] + K.cx, K.fy * local[1] / local[2] + K.cy];
  }

  // Known P creates synthetic observations. Only the selected six inputs go to calculate().
  function synthetic(state = DEFAULTS) {
    const { preset = 'basic', turn = 0, roll = 0, noise = 0 } = state;
    const spatial = preset === 'spatial';
    const parallel = preset === 'parallel';
    const C = spatial ? [2, -1, 0.5] : [2, 0, 0];
    const base = spatial ? mm(mm(ry(-20), rx(-10)), rz(-12)) : BASE_R;
    const R = parallel ? BASE_R : mm(base, mm(ry(turn), rz(roll)));
    if (parallel) {
      const direction = [-1, 0, 5];
      const leftPixel = project(direction, LEFT_K);
      const rightPixel = project(mv(transpose(R), direction), RIGHT_K);
      return { state, truth: null, projectedRight: rightPixel, leftPixel, rightPixel, leftK: LEFT_K, rightK: RIGHT_K, R, C, visible: true };
    }
    const localRight = mv(transpose(R), V.sub(TRUTH, C));
    const leftPixel = project(TRUTH, LEFT_K);
    const projectedRight = project(localRight, RIGHT_K);
    const rightPixel = [projectedRight[0], projectedRight[1] + noise];
    const inside = (p, K) => p[0] >= 0 && p[0] < K.width && p[1] >= 0 && p[1] < K.height;
    return {
      state, truth: TRUTH, projectedRight, leftPixel, rightPixel, leftK: LEFT_K, rightK: RIGHT_K, R, C,
      visible: localRight[2] > 0 && inside(leftPixel, LEFT_K) && inside(rightPixel, RIGHT_K),
    };
  }

  const inputsFromObservation = ({ leftPixel, rightPixel, leftK, rightK, R, C }) => ({ leftPixel, rightPixel, leftK, rightK, R, C });
  const api = Object.freeze({ calculate, synthetic, inputsFromObservation, distortion5, distortNormalized, undistortNormalized, ray, DEFAULTS, LEFT_K, RIGHT_K, BASE_R, TRUTH, V, mv, mm, transpose, rx, ry, rz });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  if (typeof document === 'undefined') return;
  global.GeneralTriangulation = api;
  // The simulator reuses the pure core without booting the companion lesson UI.
  if (!document.getElementById('lab')) return;
  const $ = (id) => document.getElementById(id);
  const controls = Object.fromEntries(['preset', 'turn', 'roll', 'noise'].map((id) => [id, $(id)]));
  const NS = 'http://www.w3.org/2000/svg';
  let view = 'space';
  let observation, result;
  const fmt = (n, digits = 3) => (Math.abs(n) < 0.5 * 10 ** -digits ? 0 : n).toFixed(digits);
  const vec = (v, digits = 3) => '[' + v.map((n) => fmt(n, digits)).join(', ') + ']';
  const node = (tag, attrs = {}, text) => {
    const e = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([k, v]) => e.setAttribute(k, String(v)));
    if (text !== undefined) e.textContent = text;
    return e;
  };
  function base(svg, width, height, title, desc) {
    svg.replaceChildren(node('title', { id: svg.id + '-title' }, title), node('desc', { id: svg.id + '-desc' }, desc));
    svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
    svg.setAttribute('height', String(height));
  }
  const line = (svg, p, q, cls, extra = {}) => svg.append(node('line', { x1: p[0], y1: p[1], x2: q[0], y2: q[1], class: cls, ...extra }));
  const text = (svg, p, value, extra = {}) => svg.append(node('text', { x: p[0], y: p[1], ...extra }, value));
  function marker(svg, p, kind, cls, size = 5) {
    if (kind === 'square') svg.append(node('rect', { x: p[0] - size, y: p[1] - size, width: size * 2, height: size * 2, class: cls }));
    else if (kind === 'cross') { line(svg, [p[0] - size, p[1] - size], [p[0] + size, p[1] + size], cls); line(svg, [p[0] - size, p[1] + size], [p[0] + size, p[1] - size], cls); }
    else svg.append(node('circle', { cx: p[0], cy: p[1], r: size, class: cls }));
  }
  function rawProject(p) {
    if (view === 'top') return [p[0], -p[2]];
    if (view === 'side') return [p[2], p[1]];
    const azimuth = rad(25), elevation = rad(-35);
    const screenRight = [Math.cos(azimuth), 0, Math.sin(azimuth)];
    const screenDown = [-Math.sin(azimuth) * Math.sin(elevation), Math.cos(elevation), Math.cos(azimuth) * Math.sin(elevation)];
    return [V.dot(screenRight, p), V.dot(screenDown, p)];
  }
  function drawScene() {
    const svg = $('geometry');
    const width = Math.max(250, Math.round(svg.getBoundingClientRect().width)), height = 390;
    const origin = [0, 0, 0], C = observation.C;
    const axes = [[1.2, 0, 0], [0, 1.8, 0], [0, 0, 1.8]];
    const cameraForward = mv(observation.R, [0, 0, 1]);
    const leftEnd = result.point ? V.scale(result.a, result.s * 1.08) : V.scale(result.a, 9);
    const rightEnd = result.point ? V.add(C, V.scale(result.b, result.t * 1.08)) : V.add(C, V.scale(result.b, 9));
    const points = [origin, C, ...axes, leftEnd, rightEnd, V.add(C, V.scale(cameraForward, 1.8))];
    if (result.point) points.push(result.qL, result.qR, result.point);
    if (observation.truth) points.push(observation.truth);
    const projected = points.map(rawProject);
    const xs = projected.map((p) => p[0]), ys = projected.map((p) => p[1]);
    const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
    const scale = Math.min((width - 108) / Math.max(maxX - minX, 1), (height - 98) / Math.max(maxY - minY, 1));
    const midX = (minX + maxX) / 2, midY = (minY + maxY) / 2;
    const xy = (p) => { const q = rawProject(p); return [width / 2 + (q[0] - midX) * scale, height / 2 + (q[1] - midY) * scale]; };
    base(svg, width, height, '공통 왼쪽 RDF 좌표계에서 본 두 카메라와 3차원 시선', result.point
      ? `왼쪽과 오른쪽 시선의 최근접점 중간 P는 ${vec(result.point)} m. gap ${fmt(result.gap, 5)} m. 보기 ${view}.`
      : '두 방향이 평행하여 유일한 유한 위치를 구할 수 없습니다.');
    axes.forEach((p, i) => {
      if (view === 'top' && i === 1 || view === 'side' && i === 0) return;
      line(svg, xy(origin), xy(p), 'world-axis');
      const end = xy(p);
      text(svg, [end[0] + 5, end[1] + (i === 0 ? -10 : 4)], ['X 오른쪽', 'Y 아래', 'Z 앞'][i], { class: 'axis-label' });
    });
    line(svg, xy(origin), xy(C), 'baseline-line');
    line(svg, xy(origin), xy([0, 0, 1.8]), 'optical-axis');
    line(svg, xy(C), xy(V.add(C, V.scale(cameraForward, 1.8))), 'optical-axis');
    line(svg, xy(origin), xy(leftEnd), 'left-ray');
    line(svg, xy(C), xy(rightEnd), 'right-ray');
    marker(svg, xy(origin), 'square', 'camera left-camera', 5);
    marker(svg, xy(C), 'square', 'camera right-camera', 5);
    const pL = xy(origin), pR = xy(C);
    if (Math.hypot(pL[0] - pR[0], pL[1] - pR[1]) < 12) {
      text(svg, [width / 2, Math.min(height - 30, Math.max(pL[1], pR[1]) + 25)], '두 원점 · 이 투영에서 겹침', { 'text-anchor': 'middle', class: 'muted' });
    } else {
      const leftInward = pL[0] < 80;
      const rightInward = pR[0] > width - 90;
      text(svg, [pL[0] + (leftInward ? 8 : -8), pL[1] + 24], 'Cᴸ · 왼쪽', { 'text-anchor': leftInward ? 'start' : 'end', class: 'left-ink' });
      text(svg, [pR[0] + (rightInward ? -8 : 8), pR[1] + 24], 'Cᴿ · 오른쪽', { 'text-anchor': rightInward ? 'end' : 'start', class: 'right-ink' });
    }
    if (observation.truth) marker(svg, xy(observation.truth), 'cross', 'truth-mark', 8);
    if (result.point) {
      marker(svg, xy(result.qL), 'circle', 'ql-mark', 4);
      marker(svg, xy(result.qR), 'square', 'qr-mark', 4);
      line(svg, xy(result.qL), xy(result.qR), 'gap-line');
      marker(svg, xy(result.point), 'circle', 'point', 5);
      const p = xy(result.point);
      text(svg, [p[0] + 10, p[1] - 12], '추정 P', { class: 'point-ink' });
    } else text(svg, [width / 2, 58], '평행 시선 · 위치 미정', { 'text-anchor': 'middle', class: 'point-ink' });
    text(svg, [width - 6, height - 8], view === 'space' ? '3D 정사영 · 길이 단위 m' : view === 'top' ? '위에서: X–Z 투영 (Y 생략)' : '옆에서: Z–Y 투영 (X 생략)', { 'text-anchor': 'end', class: 'muted' });
  }

  function drawCloseup() {
    const svg = $('closeup');
    const width = Math.max(250, Math.round(svg.getBoundingClientRect().width)), height = 115;
    base(svg, width, height, '최근접 두 점과 중간점의 확대도', result.point ? `실제 gap ${fmt(result.gap, 6)} m. 두 끝점의 평균이 추정 P입니다.` : '해가 없어 최근접점의 중간점을 표시하지 않습니다.');
    if (!result.point) { text(svg, [width / 2, 55], '위치 해가 없습니다.', { 'text-anchor': 'middle', class: 'muted' }); return; }
    if (result.gap < 1e-10) {
      marker(svg, [width / 2, 43], 'circle', 'point', 5);
      text(svg, [width / 2, 74], 'Qᴸ = Qᴿ = P · gap ≈ 0 m', { 'text-anchor': 'middle' });
    } else {
      const a = [40, 47], b = [width - 40, 47], mid = [width / 2, 47];
      line(svg, a, b, 'gap-line');
      marker(svg, a, 'circle', 'ql-mark', 5);
      marker(svg, b, 'square', 'qr-mark', 5);
      marker(svg, mid, 'circle', 'point', 5);
      text(svg, [a[0], 27], 'Qᴸ', { 'text-anchor': 'middle', class: 'left-ink' });
      text(svg, [b[0], 27], 'Qᴿ', { 'text-anchor': 'middle', class: 'right-ink' });
      text(svg, [mid[0], 27], 'P = 중간', { 'text-anchor': 'middle' });
      text(svg, [mid[0], 81], `gap = ${fmt(result.gap, 5)} m`, { 'text-anchor': 'middle' });
    }
    text(svg, [width / 2, 107], '연결선 개념도 · 방향·배율 다름', { 'text-anchor': 'middle', class: 'muted small-label' });
  }

  function drawPixels(id, K, pixel, projected) {
    const svg = $(id);
    const width = Math.max(250, Math.round(svg.getBoundingClientRect().width));
    const frame = { x: 36, y: 22, w: width - 54, h: (width - 54) * 0.75 };
    const height = frame.h + 65;
    base(svg, width, height, `${id === 'left-image' ? '왼쪽' : '오른쪽'} 카메라의 정렬하지 않은 합성 영상 좌표`, `입력 픽셀 ${vec(pixel, 2)} px. 영상 u는 오른쪽, v는 아래쪽으로 증가합니다.`);
    svg.append(node('rect', { x: frame.x, y: frame.y, width: frame.w, height: frame.h, class: 'image-frame' }));
    const xy = (p) => [frame.x + p[0] / K.width * frame.w, frame.y + p[1] / K.height * frame.h];
    const center = xy([K.cx, K.cy]);
    line(svg, [center[0], frame.y], [center[0], frame.y + frame.h], 'reference');
    line(svg, [frame.x, center[1]], [frame.x + frame.w, center[1]], 'reference');
    marker(svg, center, 'cross', 'center-mark', 3);
    if (projected && (projected[0] !== pixel[0] || projected[1] !== pixel[1])) marker(svg, xy(projected), 'circle', 'projected-mark', 5);
    marker(svg, xy(pixel), 'square', id === 'left-image' ? 'ql-mark' : 'qr-mark', 4);
    text(svg, [frame.x, frame.y - 7], '(0, 0)', { class: 'muted' });
    text(svg, [frame.x + frame.w, frame.y - 7], 'u → (px)', { 'text-anchor': 'end', class: 'muted' });
    text(svg, [frame.x - 7, frame.y + frame.h], 'v ↓', { 'text-anchor': 'end', class: 'muted' });
    text(svg, [width / 2, height - 12], `원본 좌표 (${fmt(pixel[0], 2)}, ${fmt(pixel[1], 2)}) px`, { 'text-anchor': 'middle' });
  }

  function draw() {
    drawScene(); drawCloseup();
    drawPixels('left-image', observation.leftK, observation.leftPixel);
    drawPixels('right-image', observation.rightK, observation.rightPixel, observation.projectedRight);
  }
  function update() {
    const parallel = controls.preset.value === 'parallel';
    ['turn', 'roll', 'noise'].forEach((id) => { controls[id].disabled = parallel; if (parallel) controls[id].value = '0'; });
    const state = { preset: controls.preset.value, turn: parallel ? 0 : +controls.turn.value, roll: parallel ? 0 : +controls.roll.value, noise: parallel ? 0 : +controls.noise.value };
    observation = synthetic(state); result = calculate(inputsFromObservation(observation));
    $('lab').dataset.status = result.status;
    $('lab').dataset.point = result.point ? JSON.stringify(result.point) : '';
    $('lab').dataset.gap = result.gap === null ? '' : String(result.gap);
    $('lab').dataset.range = result.range === null ? '' : String(result.range);
    for (const id of ['turn', 'roll', 'noise']) {
      $(id + '-value').textContent = (state[id] > 0 ? '+' : '') + state[id] + (id === 'noise' ? ' px' : '°');
      controls[id].setAttribute('aria-valuetext', $(id + '-value').textContent);
    }
    $('point-value').textContent = result.point ? vec(result.point) + ' m' : '유한 위치 없음';
    $('gap-value').textContent = result.gap === null ? '—' : fmt(result.gap, 4) + ' m';
    $('public-point').textContent = result.publicPoint ? vec(result.publicPoint) + ' m' : result.point ? '공개 FRD 축을 정의할 수 없음' : '—';
    $('range-value').textContent = result.range === null ? '—' : fmt(result.range, 5) + ' m';
    $('left-pixel').textContent = vec(observation.leftPixel, 2) + ' px';
    $('right-pixel').textContent = vec(observation.rightPixel, 2) + ' px';
    $('camera-origin').textContent = vec(observation.C) + ' m';
    $('left-direction').textContent = vec(result.a, 6);
    $('right-local-direction').textContent = vec(result.rightLocal, 6);
    $('right-common-direction').textContent = vec(result.b, 6);
    document.querySelectorAll('[data-r-cell]').forEach((cell) => { const [i, j] = cell.dataset.rCell.split(',').map(Number); cell.textContent = fmt(observation.R[i][j], 4); });
    $('closest-left').textContent = result.point ? vec(result.qL, 5) + ' m' : '—';
    $('closest-right').textContent = result.point ? vec(result.qR, 5) + ' m' : '—';
    $('ray-parameters').textContent = result.point ? `s = ${fmt(result.s, 5)} m, t = ${fmt(result.t, 5)} m` : '—';
    $('truth-error').textContent = result.point && observation.truth ? fmt(V.norm(V.sub(result.point, observation.truth)), 5) + ' m' : '이 상태에는 유한한 참값을 설정하지 않았습니다.';
    $('lab-state').textContent = !result.point ? '두 공통 시선이 평행합니다. 카메라의 방향을 알아도 이 입력에는 유일한 유한 위치가 없습니다.'
      : !observation.visible ? '투영점이 영상 범위 밖입니다. 수식의 해는 있으나 실제 영상에서 관측 가능한 입력으로 해석할 수 없습니다.'
        : state.noise !== 0 ? '관측 오차로 두 3D 시선이 엇갈립니다. Qᴸ과 Qᴿ의 중간점이 추정 위치입니다.'
          : '영상의 방향과 원본 픽셀이 달라져도 같은 표적 [1, 2, 10] m가 복원됩니다.';
    $('view-note').textContent = view === 'space' ? '같은 좌표의 3D 정사영입니다. 회색 선은 각 카메라의 정면축, 실선·파선은 관측 픽셀의 시선입니다.'
      : '한 성분을 생략한 투영이라 카메라나 시선이 겹쳐 보일 수 있습니다. 이 그림의 교차만으로 실제 3D 교차를 판단할 수는 없습니다.';
    draw();
  }
  Object.values(controls).forEach((control) => control.addEventListener('input', update));
  controls.preset.addEventListener('change', update);
  $('reset').addEventListener('click', () => {
    Object.entries(DEFAULTS).forEach(([key, value]) => { controls[key].value = String(value); });
    view = 'space';
    document.querySelectorAll('[data-view]').forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.view === 'space')));
    update();
  });
  document.querySelectorAll('[data-view]').forEach((button) => button.addEventListener('click', () => {
    view = button.dataset.view;
    document.querySelectorAll('[data-view]').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
    update();
  }));
  $('lab').hidden = false;
  update();
  const resize = new ResizeObserver(draw);
  ['geometry', 'left-image', 'right-image'].forEach((id) => resize.observe($(id).parentElement));
  global.addEventListener('beforeprint', draw);
  global.addEventListener('afterprint', draw);
})(typeof globalThis !== 'undefined' ? globalThis : this);
