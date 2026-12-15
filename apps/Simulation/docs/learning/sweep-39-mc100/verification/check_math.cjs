const fs = require("fs");
const path = require("path");
const assert = require("assert/strict");
const {stereoExample} = require("../lesson-math.js");
const data = JSON.parse(fs.readFileSync(path.join(__dirname,"../example-evidence.json"),"utf8"));
const rows = [];
for (const known of data.interactive_crosscheck) {
  const out = stereoExample(known.north_m, data);
  const errors = [Math.abs(out.left-known.left_u_px), Math.abs(out.right-known.right_u_px),
    Math.abs(out.disparity-known.disparity_px),
    Math.abs(out.recoveredNorth-known.program_point_world_enu_m[1]),
    Math.abs(out.up-known.program_point_world_enu_m[2])];
  assert.ok(Math.max(...errors) < 1e-7);
  rows.push({north_m:known.north_m,maximum_difference:Math.max(...errors)});
}
assert.throws(()=>stereoExample(299,data),RangeError);
assert.throws(()=>stereoExample(NaN,data),RangeError);
assert.ok(stereoExample(600,data).disparity < stereoExample(300,data).disparity);
const receipt={status:"PASS",scope:"browser calculation vs seven real frozen-code outputs; input bounds and distance/disparity direction",rows};
fs.writeFileSync(path.join(__dirname,"math-check.json"),JSON.stringify(receipt,null,2)+"\n");
process.stdout.write(JSON.stringify(receipt)+"\n");
