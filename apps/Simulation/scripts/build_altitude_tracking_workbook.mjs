import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const [inputPath, outputDir] = process.argv.slice(2);
if (!inputPath || !outputDir) throw new Error('Usage: builder input.json output-directory');
const input = JSON.parse(await fs.readFile(inputPath, 'utf8'));
const wb = Workbook.create();
const summary = wb.worksheets.add('고도 비교');
const data = wb.worksheets.add('계산');
const map = wb.worksheets.add('Formula Map');
const font = 'Noto Sans CJK KR';
const header = { fill: '#243B53', font: { name: font, size: 10, bold: true, color: '#FFFFFF' },
  horizontalAlignment: 'center', verticalAlignment: 'center', wrapText: true, rowHeight: 38 };
for (const sheet of [summary, data, map]) sheet.showGridLines = false;
summary.tabColor = '#243B53';

const raw = [], formulas = [], extra = [], blocks = [];
for (const run of input.runs) {
  const start = raw.length+2;
  for (const item of run.rows) {
    const r = raw.length+2;
    raw.push([run.run_id, item.elapsed_s, item.planned_up_m, item.gt_before_up_m,
      item.gt_after_up_m, item.gt_alpha, item.origin_up_m, item.px4_local_down_m,
      item.px4_down_speed_mps, item.command_down_speed_mps]);
    formulas.push([
      `=IF(COUNT(D${r}:F${r})=3,D${r}+(E${r}-D${r})*F${r},"")`,
      `=IF(COUNT(G${r}:H${r})=2,G${r}-H${r},"")`,
      `=IF(AND(ISNUMBER(K${r}),ISNUMBER(C${r})),K${r}-C${r},"")`,
      `=IF(AND(ISNUMBER(L${r}),ISNUMBER(C${r})),L${r}-C${r},"")`,
      `=IF(AND(ISNUMBER(L${r}),ISNUMBER(K${r})),L${r}-K${r},"")`,
      `=IF(ISNUMBER(M${r}),M${r}^2,"")`, `=IF(ISNUMBER(N${r}),N${r}^2,"")`,
      `=IF(ISNUMBER(O${r}),O${r}^2,"")`,
    ]);
    extra.push([item.segment, item.px4_clock_proxy_age_ms, item.px4_raw_match ? 1 : 0]);
  }
  blocks.push({run, start, end: raw.length+1});
}
const end = raw.length+1;
data.getRange(`A1:U${end}`).format.font = { name: font, size: 10 };
data.getRange(`A1:U${end}`).format.verticalAlignment = 'center';
data.getRange(`A1:U${end}`).format.columnWidth = 17;
data.getRange(`A1:A${end}`).format.columnWidth = 23;
data.getRange('A1:U1').values = [[
  '실행 ID','경과시간 (s)','계획 Up (m)','GT 이전 Up (m)','GT 이후 Up (m)','GT 보간계수',
  '원점 Up (m)','PX4 local Down (m)','PX4 하강속도 (m/s)','명령 하강속도 (m/s)',
  'GT 보간 Up (m)','PX4 환산 Up (m)','GT−계획 (m)','PX4−계획 (m)','PX4−GT (m)',
  'GT 오차 제곱 (m²)','PX4 오차 제곱 (m²)','PX4−GT 제곱 (m²)',
  '비행 구간','최근 clock 차이 (ms)','원시 PX4 일치 (1/0)']];
data.getRange('A1:U1').format = header;
data.getRange(`A2:J${end}`).values = raw;
data.getRange(`K2:R${end}`).formulas = formulas;
data.getRange(`S2:U${end}`).values = extra;
data.getRange(`B2:R${end}`).setNumberFormat('0.000000');
data.getRange(`T2:U${end}`).setNumberFormat('0');
data.freezePanes.freezeRows(1);
data.freezePanes.freezeColumns(1);

summary.getRange('A1:H43').format.font = { name: font, size: 10 };
summary.getRange('A1:H43').format.rowHeight = 24;
summary.getRange('A1:H43').format.columnWidth = 22;
summary.getRange('A1:A43').format.columnWidth = 25;
summary.getRange('A2').values = [['고도 추종과 PX4 관측 비교']];
summary.getRange('A2').format.font = { name: font, size: 16, bold: true };
summary.getRange('A4:H6').values = [
  ['범위','G0 P0·V0',null,'각 5회',null,'단위: m',null,null],
  ['시간 비교','GT는 시각 보간',null,'PX4는 최신 관측',null,'취득시각 미확인',null,null],
  ['기준점','base_link 원점',null,'세계 ENU Up',null,'양수: 계획보다 높음',null,null]];
summary.getRange('A8:H8').values = [['실행','GT 유효 표본','GT−계획 RMSE (m)','PX4−계획 RMSE (m)',
  'PX4−GT RMS (m)','GT−계획 평균 (m)','최대 GT 오차 (m)','원시 PX4 일치율']];
summary.getRange('A8:H8').format = header;
summary.getRange('A25').values = [['정속 구간 하강속도']];
summary.getRange('A25').format.font = { name: font, size: 14, bold: true };
summary.getRange('A27:H27').values = [['실행','명령 평균 (m/s)','PX4 평균 (m/s)','GT 구간평균 (m/s)',
  '명령−PX4 (m/s)','정속 구간 길이 (s)','clock 차이 최소 (ms)','clock 차이 최대 (ms)']];
summary.getRange('A27:H27').format = header;
const expected = [];
for (let i=0; i<blocks.length; i++) {
  const {run, start:s, end:e} = blocks[i];
  const r = i+9, v = i+28;
  const range = c => `'계산'!${c}${s}:${c}${e}`;
  summary.getRange(`A${r}`).values = [[run.run_id]];
  summary.getRange(`B${r}:H${r}`).formulas = [[
    `=COUNT(${range('M')})`, `=IF(B${r}>0,SQRT(AVERAGE(${range('P')})),"")`,
    `=IF(COUNT(${range('Q')})>0,SQRT(AVERAGE(${range('Q')})),"")`,
    `=IF(COUNT(${range('R')})>0,SQRT(AVERAGE(${range('R')})),"")`,
    `=IF(B${r}>0,AVERAGE(${range('M')}),"")`,
    `=IF(B${r}>0,SQRT(MAX(${range('P')})),"")`, `=SUM(${range('U')})/COUNTA(${range('A')})`]];
  summary.getRange(`A${v}`).values = [[run.run_id]];
  const a = s+run.stats.cruise_first_index, b = s+run.stats.cruise_last_index;
  summary.getRange(`B${v}:H${v}`).formulas = [[
    `=AVERAGEIFS(${range('J')},${range('S')},"cruise")`,
    `=AVERAGEIFS(${range('I')},${range('S')},"cruise")`,
    `=('계산'!K${a}-'계산'!K${b})/('계산'!B${b}-'계산'!B${a})`,
    `=B${v}-C${v}`, `='계산'!B${b}-'계산'!B${a}`,
    `=MIN(${range('T')})`, `=MAX(${range('T')})`]];
  expected.push([`C${r}`,run.stats.gt_minus_plan_m.rmse_m], [`D${r}`,run.stats.px4_minus_plan_m.rmse_m],
    [`E${r}`,run.stats.px4_minus_gt_m.rmse_m], [`F${r}`,run.stats.gt_minus_plan_m.bias_m],
    [`G${r}`,run.stats.gt_minus_plan_m.max_abs_m], [`B${v}`,run.stats.commanded_cruise_down_mps],
    [`C${v}`,run.stats.px4_cruise_down_mean_mps], [`D${v}`,run.stats.gt_cruise_endpoint_down_mps]);
}
for (const [row,label,first,last] of [[20,'P0 5회 RMSE 평균',9,13],[21,'V0 5회 RMSE 평균',14,18]]) {
  summary.getRange(`A${row}`).values = [[label]];
  summary.getRange(`C${row}:E${row}`).formulas = [[`=AVERAGE(C${first}:C${last})`,`=AVERAGE(D${first}:D${last})`,`=AVERAGE(E${first}:E${last})`]];
  summary.getRange(`A${row}:H${row}`).format.fill = '#E8EEF4';
  summary.getRange(`A${row}:H${row}`).format.font.bold = true;
}
summary.getRange('C9:G21').setNumberFormat('0.000');
summary.getRange('H9:H18').setNumberFormat('0.0%');
summary.getRange('B28:F37').setNumberFormat('0.000');
summary.getRange('G28:H37').setNumberFormat('0');
summary.getRange('A40').values = [['PX4 시간 차이는 최근 수신 clock 기준이며, 실제 측정 지연을 뜻하지 않습니다.']];
summary.getRange('A41').values = [['원점은 비행 전 GT와 PX4를 맞춘 값입니다. RMSE 평균은 비행 5회에 같은 가중치를 줍니다.']];
summary.getRange('A42').values = [['시간 보간과 데이터 선별은 코드에서 고정합니다. 고도 변환·차이·RMSE는 이 파일에서 재계산합니다.']];

const formulaMap = [
  ['결과 / 셀','원식 및 Excel 식','코드 위치','단위와 범위'],
  ['계산!K2:K'+end,'GT = 이전 + (이후−이전) × alpha; =D2+(E2-D2)*F2','gt_alignment.py:59 / GroundTruthSeries.align','m; bracket 선택·alpha는 고정 코드 입력'],
  ['계산!L2:L'+end,'PX4 Up = origin Up − local Down; =G2-H2','diagnose_altitude_tracking.py:106 / compare_samples','world ENU Up, m'],
  ['계산!M2:O'+end,'GT−계획, PX4−계획, PX4−GT; =K2-C2, =L2-C2, =L2-K2','diagnose_altitude_tracking.py:106 / compare_samples','양수는 위쪽 차이, m'],
  ['고도 비교!C9:E18','RMSE = sqrt(mean(error²)); =SQRT(AVERAGE(계산!P2:P1316))','diagnose_altitude_tracking.py:97 / _metrics','m; 실제 수식의 실행별 범위 사용'],
  ['고도 비교!F9:F18','bias = mean(error); =AVERAGE(해당 실행 M열)','diagnose_altitude_tracking.py:97 / _metrics','m; 샘플별 동일 가중'],
  ['고도 비교!B28:C37','=AVERAGEIFS(속도 범위,구간 범위,"cruise")','diagnose_altitude_tracking.py:106 / compare_samples','m/s; frozen ramp 시간으로 정속 구간 선택'],
  ['고도 비교!D28:D37','GT 하강속도 = (처음 Up−마지막 Up)/(마지막 t−처음 t)','diagnose_altitude_tracking.py:106 / compare_samples','m/s; 정속 구간 양 끝점 평균'],
  ['시간 정렬의 고정 입력','동일 epoch, 최대 40 ms 미만 GT bracket, 외삽 금지','GroundTruthSeries.align; PreparedReference.sample','PX4는 제어 틱에서 사용한 cached 관측'],
  ['분석 freeze',input.freeze.analysis_id,input.freeze.analysis_freeze_sha256,'V0를 열기 전 freeze와 source hash 검증'],
  ['진단 코드 버전',input.source_code_sha256,'campaigns/stereo_v1_1/diagnose_altitude_tracking.py','Git 연결 대신 파일 SHA-256'],
  ['입력 캠페인','recordings/stereo_v1_1/paper1_v1_2_001','고정 원본 G0 P0/V0 각 5회','base_link origin; 기존 원본 수정 없음'],
  ['주의','실제 MPC_Z_VEL_MAX_DN 파라미터 readback은 이 입력에 없음','제한값에 대한 단정은 별도 파라미터 기록 필요','속도 정체는 관측된 현상'],
];
map.getRange('A1:D13').values = formulaMap.map(row => row.map(value =>
  typeof value === 'string' && value.startsWith('=') ? `'${value}` : value));
const sources = [['실행','원본 파일','SHA-256','선택 위치']];
for (const run of input.runs) for (const [name,hash] of Object.entries(run.source_hashes))
  sources.push([run.run_id,name,hash,run.source_path_from_campaign]);
map.getRange(`A16:D${15+sources.length}`).values = sources;
map.getRange(`A1:D${15+sources.length}`).format.font = {name:font,size:10};
map.getRange(`A1:D${15+sources.length}`).format.verticalAlignment = 'center';
map.getRange(`A1:A${15+sources.length}`).format.columnWidth = 30;
map.getRange(`B1:B${15+sources.length}`).format.columnWidth = 64;
map.getRange(`C1:C${15+sources.length}`).format.columnWidth = 72;
map.getRange(`D1:D${15+sources.length}`).format.columnWidth = 48;
map.getRange('A1:D13').format.wrapText = true;
map.getRange('A1:D13').format.rowHeight = 46;
map.getRange('A1:D1').format = header;
map.getRange('A16:D16').format = header;
map.freezePanes.freezeRows(1);

wb.recalculate();
for (const [cell, value] of expected) {
  const actual = summary.getRange(cell).values[0][0];
  if (typeof actual !== 'number' || Math.abs(actual-value)>1e-9)
    throw new Error(`Code/workbook mismatch ${cell}: ${actual} versus ${value}`);
}
// Demonstrate a live dependency, then restore the original input before export.
const old = data.getRange('G2').values[0][0];
const oldPx4 = data.getRange('L2').values[0][0];
const oldGt = data.getRange('K2').values[0][0];
const oldRmse = summary.getRange('D9').values[0][0];
data.getRange('G2').values = [[old+1]];
wb.recalculate();
if (Math.abs(data.getRange('L2').values[0][0]-oldPx4-1)>1e-9
    || data.getRange('K2').values[0][0]!==oldGt
    || summary.getRange('D9').values[0][0]===oldRmse) throw new Error('Input change did not propagate correctly');
data.getRange('G2').values = [[null]];
wb.recalculate();
if (data.getRange('L2').values[0][0] !== '') throw new Error('Missing origin was not kept unavailable');
data.getRange('G2').values = [[0]];
wb.recalculate();
if (data.getRange('L2').values[0][0] !== -data.getRange('H2').values[0][0])
  throw new Error('Zero origin was treated as missing');
data.getRange('G2').values = [[old]];
wb.recalculate();
const errors = await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',
  options:{useRegex:true,maxResults:30},maxChars:3000,summary:'formula error check'});
await fs.mkdir(outputDir,{recursive:true});
await fs.writeFile(path.join(outputDir,'workbook_formula_check.txt'),errors.ndjson);
if (/"kind":"match"/.test(errors.ndjson)) throw new Error('Workbook contains formula errors');
for (const [sheetName,range,name] of [['고도 비교','A1:H43','summary'],['계산','A1:U12','calculations'],
                                     ['Formula Map','A1:D13','formula_map'],['Formula Map','A16:D25','sources']]) {
  if (process.argv.includes('--map-preview-only') && name !== 'formula_map') continue;
  const blob = await wb.render({sheetName,range,scale:1,format:'png'});
  await fs.writeFile(path.join(outputDir,`${name}_preview.png`),new Uint8Array(await blob.arrayBuffer()));
}
const file = await SpreadsheetFile.exportXlsx(wb);
await file.save(path.join(outputDir,'고도_추종_비교.xlsx'));
await fs.writeFile(path.join(outputDir,'workbook_verification.json'),JSON.stringify({
  checked_numeric_outputs:expected.length,numeric_tolerance_m:1e-9,input_change_propagation:true,
  science_rows:raw.length,sheets:['고도 비교','계산','Formula Map'],source_code_sha256:input.source_code_sha256},null,2));
console.log(JSON.stringify({output:path.join(outputDir,'고도_추종_비교.xlsx'),rows:raw.length,checked:expected.length}));
