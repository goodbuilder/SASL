const fs = require('node:fs');
const assert = require('node:assert/strict');
const path = require('node:path');
const root = process.argv[2];
const g = require(path.join(root, 'lesson.js'));
const data = JSON.parse(fs.readFileSync(path.join(root, 'evidence.json'), 'utf8'));
const near = (a,b) => Math.abs(a-b) < 1e-9 + Math.abs(b)*1e-10;
const vector = (a,b) => a.every((x,i) => near(x,b[i]));
for (const record of data.cases) {
  const actual = g.calculate(record.inputs);
  if (record.kernel_only) {
    assert(vector(actual.point,record.kernel_only.point_left_rdf_m),record.case);
    assert.equal(actual.publicPoint,null);
    assert.equal(actual.publicFrameStatus,'undefined_axes');
  } else if (record.program === null) {
    assert.equal(actual.point,null,record.case);
    assert.equal(actual.status,record.reason,record.case);
  } else {
    const expected = record.program;
    assert(vector(actual.point,expected.point_left_rdf_m),record.case+' RDF');
    assert(vector(actual.publicPoint,expected.point_baseline_center_frd_m),record.case+' public');
    assert(vector(actual.qL,expected.qL_left_rdf_m),record.case+' QL');
    assert(vector(actual.qR,expected.qR_left_rdf_m),record.case+' QR');
    for (const [key,target] of [['gap','gap_m'],['range','range_m'],['s','s_m'],['t','t_m']]) assert(near(actual[key],expected[target]),record.case+' '+key);
  }
  assert(vector(actual.a,record.left_unit_ray),record.case+' a');
  assert(vector(actual.rightLocal,record.right_local_unit_ray),record.case+' right local');
}
const input=g.inputsFromObservation(g.synthetic());
assert.deepEqual(Object.keys(input).sort(),['C','R','leftK','leftPixel','rightK','rightPixel'].sort());
assert(!('truth' in input));
assert(!('truth' in g.calculate(input)));
let sweep=0, maximumError=0;
for (const preset of ['basic','spatial']) for (let turn=0;turn<=25;turn++) for (let roll=-15;roll<=15;roll++) for (let noise=-6;noise<=6;noise++) {
  const observation=g.synthetic({preset,turn,roll,noise});
  const result=g.calculate(g.inputsFromObservation(observation));
  assert(observation.visible);
  assert.equal(result.status,'forward');
  assert(result.point.every(Number.isFinite));
  if (noise===0) maximumError=Math.max(maximumError,g.V.norm(g.V.sub(result.point,g.TRUTH)));
  sweep++;
}
assert(maximumError<1e-10);
const az=25*Math.PI/180,el=-35*Math.PI/180;
const e1=[Math.cos(az),0,Math.sin(az)],e2=[-Math.sin(az)*Math.sin(el),Math.cos(el),Math.cos(az)*Math.sin(el)];
assert(near(g.V.dot(e1,e2),0) && near(g.V.norm(e1),1) && near(g.V.norm(e2),1));
console.log(JSON.stringify({actual_python_cases_compared:data.case_count,ui_grid_cases:sweep,maximum_no_noise_error_m:maximumError,truth_is_not_a_reconstruction_input:true,orthographic_basis_checked:true,passed:true}));
