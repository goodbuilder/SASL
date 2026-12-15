#!/usr/bin/env python3
"""Build a source-backed Korean lesson; never mutate campaign artifacts.

World positions: ENU [east,north,up], m. Optical vectors: RDF
[right,down,forward]. R_WC maps optical RDF to world ENU. Heading is
clockwise from world north. Figure trajectories are archived references,
not recorded flight tracks. The hand example is an explicitly ideal fixture.
"""
from __future__ import annotations

import collections
import hashlib
import json
import math
import types
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Ellipse
import numpy as np

HERE = Path(__file__).resolve().parent
SIM = HERE.parents[2]
CAMPAIGN = SIM / "recordings/stereo_v1_1/paper1_v1_2_001"
ANALYSIS = CAMPAIGN / "analysis_versions/analysis_9cfd7c6cd10b"
ASSETS = HERE / "figures"
ASSETS.mkdir(parents=True, exist_ok=True)
font_manager.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 13,
                     "axes.unicode_minus": False, "svg.fonttype": "none",
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.labelcolor": "#25344b", "text.color": "#25344b",
                     "xtick.color": "#52637a", "ytick.color": "#52637a"})
BLUE, ORANGE, PURPLE, GREEN = "#2463ba", "#d46b20", "#8257b5", "#23826a"
INK, MUTED, GRID, PAPER = "#25344b", "#52637a", "#e2e8f0", "#ffffff"

def read(p):
    return json.loads(p.read_text())

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

spec = read(CAMPAIGN / "frozen_protocol/v1_2_specification.json")
plan = read(CAMPAIGN / "workbook_campaign_plan.json")
summary = read(ANALYSIS / "analysis_summary.json")
manifest = read(ANALYSIS / "analysis_run_manifest.json")
archive = CAMPAIGN / "source_evidence/frozen_analysis_source_snapshot_001/analysis_sources.zip"
with zipfile.ZipFile(archive) as z:
    member = next(p for p in z.namelist() if p.endswith("/calibration_solver.py"))
    solver_bytes = z.read(member)
solver_hash = hashlib.sha256(solver_bytes).hexdigest()
assert solver_hash == manifest["algorithm_sha256"]["calibration_solver.py"]
solver = types.ModuleType("frozen_sweep_teaching_solver")
exec(compile(solver_bytes, str(archive) + "!/" + member, "exec"), solver.__dict__)

intr = {k: spec["camera"][k] for k in ("fx_px", "fy_px", "cx_px", "cy_px")}
f, cx, cy = intr["fx_px"], intr["cx_px"], intr["cy_px"]
centers = {s: np.array(spec["camera"][s + "_center_world_m"], dtype=float)
           for s in ("left", "right")}
B = float(np.linalg.norm(centers["right"] - centers["left"]))
alpha = math.radians(20)
R = solver.rotation_world_from_optical(0, 0, 0)
N = 400.0
# Ideal target on the central optical ray; its altitude is 0.1 m above
# the archived z=N*tan(20deg) reference. This difference is disclosed.
point = np.array([0., N, centers["left"][2] + N * math.tan(alpha)])
uv, optical = {}, {}
for side in centers:
    pixels, camera, depth = solver._project(point[None, :], centers[side], R, (f, f, cx, cy))
    uv[side], optical[side] = pixels[0], camera[0]
disparity = float(uv["left"][0] - uv["right"][0])
hand_z = f * B / disparity
hand_point = np.array([0., hand_z * math.cos(alpha), centers["left"][2] + hand_z * math.sin(alpha)])
reconstructed = solver.triangulate_stereo_pixels(
    uv["left"], uv["right"], camera_centers_world_enu_m={k: v.tolist() for k, v in centers.items()},
    rotations_world_from_optical={s: R.tolist() for s in centers}, intrinsics=intr)
np.testing.assert_allclose(hand_point, point, atol=1e-9)
np.testing.assert_allclose(reconstructed, point, atol=1e-7)

# Small actual frozen calibration call, 24 exact synthetic observations.
# This is a deterministic educational fixture, not a new campaign run.
points = np.array([[(-7 + (i % 8)*2), 300+(i % 6)*16,
                    (300+(i % 6)*16)*math.tan(alpha)-4+(i % 5)*2] for i in range(24)])
sensor = {"shared_sensor_key": "teaching:exact:24", "cameras": {}}
for side in centers:
    sensor["cameras"][side] = {
        "optical_center_rtk_position_world_enu_m": centers[side].tolist(),
        "optical_center_rtk_covariance_world_enu_m2": np.diag([.0001,.0001,.0004]).tolist(),
        "camera_imu_roll_pitch_mean_optical_rad": [0., 0.],
        "camera_imu_roll_pitch_covariance_optical_rad2": np.diag([math.radians(.05)**2]*2).tolist()}
pair_rows = []
for i,p in enumerate(points):
    pixels = {s: solver._project(p[None,:], centers[s], R, (f,f,cx,cy))[0][0].tolist() for s in centers}
    pair_rows.append({"pair_id": f"lesson-{i:02}", "left_detection_status": "DETECTED",
                      "right_detection_status": "DETECTED", "left_uv_px": pixels["left"], "right_uv_px": pixels["right"]})
rtk = [{"position_world_enu_m": p.tolist(), "covariance_world_enu_m2": np.diag([.0001,.0001,.0004]).tolist()} for p in points]
trial = {"initial_yaw_rad": {"left": math.radians(.3), "right": math.radians(-.25)},
         "pixel_sigma_px": 1., "mc_seed": 17, "calibration_run_id": "teaching-24", "evaluation_run_id": "teaching-only"}
cal = solver.solve_calibration(method="A_rtk_independent", attitude_variant="YAW_ONLY",
                               sensor_observations=sensor, trial_config=trial, image_pairs=pair_rows,
                               intrinsics=intr, drone_rtk_observations=rtk)
assert cal["convergence_status"] == "CONVERGED"
headings = {s: math.degrees(cal["estimated_phi_theta_psi_rad"][s][2]) for s in centers}
assert max(map(abs,headings.values())) < 1e-5

counts = collections.Counter((r["rig_group"], r["path_id"]) for r in plan["planned_runs"])
assert sum(counts.values()) == 39
matrix = {"G0": 25*7*100*2, "G1": 6*1*100*2, "GPS_YAW90":31*1*100*2}
assert sum(matrix.values()) == summary["calibration_batch_count"] == 42400
assert 42400*9 == summary["calibration_result_count"] == 381600
assert 25*10*100*2 == summary["sensitivity_case_count"] == 50000
example = {
    "kind": "idealized deterministic teaching fixture, not a saved flight observation",
    "frames": {"world": "ENU [east,north,up] m", "optical": "RDF [right,down,forward] m",
               "rotation": "R_WC optical RDF to world ENU", "heading": "clockwise north to east, degrees in lesson; radians in solver"},
    "source_analysis_id": summary["analysis_id"], "frozen_solver_sha256": solver_hash,
    "camera_centers_world_enu_m": {k:v.tolist() for k,v in centers.items()}, "intrinsics":intr,
    "baseline_m": B, "elevation_deg":20, "point_world_enu_m": point.tolist(),
    "pixels_px":{k:v.tolist() for k,v in uv.items()}, "optical_coordinates_m":{k:v.tolist() for k,v in optical.items()},
    "disparity_px":disparity, "hand_optical_depth_m":hand_z, "hand_world_enu_m":hand_point.tolist(),
    "frozen_program_world_enu_m":reconstructed.tolist(), "maximum_error_m":float(max(abs(reconstructed-point))),
    "calibration_fixture":{"pairs":24,"method":"A_rtk_independent","variant":"YAW_ONLY",
        "true_headings_deg":{"left":0,"right":0}, "initial_headings_deg":{"left":.3,"right":-.25},
        "estimated_headings_deg":headings,"status":cal["convergence_status"],
        "assumptions":"exact projected pixels, exact RTK means, nominal rotations; positive covariance retained; noise realizations are zero"},
    "matrix_counts":matrix, "calibration_result_count":381600, "sensitivity_case_count":50000,
    "rmse_teaching_example_m":float(np.sqrt(np.mean(np.sum(np.array([[1,0,0],[0,2,0],[0,0,2]])**2,axis=1)))),
    "sources": {str(p.relative_to(SIM)):sha(p) for p in [CAMPAIGN/"frozen_protocol/v1_2_specification.json",CAMPAIGN/"workbook_campaign_plan.json",ANALYSIS/"analysis_summary.json",ANALYSIS/"analysis_methodology.md",archive]},
    "verification_scope":"hand projection/triangulation, one frozen A/YAW_ONLY fixture, count arithmetic; no new production simulation or full solver validation"}
example["interactive_crosscheck"] = []
for north in range(300, 601, 50):
    p = np.array([0.,float(north),.1+north*math.tan(alpha)])
    px = {s:solver._project(p[None,:],centers[s],R,(f,f,cx,cy))[0][0] for s in centers}
    out = solver.triangulate_stereo_pixels(px["left"],px["right"],
        camera_centers_world_enu_m={k:v.tolist() for k,v in centers.items()},
        rotations_world_from_optical={s:R.tolist() for s in centers},intrinsics=intr)
    np.testing.assert_allclose(out,p,atol=1e-7)
    example["interactive_crosscheck"].append({"north_m":north,"up_m":float(p[2]),
        "left_u_px":float(px["left"][0]),"right_u_px":float(px["right"][0]),
        "disparity_px":float(px["left"][0]-px["right"][0]),"program_point_world_enu_m":out.tolist()})
(HERE/"example-evidence.json").write_text(json.dumps(example,ensure_ascii=False,indent=2)+"\n")
(HERE/"lesson-data.js").write_text("window.SWEEP_LESSON_DATA = "+json.dumps(example,ensure_ascii=False)+";\n")

def base(title, size=(12,6.4)):
    fig = plt.figure(figsize=size, facecolor=PAPER)
    fig.suptitle(title, fontsize=21, fontweight="bold", x=.05, ha="left", y=.98)
    return fig

def save(fig,name,caption):
    fig.text(.05,.025,caption, fontsize=10, color=MUTED, va="bottom")
    fig.savefig(ASSETS/(name+".png"),dpi=150,facecolor=PAPER)
    fig.savefig(ASSETS/(name+".svg"),facecolor=PAPER)
    plt.close(fig)

def arrow(ax,a,b,color=INK,label=None,**kwargs):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>", mutation_scale=16, color=color, linewidth=1.7,**kwargs))
    if label: ax.text((a[0]+b[0])/2,(a[1]+b[1])/2,label,ha="center",va="bottom",fontsize=11)

def box(ax,x,y,w,h,text,color=BLUE):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.015,rounding_size=.025",facecolor=color+"12",edgecolor=color+"55",lw=1.2))
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=13,linespacing=1.7)

# 01 — Real archived trajectory references plus exact experiment matrix.
fig=base("01  비행 경로를 바꾸고, 카메라 배치도 바꿔 39회를 수집")
ax=fig.add_axes([.09,.20,.41,.64])
colors=[INK,GREEN,BLUE,PURPLE,ORANGE]
for i,pid in enumerate(["P0","P1","P2","P3","P4"]):
    p=CAMPAIGN/f"source_evidence/reference_regeneration_v12_001/{pid}_reference.json"
    rows=read(p)["samples"]
    pos=np.array([r["position_world_enu_m"] for r in rows])
    ax.plot(pos[:,0],pos[:,1],color=colors[i],lw=2.6,label=f"{pid}: "+{"P0":"직선","P1":"활 3 m","P2":"활 6 m","P3":"S 3 m","P4":"S 6 m"}[pid])
    if pid=="P2": arrow(ax,(pos[len(pos)//2,0],pos[len(pos)//2,1]),(pos[len(pos)//2+60,0],pos[len(pos)//2+60,1]),BLUE)
ax.set(xlabel="동쪽 East (m)",ylabel="북쪽 / 전방 North (m)",xlim=(-8,8),ylim=(296,405))
ax.grid(alpha=.25);ax.legend(fontsize=11,loc="upper left",framealpha=.95)
ax.text(.5,1.05,"교정 경로 P0~P4 · 위에서 본 투영",transform=ax.transAxes,ha="center",fontsize=13)
ax=fig.add_axes([.57,.20,.38,.64]);ax.axis("off");ax.set(xlim=(0,8),ylim=(-.6,9))
ax.text(0,8.45,"칸 하나 = 유효 비행 1회",fontsize=14,fontweight="bold")
for col,pid in enumerate(["P0","P1","P2","P3","P4","V0"]):
    ax.text(col+.45,7.6,pid,ha="center",fontsize=12)
    for rep in range(5):
        ax.add_patch(FancyBboxPatch((col+.12,6.8-rep*.58),.66,.40,boxstyle="round,pad=.03",facecolor=ORANGE if pid=="V0" else BLUE,edgecolor="none"))
ax.text(6.3,5.6,"G0\n30회",fontsize=15,va="center")
ax.text(0,3.7,"G1: 좌 +0.5° / 우 −0.5°",fontsize=13)
for col,pid in enumerate(["P0","P4","V0"]):
    ax.text(col+.45,3.1,pid,ha="center",fontsize=12)
    for rep in range(3):
        ax.add_patch(FancyBboxPatch((col+.12,2.4-rep*.58),.66,.40,boxstyle="round,pad=.03",facecolor=ORANGE if pid=="V0" else BLUE,edgecolor="none"))
ax.text(3.6,1.7,"9회",fontsize=15)
ax.text(0,-.20,"파랑: 교정 31회   주황: 최종 평가 8회",fontsize=12)
save(fig,"01-flight-design","경로는 저장된 기준 궤적이며 실제 비행 추적선과 구분. 좌우 축 비율은 서로 다름. V0는 별도 직선 경로 600→400 m.")

# 02 — Geometric mechanism and a checkable idealized numerical example.
fig=base("02  같은 드론을 본 두 픽셀에서, 두 광선의 만나는 위치를 구함")
ax=fig.add_axes([.08,.19,.39,.65]);ax.set(xlim=(-19,19),ylim=(-40,440))
for side,color in [("left",BLUE),("right",ORANGE)]:
    c=centers[side]
    ax.plot([c[0],0],[0,N],color=color,lw=2)
    ax.scatter(c[0],0,s=150,marker="s",color=color,zorder=4)
    ax.text(c[0],-25,"L" if side=="left" else "R",ha="center",fontsize=15)
ax.scatter(0,N,s=130,marker="*",color=PURPLE,zorder=5)
ax.text(1,408,"P: E=0, N=400 m",fontsize=12)
ax.annotate("",xy=(-12.5,30),xytext=(12.5,30),arrowprops={"arrowstyle":"<->","color":INK})
ax.text(0,41,"25 m",ha="center",fontsize=12)
ax.set(xlabel="동쪽 East (m)",ylabel="북쪽 / 전방 North (m)")
ax.grid(alpha=.2)
ax.text(.5,1.04,"위에서 본 광선 · 축 비율 다름",transform=ax.transAxes,ha="center",fontsize=12)
ax=fig.add_axes([.55,.20,.40,.62]);ax.axis("off");ax.set(xlim=(0,1280),ylim=(0,330))
for side,y,color in [("left",245,BLUE),("right",135,ORANGE)]:
    ax.plot([0,1280],[y,y],color=GRID,lw=7,solid_capstyle="round")
    ax.plot([cx,cx],[y-16,y+16],color=INK,lw=1.2)
    ax.scatter(uv[side][0],y,s=140,color=color,zorder=4)
    ax.text(0,y+36,"왼쪽 영상" if side=="left" else "오른쪽 영상",fontsize=13)
    ax.text(uv[side][0],y-35,f"u = {uv[side][0]:.3f} px",ha="center",fontsize=12,color=color)
ax.text(cx,18,"영상 중심 u = 640 px",ha="center",fontsize=12)
ax.text(640,315,f"시차 d = {disparity:.3f} px",ha="center",fontsize=15,fontweight="bold")
fig.text(.56,.14,f"광학 깊이 Z = {hand_z:.3f} m → 전방 N = 400 m",fontsize=13)
save(fig,"02-stereo-geometry","손계산용 이상적 예제: 평행한 카메라, 상향 20°, 정확한 픽셀·위치·자세. 실제 YOLO 잡음은 생략. vL=vR=360 px.")

# 03 — Actual computation dependency differences, not a generic flowchart.
fig=base("03  A/B/C의 차이: 드론 RTK를 교정 계산에 어떻게 넣는가",size=(12,6.5))
for j,(letter,title,color) in enumerate([("A","카메라별 독립 교정",BLUE),("B","하나의 드론 점을 공동 추정",GREEN),("C","드론 RTK 없이 공동 추정",PURPLE)]):
    ax=fig.add_axes([.045+j*.322,.26,.29,.56]);ax.set(xlim=(-20,20),ylim=(-50,760));ax.axis("off")
    ax.text(0,725,letter+"  "+title,ha="center",fontsize=14,fontweight="bold")
    if letter=="A":
        ax.scatter(0,400,marker="*",s=200,color=ORANGE)
        ax.text(0,465,"관측된 드론 RTK\n위치 + 불확실성",ha="center",fontsize=12)
        ax.text(-12.5,180,"좌 교정",ha="center",fontsize=12,color=BLUE)
        ax.text(12.5,250,"우 교정",ha="center",fontsize=12,color=BLUE)
    elif letter=="B":
        ax.add_patch(Ellipse((0,400),12,130,facecolor=ORANGE+"12",edgecolor=ORANGE,linestyle="--"))
        ax.scatter(0,410,marker="D",s=100,color=GREEN)
        ax.text(0,510,"영상 + 드론 RTK로\n공유 위치 P도 조정",ha="center",fontsize=12)
    else:
        ax.scatter(0,400,marker="D",s=100,color=PURPLE)
        for e in [-12.5,12.5]:ax.plot([e,3],[0,540],"--",color=PURPLE,alpha=.45,lw=1.5)
        ax.scatter(3,540,marker="D",facecolors="none",edgecolors=PURPLE,s=100)
        ax.text(0,620,"자세와 깊이의 구분이\n약해질 수 있음",ha="center",fontsize=12)
    for e,side in [(-12.5,"L"),(12.5,"R")]:
        ax.plot([e,0],[0,400],color=color,lw=2)
        ax.scatter(e,0,marker="s",s=130,color=INK)
        ax.text(e,-35,side,ha="center",fontsize=13)
    ax.text(0,90,"고정된 카메라 중심",ha="center",fontsize=11,bbox={"facecolor":"white","edgecolor":"none","pad":2})
fig.text(.05,.15,"각 방법 × RPY_IMU: roll·pitch·yaw 추정  /  YAW_ONLY: 측정 IMU의 roll·pitch 고정, yaw 추정",fontsize=13)
save(fig,"03-calibration-methods","구조 설명용 기하도이며 불확실성·각도는 과장. 세 방법 모두 카메라 RTK·IMU 사용. C만 드론 RTK를 받지 않음.")

# 04 — Reuse, MC, and the actual combinatorial accounting.
fig=base("04  영상은 그대로 두고, 센서 오차 실현을 100번 바꿔 계산")
ax=fig.add_axes([.05,.17,.90,.69]);ax.axis("off");ax.set(xlim=(0,12),ylim=(0,7))
box(ax,.1,3.9,2.3,1.35,"같은 원본 영상\n같은 YOLO 검출",BLUE)
for y,label in [(5.7,"MC 001"),(4.7,"MC 002"),(3.7,"MC 003")]:
    box(ax,3.25,y-.25,2.2,.70,label+" · 센서 오차",GREEN)
    arrow(ax,(2.45,4.55),(3.2,y+.1),GREEN)
ax.text(4.35,2.7,"… 100회",ha="center",fontsize=17,color=GREEN)
box(ax,6.2,3.9,2.1,1.35,"각각 교정 → 평가\n방법과 입력 공유 규칙 유지",PURPLE)
for y in [5.8,4.8,3.8]:arrow(ax,(5.5,y),(6.15,4.6),PURPLE)
for row in range(10):
    for col in range(10):
        ax.scatter(9.3+col*.2,3.6+row*.2,s=22,color=GREEN,alpha=.75)
ax.text(10.2,3.0,"점 1개 = 오프라인 trial 1회",ha="center",fontsize=11)
ax.text(.1,1.6,"G0: 25 × 7 yaw × 100 × 2 표본 범위 = 35,000",fontsize=14)
ax.text(.1,.85,"G1: 6 × 1 × 100 × 2 = 1,200     GPS 초기 yaw: 31 × 1 × 100 × 2 = 6,200",fontsize=13)
ax.text(.1,.05,"합계 42,400 case  →  case당 9개 교정 결과 = 381,600행",fontsize=15,fontweight="bold")
save(fig,"04-monte-carlo","2개 표본 범위 = 전체 유효 쌍 / 시간대별 200쌍. 교정 9개 = A/B/C × RPY_IMU/YAW_ONLY/YAW_IDEAL(진단용).")

# 05 — Freeze barrier and an explicitly labeled metric worked example.
fig=base("05  평가 오차를 보기 전에 경로·설정을 동결하고, V0로 평가")
ax=fig.add_axes([.05,.18,.90,.66]);ax.axis("off");ax.set(xlim=(0,12),ylim=(0,6))
box(ax,.1,3.1,2.3,1.45,"G0 교정 결과\n자세 불확실성 추정",BLUE)
box(ax,3.05,3.1,2.1,1.45,"경로 선택\nP2",BLUE)
box(ax,5.8,3.1,2.1,1.45,"분석 동결\n설정·코드·교정값",INK)
box(ax,8.6,3.1,3.0,1.45,"V0 영상으로 위치 추정\n정답과 비교해 오차 계산",ORANGE)
for x1,x2 in [(2.45,3),(5.2,5.75),(7.95,8.55)]:arrow(ax,(x1,3.82),(x2,3.82))
ax.plot([8.2,8.2],[2.55,5.3],"--",color=ORANGE,lw=1.5)
ax.text(8.2,5.6,"여기부터 V0 위치 오차 공개",ha="center",fontsize=13,color=ORANGE)
ax.text(.1,1.95,"선택 입력: G0 교정 정보 + 사전에 정한 평가 기하",fontsize=13)
ax.text(.1,1.1,"손계산 예제: 위치 오차 길이 1 m, 2 m, 2 m",fontsize=14)
ax.text(.1,.23,r"$\mathrm{RMSE}=\sqrt{(1^2+2^2+2^2)/3}=\sqrt{3}\approx1.732\ \mathrm{m}$",fontsize=21)
save(fig,"05-freeze-and-evaluate","P2는 활 모양·진폭 6 m. 선택 기준은 교정 불확실성 전파 지표. 아래 세 오차는 지표 이해용 예제이며 캠페인 측정값이 아님.")

# 06 — Actual outcome plot with an honest logarithmic axis and OFAT matrix.
fig=base("06  오차 요인을 하나씩 바꿔 보고, 실패와 큰 오차도 남김",size=(12,7))
ax=fig.add_axes([.05,.22,.43,.59]);ax.axis("off");ax.set(xlim=(0,6),ylim=(0,6.5))
ax.text(0,6.1,"OFAT: 한 번에 한 요인만 변경",fontsize=15,fontweight="bold")
columns=["RTK","IMU","yaw","시간"]
for c,t in enumerate(columns):ax.text(1.8+c,5.35,t,ha="center",fontsize=12)
for r,name in enumerate(["기준","RTK 변경","IMU 변경","yaw 변경","시간 변경"]):
    yy=4.65-r*.76
    ax.text(0,yy,name,va="center",fontsize=12)
    for c in range(4):
        changed=r>0 and c==r-1
        ax.add_patch(FancyBboxPatch((1.47+c,yy-.23),.65,.46,boxstyle="round,pad=.02",facecolor=ORANGE if changed else "#e7edf5",edgecolor="none"))
        ax.text(1.80+c,yy,"변경" if changed else "유지",color="white" if changed else MUTED,fontsize=10,ha="center",va="center")
ax.text(0,.15,"P0·P2 × 각 5회 × 25조건\n× MC 100회 × 표본 범위 2개\n= 50,000 case",fontsize=14,linespacing=1.65)
ax=fig.add_axes([.61,.28,.34,.50])
rows=summary["yaw_source_summaries"]["existing_yaw"]["main_comparison_summary"]
for v,offset,color,mark,label in [("RPY_IMU",.13,BLUE,"o","RPY_IMU"),("YAW_ONLY",-.13,ORANGE,"s","YAW_ONLY")]:
    vals=[]
    for i,m in enumerate(["A_rtk_independent","B_rtk_joint","C_no_drone_rtk_joint"]):
        rr=next(r for r in rows if r["attitude_variant"]==v and r["method"]==m and r["data_scope"]=="all_data")
        value=rr["position_3d_rmse_mean_m"];vals.append(value)
        ax.scatter(value,2-i+offset,color=color,s=65,marker=mark,label=label if i==0 else None,zorder=3)
        ax.annotate(f"{value:,.3f}",(value,2-i+offset),xytext=(5,7 if offset>0 else -16),textcoords="offset points",fontsize=10,color=color)
ax.set_xscale("log");ax.set(xlim=(.75,65000),ylim=(-.55,2.55),yticks=[0,1,2],yticklabels=["C","B","A"],xlabel="case별 3D RMSE 평균 (m) · 로그 눈금")
ax.grid(axis="x",alpha=.25);ax.legend(loc="upper center",bbox_to_anchor=(.5,1.18),ncol=2,fontsize=10,frameon=False)
fig.text(.61,.135,"A·B 약 1.18 m / C는 큰 오차 발생",fontsize=13)
save(fig,"06-sensitivity-and-outcomes","오른쪽은 저장된 existing_yaw·all_data 집계. 각 방법/variant 18,100 case. 모든 교정 경로·yaw 조건을 포함하며 P2 단독 성능과 구분.")

# A readable hand-calculation reference is also useful outside the browser.
text = f"""# 39회 sweep 그림 수업 — 재현 근거

분석 ID: `{summary['analysis_id']}`. 그림은 `figures/01`부터 `06`까지 순서대로 읽습니다.
원본 캠페인과 분석 산출물은 읽기 전용으로 사용했습니다.

## 예제 입력·단위

- 세계 위치 ENU `[east,north,up]`, m. 카메라 광학 좌표 RDF `[right,down,forward]`, m.
- 카메라 L={centers['left'].tolist()}, R={centers['right'].tolist()}, baseline={B} m.
- f={f:.12f} px, c=(640,360) px. 광축은 북쪽에서 상향 20°.
- 손계산용 P={point.tolist()} m. 원래 경로의 `up=N*tan(20°)`보다 0.1 m 높은 광축 중심 예제입니다.
- 정확한 투영 픽셀을 생성했으며 검출/센서 오차는 0인 이상적 예제입니다.

## 손계산과 동결 코드 비교

1. Z=N/cos(20°)={hand_z:.12f} m, optical right=±12.5 m, down=0.
2. uL=640+f*12.5/Z={uv['left'][0]:.12f} px.
3. uR=640-f*12.5/Z={uv['right'][0]:.12f} px, vL=vR=360 px.
4. d=uL-uR={disparity:.12f} px.
5. Z=f*25/d={hand_z:.12f} m.
6. N=Z*cos(20°)=400 m, U=0.1+Z*sin(20°)={point[2]:.12f} m, E=0.
7. `triangulate_stereo_pixels` 출력={reconstructed.tolist()} m, 최대 절대 오차={example['maximum_error_m']:.3g} m.

평행한 동일 자세 카메라에서만 위 시차 축약식이 적용됩니다. 실제 G1이나 서로 다른 자세는 회전 행렬과 두 영상 광선을 사용하는 원래 코드로 계산합니다.

24개 합성 점으로 실행한 동결 A/YAW_ONLY 교정: 시작 yaw L=+0.3°, R=-0.25° → {headings}, 상태 {cal['convergence_status']}.
정답은 양쪽 0°입니다. 이는 이상적 예제 검증이며 실제 캠페인의 C 결과나 실장비 성능을 검증하지 않습니다.
원래 A optimizer의 `max_nfev=500`을 그대로 사용했습니다.

## 개수 검산

G0=25×7×100×2=35000, G1=6×100×2=1200, GPS=31×100×2=6200.
합계 42400. 교정 결과 42400×9=381600. OFAT=25×10×100×2=50000.
실제 비행은 유효 39개, 전체 attempt 54개(기술 실패 15개 보존).

## 실행

프로젝트 환경에서 `MPLCONFIGDIR=/tmp/sweep-teach-mpl python3 docs/learning/sweep-39-mc100/build_lesson.py`.
HTML/JS는 `index.html`, `lesson.js`. 함수 실행·입출력·소스 SHA-256은 `example-evidence.json`.
PNG/SVG는 같은 계산값으로 생성했으며 figure 1은 보관된 기준 경로 JSON을 사용합니다.

Coordinate contract checked: world ENU positions, optical RDF pixels/rays, R_WC; frozen solver projection/triangulation and 24-point A/YAW_ONLY fixture.
"""
(HERE/"README.md").write_text(text)
print(json.dumps({"status":"PASS","figures":6,"hand_point":hand_point.tolist(),"frozen_point":reconstructed.tolist(),
                  "pixels":{k:v.tolist() for k,v in uv.items()},"disparity":disparity,"frozen_A_YAW_ONLY_headings_deg":headings},ensure_ascii=False))
