// Run a copy from .build with the bundled @oai/artifact-tool node_modules link.
// The working directory is this a0 folder. All scientific objects are editable.
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {execFileSync} from 'node:child_process';
import {Presentation, PresentationFile} from '@oai/artifact-tool';

const work=process.cwd();
const build=path.join(work,'.build');
const skill=process.env.PRESENTATIONS_SKILL_DIR;
const py=process.env.POSTER_PYTHON;
if (!skill||!py) throw new Error('Set PRESENTATIONS_SKILL_DIR and POSTER_PYTHON to the selected runtime.');
const {finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
const e=JSON.parse(await fs.readFile(path.join(work,'../evidence.json'),'utf8'));
const D=e.methods, methods=['M0_sensor_only','A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint','ORACLE_true_camera_pose'];
const metric=(yaw,method)=>Number(D[yaw][method].mean_case_rmse_m.toFixed(6));
const mm=v=>v*96/25.4, pt=v=>v*4/3;
const W=mm(841),H=mm(1189), font='Noto Sans CJK KR';
const ink='#152534', muted='#4B5966', blue='#1B5B91', teal='#087F82', orange='#BC6C25', light='#D9E3EA';
const p=Presentation.create({slideSize:{width:W,height:H}});
const s=p.slides.add(); s.background.fill='#FFFFFF';
let seq=0;
function box(x,y,w,h,fill='none',stroke='none',weight=0,geom='rect',name=''){
  return s.shapes.add({geometry:geom,name:name||`evidence-${++seq}`,position:{left:mm(x),top:mm(y),width:mm(w),height:mm(h)},fill,line:{fill:stroke,width:weight,style:'solid'}});
}
function text(str,x,y,w,h,size=28,{bold=false,color=ink,align='left'}={}){
  const z=box(x,y,w,h);z.text=str;z.text.style={typeface:font,fontSize:pt(size),bold,color,alignment:align,verticalAlignment:'top',insets:0,wrap:'square'};return z;
}
function line(x1,y1,x2,y2,color=light,width=2,dash='solid'){
  const l=box(Math.min(x1,x2),Math.min(y1,y2),Math.abs(x2-x1)||.01,Math.abs(y2-y1)||.01,'none',color,width,'line');
  if((x2-x1)*(y2-y1)<0)l.position={...l.position,verticalFlip:true};
  l.line={fill:color,width,style:dash};return l;
}
function section(n,title,x,y,w){
  text(n,x,y,20,18,32,{bold:true,color:blue});text(title,x+24,y,w-24,20,34,{bold:true});line(x,y+24,x+w,y+24,light,2);
}
function tag(str,x,y,w=60,color=ink){text(str,x,y,w,15,23,{color});}
function table(values,x,y,w,h,widths,size=24){
  const t=s.tables.add({rows:values.length,columns:values[0].length,left:mm(x),top:mm(y),width:mm(w),height:mm(h),columnWidths:widths.map(mm),values});
  t.borders.assign({fill:light,width:1,style:'solid'});
  for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){
    const cell=t.getCell(r,c);cell.fill=r===0?'#EAF1F7':r%2===0?'#F5F8FA':'#FFFFFF';
    cell.text.style={typeface:font,fontSize:pt(size),color:ink,bold:r===0,alignment:c===0?'left':'center',verticalAlignment:'middle',insets:mm(3),wrap:'square'};
  }
  return t;
}
function flowNode(label,x,y,w,h){const z=box(x,y,w,h,'#F2F6F9',light,1);z.text=label;z.text.style={typeface:font,fontSize:pt(24),color:ink,alignment:'center',verticalAlignment:'middle',insets:mm(3)};return z;}


const C=JSON.parse(await fs.readFile(path.join(work,'campaign_evidence.json'),'utf8'));
text('RTK 이동 표적을 이용한 장거리 스테레오\n자세 보정과 비행경로의 시뮬레이션 비교',25,20,791,61,60,{bold:true});
text('문태형  한국교통대학교',27,90,789,17,30,{color:ink});
text('Gazebo/PX4 영상·YOLO 검출과 합성 RTK·카메라 IMU를 이용한 분석',27,116,789,18,28,{color:blue});
text('기여  기존 RTK 보정[1]·보정자료 선택[2]을 배경으로, 동일 기록에서 자세 추정·경로순위의 조건 의존성을 평가',27,148,789,18,23,{color:muted});
line(25,176,816,176,blue,4);
section('1','RTK 드론을 이용한 보정',25,189,382);
const org={x:215,y:388},sx=7.5,sy=.28;
const xy=(E,N)=>({x:org.x+E*sx,y:org.y-N*sy});
const L=xy(-12.5,0),R=xy(12.5,0),T=xy(6,350);
for(const N of [300,400,600]){const q=xy(0,N);line(90,q.y,318,q.y,light,1,'dashed');tag(`${N} m`,30,q.y-7,55,muted);}
line(L.x,L.y,T.x,T.y,'#B8C8D3',2);line(R.x,R.y,T.x,T.y,'#B8C8D3',2);
for(const [q,lab] of [[L,'좌 카메라'],[R,'우 카메라']]){box(q.x-7,q.y-4,14,8,blue,'none');text(lab,q.x-27,q.y+9,70,15,23);}
line(L.x,L.y+29,R.x,R.y+29,ink,2);text('기선 25 m',168,419,100,15,24,{bold:true});
const va=xy(0,600),vb=xy(0,400);line(va.x,va.y,vb.x,vb.y,'#6B7280',4,'dashed');
text('V0 평가\nN 600–400 m',274,222,128,33,23,{color:muted});
const colors=['#4B5966','#C2832B',blue,teal,'#8863A2'];
for(let j=0;j<5;j++){
 const amp=[0,3,6,3,6][j];let old=null;
 for(let i=0;i<=36;i++){const u=i/36,E=j===0?0:j<=2?amp*Math.sin(Math.PI*u)**2:amp*Math.sin(2*Math.PI*u)**3,q=xy(E,400-100*u);if(old)line(old.x,old.y,q.x,q.y,colors[j],3);old=q;}
}
box(T.x-3,T.y-3,6,6,blue,'none',0,'ellipse');text('RTK 탑재 드론\nP0–P4 보정\nN 400–300 m',281,279,125,46,23,{color:blue});
line(50,394,75,394,ink,2);line(50,394,50,369,ink,2);tag('E',76,386,20);tag('N',42,353,20);
const labs=['P0 직선','P1 활 3 m','P2 활 6 m','P3 S 3 m','P4 S 6 m'];
for(let i=0;i<5;i++)text(labs[i],25+i*77,442,76,15,19,{color:colors[i],bold:true});
text('명목 ENU 평면·축별 축척 상이. 범례 m=동서 편위 진폭.\n영상1280×720 px, f=8241.65 px, 광축20°, U=N tan20°.\n합성 σRTK(ENU)=(.02,.02,.04)m, 카메라 σIMU(RP)=.02°.',25,463,382,29,19.5,{color:ink});
text('G0·P2·전체 유효쌍·RPY, 초기 yaw 오차(좌/우)=0°/+0.5°.\n기록5×MC100의 3D RMSE 사례평균(m).\nM0=카메라 RTK/IMU+초기yaw(무보정). 참값=GT 카메라 중심·회전.',25,498,382,26,19.5,{color:ink});
table([['무보정 M0','A','B','C','참 위치·자세'],['119.475','1.180','1.180','26.951','1.142']],25,528,382,27,[76.4,76.4,76.4,76.4,76.4],18);
section('2','39개 시뮬레이션 기록과 비교',435,189,381);
table([
 ['그룹','렌더링 heading 좌/우','보정 기록','V0','합계'],
 ['G0','0° / 0°','P0–P4 각 5','5','30'],
 ['G1','+0.5° / −0.5°','P0·P4 각 3','3','9'],
 ['합계','카메라 구성 2개','31','8','39'],
],435,229,381,78,[58,133,96,44,50],21);
text('G0는 추정 초기 yaw 7조건, G1은 초기 heading 좌우 0°.',435,313,381,14,19,{color:muted});
table([
 ['방법','표적 3D 위치 제약','카메라 자세'],
 ['A','드론 RTK의 투영 공분산 가중','카메라별 추정'],
 ['B','영상쌍별 공유점 Xk + RTK 제약','양쪽 공동'],
 ['C','공유점 Xk, 드론 RTK 미사용','양쪽 공동'],
],435,335,381,86,[44,220,117],20);
text('B/C의 Xk는 영상쌍별 잠재 ENU 표적점. 카메라 중심 XYZ는 측정 RTK에 고정.',435,428,381,15,19.5,{color:ink});
flowNode('좌우 YOLO [u,v] + 카메라 RTK/IMU + 드론 RTK(A/B)',435,450,381,22);
box(484,476,8,7,muted,'none',0,'downArrow');
flowNode('자세 추정\n중심 XYZ 고정',435,488,111,31);
flowNode('자세 동결\nV0 삼각측량',570,488,111,31);
flowNode('드론 ENU 위치\nGT와 3D RMSE',705,488,111,31);
box(553,500,9,7,muted,'none',0,'rightArrow');box(688,500,9,7,muted,'none',0,'rightArrow');
text('V0는 새 영상 검출쌍으로 평가하며 자세를 재추정하지 않는다.\nGT=vehicle reference 위치. GT는 센서 생성·평가 전용.',435,528,381,20,18,{color:muted});

section('3','다섯 경로의 사전 선정과 V0 평가',25,561,791);
text('G0·초기(0,0)·MC0의 보정 공분산과 중심 공분산을 명목 V0의 5개 표적점에 국소 전파',25,597,791,17,24,{bold:true,color:blue});
text('선정 점수: 경로별 5기록×A/B/C의 타깃 평균 3D σ 15개에서 중앙값 최소. V0 관찰·오차 열람 전 P2 선정.',25,619,791,17,20,{color:muted});
const ax={textStyle:{fontSize:pt(23),fill:ink},line:{fill:'#687784',width:1},majorGridlines:{fill:light,width:1}};
function pathChart(scope,x,y,w,h){
 const series=['A','B'].map((m,i)=>({name:m,values:C.path_rows.map(r=>Number(Number(r[`${scope}_${m}_m`]).toFixed(6))),line:{fill:i?teal:blue,width:4},marker:{symbol:i?'diamond':'circle',size:12,fill:i?teal:blue},smooth:false}));
 const ch=s.charts.add('line',{position:{left:mm(x),top:mm(y),width:mm(w),height:mm(h)},categories:C.path_rows.map(r=>r.path),series,lineOptions:{smooth:false},hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(22),fill:ink}},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,title:{text:'3D RMSE (m)',textStyle:{fontSize:pt(20),fill:ink}},min:1.16,max:1.21,majorUnit:.01,numberFormatCode:'0.00'},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false}});
 applyPresentationChartFont(ch,{fontFamily:font});return ch;
}
text('전체 유효쌍  관찰 평균 최저 P0',25,645,382,18,26,{bold:true});
text('시간 층화 200쌍  관찰 평균 최저 P2',435,645,381,18,26,{bold:true});
pathChart('all_data',25,673,382,140);pathChart('matched_200',435,673,381,140);
text('G0·RPY_IMU. 초기 yaw 오차(좌/우)는 (0,0), (0,±0.5°), (±0.5°,±0.5°) 4조합으로 총 7조건. 각 점은 5기록×7조건×MC100의 사례평균.\n세로축 범위 1.16–1.21 m. 중복 없는 시간 층화 200쌍 규칙은 보정·V0 평가 프레임을 함께 변경하므로 보정 예산만의 효과로 해석할 수 없다.',25,824,791,40,20.5,{color:ink});

section('4','roll·pitch도 추정하면 좋은가',25,884,382);
section('5','센서 오차에 따른 변화',435,884,381);
text('RPY: roll·pitch 추정(IMU 유한 사전정보) / YAW: 동일 측정값 고정',25,916,382,17,20,{color:ink});
const deltas=C.variant_comparison.map(r=>Number(r.delta_mm.toFixed(6)));
const ch3=s.charts.add('bar',{
 position:{left:mm(25),top:mm(940),width:mm(382),height:mm(112)},categories:['G0 A','G0 B','G1 A','G1 B'],
 series:[{name:'RPY_IMU − YAW_ONLY',values:deltas,fill:blue,points:[{idx:3,fill:orange}]}],hasLegend:false,
 barOptions:{direction:'column',grouping:'clustered',gapWidth:85},xAxis:{...ax,majorGridlines:null,tickLabelPosition:'low'},yAxis:{...ax,title:{text:'ΔRMSE (mm)',textStyle:{fontSize:pt(20),fill:ink}},min:-25,max:15,majorUnit:10,numberFormatCode:'0'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00',textStyle:{fontSize:pt(22),fill:ink}},
});applyPresentationChartFont(ch3,{fontFamily:font});
const scen=['기본','IMU σRP 0.05°','카메라 RTK 고잡음'];
function sensor(v){return [C.sensitivity_baseline[v],C.sensitivity.find(r=>r.factor==='camera_imu_roll_pitch_sigma_deg'&&r.variant===v).mean_rmse_m,C.sensitivity.find(r=>r.factor==='camera_rtk_sigma_xyz_m'&&r.variant===v).mean_rmse_m].map(x=>Number(x.toFixed(6)));}
const ch4=s.charts.add('bar',{
 position:{left:mm(435),top:mm(922),width:mm(381),height:mm(130)},categories:scen,
 series:[{name:'RPY_IMU',values:sensor('RPY_IMU'),fill:blue},{name:'YAW_ONLY',values:sensor('YAW_ONLY'),fill:teal}],hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(22),fill:ink}},
 barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,title:{text:'3D RMSE (m)',textStyle:{fontSize:pt(20),fill:ink}},min:0,max:2,majorUnit:.5,numberFormatCode:'0.0'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false},
});applyPresentationChartFont(ch4,{fontFamily:font});
text('ΔRMSE=사례별 [RMSE(RPY)−RMSE(YAW)]의 평균(mm).\n음수=RPY 오차가 낮음. 동일 입력 paired·전체 유효쌍.\nG0: 5경로×5기록×초기7×MC100=17,500 사례/방법.\nG1: 2경로×3기록×초기(0,0)×MC100=600 사례/방법.\n카메라쌍 자세 6대2 변수. 그룹 간 직접 비교 제한.',25,1060,382,40,18.5,{color:ink});
text('G0·P2·A·초기 yaw (0,0)·전체 유효쌍. RMSE 사례평균(m).\n한 요인씩 변경, 조건별 기록 5개 × MC100.\n고잡음 RTK σ(E,N,U)=(0.1,0.1,0.2) m.',435,1061,381,37,20,{color:ink});
line(25,1104,816,1104,blue,3);
text('결론',25,1117,58,18,28,{bold:true,color:blue});
text('자세 추정 범위와 보정 경로의 효과는 조건에 의존했다. 카메라 위치오차를 포함한 평가가 필요하다.',91,1117,725,28,27,{bold:true});
text('동일 영상 기록을 공유하는 초기값·센서 MC 재분석. 기록 반복의 확률적 독립성·우열의 유의성·실장비 성능은 미검증.\n위치·오차는 ENU m, 광선은 optical RDF, R_WC는 RDF→ENU. 참 자세 진단은 평가 전용이며 이론적 하한이 아니다.',25,1152,791,22,18.5,{color:ink});
text('[1] Zhang et al. Journal of Sensors, 2022. doi:10.1155/2022/8573315.   [2] Schneider et al. IEEE Sensors Journal, 2019. doi:10.1109/JSEN.2019.2893809.',25,1178,791,8,16,{color:ink});
s.speakerNotes.text=`Authors: 문태형, 한국교통대학교. Study question: camera attitude calibration with RTK UAV as mobile target, and practical flight path selection. ${JSON.stringify(C)}\nP2/Y1 control example source ${JSON.stringify(e)}\nNo new simulation, calibration or hardware experiment. G0 initialization changes differ from physically rendered G1 camera headings. RPY_IMU estimates six camera attitude parameters with finite IMU RP priors; YAW_ONLY estimates two headings while fixing measured RP; centers are fixed. Variants panel is paired within group/method, with G0 17500 cases per method and G1 600. Graph 3 metric is mean-case RMSE difference in millimetres. Sensitivity panel is A/P2/Y0/all_data OFAT; no branch mixing. P2 path was frozen before V0. The all/200 protocol changes calibration and evaluation frames, so cannot identify calibration-budget causality. Literature: Zhang et al. doi:10.1155/2022/8573315; Schneider et al. doi:10.1109/JSEN.2019.2893809.`;
await fs.mkdir(build,{recursive:true});await fs.mkdir(path.join(work,'output'),{recursive:true});
const draft=path.join(build,'candidate_review_final.pptx');await(await PresentationFile.exportPptx(p)).save(draft);
const final=path.join(work,'output','rtk_stereo_campaign_A0_reviewed_ko.pptx');
const result=await finalizePresentation({workspaceDir:work,candidatePath:draft,finalPath:final,pythonExecutable:py,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','30276000,42804000','--validate-heading-fit','--require-native-table-slide','1'],
 explicitTotalSlideCount:1,requiredNativeTableOwnerSlides:[1],requiredNativeChartOwnerSlides:[1],materializeLiteralChartWorkbooks:true,
 fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation_review_final.json')});
console.log(JSON.stringify({final,sha256:result.finalSha256,charts:result.nativeChartValidation,layout:result.presentationLayout.finding_count}));
