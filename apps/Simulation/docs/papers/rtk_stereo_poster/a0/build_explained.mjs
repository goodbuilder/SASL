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
function arrow(x1,y1,x2,y2,color=ink,width=2){
 line(x1,y1,x2,y2,color,width);
 const z=box(x2-2.2,y2-2.2,4.4,4.4,color,'none',0,'triangle');
 z.position={...z.position,rotation:Math.atan2(y2-y1,x2-x1)*180/Math.PI+90};
}
text('RTK 이동 표적을 이용한 장거리 스테레오\n자세 보정과 비행경로의 시뮬레이션 비교',25,19,791,53,60,{bold:true});
text('문태형  한국교통대학교',27,77,789,14,28);
text('Gazebo/PX4 영상·YOLO 검출과 합성 RTK·카메라 IMU를 이용한 분석',27,100,789,16,26,{color:blue});
text('동일 기록에서 카메라 자세 추정 범위·RTK 결합 방법·보정 경로의 영향을 비교한다 [1,2].',27,124,789,15,23,{color:ink});
line(25,146,816,146,blue,4);

section('1','카메라와 드론의 3차원 배치',25,159,382);
// Oblique linear projection of nominal world ENU. Different axis scales are disclosed.
const origin={x:150,y:383},se=6.8,sn=.18,sz=.60;
const project=(E,N,U)=>({x:origin.x+se*E+sn*N,y:origin.y+1.2*E-.09*N-sz*U});
const corners=[project(-18,0,0),project(18,0,0),project(18,600,0),project(-18,600,0)];
for(let i=0;i<4;i++){const a=corners[i],b=corners[(i+1)%4];line(a.x,a.y,b.x,b.y,'#D5DEE6',1.4);}
for(const n of [300,400,600]){const a=project(-18,n,0),b=project(18,n,0);line(a.x,a.y,b.x,b.y,'#E0E6EB',1,'dashed');}
const g=project(0,0,0),E=project(20,0,0),N=project(0,650,0),U=project(0,0,260);
arrow(g.x,g.y,E.x,E.y,'#A84F43',2.3);arrow(g.x,g.y,N.x,N.y,'#3F7B60',2.3);arrow(g.x,g.y,U.x,U.y,blue,2.3);
text('E 동 (+)',E.x-6,E.y+4,80,13,21,{color:'#A84F43'});
text('N 북 (+)',N.x+3,N.y-9,85,13,21,{color:'#3F7B60'});
text('U 상 (+)',U.x-17,U.y-14,85,13,21,{color:blue});
text('지면 U=0',315,397,84,13,20,{color:muted});
const L=project(-12.5,0,.1),R=project(12.5,0,.1),T=project(6,350,350*Math.tan(Math.PI/9));
for(const [q,lab,tx,ty] of [[L,'좌 카메라',28,372],[R,'우 카메라',237,405]]){box(q.x-5,q.y-4,10,8,blue,'none');text(lab,tx,ty,85,13,21);}
line(L.x,L.y,R.x,R.y,ink,2.5);text('기선 25 m',122,407,105,14,23,{bold:true});
line(L.x,L.y,T.x,T.y,'#9EAFBC',1.8);line(R.x,R.y,T.x,T.y,'#9EAFBC',1.8);
for(const n of [300,600]){const a=project(0,n,0),b=project(0,n,n*Math.tan(Math.PI/9));line(a.x,a.y,b.x,b.y,'#B9C4CE',1,'dashed');}
const va=project(0,600,600*Math.tan(Math.PI/9)),vb=project(0,400,400*Math.tan(Math.PI/9));
line(va.x,va.y,vb.x,vb.y,'#687683',4,'dashed');
text('평가 V0\nN 600–400 m\nU 218–146 m',283,204,123,43,21,{color:muted});
const colors=['#4B5966','#C2832B',blue,teal,'#8863A2'];
for(let j=0;j<5;j++){let prev=null;const amp=[0,3,6,3,6][j];for(let i=0;i<=36;i++){const t=i/36,n=400-100*t,east=j===0?0:j<=2?amp*Math.sin(Math.PI*t)**2:amp*Math.sin(2*Math.PI*t)**3;const q=project(east,n,n*Math.tan(Math.PI/9));if(prev)line(prev.x,prev.y,q.x,q.y,colors[j],3);prev=q;}}
box(T.x-2.8,T.y-2.8,5.6,5.6,blue,'none',0,'ellipse');
text('보정 P0–P4\nN 400–300 m\nU 146–109 m',282,274,124,43,21,{color:blue});
const labels=['P0 직선','P1 활 3 m','P2 활 6 m','P3 S 3 m','P4 S 6 m'];
labels.forEach((x,i)=>text(x,25+i*77,426,76,13,18.5,{color:colors[i],bold:true}));
text('ENU 3차원 개념도, 각 축 축척 상이. U=N tan20°.\n범례 3·6 m는 동서방향 편위 진폭.\n카메라 (E,N,U)=(-12.5,0,.1), (+12.5,0,.1) m.',25,442,382,30,18.5,{color:ink});

section('2','카메라 방향은 어떻게 보정했나',435,159,381);
text('A 방법 예: RTK로 예상한 영상 위치를 YOLO 검출점에 맞춘다.',435,194,381,22,24,{bold:true,color:blue});
function pixelFrame(x,title,before){
 text(title,x,221,175,14,22,{bold:true});box(x,239,175,83,'#FFFFFF','#B8C6D1',1.6);
 const ox=x+111,oy=293,px=x+(before?52:106),py=before?267:288;
 line(ox-3,oy,ox+3,oy,blue,3);line(ox,oy-3,ox,oy+3,blue,3);
 box(px-3.3,py-3.3,6.6,6.6,'none',orange,3,'ellipse');
 if(before)arrow(px+5,py+3,ox-6,oy-2,orange,2);
 text(before?'차이가 큼':'차이가 작아짐',x+56,251,115,14,19,{color:orange});
 arrow(x+12,305,x+29,305,muted,1.2);arrow(x+12,305,x+12,316,muted,1.2);
 text('u',x+31,300,10,10,16,{color:muted});text('v',x+6,315,10,10,16,{color:muted});
}
pixelFrame(435,'보정 전: 현재 방향각',true);pixelFrame(641,'보정 후: 조정한 방향각',false);
text('파랑 +: YOLO 검출점(고정)   주황 ○: RTK 예상점 (영상 좌표, px)\n설명용 개념도이며 실제 측정 픽셀을 표시한 그림은 아니다.',435,329,381,25,19.5);
const steps=[
 '① 고정: 카메라 RTK 위치와 내부파라미터를 고정한다.',
 '② 예측: 드론 RTK 위치와 현재 방향각으로 예상점을 구한다.',
 '③ 최적화: 여러 시점의 위치 차이를 종합해,\n전체 오차가 작아지는 카메라 방향각을 찾는다.',
 '④ 평가: V0 영상으로 구한 드론 3D 위치를\n시뮬레이터 참 위치(vehicle_reference_link)와 비교한다.',
];steps.forEach((t,i)=>text(t,435,367+i*21,381,20,22));
text('RTK 불확실성과 IMU 기울기 제약을 반영한 가중 비선형 최적화.',435,453,381,15,18.5,{color:muted});

section('3','무엇을 바꾸어 비교했나',25,482,791);
table([
 ['비교 축','비교한 조건'],
 ['드론 이동 경로','직선 P0 / 활 P1·P2 / S P3·P4'],
 ['추정할 카메라 각도','yaw만 / roll·pitch·yaw 모두'],
 ['관측 결합 방법','카메라별 A / 공동 B / 드론 RTK 제외 C'],
],25,520,382,80,[130,252],21);
table([
 ['방법','함께 조정하는 값','드론 RTK 역할'],
 ['A','카메라별 방향각','예상점 계산·불확실성 가중'],
 ['B','좌우 방향각 + 시점별 드론 위치','RTK와 멀어지면 벌점'],
 ['C','좌우 방향각 + 시점별 드론 위치','사용하지 않음'],
],435,520,381,80,[42,183,156],20);
text('자료 수: 보정 31개 + 별도 V0 평가 8개 = 39개 기록.\nG0: 카메라 수평방향 0°/0°, (P0–P4,V0) 각5 = 30개.\nG1: +0.5°/−0.5°, (P0,P4,V0) 각3 = 9개.',25,607,382,33,19.5);
text('카메라 RTK 중심은 모든 방법에서 고정.\nRPY: IMU 제약 아래 roll·pitch도 추정. Yaw-only: 측정 RP 고정.\n영상1280×720, f8241.65px, 광축20°. 합성 σRTK(ENU)=(.02,.02,.04)m, σIMU(RP)=.02°.',435,607,381,38,18.5);
text('보정 효과 예시  G0·P2·전체 유효쌍·RPY, 초기 yaw 오차(좌/우)=0°/+0.5°, 기록5×MC100의 RMSE 사례평균(m).\n센서값 그대로 M0 119.475 / A 1.180 / B 1.180 / C 26.951 / 참 카메라 중심·회전 진단 1.142 (평가 전용).',25,648,791,26,18.5,{color:ink});

section('4','비행 경로에 따른 V0 위치오차',25,689,791);
text('사전 선정: G0·초기(0,0)·첫 센서 MC trial의 보정·중심 공분산을 V0 명목 5점에 전파.\n경로별 5기록×A/B/C의 타깃 평균 3D σ 15개 중앙값 최소로 P2 선정. V0 관찰·오차는 선정에 미사용.',25,724,791,26,19.5,{color:muted});
const ax={textStyle:{fontSize:pt(23),fill:ink},line:{fill:'#687784',width:1},majorGridlines:{fill:light,width:1}};
function pathChart(scope,x,y,w,h){const series=['A','B'].map((m,i)=>({name:m,values:C.path_rows.map(r=>Number(Number(r[`${scope}_${m}_m`]).toFixed(6))),line:{fill:i?teal:blue,width:4},marker:{symbol:i?'diamond':'circle',size:11,fill:i?teal:blue},smooth:false}));const ch=s.charts.add('line',{position:{left:mm(x),top:mm(y),width:mm(w),height:mm(h)},categories:C.path_rows.map(r=>r.path),series,lineOptions:{smooth:false},hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(21),fill:ink}},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,title:{text:'3D RMSE (m)',textStyle:{fontSize:pt(20),fill:ink}},min:1.16,max:1.21,majorUnit:.01,numberFormatCode:'0.00'},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false}});applyPresentationChartFont(ch,{fontFamily:font});}
text('전체 유효쌍  관찰 평균 최저 P0',25,760,382,17,24,{bold:true});text('시간 층화 200쌍  관찰 평균 최저 P2',435,760,381,17,24,{bold:true});
pathChart('all_data',25,785,382,112);pathChart('matched_200',435,785,381,112);
text('G0·RPY_IMU, 7초기 yaw 오차(좌/우): (0,0), (0,±0.5°), (±0.5°,±0.5°) 4조합. 각 점은 5기록×7조건×MC100 사례평균.\n200쌍 규칙은 보정·V0 평가 프레임을 함께 바꾸므로 보정 예산만의 효과로 해석할 수 없다. 세로축 범위 1.16–1.21 m.',25,906,791,29,18.5);

section('5','roll·pitch도 추정하면 좋은가',25,952,382);section('6','센서 오차에 따른 변화',435,952,381);
text('RPY: RP 추정(IMU 사전정보) / YAW: 동일 측정 RP 고정',25,984,382,15,18.5);
const deltas=C.variant_comparison.map(r=>Number(r.delta_mm.toFixed(6)));
const ch3=s.charts.add('bar',{position:{left:mm(25),top:mm(1007),width:mm(382),height:mm(99)},categories:['G0 A','G0 B','G1 A','G1 B'],series:[{name:'RPY_IMU − YAW_ONLY',values:deltas,fill:blue,points:[{idx:3,fill:orange}]}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:85},xAxis:{...ax,majorGridlines:null,tickLabelPosition:'low'},yAxis:{...ax,title:{text:'ΔRMSE (mm)',textStyle:{fontSize:pt(20),fill:ink}},min:-25,max:15,majorUnit:10,numberFormatCode:'0'},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00',textStyle:{fontSize:pt(21),fill:ink}}});applyPresentationChartFont(ch3,{fontFamily:font});
function sensor(v){return [C.sensitivity_baseline[v],C.sensitivity.find(r=>r.factor==='camera_imu_roll_pitch_sigma_deg'&&r.variant===v).mean_rmse_m,C.sensitivity.find(r=>r.factor==='camera_rtk_sigma_xyz_m'&&r.variant===v).mean_rmse_m].map(x=>Number(x.toFixed(6)));}
const ch4=s.charts.add('bar',{position:{left:mm(435),top:mm(986),width:mm(381),height:mm(120)},categories:['기본','IMU σRP 0.05°','카메라 RTK 고잡음'],series:[{name:'RPY_IMU',values:sensor('RPY_IMU'),fill:blue},{name:'YAW_ONLY',values:sensor('YAW_ONLY'),fill:teal}],hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(21),fill:ink}},barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,title:{text:'3D RMSE (m)',textStyle:{fontSize:pt(20),fill:ink}},min:0,max:2,majorUnit:.5,numberFormatCode:'0.0'},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false}});applyPresentationChartFont(ch4,{fontFamily:font});
text('ΔRMSE=사례별 [RMSE(RPY)−RMSE(YAW)] 평균(mm). 음수는 RPY가 낮음.\n동일 입력 paired·전체 유효쌍. G0:5경로×5기록×초기7×MC100=17,500/방법.\nG1:2경로×3기록×초기heading(0,0)×MC100=600/방법. 그룹 간 직접 비교 제한.',25,1115,382,33,17.5);
text('G0·P2·A·초기 yaw(0,0)·전체 유효쌍, 5기록×MC100의 RMSE 사례평균.\n한 요인씩 변경. 고잡음 RTK σ(E,N,U)=(0.1,0.1,0.2) m.',435,1115,381,33,18.5);
line(25,1149,816,1149,blue,3);
text('조건에 따라 자세 추정법과 경로순위가 달랐다. 카메라 위치오차도 함께 평가해야 한다.',25,1157,791,13,23,{bold:true});
text('동일 기록의 초기값·센서 MC 재분석. 기록 독립성·통계적 우열·실장비 성능 미검증. 위치 ENU m, 광선 optical RDF, R_WC: RDF→ENU. 참 진단은 이론 하한이 아니다.',25,1172,791,7,14.5,{color:ink});
text('[1] Zhang et al., Journal of Sensors 2022, doi:10.1155/2022/8573315.   [2] Schneider et al., IEEE Sensors Journal 2019, doi:10.1109/JSEN.2019.2893809.',25,1181,791,7,14.5,{color:ink});
s.speakerNotes.text=`Authors: 문태형, 한국교통대학교. Simulation-only poster revision responding to user comprehension feedback. Geometry is a native editable 3-D ENU schematic with explicitly unequal axis scales, not a screenshot or measured trajectory. Projection: x=150+6.8E+0.18N, y=383+1.2E-0.09N-0.60U; camera centers (-12.5,0,.1)/(+12.5,0,.1)m; trajectories U=N*tan20deg. Before/after pixel panels are conceptual, not observations or measured improvement; observed YOLO point stays fixed, projected point changes with estimated angles. Method A illustration uses measured drone RTK projection with propagated covariance and fixed camera centers. B/C additionally profile per-pair latent ENU target positions, B penalizes deviation from RTK and C excludes drone RTK. Camera IMU RP constraints remain. Data and results unchanged: ${JSON.stringify(C)}\nControl example ${JSON.stringify(e)}\nSources: calibration_solver.py _a_camera/_joint_residual/_fit_latent_points and solve_calibration; frozen v1_2 specification. All 4 chart caches preserve existing results to six decimal places. No new solver run or simulator flight. References [1] Zhang et al., Journal of Sensors2022, doi:10.1155/2022/8573315; [2] Schneider et al., IEEE Sensors Journal2019, doi:10.1109/JSEN.2019.2893809.`;
await fs.mkdir(build,{recursive:true});await fs.mkdir(path.join(work,'output'),{recursive:true});
const draft=path.join(build,'candidate_3d_calibration.pptx');await(await PresentationFile.exportPptx(p)).save(draft);
const final=path.join(work,'output','rtk_stereo_campaign_A0_3d_calibration_ko.pptx');
const result=await finalizePresentation({workspaceDir:work,candidatePath:draft,finalPath:final,pythonExecutable:py,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','30276000,42804000','--validate-heading-fit','--require-native-table-slide','1'],explicitTotalSlideCount:1,requiredNativeTableOwnerSlides:[1],requiredNativeChartOwnerSlides:[1],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation_3d_calibration.json')});
console.log(JSON.stringify({final,sha256:result.finalSha256,layout:result.presentationLayout.finding_count,charts:result.nativeChartValidation.passed}));
