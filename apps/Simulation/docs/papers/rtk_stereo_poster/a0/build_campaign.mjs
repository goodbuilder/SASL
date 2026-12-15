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
text('RTK 이동 표적을 이용한 장거리 스테레오\n카메라 자세 보정과 비행경로 비교',25,24,791,65,64,{bold:true});
text('드론을 어디로 날리고 카메라 자세를 어떻게 추정해야 하는가',27,111,789,23,34,{color:blue});
text('39개 기록 슬롯   보정 경로 5개   자세 추정 범위 2개   A/B/C 방법 비교',27,148,789,18,26,{color:muted});
line(25,176,816,176,blue,4);
section('1','RTK 드론을 이용한 보정',25,189,382);
const org={x:215,y:419},sx=7.5,sy=.28;
const xy=(E,N)=>({x:org.x+E*sx,y:org.y-N*sy});
const L=xy(-12.5,0),R=xy(12.5,0),T=xy(6,350);
for(const N of [300,400,600]){const q=xy(0,N);line(90,q.y,318,q.y,light,1,'dashed');tag(`${N} m`,30,q.y-7,55,muted);}
line(L.x,L.y,T.x,T.y,'#B8C8D3',2);line(R.x,R.y,T.x,T.y,'#B8C8D3',2);
for(const [q,lab] of [[L,'좌 카메라'],[R,'우 카메라']]){box(q.x-7,q.y-4,14,8,blue,'none');text(lab,q.x-27,q.y+9,70,15,23);}
line(L.x,L.y+29,R.x,R.y+29,ink,2);text('기선 25 m',168,450,100,15,24,{bold:true});
const va=xy(0,600),vb=xy(0,400);line(va.x,va.y,vb.x,vb.y,'#6B7280',4,'dashed');
text('V0 평가\nN 600–400 m',274,242,128,33,23,{color:muted});
const colors=['#4B5966','#C2832B',blue,teal,'#8863A2'];
for(let j=0;j<5;j++){
 const amp=[0,3,6,3,6][j];let old=null;
 for(let i=0;i<=36;i++){const u=i/36,E=j===0?0:j<=2?amp*Math.sin(Math.PI*u)**2:amp*Math.sin(2*Math.PI*u)**3,q=xy(E,400-100*u);if(old)line(old.x,old.y,q.x,q.y,colors[j],3);old=q;}
}
box(T.x-3,T.y-3,6,6,blue,'none',0,'ellipse');text('RTK 탑재 드론\nP0–P4 보정\nN 400–300 m',281,310,125,46,23,{color:blue});
line(50,425,75,425,ink,2);line(50,425,50,400,ink,2);tag('E',76,417,20);tag('N',42,384,20);
const labs=['P0 직선','P1 활 3 m','P2 활 6 m','P3 S 3 m','P4 S 6 m'];
for(let i=0;i<5;i++)text(labs[i],25+i*77,477,76,15,20,{color:colors[i],bold:true});
text('명목 ENU 평면, 축별 축척 상이. U = N tan 20°\n영상 1280×720 px, f = 8241.65 px, 광축 고각 20°\n합성 RTK σ(E,N,U)=(0.02,0.02,0.04) m, IMU σRP=0.02°',25,501,382,41,21,{color:muted});
section('2','39개 슬롯과 비교 방법',435,189,381);
table([
 ['그룹','실제 좌/우 yaw','보정','V0','합계'],
 ['G0','0° / 0°','P0–P4 각 5','5','30'],
 ['G1','+0.5° / −0.5°','P0·P4 각 3','3','9'],
 ['합계','카메라 배치 2개','31','8','39'],
],435,229,381,99,[65,119,105,44,48],23);
table([
 ['방법','드론 RTK','자세 추정','P2/Y1/RPY RMSE m'],
 ['A','사용','카메라별','1.180'],
 ['B','사용','양쪽 공동','1.180'],
 ['C','미사용','양쪽 공동','26.951'],
],435,346,381,88,[53,86,103,139],23);
text('P2/Y1 무보정 M0: 119.475 m, 참 자세 진단: 1.142 m\n카메라 중심 XYZ는 측정 RTK 위치에 고정',435,445,381,30,21,{color:muted});
const f1=flowNode('경로별 보정',435,487,111,32),f2=flowNode('설정·경로 동결',570,487,111,32),f3=flowNode('별도 V0 평가',705,487,111,32);
box(553,499,9,7,muted,'none',0,'rightArrow');box(688,499,9,7,muted,'none',0,'rightArrow');
text('기록에 센서 MC100 적용. GT는 센서 생성·평가 전용.',435,530,381,16,20,{color:muted});

section('3','다섯 경로의 선정과 실제 평가',25,561,791);
text('사전 불확실성 점수는 P2를 선정했지만, 실제 위치오차의 최저 경로는 표본 규칙에 따라 달랐다.',25,597,791,18,27,{bold:true,color:blue});
const ax={textStyle:{fontSize:pt(23),fill:ink},line:{fill:'#687784',width:1},majorGridlines:{fill:light,width:1}};
function pathChart(scope,x,y,w,h){
 const series=['A','B'].map((m,i)=>({name:m,values:C.path_rows.map(r=>Number(Number(r[`${scope}_${m}_m`]).toFixed(6))),line:{fill:i?teal:blue,width:4},marker:{symbol:i?'diamond':'circle',size:12,fill:i?teal:blue},smooth:false}));
 const ch=s.charts.add('line',{position:{left:mm(x),top:mm(y),width:mm(w),height:mm(h)},categories:C.path_rows.map(r=>r.path),series,lineOptions:{smooth:false},hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(22),fill:ink}},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,min:1.16,max:1.21,majorUnit:.01,numberFormatCode:'0.00'},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false}});
 applyPresentationChartFont(ch,{fontFamily:font});return ch;
}
text('전체 유효쌍  최저 P0',25,627,382,18,28,{bold:true});
text('시간 층화 200쌍  최저 P2',435,627,381,18,28,{bold:true});
pathChart('all_data',25,652,382,153);pathChart('matched_200',435,652,381,153);
text('G0 / RPY_IMU / Y0–Y6. 세로축: 사례별 3D RMSE 평균(m), 범위 1.16–1.21 m. 경로별 기록 5개 × 7초기값 × MC100.\n200쌍 규칙은 보정과 V0 평가 프레임을 함께 변경한다. 보정 예산만의 효과로 해석할 수 없다.',25,815,791,28,20,{color:muted});

section('4','roll·pitch도 추정하면 좋은가',25,866,382);
section('5','센서 오차에 따른 변화',435,866,381);
const deltas=C.variant_comparison.map(r=>Number(r.delta_mm.toFixed(6)));
const ch3=s.charts.add('bar',{
 position:{left:mm(25),top:mm(906),width:mm(382),height:mm(145)},categories:['G0 A','G0 B','G1 A','G1 B'],
 series:[{name:'RPY_IMU − YAW_ONLY',values:deltas,fill:blue,points:[{idx:3,fill:orange}]}],hasLegend:false,
 barOptions:{direction:'column',grouping:'clustered',gapWidth:85},xAxis:{...ax,majorGridlines:null,tickLabelPosition:'low'},yAxis:{...ax,min:-25,max:15,majorUnit:10,numberFormatCode:'0'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00',textStyle:{fontSize:pt(22),fill:ink}},
});applyPresentationChartFont(ch3,{fontFamily:font});
const scen=['기본','IMU σRP 0.05°','카메라 RTK 고잡음'];
function sensor(v){return [C.sensitivity_baseline[v],C.sensitivity.find(r=>r.factor==='camera_imu_roll_pitch_sigma_deg'&&r.variant===v).mean_rmse_m,C.sensitivity.find(r=>r.factor==='camera_rtk_sigma_xyz_m'&&r.variant===v).mean_rmse_m].map(x=>Number(x.toFixed(6)));}
const ch4=s.charts.add('bar',{
 position:{left:mm(435),top:mm(906),width:mm(381),height:mm(145)},categories:scen,
 series:[{name:'RPY_IMU',values:sensor('RPY_IMU'),fill:blue},{name:'YAW_ONLY',values:sensor('YAW_ONLY'),fill:teal}],hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(22),fill:ink}},
 barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,min:0,max:2,majorUnit:.5,numberFormatCode:'0.0'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false},
});applyPresentationChartFont(ch4,{fontFamily:font});
text('RMSE 차이 (RPY−YAW), mm. 음수이면 RPY가 낮음.\n카메라 자세 변수 6개(RPY)와 2개(YAW) 비교.\nG0: P0–P4, G1: P0·P4. 그룹 간 직접 성능 비교는 제한적.',25,1061,382,37,19,{color:muted});
text('P2 / A / Y0 / 전체 표본. 사례별 RMSE 평균(m).\n한 요인씩 변경, 조건별 기록 5개 × MC100.\n고잡음 RTK σ(E,N,U)=(0.1,0.1,0.2) m.',435,1061,381,37,19,{color:muted});
line(25,1104,816,1104,blue,3);
text('결론',25,1117,58,18,28,{bold:true,color:blue});
text('자세 추정 범위와 보정 경로의 효과는 조건에 의존했다. 카메라 위치오차를 포함한 평가가 필요하다.',91,1117,725,28,27,{bold:true});
text('합성 센서·기록 기반 분석이며 MC100은 독립 비행 100회가 아니다. 실장비 미검증. 추종 P95는 39/39 실행에서 1 m 초과.\n위치·오차는 world ENU m, 광선은 optical RDF, R_WC는 RDF→ENU. 참 자세 진단은 평가 전용이며 이론적 오차 하한이 아니다.',25,1152,791,22,17,{color:muted});
text('[1] Zhang et al. Journal of Sensors, 2022. doi:10.1155/2022/8573315.   [2] Schneider et al. IEEE Sensors Journal, 2019. doi:10.1109/JSEN.2019.2893809.',25,1178,791,8,15,{color:muted});
s.speakerNotes.text=`Study question: camera attitude calibration with RTK UAV as mobile target, and practical flight path selection. ${JSON.stringify(C)}\nP2/Y1 control example source ${JSON.stringify(e)}\nNo new simulation, calibration or hardware experiment. G0 initialization changes differ from physically rendered G1 camera headings. RPY_IMU estimates six camera attitude parameters with finite IMU RP priors; YAW_ONLY estimates two headings while fixing measured RP; centers are fixed. Variants panel is paired within group/method, with G0 17500 cases per method and G1 600. Graph 3 metric is mean-case RMSE difference in millimetres. Sensitivity panel is A/P2/Y0/all_data OFAT; no branch mixing. P2 path was frozen before V0. The all/200 protocol changes calibration and evaluation frames, so cannot identify calibration-budget causality. Literature: Zhang et al. doi:10.1155/2022/8573315; Schneider et al. doi:10.1109/JSEN.2019.2893809.`;
await fs.mkdir(build,{recursive:true});await fs.mkdir(path.join(work,'output'),{recursive:true});
const draft=path.join(build,'candidate_campaign.pptx');await(await PresentationFile.exportPptx(p)).save(draft);
const final=path.join(work,'output','rtk_stereo_campaign_A0_revised_ko.pptx');
const result=await finalizePresentation({workspaceDir:work,candidatePath:draft,finalPath:final,pythonExecutable:py,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','30276000,42804000','--validate-heading-fit','--require-native-table-slide','1'],
 explicitTotalSlideCount:1,requiredNativeTableOwnerSlides:[1],requiredNativeChartOwnerSlides:[1],materializeLiteralChartWorkbooks:true,
 fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation_campaign_revised.json')});
console.log(JSON.stringify({final,sha256:result.finalSha256,charts:result.nativeChartValidation,layout:result.presentationLayout.finding_count}));
