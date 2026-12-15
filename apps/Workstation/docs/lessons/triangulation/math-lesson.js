(function (global) {
  'use strict';
  const M = typeof module !== 'undefined' && module.exports ? require('./simulation-model.js') : global.TriangulationSimulatorModel;
  function referenceCases() {
    const config = M.defaultConfig(); config.target.motion = 'static';
    const base = M.simulate(config, 0, 0);
    const skew = M.simulate(config, 0, 0, { left: [410, 420], right: [580, 344] });
    const scaled = M.clone(config); scaled.errors.baselinePct = 3;
    return { base, skew, scale: M.simulate(scaled, 0, 0), triangle: { B: 2, h: Math.sqrt(104), s: Math.sqrt(105), t: Math.sqrt(105), gamma: Math.acos(103 / 105) * 180 / Math.PI } };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { referenceCases };
  if (typeof document === 'undefined' || !document.getElementById('math-principles')) return;
  const $ = id => document.getElementById(id), NS = 'http://www.w3.org/2000/svg';
  const node = (tag, attributes = {}, text) => { const e = document.createElementNS(NS, tag); Object.entries(attributes).forEach(([k,v])=>e.setAttribute(k,String(v))); if(text!==undefined)e.textContent=text;return e; };
  const line = (svg, a, b, attributes={}) => svg.append(node('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:'#4d7177','stroke-width':1.4,...attributes}));
  const text = (svg,x,y,value,attributes={}) => svg.append(node('text',{x,y,...attributes},value));
  const dot = (svg,p,color) => svg.append(node('circle',{cx:p[0],cy:p[1],r:4,fill:color,stroke:'#fff','stroke-width':1}));
  function frame(svg,height,title,description) {
    const width=Math.max(240,Math.round(svg.getBoundingClientRect().width));svg.replaceChildren();svg.setAttribute('viewBox',`0 0 ${width} ${height}`);svg.setAttribute('height',height);
    svg.append(node('title',{id:svg.id+'-title'},title),node('desc',{id:svg.id+'-desc'},description));return width;
  }
  function triangle() {
    const svg=$('math-triangle-figure'),height=400,width=frame(svg,height,'두 카메라와 표적이 만드는 실제 비율의 삼각형','기준선 2 m, 양쪽 시선 거리 sqrt105 m, 삼각형 평면의 높이 sqrt104 m, 표적 꼭짓점 각도 약11.201도. X-Z 투영이 아닙니다.');
    const scale=270/Math.sqrt(104),bottom=325,x=width/2,L=[x-scale,bottom],R=[x+scale,bottom],P=[x,bottom-270];
    line(svg,L,R,{stroke:'#8ea7a7'});line(svg,L,P,{stroke:'#3979c9','stroke-width':2});line(svg,R,P,{stroke:'#b56b30','stroke-width':2,'stroke-dasharray':'7 4'});line(svg,[x,bottom],P,{stroke:'#a1b7ad','stroke-dasharray':'3 5'});
    dot(svg,L,'#3979c9');dot(svg,R,'#b56b30');dot(svg,P,'#176c69');
    text(svg,x,P[1]-16,'P · [1, 2, 10] m',{'text-anchor':'middle'});
    text(svg,L[0]-7,bottom+23,'Cᴸ',{'text-anchor':'end',fill:'#3979c9'});text(svg,R[0]+7,bottom+23,'Cᴿ',{fill:'#b56b30'});
    text(svg,x-scale/2-14,(bottom+P[1])/2,'s = √105 m',{'text-anchor':'end'});text(svg,x+scale/2+14,(bottom+P[1])/2,'t = √105 m');
    text(svg,x+9,bottom-66,'h = √104 m');
    const radius=59,vectorR=[R[0]-P[0],R[1]-P[1]],vectorL=[L[0]-P[0],L[1]-P[1]],norm=Math.hypot(...vectorR);
    const a=[P[0]+vectorR[0]/norm*radius,P[1]+vectorR[1]/norm*radius],b=[P[0]+vectorL[0]/norm*radius,P[1]+vectorL[1]/norm*radius];
    svg.append(node('path',{d:`M ${a[0]} ${a[1]} A ${radius} ${radius} 0 0 1 ${b[0]} ${b[1]}`,fill:'none',stroke:'#176c69','stroke-width':1.2}));
    text(svg,x+19,P[1]+radius+20,'γ ≈ 11.201°');
    const betaRadius=22,betaStart=[R[0]-betaRadius,R[1]],betaEnd=[R[0]+(P[0]-R[0])/norm*betaRadius,R[1]+(P[1]-R[1])/norm*betaRadius];
    svg.append(node('path',{d:`M ${betaStart[0]} ${betaStart[1]} A ${betaRadius} ${betaRadius} 0 0 1 ${betaEnd[0]} ${betaEnd[1]}`,fill:'none',stroke:'#8b6b39','stroke-width':1.2}));
    text(svg,R[0]+8,R[1]-23,'β ≈ 84.400°');
    line(svg,[L[0],bottom+42],[R[0],bottom+42],{stroke:'#a1b7ad'});line(svg,[L[0],bottom+37],[L[0],bottom+47],{stroke:'#a1b7ad'});line(svg,[R[0],bottom+37],[R[0],bottom+47],{stroke:'#a1b7ad'});
    text(svg,x,bottom+65,'B = 2 m',{'text-anchor':'middle'});
    clampLabels(svg,width,height);
  }
  function unitPlane() {
    const svg=$('math-unit-plane'),height=260,width=frame(svg,height,'픽셀로부터 정규화 방향을 만드는 단면','가상 Z=1 평면에서 왼쪽 픽셀의 오른쪽 비율 X/Z=0.1. Y/Z=0.2는 이 X-Z 단면에서 생략. 실제 각도와 다른 확대율.');
    const C=[36,190],plane=width-57,Q=[plane,140],end=[C[0]+(plane-C[0])*1.13,190-50*1.13];
    line(svg,[C[0],C[1]],[width-13,C[1]],{stroke:'#b7c8bf'});line(svg,C,[C[0],69],{stroke:'#b7c8bf'});
    line(svg,[plane,61],[plane,216],{stroke:'#176c69','stroke-width':1.6});line(svg,C,end,{stroke:'#3979c9','stroke-width':2});
    line(svg,[plane,190],Q,{stroke:'#b56b30','stroke-width':2});dot(svg,C,'#3979c9');dot(svg,Q,'#176c69');
    text(svg,13,55,'X ↑');text(svg,width-13,212,'Z →',{'text-anchor':'end'});
    text(svg,C[0]-7,C[1]+36,'카메라 C');text(svg,plane,243,'가상 평면 Z=1',{'text-anchor':'middle'});
    text(svg,plane-9,127,'Z=1, X=0.1',{'text-anchor':'end'});text(svg,Math.max(48,plane-65),92,'rᴸ의 방향',{fill:'#3979c9'});
    clampLabels(svg,width,height);
  }
  function clampLabels(svg,width,height) {
    for(const e of svg.querySelectorAll('text')){const b=e.getBBox();let dx=0,dy=0;if(b.x<4)dx=4-b.x;else if(b.x+b.width>width-4)dx=width-4-b.x-b.width;if(b.y<3)dy=3-b.y;else if(b.y+b.height>height-3)dy=height-3-b.y-b.height;if(dx||dy)e.setAttribute('transform',`translate(${dx} ${dy})`);}
  }
  const fmt = (n,digits=6) => n===null||n===undefined||!Number.isFinite(n)?'—':n!==0&&(Math.abs(n)<1e-6||Math.abs(n)>=1e5)?n.toExponential(3):n.toFixed(digits);
  const vec = value => value?'['+value.map(n=>fmt(n)).join(', ')+']':'—';
  function update(sample) {
    if(!sample)return;const inverse=sample.inverse,input=sample.solverInput;
    const labels={forward:'전방 해 계산됨',signed_behind:'카메라 뒤로 연장된 해',missing_observation:'필요한 관측 부족',rank_deficient:'평행한 방향 · 유일한 위치 없음',zero_baseline:'기준선 0 · 깊이 복원 불가',undistortion_failed:'왜곡 역보정 실패'};
    $('math-live-status').textContent=`현재 관측 #${sample.observation.id} · sim t=${fmt(sample.observation.time,3)} s · ${labels[sample.status]||sample.status} · 표시값은 반올림합니다.`;
    $('math-live-pixels').textContent=input?vec(input.leftPixel)+' / '+vec(input.rightPixel):'—';
    $('math-live-directions').textContent=inverse?vec(inverse.a)+'\n'+vec(inverse.b):'—';
    const c=input?.C,delta=inverse?inverse.denominator??inverse.crossNorm*inverse.crossNorm:null;
    $('math-live-origins').textContent=c?vec(c)+' / '+vec(M.V.scale(c,-1)):'—';
    const angle=inverse?(inverse.angle??Math.atan2(inverse.crossNorm,inverse.k)*180/Math.PI):null;
    $('math-live-k-delta').textContent=inverse?`k=${fmt(inverse.k,9)} · γ=${fmt(angle,6)}° · Δ=${fmt(delta,9)}`:'—';
    $('math-live-projections').textContent=inverse?fmt(inverse.hL)+' / '+fmt(inverse.hR):'—';
    $('math-live-parameters').textContent=inverse?fmt(inverse.s)+' / '+fmt(inverse.t):'—';
    $('math-live-closest').textContent=inverse?.point?vec(inverse.qL)+'\n'+vec(inverse.qR):'—';
    $('math-live-points').textContent=inverse?.point?vec(inverse.point)+'\n'+vec(sample.pointWorld):'—';
    $('math-live-errors').textContent=fmt(sample.gap,9)+' / '+fmt(sample.error,9);
  }
  for(const button of document.querySelectorAll('[data-math-example]')) button.addEventListener('click',()=>{
    const sim=global.TriangulationSim;if(!sim)return;sim.selectPreset('basic');const config=sim.getState().config;config.target.motion='static';
    if(button.dataset.mathExample==='scale')config.errors.baselinePct=3;
    sim.setConfig(config);
    if(button.dataset.mathExample==='skew')sim.manualPixel('right',[580,344]);
    $('math-example-message').textContent=button.dataset.mathExample==='base'?'기본 정지 예제로 전환했습니다.':button.dataset.mathExample==='skew'?'기본 정지 예제로 전환한 뒤 오른쪽 v에 +4 px를 넣었습니다. 아래 현재 대입에서 Qᴸ, Qᴿ, gap을 비교하세요.':'기본 정지 예제로 전환한 뒤 그 예제의 복원 기준선만 +3% 적용했습니다. gap과 위치 오차를 비교하세요.';
  });
  triangle();unitPlane();
  const resize=new ResizeObserver(()=>{triangle();unitPlane();});resize.observe($('math-triangle-figure').parentElement);resize.observe($('math-unit-plane').parentElement);
  global.TriangulationMathLesson=Object.freeze({update,referenceCases});
})(typeof globalThis!=='undefined'?globalThis:this);
