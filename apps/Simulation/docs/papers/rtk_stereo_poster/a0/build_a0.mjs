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

// Title and one concise research question. No invented author or institution.
text('장거리 지상 스테레오의\nRTK 보조 자세 보정과 잔여 위치오차',25,25,790,65,66,{bold:true});
text('초기 카메라 방향오차를 얼마나 보정할 수 있는가',27,112,785,25,36,{color:blue});
text('G0의 사전 선정 경로 P2를 분석한 시뮬레이션 사례 연구',27,145,785,18,27,{color:muted});
line(25,177,816,177,blue,4);

// Native editable plan-view geometry, explicitly not a photograph or scaled survey.
section('1','실험 구성',25,195,382);
const origin={x:205,y:468}, Sx=7.2, Sy=.35;
const xy=(E,N)=>({x:origin.x+E*Sx,y:origin.y-N*Sy});
for(const N of [300,400,600]){
 const q=xy(0,N);line(88,q.y,315,q.y,'#DCE4EA',1,'dashed');tag(`${N} m`,30,q.y-7,55,muted);
}
// Nominal centers and a target at P2's largest east offset.
const L=xy(-12.5,0),R=xy(12.5,0),T=xy(6,350);
line(L.x,L.y,T.x,T.y,'#B6C4CF',2);line(R.x,R.y,T.x,T.y,'#B6C4CF',2);
for(const [q,label] of [[L,'좌 카메라'],[R,'우 카메라']]){
 box(q.x-8,q.y-5,16,10,blue,'none');tag(label,q.x-27,q.y+12,70);
}
line(L.x,L.y+33,R.x,R.y+33,ink,2);line(L.x,L.y+29,L.x,L.y+37,ink,2);line(R.x,R.y+29,R.x,R.y+37,ink,2);
text('기선 25 m',157,505,115,18,25,{bold:true,align:'center'});
const v0a=xy(0,600),v0b=xy(0,400);line(v0a.x,v0a.y,v0b.x,v0b.y,orange,6,'dashed');
box(v0a.x-2.7,v0a.y-2.7,5.4,5.4,orange,'none',0,'ellipse');
text('V0 평가\nN 600–400 m',265,249,128,35,24,{color:orange});
const points=Array.from({length:61},(_,i)=>{const u=i/60;return xy(6*Math.sin(Math.PI*u)**2,400-100*u);});
for(let i=0;i<points.length-1;i++)line(points[i].x,points[i].y,points[i+1].x,points[i+1].y,blue,5);
box(T.x-3,T.y-3,6,6,blue,'none',0,'ellipse');
text('P2 보정\nN 400–300 m\nE 진폭 6 m',278,328,125,53,24,{color:blue});
line(47,474,74,474,ink,2);line(47,474,47,447,ink,2);
tag('E',76,465,20);tag('N',39,429,20);
text('ENU 평면 개념도  축별 축척 상이\n높이 U = N tan 20°',26,533,380,31,22,{color:muted});
table([
 ['기하와 관측','설정'],
 ['영상 / 초점거리','1280 × 720 px / 8241.65 px'],
 ['광축 / 입력점','고각 20° / YOLO bbox 중심'],
 ['합성 RTK σ (E,N,U)','(0.02, 0.02, 0.04) m'],
 ['합성 IMU σ (roll,pitch)','각 0.02°'],
],25,578,382,133,[149,233],23);

// Native method matrix and acquisition/evaluation handoff.
section('2','보정 방법과 평가',435,195,381);
const a=flowNode('P2 영상\n합성 RTK·IMU',435,238,105,43);
const b=flowNode('A / B / C\n자세 보정',569,238,105,43);
const c=flowNode('자세 동결\nV0 위치 평가',704,238,112,43);
box(549,255,12,8,muted,'none',0,'rightArrow');
box(683,255,12,8,muted,'none',0,'rightArrow');
text('GT는 합성 센서 생성과 평가에만 사용',435,297,381,18,23,{color:muted});
table([
 ['방법','드론 RTK','카메라 자세'],
 ['M0','미사용','초기 센서값'],
 ['A','사용','카메라별 추정'],
 ['B','사용','양쪽 공동 추정'],
 ['C','미사용','양쪽 공동 추정'],
 ['참 자세 진단','평가 전용','실제 위치·자세'],
],435,330,381,178,[92,110,179],25);
text('M0/A/B/C의 카메라 중심은 측정 RTK 위치에 고정\nA/B/C는 카메라 IMU roll/pitch 사전정보 사용',435,523,381,35,23,{color:muted});
text('기록 실행쌍 5개 × 센서 MC100',435,580,381,23,32,{bold:true,color:blue});
text('초기 yaw 7조건만 변경\n같은 영상·센서 실현값으로 비교',435,617,381,42,27);
text('위치·오차 ENU [E,N,U] m\n광선 optical RDF [R,D,F], R_WC: RDF → ENU',435,672,381,35,22,{color:muted});

// Full data are literal, native and editable. The OOXML patch below only sets log axes.
section('3','초기 yaw 조건별 위치오차',25,739,382);
section('4','방법별 위치오차',435,739,381);
const axis={textStyle:{fontSize:pt(23),fill:ink},line:{fill:'#687784',width:1},majorGridlines:{fill:'#DCE4EA',width:1}};
const cats=['0 / 0','0 / +0.5','0 / −0.5','+0.5 / +0.5','−0.5 / −0.5','+0.5 / −0.5','−0.5 / +0.5'];
const chart1=s.charts.add('line',{
 position:{left:mm(25),top:mm(785),width:mm(382),height:mm(231)},
 categories:cats,lineOptions:{smooth:false},hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(25),fill:ink}},
 series:[
 {name:'M0',values:Array.from({length:7},(_,i)=>metric(`Y${i}`,methods[0])),line:{fill:'#6B7280',width:4},marker:{symbol:'circle',size:10,fill:'#6B7280'}},
 {name:'A',values:Array.from({length:7},(_,i)=>metric(`Y${i}`,methods[1])),line:{fill:blue,width:4},marker:{symbol:'circle',size:11,fill:blue}},
 {name:'B',values:Array.from({length:7},(_,i)=>metric(`Y${i}`,methods[2])),line:{fill:teal,width:2,style:'dashed'},marker:{symbol:'x',size:12,fill:teal}},
 ],xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:.1,max:1000,numberFormatCode:'0.###'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false},
});
const y1=methods.map(m=>metric('Y1',m));
const chart2=s.charts.add('bar',{
 position:{left:mm(435),top:mm(785),width:mm(381),height:mm(166)},
 categories:['M0','A','B','C','참 자세'],hasLegend:false,
 series:[{name:'3D RMSE 사례평균',values:y1,fill:blue,points:[{idx:0,fill:'#6B7280'},{idx:1,fill:blue},{idx:2,fill:teal},{idx:3,fill:orange},{idx:4,fill:'#467458'}]}],
 barOptions:{direction:'bar',grouping:'clustered',gapWidth:65},xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:.1,max:1000,numberFormatCode:'0.###'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false},
});
applyPresentationChartFont(chart1,{fontFamily:font});applyPresentationChartFont(chart2,{fontFamily:font});
text('좌 / 우 초기 yaw (°)    세로축 로그 척도\nA와 B의 사례평균은 모두 약 1.180 m',25,1026,382,35,23,{color:muted});
text('좌 0° / 우 +0.5°    가로축 로그 척도',435,961,381,18,23,{color:muted});
table([['방법','M0','A','B','C','참 자세'],['RMSE (m)',...y1.map(v=>v.toFixed(3))]],435,993,381,52,[78,60.6,60.6,60.6,60.6,60.6],21);

line(25,1081,816,1081,blue,3);
text('해석',25,1093,57,18,28,{bold:true,color:blue});
text('RTK 보조 보정은 큰 초기오차를 줄였다. 참 자세 진단에도 1.142 m가 남아 관측·시각 대응 등의 원인 분리가 필요하다.',91,1093,725,30,27,{bold:true});
text('모든 값은 사례별 3D RMSE의 산술평균(m). MC100은 독립 비행 100회가 아니다. 초기 yaw는 추정 초기값이다.\n한 경로의 합성 센서 실험이며 실장비는 미검증. 추종 P95는 39/39 실행에서 1 m 초과. 참 자세 진단은 이론적 하한이 아니다.',25,1135,791,27,19,{color:muted});
text('[1] Zhang et al. Journal of Sensors, 2022. doi:10.1155/2022/8573315.   [2] Schneider et al. IEEE Sensors Journal, 2019. doi:10.1109/JSEN.2019.2893809.',25,1170,791,12,16,{color:muted});

s.speakerNotes.text=`Scientific scope: ${e.scope}\nSource: ${e.source}\nCSV SHA256: ${e.source_sha256}\nMetric: ${e.aggregation}. Each condition/method has 500 conditional cases = five recorded calibration/evaluation run pairs x 100 offline sensor MC. All 7 initial yaws are included. No new simulator flight, estimator or hardware experiment. P2 selected before V0 errors. Diagram shows nominal geometry, not a screenshot or measured trajectory. Camera centers/IMU are shared noisy draws. C excludes drone RTK but uses measured camera center/IMU. ORACLE is evaluation-only.\nSources checked: https://onlinelibrary.wiley.com/doi/10.1155/2022/8573315 (metadata, Sections2/3), https://arxiv.org/abs/1901.07242 (metadata and abstract).\nRecommended future screenshots: Gazebo layout with both cameras, P2/V0 paths and ENU axes; or synchronized left/right bbox observations from selected valid G0-P2/V0 recordings. New demo screenshots must be labeled implementation example. No unverified development screenshots are used. Author and institution were not supplied.`;
await fs.mkdir(build,{recursive:true});await fs.mkdir(path.join(work,'output'),{recursive:true});
const draft=path.join(build,'candidate.pptx');await(await PresentationFile.exportPptx(p)).save(draft);
// The documented chart API lacks a logBase field. Set native log scaling in OOXML,
// preserving the supplied numeric data and all editable chart/workbook objects.
execFileSync(py,[path.join(work,'patch_log_axes.py'),draft],{stdio:'inherit'});
const final=path.join(work,'output','rtk_stereo_poster_A0_visual_ko.pptx');
const result=await finalizePresentation({workspaceDir:work,candidatePath:draft,finalPath:final,pythonExecutable:py,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','30276000,42804000','--validate-heading-fit','--require-native-table-slide','1'],
 explicitTotalSlideCount:1,requiredNativeTableOwnerSlides:[1],requiredNativeChartOwnerSlides:[1],
 materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,
 receiptPath:path.join(build,'validation_visual.json')});
console.log(JSON.stringify({final,...result},null,2));
