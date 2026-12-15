"""Synthetic, hand-checkable example using the unmodified Simulation solver."""
from pathlib import Path
import importlib.util,json,hashlib
import numpy as np
out=Path(__file__).resolve().parent
src=out.parents[3]/'Simulation/campaigns/stereo_v1_1/calibration_solver.py'
spec=importlib.util.spec_from_file_location('sim_calibration',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
K={'fx_px':1000.,'fy_px':1000.,'cx_px':640.,'cy_px':360.}
centers={'left':[-12.5,0.,.1],'right':[12.5,0.,.1]}
# Synthetic horizontal north-facing cameras; not nominal 20-degree campaign pose.
R=np.array([[1.,0.,0.],[0.,0.,1.],[0.,-1.,0.]])
rot={x:R for x in centers}
uL=[665.,350.];uR=[615.,350.];truth=np.array([0.,500.,5.1])
actual=m.triangulate_stereo_pixels(uL,uR,camera_centers_world_enu_m=centers,rotations_world_from_optical=rot,intrinsics=K)
perturbed=m.triangulate_stereo_pixels(uL,[616.,350.],camera_centers_world_enu_m=centers,rotations_world_from_optical=rot,intrinsics=K)
assert np.max(np.abs(actual-truth))<1e-7
assert abs(perturbed[1]-25000/49)<1e-6
records={'example':'synthetic horizontal north-facing fixture; not field or campaign performance','source':str(src.relative_to(out.parents[4])),'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'K':K,'centers_world_enu_m':centers,'R_WC':R.tolist(),'pixels':{'left':uL,'right':uR},'known_world_enu_m':truth.tolist(),'solver_world_enu_m':actual.tolist(),'max_abs_error_m':float(np.max(np.abs(actual-truth))),'right_u_plus_1_px':{'pixels':[616.,350.],'solver_world_enu_m':perturbed.tolist(),'north_delta_m':float(perturbed[1]-actual[1])}}
(out/'verification.json').write_text(json.dumps(records,ensure_ascii=False,indent=2));print(json.dumps(records,ensure_ascii=False,indent=2))
