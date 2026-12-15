const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),T=require(path.join(root,'math-lesson.js')),M=require(path.join(root,'simulation-model.js'));
const d=T.referenceCases(),checks=[];
const near=(a,b)=>Math.abs(a-b)<1e-10+Math.abs(b)*1e-10;
const vec=(a,b)=>a.every((v,i)=>near(v,b[i]));
const check=(n,v)=>{assert(v,n);checks.push(n);};
check('depth ambiguity: same pixel at scaled positions',vec(M.project([1,2,10],M.camera(M.defaultConfig().left)).pixel,M.project([2,4,20],M.camera(M.defaultConfig().left)).pixel));
check('known base point',vec(d.base.pointWorld,[1,2,10]));
check('side lengths',near(d.base.inverse.s,Math.sqrt(105))&&near(d.base.inverse.t,Math.sqrt(105)));
check('unfolded triangle height is not forward Z',near(d.triangle.h,Math.sqrt(104))&&!near(d.triangle.h,10));
const beta=Math.acos(1/Math.sqrt(105));
check('sine rule matches ray parameter',near(2*Math.sin(beta)/Math.sin(d.triangle.gamma*Math.PI/180),Math.sqrt(105)));
check('angles sum to pi',near(2*beta+d.triangle.gamma*Math.PI/180,Math.PI));
check('dot product k',near(d.base.inverse.k,103/105));
check('cross-square determinant',near(d.base.inverse.denominator,416/11025));
for(const [name,sample]of [['base',d.base],['skew',d.skew],['scale',d.scale]]){
 const r=sample.inverse,residual=M.V.sub(r.qL,r.qR);
 check(name+' normal equation row1',near(r.s-r.k*r.t,-r.hL));
 check(name+' normal equation row2',near(-r.k*r.s+r.t,r.hR));
 check(name+' minimum residual perpendicular a',Math.abs(M.V.dot(r.a,residual))<1e-10);
 check(name+' minimum residual perpendicular b',Math.abs(M.V.dot(r.b,residual))<1e-10);
 check(name+' midpoint',vec(r.point,M.V.scale(M.V.add(r.qL,r.qR),.5)));
}
check('pixel-noise worked midpoint',vec(d.skew.pointWorld,[1.0007821965920773,2.0368399257680108,9.984662811920067]));
check('pixel-noise worked gap',near(d.skew.gap,.07832544434585116));
check('3 percent baseline scale is wrong despite zero gap',vec(d.scale.pointWorld,[1.03,2.06,10.3])&&d.scale.gap<1e-12&&near(d.scale.error,.03*Math.sqrt(105)));
const report={passed:true,checks:checks.length,names:checks,triangle:d.triangle,base:{P:d.base.pointWorld,s:d.base.inverse.s,t:d.base.inverse.t,k:d.base.inverse.k,delta:d.base.inverse.denominator},skew:{P:d.skew.pointWorld,gap:d.skew.gap,error:d.skew.error},scale:{P:d.scale.pointWorld,gap:d.scale.gap,error:d.scale.error},scope:'Arithmetic/geometry verification of the lesson, not reader understanding or field accuracy.'};
fs.writeFileSync(path.join(root,'qa/math-model-report.json'),JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({passed:true,checks:checks.length,scale_error_m:d.scale.error}));
