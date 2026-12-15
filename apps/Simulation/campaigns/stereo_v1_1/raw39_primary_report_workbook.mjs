// Formula-traceable supplemental report. Numerical solver outputs and grouped
// quantiles are fixed code inputs; means/rates/error RMSE remain live formulas.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const [input,outputDir]=process.argv.slice(2);
if(!input||!outputDir)throw new Error('Expected report input JSON and an empty owned report output directory');
const payload=JSON.parse(await fs.readFile(input,'utf8'));
const groups=payload.summary.groups;
if(!groups.length)throw new Error('No reporting groups');
const output=path.join(outputDir,'supplemental_primary_report.xlsx');
await fs.access(output).then(()=>{throw new Error('Refusing to replace existing workbook');},()=>{});
const wb=Workbook.create();
const summary=wb.worksheets.add('Summary');
const flightSummary=wb.worksheets.add('FlightSummary');
const angleSummary=wb.worksheets.add('AngleSummary');
const inputs=wb.worksheets.add('GroupInputs');
const angleInputs=wb.worksheets.add('AngleInputs');
const formulaMap=wb.worksheets.add('FormulaMap');
const sources=wb.worksheets.add('Sources');

function setup(sheet,title,note,lastColumn='P'){
 sheet.showGridLines=false;
 sheet.getRange(`A1:${lastColumn}3`).format.font={name:'Arial',size:10,color:'#233447'};
 sheet.getRange('A1').values=[[title]];sheet.getRange('A1').format.font={name:'Arial',size:16,bold:true};
 sheet.getRange('A2').values=[[note]];
 sheet.getRange(`A1:${lastColumn}3`).format.rowHeight=22;
}
function table(sheet,row,headers,rows,widths){
 const count=Math.max(rows.length,1);
 sheet.getRangeByIndexes(row-1,0,1,headers.length).values=[headers];
 if(rows.length){
  // Hashes and other long numeric-looking identifiers must remain exact text.
  for(let r=0;r<rows.length;r++)for(let c=0;c<headers.length;c++){
   if(typeof rows[r][c]==='string'&&/^[0-9]{16,}$/.test(rows[r][c]))sheet.getRangeByIndexes(row+r,c,1,1).setNumberFormat('@');
  }
  sheet.getRangeByIndexes(row,0,rows.length,headers.length).values=rows;
 }
 const all=sheet.getRangeByIndexes(row-1,0,count+1,headers.length);
 all.format.font={name:'Arial',size:10,color:'#233447'};all.format.rowHeight=21;all.format.verticalAlignment='center';
 const header=sheet.getRangeByIndexes(row-1,0,1,headers.length);
 header.format.fill='#243b53';header.format.font={name:'Arial',size:10,bold:true,color:'#ffffff'};
 header.format.wrapText=true;header.format.rowHeight=34;
 for(let i=0;i<headers.length;i++)sheet.getRangeByIndexes(row-1,i,count+1,1).format.columnWidth=widths?.[i]??15;
}
const keyValues=g=>[g.population,g.rig_group,g.path_id,g.method,g.attitude_variant];
const shortMethod=m=>m.startsWith('A_')?'A':m.startsWith('B_')?'B':'C';
const displayKey=g=>[g.population,g.rig_group,g.path_id,shortMethod(g.method),g.attitude_variant];
setup(summary,payload.provenance.analysis_id.startsWith('DEVELOPMENT')?'Development reporting fixture (not scientific results)':'Supplemental stereo calibration results','Fixed YOLO/simulated geometry. Science-segment case RMSE uses finite, front-facing and GT-aligned errors; not instantaneous/physical-flight assurance.');
summary.getRange('A3').values=[['G0:5 flights/path; G1:3 flights/path. 100MC (or20subset)/flight are sensor draws, not independent flights. Pooled means and flight means remain separate.']];
setup(flightSummary,'Per-flight MC populations','One row is one calibration flight/method/variant/population. MC100 has100 planned sensor draws per row; MC20 is its fixed20 subset.','U');
setup(angleSummary,'Camera angle error diagnostics (degrees)','Local Euler-parameter diagnostics. Common=(wrapped L+wrapped R)/2; differential=wrapped L-wrapped R without a second wrap.');
angleSummary.getRange('A3').values=[['Branch cuts can produce common=0 despite individual errors near +/-180. These are not global orientation-precision measures.']];
setup(inputs,'Grouped code-produced inputs','Fixed aggregates from case_metrics.csv. Counts/sums feed live summary formulas; grouped quantiles and solver outputs do not recalculate here.','W');
setup(angleInputs,'Grouped angle-error inputs (degrees)','Fixed sums, sums of squares and quantiles from attitude_trace.csv; missing angles remain unavailable.','O');
setup(formulaMap,'Formula Map','Code-to-cell traceability. Fixed grouped quantiles are explicitly separate from live arithmetic formulas.','K');
setup(sources,'Source identities and definitions','Full per-bundle hashes are in case_source_manifest.json; raw inputs and immutable calibration/evaluation bundles are never rewritten.','D');

const inputHeaders=['Population','Rig','Path','Method ID','Variant','Planned','Converged','Finite RMSE n','RMSE sum (m)','Median (m)','q95 (m)','Validity sum','Attained 1m','Attained 2m','Attained 5m','Attained 10m','Zero valid n','Unevaluated n','Finite flights','Flight-mean SD (m)','q05 (m)','Minimum (m)','Maximum (m)','Mean flight means (m)','Planned flights','Solver calls','Optimizer records','Result records'];
const inputRows=groups.map(g=>[...keyValues(g),g.planned_count,g.converged_count,g.finite_rmse_count,g.rmse_sum_m,g.rmse_m.median,g.rmse_m.q95,g.validity_sum,
 ...g.target_attainment.map(t=>t.count),g.zero_valid_count,g.not_evaluated_calibration_failed_count,g.finite_flight_mean_count,g.between_flight_mean_sample_sd_m,g.rmse_m.q05,g.rmse_m.min,g.rmse_m.max,g.mean_of_finite_flight_means_m,g.planned_flight_count,g.actual_fit_attempted_count,g.optimizer_record_completed_count,g.result_record_count]);
table(inputs,5,inputHeaders,inputRows,[13,8,8,30,17,12,12,14,15,14,14,14,13,13,13,13,13,14,14,18,13,13,13]);
inputs.getRange(`F6:I${groups.length+5}`).setNumberFormat('0.000000');
inputs.getRange(`F6:H${groups.length+5}`).setNumberFormat('0');
inputs.getRange(`J6:W${groups.length+5}`).setNumberFormat('0.000000');
inputs.getRange(`M6:S${groups.length+5}`).setNumberFormat('0');
inputs.getRange(`X6:X${groups.length+5}`).setNumberFormat('0.000000');
inputs.getRange(`Y6:Y${groups.length+5}`).setNumberFormat('0');
inputs.getRange(`Z6:AB${groups.length+5}`).setNumberFormat('0');

const headers=['Population','Rig','Path','Method','Variant','Planned cases','Converged n','Finite RMSE n','Pooled finite mean (m)','Run RMSE median (m)','Run RMSE q95 (m)','Mean validity','Converged / planned','Zero valid n','Unevaluated n','Flight-mean SD (m)','Mean flight means (m)','Planned flights','Finite flights'];
table(summary,5,headers,groups.map(g=>[...displayKey(g),...Array(14).fill(null)]),[13,8,8,10,17,13,14,14,19,16,16,16,16,14,14,18,20,15,15]);
for(let i=0;i<groups.length;i++){
 const r=i+6;
 summary.getRange(`F${r}:S${r}`).formulas=[[
  `=GroupInputs!F${r}`,`=GroupInputs!G${r}`,`=GroupInputs!H${r}`,
  `=IF(GroupInputs!H${r}=0,"",GroupInputs!I${r}/GroupInputs!H${r})`,
  `=IF(GroupInputs!H${r}=0,"",GroupInputs!J${r})`,`=IF(GroupInputs!H${r}=0,"",GroupInputs!K${r})`,
  `=IF(GroupInputs!F${r}=0,"",GroupInputs!L${r}/GroupInputs!F${r})`,
  `=IF(GroupInputs!F${r}=0,"",GroupInputs!G${r}/GroupInputs!F${r})`,
  `=GroupInputs!Q${r}`,`=GroupInputs!R${r}`,`=IF(GroupInputs!S${r}<2,"",GroupInputs!T${r})`,
  `=IF(GroupInputs!S${r}=0,"",GroupInputs!X${r})`,`=GroupInputs!Y${r}`,`=GroupInputs!S${r}`,
 ]];
}
summary.getRange(`I6:K${groups.length+5}`).setNumberFormat('0.000000');
summary.getRange(`L6:M${groups.length+5}`).setNumberFormat('0.00%');
summary.getRange(`P6:P${groups.length+5}`).setNumberFormat('0.000000');
summary.getRange(`Q6:Q${groups.length+5}`).setNumberFormat('0.000000');
const targetTitle=groups.length+9,targetHeader=groups.length+11,targetStart=targetHeader+1;
summary.getRange(`A${targetTitle}`).values=[['Descriptive target attainment (all planned cases; same MC100/MC20 populations)']];
summary.getRange(`A${targetTitle}`).format.font={name:'Arial',size:12,bold:true};
table(summary,targetHeader,['Population','Rig','Path','Method','Variant','Planned n','<=1m','<=2m','<=5m','<=10m'],groups.map(g=>[...displayKey(g),...Array(5).fill(null)]));
for(let i=0;i<groups.length;i++){
 const r=i+6,d=i+targetStart;
 summary.getRange(`F${d}:J${d}`).formulas=[[
  `=GroupInputs!F${r}`,...['M','N','O','P'].map(c=>`=IF(GroupInputs!F${r}=0,"",GroupInputs!${c}${r}/GroupInputs!F${r})`),
 ]];
}
summary.getRange(`G${targetStart}:J${targetStart+groups.length-1}`).setNumberFormat('0.00%');
const censusTitle=targetStart+groups.length+3,censusHeader=censusTitle+2,censusStart=censusHeader+1;
summary.getRange(`A${censusTitle}`).values=[['Execution census: result records are not solver calls or completed optimizer records']];
summary.getRange(`A${censusTitle}`).format.font={name:'Arial',size:12,bold:true};
table(summary,censusHeader,['Population','Rig','Path','Method','Variant','Planned cases','Result records','Solver calls','Optimizer records','Converged','Missing records'],groups.map(g=>[...displayKey(g),...Array(6).fill(null)]));
for(let i=0;i<groups.length;i++){
 const r=i+6,d=censusStart+i;
 summary.getRange(`F${d}:K${d}`).formulas=[[
  `=GroupInputs!F${r}`,`=GroupInputs!AB${r}`,`=GroupInputs!Z${r}`,`=GroupInputs!AA${r}`,`=GroupInputs!G${r}`,`=F${d}-G${d}`,
 ]];
}

const flights=[];
for(const g of groups)for(const f of g.flight_means)flights.push({g,f});
table(flightSummary,5,['Population','Rig','Path','Method','Variant','Rep','Planned MC','Converged','Finite RMSE n','RMSE sum (m)','Finite mean (m)','MC RMSE median (m)','MC RMSE q95 (m)','Validity sum','Mean validity','Attained1m n','Attained2m n','Attained5m n','Attained10m n','2m / planned','Solver calls','Optimizer records','Result records'],
 flights.map(({g,f})=>[...displayKey(g),f.repetition,f.planned_count,f.converged_count,f.finite_count,f.rmse_sum_m,null,f.median_rmse_m,f.q95_rmse_m,f.validity_sum,null,...[1,2,5,10].map(t=>f[`attained_${t}m_count`]),null,f.actual_fit_attempted_count,f.optimizer_record_completed_count,f.result_record_count]),
 [13,8,8,10,17,8,14,14,14,17,18,16,16,17,17,15,15,15,15,18]);
for(let i=0;i<flights.length;i++){
 const r=i+6;
 flightSummary.getRange(`K${r}`).formulas=[[`=IF(I${r}=0,"",J${r}/I${r})`]];
 flightSummary.getRange(`O${r}`).formulas=[[`=IF(G${r}=0,"",N${r}/G${r})`]];
 flightSummary.getRange(`T${r}`).formulas=[[`=IF(G${r}=0,"",Q${r}/G${r})`]];
}
flightSummary.getRange(`J6:N${flights.length+5}`).setNumberFormat('0.000000');
flightSummary.getRange(`O6:O${flights.length+5}`).setNumberFormat('0.00%');
flightSummary.getRange(`T6:T${flights.length+5}`).setNumberFormat('0.00%');

const angleRows=[];const angleExpected=[];
for(const g of groups)for(const [metric,d]of Object.entries(g.angle_errors_deg)){
 angleRows.push([...keyValues(g),metric,d.count,d.sum,d.sum_squares,d.median,d.q05,d.q95,d.q95_absolute,d.min,d.max]);
 angleExpected.push({g,metric,d});
}
const angleHeaders=['Population','Rig','Path','Method ID','Variant','Angle metric','Available n','Signed sum (deg)','Sum squares (deg2)','Median (deg)','q05 (deg)','q95 (deg)','Abs q95 (deg)','Minimum (deg)','Maximum (deg)'];
table(angleInputs,5,angleHeaders,angleRows,[13,8,8,30,17,42,13,18,19,16,16,16,16,16,16]);
angleInputs.getRange(`H6:O${angleRows.length+5}`).setNumberFormat('0.000000');
table(angleSummary,5,['Population','Rig','Path','Method','Variant','Angle metric','Available n','Signed mean (deg)','Error RMSE (deg)','Median (deg)','q05 (deg)','q95 (deg)','Abs q95 (deg)','Minimum (deg)','Maximum (deg)'],angleExpected.map(({g,metric})=>[...displayKey(g),metric,...Array(9).fill(null)]),[13,8,8,10,17,42,13,18,18,16,16,16,16,16,16]);
for(let i=0;i<angleRows.length;i++){
 const r=i+6;
 angleSummary.getRange(`G${r}:O${r}`).formulas=[[
  `=AngleInputs!G${r}`,`=IF(AngleInputs!G${r}=0,"",AngleInputs!H${r}/AngleInputs!G${r})`,
  `=IF(AngleInputs!G${r}=0,"",SQRT(AngleInputs!I${r}/AngleInputs!G${r}))`,
  ...['J','K','L','M','N','O'].map(c=>`=IF(AngleInputs!G${r}=0,"",AngleInputs!${c}${r})`),
 ]];
}
angleSummary.getRange(`H6:O${angleRows.length+5}`).setNumberFormat('0.000000');

const distribution=payload.formula_source.distribution,aggregation=payload.formula_source.aggregation,attainment=payload.formula_source.attainment,anglesSource=payload.formula_source.angles,evaluationSource=payload.formula_source.evaluation;
const codeHash=payload.provenance.reporting_source_sha256;
const mapRows=[
 ['Finite RMSE mean','m',`Summary!I6:I${groups.length+5}`,'GroupInputs finite n and RMSE sum; case_metrics.csv',aggregation.file,aggregation.symbol,aggregation.line,'mean finite run-RMSE; unconverged finite cases retained','=IF(GroupInputs!H6=0,"",GroupInputs!I6/GroupInputs!H6)',codeHash[aggregation.file],'Live arithmetic; group selection/aggregation fixed by code'],
 ['Convergence fraction','fraction',`Summary!M6:M${groups.length+5}`,'GroupInputs planned/converged counts',aggregation.file,aggregation.symbol,aggregation.line,'converged / all planned','=IF(GroupInputs!F6=0,"",GroupInputs!G6/GroupInputs!F6)',codeHash[aggregation.file],'Live; no convergence-only RMSE filtering'],
 ['Failure-inclusive validity','fraction',`Summary!L6:L${groups.length+5}`,'GroupInputs validity sum/planned count',aggregation.file,aggregation.symbol,aggregation.line,'sum(valid/detected; unavailable fit=0)/planned','=IF(GroupInputs!F6=0,"",GroupInputs!L6/GroupInputs!F6)',codeHash[aggregation.file],'Live; denominator every planned case'],
 ['Target attainment','fraction',`Summary!G${targetStart}:J${targetStart+groups.length-1}`,'GroupInputs attained counts/planned; targets1/2/5/10m',attainment.file,attainment.symbol,attainment.line,'CONVERGED and valid/detected>=0.99 and finite RMSE<=target; count/planned',`=IF(GroupInputs!F6=0,"",GroupInputs!M6/GroupInputs!F6)`,codeHash[attainment.file],'Live count/planned; per-case predicate computed in code'],
 ['RMSE grouped quantiles','m',`GroupInputs!J6:K${groups.length+5}`,'Finite case RMSE only; group_summary.csv/case_metrics.csv',distribution.file,distribution.symbol,distribution.line,'linear interpolation at (n-1)*p','Fixed code-produced quantiles',codeHash[distribution.file],'Does not recompute quantiles or group membership in workbook'],
 ['Angle signed mean','deg',`AngleSummary!H6:H${angleRows.length+5}`,'AngleInputs count/signed sum; attitude_trace.csv',aggregation.file,aggregation.symbol,aggregation.line,'sum available signed errors/count','=IF(AngleInputs!G6=0,"",AngleInputs!H6/AngleInputs!G6)',codeHash[aggregation.file],'Live; unavailable angle is not zero-filled'],
 ['Angle error RMSE','deg',`AngleSummary!I6:I${angleRows.length+5}`,'AngleInputs count/sum squares; attitude_trace.csv',distribution.file,distribution.symbol,distribution.line,'sqrt(sum(error^2)/available count)','=IF(AngleInputs!G6=0,"",SQRT(AngleInputs!I6/AngleInputs!G6))',codeHash[distribution.file],'Live downstream arithmetic; local Euler diagnostic only'],
 ['Angle grouped quantiles','deg',`AngleInputs!J6:O${angleRows.length+5}`,'Signed errors and absolute errors; angle_summary.csv',distribution.file,distribution.symbol,distribution.line,'linear(n-1)p; absolute q95 uses sorted abs(errors)','Fixed code-produced quantiles',codeHash[distribution.file],'Fixed code values; not global orientation precision'],
 ['Common/differential yaw','deg',`AngleInputs!F6:O${angleRows.length+5}`,'Per-camera shortest wrapped stage-minus-actual errors; attitude_trace.csv',anglesSource.file,anglesSource.symbol,anglesSource.line,'common=(L+R)/2; differential=L-R with NO second wrap','Fixed code-produced local-parameter combinations',codeHash[anglesSource.file],'Branch-cut diagnostic only; +/-179 yields common0/differential358, not global precision'],
 ['Per-flight MC statistics','m/fraction',`FlightSummary!K6:T${flights.length+5}`,'Fixed per-flight counts/sums; flight_summary.csv',aggregation.file,aggregation.symbol,aggregation.line,'mean finite case RMSE within one flight; validity/attainment use that flight planned denominator','=IF(I6=0,"",J6/I6)',codeHash[aggregation.file],'Live means/rates; flight IDs and per-flight code aggregates fixed'],
 ['Actual execution census','count',`Summary!F${censusStart}:K${censusStart+groups.length-1}`,'GroupInputs planned/result/solver-call/optimizer/converged counts',aggregation.file,aggregation.symbol,aggregation.line,'sum explicit solver_call_attempted and optimizer_record_completed flags; never infer calls from results','=F6-G6',codeHash[aggregation.file],'Fixed flag counts; live missing-record difference. Planned/result records are not actual fits'],
 ['Mean of finite flight means','m',`Summary!Q6:Q${groups.length+5}`,'GroupInputs X/S; per-flight means in flight_summary.csv',aggregation.file,aggregation.symbol,aggregation.line,'arithmetic mean of available per-flight finite-RMSE means; not pooled mean','=IF(GroupInputs!S6=0,"",GroupInputs!X6)',codeHash[aggregation.file],'Fixed code aggregate; weights flights equally, excludes only flights without finite means'],
 ['Fit and triangulation outputs','m/deg','case_metrics.csv and attitude_trace.csv','Immutable calibration/evaluation bundle hashes in case_source_manifest.json',evaluationSource.file,evaluationSource.symbol,evaluationSource.line,'frozen calibration evaluated on all paired same-repetition V0 science frames','No solver or triangulation in XLSX',payload.provenance.numerical_algorithm_sha256?.['analyze_campaign.py']??null,'Fixed external numerical algorithm outputs; source code frozen in analysis contract'],
];
// Formula examples in the map are literal text, never executable references.
for(const row of mapRows)if(typeof row[8]==='string'&&row[8].startsWith('='))row[8]='Excel: '+row[8];
for(const row of mapRows)if(typeof row[9]==='string'&&/^[0-9a-f]{64}$/.test(row[9]))row[9]='sha256:'+row[9];
table(formulaMap,5,['Meaning','Unit','Workbook cells','Inputs / selection','Code file','Function','Code line','Original expression','Spreadsheet formula','Code SHA256','Recalculation boundary'],mapRows,[24,10,28,34,36,27,12,42,48,42,44]);
formulaMap.getRange(`A6:K${mapRows.length+5}`).format.wrapText=true;
formulaMap.getRange(`A6:K${mapRows.length+5}`).format.autofitRows();
const sourceRows=[
 ['analysis_id',payload.provenance.analysis_id,'Frozen supplemental analysis; does not replace paper primary results',''],
 ['analysis contract SHA256',payload.provenance.analysis_contract_sha256,'Primary scientific definitions, case list, MC identifiers',''],
 ['calibration freeze SHA256',payload.provenance.analysis_freeze_sha256,'Written before V0 position-error evaluation',''],
 ['numerical protocol SHA256',payload.provenance.protocol_sha256??null,'Parent numerical model only; legacy environment hashes are not new capture provenance',''],
 ['new capture workbook SHA256',payload.provenance.workbook_sha256??null,'Actual new capture conditions; environment_report/dataset runtime evidence remain the capture source',''],
 ['raw replay input-freeze SHA256',payload.provenance.replay_input_freeze_sha256??null,'Selected new39 raw identities and source evidence chain; never old noisy-position reuse',''],
 ['case_source_manifest.json',payload.provenance.source_manifest_sha256,'Every calibration/evaluation bundle path and SHA; paths relative to primary root','SHA256'],
 ['case_metrics.csv',payload.provenance.case_metrics_csv_sha256,'One scalar metric row for each planned MC100 case; MC20 is fixed subset','SHA256'],
 ['attitude_trace.csv',payload.provenance.attitude_trace_csv_sha256,'Per-camera actual/initial/estimated and both error stages; unavailable remains blank','SHA256'],
 ...Object.entries(codeHash).map(([name,digest])=>[name,digest,'Bound in evaluation_reporting_admission.json before V0 errors','SHA256']),
 ...Object.entries(payload.summary.definitions).map(([name,value])=>[name,typeof value==='string'?value:JSON.stringify(value),'Reporting definition','']),
 ['method A','A_rtk_independent','Left/right RTK-assisted independent calibration',''],
 ['method B','B_rtk_joint','Joint RTK-assisted calibration',''],
 ['method C','C_no_drone_rtk_joint','Joint calibration without drone RTK',''],
];
// Display full checksum identifiers even when a rare digest contains only digits.
for(const row of sourceRows)if(typeof row[1]==='string'&&/^[0-9a-f]{64}$/.test(row[1]))row[1]='sha256:'+row[1];
table(sources,5,['Source / definition','Identity / value','Meaning / selection','Hash kind'],sourceRows,[42,92,100,14]);
sources.getRange(`A6:D${sourceRows.length+5}`).format.wrapText=true;sources.getRange(`A6:D${sourceRows.length+5}`).format.autofitRows();

wb.recalculate();
function near(actual,expected,label){
 if(expected===null){if(actual!==''&&actual!==null)throw new Error(`${label}: expected unavailable, got ${actual}`);return;}
 if(typeof actual!=='number'||Math.abs(actual-expected)>1e-12*Math.max(1,Math.abs(expected)))throw new Error(`${label}: ${actual} != ${expected}`);
}
for(let i=0;i<groups.length;i++){
 const r=i+6,g=groups[i];near(summary.getRange(`I${r}`).values[0][0],g.rmse_m.mean,`mean${r}`);
 near(summary.getRange(`Q${r}`).values[0][0],g.mean_of_finite_flight_means_m,`flightmean${r}`);
 near(summary.getRange(`L${r}`).values[0][0],g.mean_validity_failure_inclusive,`validity${r}`);
 near(summary.getRange(`M${r}`).values[0][0],g.convergence_fraction_all_planned,`convergence${r}`);
 for(let j=0;j<4;j++)near(summary.getRangeByIndexes(targetStart-1+i,6+j,1,1).values[0][0],g.target_attainment[j].fraction,`target${i}/${j}`);
}
for(let i=0;i<angleExpected.length;i++){
 const r=i+6,d=angleExpected[i].d;
 near(angleSummary.getRange(`H${r}`).values[0][0],d.mean,`anglemean${r}`);near(angleSummary.getRange(`I${r}`).values[0][0],d.rmse,`anglermse${r}`);
}
for(let i=0;i<flights.length;i++){
 const r=i+6,f=flights[i].f;near(flightSummary.getRange(`K${r}`).values[0][0],f.mean_rmse_m,`perflightmean${r}`);
 near(flightSummary.getRange(`O${r}`).values[0][0],f.mean_validity_fraction,`perflightvalidity${r}`);
 near(flightSummary.getRange(`T${r}`).values[0][0],f.attained_2m_fraction,`perflightattainment${r}`);
}
const edited=groups.findIndex(g=>g.finite_rmse_count>0);
let mutation='NOT_APPLICABLE_ALL_RMSE_UNAVAILABLE';
if(edited>=0){
 const r=edited+6,original=groups[edited].rmse_sum_m,n=groups[edited].finite_rmse_count;
 inputs.getRange(`I${r}`).values=[[original+2*n]];wb.recalculate();
 near(summary.getRange(`I${r}`).values[0][0],groups[edited].rmse_m.mean+2,'embedded input mutation');
 inputs.getRange(`I${r}`).values=[[original]];wb.recalculate();mutation='PASS';
}
const errorScan=(await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:40},maxChars:2000})).ndjson;
if(!errorScan.includes('matched 0 entries'))throw new Error(`Workbook formula error scan requires review: ${errorScan}`);
await fs.mkdir(outputDir,{recursive:true});
for(const [sheetName,range,name]of [
 ['Summary',`A1:P${Math.min(groups.length+5,12)}`,'summary'],
 ['Summary',`N5:S${Math.min(groups.length+5,12)}`,'mean_hierarchy'],
 ['Summary',`A${censusTitle}:K${Math.min(censusStart+groups.length-1,censusStart+5)}`,'execution_counts'],
 ['FlightSummary',`A1:O${Math.min(flights.length+5,12)}`,'flights'],
 ['AngleSummary',`A1:M${Math.min(angleRows.length+5,12)}`,'angles'],
 ['GroupInputs',`A1:M${Math.min(groups.length+5,10)}`,'inputs'],
 ['AngleInputs',`A1:M${Math.min(angleRows.length+5,10)}`,'angle_inputs'],
 ['FormulaMap','A1:K8','formula_map'],['Sources','A1:D10','sources'],
]){
 const preview=await wb.render({sheetName,range,scale:1.25,format:'png'});
 await fs.writeFile(path.join(outputDir,`workbook_${name}.png`),new Uint8Array(await preview.arrayBuffer()));
}
await (await SpreadsheetFile.exportXlsx(wb)).save(output);
await fs.rename(output+'.inspect.ndjson',path.join(outputDir,'workbook_export_inspect.ndjson')).catch(e=>{if(e.code!=='ENOENT')throw e;});
const qa={schema_version:'raw39_supplemental_workbook_qa_v1',status:'PASS',engine:'bundled @oai/artifact-tool',
 groups:groups.length,angle_rows:angleRows.length,formula_error_scan:errorScan,input_mutation_check:mutation,
 code_statistics_comparison:'all group means/validity/convergence/attainment and all angle means/RMSE agree at relative/absolute1e-12 numerical QA tolerance',
 fixed_code_exceptions:['solver and triangulation results','group selection and aggregation','linear grouped quantiles','between-flight SD'],
 workbook_sha256:crypto.createHash('sha256').update(await fs.readFile(output)).digest('hex'),
 analysis_contract_sha256:payload.provenance.analysis_contract_sha256};
await fs.writeFile(path.join(outputDir,'workbook_qa.json'),JSON.stringify(qa,null,2)+'\n');
console.log(JSON.stringify({output,...qa}));
