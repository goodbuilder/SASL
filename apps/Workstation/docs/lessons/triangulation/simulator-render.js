(function (global) {
  'use strict';
  const M = typeof module !== 'undefined' && module.exports ? require('./simulation-model.js') : global.TriangulationSimulatorModel;
  const { V } = M, { mv } = M.G;
  const COLORS = { left: '#70aaff', right: '#f2a66f', truth: '#4dd5b5', estimate: '#f784ac', warning: '#e6c66d', text: '#e5f0f3' };
  const clamp = (x, lo, hi) => Math.max(lo, Math.min(hi, x));
  const rad = (d) => d * Math.PI / 180;
  function viewBasis(view) {
    const forward = [Math.sin(rad(view.yaw)) * Math.cos(rad(view.elevation)), Math.sin(rad(view.elevation)), Math.cos(rad(view.yaw)) * Math.cos(rad(view.elevation))];
    const right = V.unit(V.cross([0, 1, 0], forward)), down = V.unit(V.cross(forward, right));
    return { forward, right, down, eye: V.sub(view.center, V.scale(forward, view.distance)) };
  }
  function screenProject(point, view, width, height) {
    const basis = viewBasis(view), delta = V.sub(point, basis.eye), z = V.dot(delta, basis.forward), focus = Math.min(width, height) * 1.05;
    if (z <= 0.06) return null;
    return { x: width / 2 + focus * V.dot(delta, basis.right) / z, y: height / 2 + focus * V.dot(delta, basis.down) / z, depth: z };
  }
  function screenRay(x, y, view, width, height) {
    const basis = viewBasis(view), focus = Math.min(width, height) * 1.05;
    return { origin: basis.eye, direction: V.unit(V.add(basis.forward, V.add(V.scale(basis.right, (x - width / 2) / focus), V.scale(basis.down, (y - height / 2) / focus)))) };
  }
  function intersectZ(ray, z) {
    if (Math.abs(ray.direction[2]) < 1e-8) return null;
    const t = (z - ray.origin[2]) / ray.direction[2];
    return t > 0 ? V.add(ray.origin, V.scale(ray.direction, t)) : null;
  }
  function setup(canvas) {
    const box = canvas.getBoundingClientRect(), width = Math.max(1, box.width), height = Math.max(1, box.height), dpr = Math.min(2, global.devicePixelRatio || 1);
    if (canvas.width !== Math.round(width * dpr) || canvas.height !== Math.round(height * dpr)) { canvas.width = Math.round(width * dpr); canvas.height = Math.round(height * dpr); }
    const ctx = canvas.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, width, height);
    return { ctx, width, height };
  }
  class Viewer {
    constructor(canvas) { this.canvas = canvas; this.view = { center: [1, 1, 5], yaw: 35, elevation: 35, distance: 14 }; this.width = 1; this.height = 1; }
    project(p) { return screenProject(p, this.view, this.width, this.height); }
    ray(x, y) { return screenRay(x, y, this.view, this.width, this.height); }
    fit(sample, rigOnly = false) {
      const o = sample.observation, points = [o.left.C, o.right.C];
      if (!rigOnly) points.push(o.truthLeft, V.add(o.truthLeft, [2, 1, 0]));
      const min = [0, 1, 2].map((i) => Math.min(...points.map((p) => p[i]))), max = [0, 1, 2].map((i) => Math.max(...points.map((p) => p[i])));
      this.view.center = V.scale(V.add(min, max), 0.5);
      this.view.distance = clamp(V.norm(V.sub(max, min)) * (rigOnly ? 2.2 : 1.15) + 1.5, 2, 300);
      this.view.yaw = 35; this.view.elevation = 35;
    }
    line(ctx, a, b, color, width = 1, dash = [], alpha = 1) {
      const p = this.project(a), q = this.project(b); if (!p || !q) return;
      ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = width; ctx.globalAlpha = alpha; ctx.setLineDash(dash); ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke(); ctx.restore();
    }
    label(ctx, p, label, color = COLORS.text, dx = 10, dy = -12) {
      const xy = this.project(p); if (!xy || xy.x < -50 || xy.x > this.width + 50 || xy.y < -50 || xy.y > this.height + 50) return;
      ctx.save(); ctx.font = '11px "Noto Sans CJK KR", sans-serif'; const w = ctx.measureText(label).width + 12;
      const x = clamp(xy.x + dx, 5, this.width - w - 5), y = clamp(xy.y + dy, 17, this.height - 8);
      ctx.fillStyle = 'rgba(9,24,35,.88)'; ctx.fillRect(x - 4, y - 13, w, 19); ctx.fillStyle = color; ctx.fillText(label, x + 2, y); ctx.restore();
    }
    dot(ctx, p, color, radius = 4, diamond = false, alpha = 1) {
      const q = this.project(p); if (!q || q.x < -20 || q.y < -20 || q.x > this.width + 20 || q.y > this.height + 20) return;
      ctx.save(); ctx.globalAlpha = alpha; ctx.fillStyle = color; ctx.strokeStyle = '#102731'; ctx.lineWidth = 1;
      ctx.beginPath(); if (diamond) { ctx.moveTo(q.x, q.y - radius); ctx.lineTo(q.x + radius, q.y); ctx.lineTo(q.x, q.y + radius); ctx.lineTo(q.x - radius, q.y); ctx.closePath(); } else ctx.arc(q.x, q.y, radius, 0, 2 * Math.PI);
      ctx.fill(); ctx.stroke(); ctx.restore();
    }
    frustum(ctx, pose, color, ghost = false) {
      const z = 4, k = pose.K;
      let corners;
      try { corners = [[0, 0], [k.width, 0], [k.width, k.height], [0, k.height]].map(pixel => { const ray = M.G.ray(pixel, k); return V.add(pose.C, mv(pose.A, V.scale(ray, z / ray[2]))); }); }
      catch (error) { if (error.code !== 'UNDISTORTION_FAILED') throw error; this.fovWarning = true; return; }
      if (!ghost) {
        const pp = corners.map((p) => this.project(p));
        if (pp.every(Boolean)) { ctx.save(); ctx.fillStyle = color; ctx.globalAlpha = 0.045; ctx.beginPath(); pp.forEach((p, i) => i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y)); ctx.closePath(); ctx.fill(); ctx.restore(); }
      }
      corners.forEach((p, i) => { this.line(ctx, pose.C, p, color, 1, ghost ? [3, 5] : [], ghost ? 0.65 : 0.28); this.line(ctx, p, corners[(i + 1) % 4], color, 1, ghost ? [3, 5] : [], ghost ? 0.65 : 0.45); });
      this.line(ctx, pose.C, V.add(pose.C, mv(pose.A, [0, 0, 1.1])), color, 2, ghost ? [2, 3] : []);
    }
    draw(state) {
      const { ctx, width, height } = setup(this.canvas); this.width = width; this.height = height;
      ctx.fillStyle = '#0d202b'; ctx.fillRect(0, 0, width, height);
      const background = ctx.createLinearGradient(0, 0, 0, height); background.addColorStop(0, '#102b38'); background.addColorStop(1, '#0b1922'); ctx.fillStyle = background; ctx.fillRect(0, 0, width, height);
      const sample = state.current, o = sample.observation, flags = state.flags;
      this.fovWarning = false;
      const maxZ = clamp(Math.ceil((o.truthLeft[2] + 8) / 5) * 5, 20, 100), spacing = maxZ > 40 ? 5 : 2;
      for (let x = -12; x <= 12; x += 2) this.line(ctx, [x, 4, -4], [x, 4, maxZ], '#557580', 1, [], 0.18);
      for (let z = -4; z <= maxZ; z += spacing) this.line(ctx, [-12, 4, z], [12, 4, z], '#557580', 1, [], 0.18);
      if (flags.trails) {
        const history = state.history.slice(-180);
        for (let i = 1; i < history.length; i++) {
          this.line(ctx, history[i - 1].truth_W_m, history[i].truth_W_m, COLORS.truth, 1.2, [], 0.4);
          if (history[i - 1].estimate_W_m && history[i].estimate_W_m) this.line(ctx, history[i - 1].estimate_W_m, history[i].estimate_W_m, COLORS.estimate, 1.2, [], 0.6);
        }
      }
      if (state.cloud && flags.cloud) state.cloud.points.forEach((p) => this.dot(ctx, p, COLORS.estimate, 2, false, 0.28));
      for (const [name, pose] of [['left', o.left], ['right', o.right]]) {
        if (flags.frusta) this.frustum(ctx, pose, COLORS[name]);
        this.dot(ctx, pose.C, COLORS[name], state.selected === name ? 7 : 5, true);
      }
      if (state.config.calibration && sample.assumedLeft && flags.frusta) this.frustum(ctx, sample.assumedLeft, '#ffda89', true);
      if (sample.assumedRight && (state.config.calibration || Math.abs(state.config.errors.yawDeg) > 1e-12 || Math.abs(state.config.errors.baselinePct) > 1e-12 || Math.abs(state.config.errors.focalPct) > 1e-12)) {
        if (flags.frusta) this.frustum(ctx, sample.assumedRight, '#ffda89', true);
        this.dot(ctx, sample.assumedRight.C, '#ffda89', 4, true);
      }
      let raysClipped = false;
      if (flags.rays) {
        if (sample.inverse) {
          const aWorld = mv(o.left.A, sample.inverse.a), bWorld = mv(o.left.A, sample.inverse.b);
          const cRight = sample.assumedRight ? sample.assumedRight.C : o.right.C;
          const limit = Math.max(12, V.norm(V.sub(o.truthLeft, o.left.C)) * 1.3);
          const safeEnd = (origin, direction, point) => {
            if (point && V.norm(V.sub(point, origin)) < limit * 3) return point;
            if (point) raysClipped = true;
            return V.add(origin, V.scale(direction, limit));
          };
          this.line(ctx, o.left.C, safeEnd(o.left.C, aWorld, sample.qLWorld), COLORS.left, 2.1);
          this.line(ctx, cRight, safeEnd(cRight, bWorld, sample.qRWorld), COLORS.right, 2.1, [7, 4]);
          if (sample.pointWorld) { this.line(ctx, sample.qLWorld, sample.qRWorld, COLORS.warning, 2.5); this.dot(ctx, sample.qLWorld, COLORS.left, 3); this.dot(ctx, sample.qRWorld, COLORS.right, 3, true); }
        } else {
          for (const [name, pose] of [['left', sample.assumedLeft || o.left], ['right', sample.assumedRight || o.right]]) if (o.samples[name].available) {
            try { const ray = V.unit(mv(pose.A, M.G.ray(o.samples[name].pixel, pose.K))); this.line(ctx, pose.C, V.add(pose.C, V.scale(ray, 12)), COLORS[name], 1, [3, 6], 0.45); }
            catch (error) { if (error.code !== 'UNDISTORTION_FAILED') throw error; }
          }
        }
      }
      this.dot(ctx, o.truthLeft, COLORS.truth, state.selected === 'target' ? 7 : 5);
      if (state.config.errors.delayMs > 0 && V.norm(V.sub(o.truthLeft, o.truthRight)) > 1e-7) { this.dot(ctx, o.truthRight, COLORS.right, 4); this.label(ctx, o.truthRight, 'R의 과거 표적', COLORS.right, 12, 29); }
      if (sample.pointWorld) {
        this.dot(ctx, sample.pointWorld, COLORS.estimate, 5, true);
        this.line(ctx, o.truthLeft, sample.pointWorld, COLORS.estimate, 1.3, [2, 3]);
        const p = this.project(sample.pointWorld), truth = this.project(o.truthLeft);
        if (sample.error < 1e-8 && p && truth && Math.hypot(p.x - truth.x, p.y - truth.y) < 12) this.label(ctx, o.truthLeft, '참값 ≈ 복원', COLORS.truth);
        else { this.label(ctx, o.truthLeft, '참값 P', COLORS.truth); this.label(ctx, sample.pointWorld, '복원 P̂', COLORS.estimate, 10, 22); }
      } else this.label(ctx, o.truthLeft, '참값 P', COLORS.truth);
      const l = this.project(o.left.C), r = this.project(o.right.C), nearby = l && r && Math.hypot(l.x - r.x, l.y - r.y) < 35;
      this.label(ctx, o.left.C, 'L', COLORS.left, -25, nearby ? -18 : 20); this.label(ctx, o.right.C, 'R', COLORS.right, 12, nearby ? 28 : 20);
      const estimateScreen = sample.pointWorld ? this.project(sample.pointWorld) : null;
      const outsideView = sample.pointWorld && (!estimateScreen || estimateScreen.x < 0 || estimateScreen.x > width || estimateScreen.y < 0 || estimateScreen.y > height);
      if (raysClipped || outsideView) {
        ctx.fillStyle = COLORS.warning; ctx.font = '11px "Noto Sans CJK KR",sans-serif';
        ctx.fillText(raysClipped ? '원거리 복원점 · 광선 일부만 표시' : '복원점이 현재 3D 보기 밖에 있습니다', 13, 62);
      }
      if (this.fovWarning) { ctx.fillStyle = COLORS.warning; ctx.font = '11px "Noto Sans CJK KR",sans-serif'; ctx.fillText('영상 모서리 왜곡 역보정 실패 · 원뿔 생략', 13, 79); }
      const basis = viewBasis(this.view), center = [45, height - 43];
      [[1, 0, 0], [0, 1, 0], [0, 0, 1]].forEach((axis, i) => {
        const end = [center[0] + V.dot(axis, basis.right) * 25, center[1] + V.dot(axis, basis.down) * 25];
        ctx.strokeStyle = [COLORS.left, COLORS.warning, COLORS.truth][i]; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(...center); ctx.lineTo(...end); ctx.stroke(); ctx.font = '10px sans-serif'; ctx.fillStyle = ctx.strokeStyle; ctx.fillText(['X', 'Y', 'Z'][i], end[0] + 3, end[1] + 3);
      });
      ctx.fillStyle = '#8fa8b2'; ctx.font = '10px "Noto Sans CJK KR", sans-serif'; ctx.fillText('W: [오른쪽, 아래, 앞] m · 기준 격자 Y=4 m', 12, height - 10);
    }
    hit(x, y, sample) {
      return [['target', sample.observation.truthLeft], ['left', sample.observation.left.C], ['right', sample.observation.right.C]].map(([name, p]) => ({ name, p: this.project(p) })).filter((q) => q.p && Math.hypot(q.p.x - x, q.p.y - y) < 16).sort((a, b) => a.p.depth - b.p.depth)[0]?.name || null;
    }
  }
  function drawCamera(canvas, pose, sample, truth) {
    const { ctx, width, height } = setup(canvas), sx = width / pose.K.width, sy = height / pose.K.height;
    ctx.fillStyle = '#102630'; ctx.fillRect(0, 0, width, height);
    const segment = (a, b, color, alpha = 1) => {
      const subdivisions = (pose.K.distortion || []).some(v => Math.abs(v) > 1e-15) ? 10 : 1;
      ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = 1; ctx.beginPath(); let previous = null;
      for (let i = 0; i <= subdivisions; i++) {
        const p = M.project(V.add(a, V.scale(V.sub(b, a), i / subdivisions)), pose);
        if (!p.pixel || p.local[2] <= 0.1) { previous = null; continue; }
        const point = [p.pixel[0] * sx, p.pixel[1] * sy]; if (previous) ctx.lineTo(...point); else ctx.moveTo(...point); previous = point;
      }
      ctx.stroke(); ctx.restore();
    };
    for (let x = -10; x <= 10; x += 2) segment([x, 4, 0.2], [x, 4, 80], '#6d8e98', 0.3);
    for (let z = 2; z <= 80; z += 4) segment([-10, 4, z], [10, 4, z], '#6d8e98', 0.3);
    const size = 0.15;
    const corners = [-1, 1].flatMap((x) => [-1, 1].flatMap((y) => [-1, 1].map((z) => V.add(truth, [x * size, y * size, z * size]))));
    for (let i = 0; i < corners.length; i++) for (let j = i + 1; j < corners.length; j++) if ((i ^ j) === 1 || (i ^ j) === 2 || (i ^ j) === 4) segment(corners[i], corners[j], COLORS.truth, 0.85);
    ctx.save(); ctx.strokeStyle = '#6e8b96'; ctx.globalAlpha = 0.4; ctx.setLineDash([3, 5]); ctx.beginPath(); ctx.moveTo(pose.K.cx * sx, 0); ctx.lineTo(pose.K.cx * sx, height); ctx.moveTo(0, pose.K.cy * sy); ctx.lineTo(width, pose.K.cy * sy); ctx.stroke(); ctx.restore();
    if (sample.visible && sample.ideal) {
      const x = sample.ideal[0] * sx, y = sample.ideal[1] * sy;
      const glow = ctx.createRadialGradient(x, y, 0, x, y, 9); glow.addColorStop(0, '#66e5c5'); glow.addColorStop(1, '#66e5c500'); ctx.fillStyle = glow; ctx.fillRect(x - 9, y - 9, 18, 18);
      ctx.fillStyle = COLORS.truth; ctx.beginPath(); ctx.arc(x, y, 2, 0, 2 * Math.PI); ctx.fill();
    }
    if (sample.pixel && M.inFrame(sample.pixel, pose.K)) {
      const x = sample.pixel[0] * sx, y = sample.pixel[1] * sy;
      ctx.strokeStyle = '#ffd78a'; ctx.lineWidth = 1.2; ctx.strokeRect(x - 5, y - 5, 10, 10); ctx.beginPath(); ctx.moveTo(x - 9, y); ctx.lineTo(x + 9, y); ctx.moveTo(x, y - 9); ctx.lineTo(x, y + 9); ctx.stroke();
    }
    ctx.fillStyle = '#96adb4'; ctx.font = '10px sans-serif'; ctx.fillText('u →', width - 32, 13); ctx.fillText('v ↓', 8, height - 9);
    if (!sample.available) { ctx.fillStyle = 'rgba(8,20,27,.75)'; ctx.fillRect(0, 0, width, height); ctx.fillStyle = '#d7c394'; ctx.font = '12px "Noto Sans CJK KR",sans-serif'; ctx.textAlign = 'center'; ctx.fillText(sample.reason === 'behind_camera' ? '표적이 카메라 뒤에 있습니다' : '현재 표적 관측이 없습니다', width / 2, height / 2); }
    return { x: 0, y: 0, width, height };
  }
  function drawChart(canvas, history) {
    const { ctx, width, height } = setup(canvas), pad = { left: 52, right: 15, top: 20, bottom: 30 };
    ctx.fillStyle = '#f7faf8'; ctx.fillRect(0, 0, width, height);
    const times = history.map((r) => r.time_s), values = history.flatMap((r) => [r.error_m, r.gap_m]).filter((v) => v !== null && Number.isFinite(v));
    const lo = times.length ? Math.min(...times) : 0, hi = Math.max(lo + 1, times.length ? Math.max(...times) : 1), max = Math.max(0.05, ...values) * 1.1;
    const x = (t) => pad.left + (t - lo) / (hi - lo) * (width - pad.left - pad.right), y = (n) => height - pad.bottom - n / max * (height - pad.top - pad.bottom);
    ctx.font = '10px "Noto Sans CJK KR",sans-serif'; ctx.fillStyle = '#667c81'; ctx.strokeStyle = '#dce5e2'; ctx.lineWidth = 1;
    for (let i = 0; i < 3; i++) { const value = max * i / 2; ctx.beginPath(); ctx.moveTo(pad.left, y(value)); ctx.lineTo(width - pad.right, y(value)); ctx.stroke(); ctx.textAlign = 'right'; ctx.fillText(value >= 1000 ? value.toExponential(1) : value.toFixed(value < 0.1 ? 3 : 2), pad.left - 7, y(value) + 3); }
    for (let i = 0; i < 3; i++) { const t = lo + (hi - lo) * i / 2; ctx.textAlign = 'center'; ctx.fillText(t.toFixed(1), x(t), height - 12); }
    ctx.textAlign = 'left'; ctx.fillText('오차 / gap (m)', 7, 12); ctx.textAlign = 'right'; ctx.fillText('sim t (s)', width - 4, height - 2);
    for (const [key, color, dash] of [['error_m', '#c94479', []], ['gap_m', '#237ca3', [5, 3]]]) {
      ctx.strokeStyle = color; ctx.lineWidth = 1.6; ctx.setLineDash(dash); ctx.beginPath(); let continuing = false;
      for (const row of history) { const value = row[key]; if (value === null || !Number.isFinite(value)) { continuing = false; continue; } const p = [x(row.time_s), y(value)]; if (continuing) ctx.lineTo(...p); else ctx.moveTo(...p); continuing = true; }
      ctx.stroke(); ctx.setLineDash([]);
    }
    history.filter((r) => r.estimate_W_m === null).forEach((r) => { ctx.strokeStyle = '#bd8c2c'; ctx.beginPath(); ctx.moveTo(x(r.time_s), height - pad.bottom - 4); ctx.lineTo(x(r.time_s), height - pad.bottom + 2); ctx.stroke(); });
  }
  const api = { Viewer, drawCamera, drawChart, viewBasis, screenProject, screenRay, intersectZ, COLORS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else global.TriangulationSimulatorRender = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
