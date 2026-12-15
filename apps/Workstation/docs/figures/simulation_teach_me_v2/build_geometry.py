"""Render worked-example geometry; PYTHONNOUSERSITE=1 /usr/bin/python3."""
from pathlib import Path
import os,subprocess,json
os.environ.setdefault('MPLCONFIGDIR','/tmp/sasl-teach-me-mpl')
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt,font_manager
import numpy as np
D=Path(__file__).resolve().parent
font= subprocess.check_output(['fc-match','-f','%{file}','Noto Sans CJK KR'],text=True)
font_manager.fontManager.addfont(font)
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=font).get_name(),'font.size':12,'axes.unicode_minus':False,'svg.fonttype':'path'})
blue='#2563eb';cyan='#0891b2';red='#dc2626';purple='#9333ea';gray='#64748b'
def save(fig,name):
 fig.savefig(D/(name+'.png'),dpi=160,bbox_inches='tight',facecolor='white')
 fig.savefig(D/(name+'.svg'),bbox_inches='tight',facecolor='white');plt.close(fig)
# Sensor image coordinates: source pixels and independent close-up.
fig,axes=plt.subplots(1,2,figsize=(13,5))
for ax,u,label,color in zip(axes,[665,615],['Left','Right'],[blue,cyan]):
 ax.set(xlim=(600,680),ylim=(380,330),xlabel='u [px] →',ylabel='v [px] ↓',title=f'{label}: 영상 중심 부근 확대')
 ax.axvline(640,color=gray,ls=':');ax.axhline(360,color=gray,ls=':')
 ax.scatter(640,360,marker='+',s=120,color=gray);ax.scatter(u,350,s=65,color=color)
 ax.plot([640,u],[360,360],color=color,lw=2);ax.plot([u,u],[360,350],color=red,lw=2)
 ax.annotate('(cx,cy)=(640,360)',(640,360),xytext=(610,373),arrowprops={'arrowstyle':'->','color':gray},fontsize=10)
 ax.text(u,346,f'({u},350)',ha='center',color=color)
 ax.text((640+u)/2,364,f'Δu={u-640:+} px',ha='center',fontsize=11,color=color)
 ax.text(u+(3 if u>640 else -3),356,'Δv=−10 px',ha='left' if u>640 else 'right',fontsize=10,color=red)
 ax.grid(alpha=.15);ax.set_aspect('equal')
fig.suptitle('2D · 픽셀 위치는 주점에서 얼마나 이동했는가?',fontsize=17)
fig.text(.5,-.03,'입력 영상 1280×720의 중심부 확대 · v=350은 주점보다 위 → optical Down 성분 음수',ha='center',fontsize=11)
save(fig,'01_pixels_2d')
fig,axes=plt.subplots(1,2,figsize=(13,5))
for ax,lateral,label,val in [(axes[0],25,'Right',.025),(axes[1],-10,'Down',-.01)]:
 ax.set(xlim=(-80,1100),ylim=(-60,65));ax.axis('off')
 ax.plot([0,1000],[0,0],color=gray);ax.plot([1000,1000],[0,lateral],color=red,lw=3);ax.plot([0,1000],[0,lateral],color=blue,lw=2)
 ax.scatter(0,0,color=gray,s=50);ax.text(0,-12,'광학 중심',ha='center',fontsize=10)
 ax.text(500,-30,'Forward 비례 좌표: f=1000 px',ha='center',fontsize=11)
 ax.text(1030,lateral/2,f'{lateral:+} px',fontsize=11,color=red)
 ax.text(500,50,f'{label}/Forward = {lateral}/1000 = {val}',ha='center',fontsize=13)
 ax.text(500,-50,'실제 센서 길이[m]가 아닌 픽셀 초점거리 비례도',ha='center',fontsize=10)
fig.suptitle('2D 단면 · K 역변환으로 광선의 기울기 계산',fontsize=17)
fig.text(.5,-.02,'수평·수직 단면을 분리 · 가독성을 위해 세로축 확대 · r_C,L=(0.025,−0.01,1)',ha='center',fontsize=11)
save(fig,'02_slope_2d')
# Spatial axes with coincident origins: only orientation, no translation.
fig=plt.figure(figsize=(12,6));ax=fig.add_subplot(121,projection='3d')
for vec,label,col in [([1,0,0],'E / camera Right',blue),([0,1,0],'N / camera Forward',cyan),([0,0,1],'U',purple),([0,0,-1],'camera Down',red)]:
 ax.quiver(0,0,0,*vec,color=col,length=1);ax.text(*(np.array(vec)*1.15),label,fontsize=10,color=col)
ax.set(xlim=(-.3,1.6),ylim=(-.3,1.7),zlim=(-1.4,1.5));ax.set_box_aspect((1,1,1));ax.view_init(24,-48);ax.set_axis_off();ax.set_title('3D · 軸 방향'.replace('軸','축'))
ax=fig.add_subplot(122);ax.axis('off')
for y,t,size in [(.9,'합성 예제: 수평으로 북쪽을 보는 카메라',14),(.74,'RDF (r,d,f) → ENU (r,f,−d)',16),(.57,'(0.025,−0.01,1) → (0.025,1,0.01)',14),(.4,'R_WC = [[1,0,0],[0,0,1],[0,−1,0]]',14),(.22,'R_WC는 축 회전만 수행.\n카메라 위치 C_W를 더해야 세계의 점이 됨.',12),(.07,'축 이해를 위해 원점을 겹쳐 그린 그림.\n실제 광선의 작은 각도는 이 그림에서 확대하지 않음.',10)]:ax.text(0,y,t,fontsize=size)
fig.suptitle('3D · 왜 Down 음수가 세계 Up 양수가 되는가?',fontsize=17)
save(fig,'03_frames_3d')
# Physical rays, stretched East & Up to show relation; explicit unequal display scales.
fig=plt.figure(figsize=(13,7));ax=fig.add_subplot(111,projection='3d')
L=np.array([-12.5,0,.1]);R=np.array([12.5,0,.1]);X=np.array([0,500,5.1])
for C,label,col in [(L,'C_L',blue),(R,'C_R',cyan)]:
 ax.plot(*np.stack([C,X]).T,color=col,lw=2,label=label+' → X');ax.scatter(*C,color=col,s=50);ax.text(*C,label,fontsize=11)
ax.plot(*np.stack([L,R]).T,color=gray,lw=2,label='기준선 25 m');ax.scatter(*X,color=purple,s=65);ax.text(*X,' X=(0,500,5.1) m',fontsize=12)
ax.set(xlabel='East [m]',ylabel='North [m]',zlabel='Up [m]');ax.set_box_aspect((1,1.8,1));ax.view_init(25,-55);ax.legend(loc='upper left')
fig.suptitle('3D · 두 광학 중심과 광선은 같은 세계 ENU에 놓인다',fontsize=17)
fig.text(.5,.02,'축별 표시 축척이 다름: 25 m 기준선과 5 m 높이차를 보이기 위한 확대 · 이상적 교차 합성 예제',ha='center',fontsize=11)
save(fig,'04_rays_3d')
fig,axes=plt.subplots(1,2,figsize=(14,6))
ax=axes[0];ax.plot([-12.5,0],[0,500],color=blue,lw=2,label='Left');ax.plot([12.5,0],[0,500],color=cyan,lw=2,label='Right');ax.plot([-12.5,12.5],[0,0],color=gray)
ax.scatter([0],[500],color=purple);ax.set(xlabel='East [m]',ylabel='North [m]',title='평면 단면 · 두 직선의 East 일치');ax.legend();ax.grid(alpha=.15)
ax.text(-11,360,'−12.5 + 0.025q\n= 12.5 − 0.025q',fontsize=12,bbox={'facecolor':'white','edgecolor':'none'})
ax.text(-11,190,'0.05q = 25\nq = 500 m',fontsize=14,bbox={'facecolor':'white','edgecolor':'none'})
ax=axes[1];ax.plot([0,500],[.1,5.1],color=purple,lw=2);ax.scatter([0,500],[.1,5.1],color=purple);ax.set(xlabel='North [m]',ylabel='Up [m]',title='수직 단면 · 높이도 같은 q로 계산');ax.grid(alpha=.15)
ax.text(70,3.8,'U = 0.1 + 0.01 × 500\n   = 5.1 m',fontsize=15)
fig.suptitle('2D · 3차원 문제를 두 단면으로 나눠 손계산',fontsize=17)
fig.text(.5,-.015,'각 패널의 축별 축척은 다름 · q는 비정규화 광선의 계수이며 이 예제의 North 변화량과 같음',ha='center',fontsize=11)
save(fig,'05_intersection_2d')
fig,axes=plt.subplots(1,2,figsize=(13,5))
for ax,u,label,color in zip(axes,[665,615],['Left','Right'],[blue,cyan]):
 ax.scatter(u,350,s=200,facecolors='none',edgecolors=color,lw=2,label='관측 z_i');ax.scatter(u,350,s=60,marker='+',color=red,label='재투영 π_i(X)')
 ax.set(xlim=(u-2,u+2),ylim=(352,348),xlabel='u [px]',ylabel='v [px]',title=f'{label} · 관측과 재투영 일치');ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend(loc='upper right',fontsize=9)
 ax.text(u,351.4,'r_u=0, r_v=0 → 위치 갱신 0',ha='center',fontsize=11)
fig.suptitle('2D · 3차원 답을 양쪽 영상으로 되돌려 검산',fontsize=17)
save(fig,'06_reprojection_2d')
v=json.loads((D/'verification.json').read_text());Y=np.array(v['right_u_plus_1_px']['solver_world_enu_m'])
fig,axes=plt.subplots(1,2,figsize=(14,6))
ax=axes[0]
for end,ls,col,label in [(X,'-',blue,'기본 u_R=615'),(Y,'--',red,'변경 u_R=616')]:
 for C in [L,R]:ax.plot([C[0],end[0]],[C[1],end[1]],ls,color=col,lw=1.7,label=label if C[0]<0 else None)
ax.set(xlabel='East [m]',ylabel='North [m]',title='평면도 전체 · 축별 축척 다름');ax.legend();ax.grid(alpha=.2)
ax=axes[1];ax.scatter([X[0],Y[0]],[X[1],Y[1]],color=[blue,red],s=65);ax.annotate('',xy=Y[:2],xytext=X[:2],arrowprops={'arrowstyle':'->','color':red})
ax.annotate('기본 (0,500)',X[:2],xytext=(.03,498),fontsize=12,color=blue);ax.annotate('변경 (0.255,510.204)',Y[:2],xytext=(.02,513),fontsize=12,color=red)
ax.set(xlim=(-.04,.4),ylim=(495,516),xlabel='East [m]',ylabel='North [m]',title='교차점 부근 확대');ax.grid(alpha=.2)
fig.suptitle('2D · 오른쪽 u 1 px 변화 → North 약 +10.204 m',fontsize=17)
fig.text(.5,-.02,'동일 합성 예제를 실제 solver로 재실행 · 실제 센서 오차나 캠페인 성능을 뜻하지 않음',ha='center',fontsize=11)
save(fig,'07_pixel_shift_2d')
print('Rendered 7 geometry figures (PNG + SVG).')
