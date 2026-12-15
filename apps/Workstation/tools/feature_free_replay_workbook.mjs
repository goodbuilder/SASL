// Formula-traceable companion report. Uses the provided artifact-tool runtime.
// Inference, geometry replay and source recordings are fixed external inputs;
// counts, rates, median/percentile timing and comparisons recalculate in Excel.
import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";
import { Workbook, SpreadsheetFile } from "@oai/artifact-tool";

const run = path.resolve(process.argv[2] || "outputs/feature_free_replay_20261107");
const output = path.join(run, "feature_free_comparison.xlsx");
const source = async relative => JSON.parse(await fs.readFile(path.join(run, relative), "utf8"));
const hash = async relative => crypto.createHash("sha256").update(await fs.readFile(path.join(run, relative))).digest("hex");
const lines = async relative => (await fs.readFile(path.join(run, relative), "utf8")).trim().split("\n").filter(Boolean).map(JSON.parse);
const summary = await source("full/comparison_summary.json");
const config = await source("full/benchmark_config.json");
const environment = await source("full/execution_environment.json");
const replay = await source("replay/replay_summary.json");
const pairRecords = await lines("full/pair_comparison.jsonl");
const predictions = await lines("full/predictions.jsonl");
const sizes = summary.sizes;
if (sizes.length !== 4 || sizes.join(",") !== "416,640,960,1280") throw Error("This report expects the declared four input sizes");
if (summary.gt_state !== "not_connected") throw Error("Review the report's accuracy wording for changed GT state");

const wb = Workbook.create();
const sheets = Object.fromEntries(["Summary", "PairData", "Timing", "FormulaMap"].map(name => [name, wb.worksheets.add(name)]));
const font = "Noto Sans CJK KR";
const dark = "#263C53", pale = "#E9EEF3", body = "#17212B", formula = "#17513E";
function formatSheet(sheet, range) {
  sheet.showGridLines = false;
  sheet.getRange(range).format.font = { name: font, size: 10, color: body };
  sheet.getRange(range).format.rowHeight = 21;
  sheet.getRange(range).format.verticalAlignment = "center";
}
function header(sheet, range) {
  sheet.getRange(range).format = { fill: dark, font: { name: font, size: 10, bold: true, color: "#FFFFFF" },
    horizontalAlignment: "center", verticalAlignment: "center", wrapText: true, rowHeight: 34 };
}
function section(sheet, address, title) {
  sheet.getRange(address).values = [[title]];
  sheet.getRange(address).format.font = { name: font, size: 11, bold: true, color: dark };
}

const main = sheets.Summary, pairs = sheets.PairData, timing = sheets.Timing, map = sheets.FormulaMap;
formatSheet(main, "A1:H44");
main.tabColor = dark;
main.getRange("A:A").format.columnWidth = 33;
main.getRange("B:G").format.columnWidth = 16;
main.getRange("H:H").format.columnWidth = 3;
main.getRange("A2").values = [["YOLO 입력 크기 비교"]];
main.getRange("A2").format.font = { name: font, size: 16, bold: true, color: dark };
main.getRange("A3:G3").format.borders = { bottom: { style: "thin", color: "#A9B6C4" } };
main.getRange("A4").values = [[`${summary.pairs.toLocaleString()} pair, ${summary.unique_images.toLocaleString()} 고유 이미지, 동일 가중치·FP32`]];
main.getRange("A5").values = [["독립 GT 미연결. 검출·출력 변화는 정확도 개선율이 아닙니다."]];
main.getRange("A6").values = [["기존 검출·pair 선택을 통과해 저장된 영상에 한정한 비교입니다."]];

section(main, "A7", "검출과 좌우 클래스 일치");
main.getRange("A8:G8").values = [["입력 크기", "pair 수", "양쪽 검출", "좌우 class 일치", "class 일치율", "원래 box 연관", "box 연관율"]];
header(main, "A8:G8");
section(main, "A15", "단일 이미지 예측 시간");
main.getRange("A16:F16").values = [["입력 크기", "고유 이미지 수", "중앙값 (ms)", "P95 (ms)", "최댓값 (ms)", "416 대비 배수"]];
header(main, "A16:F16");
section(main, "A23", "저장된 계산의 수치 재현");
main.getRange("A24:F24").values = [["기하 자료", "방법", "방법별 결과 수", "bit 동일", "양쪽 전방 깊이", "최대 재현 차이 (m)"]];
header(main, "A24:F24");
main.getRange("A31").values = [["전방 깊이는 기하 진단입니다. 실제 위치 정확도를 뜻하지 않습니다."]];
main.getRange("A32").values = [["시간은 GPU 동기화된 predict 벽시계 값이며 읽기·해시·decode는 제외합니다."]];
main.getRange("A34").values = [["기존 box와의 연관 IoU 기준"]];
main.getRange("B34").values = [[summary.association_iou]];
main.getRange("A35").values = [["연관 기준은 과거 검출 box를 사용하며 정답 라벨이 아닙니다."]];
main.getRange("A37").values = [[`실행 장치: ${environment.executions[0].gpu_name}; conf=${config.confidence}, IoU=${config.iou}`]];
main.getRange("A38").values = [["원본·Reverse 수정본은 같은 관측입니다. pair 수를 합쳐 늘리지 않습니다."]];

const pairRows = pairRecords.map(row => [row.session, row.pair_sequence, row.imgsz,
  row.sides.left.detected ? 1 : 0, row.sides.right.detected ? 1 : 0,
  row.sides.left.chosen?.class_id ?? null, row.sides.right.chosen?.class_id ?? null,
  row.sides.left.overlap_with_recorded_box, row.sides.right.overlap_with_recorded_box]);
const pairEnd = pairRows.length + 1;
formatSheet(pairs, `A1:L${pairEnd}`);
pairs.getRange("A1:L1").values = [["세션", "pair 순번", "입력 크기", "좌 검출", "우 검출", "좌 class", "우 class", "좌 IoU", "우 IoU", "양쪽 검출", "class 일치", "기존 box 연관"]];
pairs.getRange(`A2:I${pairEnd}`).values = pairRows;
pairs.getRange("J2").formulas = [["=IF(AND(D2=1,E2=1),1,0)"]];
pairs.getRange(`J2:J${pairEnd}`).fillDown();
pairs.getRange("K2").formulas = [["=IF(J2=1,IF(F2=G2,1,0),0)"]];
pairs.getRange(`K2:K${pairEnd}`).fillDown();
pairs.getRange("L2").formulas = [["=IF(AND(J2=1,H2>=Summary!$B$34,I2>=Summary!$B$34),1,0)"]];
pairs.getRange(`L2:L${pairEnd}`).fillDown();
pairs.getRange("A:A").format.columnWidth = 38;
pairs.getRange("B:L").format.columnWidth = 13;
pairs.getRange(`B2:L${pairEnd}`).setNumberFormat("0");
pairs.getRange(`H2:I${pairEnd}`).setNumberFormat("0.000");
pairs.getRange(`J2:L${pairEnd}`).format.font.color = formula;
header(pairs, "A1:L1");
pairs.freezePanes.freezeRows(1);
pairs.freezePanes.freezeColumns(2);

const imagePredictions = new Map();
for (const row of predictions) {
  if (!imagePredictions.has(row.image_sha256)) imagePredictions.set(row.image_sha256, {});
  imagePredictions.get(row.image_sha256)[row.imgsz] = row.predict_wall_ms ?? null;
}
const timeRows = [...imagePredictions.entries()].sort(([a], [b]) => a.localeCompare(b)).map(([sha, values]) => [sha, ...sizes.map(size => values[size] ?? null)]);
const timeEnd = timeRows.length + 1;
formatSheet(timing, `A1:E${timeEnd}`);
timing.getRange("A1:E1").values = [["이미지 SHA-256", ...sizes.map(size => `${size} 예측 시간 (ms)`)]];
timing.getRange(`A2:E${timeEnd}`).values = timeRows;
timing.getRange("A:A").format.columnWidth = 72;
timing.getRange("B:E").format.columnWidth = 20;
timing.getRange(`B2:E${timeEnd}`).setNumberFormat("0.000");
header(timing, "A1:E1");
timing.freezePanes.freezeRows(1);
timing.freezePanes.freezeColumns(1);

for (let index = 0; index < sizes.length; index++) {
  const size = sizes[index], r = 9 + index, t = 17 + index;
  main.getRange(`A${r}`).values = [[size]];
  main.getRange(`B${r}:G${r}`).formulas = [[
    `=COUNTIFS(PairData!$C$2:$C$${pairEnd},A${r})`,
    `=SUMIFS(PairData!$J$2:$J$${pairEnd},PairData!$C$2:$C$${pairEnd},A${r})`,
    `=SUMIFS(PairData!$K$2:$K$${pairEnd},PairData!$C$2:$C$${pairEnd},A${r})`,
    `=IF(B${r}=0,"n.a.",D${r}/B${r})`,
    `=SUMIFS(PairData!$L$2:$L$${pairEnd},PairData!$C$2:$C$${pairEnd},A${r})`,
    `=IF(B${r}=0,"n.a.",F${r}/B${r})`]];
  const column = String.fromCharCode(66 + index);
  main.getRange(`A${t}`).values = [[size]];
  main.getRange(`B${t}:F${t}`).formulas = [[
    `=COUNT(Timing!${column}2:${column}${timeEnd})`,
    `=MEDIAN(Timing!${column}2:${column}${timeEnd})`,
    `=PERCENTILE(Timing!${column}2:${column}${timeEnd},0.95)`,
    `=MAX(Timing!${column}2:${column}${timeEnd})`,
    `=IF($C$17=0,"n.a.",C${t}/$C$17)`]];
}
main.getRange("B9:D12").setNumberFormat("#,##0");
main.getRange("F9:F12").setNumberFormat("#,##0");
main.getRange("E9:E12").setNumberFormat("0.0%");
main.getRange("G9:G12").setNumberFormat("0.0%");
main.getRange("B17:B20").setNumberFormat("#,##0");
main.getRange("C17:F20").setNumberFormat("0.00");
main.getRange("B9:G12").format.font.color = formula;
main.getRange("B17:F20").format.font.color = formula;
main.getRange("B34").setNumberFormat("0.00");
const replayRows = Object.entries(replay.groups).map(([key, g]) => [
  key.startsWith("original/") ? "원본" : "Reverse 수정본",
  key.endsWith("pixhawk_rtk_live") ? "Pixhawk RTK" : "Baseline Yaw90",
  g.outcomes, g.bit_equal, g.both_forward, g.max_abs_difference_m]);
main.getRange("A25:F28").values = replayRows;
main.getRange("C25:E28").setNumberFormat("#,##0");
main.getRange("F25:F28").setNumberFormat("0.000000");
main.getRange("A40").values = [["재생 값과 모델 추론은 코드에서 생성한 고정 입력입니다."]];
main.getRange("A41").values = [["검출 집계·비율·시간 통계는 이 파일의 수식으로 다시 계산됩니다."]];

const codeSource = "tools/feature_free_replay_benchmark.py";
const sourceHashes = await Promise.all(["full/predictions.jsonl", "full/pair_comparison.jsonl", "full/comparison_summary.json", "replay/replay_summary.json", "full/benchmark_config.json", "full/execution_environment.json"].map(async name => [name, await hash(name)]));
const mapRows = [
  ["pair별 양쪽 검출", `PairData!J2:J${pairEnd}`, "0/1", "pair_comparison.jsonl sides.detected", "compare_predictions", "IF(AND(left=1,right=1),1,0)", "수식 재계산"],
  ["pair별 class 일치", `PairData!K2:K${pairEnd}`, "0/1", "pair_comparison.jsonl sides.chosen.class_id", "compare_predictions", "양쪽 검출일 때 left_class=right_class", "수식 재계산"],
  ["과거 box 연관", `PairData!L2:L${pairEnd}`, "0/1", "pair_comparison.jsonl overlap_with_recorded_box", "box_iou / compare_predictions", "양쪽 검출 및 양쪽 IoU>=Summary!B34", "수식 재계산, 정답 아님"],
  ["검출·class 수와 비율", "Summary!B9:G12", "pair / 비율", "PairData의 입력 크기 및 J:L", "compare_predictions.groups", "COUNTIFS / SUMIFS / 분자÷분모", "수식 재계산"],
  ["추론 시간 중앙값", "Summary!C17:C20", "ms/image", "predictions.jsonl predict_wall_ms", "benchmark.predict", "MEDIAN(Timing의 크기별 열)", "통계 수식, 추론은 고정"],
  ["추론 시간 P95", "Summary!D17:D20", "ms/image", "predictions.jsonl predict_wall_ms", "quantile", "PERCENTILE(range,0.95), 선형 보간", "통계 수식, 추론은 고정"],
  ["추론 시간 최대", "Summary!E17:E20", "ms/image", "predictions.jsonl predict_wall_ms", "compare_predictions", "MAX(Timing의 크기별 열)", "통계 수식"],
  ["416 대비 시간 배수", "Summary!F17:F20", "배", "크기별 시간 중앙값", "보고서 계산", "크기별 중앙값÷416 중앙값", "수식 재계산"],
  ["저장 계산 재생", "Summary!A25:F28", "결과수 / m", "replay/replay_summary.json groups", "feature_free_replay_geometry.compare_recorded", "기존 광선 kernel / float.hex 비교", "고정 코드 결과, Excel에서 광선 재생 안 함"],
  ["검출 box와 class", `PairData!D2:I${pairEnd}`, "native px / class ID", "predictions.jsonl 및 pair_comparison.jsonl", "YOLO / highest confidence / box_iou", "기존 .pt의 FP32 CUDA 추론", "고정 코드 입력, 정답 아님"],
  ["프레임별 시간", `Timing!B2:E${timeEnd}`, "ms/image", "full/predictions.jsonl", "CUDA synchronize + perf_counter", "predict 앞뒤 벽시계 차이×1000", "고정 측정값"],
  ["3D 출력 변화", "외부 pair_comparison.jsonl methods", "m", "동일 frozen R,T,K,D와 새 box 중심", "feature_free_replay_geometry.geometry_change", "동일 attempt FRD 출력 차이의 norm", "고정 코드 결과, GT 오차 아님"],
  ["코드 경로", "전체", "소스", codeSource, "구현 SHA는 benchmark_config.json", "변경 후 재실행은 별도 실험", "기존 kernel·앱 설정 변경 없음"],
  ...sourceHashes.map(([name, digest]) => ["입력 파일 SHA-256", "전체", "SHA-256", name, digest, "입력 파일 바이트 SHA-256", "고정 provenance"]),
  ["모델 SHA-256", "전체", "SHA-256", config.weights_name, config.weights_sha256, "모델 입력 바이트 SHA-256", "고정 provenance"],
  ["범위·상태", "전체", "조건", `${summary.pairs} pair / ${summary.unique_images} 고유 이미지`, "GT not_connected", "원본과 수정본은 같은 관측", "2km/30m 정확도는 미검증"],
];
const benchmarkCode = (await fs.readFile(new URL("./feature_free_replay_benchmark.py", import.meta.url), "utf8")).split("\n");
const geometryCode = (await fs.readFile(new URL("./feature_free_replay_geometry.py", import.meta.url), "utf8")).split("\n");
const dataCode = (await fs.readFile(new URL("./feature_free_replay_data.py", import.meta.url), "utf8")).split("\n");
const location = (filename, code, pattern) => `${filename}:${code.findIndex(line => line.includes(pattern)) + 1}`;
for (const index of [0, 1, 2, 3, 4, 6, 9]) mapRows[index][4] = location("tools/feature_free_replay_benchmark.py", benchmarkCode, index === 4 ? "def predict(" : "def compare_predictions(");
mapRows[5][4] = location("tools/feature_free_replay_data.py", dataCode, "def quantile(");
mapRows[8][4] = location("tools/feature_free_replay_geometry.py", geometryCode, "def compare_recorded(");
mapRows[10][4] = location("tools/feature_free_replay_benchmark.py", benchmarkCode, "def predict(");
mapRows[11][4] = location("tools/feature_free_replay_geometry.py", geometryCode, "def geometry_change(");
for (const [index, sheet, cell] of [[0, pairs, "J2"], [1, pairs, "K2"], [2, pairs, "L2"],
  [3, main, "D9"], [4, main, "C17"], [5, main, "D17"], [6, main, "E17"], [7, main, "F17"]]) {
  mapRows[index][5] = "'" + sheet.getRange(cell).formulas[0][0];
}
formatSheet(map, `A1:G${mapRows.length + 1}`);
map.getRange("A1:G1").values = [["계산/입력", "셀 또는 범위", "단위", "원본 입력", "함수·알고리즘·SHA", "계산식", "재계산 범위"]];
map.getRange(`A2:G${mapRows.length + 1}`).values = mapRows;
map.getRange("A:A").format.columnWidth = 25;
map.getRange("B:B").format.columnWidth = 28;
map.getRange("C:C").format.columnWidth = 14;
map.getRange("D:G").format.columnWidth = 48;
map.getRange(`A2:G${mapRows.length + 1}`).format.wrapText = true;
map.getRange(`A2:G${mapRows.length + 1}`).format.rowHeight = 48;
header(map, "A1:G1");
map.freezePanes.freezeRows(1);

wb.recalculate();
const check = [];
for (let index = 0; index < sizes.length; index++) {
  const size = sizes[index], expected = summary.groups[String(size)];
  const actual = main.getRange(`B${9 + index}:G${9 + index}`).values[0];
  const wanted = [expected.pairs, expected.both_detected_pairs, expected.same_class_pairs,
    expected.same_class_pairs / expected.pairs, expected.both_historical_box_associated_pairs,
    expected.both_historical_box_associated_pairs / expected.pairs];
  for (let j = 0; j < actual.length; j++) if (typeof actual[j] !== "number" || Math.abs(actual[j] - wanted[j]) > 1e-12) throw Error(`Count/rate mismatch size=${size} column=${j}: ${actual[j]} vs ${wanted[j]}`);
  const times = main.getRange(`B${17 + index}:E${17 + index}`).values[0];
  const expectedTimes = summary.predict_wall_ms[String(size)];
  const targets = [expectedTimes.n, expectedTimes.median, expectedTimes.p95, expectedTimes.maximum];
  for (let j = 0; j < times.length; j++) if (typeof times[j] !== "number" || Math.abs(times[j] - targets[j]) > 1e-9) throw Error(`Timing mismatch size=${size} column=${j}: ${times[j]} vs ${targets[j]}`);
  check.push({ size, counts: actual, timing: times });
}

// Verify live formula dependencies, then restore all raw imported values.
const perturbIndex = pairRows.findIndex(row => row[2] === 416 && row[3] === 1 && row[4] === 1 && row[5] === row[6]);
const perturbRow = perturbIndex + 2;
const originalClass = pairs.getRange(`G${perturbRow}`).values[0][0];
const countBefore = main.getRange("D9").values[0][0];
pairs.getRange(`G${perturbRow}`).values = [[originalClass + 1000]];
wb.recalculate();
if (main.getRange("D9").values[0][0] !== countBefore - 1) throw Error("Class input did not recalculate the summary");
pairs.getRange(`G${perturbRow}`).values = [[originalClass]];
const originalTime = timing.getRange("B2").values[0][0];
const maxBefore = main.getRange("E17").values[0][0];
timing.getRange("B2").values = [[maxBefore + 100]];
wb.recalculate();
if (main.getRange("E17").values[0][0] !== maxBefore + 100) throw Error("Time input did not recalculate the maximum");
timing.getRange("B2").values = [[originalTime]];
wb.recalculate();
if (main.getRange("D9").values[0][0] !== countBefore || main.getRange("E17").values[0][0] !== maxBefore) throw Error("Temporary inputs not restored");

const formulaErrors = await wb.inspect({ kind: "match", searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!", options: { useRegex: true, maxResults: 40 }, maxChars: 3000 });
await fs.writeFile(path.join(run, "workbook_qa.json"), JSON.stringify({ check, live_input_perturbation: "passed and restored", formula_errors: formulaErrors.ndjson, sources: sourceHashes }, null, 2));
const renderSheets = new Set((process.argv[3] || "Summary,PairData,Timing,FormulaMap").split(","));
for (const [sheetName, range] of [["Summary", "A1:G42"], ["PairData", "A1:L9"], ["Timing", "A1:E9"], ["FormulaMap", "A1:G8"]]) {
  if (!renderSheets.has(sheetName)) continue;
  const preview = await wb.render({ sheetName, range, scale: 1.3, format: "png" });
  await fs.writeFile(path.join(run, `workbook_${sheetName}.png`), new Uint8Array(await preview.arrayBuffer()));
}
const file = await SpreadsheetFile.exportXlsx(wb);
await file.save(output);
console.log(JSON.stringify({ output, pair_rows: pairRows.length, image_rows: timeRows.length, check, live_input_perturbation: "passed and restored" }));
