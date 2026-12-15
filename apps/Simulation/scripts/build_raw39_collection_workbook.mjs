// Make one new v3 collection workbook; preserve all prior workbook files.
// Run with Codex bundled @oai/artifact-tool via a task-local node_modules link.
// Example: node --input-type=module - inspect INPUT OUTPUT QA < this-file.mjs
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {FileBlob, SpreadsheetFile} from '@oai/artifact-tool';

const [mode, input, output, qa] = process.argv.slice(2);
if (!['inspect', 'build'].includes(mode) || !qa) {
  throw new Error('Expected inspect|build INPUT OUTPUT QA_DIRECTORY');
}
if (path.resolve(input) === path.resolve(output)) throw new Error('Input must remain unchanged');
const wb = await SpreadsheetFile.importXlsx(await FileBlob.load(input));
await fs.mkdir(qa, {recursive: true});
const campaign = wb.worksheets.getItem('Campaign');
const row = campaign.getRange('A2:J2').values[0];
if (row[0] !== 'sweep_manifest_v2' || row[8] !== 39) throw new Error('Expected parent v2 / 39 runs');
if (mode === 'inspect') {
  for (const [sheetName, range] of [['Campaign','A1:D2'], ['EnvironmentContract','A1:H4']]) {
    const preview = await wb.render({sheetName, range, scale: 1, format: 'png'});
    await fs.writeFile(path.join(qa, `before_${sheetName}.png`), new Uint8Array(await preview.arrayBuffer()));
  }
  console.log((await wb.inspect({kind:'region',sheetId:'Campaign',range:'A1:J2',maxChars:2500})).ndjson);
} else {
  await fs.access(output).then(() => {throw new Error('Output already exists');}, () => {});
  campaign.getRange('A2:C2').values = [['sweep_manifest_v3','paper1_raw39_v2_1','1']];
  campaign.getRange('E2').values = [['작업지시서/stereo_calibration_39run_package_v2_1/02_Codex_시작프롬프트.txt']];
  campaign.getRange('C2').setNumberFormat('@');
  const instruction='작업지시서/stereo_calibration_39run_package_v2_1/03_experiment_spec_v2_1.json';
  const guide=wb.worksheets.getItem('Guide');
  const guideRows=guide.getUsedRange().values;
  for (let r=1;r<guideRows.length;r++) {
    if(guideRows[r][0]==='명시적 실행 목록') {
      guide.getCell(r,1).values=[['RunManifest 행·ID·seed는 원본을 보존한다. 실행은 G0-P0-R01, G0-P4-R01, G0-V0-R01, G1-P4-R01 pilot을 먼저 확인한 뒤 나머지 manifest 순서로 진행한다.']];
    }
    if(guideRows[r][0]==='실행 명령') {
      guide.getCell(r,1).values=[['이 새 workbook을 --workbook으로 명시하여 plan/initialize/run한다. 재개는 workbook_campaign.py resume, 단일 pilot은 campaign_run.py run --frozen-workbook을 사용한다.']];
    }
  }
  const addedGuide=[
    ['v3 수집 계약 우선','CollectionContract raw_only/all_three/2.0이 수집 단계 실행·QC 범위를 정한다. Requirements/ObservationContract/OfflinePlan의 YOLO·tracking·교정 항목은 후속 분석 참고이며 raw 수집 gate가 아니다.'],
    ['수집 산출물 범위','ArtifactContract의 collection_qc는 입력, collection_qc_output은 QC 후 산출물이다. optional_raw_sidecar는 보존용, deferred_analysis는 수집 이후 별도 동결 분석이다.'],
    ['시계와 quaternion','world ENU·optical RDF·controller NED/body FRD를 구분한다. ROS/Gazebo quaternion은 XYZW, native PX4 VehicleAttitude.q는 WXYZ이다. native PX4 clock을 simulation clock으로 변환했다고 가정하지 않는다.'],
    ['미실행 상태','계획 39행과 정적/fixture PASS는 실제 수집 완료가 아니다. 현재 campaign 실행 상태는 미검증이며 수집 상태 RAW_DATA_READY와 flight_status를 분리한다.'],
  ];
  guide.getRangeByIndexes(guideRows.length,0,addedGuide.length,2).values=addedGuide;
  for(let r=0;r<addedGuide.length;r++) guide.getRangeByIndexes(guideRows.length+r,0,1,2).copyFrom(guide.getRange('A2:B2'),'all');
  guide.getRangeByIndexes(guideRows.length,0,addedGuide.length,2).values=addedGuide;
  guide.getRangeByIndexes(guideRows.length,0,addedGuide.length,2).format.wrapText=true;
  guide.getRangeByIndexes(guideRows.length,0,addedGuide.length,2).format.autofitRows();
  const artifacts=wb.worksheets.getItem('ArtifactContract');
  const artifactRows=artifacts.getUsedRange().values.map(row=>row.slice(0,8));
  const originalArtifactRowCount=artifactRows.length;
  const requiredFiles=[
    'run_manifest.json','effective_config.json','workbook_parameters.json','flight_reference.json',
    'controller_result.json','events.jsonl','raw_capture_summary.json','state_capture_summary.json',
    'image_index_summary.json','image_index.jsonl','pair_index.jsonl','raw_state_index.jsonl',
    'px4_parameters_pre.json','px4_parameters_post.json','collection_contract.json',
    'collector_code_snapshot.json','descent_limit_readback.json','px4_message_definitions/manifest.json',
    'checksums.sha256',
  ];
  const deferred=new Set(['observations_left.jsonl','observations_right.jsonl','paired_observations.jsonl',
    'analysis_versions/<analysis_id>/analysis_freeze.json','요약_결과/summary_data.json','요약_결과/전체_실험_요약.xlsx']);
  const existing=new Set();
  for(let r=1;r<artifactRows.length;r++) {
    const row=artifactRows[r], file=row[1];existing.add(file);
    if(requiredFiles.includes(file)||file==='raw_images_or_lossless_bag') {
      row[4]=1;row[5]=file==='checksums.sha256'?0:1;row[6]='collection_qc';row[7]=`${instruction}:collection_qc`;
    } else if(file==='qc_report.json') {
      row[3]='stereo_raw_collection_qc_v1';row[4]=1;row[5]=1;row[6]='collection_qc_output';row[7]=`${instruction}:collection_qc`;
    } else if(row[0]!=='ART-CAMPAIGN-MANIFEST') {
      row[4]=0;row[6]=deferred.has(file)?'deferred_analysis':'optional_raw_sidecar';
      row[7]=`${instruction}:${deferred.has(file)?'deferred_analysis_reference':'capture'}`;
    }
  }
  function addArtifact(id,file,format,schema,required,validator) {
    if(existing.has(file))return;
    existing.add(file);artifactRows.push([id,file,format,schema,required,file==='checksums.sha256'?0:1,validator,`${instruction}:collection_qc`]);
  }
  requiredFiles.forEach((file,index)=>addArtifact(`ART-RAW-${String(index+1).padStart(2,'0')}`,file,
    file.endsWith('.jsonl')?'jsonl':file.endsWith('.sha256')?'sha256':'json',`raw_collection_file:${file}`,1,'collection_qc'));
  for(const stream of ['left','right','state','px4_target','px4_camera_left','px4_camera_right']) {
    addArtifact(`ART-RAW-BAG-${stream}`,`raw_images_or_lossless_bag/${stream}/**/*`,'directory','lossless_rosbag2_message_zstd',1,'collection_qc');
  }
  addArtifact('ART-RAW-CODE','collector_code/**/*','directory','stereo_collector_code_snapshot_v1',1,'collection_qc');
  addArtifact('ART-RAW-DEFINITIONS','px4_message_definitions/*','directory','px4_message_definition_snapshot_v1',1,'collection_qc');
  addArtifact('ART-RAW-DATASET','dataset_manifest.json','json','stereo_raw_dataset_manifest_v1',1,'collection_qc_output');
  addArtifact('ART-RAW-PREBAG','descent_limit_prebag_application.json','json','descent_limit_prebag_application',0,'optional_raw_sidecar');
  for(const device of ['target','camera_left','camera_right']) for(const message of ['vehicle_local_position','vehicle_attitude','timesync_status']) {
    addArtifact(`ART-RAW-SIDECAR-${device}-${message}`,`px4_${device}_${message}.jsonl`,'jsonl','native_px4_message_sidecar',0,'optional_raw_sidecar');
  }
  artifacts.getRangeByIndexes(0,0,artifactRows.length,8).values=artifactRows;
  for(let r=originalArtifactRowCount;r<artifactRows.length;r++) artifacts.getRangeByIndexes(r,0,1,8).copyFrom(artifacts.getRange('A2:H2'),'all');
  artifacts.getRangeByIndexes(0,0,artifactRows.length,8).values=artifactRows;
  artifacts.getRangeByIndexes(1,0,artifactRows.length-1,8).format.wrapText=true;
  artifacts.getRangeByIndexes(1,0,artifactRows.length-1,8).format.autofitRows();
  const sheet = wb.worksheets.add('CollectionContract');
  sheet.getRange('A1:E2').values = [
    ['contract_id','schema_version','pipeline_mode','px4_scope','required_descent_limit_mps'],
    ['raw_stereo_collection','1.0','raw_only','all_three',2.0],
  ];
  sheet.getRange('A1:E2').format.font = {name:'Arial',size:11};
  sheet.getRange('A1:E1').format = {
    fill:'#e5ecf1',font:{name:'Arial',bold:true,color:'#1c3241'},
    wrapText:true,verticalAlignment:'center',rowHeight:40,
  };
  sheet.getRange('A2:D2').setNumberFormat('@');
  // Keep B2 a text identifier while retaining its explicit minor version in previews.
  sheet.getRange('B2').setNumberFormat('0.0');
  sheet.getRange('E2').setNumberFormat('0.0');
  sheet.getRange('A2:E2').format.rowHeight=25;
  sheet.getRange('A1:A2').format.columnWidth=27;
  sheet.getRange('B1:D2').format.columnWidth=19;
  sheet.getRange('E1:E2').format.columnWidth=33;
  sheet.showGridLines=false;
  wb.recalculate();
  const regions={};
  for (const [sheetName,range] of [['Campaign','A1:D2'],['CollectionContract','A1:E2'],['Guide',`A${guideRows.length+1}:B${guideRows.length+addedGuide.length}`],['ArtifactContract','A8:H12'],['ArtifactContract',`A${artifactRows.length-4}:H${artifactRows.length}`]]) {
    const preview=await wb.render({sheetName,range,scale:1.5,format:'png'});
    await fs.writeFile(path.join(qa,`after_${sheetName}_${range.replaceAll(':','-')}.png`),new Uint8Array(await preview.arrayBuffer()));
    regions[`${sheetName}!${range}`]=(await wb.inspect({kind:'region',sheetId:sheetName,range,maxChars:2500})).ndjson;
  }
  const errors=(await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100},maxChars:2500})).ndjson;
  await fs.mkdir(path.dirname(output),{recursive:true});
  await (await SpreadsheetFile.exportXlsx(wb)).save(output);
  await fs.rename(`${output}.inspect.ndjson`, path.join(qa,'artifact_export_inspect.ndjson')).catch(error => {
    if (error.code !== 'ENOENT') throw error;
  });
  await fs.writeFile(path.join(qa,'artifact_verification.json'),JSON.stringify({
    input_sha256:crypto.createHash('sha256').update(await fs.readFile(input)).digest('hex'),
    output_sha256:crypto.createHash('sha256').update(await fs.readFile(output)).digest('hex'),
    regions,formula_error_scan:errors,runtime_executed:false,
  },null,2));
  console.log(JSON.stringify({output,collection_contract:sheet.getRange('A1:E2').values}));
}
