"use strict";
(function () {
  const root = document.getElementById("sweep-lesson");
  const data = window.SWEEP_LESSON_DATA;
  const input = root.querySelector("#north-input");
  const output = root.querySelector("#stereo-output");
  const left = root.querySelector("#left-pixel");
  const right = root.querySelector("#right-pixel");
  const diagram = root.querySelector("#pixel-diagram");
  const fmt = (v, digits = 3) => v.toLocaleString("ko-KR", {minimumFractionDigits: digits, maximumFractionDigits: digits});
  function update() {
    try {
      const v = window.SweepLessonMath.stereoExample(Number(input.value), data);
      root.querySelector("#north-value").textContent = fmt(v.north, 0) + " m";
      const width = Math.min(664, diagram.getBoundingClientRect().width || 664);
      diagram.setAttribute("viewBox", "0 0 " + width + " 230");
      root.querySelector("#pixel-tracks").setAttribute("d", "M32 58H"+(width-32)+" M32 161H"+(width-32));
      root.querySelector("#pixel-centers").setAttribute("d", "M"+(width/2)+" 43V73 M"+(width/2)+" 146V176");
      root.querySelector("#image-size-label").setAttribute("x", width/2);
      const xx = u => 32 + u / 1280 * (width-64);
      left.setAttribute("cx", xx(v.left));
      right.setAttribute("cx", xx(v.right));
      root.querySelector("#left-value").textContent = "uL = " + fmt(v.left) + " px";
      root.querySelector("#right-value").textContent = "uR = " + fmt(v.right) + " px";
      output.textContent = "시차 " + fmt(v.disparity) + " px → 광학 깊이 " + fmt(v.depth) + " m → 복원한 전방 거리 " + fmt(v.recoveredNorth, 0) + " m";
      root.querySelector("#geometry-title").textContent = "전방 " + fmt(v.north, 0) + " m의 이상적 점을 본 좌우 픽셀";
      root.querySelector("#geometry-description").textContent = output.textContent;
    } catch (e) {
      output.textContent = e.message;
    }
  }
  input.addEventListener("input", update);
  root.querySelector("#reset-example").addEventListener("click", () => {input.value = "400";update();});
  new ResizeObserver(update).observe(diagram);
  update();
})();
