import fs from 'node:fs/promises';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const [inputPath, outputDir] = process.argv.slice(2);
const input = JSON.parse(await fs.readFile(inputPath, 'utf8'));
const builderSha=createHash('sha256').update(await fs.readFile(new URL(import.meta.url))).digest('hex');
if(input.records.length!==15000 || input.calibration_recomputed!==false) throw new Error('A verified reused MC100 report is required');
const wb=Workbook.create();
const report=wb.worksheets.add('위치오차 요약');
const angle=wb.worksheets.add('실제 자세오차');
const flight=wb.worksheets.add('비행별 평균');
const data=wb.worksheets.add('실행값과 계산');
const map=wb.worksheets.add('Formula Map');
const font='Noto Sans CJK KR';
const header={fill:'#263B50',font:{name:font,size:10,color:'#FFFFFF',bold:true},horizontalAlignment:'center',verticalAlignment:'center',wrapText:true,rowHeight:44};
const sheets=[report,angle,flight,data,map];
for(const s of sheets)s.showGridLines=false;
const n=input.records.length,end=n+1;
const raw=[],formulas=[],groups=[];
let active;
for(let i=0;i<n;i++){
  const x=input.records[i],r=i+2,key=[x.method,x.variant,x.path].join('|');
  if(!active||active.key!==key){active={key,method:x.method,variant:x.variant,path:x.path,first:r,last:r};groups.push(active);}
  active.last=r;
  raw.push([x.method,x.variant,x.path,x.repetition,x.trial,x.convergence,x.valid_count,x.detected_count,x.error_count,x.rmse_m,
    x.actual_yaw_left_deg,x.actual_yaw_right_deg,x.initial_yaw_left_deg,x.initial_yaw_right_deg,x.estimated_yaw_left_deg,x.estimated_yaw_right_deg,
    x.roll_error_left_deg,x.pitch_error_left_deg,x.roll_error_right_deg,x.pitch_error_right_deg,x.result_sha256,x.result_path]);
  formulas.push([
    `=IF(COUNT(G${r}:H${r})=2,IF(H${r}>0,G${r}/H${r},""),"")`,
    `=IF(COUNT(K${r},O${r})=2,MOD(O${r}-K${r}+180,360)-180,"")`,
    `=IF(COUNT(L${r},P${r})=2,MOD(P${r}-L${r}+180,360)-180,"")`,
    `=IF(COUNT(X${r}:Y${r})=2,(X${r}+Y${r})/2,"")`,
    `=IF(COUNT(X${r}:Y${r})=2,X${r}-Y${r},"")`,
    `=IF(MOD(E${r},5)=0,1,0)`,
    `=IF(AND(F${r}="CONVERGED",ISNUMBER(W${r}),W${r}>=0.99,ISNUMBER(J${r}),J${r}<=2),1,0)`,
    `=IF(ISNUMBER(AA${r}),ABS(AA${r}),"")`,
  ]);
}
if(groups.length!==30 || groups.some(g=>g.last-g.first+1!==500))throw new Error('Expected thirty complete 500-run groups');
for(const g of groups){
  const block=input.records.slice(g.first-2,g.last-1);
  if(block.slice(0,100).some(x=>x.trial%5!==0)||block.slice(100).some(x=>x.trial%5===0))throw new Error('Paper subset must occupy the first 100 rows of each group');
}
data.getRange(`A1:AD${end}`).format.font={name:font,size:10};
data.getRange(`A1:AD${end}`).format.columnWidth=16;
data.getRange(`A1:B${end}`).format.columnWidth=24;
data.getRange('A1:AD1').values=[['방법','자세 형식','경로','비행 반복','MC 식별자','수렴 상태','유효 재구성 수','양안 검출 수','오차 평가 수','3D RMSE (m)',
  '실제 yaw L (°)','실제 yaw R (°)','초기 yaw L (°)','초기 yaw R (°)','추정 yaw L (°)','추정 yaw R (°)',
  'roll 오차 L (°)','pitch 오차 L (°)','roll 오차 R (°)','pitch 오차 R (°)','결과 SHA256','결과 상대경로',
  '재구성 유효율','yaw 오차 L (°)','yaw 오차 R (°)','공통 yaw (°)','차동 yaw L−R (°)','MC20 선택','2m 달성','|차동 yaw|']];
data.getRange('A1:AD1').format=header;
data.getRange(`A2:V${end}`).values=raw;
data.getRange(`W2:AD${end}`).formulas=formulas;
data.getRange(`J2:T${end}`).setNumberFormat('0.000000');
data.getRange(`W2:AD${end}`).setNumberFormat('0.000000');
data.getRange(`U1:V${end}`).format.columnWidth=45;
data.freezePanes.freezeRows(1);data.freezePanes.freezeColumns(5);

for(const [s,bounds]of [[report,'A1:O68'],[angle,'A1:R68'],[flight,'A1:G306']]){
  s.getRange(bounds).format.font={name:font,size:10};
  s.getRange(bounds).format.columnWidth=14;
  s.getRange(bounds).format.rowHeight=23;
  s.getRange('A2').format.font={name:font,size:14,bold:true};
  s.getRange('C1:C320').format.columnWidth=19;
}
report.getRange('A2').values=[['기존 MC100 교정값을 재사용한 위치오차']];
report.getRange('A4').values=[['IMU 0.02° · 교정 200쌍 · 원래 V0 science 전체 관측점 · 기준점 base_link 원점']];
report.getRange('A5').values=[['MC100은 비행당 센서오차 100회입니다. 비행 기록은 경로당 5회입니다.']];
report.getRange('A6').values=[['MC20은 식별자 0, 5, …, 95입니다. 교정값은 재추정하지 않았습니다.']];
report.getRange('A8:O8').values=[['표본','방법','자세 형식','경로','비행 수','전체 run','finite RMSE','평균 RMSE (m)','비행평균 SD (m)','중앙값 (m)','q95 (m)','평균 유효율','2m 달성률','유효점 0 run','수렴 run']];
report.getRange('A8:O8').format=header;
angle.getRange('A2').values=[['저장된 실제 설치각과 추정 자세의 오차']];
angle.getRange('A4').values=[['공통 yaw = (L+R)/2, 차동 yaw = L−R. 각 단위는 °입니다.']];
angle.getRange('A5').values=[['bias는 부호 있는 평균입니다. q95는 차동 yaw 절댓값의 95백분위입니다.']];
angle.getRange('A8:R8').values=[['표본','방법','자세 형식','경로','yaw L bias','yaw L RMSE','yaw R bias','yaw R RMSE','공통 bias','공통 RMSE','차동 bias','차동 RMSE','|차동| q95','각도 쌍 수','roll L RMSE','roll R RMSE','pitch L RMSE','pitch R RMSE']];
angle.getRange('A8:R8').format=header;
flight.getRange('A2').values=[['비행별 run RMSE 평균과 표준편차의 입력']];
flight.getRange('A4').values=[['평균과 q95는 run RMSE에서 계산합니다. 시점별 오차를 합쳐 계산한 RMSE와 다릅니다.']];
flight.getRange('A6:G6').values=[['표본','방법','자세 형식','경로','비행 반복','평균 RMSE (m)','finite run']];
flight.getRange('A6:G6').format=header;flight.freezePanes.freezeRows(6);

const checks=[];
let summaryRow=9,flightRow=7;
const ref=(col,s,e)=>`'실행값과 계산'!${col}${s}:${col}${e}`;
for(const pop of ['MC100','paper_MC20'])for(const g of groups){
  const s=g.first,e=g.last,r=summaryRow++,is20=pop==='paper_MC20';
  const expected=input.populations[pop].groups.find(x=>x.method===g.method&&x.attitude_variant===g.variant&&x.path_id===g.path);
  if(!expected)throw new Error('Summary identity mismatch');
  const fstart=flightRow;
  for(let rep=1;rep<=5;rep++){
    const a=s+(rep-1)*20,b=a+19,c=s+100+(rep-1)*80,d=c+79,rr=flightRow++;
    const v=is20?ref('J',a,b):`${ref('J',a,b)},${ref('J',c,d)}`;
    flight.getRange(`A${rr}:E${rr}`).values=[[is20?'원고 MC20':'MC100',g.method[0],g.variant,g.path,rep]];
    flight.getRange(`F${rr}:G${rr}`).formulas=[[`=IF(COUNT(${v})>0,AVERAGE(${v}),"")`,`=COUNT(${v})`]];
    checks.push([flight,`F${rr}`,expected.flight_means[rep-1].mean_rmse_m]);
  }
  const fstop=flightRow-1,popEnd=is20?s+99:e,rmse=ref('J',s,popEnd),valid=ref('W',s,popEnd);
  const target=ref('AC',s,popEnd),zero=ref('G',s,popEnd),conv=ref('F',s,popEnd);
  const total=is20?100:500;
  report.getRange(`A${r}:F${r}`).values=[[is20?'원고 MC20':'MC100',g.method[0],g.variant,g.path,5,total]];
  report.getRange(`G${r}:O${r}`).formulas=[[
    `=COUNT(${rmse})`,`=IF(G${r}>0,AVERAGE(${rmse}),"")`,
    `=IF(COUNT('비행별 평균'!F${fstart}:F${fstop})>=2,STDEV.S('비행별 평균'!F${fstart}:F${fstop}),"")`,
    `=IF(G${r}>0,MEDIAN(${rmse}),"")`,`=IF(G${r}>0,PERCENTILE(${rmse},0.95),"")`,
    `=AVERAGE(${valid})`,`=SUM(${target})/F${r}`,`=COUNTIFS(${zero},0)`,`=COUNTIFS(${conv},"CONVERGED")`]];
  checks.push([report,`G${r}`,expected.finite_rmse_run_count],[report,`H${r}`,expected.rmse_m.mean],
    [report,`I${r}`,expected.between_flight_mean_sample_sd_m],[report,`J${r}`,expected.rmse_m.median],
    [report,`K${r}`,expected.rmse_m.q95],[report,`L${r}`,expected.mean_valid_reconstruction_fraction_failure_inclusive],
    [report,`M${r}`,expected.target_attainment.find(x=>x.target_m===2).fraction],
    [report,`N${r}`,expected.zero_valid_reconstruction_run_count],[report,`O${r}`,expected.converged_run_count]);
  angle.getRange(`A${r}:D${r}`).values=[[is20?'원고 MC20':'MC100',g.method[0],g.variant,g.path]];
  const bias=col=>`AVERAGE(${ref(col,s,popEnd)})`;
  const components=['X','Y','Z','AA'];
  const af=[];
  for(let k=0;k<4;k++){const v=ref(components[k],s,popEnd);af.push(`=${bias(components[k])}`,`=IF(COUNT(${v})>0,SQRT(SUMSQ(${v})/COUNT(${v})),"")`);}
  af.push(`=PERCENTILE(${ref('AD',s,popEnd)},0.95)`,`=COUNT(${ref('Z',s,popEnd)})`);
  for(const col of ['Q','S','R','T']){
    const v=ref(col,s,popEnd);
    af.push(`=IF(COUNT(${v})>0,SQRT(SUMSQ(${v})/COUNT(${v})),"")`);
  }
  angle.getRange(`E${r}:R${r}`).formulas=[af];
  const fields=['left_yaw_heading_deg','right_yaw_heading_deg','common_yaw_error_deg','differential_yaw_error_deg'];
  for(let k=0;k<4;k++){
    checks.push([angle,`${String.fromCharCode(69+k*2)}${r}`,expected.angle_errors_deg[fields[k]].mean],
      [angle,`${String.fromCharCode(70+k*2)}${r}`,expected.angle_errors_deg[fields[k]].rmse]);
  }
  checks.push([angle,`M${r}`,expected.angle_errors_deg.differential_yaw_error_deg.q95_absolute],
    [angle,`N${r}`,expected.angle_errors_deg.common_yaw_error_deg.count]);
  for(const [col,field]of [['O','left_roll_optical_deg'],['P','right_roll_optical_deg'],['Q','left_pitch_correction_deg'],['R','right_pitch_correction_deg']])
    checks.push([angle,`${col}${r}`,expected.angle_errors_deg[field].rmse]);
}
report.getRange('H9:K68').setNumberFormat('0.000');report.getRange('L9:M68').setNumberFormat('0.00%');
angle.getRange('E9:R68').setNumberFormat('0.000000');angle.getRange('N9:N68').setNumberFormat('0');
flight.getRange('F7:F306').setNumberFormat('0.000000');
for(const [s,last]of [[report,'O'],[angle,'R']]){
  s.getRange(`A39:${last}39`).format.borders={top:{style:'medium',color:'#263B50'}};
  s.freezePanes.freezeRows(8);
}
const mapping=[
  ['계산 또는 결과','코드 / 근거','셀 / 식','단위와 재계산 범위'],
  ['고정 교정값','동결 MC100 calibration_results.json / SHA 검증','실제·초기·추정 yaw 입력 K:P','°; 비선형 교정은 Excel에서 실행하지 않음'],
  ['3D RMSE 입력','run_paper_reanalysis.py:251 / evaluation_rows','J; V0 전체 유효 재구성의 오차','m; 삼각측량·GT 시간보간은 코드 고정값'],
  ['재구성 유효율','valid_position_estimate_count / both_detected_pair_count','W = G/H','유효 재구성 / 양안 검출; GT가 없는 점도 재구성 집계에 포함'],
  ['실제 yaw 오차','기록된 설치각과 저장 추정각 차이','X/Y = MOD(추정−실제+180,360)−180','°; ±180 경계 wrap'],
  ['공통·차동 yaw','paper_reanalysis_statistics.py / summarize_cases','Z=(X+Y)/2, AA=X−Y','°; 차동 부호는 L−R'],
  ['MC20 선택','원고 식별자 0,5,...95','AB=IF(MOD(E,5)=0,1,0); 각 group의 처음100행','같은 500행을 재배열한 부분집합; 중복 입력 없음'],
  ['평균·중앙값·q95','paper_reanalysis_statistics.py:43 / _distribution','AVERAGE, MEDIAN, PERCENTILE(...,0.95)','run RMSE 분포; finite 값만'],
  ['비행간 SD','각 비행의 finite run RMSE 평균','STDEV.S(비행별 평균 5개)','비행 반복 5회; MC를 비행으로 세지 않음'],
  ['2m 목표 달성','수렴 AND 유효율>=99% AND finite RMSE<=2','AC; 요약 M','전체 planned run을 분모로 사용'],
  ['자세 bias/RMSE','paper_reanalysis_statistics.py:113 / summarize_cases','signed mean / SQRT(mean(error²)); 실제 자세오차 E:R','°; 방향 분해는 analyze_campaign.py:2037 / _attitude_trace의 고정값'],
  ['오류·누락 처리','summarize_mc100_reuse.py / collect','expected/frozen/index/hash 전체 대조','누락 결과는 중단; 유효점0은 RMSE 공란'],
  ['이전 V0 200쌍 평가','원동결 matched_200 scope','현재 전체 V0 평가와 직접 혼합 금지','이번 평가의 calibration은 같은 200쌍을 유지'],
  ['모집단 범위',input.scope,'MC100=15000, MC20=3000','IMU 0.02° 전체 5경로; 6단계 전체 재현 아님'],
  ['XLSX 작성 코드',builderSha,'build_mc100_reuse_workbook.mjs','SHA-256; 셀 수식 및 확인 절차'],
  ...Object.entries(input.provenance).map(([name,hash])=>[name,hash,'SHA-256','보고서 입력/코드 식별자']),
];
map.getRange(`A1:D${mapping.length}`).values=mapping;
map.getRange(`A1:D${mapping.length}`).format.font={name:font,size:10};
map.getRange('A1:D1').format=header;
map.getRange(`A1:A${mapping.length}`).format.columnWidth=28;
map.getRange(`B1:B${mapping.length}`).format.columnWidth=70;
map.getRange(`C1:C${mapping.length}`).format.columnWidth=56;
map.getRange(`D1:D${mapping.length}`).format.columnWidth=65;
map.getRange(`A2:D${mapping.length}`).format.wrapText=true;
map.getRange(`A2:D${mapping.length}`).format.rowHeight=42;
wb.recalculate();
for(const [sheet,cell,expected]of checks){
  const actual=sheet.getRange(cell).values[0][0];
  const tolerance=Math.max(1e-9,32*Number.EPSILON*Math.abs(expected??0));
  if(expected===null){if(actual!==''&&actual!==null)throw new Error(`Missing value ${sheet.name}!${cell}: ${actual}`);}
  else if(typeof actual!=='number'||Math.abs(actual-expected)>tolerance)throw new Error(`Mismatch ${sheet.name}!${cell}: ${actual} vs ${expected}`);
}
const editIndex=input.records.slice(0,500).findIndex(x=>Number.isFinite(x.rmse_m));
if(editIndex<0)throw new Error('No finite source in the first summary group for recalculation verification');
const editCell=`J${editIndex+2}`,before=data.getRange(editCell).values[0][0];
const initial=report.getRange('H9').values[0][0],initialCount=report.getRange('G9').values[0][0];
data.getRange(editCell).values=[[before+1]];wb.recalculate();
if(Math.abs(report.getRange('H9').values[0][0]-initial-1/initialCount)>1e-10)throw new Error('RMSE source edit did not update the group mean');
data.getRange(editCell).values=[[null]];wb.recalculate();
if(report.getRange('G9').values[0][0]!==initialCount-1)throw new Error('Missing RMSE was treated as zero');
data.getRange(editCell).values=[[0]];wb.recalculate();
if(report.getRange('G9').values[0][0]!==initialCount)throw new Error('Zero RMSE was treated as missing');
data.getRange(editCell).values=[[before]];wb.recalculate();
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},maxChars:2000});
if(/"kind":"match"/.test(errors.ndjson))throw new Error(errors.ndjson);
await fs.mkdir(outputDir,{recursive:true});
for(const [sheetName,range,name]of [['위치오차 요약','A1:O14','position'],['실제 자세오차','A1:R12','attitude'],['비행별 평균','A1:G15','flight'],['실행값과 계산','A1:T10','input'],['실행값과 계산','W1:AD10','calculation'],['Formula Map',`A1:D${mapping.length}`,'formula_map']]){
  const blob=await wb.render({sheetName,range,scale:1,format:'png'});
  await fs.writeFile(path.join(outputDir,`${name}_preview.png`),new Uint8Array(await blob.arrayBuffer()));
}
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(path.join(outputDir,'MC100_재사용_분석.xlsx'));
await fs.writeFile(path.join(outputDir,'workbook_verification.json'),JSON.stringify({checked_outputs:checks.length,builder_sha256:builderSha,
  tolerance:'max(1e-9,32*machine_epsilon*abs(reference)); below displayed precision',
  input_change_verified:true,missing_versus_zero_verified:true,inputs_restored:true,case_rows:n,formula_error_scan:errors.ndjson},null,2));
console.log(JSON.stringify({output:path.join(outputDir,'MC100_재사용_분석.xlsx'),checked_outputs:checks.length,case_rows:n}));
