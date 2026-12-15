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
const RPY=JSON.parse(await fs.readFile(path.join(work,'rpy_only_evidence.json'),'utf8'));
const methods=['A_rtk_independent','B_rtk_joint','C_no_drone_rtk_joint'];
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




function arrow(x1,y1,x2,y2,color=ink,width=2){
 line(x1,y1,x2,y2,color,width);
 const z=box(x2-2.2,y2-2.2,4.4,4.4,color,'none',0,'triangle');
 z.position={...z.position,rotation:Math.atan2(y2-y1,x2-x1)*180/Math.PI+90};
}
text('RTK 이동 표적을 이용한 장거리 스테레오\nRoll·Pitch·Yaw 보정과 비행경로의 시뮬레이션 비교',25,19,791,53,60,{bold:true});
text('문태형  한국교통대학교',27,77,789,14,28);
text('Gazebo/PX4 영상·YOLO 검출과 합성 RTK·카메라 IMU를 이용한 분석',27,100,789,16,26,{color:blue});
text('모든 결과는 Roll·Pitch·Yaw 동시 보정(RPY_IMU)이며, 보정 방법·경로·센서 조건을 비교한다 [1,2].',27,124,789,15,23,{color:ink});
line(25,146,816,146,blue,4);


section('1','카메라 FOV와 드론의 3차원 배치',25,159,382);
const F=JSON.parse(await fs.readFile(path.join(work,'fov_geometry.json'),'utf8'));
// Linear oblique projection of world ENU. Unequal scales are disclosed.
const project=(E,N,U)=>({x:146+2.1*E+.17*N,y:401+.26*E-.075*N-.56*U});
const pp=v=>project(...v);
function hull(points){
 const a=points.map(q=>({x:q.x,y:q.y})).sort((p,q)=>p.x-q.x||p.y-q.y);
 const cross=(o,a,b)=>(a.x-o.x)*(b.y-o.y)-(a.y-o.y)*(b.x-o.x);
 const lo=[],hi=[];
 for(const p of a){while(lo.length>=2&&cross(lo.at(-2),lo.at(-1),p)<=0)lo.pop();lo.push(p);}
 for(const p of [...a].reverse()){while(hi.length>=2&&cross(hi.at(-2),hi.at(-1),p)<=0)hi.pop();hi.push(p);}
 return lo.slice(0,-1).concat(hi.slice(0,-1));
}
function polygon(points,fill,stroke='none',weight=0,name='FOV volume'){
 const minX=Math.min(...points.map(q=>q.x)),minY=Math.min(...points.map(q=>q.y));
 const w=Math.max(...points.map(q=>q.x))-minX,h=Math.max(...points.map(q=>q.y))-minY;
 const commands=points.map((q,i)=>({[i?'lineTo':'moveTo']:{x:mm(q.x-minX),y:mm(q.y-minY)}}));commands.push({close:{}});
 return s.shapes.add({geometry:'custom',name,position:{left:mm(minX),top:mm(minY),width:mm(w),height:mm(h)},fill,line:{fill:stroke,width:weight,style:'solid'},customPaths:[{width:mm(w),height:mm(h),commands}]});
}
const ground=[project(-25,0,0),project(25,0,0),project(25,650,0),project(-25,650,0)];
for(let i=0;i<4;i++){const a=ground[i],b=ground[(i+1)%4];line(a.x,a.y,b.x,b.y,'#D5DEE6',1.2);}
for(const n of [300,400,600]){const a=project(-25,n,0),b=project(25,n,0);line(a.x,a.y,b.x,b.y,'#E0E6EB',1,'dashed');}
const fc=['#1B5B91','#087F82'];
for(let j=0;j<2;j++){
 const c=pp(F.cameras[j].center_world_enu_m),q=F.cameras[j].far_corners_world_enu_m.map(pp);
 polygon(hull([c,...q]),`${fc[j]}/5`,'none',0,`${F.cameras[j].side} nominal G0 FOV`);
}
const common=[...F.overlap_near_segment_world_enu_m,...F.overlap_far_corners_world_enu_m].map(pp);
polygon(hull(common),'#718735/15','#718735/55',1,'Common nominal G0 FOV: projected 3-D intersection');
for(let j=0;j<2;j++){
 const c=pp(F.cameras[j].center_world_enu_m),q=F.cameras[j].far_corners_world_enu_m.map(pp);
 for(let i=0;i<4;i++){line(c.x,c.y,q[i].x,q[i].y,`${fc[j]}/60`,1.4);line(q[i].x,q[i].y,q[(i+1)%4].x,q[(i+1)%4].y,`${fc[j]}/70`,1.4);}
}
const near=F.overlap_near_segment_world_enu_m.map(pp),far=F.overlap_far_corners_world_enu_m.map(pp);
for(const [a,b] of [[near[0],near[1]],[near[0],far[0]],[near[0],far[1]],[near[1],far[2]],[near[1],far[3]]])line(a.x,a.y,b.x,b.y,'#718735/50',1);
// Orientation triad is an inset, not a second world origin.
arrow(43,379,76,383.1,'#A84F43',2.1);arrow(43,379,74,365.3,'#3F7B60',2.1);arrow(43,379,43,330,blue,2.1);
text('E+',79,378,31,13,19,{color:'#A84F43'});text('N+',75,352,31,13,19,{color:'#3F7B60'});text('U+',29,314,35,13,19,{color:blue});
text('ENU 방향',25,394,90,13,18.5,{color:muted});text('지면 U=0',316,391,83,13,18.5,{color:muted});
const L=pp(F.cameras[0].center_world_enu_m),R=pp(F.cameras[1].center_world_enu_m),T=project(6,350,350*Math.tan(Math.PI/9));
box(L.x-4,L.y-3,8,6,fc[0],'none');box(R.x-4,R.y-3,8,6,fc[1],'none');
text('좌 카메라 FOV',108,379,113,13,19,{color:fc[0]});text('우 카메라 FOV',181,398,125,13,19,{color:fc[1]});
line(L.x,L.y,R.x,R.y,ink,2.5);text('기선 25 m',113,414,105,13,22,{bold:true});
line(L.x,L.y,T.x,T.y,'#8C9DAA',1.5);line(R.x,R.y,T.x,T.y,'#8C9DAA',1.5);
for(const n of [300,600]){const a=project(0,n,0),b=project(0,n,n*Math.tan(Math.PI/9));line(a.x,a.y,b.x,b.y,'#B9C4CE',1,'dashed');}
const va=project(0,600,600*Math.tan(Math.PI/9)),vb=project(0,400,400*Math.tan(Math.PI/9));
line(va.x,va.y,vb.x,vb.y,'#687683',4,'dashed');
text('평가 V0\nN 600–400 m\nU 218–146 m',294,189,112,43,20,{color:muted});
const colors=['#4B5966','#C2832B',blue,teal,'#8863A2'];
for(let j=0;j<5;j++){let prev=null;const amp=[0,3,6,3,6][j];for(let i=0;i<=36;i++){const t=i/36,n=400-100*t,east=j===0?0:j<=2?amp*Math.sin(Math.PI*t)**2:amp*Math.sin(2*Math.PI*t)**3;const q=project(east,n,n*Math.tan(Math.PI/9));if(prev)line(prev.x,prev.y,q.x,q.y,colors[j],3);prev=q;}}
box(T.x-2.5,T.y-2.5,5,5,blue,'none',0,'ellipse');
text('수평 8.88°\n수직 5.00°',25,207,90,30,20,{color:ink});
text('보정 P0–P4\nN 400–300 m\nU 146–109 m',26,249,117,43,20,{color:blue});
text('공통 FOV',286,288,110,15,22,{color:'#596F25',bold:true});line(282,302,225,291,'#718735',1.5);
const labels=['P0 직선','P1 활 3 m','P2 활 6 m','P3 S 3 m','P4 S 6 m'];
labels.forEach((x,i)=>text(x,25+i*77,429,76,13,18.5,{color:colors[i],bold:true}));
text('G0 명목 FOV: 수평 8.88° / 수직 5.00°, 광축 고각 20°.\n시야는 광학 깊이 d=650 m까지만 표시 (설정 clip far=1000 m).\nENU 개념도·축별 축척 상이(그림 각도 비례 아님), U=N tan20°.\n카메라 (E,N,U)=(±12.5,0,.1)m. 범례3·6m=동서 편위 진폭.',25,445,382,34,18,{color:ink});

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
 '③ 최적화: 여러 시점의 위치 차이를 종합해,\n전체 오차가 작아지는 roll·pitch·yaw를 함께 찾는다.',
 '④ 평가: V0 영상으로 구한 드론 3D 위치를\n시뮬레이터 참 위치(vehicle_reference_link)와 비교한다.',
];steps.forEach((t,i)=>text(t,435,367+i*21,381,20,22));
text('RTK 불확실성과 IMU 기울기 제약을 반영한 가중 비선형 최적화.',435,453,381,15,18.5,{color:muted});

section('3','무엇을 바꾸어 비교했나',25,482,791);
table([
 ['비교 축','비교한 조건'],
 ['드론 이동 경로','직선 P0 / 활 P1·P2 / S P3·P4'],
 ['센서 측정 오차','카메라 RTK·IMU의 잡음 크기'],
 ['관측 결합 방법','카메라별 A / 공동 B / 드론 RTK 제외 C'],
],25,520,382,80,[130,252],21);
table([
 ['방법','함께 조정하는 값','드론 RTK 역할'],
 ['A','카메라마다 roll·pitch·yaw','예상점 계산·불확실성 가중'],
 ['B','좌우 R/P/Y + 시점별 드론 위치','RTK와 멀어지면 벌점'],
 ['C','좌우 R/P/Y + 시점별 드론 위치','사용하지 않음'],
],435,520,381,80,[42,183,156],20);
text('자료 수: 보정 31개 + 별도 V0 평가 8개 = 39개 기록.\nG0: 카메라 수평방향 0°/0°, (P0–P4,V0) 각5 = 30개.\nG1: +0.5°/−0.5°, (P0,P4,V0) 각3 = 9개.',25,607,382,33,19.5);
text('모든 방법에서 카메라 RTK 중심 XYZ는 고정.\n각 카메라의 roll·pitch·yaw 동시 추정. roll·pitch에는 유한 IMU 사전정보 적용.\n영상1280×720, f8241.65px, 광축20°. 합성 σRTK(ENU)=(.02,.02,.04)m, σIMU(RP)=.02°.',435,607,381,38,18.5);
text('공통 보정 조건  좌우 카메라의 roll·pitch·yaw 6각도를 모두 추정하고 카메라 위치·내부파라미터는 고정한다.\n초기 yaw 오차를 다르게 준 시험도 매번 R/P/Y 모두 보정한다. GT는 센서 생성과 V0 평가에만 사용한다.',25,648,791,26,20,{color:ink});

section('4','비행 경로에 따른 V0 위치오차',25,689,791);
text('사전 선정: G0·RPY_IMU·초기(0,0)·첫 센서 MC trial의 보정·중심 공분산을 V0 명목 5점에 전파.\n경로별 5기록×A/B/C의 타깃 평균 3D σ 15개 중앙값 최소로 P2 선정. V0 관찰·오차는 선정에 미사용.',25,724,791,26,19.5,{color:muted});
const ax={textStyle:{fontSize:pt(23),fill:ink},line:{fill:'#687784',width:1},majorGridlines:{fill:light,width:1}};
function pathChart(scope,x,y,w,h){const series=['A','B'].map((m,i)=>({name:m,values:RPY.path_rows.map(r=>Number(Number(r[`${scope}_${m}_m`]).toFixed(6))),line:{fill:i?teal:blue,width:4},marker:{symbol:i?'diamond':'circle',size:11,fill:i?teal:blue},smooth:false}));const ch=s.charts.add('line',{position:{left:mm(x),top:mm(y),width:mm(w),height:mm(h)},categories:RPY.path_rows.map(r=>r.path),series,lineOptions:{smooth:false},hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(21),fill:ink}},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,title:{text:'3D RMSE (m)',textStyle:{fontSize:pt(20),fill:ink}},min:1.16,max:1.21,majorUnit:.01,numberFormatCode:'0.00'},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false}});applyPresentationChartFont(ch,{fontFamily:font});}
text('전체 유효쌍  관찰 평균 최저 P0',25,760,382,17,24,{bold:true});text('시간 층화 200쌍  관찰 평균 최저 P2',435,760,381,17,24,{bold:true});
pathChart('all_data',25,785,382,112);pathChart('matched_200',435,785,381,112);
text('G0·RPY_IMU, 7초기 yaw 오차(좌/우): (0,0), (0,±0.5°), (±0.5°,±0.5°) 4조합. 각 점은 5기록×7조건×MC100 사례평균.\n200쌍 규칙은 보정·V0 평가 프레임을 함께 바꾸므로 보정 예산만의 효과로 해석할 수 없다. 세로축 범위 1.16–1.21 m.',25,906,791,29,18.5);


section('5','A/B/C의 전 자세 보정 결과',25,952,382);section('6','센서 오차에 따른 변화',435,952,381);
text('세 방법 모두 Roll/Pitch/Yaw 동시 추정',25,984,382,15,21,{bold:true,color:blue});
const abc=methods.map(m=>Number(RPY.method_comparison[m].mean_case_rmse_m.toFixed(6)));
const ch3=s.charts.add('bar',{
 position:{left:mm(25),top:mm(1007),width:mm(382),height:mm(99)},categories:['A','B','C'],
 series:[{name:'RPY_IMU',values:abc,fill:blue,points:[{idx:1,fill:teal},{idx:2,fill:orange}]}],hasLegend:false,
 barOptions:{direction:'column',grouping:'clustered',gapWidth:95},xAxis:{...ax,majorGridlines:null},
 yAxis:{...ax,title:{text:'3D RMSE (m)',textStyle:{fontSize:pt(20),fill:ink}},min:0,max:30,majorUnit:10,numberFormatCode:'0'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.000',textStyle:{fontSize:pt(21),fill:ink}},
});applyPresentationChartFont(ch3,{fontFamily:font});
function sensor(m){return [RPY.method_comparison[m].mean_case_rmse_m,RPY.sensitivity.find(r=>r.method===m&&r.factor==='camera_imu_roll_pitch_sigma_deg').mean_rmse_m,RPY.sensitivity.find(r=>r.method===m&&r.factor==='camera_rtk_sigma_xyz_m').mean_rmse_m].map(x=>Number(x.toFixed(6)));}
const ch4=s.charts.add('bar',{
 position:{left:mm(435),top:mm(986),width:mm(381),height:mm(120)},categories:['기본','IMU σRP 0.05°','카메라 RTK 고잡음'],
 series:[{name:'A (RPY)',values:sensor(methods[0]),fill:blue},{name:'B (RPY)',values:sensor(methods[1]),fill:teal}],hasLegend:true,legend:{position:'top',textStyle:{fontSize:pt(21),fill:ink}},
 barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...ax,majorGridlines:null},yAxis:{...ax,title:{text:'3D RMSE (m)',textStyle:{fontSize:pt(20),fill:ink}},min:0,max:2,majorUnit:.5,numberFormatCode:'0.0'},
 chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',chartLine:{fill:'none',width:0},dataLabels:{showValue:false},
});applyPresentationChartFont(ch4,{fontFamily:font});
text('G0·P2·초기 yaw(0,0)·전체 유효쌍·RPY_IMU.\n방법별 기록5×MC100의 RMSE 사례평균(m), 유효 측정률1.0.\nC는 드론 RTK만 제외하며 카메라 RTK·IMU는 계속 사용한다.',25,1115,382,33,18.5);
text('G0·P2·초기 yaw(0,0)·전체 유효쌍, A/B 모두 RPY_IMU.\n조건별 기록5×MC100의 RMSE 사례평균. 한 요인씩 변경.\n고잡음 카메라 RTK σ(E,N,U)=(0.1,0.1,0.2) m.',435,1115,381,33,18.5);
line(25,1149,816,1149,blue,3);
text('R/P/Y 모두 보정한 결과에서도 경로순위는 표본 규칙에 따라 달랐다. 카메라 위치오차도 중요하다.',25,1157,791,13,23,{bold:true});
text('동일 기록의 초기값·센서 MC 재분석. 기록 독립성·통계적 우열·실장비 성능 미검증. 위치 ENU m, 광선 optical RDF, R_WC: RDF→ENU.',25,1172,791,7,14.5,{color:ink});
text('[1] Zhang et al., Journal of Sensors 2022, doi:10.1155/2022/8573315.   [2] Schneider et al., IEEE Sensors Journal 2019, doi:10.1109/JSEN.2019.2893809.',25,1181,791,7,14.5,{color:ink});
s.speakerNotes.text=`Authors: 문태형, 한국교통대학교. This poster contains ONLY RPY_IMU calibrated estimates. Every selected source row has attitude_variant=RPY_IMU: both camera attitudes have roll/pitch/yaw estimated, six camera-angle parameters total; camera centers and intrinsics fixed. Camera IMU roll/pitch covariance is finite and used as soft prior. Existing initialization-yaw cases are initialization perturbations of a full three-angle fit. The first two path charts use 70,000 unique RPY_IMU source rows, 3500 cases per point. The A/B/C panel uses G0/P2/Y0/all_data, 500 cases per method; sensor panel uses that same scope and RPY_IMU only for A/B. All 29 native chart cache values are displayed to six decimal places from existing frozen data. No new simulator or solver run. Geometry and before/after projection illustrations are conceptual native editable shapes, not measured photos or empirical pixel improvement. G0 nominal FOV is calculated from frozen pinhole intrinsics and nominal R_WC, drawn to optical-forward depth650m although clip far is1000m. The highlighted common FOV is the projected actual 3-D halfspace intersection for the identical parallel G0 cameras, not merely overlap of 2-D silhouettes. ENU-to-page projection has unequal scales and is explicitly labeled. Orientation axes are an inset triad. FOV geometry and provenance: ${JSON.stringify(F)}. GT target vehicle_reference_link is used for evaluation and sensor generation only. Data and provenance: ${JSON.stringify(RPY)}. References [1] Zhang et al., Journal of Sensors2022, doi:10.1155/2022/8573315; [2] Schneider et al., IEEE Sensors Journal2019, doi:10.1109/JSEN.2019.2893809.`;
await fs.mkdir(build,{recursive:true});await fs.mkdir(path.join(work,'output'),{recursive:true});
const draft=path.join(build,'candidate_rpy_fov_v2.pptx');await(await PresentationFile.exportPptx(p)).save(draft);
const final=path.join(work,'output','rtk_stereo_campaign_A0_RPY_FOV_v2_ko.pptx');
const result=await finalizePresentation({workspaceDir:work,candidatePath:draft,finalPath:final,pythonExecutable:py,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','30276000,42804000','--validate-heading-fit','--require-native-table-slide','1'],explicitTotalSlideCount:1,requiredNativeTableOwnerSlides:[1],requiredNativeChartOwnerSlides:[1],materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[font]},verifyArtifactToolImport:true,receiptPath:path.join(build,'validation_rpy_fov_v2.json')});
console.log(JSON.stringify({final,sha256:result.finalSha256,layout:result.presentationLayout.finding_count,charts:result.nativeChartValidation.passed}));
