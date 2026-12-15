#!/usr/bin/env python3
"""Supplemental raw-1.1 primary analysis, reusing existing numerical owners.

The immutable raw source is never reclassified or edited. A fixed input/method
contract precedes fitting; calibration results are frozen before V0 errors.
Optional legacy yaw sweeps, ideal/GPS90 controls and sensitivities are excluded.
"""
from __future__ import annotations
import argparse,ast,csv,hashlib,inspect,json,math,os,sys,time,re
from collections import Counter
from contextlib import closing
from pathlib import Path

SIM_ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(SIM_ROOT))
from campaigns.stereo_v1_1 import analyze_campaign as core
from campaigns.stereo_v1_1.analysis_execution import analysis_output_lock,ordered_task_results
from campaigns.stereo_v1_1.analysis_inputs import raw_source_slots,explicit_raw_protocol,observation_directory,require_separate_output,extract_ground_truth_view,sha,read
from campaigns.stereo_v1_1.generate_sensor_observations import generate as generate_sensors
from campaigns.stereo_v1_1 import generate_drone_rtk_observations as drone_rtk_source

MC_IDS=tuple(range(100));MC20_IDS=tuple(range(0,100,5))
METHODS=tuple(core.METHODS);VARIANTS=tuple(core.VARIANTS)

def write(path,value):
    return core._write_immutable(Path(path),value)

def algorithm_hashes(*, include_reporter=False):
    values=core._analysis_hashes()
    for name in ('analysis_inputs.py','analyze_raw39_primary.py'):
        values[name]=sha(Path(__file__).parent/name)
    if include_reporter:
        values['raw39_primary_report.py']=sha(Path(__file__).parent/'raw39_primary_report.py')
    return values

def minimal_slots(slots):
    return [{key:row[key] for key in ('run_id','rig_group','path_id','repetition','collection_contract','attempts')} for row in slots]

def planned_cases(slots):
    cases=[]
    for trial in MC_IDS:
        for slot in slots:
            if slot['path_id']=='V0':continue
            evaluation=core._evaluation_run_id(slots,slot['rig_group'],int(slot['repetition']))
            for method in METHODS:
                for variant in VARIANTS:
                    cases.append({'calibration_run_id':slot['run_id'],'evaluation_run_id':evaluation,
                        'rig_group':slot['rig_group'],'path_id':slot['path_id'],'repetition':slot['repetition'],
                        'trial_index':trial,'method':method,'attitude_variant':variant,
                        'yaw_case':'Y0' if slot['rig_group']=='G0' else 'G1_PRIMARY_ZERO',
                        'calibration_scope':core.MATCHED_DATA,'evaluation_scope':'all_science'})
    if len(cases)!=18600 or sum(case['trial_index'] in MC20_IDS for case in cases)!=3720:
        raise ValueError('primary case census differs from frozen 31x100x3x2 design')
    return cases

def freeze_gt_views(raw,output,slots):
    owner=output/'frozen_inputs/ground_truth_views_v1';records={}
    for slot in slots:
        attempt=slot['attempts'][-1];source=raw/attempt['recording_path']
        path,receipt=extract_ground_truth_view(source,owner/slot['run_id']/attempt['attempt_id'])
        records[f'{slot["run_id"]}/{attempt["attempt_id"]}']={
            'path_from_gt_root':str(path.relative_to(owner)),'output_sha256':receipt['output_sha256'],
            'receipt_sha256':sha(path.parent/'ground_truth_view.json'),
            'source_raw_state_index_sha256':receipt['source_raw_state_index_sha256'],'row_count':receipt['row_count']}
    manifest=output/'frozen_inputs/ground_truth_views_manifest_v1.json'
    write(manifest,{'schema_version':'raw39_authoritative_gt_view_manifest_v1','runs':records,
        'extractor_sha256':sha(Path(__file__).parent/'analysis_inputs.py'),'resampled':False,'coordinate_conversion':False})
    return owner,manifest

def _integer_gap_limit_ns(function):
    """Read the implemented ``gap > N`` cutoff from a small source function."""
    tree=ast.parse(inspect.getsource(function));limits=[]
    for node in ast.walk(tree):
        if not isinstance(node,ast.Compare) or not isinstance(node.left,ast.Name) or node.left.id!='gap':continue
        for operation,value in zip(node.ops,node.comparators):
            if isinstance(operation,ast.Gt) and isinstance(value,ast.Constant) and type(value.value) is int:
                limits.append(value.value)
    if len(limits)!=1:raise ValueError(f'could not identify one implemented gap limit in {function.__module__}.{function.__name__}')
    return limits[0]

def _estimator_trial_allowlist():
    """Read the estimator's literal trial-config allowlist from its source."""
    tree=ast.parse(inspect.getsource(core.solve_calibration))
    for node in ast.walk(tree):
        if not isinstance(node,ast.Assign):continue
        if any(isinstance(target,ast.Name) and target.id=='allowed_trial_fields' for target in node.targets):
            fields=ast.literal_eval(node.value)
            if isinstance(fields,set) and all(isinstance(value,str) for value in fields):return sorted(fields)
    raise ValueError('could not identify estimator trial-config allowlist')

def _evidence_code_sources():
    campaign=Path(__file__).parent
    paths={
        'method_evidence_producer':Path(__file__).resolve(),
        'calibration_coordinator_and_rtk_alignment':campaign/'analyze_campaign.py',
        'calibration_estimator':campaign/'calibration_solver.py',
        'camera_sensor_generator':campaign/'generate_sensor_observations.py',
        'drone_rtk_generator':campaign/'generate_drone_rtk_observations.py',
        'ground_truth_authority_and_view_extractor':campaign/'analysis_inputs.py',
    }
    output={}
    for name,path in paths.items():
        resolved=path.resolve()
        if not resolved.is_relative_to(SIM_ROOT):raise ValueError(f'evidence source escapes Simulation source root: {path}')
        output[name]={'path_from_simulation_root':str(resolved.relative_to(SIM_ROOT)),'sha256':sha(resolved)}
    return output

def freeze_method_evidence(output,raw,protocol,protocol_path,status,slots,input_freeze_path,gt_manifest,gt_authority_spec_path,method_spec_path):
    """Write run-bound sensor-generation and RTK-alignment contracts at freeze."""
    output=Path(output).resolve();raw=Path(raw).resolve();protocol_path=Path(protocol_path).resolve()
    input_freeze_path=Path(input_freeze_path).resolve();gt_manifest=Path(gt_manifest).resolve()
    gt_authority_spec_path=Path(gt_authority_spec_path).resolve();method_spec_path=Path(method_spec_path).resolve()
    owned=(protocol_path,input_freeze_path,gt_manifest,gt_authority_spec_path,method_spec_path)
    if any(not path.is_relative_to(output) for path in owned):
        raise ValueError('method evidence inputs must be frozen inside the analysis output root')
    if not (raw/'run_status.json').is_file():raise FileNotFoundError(raw/'run_status.json')
    input_freeze=read(input_freeze_path);source_status_sha256=sha(raw/'run_status.json')
    if input_freeze.get('source_campaign_status_sha256')!=source_status_sha256:
        raise ValueError('source status differs from replay input freeze while binding method evidence')
    inventory=sorted(
        [{'run_id':row['run_id'],'attempt_id':row['attempts'][-1]['attempt_id']} for row in slots],
        key=lambda row:(row['run_id'],row['attempt_id']))
    run_binding={
        'source_root_role':'raw campaign input root named by the primary analysis contract',
        'source_campaign_status_sha256':source_status_sha256,
        'replay_input_freeze_sha256':sha(input_freeze_path),
        'workbook_sha256':status['workbook_sha256'],
        'source_run_count':len(inventory),'source_run_inventory':inventory,
        'protocol_path_from_output_root':str(protocol_path.relative_to(output)),
        'protocol_sha256':sha(protocol_path),
        'ground_truth_view_manifest_path_from_output_root':str(gt_manifest.relative_to(output)),
        'ground_truth_view_manifest_sha256':sha(gt_manifest),
        'ground_truth_authority_audit_path_from_output_root':str(gt_authority_spec_path.relative_to(output)),
        'ground_truth_authority_audit_sha256':sha(gt_authority_spec_path),
        'audited_method_specification_path_from_output_root':str(method_spec_path.relative_to(output)),
        'audited_method_specification_sha256':sha(method_spec_path),
    }
    binding_id='raw39_evidence_'+hashlib.sha256(json.dumps(run_binding,sort_keys=True,separators=(',',':')).encode()).hexdigest()[:16]
    binding={'run_binding_id':binding_id,**run_binding}
    source_bindings={
        'protocol_specification':{'path_from_output_root':run_binding['protocol_path_from_output_root'],'sha256':run_binding['protocol_sha256']},
        'source_gt_authority_audit':{'path_from_output_root':run_binding['ground_truth_authority_audit_path_from_output_root'],'sha256':run_binding['ground_truth_authority_audit_sha256']},
        'audited_method_specification':{'path_from_output_root':run_binding['audited_method_specification_path_from_output_root'],'sha256':run_binding['audited_method_specification_sha256']},
        'authoritative_gt_view_manifest':{'path_from_output_root':run_binding['ground_truth_view_manifest_path_from_output_root'],'sha256':run_binding['ground_truth_view_manifest_sha256']},
        'implementation':_evidence_code_sources(),
    }
    coordinates=protocol['coordinates']
    camera_sigma=[float(value) for value in protocol['calibration_contract']['camera_centers']['sigma_xyz_m']]
    imu_sigma_deg=float(protocol['calibration_contract']['imu_prior']['main_sigma_deg'])
    imu_sigma_rad=math.radians(imu_sigma_deg)
    drone_sigma=[float(value) for value in protocol['reprocessing']['rtk_sigma_xyz_m'][1]]
    if len(camera_sigma)!=3 or len(drone_sigma)!=3:raise ValueError('protocol sensor sigma must be ENU axis triples')
    solver_parameters=list(inspect.signature(core.solve_calibration).parameters)
    forbidden=('ground_truth','camera_truth','truth','reference','commanded')
    forbidden_parameters=[name for name in solver_parameters if any(term in name.lower() for term in forbidden)]
    if forbidden_parameters:raise ValueError(f'estimator signature exposes forbidden truth/reference inputs: {forbidden_parameters}')
    trial_allowlist=_estimator_trial_allowlist()
    if any(any(term in field.lower() for term in forbidden) for field in trial_allowlist):
        raise ValueError('estimator trial-config allowlist contains a truth/reference field')
    capture_policy=protocol['capture']['interpolation']
    capture_gap_match=re.search(r'max bracketing gap\s+([0-9]+(?:\.[0-9]+)?)s',capture_policy)
    if capture_gap_match is None:raise ValueError('cannot derive the protocol capture interpolation gap from its declared policy')
    capture_gap_ns=int(round(float(capture_gap_match.group(1))*1_000_000_000))
    rtk_alignment_gap_ns=_integer_gap_limit_ns(core._interpolate_rtk)
    sensor_manifest={
        'schema_version':'raw39_sensor_and_covariance_manifest_v1','run_binding':binding,
        'purpose':'future-run evidence of the frozen synthetic sensor model; no measurement is generated at freeze',
        'source_bindings':source_bindings,
        'coordinate_contract':{
            'world_position_frame':'gazebo_world_enu','protocol_world_frame_description':coordinates['world'],
            'world_position_axis_order':['east','north','up'],'position_units':'m',
            'camera_optical_axes':coordinates['camera_optical'],
            'image_measurement_frame':'camera image pixels; u increases right and v increases down',
            'image_measurement_axis_order':['u','v'],'image_measurement_units':'px',
            'camera_imu_parameterization':protocol['calibration_contract']['imu_prior']['mean'],
            'camera_imu_parameter_order':['phi_optical_forward_roll','theta_nominal_pitch_correction'],
            'camera_imu_angle_units':'rad','camera_imu_covariance_units':'rad^2',
            'drone_rtk_position_frame':'gazebo_world_enu','drone_rtk_position_axis_order':['east','north','up'],
            'drone_rtk_covariance_axis_order':['east','north','up'],'drone_rtk_covariance_units':'m^2',
            'drone_rtk_reference_point':protocol['vehicle']['reference_link'],
        },
        'camera_sensor_model':{
            'method_name':'CAMERA_RTK_IMU_SYNTHETIC_MAIN','synthetic':True,'runtime_sensor_claim':False,
            'position_observation':'camera truth optical center plus independent zero-mean Gaussian ENU error',
            'position_error_distribution':'N(0, diag(sigma_east^2, sigma_north^2, sigma_up^2))',
            'position_sigma_enu_m':camera_sigma,
            'stored_position_covariance_world_enu_m2':[[camera_sigma[0]**2,0.0,0.0],[0.0,camera_sigma[1]**2,0.0],[0.0,0.0,camera_sigma[2]**2]],
            'position_covariance_estimator_use':'stored and used for downstream covariance propagation; fixed camera centers are not optimization variables or position priors',
            'imu_observation':'camera-mounted optical roll and pitch correction; yaw is not measured by this synthetic IMU',
            'imu_error_distribution':'independent zero-mean Gaussian roll and pitch errors',
            'imu_sigma_deg':imu_sigma_deg,'imu_sigma_rad':imu_sigma_rad,
            'stored_imu_covariance_optical_rad2':[[imu_sigma_rad**2,0.0],[0.0,imu_sigma_rad**2]],
            'draw_transform':'SHA256-keyed Box-Muller standard normal; multiply by the protocol sigma',
            'shared_draw_key_template':'stereo_v1_1:{group}:R{repetition:02d}:MC{trial:03d}',
            'component_key_templates':{
                'position':'{draw_key}:{side}:rtk:{axis}','imu_roll':'{draw_key}:{side}:imu:roll','imu_pitch':'{draw_key}:{side}:imu:pitch'},
            'draw_sharing_rule':'one realization per rig_group/repetition/trial is copied to all path slots including V0; left/right and named components use independent keys; one-factor sensitivity scales reuse the standardized main key',
            'physical_antenna_to_optical_center_lever_arm':'not applied; generated directly at optical center, matching the protocol synthetic model and its unverified-lever-arm limitation',
        },
        'drone_rtk_sensor_model':{
            'method_name':'SYNTHETIC_DRONE_RTK_AT_VEHICLE_REFERENCE_LINK','synthetic':True,'runtime_sensor_claim':False,
            'sample_rate_hz':float(protocol['reprocessing']['rtk_sample_rate_hz']),
            'position_observation':'authoritative GT position sampled onto the declared RTK grid plus independent zero-mean Gaussian ENU error',
            'error_distribution':'N(0, diag(sigma_east^2, sigma_north^2, sigma_up^2))',
            'sigma_enu_m':drone_sigma,
            'stored_covariance_world_enu_m2':[[drone_sigma[0]**2,0.0,0.0],[0.0,drone_sigma[1]**2,0.0],[0.0,0.0,drone_sigma[2]**2]],
            'primary_shared_bias_enabled':False,
            'draw_key_template':'stereo_v1_1:drone-rtk:{run_id}:seed{seed_requested}:MC{trial:03d}:E{epoch}:S{sample_index}:{axis}',
            'draw_sharing_rule':'the same per-run observation stream is shared by methods A_rtk_independent and B_rtk_joint; distinct run IDs receive distinct streams; the primary run does not enable the optional shared-bias sensitivity',
        },
        'image_observation_model':{
            'main_measurement':'original detector bbox centers in left_uv_px and right_uv_px; no synthetic pixel perturbation is added in the raw-YOLO main branch',
            'protocol_pixel_noise_policy':protocol['reprocessing']['pixel_noise_policy'],
            'synthetic_noise_added':False,
            'estimator_residual_sigma_px':float(core.PIXEL_SIGMA_PX),
            'estimator_residual_covariance_px2':[[float(core.PIXEL_SIGMA_PX)**2,0.0],[0.0,float(core.PIXEL_SIGMA_PX)**2]],
            'estimator_loss':'Huber for image residuals; sensor prior terms remain quadratic',
            'huber_f_scale_standardized_residual':float(core.HUBER_F_SCALE),
        },
        'ground_truth_authority_boundary':{
            'camera_sensor_generator_may_read':'source camera_truth.json observed optical-center positions and pose rows to synthesize camera-center RTK inputs and validate the recorded pose against the nominal protocol; generated IMU noise is centered by the declared nominal optical roll/pitch model, not by clean truth angles; this sidecar is not authoritative drone-position evaluation GT',
            'drone_rtk_generator_may_read':'frozen verified bag-derived raw_state_index GT view, to generate noisy RTK measurements only',
            'estimator_receives_clean_ground_truth':False,
            'estimator_receives_camera_truth_or_commanded_trajectory':False,
            'estimator_receives_noisy_gt_derived_drone_rtk':'methods A/B only, as the declared synthetic RTK measurement; method C receives no drone RTK',
            'evaluation_boundary':'authoritative GT rows are used for position evaluation only after calibration results are frozen',
        },
        'estimator_input_contract':{
            'callable':'calibration_solver.solve_calibration','signature_parameters':solver_parameters,
            'trial_config_allowed_fields':trial_allowlist,
            'camera_sensor_fields_read':['cameras.left.optical_center_rtk_position_world_enu_m','cameras.right.optical_center_rtk_position_world_enu_m','cameras.*.camera_imu_roll_pitch_mean_optical_rad','cameras.*.camera_imu_roll_pitch_covariance_optical_rad2'],
            'other_inputs':['detected original-pixel image pairs','camera intrinsics','initial yaw and declared trial metadata'],
            'drone_rtk_methods':{'A_rtk_independent':'noisy ENU position and covariance','B_rtk_joint':'same noisy ENU position and covariance','C_no_drone_rtk_joint':'forbidden'},
            'gt_is_not_an_estimator_argument':True,
        },
    }
    interpolation_audit={
        'schema_version':'raw39_rtk_interpolation_audit_v1','run_binding':binding,
        'purpose':'describe the source-to-sensor and sensor-to-image-time interpolation implemented by the frozen code',
        'source_bindings':source_bindings,
        'coordinate_contract':{'frame':'gazebo_world_enu','axis_order':['east','north','up'],'position_units':'m','covariance_units':'m^2','time_domain':'Gazebo simulation time with simulation_epoch'},
        'protocol_capture_policy':capture_policy,
        'protocol_relationship':{
            'capture_policy_scope':'protocol capture-time synchronization of recorded positions/orientations at image time',
            'synthetic_rtk_alignment_scope':'separate alignment of the generated 10 Hz noisy RTK measurement stream to detector-pair timestamps for calibration inputs',
            'protocol_capture_max_bracketing_gap_ns':capture_gap_ns,
            'synthetic_rtk_alignment_max_bracketing_gap_ns':rtk_alignment_gap_ns,
            'recorded_policy_difference':('the protocol capture and synthetic RTK alignment use different maximum gaps; both are recorded as implemented and this freeze does not reconcile or change them'
                if capture_gap_ns!=rtk_alignment_gap_ns else 'the protocol capture and synthetic RTK alignment currently declare the same maximum gap'),
        },
        'truth_to_synthetic_rtk_sampling':{
            'implementation':'generate_drone_rtk_observations._sample_linear','method':'piecewise linear position interpolation on source GT rows within one simulation epoch',
            'max_bracketing_gap_ns':_integer_gap_limit_ns(drone_rtk_source._sample_linear),
            'extrapolation':'none','output':'GT position on the declared RTK sampling grid before synthetic noise is added',
        },
        'synthetic_rtk_to_image_pair_alignment':{
            'implementation':'analyze_campaign._interpolate_rtk','epoch_policy':'only rows with the image pair simulation_epoch are candidates',
            'exact_timestamp':'return the exact observation position and covariance unchanged',
            'interior_timestamp':'linear interpolation of measured ENU positions with alpha=(target-before)/(after-before)',
            'max_bracketing_gap_ns':rtk_alignment_gap_ns,'extrapolation':'none',
            'working_covariance_approximation':'retain the earlier endpoint covariance matrix unchanged for the interpolated position; alpha does not scale or combine endpoint covariance',
            'temporal_covariance':'ignored; no cross-time covariance between interpolated positions is represented in the aligned rows or estimator objectives',
            'accepted_output_fields':['position_world_enu_m','covariance_world_enu_m2','before_timestamp_ns','after_timestamp_ns','interpolation_alpha'],
        },
        'estimator_covariance_use':{
            'A_rtk_independent':'first-order world-ENU RTK covariance propagation through the projection Jacobian into pixel residual covariance',
            'B_rtk_joint':'quadratic whitened Gaussian ENU covariance term for shared latent points in inner and outer objectives',
            'C_no_drone_rtk_joint':'no drone RTK covariance or observation is passed',
        },
        'limitations':['working covariance is the earlier-endpoint matrix, not the covariance of a weighted sum of endpoint errors','time-correlated errors induced by reused RTK endpoints or shared bias are not modeled in the per-pair covariance'],
    }
    evidence_dir=output/'frozen_inputs'
    sensor_path=evidence_dir/'sensor_manifest.json';interpolation_path=evidence_dir/'interpolation_audit.json'
    sensor_sha=write(sensor_path,sensor_manifest);interpolation_sha=write(interpolation_path,interpolation_audit)
    return {'run_binding_id':binding_id,'artifacts':{
        'sensor_manifest':{'path_from_output_root':str(sensor_path.relative_to(output)),'sha256':sensor_sha},
        'interpolation_audit':{'path_from_output_root':str(interpolation_path.relative_to(output)),'sha256':interpolation_sha},
    }}

def verify_method_evidence(output,contract):
    output=Path(output).resolve();references=contract.get('method_evidence_artifacts')
    if not isinstance(references,dict):raise ValueError('frozen sensor/interpolation method evidence is missing')
    loaded={}
    expected={'sensor_manifest':'raw39_sensor_and_covariance_manifest_v1','interpolation_audit':'raw39_rtk_interpolation_audit_v1'}
    for name,schema in expected.items():
        reference=references.get(name)
        if not isinstance(reference,dict):raise ValueError(f'frozen method evidence reference is missing: {name}')
        path=(output/reference['path_from_output_root']).resolve()
        if not path.is_relative_to(output) or sha(path)!=reference.get('sha256'):
            raise ValueError(f'frozen method evidence changed: {name}')
        value=read(path)
        if value.get('schema_version')!=schema or value.get('run_binding',{}).get('run_binding_id')!=contract.get('source_run_binding_id'):
            raise ValueError(f'frozen method evidence schema or run binding differs: {name}')
        binding=value['run_binding']
        if (binding.get('replay_input_freeze_sha256')!=contract.get('input_freeze_sha256')
                or binding.get('protocol_sha256')!=contract.get('protocol_sha256')
                or binding.get('ground_truth_view_manifest_sha256')!=contract.get('ground_truth_manifest_sha256')
                or binding.get('ground_truth_authority_audit_sha256')!=contract.get('ground_truth_authority_audit',{}).get('sha256')
                or binding.get('audited_method_specification_sha256')!=contract.get('audited_method_specification',{}).get('sha256')):
            raise ValueError(f'frozen method evidence source binding differs: {name}')
        loaded[name]=value
    return loaded

def freeze_contract(raw,output,observations,protocol_path,contract_path,method_spec_path=None,development_only=False,gt_authority_spec_path=None):
    require_separate_output(raw,output)
    raw=Path(raw).resolve();output=Path(output).resolve();contract_path=Path(contract_path).resolve()
    if not contract_path.is_relative_to(output):raise ValueError("analysis contract must be owned by separate output root")
    if method_spec_path is None:raise ValueError("freeze requires the audited M1/M2 method specification")
    method_spec_path=Path(method_spec_path).resolve()
    if not method_spec_path.is_relative_to(output):raise ValueError("audited method specification must be frozen inside output root")
    if gt_authority_spec_path is None:gt_authority_spec_path=output/'frozen_inputs/gt_authority_supplement.json'
    gt_authority_spec_path=Path(gt_authority_spec_path).resolve()
    if not gt_authority_spec_path.is_relative_to(output):raise ValueError('GT authority audit must be owned by analysis root')
    gt_audit=read(gt_authority_spec_path)
    if gt_audit.get('schema_version')!='raw39_supplemental_gt_authority_audit_v1' or gt_audit.get('parent_method_specification_sha256')!=sha(method_spec_path):raise ValueError('GT authority audit differs from methods inspection')
    methods=read(method_spec_path)
    if methods["sources_at_inspection"]["solver"]["sha256"]!=sha(Path(__file__).parent/"calibration_solver.py"):
        raise ValueError("numerical solver differs from audited method specification")
    status,slots=raw_source_slots(raw,fresh_qc=True)
    protocol=explicit_raw_protocol(raw,protocol_path)
    gt_root,gt_manifest=freeze_gt_views(raw,output,slots)
    input_freeze=read(output/'replay_input_freeze.json')
    if input_freeze['purpose']!='supplemental_validation_only' or input_freeze['replace_paper_primary_results']:
        raise ValueError('supplemental disposition mismatch')
    if sha(raw/'run_status.json')!=input_freeze['source_campaign_status_sha256']:
        raise ValueError('raw identity changed after replay input freeze')
    method_evidence=freeze_method_evidence(output,raw,protocol,protocol_path,status,slots,
        output/'replay_input_freeze.json',gt_manifest,gt_authority_spec_path,method_spec_path)
    policy={'schema_version':'raw39_supplemental_primary_contract_v1','purpose':'supplemental_validation_only',
        'replace_paper_primary_results':False,'input_root_from_output_root':os.path.relpath(raw,output),
        'observations_root_from_output_root':os.path.relpath(observations,output),
        'protocol_path_from_output_root':os.path.relpath(protocol_path,output),'protocol_sha256':sha(protocol_path),
        'ground_truth_root_from_output_root':os.path.relpath(gt_root,output),
        'ground_truth_manifest_from_output_root':os.path.relpath(gt_manifest,output),'ground_truth_manifest_sha256':sha(gt_manifest),
        'ground_truth_authority':'verified original bag-derived raw_state_index GT rows, not optional recorder sidecar',
        'ground_truth_authority_audit':{'path_from_output_root':os.path.relpath(gt_authority_spec_path,output),'sha256':sha(gt_authority_spec_path)},
        'input_freeze_sha256':sha(output/'replay_input_freeze.json'),'workbook_sha256':status['workbook_sha256'],
        'source_run_binding_id':method_evidence['run_binding_id'],'method_evidence_artifacts':method_evidence['artifacts'],
        'algorithm_sha256':algorithm_hashes(),'dependencies':core._analysis_dependencies(),
        'development_benchmark_only':development_only,
        'audited_method_specification':{'path_from_output_root':os.path.relpath(method_spec_path,output),'sha256':sha(method_spec_path),
            'original_inspection_hashes_are_historical':True,'old_paper_execution_provenance_verified':False},
        'fixed_reporting_definitions':{'common_yaw_error':'(wrapped_left_error+wrapped_right_error)/2',
            'differential_yaw_error':'wrapped_left_error-wrapped_right_error; no second wrap',
            'angle_errors':'shortest wrapped stage-minus-actual degrees',
            'quantiles':'linear interpolation at (n-1)*p',
            'finite_rmse_population':'finite results only; finite/planned denominators explicit',
            'availability_population':'all planned cases; failed calibration contributes zero availability',
            'target_attainment':'CONVERGED AND valid/detected>=0.99 AND finite case 3D RMSE<=target',
            'targets_m':[1.,2.,5.,10.], 'target_attainment_denominator':'all planned cases',
            'target_interpretation':'descriptive supplemental result only; not raw QC or operational success probability'},
        'reporting_code_binding':'immutable evaluation_reporting_admission.json before any V0 errors; scientific definitions fixed in this contract',
        'python_version':sys.version,'mc_identifiers':list(MC_IDS),'manuscript_mc20_identifiers':list(MC20_IDS),
        'methods':list(METHODS),'attitude_variants':list(VARIANTS),'calibration_pair_count':200,
        'calibration_pair_policy':'unique chronological time-stratified fixed-bin-center matching',
        'evaluation_pair_policy':'all synchronized both-detected science pairs; never V0 subsampling',
        'pixel_sigma_px':core.PIXEL_SIGMA_PX,'huber_f_scale':core.HUBER_F_SCALE,
        'camera_imu_sigma_deg':protocol['calibration_contract']['imu_prior']['main_sigma_deg'],
        'camera_rtk_sigma_enu_m':protocol['calibration_contract']['camera_centers']['sigma_xyz_m'],
        'drone_rtk_sigma_enu_m':protocol['reprocessing']['rtk_sigma_xyz_m'][1],
        'drone_rtk_hz':protocol['reprocessing']['rtk_sample_rate_hz'],
        'rtk_covariance_policy':'retain earlier-endpoint working covariance after linear interpolation; temporal covariance ignored',
        'initial_yaw_deg':{'G0':{'left':0.,'right':0.},'G1':{'left':0.,'right':0.}},
        'G1_actual_heading_not_double_injected':True,'optional_extensions_enabled':False,
        'M5_permutation_diagnostic':'not executed; original-paper provenance not certified',
        'M6_claim_scope':'nominal initialization and fixed G1 condition only; no capture-basin claim',
        'path_selection':'none; all planned calibration paths evaluated separately',
        'implementation_choice':{'selected':'narrow supplemental coordinator reusing numerical owners',
            'alternative':'extend legacy coordinator with profile branches',
            'reason':'legacy ALL_DATA path selection, GPS90/ideal/sensitivity and V0 subsampling are coupled; preserve their defaults and keep supplemental phases explicit'},
        'planned_calibration_case_count':18600,'planned_evaluation_case_count':18600,'mc20_subset_case_count':3720,
        'cases':planned_cases(slots),'created_utc_ns':time.time_ns()}
    policy['analysis_id']='raw39_supplemental_'+hashlib.sha256(json.dumps({k:v for k,v in policy.items() if k!='created_utc_ns'},sort_keys=True).encode()).hexdigest()[:12]
    write(contract_path,policy)
    write(contract_path.with_name(contract_path.stem+'_method_binding.json'),{
        'schema_version':'raw39_supplemental_method_binding_v1','analysis_id':policy['analysis_id'],
        'method_specification_sha256':sha(method_spec_path),'ground_truth_authority_audit_sha256':sha(gt_authority_spec_path),'analysis_contract_sha256':sha(contract_path),
        'effective_algorithm_sha256':policy['algorithm_sha256'],'effective_dependencies':policy['dependencies'],
        'purpose':'supplemental_validation_only','old_paper_execution_provenance_verified':False})
    print(json.dumps({'status':'SCIENTIFIC_CONTRACT_FROZEN','analysis_id':policy['analysis_id'],'cases':len(policy['cases']),'contract_sha256':sha(contract_path)}),flush=True)
    return policy

def context(args, *, fresh=False):
    raw=args.input_root.resolve();output=args.output_root.resolve();observations=args.observations_root.resolve()
    require_separate_output(raw,output)
    contract_path=args.analysis_contract_json.resolve()
    if not contract_path.is_relative_to(output):raise ValueError('analysis contract escapes owned output root')
    contract=read(contract_path)
    development=bool(contract.get('development_benchmark_only'))
    if development and args.stage!='benchmark':raise ValueError('development benchmark contract cannot execute formal analysis')
    if contract.get('schema_version')!='raw39_supplemental_primary_contract_v1' or contract.get('purpose')!='supplemental_validation_only':raise ValueError('unsupported scientific contract')
    if contract['algorithm_sha256']!=algorithm_hashes() or contract['dependencies']!=core._analysis_dependencies():raise ValueError('algorithm or numerical dependencies changed after freeze')
    method_path=(output/contract['audited_method_specification']['path_from_output_root']).resolve()
    if not method_path.is_relative_to(output) or sha(method_path)!=contract['audited_method_specification']['sha256']:raise ValueError('audited methods changed')
    binding=read(contract_path.with_name(contract_path.stem+'_method_binding.json'))
    if binding.get('analysis_contract_sha256')!=sha(contract_path) or binding.get('analysis_id')!=contract['analysis_id'] or binding.get('method_specification_sha256')!=sha(method_path):raise ValueError('method binding changed')
    if contract['mc_identifiers']!=list(MC_IDS) or contract['manuscript_mc20_identifiers']!=list(MC20_IDS):raise ValueError('MC identifiers changed')
    if (output/contract['input_root_from_output_root']).resolve()!=raw or (output/contract['observations_root_from_output_root']).resolve()!=observations:raise ValueError('source root differs from contract')
    protocol_path=(output/contract['protocol_path_from_output_root']).resolve()
    if sha(protocol_path)!=contract['protocol_sha256']:raise ValueError('parent specification changed')
    audit_path=(output/contract['ground_truth_authority_audit']['path_from_output_root']).resolve()
    if not audit_path.is_relative_to(output) or sha(audit_path)!=contract['ground_truth_authority_audit']['sha256']:raise ValueError('GT authority method supplement changed')
    gt_manifest=(output/contract['ground_truth_manifest_from_output_root']).resolve()
    if not gt_manifest.is_relative_to(output) or sha(gt_manifest)!=contract['ground_truth_manifest_sha256']:raise ValueError('authoritative GT view manifest changed')
    verify_method_evidence(output,contract)
    source_freeze=read(output/'replay_input_freeze.json')
    if sha(output/'replay_input_freeze.json')!=contract['input_freeze_sha256'] or sha(raw/'run_status.json')!=source_freeze['source_campaign_status_sha256']:raise ValueError('raw input freeze changed')
    _,slots=raw_source_slots(raw,fresh_qc=fresh)
    if planned_cases(slots)!=contract['cases']:raise ValueError('planned case identities changed')
    protocol=explicit_raw_protocol(raw,protocol_path)
    return raw,output,observations,contract,slots,protocol,protocol_path

def roots_for(analysis,observations,protocol,ground_truth):
    return {'camera':analysis/'generated_inputs/camera','drone_rtk':analysis/'generated_inputs/drone_rtk',
            'observations':observations,'protocol':protocol,'ground_truth':ground_truth}

def fit_task(task):
    raw,slot,trial,slots,protocol,analysis,roots,contract_sha=task
    yaw='Y0' if slot['rig_group']=='G0' else 'G1_PRIMARY_ZERO'
    directory=core._analysis_case_dir(analysis,slot,trial,yaw,core.MATCHED_DATA)
    directory.mkdir(parents=True,exist_ok=True)
    write(directory/'supplemental_case_admission.json',{'analysis_contract_sha256':contract_sha,
        'run_id':slot['run_id'],'attempt_id':slot['attempts'][-1]['attempt_id'],'trial_index':trial,
        'observation_replay_admission_sha256':sha(observation_directory(raw,slot,roots['observations'])/'replay_admission.json'),
        'source_attempt_checksums_sha256':sha(raw/slot['attempts'][-1]['recording_path']/'checksums.sha256')})
    input_cache={}
    admitted_input=core._calibration_input(raw,slot,trial,input_cache,roots)
    print("CALIBRATION_INPUT_CENSUS",slot["run_id"],trial,
        {"detected_science_pairs":admitted_input["detected_pair_count_before_rtk"],
         "rtk_aligned_pairs":len(admitted_input["pairs"]),"pairs_without_rtk":admitted_input["pair_count_without_rtk"]},flush=True)
    bundle,results=core._calibrate_scope(raw,slot,trial,yaw,{'left':0.,'right':0.},core.MATCHED_DATA,
        protocol,slots,input_cache,analysis,roots,include_ideal=False)
    if {(row['method'],row['attitude_variant']) for row in results}!={(method,variant) for method in METHODS for variant in VARIANTS}:
        raise ValueError('primary calibration result census changed')
    return {'run_id':slot['run_id'],'trial_index':trial,'yaw_case':yaw,'data_scope':core.MATCHED_DATA,
        'case_directory':str(directory.relative_to(analysis)),'planned_case_count':6,'result_count':len(results),
        'actual_fit_attempted_count':bundle['solver_fit_attempted_count'],
        'optimizer_record_completed_count':sum(bool(row['optimizer_record_completed']) for row in results),
        'converged_count':sum(row['convergence_status']=='CONVERGED' for row in results),
        'calibration_results_sha256':sha(directory/'calibration_results.json'),
        'convergence_counts':dict(Counter(row['convergence_status'] for row in results))}

def calibrate(args,benchmark=False):
    raw,output,observations,contract,slots,protocol,protocol_path=context(args,fresh=not benchmark)
    if benchmark:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*',args.benchmark_id):raise ValueError('invalid benchmark namespace')
        analysis=output/'development_benchmarks'/args.benchmark_id
    else:analysis=output/'primary'
    analysis.mkdir(parents=True,exist_ok=True)
    roots=roots_for(analysis,observations,protocol_path,(output/contract['ground_truth_root_from_output_root']).resolve())
    selected=[row for row in slots if row['path_id']!='V0']
    trials=[0] if benchmark else MC_IDS
    if benchmark:selected=[next(row for row in selected if row['run_id']=='G0-P0-R01')]
    observed=[]
    for slot in (selected if benchmark else slots):
        directory=observation_directory(raw,slot,observations)
        observed.append({'run_id':slot['run_id'],'attempt_id':slot['attempts'][-1]['attempt_id'],'replay_admission_sha256':sha(directory/'replay_admission.json')})
    write(analysis/'calibration_input_admission.json',{'analysis_contract_sha256':sha(args.analysis_contract_json),
        'purpose':'DEVELOPMENT_BENCHMARK_NOT_PRIMARY' if benchmark else 'PRIMARY_MC100',
        'derived_observations':observed,'source_status_sha256':sha(raw/'run_status.json'),
        'v0_position_errors_read':False})
    compact=minimal_slots(slots);compact_by_id={row['run_id']:row for row in compact}
    def tasks():
        for trial in trials:
            generate_sensors(raw,trial,output_root=roots['camera'],protocol_path=protocol_path)
            for slot in selected:
                yield (slot['run_id'],trial),(raw,compact_by_id[slot['run_id']],trial,compact,protocol,analysis,roots,sha(args.analysis_contract_json))
    batches=[];started=time.monotonic()
    with closing(ordered_task_results(fit_task,tasks(),workers=1 if benchmark else args.workers)) as completed:
        for batch in completed:
            batches.append(batch);print('CALIBRATION_COMPLETE',len(batches),batch['run_id'],batch['trial_index'],batch['convergence_counts'],flush=True)
    expected=6 if benchmark else 18600
    if sum(batch['result_count'] for batch in batches)!=expected:raise ValueError('planned result cases missing')
    attempted=sum(batch['actual_fit_attempted_count'] for batch in batches)
    converged=sum(batch['converged_count'] for batch in batches)
    optimizer_completed=sum(batch['optimizer_record_completed_count'] for batch in batches)
    if benchmark:
        write(analysis/'benchmark_result.json',{'purpose':'DEVELOPMENT_BENCHMARK_NOT_PRIMARY','planned_case_count':6,'actual_fit_attempted_count':attempted,
            'converged_count':converged,'optimizer_record_completed_count':optimizer_completed,'status':'FIT_EXECUTION_MEASURED' if attempted==6 else 'NO_COMPLETE_FIT_EXECUTION_BENCHMARK',
            'elapsed_s':time.monotonic()-started,'v0_errors_evaluated':False,'formal_result_reuse':False,'batches':batches})
        if attempted!=6:raise RuntimeError('benchmark did not execute all six numerical fit attempts')
        return
    # Reject any input/code drift before committing the result freeze.
    if algorithm_hashes()!=contract["algorithm_sha256"] or sha(raw/"run_status.json")!=read(output/"replay_input_freeze.json")["source_campaign_status_sha256"]:
        raise ValueError("source or algorithm changed during calibration")
    for record in observed:
        slot=next(row for row in slots if row["run_id"]==record["run_id"])
        directory=observation_directory(raw,slot,observations)
        for name,digest in read(directory/"replay_admission.json")["output_sha256"].items():
            if sha(directory/name)!=digest:raise ValueError("observations changed during calibration")
    # No V0 position metric has been opened at this boundary.
    checksums={str(path.relative_to(analysis)):sha(path) for path in sorted((analysis/'derived').rglob('calibration_checksums.json'))}
    write(analysis/'calibration_freeze_manifest.json',checksums)
    write(analysis/'calibration_run_index.json',{'batches':batches,'calibration_result_count':18600,'actual_fit_attempted_count':attempted,'converged_count':converged,'optimizer_record_completed_count':optimizer_completed})
    write(analysis/'analysis_freeze.json',{'schema_version':'raw39_primary_calibration_freeze_v1','status':'FROZEN_BEFORE_V0_POSITION_EVALUATION',
        'analysis_id':contract['analysis_id'],'analysis_contract_sha256':sha(args.analysis_contract_json),
        'calibration_input_admission_sha256':sha(analysis/'calibration_input_admission.json'),
        'calibration_freeze_manifest_sha256':sha(analysis/'calibration_freeze_manifest.json'),
        'algorithm_sha256':algorithm_hashes(),'calibration_result_count':18600,
        'actual_fit_attempted_count':attempted,'converged_count':converged,'optimizer_record_completed_count':optimizer_completed,'v0_position_error_read_before_freeze':False})

def evaluate(args):
    raw,output,observations,contract,slots,protocol,protocol_path=context(args,fresh=True)
    analysis=output/'primary';freeze=read(analysis/'analysis_freeze.json')
    if freeze.get('status')!='FROZEN_BEFORE_V0_POSITION_EVALUATION' or freeze['analysis_contract_sha256']!=sha(args.analysis_contract_json) or freeze['algorithm_sha256']!=algorithm_hashes():raise ValueError('calibration freeze missing or changed')
    if sha(analysis/'calibration_freeze_manifest.json')!=freeze['calibration_freeze_manifest_sha256']:raise ValueError('calibration manifest changed')
    for name,digest in read(analysis/'calibration_freeze_manifest.json').items():
        if sha(analysis/name)!=digest:raise ValueError('calibration result checksum changed')
        directory=(analysis/name).parent
        for local,expected in read(analysis/name).items():
            if sha(directory/local)!=expected:raise ValueError('frozen calibration result changed')
    admission=read(analysis/'calibration_input_admission.json')
    if sha(analysis/'calibration_input_admission.json')!=freeze['calibration_input_admission_sha256']:raise ValueError('calibration input admission changed')
    by_id={row['run_id']:row for row in slots}
    for record in admission['derived_observations']:
        directory=observation_directory(raw,by_id[record['run_id']],observations)
        if sha(directory/'replay_admission.json')!=record['replay_admission_sha256']:raise ValueError('observations changed after calibration')
    from campaigns.stereo_v1_1 import raw39_primary_report
    reporting_sources=raw39_primary_report.reporting_source_manifest()
    if 'campaigns/stereo_v1_1/raw39_primary_report.py' not in reporting_sources:raise ValueError('reporter source identity missing')
    for name,digest in reporting_sources.items():
        path=(SIM_ROOT/name).resolve()
        if not path.is_relative_to(SIM_ROOT) or sha(path)!=digest:raise ValueError('reporting source identity changed')
    write(analysis/'evaluation_reporting_admission.json',{'analysis_contract_sha256':sha(args.analysis_contract_json),
        'analysis_freeze_sha256':sha(analysis/'analysis_freeze.json'),'reporting_source_sha256':reporting_sources,
        'fixed_reporting_definitions':contract['fixed_reporting_definitions'],'v0_position_errors_read_before_reporting_admission':False})
    write(analysis/'evaluation_admission.json',{'status':'PRE_V0_IDENTITY_CHECK_PASSED','analysis_freeze_sha256':sha(analysis/'analysis_freeze.json'),'v0_position_errors_read_before_admission':False})
    batches=read(analysis/'calibration_run_index.json')['batches'];roots=roots_for(analysis,observations,protocol_path,(output/contract['ground_truth_root_from_output_root']).resolve());cache={};count=0
    for index,batch in enumerate(batches,1):
        payload=core._evaluate_calibration_batch(raw,slots,batch,cache,protocol,analysis,roots,
            evaluation_scope='all_science',include_reference_controls=False)
        if len(payload['results'])!=6:raise ValueError('primary evaluation result census changed')
        count+=len(payload['results']);print('V0_EVALUATION_COMPLETE',index,len(batches),batch['run_id'],batch['trial_index'],flush=True)
    if count!=18600:raise ValueError('planned evaluations missing')
    write(analysis/'evaluation_complete.json',{'analysis_id':contract['analysis_id'],'evaluation_case_count':count,'v0_recalibration_performed':False,'analysis_freeze_sha256':sha(analysis/'analysis_freeze.json')})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ('input-root','output-root','observations-root','analysis-contract-json'):parser.add_argument('--'+flag,type=Path,required=True)
    parser.add_argument('--protocol-path',type=Path)
    parser.add_argument('--method-spec-json',type=Path)
    parser.add_argument('--gt-authority-spec-json',type=Path)
    parser.add_argument('--development-benchmark-contract',action='store_true')
    parser.add_argument('--stage',choices=('freeze','benchmark','calibrate','evaluate','report'),required=True)
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--benchmark-id',default='gt_authority_v2')
    args=parser.parse_args()
    if args.workers<1:parser.error('workers must be positive')
    if args.stage=='freeze':
        if args.protocol_path is None:parser.error('freeze requires --protocol-path')
        if args.method_spec_json is None:parser.error('freeze requires --method-spec-json')
        freeze_contract(args.input_root.resolve(),args.output_root.resolve(),args.observations_root.resolve(),args.protocol_path.resolve(),args.analysis_contract_json,args.method_spec_json,args.development_benchmark_contract,args.gt_authority_spec_json)
    else:
        with analysis_output_lock(args.output_root):
            if args.stage in ('calibrate','benchmark'):calibrate(args,args.stage=='benchmark')
            elif args.stage=='evaluate':evaluate(args)
            else:
                from campaigns.stereo_v1_1.raw39_primary_report import report
                report(args.output_root/'primary',args.analysis_contract_json)
    return 0
if __name__=='__main__':raise SystemExit(main())
