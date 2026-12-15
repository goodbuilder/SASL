const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),M=require(path.join(root,'simulation-model.js')),C=require(path.join(root,'calibration-io.js'));
const reference=JSON.parse(fs.readFileSync(path.join(root,'calibration-reference.json'),'utf8'));
const near=(a,b)=>Math.abs(a-b)<1e-9+Math.abs(b)*1e-10;
const vec=(a,b)=>Array.isArray(a)&&a.every((v,i)=>near(v,b[i]));
const checks=[],outputs=[];
const check=(name,ok)=>{assert(ok,name);checks.push(name);};
for(const fixture of reference.cases){
  const p=fixture.restoration_input;
  const input={leftPixel:p.left_pixel,rightPixel:p.right_pixel,leftK:C.cameraInput(p.left_intrinsics,'L'),rightK:C.cameraInput(p.right_intrinsics,'R'),R:p.rotation_right_to_left,C:p.translation_right_in_left_m};
  const result=M.G.calculate(input);
  check(fixture.id+' Newton RDF',vec(result.point,fixture.derived.Newton_P_left_RDF_m));
  const cfg=M.defaultConfig();cfg.target.motion='static';cfg.target.position=fixture.truth.P_W_RDF_m.slice();
  for(const name of ['left','right']){
    const physical=fixture.physical_scene[name],K=C.cameraInput(physical.intrinsics,name);
    cfg[name]={position:physical.C_W_m.slice(),angles:C.anglesFromRotation(physical.R_W_from_camera),focal:K.fx,fy:K.fy,cx:K.cx,cy:K.cy,width:K.width,height:K.height,distortion:K.distortion};
    const projected=M.project(fixture.truth.P_W_RDF_m,M.camera(cfg[name]));
    check(fixture.id+' '+name+' distorted projection matches cv2',vec(projected.pixel,fixture.observations[name].pixel_uv_px));
  }
  cfg.calibration={leftK:input.leftK,rightK:input.rightK,R:input.R,C:input.C};
  const sample=M.simulate(M.validateConfig(cfg),0,0);
  check(fixture.id+' world result',vec(sample.pointWorld,fixture.derived.Newton_P_W_RDF_m));
  outputs.push({case:fixture.id,point_left_RDF_m:result.point,point_W_m:sample.pointWorld,gap_m:sample.gap,actual_OpenCV_default_P_W_m:fixture.derived.default_P_W_RDF_m,default_vs_Newton_difference_m:fixture.derived.default_minus_Newton_P_L2_m});
}
const base=M.defaultConfig(),current=C.currentCalibration(base);
for(const convention of ['opencv','right_in_left'])for(const units of ['m','mm']){
 const text=C.serialize(current,{convention,units}),p=C.parse(text,{convention,units},current);
 check(convention+' '+units+' current origin',vec(p.C,[2,0,0]));
 check(convention+' '+units+' physical application',vec(M.simulate(C.apply(base,p,'scene'),0,0).pointWorld,[1,2,10]));
}
const options={convention:'opencv',units:'m'},doc=JSON.parse(C.serialize(current,options));
doc.left.camera_matrix=[[1100,0,930],[0,900,500],[0,0,1]];doc.left.width=1920;doc.left.height=1080;
doc.right.camera_matrix=[[1000,0,940],[0,1050,530],[0,0,1]];doc.right.width=1920;doc.right.height=1080;
doc.left.distortion_coefficients=doc.right.distortion_coefficients=[-.03,.001,.0002,-.0003,0];
const parsed=C.parse(doc,options,current),wide=C.apply(base,parsed,'scene');
check('wide D5 physical scene still reconstructs truth',vec(M.simulate(wide,0,0).pointWorld,[1,2,10]));
check('width/height and anisotropic K are used',M.camera(wide.left).K.width===1920&&M.camera(wide.left).K.fx===1100&&M.camera(wide.left).K.fy===900);
assert.throws(()=>C.apply(base,parsed,'reconstruction'),/영상 크기/);checks.push('override resolution mismatch rejected');
const matching=JSON.parse(C.serialize(current,options));matching.left.camera_matrix[0][0]=1000;
const override=C.apply(base,C.parse(matching,options,current),'reconstruction');
check('override keeps physical scene and observed pixels',JSON.stringify(M.simulate(base,0,0).observation)===JSON.stringify(M.simulate(override,0,0).observation));
check('override actually changes inverse result',!vec(M.simulate(base,0,0).pointWorld,M.simulate(override,0,0).pointWorld));
const invalid=(name,change)=>{const x=M.clone(doc);change(x);assert.throws(()=>C.parse(x,options,current));checks.push(name);};
invalid('unsupported skew rejected',x=>x.left.camera_matrix[0][1]=.1);
invalid('bad K homogeneous row rejected',x=>x.left.camera_matrix[2][2]=2);
invalid('D8 is not truncated',x=>x.left.distortion_coefficients=Array(8).fill(0));
invalid('reflection matrix rejected',x=>x.R=[[-1,0,0],[0,1,0],[0,0,1]]);
invalid('nonrotation matrix rejected',x=>x.R=[[2,0,0],[0,1,0],[0,0,1]]);
invalid('ambiguous C and T rejected',x=>x.C=[1,0,0]);
invalid('noninteger resolution rejected',x=>x.left.width=1920.5);
for(const bad of [0,false,'']) {
 invalid('wrong D primary type '+JSON.stringify(bad),x=>x.left.distortion_coefficients=bad);
 invalid('wrong D alias cannot be ignored '+JSON.stringify(bad),x=>x.left.D=bad);
}
invalid('wrong K alias cannot be ignored',x=>x.left.K=false);
invalid('wrong primary K cannot be hidden by alias',x=>{x.left.K=x.left.camera_matrix;x.left.camera_matrix=false;});
const profile={left:doc.left,right:doc.right,extrinsics:{rotation_left_to_right:doc.R,translation_left_to_right_m:doc.T,frame_contract:'opencv_optical:RDF(right,down,forward); X_right = R_left_to_right * X_left + T_left_to_right_m'}};
check('actual Workstation profile schema loads',vec(C.parse(profile,options,current).C,current.C));
const mixed=M.clone(profile);mixed.R=doc.R;mixed.T=[-99,0,0];assert.throws(()=>C.parse(mixed,options,current),/동시에/);checks.push('profile plus direct pose rejected');
const wrongFrame=M.clone(profile);wrongFrame.extrinsics.frame_contract='opencv_optical:FRD(forward,right,down); X_right = R_left_to_right * X_left + T_left_to_right_m';assert.throws(()=>C.parse(wrongFrame,options,current),/좌표 계약/);checks.push('FRD cannot masquerade as optical RDF');
const extOnly={extrinsics:profile.extrinsics};check('standalone extrinsic profile retains current K',C.parse(extOnly,options,current).leftK.fx===current.leftK.fx);
const intOnly={left:doc.left,right:doc.right};check('intrinsics-only profile retains current relative pose',vec(C.parse(intOnly,options,current).C,current.C));
assert.throws(()=>C.parse({},options,current));checks.push('empty input is not a valid no-op calibration');
const d4=M.clone(doc);d4.left.distortion_coefficients=[.01,0,0,0];check('D4 pads k3 explicitly',C.parse(d4,options,current).leftK.distortion[4]===0);
for(const pitch of [-90,-45,0,45,90])for(const yaw of [-150,0,80])for(const roll of [-100,0,60]){
 const r=M.G.mm(M.G.mm(M.G.ry(yaw),M.G.rx(pitch)),M.G.rz(roll)),angles=C.anglesFromRotation(r),again=M.camera({position:[0,0,0],angles,focal:500}).A;
 check('Euler decomposition '+[yaw,pitch,roll],r.every((row,i)=>vec(row,again[i])));
}
const old=M.defaultConfig();for(const name of ['left','right'])for(const key of ['fy','cx','cy','width','height','distortion'])delete old[name][key];delete old.calibration;
const legacy=M.validateConfig(old);check('legacy focal-only config migrates explicitly',legacy.left.fy===legacy.left.focal&&legacy.left.cx===320&&legacy.left.width===640&&legacy.left.distortion.every(v=>v===0));
const snapshot=M.exportDocument({config:wide,time:0,index:2,manual:null,view:null}),readback=M.importDocument(JSON.stringify(snapshot));
check('full physical K/D JSON recovery reproduces pixels',JSON.stringify(M.simulate(wide,0,2).observation.samples)===JSON.stringify(M.simulate(readback.config,0,2).observation.samples));
const failed=M.defaultConfig();failed.target.motion='static';failed.calibration={...current,leftK:{...current.leftK,distortion:[-1,0,0,0,0]}};
// A manually selected extreme pixel forces a noninvertible local branch.
const failure=M.simulate(M.validateConfig(failed),0,0,{left:[639,479],right:[580,340]});
check('inverse failure is explicit, never a fabricated point',failure.status==='undistortion_failed'&&failure.pointWorld===null);
const report={passed:true,checks:checks.length,names:checks,cases:outputs,limits:'Synthetic K/D/R/T tests; Newton may differ from OpenCV default fixed 5 iterations; no field calibration validation.'};
fs.writeFileSync(path.join(root,'qa/calibration-model-report.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({passed:true,checks:checks.length,independent_cases:reference.case_count}));
