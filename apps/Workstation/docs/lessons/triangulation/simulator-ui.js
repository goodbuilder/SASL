(function () {
  'use strict';
  const M = window.TriangulationSimulatorModel, R = window.TriangulationSimulatorRender, C = window.TriangulationCalibrationIO;
  const $ = (id) => document.getElementById(id), viewer = new R.Viewer($('scene-canvas'));
  const state = { config: M.defaultConfig(), time: 0, index: 0, manual: null, playing: false, speed: 1,
    selected: 'target', tool: 'orbit', current: null, history: [], cloud: null,
    flags: { frusta: true, rays: true, trails: true, cloud: true }, revision: 0 };
  const format = (n, digits = 4) => n === null || n === undefined || !Number.isFinite(n) ? '—' : Math.abs(n) >= 10000 ? n.toExponential(2) : (Math.abs(n) < 0.5 * 10 ** -digits ? 0 : n).toFixed(digits);
  const vector = (v, digits = 3) => v ? '[' + v.map((n) => format(n, digits)).join(', ') + ']' : '—';
  const get = (object, path) => path.split('.').reduce((o, key) => o[key], object);
  const put = (object, path, value) => { const keys = path.split('.'), last = keys.pop(); keys.reduce((o, key) => o[key], object)[last] = value; };
  let lastWallTime = null, accumulator = 0, lastStatus = '', dragging = null;

  function notice(text, error = false) { $('app-message').textContent = text; $('app-message').classList.toggle('error', error); }
  function appendCurrent() {
    state.history.push(M.historyRow(state.current));
    if (state.history.length > 600) state.history.splice(0, state.history.length - 600);
  }
  function sample(record = false) {
    state.current = M.simulate(state.config, state.time, state.index, state.manual);
    if (record) appendCurrent();
  }
  function pause() { state.playing = false; accumulator = 0; lastWallTime = null; render(); }
  function clearExperiment() { state.history = []; state.cloud = null; state.revision++; }
  function automatic(record = true) {
    if (state.manual) { state.manual = null; clearExperiment(); sample(record); }
  }
  function play() { automatic(); state.playing = true; lastWallTime = null; accumulator = 0; notice('재생 중 · 합성 시계가 1/30 s 간격으로 진행됩니다.'); render(); }
  function advance() {
    if (state.index >= M.MAX_INDEX) { pause(); notice('관측 번호의 저장 범위 한도에 도달했습니다. 장면을 초기화하세요.'); return false; }
    if (state.time + M.DT > 86400) { pause(); notice('실험 시계의 최대 24시간에 도달했습니다.'); return false; }
    state.time += M.DT; state.index++; state.cloud = null; sample(true);
    return true;
  }
  function step() {
    pause();
    if (state.index >= M.MAX_INDEX || state.time + M.DT > 86400) { advance(); return; }
    automatic(false); if (advance()) notice('합성 시계를 1/30 s 진행하고 새 관측을 만들었습니다.'); render();
  }
  function resample() {
    pause(); if (state.index >= M.MAX_INDEX) { notice('관측 번호의 저장 범위 한도에 도달했습니다. 장면을 초기화하세요.'); return; }
    automatic(false); state.index++; state.cloud = null; sample(true); notice('시각은 그대로 두고 새 픽셀 관측을 만들었습니다.'); render();
  }
  function commitConfig(next) {
    const checked = M.validateConfig(next);
    const current = M.simulate(checked, state.time, state.index, state.manual);
    state.config = checked; state.current = current; clearExperiment(); appendCurrent(); render();
    notice(state.manual ? '설정 변경 · 수동 픽셀은 고정되어 있습니다. 자동 관측으로 돌아갈 수 있습니다.' : '설정 변경 · 같은 시각·관측 번호의 난수는 유지하고 새 실험 기록을 시작합니다.');
  }
  function selectPreset(name) {
    const next = M.preset(name);
    state.playing = false; accumulator = 0; lastWallTime = null;
    state.config = next.config; state.manual = next.manual; state.time = 0; state.index = 0; clearExperiment();
    sample(true); viewer.fit(state.current); $('scenario').value = name; buildEditor(); render();
    notice(name === 'parallel' ? '평행 상태는 표적과 다른 두 수동 대응점으로 구성했습니다. 유일한 위치를 구할 수 없습니다.' : '장면을 준비했습니다. 재생하거나 카메라·표적을 직접 조작하세요.');
  }
  function numericField(parent, labelText, path, bounds, step = 'any') {
    const label = document.createElement('label'), input = document.createElement('input');
    input.type = 'number'; input.min = String(bounds[0]); input.max = String(bounds[1]); input.step = String(step);
    input.id = 'edit-' + path.replaceAll('.', '-'); input.dataset.config = path; label.htmlFor = input.id;
    if (parent.classList.contains('editor-row')) { label.textContent = labelText; parent.append(label, input); }
    else { label.append(document.createTextNode(labelText), input); parent.append(label); }
    return input;
  }
  function buildEditor() {
    const parent = $('entity-form'); parent.replaceChildren(); const key = state.selected;
    const position = document.createElement('fieldset'); position.className = 'field-group';
    const legend = document.createElement('legend'); legend.textContent = '위치 · 실험실 W 좌표 (m)'; position.append(legend);
    const triplet = document.createElement('div'); triplet.className = 'triplet'; position.append(triplet);
    ['X 오른쪽', 'Y 아래', 'Z 앞'].forEach((label, i) => numericField(triplet, label, key + '.position.' + i, key === 'target' ? M.LIMITS.targetPosition : M.LIMITS.cameraPosition));
    parent.append(position);
    if (key === 'target') {
      const motionRow = document.createElement('div'); motionRow.className = 'editor-row';
      const label = document.createElement('label'); label.htmlFor = 'target-motion'; label.textContent = '이동 방식';
      const select = document.createElement('select'); select.id = 'target-motion'; select.dataset.config = 'target.motion';
      for (const [value, text] of [['static', '정지'], ['line', '좌우 왕복'], ['orbit', '3D 주기 궤적']]) { const option = document.createElement('option'); option.value = value; option.textContent = text; select.append(option); }
      motionRow.append(label, select); parent.append(motionRow);
      for (const [text, path, bounds] of [['이동 크기 (m)', 'target.amplitude', M.LIMITS.amplitude], ['한 주기 (s)', 'target.period', M.LIMITS.period]]) {
        const row = document.createElement('div'); row.className = 'editor-row'; numericField(row, text, path, bounds); parent.append(row);
      }
      $('look-at').textContent = '두 카메라로 표적 바라보기';
    } else {
      const rotations = document.createElement('fieldset'); rotations.className = 'field-group';
      const lg = document.createElement('legend'); lg.textContent = '카메라 → W 회전 · Y × X × Z (°)'; rotations.append(lg);
      [['Y 방향', 0, M.LIMITS.angle], ['X 들림', 1, M.LIMITS.pitch], ['Z 기울기', 2, M.LIMITS.angle]].forEach(([title, i, bounds]) => {
        const row = document.createElement('div'); row.className = 'rotation-field';
        const label = document.createElement('label'); const id = 'range-' + key + '-' + i; label.htmlFor = id; label.textContent = title;
        const range = document.createElement('input'); range.id = id; range.type = 'range'; range.min = bounds[0]; range.max = bounds[1]; range.step = 'any'; range.dataset.config = key + '.angles.' + i;
        const value = document.createElement('input'); value.type = 'number'; value.min = bounds[0]; value.max = bounds[1]; value.step = 'any'; value.dataset.config = key + '.angles.' + i; value.setAttribute('aria-label', title + ' 각도 (도)');
        row.append(label, range, value); rotations.append(row);
      });
      parent.append(rotations);
      const intrinsics = document.createElement('fieldset'); intrinsics.className = 'field-group';
      const title = document.createElement('legend'); title.textContent = '내부 파라미터 K · px'; intrinsics.append(title);
      const grid = document.createElement('div'); grid.className = 'intrinsic-grid';
      for (const [name, path, bounds, step] of [['fx', 'focal', M.LIMITS.focal, 'any'], ['fy', 'fy', M.LIMITS.focal, 'any'], ['cx', 'cx', M.LIMITS.principal, 'any'], ['cy', 'cy', M.LIMITS.principal, 'any'], ['영상 width', 'width', M.LIMITS.imageSize, 1], ['영상 height', 'height', M.LIMITS.imageSize, 1]]) numericField(grid, name, key+'.'+path, bounds, step);
      intrinsics.append(grid); parent.append(intrinsics);
      const distortion = document.createElement('details'); distortion.className = 'camera-distortion';
      const summary = document.createElement('summary'); summary.textContent = '렌즈 왜곡 D5 직접 입력'; distortion.append(summary);
      const coefficients = document.createElement('div'); coefficients.className = 'intrinsic-grid';
      ['k1', 'k2', 'p1', 'p2', 'k3'].forEach((label, i) => numericField(coefficients, label, key+'.distortion.'+i, [-10,10]));
      distortion.append(coefficients); parent.append(distortion);
      $('look-at').textContent = '이 카메라로 표적 바라보기';
    }
    document.querySelectorAll('[data-entity]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.entity === state.selected)));
    syncControls();
  }
  function syncControls() {
    for (const input of document.querySelectorAll('[data-config]')) {
      if (document.activeElement === input) continue;
      const value = get(state.config, input.dataset.config);
      input.value = typeof value === 'number' && !Number.isInteger(value) ? Number(value.toFixed(6)).toString() : String(value);
      input.removeAttribute('aria-invalid');
    }
    for (const [key, digits, unit] of [['sigma', 1, ' px'], ['delayMs', 0, ' ms'], ['yawDeg', 2, '°'], ['baselinePct', 1, '%'], ['focalPct', 1, '%']]) $(key + '-value').textContent = format(state.config.errors[key], digits) + unit;
    for (const name of ['left', 'right']) {
      const pixel = state.current?.observation.samples[name].pixel;
      if (pixel) for (const [i, axis] of ['u', 'v'].entries()) { const field = $(name + '-' + axis); if (field && document.activeElement !== field) field.value = format(pixel[i], 3); }
    }
  }
  function edit(event) {
    const field = event.target.closest('[data-config]'); if (!field) return;
    try {
      if (field.value.trim() === '') throw new TypeError('값을 입력하세요. 현재 설정은 유지됩니다.');
      const next = M.clone(state.config), value = field.tagName === 'SELECT' ? field.value : Number(field.value);
      put(next, field.dataset.config, value); commitConfig(next); field.removeAttribute('aria-invalid');
    } catch (error) { field.setAttribute('aria-invalid', 'true'); notice(error.message, true); }
  }
  function manualPixel(name, pixel) {
    const k = state.current.observation[name].K;
    if (!M.inFrame(pixel, k)) throw new RangeError('픽셀은 0≤u<'+k.width+', 0≤v<'+k.height+' 범위여야 합니다.');
    const existing = state.manual ? M.clone(state.manual) : Object.fromEntries(['left', 'right'].map((key) => {
      const p = state.current.observation.samples[key].pixel;
      return [key, state.current.observation.samples[key].available && M.inFrame(p, state.current.observation[key].K) ? p.slice() : null];
    }));
    existing[name] = pixel.slice(); state.playing = false; accumulator = 0; lastWallTime = null; state.manual = existing;
    clearExperiment(); sample(true); render(); notice('수동 대응점 · 시간 정지. 선택한 픽셀에는 Gaussian 잡음을 다시 넣지 않습니다.');
  }
  function runMonteCarlo(count = Number($('mc-count').value)) {
    const cloud = M.monteCarlo(state.config, state.time, state.index, count, state.manual);
    state.playing = false; accumulator = 0; lastWallTime = null; state.cloud = cloud; render();
    notice('현재 시각을 고정한 자동 반복 관측 ' + count + '회를 계산했습니다.'); return cloud;
  }
  function statusInfo() {
    const result = state.current, obs = result.observation;
    if (result.status === 'missing_observation') return ['관측 부족', ['left', 'right'].filter((key) => !obs.samples[key].available).map((key) => key === 'left' ? 'L' : 'R').join('·') + ' 표적을 관측할 수 없습니다.'];
    if (result.status === 'rank_deficient') return ['평행 시선', '유일한 유한 위치가 없습니다.'];
    if (result.status === 'zero_baseline') return ['기준선 0', '두 카메라의 광학 중심이 같습니다.'];
    if (result.status === 'undistortion_failed') return ['왜곡 역보정 실패', result.diagnostic || 'D와 원본 좌표를 확인하세요.'];
    if (result.status === 'signed_behind') return ['뒤쪽 해', '음수 광선 거리를 가진 진단 결과입니다.'];
    if (state.manual) return ['수동 픽셀 해', '선택한 두 픽셀의 3D 해 · 실제 표적과의 대응은 사용자가 정합니다.'];
    return ['복원됨', state.config.errors.delayMs > 0 ? '우측 과거 표본 · 오차는 좌측 현재 참값 기준' : '현재 두 원본 픽셀에서 복원한 3D 위치'];
  }
  function metric(id, value, unit) {
    const element = $(id); element.replaceChildren(document.createTextNode(value === null || value === undefined ? '—' : format(value, id === 'ray-angle' ? 3 : 4) + ' '));
    if (value !== null && value !== undefined) { const small = document.createElement('small'); small.textContent = unit; element.append(small); }
  }
  function render() {
    if (!state.current) return;
    syncControls();
    $('play').textContent = state.playing ? 'Ⅱ 일시정지' : '▶ 재생'; $('play').setAttribute('aria-pressed', String(state.playing));
    $('time-value').textContent = format(state.time, 3) + ' s'; $('sample-id').textContent = '관측 #' + state.index;
    $('mode-label').textContent = state.manual ? '수동 대응점 · 잡음 추가 없음' : '자동 관측'; $('auto-observation').hidden = !state.manual;
    $('run-mc').disabled = Boolean(state.manual); $('run-mc').title = state.manual ? '자동 관측으로 돌아가면 반복 실험할 수 있습니다.' : '현재 시각을 고정해 자동 관측을 반복합니다.';
    const [status, detail] = statusInfo(); $('solve-status').textContent = status; $('status-detail').textContent = detail;
    document.querySelector('.result-strip').dataset.valid = String(state.current.status === 'forward');
    $('sim-app').dataset.status = state.current.status; $('sim-app').dataset.observation = String(state.index);
    metric('position-error', state.current.error, 'm'); metric('ray-gap', state.current.gap, 'm'); metric('ray-angle', state.current.inverse?.angle, '°');
    $('world-point').textContent = vector(state.current.pointWorld);
    for (const name of ['left', 'right']) {
      const s = state.current.observation.samples[name]; $(name + '-frame-time').textContent = 't = ' + format(s.time, 3) + ' s';
      $(name + '-uv').textContent = s.pixel ? (s.available ? '' : '예상 투영 · ') + 'u ' + format(s.pixel[0], 2) + ' · v ' + format(s.pixel[1], 2) + ' px' : s.reason === 'manual_not_selected' ? '수동 대응점 미선택' : '유한한 투영 좌표 없음';
      $(name + '-visible').textContent = s.available ? state.manual ? '수동 선택' : '관측됨' : s.reason === 'manual_not_selected' ? '미선택' : s.reason === 'behind_camera' ? '카메라 뒤' : '관측 없음';
      $(name + '-camera').style.aspectRatio = state.current.observation[name].K.width + '/' + state.current.observation[name].K.height;
      R.drawCamera($(name + '-camera'), state.current.observation[name], s, name === 'left' ? state.current.observation.truthLeft : state.current.observation.truthRight);
    }
    $('image-sizes').textContent = 'L '+state.current.observation.left.K.width+'×'+state.current.observation.left.K.height+' / R '+state.current.observation.right.K.width+'×'+state.current.observation.right.K.height+' px';
    $('calibration-state').textContent = state.config.calibration ? '복원: 직접 입력한 K·D·R·C 사용 (추가 편향은 별도)' : '복원: 장면의 K·D·상대 자세에서 생성 (추가 편향은 별도)';
    $('clear-calibration').disabled = !state.config.calibration;
    viewer.draw(state); R.drawChart($('history-chart'), state.history);
    $('history-count').textContent = '관측 ' + state.history.length + '개 / 최근 600개';
    if (state.cloud) {
      $('mc-valid').textContent = state.cloud.valid + ' / ' + state.cloud.count;
      $('mc-rms').textContent = format(state.cloud.rms, 4) + (state.cloud.rms === null ? '' : ' m'); $('mc-p95').textContent = format(state.cloud.p95, 4) + (state.cloud.p95 === null ? '' : ' m');
      $('mc-note').textContent = 'sim t=' + format(state.cloud.time, 3) + ' s에서 고정. 실패 ' + state.cloud.failed + '회. 화면 밖의 점도 통계에 포함합니다.';
    } else { $('mc-valid').textContent = $('mc-rms').textContent = $('mc-p95').textContent = '—'; $('mc-note').textContent = state.manual ? '수동 대응점에서는 자동 반복 관측을 실행하지 않습니다.' : '시간·설정을 고정한 합성 반복 실험입니다. 같은 seed·시각·관측 번호·횟수로 재현합니다.'; }
    $('fit-cloud').disabled = !state.cloud || !state.cloud.valid;
    if ($('trace-panel').open) updateTrace();
    if (window.TriangulationMathLesson) window.TriangulationMathLesson.update(state.current);
    if (lastStatus !== state.current.status) { lastStatus = state.current.status; notice(status + ' · ' + detail); }
  }
  function updateTrace() {
    const s = state.current;
    $('trace-json').textContent = JSON.stringify({ frames: { W: 'laboratory RDF [Right,Down,Forward], m; not NED', camera: 'optical RDF', R: 'right optical to left optical', C: 'right optical center expressed in left optical, m' },
      time_s: state.time, observation_id: state.index, mode: s.observation.mode, truth_left_time_W_m: s.observation.truthLeft, truth_right_time_W_m: s.observation.truthRight,
      physical_cameras: { left: s.observation.left, right: s.observation.right }, observations: s.observation.samples,
      reconstruction_inputs_only: s.solverInput, status: s.status, left_RDF_point_m: s.inverse?.point || null,
      world_point_m: s.pointWorld, QL_W_m: s.qLWorld, QR_W_m: s.qRWorld, gap_m: s.gap, error_to_left_time_truth_m: s.error,
      public_FRD_point_m: s.inverse?.publicPoint || null, public_frame_status: s.inverse?.publicFrameStatus || null,
      reprojection_rms_px: s.reprojection ?? null }, null, 2);
  }
  function download(name, type, contents) {
    const url = URL.createObjectURL(new Blob([contents], { type })); const anchor = document.createElement('a'); anchor.href = url; anchor.download = name; anchor.click(); setTimeout(() => URL.revokeObjectURL(url), 1500);
  }
  function exportJSON() { return JSON.stringify(M.exportDocument({ ...state, view: viewer.view }), null, 2) + '\n'; }
  function importJSON(text) {
    const next = M.importDocument(text), current = M.simulate(next.config, next.time, next.index, next.manual);
    state.playing = false; accumulator = 0; lastWallTime = null;
    state.config = next.config; state.time = next.time; state.index = next.index; state.manual = next.manual; state.current = current;
    clearExperiment(); appendCurrent(); if (next.view) viewer.view = next.view; else viewer.fit(current);
    $('scenario').selectedIndex = -1; buildEditor(); render(); notice('저장한 설정·시각·관측 번호·수동 픽셀·시점을 복원했습니다.');
  }
  function calibrationOptions() {
    return { target: $('calibration-target').value, convention: $('calibration-convention').value, units: $('calibration-units').value };
  }
  function calibrationContract() {
    $('fill-extrinsics').textContent = $('calibration-convention').value === 'opencv' ? '외부 R·T만 채우기' : '외부 R·C만 채우기';
    $('calibration-contract').textContent = $('calibration-convention').value === 'opencv'
      ? 'OpenCV: X_R = R X_L + T. 입력 R은 왼쪽→오른쪽이며 내부에서 Rᵀ와 C=−RᵀT로 변환합니다. T/C 길이만 선택 단위에서 m로 바꿉니다.'
      : 'X_L = R X_R + C. 입력 R은 오른쪽→왼쪽, C는 왼쪽 좌표계의 오른쪽 광학 중심입니다. C를 OpenCV T와 혼용하지 않습니다.';
  }
  function fillCalibration() {
    const options = calibrationOptions();
    $('calibration-json').value = C.serialize(C.currentCalibration(state.config, options.target), options);
    calibrationContract(); $('calibration-message').textContent = '현재 기준값을 채웠습니다. 추가 편향 전의 값이며 아직 새 입력을 적용한 것은 아닙니다.';
  }
  function applyCalibrationJSON(text, options = calibrationOptions()) {
    const fallback = C.currentCalibration(state.config, options.target), parsed = C.parse(text, options, fallback);
    const next = C.apply(state.config, parsed, options.target), manual = options.target === 'scene' ? null : state.manual;
    const current = M.simulate(next, state.time, state.index, manual);
    state.playing = false; accumulator = 0; lastWallTime = null;
    state.config = next; state.manual = manual; state.current = current; clearExperiment(); appendCurrent();
    for (const key of ['target','convention','units']) $('calibration-'+key).value = options[key];
    $('calibration-json').value = typeof text === 'string' ? text : JSON.stringify(text,null,2);
    if (options.target === 'scene') viewer.fit(current);
    buildEditor(); calibrationContract(); render();
    $('calibration-message').textContent = (options.target === 'scene' ? '장면 생성값에 적용했습니다. 원본 영상을 다시 만들고 수동 픽셀을 해제했습니다.' : '복원값에만 적용했습니다. 물리 장면과 기존 원본 픽셀은 유지됩니다.') + (parsed.hasExtrinsics ? '' : ' 외부 파라미터가 없어 현재 상대 자세는 유지했습니다.') + (parsed.hasIntrinsics ? '' : ' 내부 파라미터가 없어 현재 K·D는 유지했습니다.');
    notice('K·D·외부 파라미터 적용 완료 · 추가 보정 편향은 0, 관측 잡음·지연은 유지됩니다.');
    return parsed;
  }
  $('entity-form').addEventListener('input', edit);
  for (const field of document.querySelectorAll('.settings-body [data-config], .seed-field [data-config]')) field.addEventListener('input', edit);
  document.querySelectorAll('[data-entity]').forEach((b) => b.addEventListener('click', () => { state.selected = b.dataset.entity; buildEditor(); render(); }));
  $('scenario').addEventListener('change', () => selectPreset($('scenario').value));
  $('reset-scene').addEventListener('click', () => selectPreset($('scenario').value || 'basic'));
  $('play').addEventListener('click', () => state.playing ? pause() : play()); $('step').addEventListener('click', step); $('resample').addEventListener('click', resample);
  $('speed').addEventListener('change', () => { state.speed = Number($('speed').value); });
  $('auto-observation').addEventListener('click', () => { automatic(); render(); notice('자동 관측으로 돌아왔습니다.'); });
  $('look-at').addEventListener('click', () => {
    try { let config = M.clone(state.config); for (const key of state.selected === 'target' ? ['left', 'right'] : [state.selected]) config = M.lookAt(config, key, state.current.observation.truthLeft); commitConfig(config); } catch (error) { notice(error.message, true); }
  });
  $('fit-all').addEventListener('click', () => { viewer.fit(state.current); render(); }); $('fit-rig').addEventListener('click', () => { viewer.fit(state.current, true); render(); });
  $('fit-cloud').addEventListener('click', () => {
    if (!state.cloud || !state.cloud.points.length) return;
    const points = state.cloud.points.concat([state.current.observation.truthLeft]);
    const low = [0, 1, 2].map(i => Math.min(...points.map(p => p[i]))), high = [0, 1, 2].map(i => Math.max(...points.map(p => p[i])));
    viewer.view.center = M.V.scale(M.V.add(low, high), 0.5);
    viewer.view.distance = Math.max(1, Math.min(300, M.V.norm(M.V.sub(high, low)) * 2.8 + 0.5));
    render();
  });
  $('top-view').addEventListener('click', () => { viewer.view.elevation = 85; viewer.view.yaw = 0; render(); }); $('side-view').addEventListener('click', () => { viewer.view.elevation = 8; viewer.view.yaw = 90; render(); });
  document.querySelectorAll('[data-tool]').forEach((b) => b.addEventListener('click', () => { state.tool = b.dataset.tool; $('scene-canvas').dataset.tool = state.tool; if (state.tool === 'target') { state.selected = 'target'; buildEditor(); } document.querySelectorAll('[data-tool]').forEach((button) => button.setAttribute('aria-pressed', String(button === b))); }));
  document.querySelectorAll('[data-flag]').forEach((field) => field.addEventListener('change', () => { state.flags[field.dataset.flag] = field.checked; render(); }));
  $('clear-history').addEventListener('click', () => { state.history = []; render(); });
  $('run-mc').addEventListener('click', () => { try { runMonteCarlo(); } catch (error) { notice(error.message, true); } });
  $('save-json').addEventListener('click', () => download('triangulation-experiment.json', 'application/json;charset=utf-8', exportJSON()));
  $('load-json').addEventListener('click', () => $('config-file').click());
  $('config-file').addEventListener('change', async () => { const file = $('config-file').files[0]; if (!file) return; try { importJSON(await file.text()); } catch (error) { notice('설정을 불러오지 못했습니다: ' + error.message, true); } finally { $('config-file').value = ''; } });
  $('export-csv').addEventListener('click', () => download('triangulation-observations.csv', 'text/csv;charset=utf-8', '\uFEFF' + M.csv(state.history)));
  $('trace-panel').addEventListener('toggle', () => { if ($('trace-panel').open) updateTrace(); });
  $('open-calibration').addEventListener('click', () => { $('calibration-panel').open = true; if (!$('calibration-json').value.trim()) fillCalibration(); });
  $('calibration-panel').addEventListener('toggle', () => { if ($('calibration-panel').open && !$('calibration-json').value.trim()) fillCalibration(); });
  $('fill-calibration').addEventListener('click', fillCalibration);
  $('fill-extrinsics').addEventListener('click', () => {
    fillCalibration(); const data = JSON.parse($('calibration-json').value); delete data.left; delete data.right;
    $('calibration-json').value = JSON.stringify(data,null,2).replace(/\[\s*[-+0-9eE.,\s]+\]/g, text=>JSON.stringify(JSON.parse(text)));
    $('calibration-message').textContent = '현재 상대 외부 파라미터만 채웠습니다. 내부 K·D는 현재 기준값을 유지합니다.';
  });
  for (const id of ['calibration-target','calibration-convention','calibration-units']) $(id).addEventListener('change', () => { calibrationContract(); $('calibration-message').textContent = '입력 문서의 규약·단위도 선택값과 일치시켜 주세요. 현재 관측은 변경하지 않았습니다.'; });
  $('apply-calibration').addEventListener('click', () => { try { applyCalibrationJSON($('calibration-json').value); } catch (error) { $('calibration-message').textContent = '미적용: '+error.message; notice('파라미터를 적용하지 못했습니다: '+error.message,true); } });
  $('clear-calibration').addEventListener('click', () => { const next = M.clone(state.config); next.calibration = null; commitConfig(next); $('calibration-message').textContent = '직접 복원값을 해제했습니다. 장면의 내부·외부 기하를 다시 사용합니다.'; });
  $('load-calibration').addEventListener('click', () => $('calibration-file').click());
  $('calibration-file').addEventListener('change', async () => {
    const file = $('calibration-file').files[0]; if (!file) return;
    try { const text = await file.text(), detected = C.inspectDocument(text); $('calibration-json').value = text; if (detected.convention) $('calibration-convention').value = detected.convention; if (detected.units) $('calibration-units').value = detected.units; calibrationContract(); $('calibration-message').textContent = file.name+' 파일을 읽었습니다. 내용과 적용 대상을 확인한 뒤 입력 적용을 누르세요.'; }
    catch (error) { $('calibration-message').textContent = '읽기 실패: '+error.message; }
    finally { $('calibration-file').value = ''; }
  });
  $('save-calibration').addEventListener('click', () => {
    try { const options=calibrationOptions(), parsed=C.parse($('calibration-json').value,options,C.currentCalibration(state.config,options.target)); download('stereo-calibration.json','application/json;charset=utf-8',C.serialize(parsed,options)); }
    catch(error) { $('calibration-message').textContent='저장하지 않았습니다: '+error.message; }
  });
  for (const name of ['left', 'right']) {
    const canvas = $(name + '-camera');
    canvas.addEventListener('click', (event) => { const box = canvas.getBoundingClientRect(), k = state.current.observation[name].K; try { manualPixel(name, [(event.clientX - box.left) / box.width * k.width, (event.clientY - box.top) / box.height * k.height]); } catch (error) { notice(error.message, true); } });
    canvas.addEventListener('keydown', (event) => {
      const move = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key]; if (!move) return;
      event.preventDefault(); const k = state.current.observation[name].K, pixel = state.current.observation.samples[name].pixel || [k.width/2, k.height/2], amount = event.shiftKey ? 10 : 1;
      try { manualPixel(name, [Math.max(0, Math.min(k.width-.001, pixel[0] + move[0] * amount)), Math.max(0, Math.min(k.height-.001, pixel[1] + move[1] * amount))]); } catch (error) { notice(error.message, true); }
    });
  }
  const scene = $('scene-canvas');
  const pointer = (event) => { const box = scene.getBoundingClientRect(); return [event.clientX - box.left, event.clientY - box.top]; };
  scene.addEventListener('pointerdown', (event) => {
    if (event.button !== 0) return; scene.focus({ preventScroll: true }); const [x, y] = pointer(event);
    dragging = { id: event.pointerId, x, y, startX: x, startY: y, z: state.current.observation.truthLeft[2], tool: state.tool };
    if (event.isTrusted) scene.setPointerCapture(event.pointerId);
    if (state.tool === 'target') {
      pause();
      if (dragging.z < M.LIMITS.targetPosition[0] || dragging.z > M.LIMITS.targetPosition[1]) { dragging = null; notice('현재 표적 Z가 수동 위치 입력 범위 밖입니다. 먼저 위치를 조정하세요.', true); return; }
      dragging.base = M.clone(state.config); dragging.base.target.position = state.current.observation.truthLeft.slice(); dragging.base.target.motion = 'static';
      const initial = R.intersectZ(viewer.ray(x, y), dragging.z);
      if (!initial) { dragging = null; notice('현재 시점에서는 표적 이동 평면을 잡을 수 없습니다. 시점을 바꾸세요.'); return; }
      dragging.offset = M.V.sub(state.current.observation.truthLeft, initial);
    }
  });
  scene.addEventListener('pointermove', (event) => {
    if (!dragging || dragging.id !== event.pointerId) return;
    const [x, y] = pointer(event);
    if (dragging.tool === 'orbit') { viewer.view.yaw = ((viewer.view.yaw - (x - dragging.x) * 0.35 + 540) % 360) - 180; viewer.view.elevation = Math.max(-80, Math.min(80, viewer.view.elevation - (y - dragging.y) * 0.3)); render(); }
    else {
      const point = R.intersectZ(viewer.ray(x, y), dragging.z);
      if (point) { const next = M.clone(dragging.base); next.target.position = M.V.add(point, dragging.offset).map((v) => Math.max(-20, Math.min(100, v))); try { commitConfig(next); } catch (error) { notice(error.message, true); } }
    }
    dragging.x = x; dragging.y = y;
  });
  scene.addEventListener('pointerup', (event) => {
    if (!dragging) return; const [x, y] = pointer(event);
    if (dragging.tool === 'orbit' && Math.hypot(x - dragging.startX, y - dragging.startY) < 4) { const entity = viewer.hit(x, y, state.current); if (entity) { state.selected = entity; buildEditor(); render(); } }
    if (event.isTrusted && scene.hasPointerCapture(event.pointerId)) scene.releasePointerCapture(event.pointerId); dragging = null;
  });
  scene.addEventListener('pointercancel', () => { dragging = null; });
  scene.addEventListener('wheel', (event) => { event.preventDefault(); viewer.view.distance = Math.max(1, Math.min(400, viewer.view.distance * Math.exp(event.deltaY * 0.001))); render(); }, { passive: false });
  scene.addEventListener('keydown', (event) => {
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', '+', '=', '-', '_'].includes(event.key)) return; event.preventDefault();
    if (event.key === 'ArrowLeft') viewer.view.yaw -= 4; if (event.key === 'ArrowRight') viewer.view.yaw += 4;
    if (event.key === 'ArrowUp') viewer.view.elevation = Math.min(80, viewer.view.elevation + 4); if (event.key === 'ArrowDown') viewer.view.elevation = Math.max(-80, viewer.view.elevation - 4);
    if (event.key === '+' || event.key === '=') viewer.view.distance = Math.max(1, viewer.view.distance / 1.1); if (event.key === '-' || event.key === '_') viewer.view.distance = Math.min(400, viewer.view.distance * 1.1);
    viewer.view.yaw = ((viewer.view.yaw + 540) % 360) - 180; render();
  });
  function loop(now) {
    if (state.playing) {
      if (lastWallTime !== null) accumulator += Math.min(0.2, (now - lastWallTime) / 1000) * state.speed;
      lastWallTime = now; let ticks = 0;
      while (accumulator >= M.DT && ticks < 12 && state.playing) { accumulator -= M.DT; advance(); ticks++; }
      if (ticks) render();
    } else lastWallTime = null;
    requestAnimationFrame(loop);
  }
  document.addEventListener('visibilitychange', () => { if (document.hidden && state.playing) { pause(); notice('화면이 비활성화되어 일시정지했습니다.'); } });
  const resize = new ResizeObserver(() => render());
  ['scene-canvas', 'left-camera', 'right-camera', 'history-chart'].forEach((id) => resize.observe($(id)));
  window.addEventListener('beforeprint', () => { pause(); render(); });
  window.TriangulationSim = Object.freeze({ getState: () => M.clone({ ...state, view: viewer.view }), selectPreset, step, resample, pause, play,
    setConfig: commitConfig, manualPixel, runMonteCarlo, exportJSON, importJSON, applyCalibrationJSON, fillCalibration, exportCSV: () => M.csv(state.history), render,
    projectWorld: (point) => viewer.project(point), viewerRay: (x, y) => viewer.ray(x, y) });
  sample(true); viewer.fit(state.current); buildEditor(); render(); requestAnimationFrame(loop);
  if (window.location?.hash === '#calibration-panel') { $('calibration-panel').open = true; fillCalibration(); }
})();
