"""Static paper figures. Run from any cwd; source paths resolve from this file."""
from pathlib import Path
import json, hashlib, os
os.environ.setdefault('MPLCONFIGDIR','/tmp/sasl-paper-matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import subprocess
font_file=subprocess.check_output(["fc-match","-f","%{file}","Noto Sans CJK KR"],text=True)
font_manager.fontManager.addfont(font_file)
FONT=font_manager.FontProperties(fname=font_file).get_name()
from matplotlib.patches import FancyBboxPatch
import numpy as np
OUT=Path(__file__).resolve().parent
SIM=OUT.parents[3]/'Simulation'
RAW=SIM/'recordings/stereo_v1_1/paper1_v1_2_001'
plt.rcParams.update({'font.family':FONT,'font.size':11,'axes.unicode_minus':False,'svg.fonttype':'path'})
colors=['#334155','#2563eb','#0891b2','#d97706','#c026d3']
sources=[]
def source(p):
 sources.append({'path':os.path.relpath(p,OUT),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}); return p

def save(fig,name):
 fig.savefig(OUT/(name+'.png'),dpi=180,bbox_inches='tight',facecolor='white')
 fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',facecolor='white')
 plt.close(fig)

# Exact protocol reference equations; lateral and forward axes independently scaled.
s=np.linspace(0,1,401); north=400-100*s
fig,ax=plt.subplots(1,3,figsize=(18,6),gridspec_kw={'width_ratios':[1.2,1,1.1]})
for i,(amp,kind) in enumerate([(0,0),(3,1),(6,1),(3,2),(6,2)]):
 east=np.zeros_like(s) if not kind else amp*np.sin(kind*np.pi*s)**(2 if kind==1 else 3)
 ax[0].plot(east,north,color=colors[i],label=f'P{i}');
ax[0].plot([0,0],[600,400],'k--',label='V0 평가')
ax[0].set(xlabel='East [m]',ylabel='North [m]',title='(a) 참조 경로 — 평면도',xlim=(-9,9));ax[0].legend(ncol=3);ax[0].grid(alpha=.2)
ax[0].text(.02,.02,'카메라는 North=0 m에 위치\n횡·종축 축척이 다름',transform=ax[0].transAxes,fontsize=9)
ax[1].plot([300,400],np.array([300,400])*np.tan(np.deg2rad(20)),lw=3,label='P0–P4')
ax[1].plot([400,600],np.array([400,600])*np.tan(np.deg2rad(20)),'k--',label='V0')
ax[1].scatter([0],[.1],marker='^',s=80);ax[1].set(xlabel='North [m]',ylabel='Up [m]',title='(b) 측면도 · Up = North tan(20°)');ax[1].legend();ax[1].grid(alpha=.2)
for y,label,heads in [(0,'G0: 좌우 heading 0°',(0,0)),(1,'G1: 좌 +0.5° / 우 −0.5°',(.5,-.5))]:
 for x,h in zip([-1,1],heads):
  ax[2].scatter(x,y,s=100,color='#2563eb');ax[2].arrow(x,y,np.sin(np.deg2rad(h))*5,.45,width=.007,head_width=.07,color='#2563eb',length_includes_head=True)
 ax[2].plot([-1,1],[y,y],color='#94a3b8');ax[2].text(0,y-.18,'25 m',ha='center');ax[2].text(0,y+.6,label,ha='center',fontsize=10)
ax[2].set(xlim=(-1.6,1.6),ylim=(-.5,2));ax[2].axis('off');ax[2].set_title('(c) 물리적 카메라 설치 조건')
fig.suptitle('StereoCAM 실험 기하와 비행 경로',fontsize=19,y=1.02)
fig.text(.5,-.025,'경로는 프로토콜 참조값이며 실제 비행 궤적이 아님. G0/G1 배치는 개념도이며 화살표 길이는 축척이 아님.',ha='center',fontsize=10)
source(SIM/'작업지시서/stereo_calibration_39run_package_v1_2/03_experiment_spec.json')
save(fig,'01_geometry_paths')

def box(ax,x,y,w,h,text,color='#eff6ff'):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.012',facecolor=color,edgecolor='#64748b',lw=1))
 ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=11,linespacing=1.6)
def arrow(ax,a,b,label=None):
 ax.annotate('',xy=b,xytext=a,arrowprops={'arrowstyle':'->','color':'#475569','lw':1.6})
 if label: ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.02,label,ha='center',fontsize=9)
fig,axes=plt.subplots(1,3,figsize=(18,6))
for ax,title in zip(axes,['A · RTK 개별 보정','B · RTK 공동 보정','C · 드론 RTK 없는 공동 보정']):
 ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off');ax.set_title(title,fontsize=16,pad=20)
 box(ax,.08,.79,.84,.14,'공통 입력: 좌우 영상 · 카메라 위치 · IMU R/P')
 box(ax,.08,.05,.84,.15,'고정: 카메라 광학 중심 위치\n추정: 좌우 R/P/Y 6개', '#f1f5f9')
ax=axes[0];box(ax,.08,.53,.84,.13,'동일한 드론 RTK 관측', '#ecfdf5');box(ax,.06,.29,.39,.13,'왼쪽 자세 추정');box(ax,.55,.29,.39,.13,'오른쪽 자세 추정')
for x in [.25,.75]: arrow(ax,(x,.79),(x,.66));arrow(ax,(x,.53),(x,.42));arrow(ax,(x,.29),(x,.2))
for ax,rtk in [(axes[1],True),(axes[2],False)]:
 box(ax,.08,.53,.84,.13,'공유 잠재 표적 위치 + 좌우 자세', '#ecfdf5' if rtk else '#fff7ed')
 box(ax,.08,.29,.84,.13,'드론 RTK 공분산 제약 사용' if rtk else '드론 RTK · GT · 명령 경로 입력 없음')
 arrow(ax,(.5,.79),(.5,.66));arrow(ax,(.5,.53),(.5,.42));arrow(ax,(.5,.29),(.5,.2))
fig.suptitle('RPY_IMU 공통 조건에서 관측 결합 방식 비교',fontsize=20,y=1.05)
fig.text(.5,-.02,'IMU roll/pitch는 유한 분산의 사전정보이며 추정 중 갱신 가능. B/C의 잠재 표적 위치는 자세 6개와 별도 미지수.',ha='center')
source(SIM/'campaigns/stereo_v1_1/calibration_solver.py');save(fig,'02_methods')
fig,ax=plt.subplots(figsize=(16,8));ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
box(ax,.02,.73,.23,.18,'Gazebo 실제 상태 (GT)\n카메라 · 드론', '#fff7ed')
box(ax,.36,.78,.27,.14,'렌더링 영상 → YOLO\n원본 픽셀 bbox 중심')
box(ax,.36,.52,.27,.17,'합성 센서 관측 생성\n카메라 RTK σ=(.02,.02,.04) m\nIMU R/P σ=.02°\n드론 RTK 10 Hz', '#ecfdf5')
box(ax,.75,.64,.22,.22,'P0–P4 보정\nA / B / C\nRPY_IMU')
arrow(ax,(.25,.85),(.36,.85));arrow(ax,(.25,.75),(.36,.61));arrow(ax,(.63,.85),(.75,.8));arrow(ax,(.63,.61),(.75,.69))
box(ax,.75,.38,.22,.14,'경로 선정 · 결과 동결\nV0 오차 공개 전', '#fef3c7');arrow(ax,(.86,.64),(.86,.52))
box(ax,.4,.14,.25,.17,'V0 영상으로 위치 추정\n보정된 자세 · 위치 고정');arrow(ax,(.86,.38),(.86,.225));arrow(ax,(.86,.225),(.65,.225))
box(ax,.02,.14,.25,.17,'V0 GT와 비교\nENU 축별 오차 · 3D RMSE/P95\n검출률 · 유효 측정률', '#fff7ed');arrow(ax,(.4,.225),(.27,.225));arrow(ax,(.13,.73),(.13,.31),'평가용 GT')
ax.text(.18,.41,'추정기에 GT 직접 입력 없음\n같은 trial의 카메라 관측은\n경로·방법·V0에 공유',fontsize=11,color='#334155')
fig.suptitle('관측 생성 · 자세 보정 · 독립 평가 흐름',fontsize=20)
fig.text(.5,.02,'세계 위치 ENU [E,N,U] m · 광선 optical RDF · R_WC: optical→world · 각도 rad / 공분산 rad²',ha='center')
source(SIM/'campaigns/stereo_v1_1/generate_sensor_observations.py');source(SIM/'campaigns/stereo_v1_1/analyze_campaign.py');save(fig,'03_protocol')
# Actual recorded images, never fabricated detections.
base=RAW/'source_evidence/vertical_liftoff_revision_001/visual_qa'
fig,axes=plt.subplots(1,2,figsize=(16,6))
for ax,side in zip(axes,['left','right']):
 p=source(base/(side+'_science_start.png'));ax.imshow(plt.imread(p));ax.axis('off');ax.set_title(side.capitalize()+' · 저장된 science_start 영상')
fig.suptitle('실제 저장된 좌우 영상 예시',fontsize=19)
fig.text(.5,.02,'개발 증거 영상의 원본 표시. 신규 bbox 주석을 추가하지 않았으며 최종 주 분석 pair로 확인한 자료는 아님.',ha='center',fontsize=10)
save(fig,'04_recorded_images')
# A recorded science segment, filtered by actual event timestamp and epoch.
attempt=RAW/'원본_실행별/G0-P2-R01/a01'
events=[json.loads(line) for line in source(attempt/'events.jsonl').read_text().splitlines()]
start=next(e for e in events if e.get('event')=='science_start')
end=next(e for e in events if e.get('event')=='science_end')
rows=[json.loads(line) for line in source(attempt/'ground_truth.jsonl').read_text().splitlines()]
rows=[r for r in rows if r['simulation_epoch']==start['simulation_epoch'] and start['simulation_timestamp_ns']<=r['source_timestamp_ns']<=end['simulation_timestamp_ns']]
assert rows and all(r['position_axis_order']=='east,north,up' for r in rows)
xyz=np.array([r['position_world_enu_m'] for r in rows])
fig,axes=plt.subplots(1,2,figsize=(14,6))
east=6*np.sin(np.pi*s)**2
axes[0].plot(east,north,'--',label='P2 참조',color='#64748b');axes[0].plot(xyz[:,0],xyz[:,1],label='실제 Gazebo GT',color='#2563eb')
axes[1].plot(north,north*np.tan(np.deg2rad(20)),'--',label='P2 참조',color='#64748b');axes[1].plot(xyz[:,1],xyz[:,2],label='실제 Gazebo GT',color='#2563eb')
for ax,x,y in [(axes[0],'East [m]','North [m]'),(axes[1],'North [m]','Up [m]')]:
 ax.set(xlabel=x,ylabel=y);ax.grid(alpha=.2);ax.legend()
fig.suptitle('P2 참조 경로와 실제 비행 · G0-P2-R01 / a01',fontsize=18)
fig.text(.5,.01,'science_start–science_end · 동일 simulation epoch · vehicle_reference_link GT · 대표 실행 1개이며 전체 반복을 대표하는 통계가 아님',ha='center',fontsize=10)
save(fig,'05_actual_trajectory')
fig,axes=plt.subplots(1,2,figsize=(15,6))
ax=axes[0];ax.set(xlim=(-1,3),ylim=(-1,2.5));ax.set_aspect('equal');ax.axis('off')
for dx,dy,label,c in [(1.5,0,'E · East','#2563eb'),(0,1.5,'N · North','#0891b2'),(-.7,-.6,'U · Up','#d97706')]:
 ax.arrow(0,0,dx,dy,head_width=.09,length_includes_head=True,color=c);ax.text(dx*1.13,dy*1.13,label,color=c,ha='center')
ax.text(0,2.1,'세계 ENU · 위치 [E,N,U] m',ha='center',fontsize=14)
ax.text(.8,-.95,'축 배치는 3차원 좌표의 개념 표현',ha='center',fontsize=10)
ax=axes[1];ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
box(ax,.05,.67,.9,.2,'광학 RDF: Right · Down · Forward\n광선 변환: p_world = C_world + R_WC p_optical')
box(ax,.05,.34,.9,.22,'R_WC = Rz_world(−ψ) R0 Rx_optical(θ) Rz_optical(φ)\nφ: 광학 전방축 roll · θ: 명목 고각에 대한 보정\nψ: 북쪽→동쪽으로 증가하는 heading')
ax.text(.5,.18,'R0는 명목 고각 20°를 포함 · θ=0은 수평을 뜻하지 않음',ha='center',fontsize=11)
ax.text(.5,.08,'위치 C는 측정값에 고정 · 좌우 φ/θ/ψ를 추정',ha='center',fontsize=11)
fig.suptitle('좌표와 RPY_IMU 자세 정의',fontsize=20)
save(fig,'06_coordinate_contract')
# 3-D views: true equal-metre scale plus explicitly exaggerated lateral detail.
fig=plt.figure(figsize=(18,8))
for panel in (1,2):
 ax=fig.add_subplot(1,2,panel,projection='3d')
 for i,(amp,kind) in enumerate([(0,0),(3,1),(6,1),(3,2),(6,2)]):
  e=np.zeros_like(s) if not kind else amp*np.sin(kind*np.pi*s)**(2 if kind==1 else 3)
  ax.plot(e,north,north*np.tan(np.deg2rad(20)),color=colors[i],lw=2,label=f'P{i}')
 n=np.linspace(600,400,101);ax.plot(n*0,n,n*np.tan(np.deg2rad(20)),'k--',label='V0')
 if panel==1:
  ax.scatter([-12.5,12.5],[0,0],[.1,.1],marker='^',s=45,color='#2563eb',label='카메라')
  ax.plot([-12.5,12.5],[0,0],[.1,.1],color='#64748b')
  ax.set(xlim=(-15,15),ylim=(0,610),zlim=(0,230));ax.set_box_aspect((30,610,230));ax.set_xticks([0])
  ax.set_title('(a) 전체 배치 · 동일 m 축척',pad=22)
 else:
  ax.set(xlim=(-8,8),ylim=(295,605),zlim=(100,225));ax.set_box_aspect((1,1.3,.8))
  ax.set_title('(b) 경로 상세 · East 방향 시각적 확대',pad=22)
 ax.set_xlabel('East [m]',labelpad=10);ax.set_ylabel('North [m]',labelpad=10);ax.set_zlabel('Up [m]',labelpad=10)
 ax.view_init(elev=24,azim=-58);ax.legend(loc='upper left',fontsize=9)
fig.suptitle('보정 경로 P0–P4와 평가 경로 V0 · 3차원 참조 기하',fontsize=19)
fig.text(.5,.015,'참조 경로이며 실제 궤적이 아님. (a)는 동일 거리 축척, (b)는 경로 형태를 보여주기 위해 축척이 다름.',ha='center')
save(fig,'07_paths_3d')
fig=plt.figure(figsize=(12,8));ax=fig.add_subplot(111,projection='3d')
ax.plot(6*np.sin(np.pi*s)**2,north,north*np.tan(np.deg2rad(20)),'--',color='#64748b',label='P2 참조')
ax.plot(xyz[:,0],xyz[:,1],xyz[:,2],color='#2563eb',label='실제 Gazebo GT')
ax.scatter(*xyz[0],s=50,color='#16a34a',label='science 시작');ax.scatter(*xyz[-1],s=50,color='#dc2626',label='science 종료')
ax.set(xlabel='East [m]',ylabel='North [m]',zlabel='Up [m]');ax.set_box_aspect((1,1.4,1));ax.view_init(elev=25,azim=-55);ax.legend()
fig.suptitle('P2 참조와 실제 비행의 3차원 비교 · G0-P2-R01 / a01',fontsize=17)
fig.text(.5,.02,'science 구간 · ENU · 축별 시각적 축척이 다름 · 대표 실행 1개',ha='center')
save(fig,'08_actual_trajectory_3d')
fig=plt.figure(figsize=(20,15))
gs=fig.add_gridspec(2,2,height_ratios=[1.1,1],hspace=.28,wspace=.2)
ax=fig.add_subplot(gs[0,0]);ax.set(xlim=(-4,4),ylim=(-1,7));ax.set_aspect('equal');ax.axis('off')
L=np.array([-2.3,0.]);R=np.array([2.3,0.]);P=np.array([.3,5.8]);f=1.5
for C,color,side in [(L,'#2563eb','L'),(R,'#0891b2','R')]:
 q=C+(P-C)*f/P[1]
 ax.plot([C[0],P[0]],[0,P[1]],color=color,lw=2)
 ax.plot([C[0]-1.05,C[0]+1.05],[f,f],color=color,lw=3)
 ax.plot([C[0],C[0]],[0,2.35],':',color=color)
 ax.scatter(*C,s=90,marker='^',color=color);ax.scatter(*q,s=55,color='#dc2626')
 ax.text(C[0],-.38,rf'$C_{side}$',ha='center',fontsize=16)
 ax.text(q[0]+(.12 if side=='L' else -.12),f+.28,rf'$(u_{side},v_{side})$',ha='left' if side=='L' else 'right',fontsize=15,color=color)
 ax.text(C[0]-.22,f-.32,rf'$(c_{{x,{side}}},c_{{y,{side}}})$',fontsize=10,ha='center')
 ax.annotate('',xy=(C[0]+1.05,f),xytext=(C[0],f),arrowprops={'arrowstyle':'->','color':color})
 ax.text(C[0]+.92,f-.35,'u',color=color,fontsize=14)
 ax.text(C[0],2.55,rf'$Z_{{C_{side}}}$',ha='center',color=color,fontsize=14)
 ax.text(C[0],-.75,rf'$K_{side},\ R_{{WC,{side}}}$',ha='center',fontsize=13,color=color)
ax.scatter(*P,s=80,color='#c026d3');ax.text(.48,6, r'$X_W=[E,N,U]^T$',fontsize=17,color='#86198f')
ax.annotate('',xy=R,xytext=L,arrowprops={'arrowstyle':'<->','color':'#475569'})
ax.text(0,-.35,r'$b_W=C_R-C_L$',ha='center',fontsize=15)
ax.text(0,6.8,'(a) 좌우 픽셀 · 내부/외부 파라미터 · 세계 좌표 광선',ha='center',fontsize=16)
ax.text(0,3.15,'가상 영상면을 광학 중심 앞에 표시한 단면도\nv는 각 영상에서 아래쪽으로 증가 (단면 밖 방향)\n실제 거리·초점거리 축척이 아닌 개념도',ha='center',fontsize=10,color='#475569',bbox={'facecolor':'white','edgecolor':'none','alpha':.9})

ax=fig.add_subplot(gs[0,1]);ax.axis('off');ax.set(xlim=(0,1),ylim=(0,1))
ax.text(0,1,'(b) 무엇을 관측하고 무엇을 보정하는가?',fontsize=17)
box(ax,.02,.68,.96,.23,'내부 파라미터 K_i (i=L,R) · 초점거리/주점 [px]\nK_i = [[fx, 0, cx], [0, fy, cy], [0, 0, 1]]\n현재 캠페인: fx=fy≈8241.647, (cx,cy)=(640,360)\n1280×720 · skew=0 · 렌즈 왜곡 없음')
box(ax,.02,.36,.96,.24,'외부 파라미터 · 위치 C_i [m]와 회전 R_WC,i\nC_i: 잡음이 포함된 광학 중심 관측값에 고정\nR_WC,i: optical RDF → world ENU\nRPY_IMU: 좌우 roll/pitch/heading 6개로 회전 구성', '#ecfdf5')
ax.text(.04,.23,r'$R_{CW,i}=R_{WC,i}^{T},\quad t_i=-R_{CW,i}C_i$',fontsize=19)
ax.text(.04,.10,'주의: 외부 파라미터의 t_i는 카메라 중심 C_i와 다름.\n관측 픽셀 (u_i,v_i)는 원본 영상 좌표의 YOLO bbox 중심.',fontsize=11)

ax=fig.add_subplot(gs[1,0]);ax.axis('off');ax.set(xlim=(0,1),ylim=(0,1))
ax.text(0,1,'(c) 정투영 · 역투영 · 두 시선의 관계',fontsize=17)
lines=[
('세계 점 → 카메라 좌표',r'$p_{C_i}=R_{CW,i}(X_W-C_i)=[X_{C_i},Y_{C_i},Z_{C_i}]^T$'),
('카메라 좌표 → 영상 픽셀',r'$\hat u_i=f_{x,i}X_{C_i}/Z_{C_i}+c_{x,i},\quad \hat v_i=f_{y,i}Y_{C_i}/Z_{C_i}+c_{y,i}$'),
('동차 투영행렬',r'$Z_{C_i}\,[\hat u_i,\hat v_i,1]^T=K_i[R_{CW,i}\mid t_i][X_W^T,1]^T$'),
('관측 픽셀 → 세계 광선',r'$d_i=\mathrm{normalize}(R_{WC,i}K_i^{-1}[u_i,v_i,1]^T)$'),
('이상적인 교차점 (잡음이 있으면 보통 정확히 만나지 않음)',r'$X_W=C_L+\lambda_Ld_L=C_R+\lambda_Rd_R$')]
for j,(label,formula) in enumerate(lines):
 y=.88-j*.19;ax.text(.01,y,label,fontsize=11,color='#475569');ax.text(.01,y-.08,formula,fontsize=17)

ax=fig.add_subplot(gs[1,1]);ax.axis('off');ax.set(xlim=(0,1),ylim=(0,1))
ax.text(0,1,'(d) 현재 코드의 삼각측량 · V0에서 위치만 추정',fontsize=17)
ax.text(.01,.88,'① 두 광선까지 수직 거리 제곱합을 줄이는 초기값',fontsize=12)
ax.text(.01,.79,r'$Q_i=I-d_id_i^T,\quad X_0=(\sum_i Q_i)^+\sum_i Q_iC_i$',fontsize=19)
ax.text(.01,.64,'② 고정 K, C, R 아래에서 강건 재투영 최적화',fontsize=12)
ax.text(.01,.54,r'$\hat X=\arg\min_X\sum_{i\in\{L,R\}}\sum_{a\in\{u,v\}}\rho_{1.345}((\pi_i(X)_a-z_{i,a})/\sigma_{px})$',fontsize=16)
ax.text(.01,.41,r'$z_i=(u_i,v_i),\quad \pi_i(X)=(\hat u_i,\hat v_i)$',fontsize=18)
ax.text(.01,.29,'Huber: 픽셀 잔차에 적용 · damped Gauss–Newton 최대 10회\nσ_px는 잔차 표준화 모델값이며 실측 픽셀 정확도 보증이 아님.',fontsize=11)
ax.text(.01,.11,'V0에서는 카메라 기하를 재보정하지 않음 · 드론 RTK/GT 입력 없음\n평가기에서 유한성·양안 전방 깊이 검사 후 별도 GT 오차 계산',fontsize=11,color='#9a3412')
fig.suptitle('Stereo Triangulation · 영상 관측과 카메라 기하에서 3차원 위치 추정',fontsize=23,y=.98)
fig.text(.5,.015,'좌표 계약: world ENU [East,North,Up] m · optical RDF [Right,Down,Forward] · 픽셀 u 오른쪽/v 아래쪽 [px] · (+)는 의사역행렬',ha='center',fontsize=11)
save(fig,'09_triangulation')
fig,axes=plt.subplots(1,2,figsize=(19,11),gridspec_kw={'width_ratios':[1,1.15]})
for ax in axes: ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off')
ax=axes[0]
ax.text(.02,.96,'(a) 같은 점을 두 좌표계로 표현',fontsize=18)
box(ax,.03,.69,.94,.19,'세계 좌표계 W · ENU [East, North, Up]\nX_W: 표적 위치 [m]\nC_W,i: 카메라 i의 광학 중심 위치 [m]', '#eff6ff')
box(ax,.03,.12,.94,.19,'카메라 좌표계 C_i · optical RDF [Right, Down, Forward]\np_Ci: 카메라 원점에서 본 표적 위치 [m]\nt_Ci: 카메라에서 본 세계 원점의 위치 [m]', '#ecfdf5')
arrow(ax,(.2,.69),(.2,.31));arrow(ax,(.8,.31),(.8,.69))
ax.text(.22,.53,r'$p_{C_i}=R_{C_iW}(X_W-C_{W,i})$',fontsize=18)
ax.text(.22,.46,'세계 → 카메라: 원점 이동 후 축 회전',fontsize=11)
ax.text(.22,.39,r'$X_W=R_{WC_i}p_{C_i}+C_{W,i}$',fontsize=18)
ax.text(.5,.04,'i=L 또는 R · 각 카메라의 원점과 RDF 축은 서로 다름',ha='center',fontsize=11)
ax=axes[1]
ax.text(.01,.96,'(b) 외부 파라미터의 항별 좌표 계약',fontsize=18)
items=[
(r'$C_{W,i}$','세계 ENU로 표현한 카메라 광학 중심 위치 [m]'),
(r'$R_{WC_i}$','카메라 RDF 성분 → 세계 ENU 성분 (3×3, 무차원)'),
(r'$R_{C_iW}=R_{WC_i}^{T}$','세계 ENU 성분 → 카메라 RDF 성분 (역회전)'),
(r'$t_{C_i}=-R_{C_iW}C_{W,i}$','카메라 RDF로 표현한 세계 원점의 위치 [m]')]
for j,(formula,desc) in enumerate(items):
 y=.84-j*.15;ax.text(.02,y,formula,fontsize=21,color='#0f766e');ax.text(.02,y-.055,desc,fontsize=11)
ax.text(.02,.20,r'$[R_{C_iW}| t_{C_i}], p_{C_i}=R_{C_iW}X_W+t_{C_i}$',fontsize=20)
ax.text(.02,.10,'투영에 쓰는 외부 파라미터: world → camera\n보정 코드가 저장하는 R_WC: camera → world · 전치해서 투영에 사용',fontsize=12)
fig.suptitle('외부 파라미터 · 위치의 표현 좌표계와 회전의 변환 방향',fontsize=23)
fig.text(.5,.015,'R의 아래첨자는 출력 좌표계 ← 입력 좌표계 순서 · 모든 위치는 열벡터 · W=Gazebo world ENU, C_i=각 카메라 optical RDF',ha='center',fontsize=12)
save(fig,'10_extrinsic_frames')
(OUT/'sources.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2))
html='<!doctype html><html lang="ko"><meta charset="utf-8"><title>StereoCAM 실험 구성</title><style>body{font:16px sans-serif;background:#edf2f7;color:#172033;margin:30px auto;max-width:1500px}section{background:white;padding:20px;margin:24px 0;border-radius:12px}img{width:100%}a{color:#2563eb}</style><h1>StereoCAM · RPY_IMU 실험 구성</h1><p>코드·작업지시서 기반 설명 그림. 참조 경로·개념도와 실제 저장 영상을 구분합니다. 최종 성능 결과는 포함하지 않았습니다.</p>'
for name in ['01_geometry_paths','02_methods','03_protocol','04_recorded_images','05_actual_trajectory','06_coordinate_contract','07_paths_3d','08_actual_trajectory_3d','09_triangulation','10_extrinsic_frames']:
 html+=f'<section id="{name}"><a href="{name}.svg">SVG</a> · <a href="{name}.png">PNG</a><img src="{name}.png"></section>'
html+='<p><a href="sources.json">출처·SHA-256</a> · <a href="build_figures.py">재생성 코드</a></p>'
(OUT/'index.html').write_text(html)
print('Created ten PNG/SVG figures and index.html')
