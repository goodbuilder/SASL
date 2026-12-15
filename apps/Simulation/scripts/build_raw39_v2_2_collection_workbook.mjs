// Narrow v2.1 -> v2.2 metadata/collection evidence revision; never alter input.
// Dependencies: Codex bundled @oai/artifact-tool, no repo-local package install.
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {FileBlob, SpreadsheetFile} from '@oai/artifact-tool';

const [input, output, qa] = process.argv.slice(2);
if (!input || !output || !qa || path.resolve(input) === path.resolve(output)) {
  throw new Error('Expected INPUT_V2_1 OUTPUT_V2_2 QA_DIRECTORY; input is immutable');
}
await fs.access(output).then(() => {throw new Error('Output already exists');}, () => {});
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(input));
const campaign=wb.worksheets.getItem('Campaign');
if(campaign.getRange('A2:C2').values[0].join('|') !== 'sweep_manifest_v3|paper1_raw39_v2_1|1') {
  throw new Error('Expected frozen v2.1 workbook');
}
campaign.getRange('B2').values=[['paper1_raw39_v2_2']];
campaign.getRange('E2').values=[['작업지시서/stereo_calibration_39run_package_v2_2/02_Codex_시작프롬프트.txt']];
campaign.getRange('A2:J2').format.wrapText=true;
campaign.getRange('A2:J2').format.autofitRows();
const contract=wb.worksheets.getItem('CollectionContract');
contract.getRange('B2').values=[['1.1']];
contract.getRange('B2').setNumberFormat('@');
const guide=wb.worksheets.getItem('Guide');
const rows=guide.getUsedRange().values;
for(let r=1;r<rows.length;r++) {
  if(typeof rows[r][1]==='string') {
    guide.getCell(r,1).values=[[rows[r][1].replaceAll('v2_1','v2_2').replaceAll('v2.1','v2.2')]];
  }
}
const additions=[
 ['v2.2 실행 증거','CollectionContract 1.1: runtime_request.json → runtime_evidence.json/runtime_assets → runtime_admission.json. 동결 workbook·계약·campaign/revision·run/attempt·실행 UUID를 해시로 연결한다. 1.0과 legacy는 기존 판정을 유지한다.'],
 ['수집 전 차단','Gazebo 전: 필수 자산 보존·해시·설정 검사. controller 전: 실행 증거·카메라 진단·기존 readback/pre snapshot·capture 준비 확인. 종료 후: post snapshot·bag finalized·coverage·무결성 QC. 사전 실패를 사후 검사로 미루지 않는다.'],
 ['원기록 계약 승계','영상20Hz·동적GT최소50Hz·bracket40ms·stereo1ms, unmatched 원프레임, PX4 전체 필드·native timestamp/sample/reset·수신시각·message정의·원본 DB참조를 보존한다. 정적 camera pose QC는 이를 대체하지 않는다.'],
 ['수동 재처리','원본을 보존하고 bag·당시 설정·snapshot·실행 증거의 무결성을 확인한 복사본에서 색인/QC만 재생성한다. 당시 없던 증거를 현재 값으로 채우지 않는다. 복구 자동화·상태 승격은 없으며 원 attempt와 집계 상태를 유지한다.'],
 ['인수와 후속 단계','원자료 준비 슬롯·science 완료·실패 prefix·미실행을 구분한다. seed 전달은 반복 독립성 증명이 아니며 중복 원자료 결과를 기록한다. 합성센서 draw·YOLO·교정·MC100·논문 수정은 별도 단계다.'],
];
for(let i=0;i<additions.length;i++) {
  const range=guide.getRangeByIndexes(rows.length+i,0,1,2);
  range.copyFrom(guide.getRange('A2:B2'),'all');
  range.values=[additions[i]];
  range.format.wrapText=true;
  range.format.autofitRows();
}
const artifacts=wb.worksheets.getItem('ArtifactContract');
const artifactRows=artifacts.getUsedRange().values.map(row=>row.slice(0,8));
for(const row of artifactRows.slice(1)) {
  if(typeof row[7]==='string') row[7]=row[7].replaceAll('v2_1','v2_2');
}
const newArtifacts=[
 ['ART-RUNTIME-REQUEST','runtime_request.json','json','stereo_raw_runtime_request_v1',1,1,'collection_qc','runtime_evidence'],
 ['ART-RUNTIME-EVIDENCE','runtime_evidence.json','json','stereo_raw_runtime_evidence_v1',1,1,'collection_qc','runtime_evidence'],
 ['ART-RUNTIME-ADMISSION','runtime_admission.json','json','stereo_raw_runtime_admission_v1',1,1,'collection_qc','runtime_evidence'],
 ['ART-RUNTIME-ASSETS','runtime_assets/**/*','directory','sha256_inventory',1,1,'collection_qc','runtime_evidence'],
];
const oldLength=artifactRows.length;
for(const row of newArtifacts) {
  row[7]='작업지시서/stereo_calibration_39run_package_v2_2/03_experiment_spec_v2_2.json:'+row[7];
  artifactRows.push(row);
}
artifacts.getRangeByIndexes(0,0,artifactRows.length,8).values=artifactRows;
for(let i=oldLength;i<artifactRows.length;i++) {
  artifacts.getRangeByIndexes(i,0,1,8).copyFrom(artifacts.getRange('A2:H2'),'all');
}
artifacts.getRangeByIndexes(0,0,artifactRows.length,8).values=artifactRows;
artifacts.getRangeByIndexes(oldLength,0,newArtifacts.length,8).format.wrapText=true;
artifacts.getRangeByIndexes(oldLength,0,newArtifacts.length,8).format.autofitRows();
wb.recalculate();
await fs.mkdir(qa,{recursive:true});
for(const [sheetName,range,label] of [
 ['Campaign','A1:E2','campaign'],['CollectionContract','A1:E2','contract'],
 ['Guide',`A${rows.length+1}:B${rows.length+additions.length}`,'guide'],
 ['ArtifactContract',`A${oldLength+1}:H${artifactRows.length}`,'artifacts'],
]) {
 const preview=await wb.render({sheetName,range,scale:1.5,format:'png'});
 await fs.writeFile(path.join(qa,`workbook_${label}.png`),new Uint8Array(await preview.arrayBuffer()));
}
const errors=(await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100},maxChars:2500})).ndjson;
await fs.mkdir(path.dirname(output),{recursive:true});
await (await SpreadsheetFile.exportXlsx(wb)).save(output);
await fs.rename(`${output}.inspect.ndjson`,path.join(qa,'workbook_export_inspect.ndjson')).catch(e=>{if(e.code!=='ENOENT')throw e;});
await fs.writeFile(path.join(qa,'workbook_artifact_tool_validation.json'),JSON.stringify({
 input_sha256:crypto.createHash('sha256').update(await fs.readFile(input)).digest('hex'),
 output_sha256:crypto.createHash('sha256').update(await fs.readFile(output)).digest('hex'),
 formula_error_scan:errors,expected_run_count:39,runtime_executed:false,
},null,2)+'\n');
console.log(JSON.stringify({output,contract:contract.getRange('A1:E2').values}));
