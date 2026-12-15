import fs from 'node:fs/promises';
import path from 'node:path';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';

const [inputPath,out]=process.argv.slice(2);
const input=JSON.parse(await fs.readFile(inputPath,'utf8'));
if(input.runs.length!==4)throw new Error('Four completed development conditions are required');
const wb=Workbook.create();
const report=wb.worksheets.add('상한 변경 비교');
const data=wb.worksheets.add('계산');
const map=wb.worksheets.add('Formula Map');
const font='Noto Sans CJK KR';
const heading={fill:'#243B53',font:{name:font,size:10,color:'#FFFFFF',bold:true},
  horizontalAlignment:'center',verticalAlignment:'center',wrapText:true,rowHeight:40};
for(const sheet of [report,data,map])sheet.showGridLines=false;
const raw=[],derived=[],segments=[],blocks=[];
for(const run of input.runs){
  const first=raw.length+2;
  for(const row of run.rows){
    const r=raw.length+2;
    raw.push([run.case_id,row.elapsed_s,row.planned_up_m,row.gt_before_up_m,row.gt_after_up_m,
      row.gt_alpha,row.origin_up_m,row.px4_local_down_m,row.px4_down_speed_mps,row.command_down_speed_mps]);
    derived.push([`=IF(COUNT(D${r}:F${r})=3,D${r}+(E${r}-D${r})*F${r},"")`,
      `=IF(COUNT(G${r}:H${r})=2,G${r}-H${r},"")`,
      `=IF(AND(ISNUMBER(K${r}),ISNUMBER(C${r})),K${r}-C${r},"")`,`=IF(AND(ISNUMBER(L${r}),ISNUMBER(C${r})),L${r}-C${r},"")`,
      `=IF(AND(ISNUMBER(K${r}),ISNUMBER(L${r})),L${r}-K${r},"")`,
      `=IF(ISNUMBER(M${r}),M${r}^2,"")`,`=IF(ISNUMBER(N${r}),N${r}^2,"")`,`=IF(ISNUMBER(O${r}),O${r}^2,"")`]);
    segments.push([row.segment,row.px4_clock_proxy_age_ms,row.px4_raw_match?1:0]);
  }
  blocks.push({run,first,last:raw.length+1});
}
const end=raw.length+1;
data.getRange(`A1:U${end}`).format.font={name:font,size:10};
data.getRange(`A1:U${end}`).format.columnWidth=17;
data.getRange(`A1:A${end}`).format.columnWidth=24;
data.getRange('A1:U1').values=[['조건','경과시간 (s)','계획 Up (m)','GT 이전 Up (m)','GT 이후 Up (m)','보간계수',
  '원점 Up (m)','PX4 Down (m)','PX4 하강속도 (m/s)','명령 하강속도 (m/s)',
  'GT Up (m)','PX4 Up (m)','GT−계획 (m)','PX4−계획 (m)','PX4−GT (m)',
  'GT 오차² (m²)','PX4 오차² (m²)','PX4−GT² (m²)','구간','clock 차이 (ms)','원시 PX4 일치 (1/0)']];
data.getRange('A1:U1').format=heading;
data.getRange(`A2:J${end}`).values=raw;
data.getRange(`K2:R${end}`).formulas=derived;
data.getRange(`S2:U${end}`).values=segments;
data.getRange(`B2:R${end}`).setNumberFormat('0.000000');
data.getRange(`T2:U${end}`).setNumberFormat('0');
data.freezePanes.freezeRows(1);data.freezePanes.freezeColumns(1);

report.getRange('A1:H27').format.font={name:font,size:10};
report.getRange('A1:H27').format.rowHeight=25;
report.getRange('A1:H27').format.columnWidth=22;
report.getRange('A1:A27').format.columnWidth=25;
report.getRange('A2').values=[['하강속도 상한 변경과 고도 추종']];
report.getRange('A2').format.font={name:font,size:16,bold:true};
report.getRange('A4').values=[['동일 코드·경로·요청 시드에서 조건당 개발 비행 1회']];
report.getRange('A5').values=[['측정 기준은 base_link 원점, 세계 ENU Up입니다.']];
report.getRange('A7:D7').values=[['경로','상한 1.5 m/s RMSE (m)','상한 2.0 m/s RMSE (m)','RMSE 감소율']];
report.getRange('A7:D7').format=heading;
report.getRange('A8:A9').values=[['P0'],['V0']];
report.getRange('B8:D9').formulas=[['=D15','=D16','=IF(B8>0,1-C8/B8,"")'],['=D17','=D18','=IF(B9>0,1-C9/B9,"")']];
report.getRange('B8:C9').setNumberFormat('0.000');report.getRange('D8:D9').setNumberFormat('0.0%');
report.getRange('A8:D9').format.fill='#E8EEF4';report.getRange('A8:D9').format.font.bold=true;
report.getRange('A12').values=[['실제 적용값과 비행별 계산']];
report.getRange('A12').format.font={name:font,size:14,bold:true};
report.getRange('A14:H14').values=[['조건','상한 읽기값 (m/s)','유효 표본','고도 RMSE (m)','최대 고도오차 (m)',
  'GT 정속 하강속도 (m/s)','PX4−GT RMS (m)','파라미터 확인']];
report.getRange('A14:H14').format=heading;
const checks=[];
for(let i=0;i<blocks.length;i++){
  const {run,first:s,last:e}=blocks[i],r=15+i;
  const a=s+run.stats.cruise_first_index,b=s+run.stats.cruise_last_index;
  report.getRange(`A${r}:B${r}`).values=[[run.case_id,run.observed_limit_mps]];
  report.getRange(`C${r}:G${r}`).formulas=[[
    `=COUNT('계산'!M${s}:M${e})`,
    `=IF(C${r}>0,SQRT(AVERAGE('계산'!P${s}:P${e})),"")`,
    `=IF(C${r}>0,SQRT(MAX('계산'!P${s}:P${e})),"")`,
    `=('계산'!K${a}-'계산'!K${b})/('계산'!B${b}-'계산'!B${a})`,
    `=IF(COUNT('계산'!R${s}:R${e})>0,SQRT(AVERAGE('계산'!R${s}:R${e})),"")`]];
  report.getRange(`H${r}`).values=[[run.application_status]];
  checks.push([`D${r}`,run.stats.gt_minus_plan_m.rmse_m],[`E${r}`,run.stats.gt_minus_plan_m.max_abs_m],
    [`F${r}`,run.stats.gt_cruise_endpoint_down_mps],[`G${r}`,run.stats.px4_minus_gt_m.rmse_m]);
}
report.getRange('B15:B18').setNumberFormat('0.0');report.getRange('D15:G18').setNumberFormat('0.000');
report.getRange('A21').values=[['각 조건 1회 결과이며 반복 통계나 현장 정확도를 입증하는 결과는 아닙니다.']];
report.getRange('A22').values=[['GT는 제어시각에 보간했습니다. PX4는 해당 틱의 최신 관측이며 취득시각 오프셋은 미확인입니다.']];
report.getRange('A23').values=[['시간 선별과 원시 데이터는 코드에서 고정합니다. 고도·오차·RMSE·감소율은 셀 수식으로 재계산합니다.']];
report.getRange('A24').values=[['이 파일의 상한 읽기값은 실제 실행 기록입니다. 값을 편집해도 시뮬레이션을 다시 실행하지는 않습니다.']];
for(let i=0;i<input.comparisons.length;i++)checks.push([`D${8+i}`,input.comparisons[i].rmse_reduction_fraction]);

const mapping=[
 ['결과 / 셀','원식 / Excel 예','코드 / 위치','고정 입력 및 단위'],
 [`계산!K2:K${end}`,'GT = 이전 + (이후−이전) × alpha','gt_alignment.py:59 / GroundTruthSeries.align','m; bracket/alpha는 코드가 고정'],
 [`계산!L2:L${end}`,'=G2-H2','diagnose_altitude_tracking.py:106 / compare_samples','PX4 world Up = origin Up − local Down, m'],
 [`계산!M2:O${end}`,'=K2-C2, =L2-C2, =L2-K2','diagnose_altitude_tracking.py:106 / compare_samples','차이의 양수는 위쪽, m'],
 ['상한 변경 비교!D15:D18','=SQRT(AVERAGE(해당 실행 GT 오차 제곱 범위))','diagnose_altitude_tracking.py:97 / _metrics','모든 유효 science 제어 표본'],
 ['상한 변경 비교!E15:E18','=SQRT(MAX(해당 실행 GT 오차 제곱 범위))','diagnose_altitude_tracking.py:97 / _metrics','최대 절대 고도오차, m'],
 ['상한 변경 비교!F15:F18','GT 정속 하강속도 = (처음 Up−마지막 Up)/(마지막 t−처음 t)','diagnose_altitude_tracking.py:106 / compare_samples','저장된 ramp 구간을 제외, m/s'],
 ['상한 변경 비교!D8:D9','=1-RMSE_2/RMSE_1.5','compare_development_descent_limits.py / collect','기준 RMSE가 0이면 비율 미정'],
 ['실제 상한과 확인상태','descent_limit_application.json + descent_limit_readback.json','compare_development_descent_limits.py / verify_case','MAVLink 실제 응답·완료·비개수 개발 QC·hash 검사'],
 ['비교 코드 SHA-256',input.source_code_sha256,'compare_development_descent_limits.py','현재 비교 코드'],
 ['계산 코드 SHA-256',input.calculation_code_sha256,'diagnose_altitude_tracking.py','높이 변환·통계 계산'],
 ['GT 보간 코드 SHA-256',input.gt_alignment_code_sha256,'gt_alignment.py','보간·epoch·gap 조건'],
 ['실행 환경 SHA-256',input.environment_report_sha256,'environment_report.json','양 조건에 동일한 preflight 환경'],
 ['입력 위치',input.source_root_identity,'개발시험/runner_*','기존 논문 캠페인과 분리'],
];
map.getRange(`A1:D${mapping.length}`).values=mapping.map(row=>row.map(v=>typeof v==='string'&&v.startsWith('=')?`'${v}`:v));
const provenance=[['조건','원본 파일','SHA-256','원본 위치']];
for(const run of input.runs)for(const [name,hash]of Object.entries(run.source_hashes))provenance.push([run.case_id,name,hash,run.source_path_from_campaign]);
map.getRange(`A17:D${16+provenance.length}`).values=provenance;
map.getRange(`A1:D${16+provenance.length}`).format.font={name:font,size:10};
for(const [col,width]of [['A',30],['B',66],['C',72],['D',52]])map.getRange(`${col}1:${col}${16+provenance.length}`).format.columnWidth=width;
map.getRange(`A1:D${mapping.length}`).format.wrapText=true;map.getRange(`A1:D${mapping.length}`).format.rowHeight=44;
map.getRange('A1:D1').format=heading;map.getRange('A17:D17').format=heading;
wb.recalculate();
for(const [cell,expected]of checks){const actual=report.getRange(cell).values[0][0];
  if(expected!==null&&(typeof actual!=='number'||Math.abs(actual-expected)>1e-9))throw new Error(`Mismatch ${cell}: ${actual}, ${expected}`);}
const before=data.getRange('D2').values[0][0],initialRmse=report.getRange('D15').values[0][0];
data.getRange('D2').values=[[before+1]];wb.recalculate();
if(report.getRange('D15').values[0][0]===initialRmse)throw new Error('GT input did not propagate');
data.getRange('D2').values=[[before]];wb.recalculate();
const planned=data.getRange('C2').values[0][0];
data.getRange('C2').values=[[null]];wb.recalculate();
if(data.getRange('M2').values[0][0]!=='')throw new Error('Missing planned height became a zero');
data.getRange('C2').values=[[0]];wb.recalculate();
if(data.getRange('M2').values[0][0]!==data.getRange('K2').values[0][0])throw new Error('Zero planned height was treated as missing');
data.getRange('C2').values=[[planned]];wb.recalculate();
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',
  options:{useRegex:true,maxResults:30},maxChars:3000});
if(/"kind":"match"/.test(errors.ndjson))throw new Error(errors.ndjson);
await fs.mkdir(out,{recursive:true});
for(const [sheetName,range,name]of [['상한 변경 비교','A1:H25','comparison'],['계산','A1:U12','calculations'],['Formula Map','A1:D14','formula_map']]){
  const blob=await wb.render({sheetName,range,scale:1,format:'png'});
  await fs.writeFile(path.join(out,`${name}_preview.png`),new Uint8Array(await blob.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(path.join(out,'하강속도_상한_비교.xlsx'));
await fs.writeFile(path.join(out,'workbook_verification.json'),JSON.stringify({checked_outputs:checks.length,tolerance:1e-9,input_change_verified:true,
  input_restored:true,science_rows:raw.length,formula_error_scan:errors.ndjson},null,2));
console.log(JSON.stringify({science_rows:raw.length,checked_outputs:checks.length,output:path.join(out,'하강속도_상한_비교.xlsx')}));
