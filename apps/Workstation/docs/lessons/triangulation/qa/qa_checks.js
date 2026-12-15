(function () {
  const parameters=new URLSearchParams(location.search);
  const caseName=parameters.get('case')||'unrectified-desktop';
  const anchor=parameters.get('anchor')||'start';
  const scenario=parameters.get('scenario')||'basic';
  const report={case:caseName,title:document.title,url:location.href,width:innerWidth,height:innerHeight,checks:[],failures:[]};
  const check=(name,ok,details)=>{report.checks.push({name,ok:Boolean(ok),details});if(!ok)report.failures.push(name);};
  const near=(a,b)=>Math.abs(a-b)<1e-8+Math.abs(b)*1e-9;
  const vector=(a,b)=>a.every((v,i)=>near(v,b[i]));
  const $=(id)=>document.getElementById(id);
  try {
    const g=window.GeneralTriangulation;
    check('unrectified Korean lesson initialized',document.documentElement.lang==='ko'&&document.title.includes('영상 정렬 없이')&&g&&!$('lab').hidden);
    for(const record of EVIDENCE.cases) {
      const r=g.calculate(record.inputs);
      if(record.kernel_only) check('real kernel RDF with public-frame failure: '+record.case,vector(r.point,record.kernel_only.point_left_rdf_m)&&r.publicPoint===null);
      else if(!record.program) check('real undefined case: '+record.case,r.point===null&&r.status===record.reason);
      else check('real Python comparison: '+record.case,vector(r.point,record.program.point_left_rdf_m)&&vector(r.publicPoint,record.program.point_baseline_center_frd_m)&&near(r.gap,record.program.gap_m)&&near(r.range,record.program.range_m)&&vector(r.qL,record.program.qL_left_rdf_m)&&vector(r.qR,record.program.qR_left_rdf_m));
    }
    check('truth is excluded from reconstruction input',!('truth' in g.inputsFromObservation(g.synthetic()))&&Object.keys(g.inputsFromObservation(g.synthetic())).length===6);
    const set=(id,value)=>{const e=$(id);e.value=String(value);e.dispatchEvent(new Event('input',{bubbles:true}));};
    const reset=()=>$('reset').click();
    const point=()=>JSON.parse($('lab').dataset.point);
    reset();
    check('default reconstructs [1,2,10]',vector(point(),[1,2,10])&&$('point-value').textContent.includes('10.000'));
    check('default raw input pixels are nonrectified',$('left-pixel').textContent.includes('410.00')&&$('left-pixel').textContent.includes('420.00')&&$('right-pixel').textContent.includes('580.00')&&$('right-pixel').textContent.includes('340.00'));
    const firstPixel=$('right-pixel').textContent;
    set('turn',25);
    check('camera turn changes raw pixels while preserving P',$('right-pixel').textContent!==firstPixel&&vector(point(),[1,2,10]));
    set('roll',15);
    check('camera roll still preserves P',vector(point(),[1,2,10]));
    const input=g.inputsFromObservation(g.synthetic({preset:'basic',turn:25,roll:15,noise:0}));
    check('displayed matrix follows the same input',[...document.querySelectorAll('[data-r-cell]')].every(cell=>{const [i,j]=cell.dataset.rCell.split(',').map(Number);return Math.abs(Number(cell.textContent)-input.R[i][j])<0.000051;}));
    reset();set('noise',4);
    check('4px error produces real closest-point gap',near(Number($('lab').dataset.gap),0.07832544434585116));
    check('4px error midpoint matches Python',vector(point(),[1.0007821965920773,2.0368399257680108,9.984662811920067]));
    check('skew endpoints and concept are explicit',$('closest-left').textContent!==$('closest-right').textContent&&$('closeup').textContent.includes('0.07833')&&$('lab-state').textContent.includes('엇갈'));
    reset();set('preset','spatial');
    check('height-depth-pose preset reconstructs same RDF point',vector(point(),[1,2,10]));
    check('public frame genuinely changes in spatial pose',$('public-point').textContent.includes('9.764')&&$('camera-origin').textContent.includes('-1.000'));
    const beforeView=$('lab').dataset.point;
    for(const view of ['top','side','space']) {
      document.querySelector('[data-view="'+view+'"]').click();
      check('view '+view+' preserves computation',$('lab').dataset.point===beforeView&&document.querySelector('[data-view="'+view+'"]').getAttribute('aria-pressed')==='true');
    }
    set('turn',25);set('roll',15);set('noise',6);set('preset','parallel');
    check('parallel rays retain no fabricated position',$('lab').dataset.status==='rank_deficient'&&$('lab').dataset.point===''&&$('point-value').textContent==='유한 위치 없음'&&$('gap-value').textContent==='—');
    check('disabled sliders and displayed values agree',['turn','roll','noise'].every(id=>$(id).disabled&&Number($(id).value)===0&&$(id).getAttribute('aria-valuetext').startsWith('0')));
    check('parallel SVG coordinates are finite',!/NaN|Infinity/.test($('geometry').outerHTML));
    document.querySelector('[data-view="side"]').click();reset();
    check('reset restores every physical input and view',$('preset').value==='basic'&&['turn','roll','noise'].every(id=>!$(id).disabled&&$(id).value==='0')&&document.querySelector('[data-view="space"]').getAttribute('aria-pressed')==='true');
    const details=[...document.querySelectorAll('details')];
    for(const [i,d] of details.entries()){d.querySelector('summary').click();check('disclosure opens '+i,d.open&&d.querySelector('.detail-content').getBoundingClientRect().height>0);}
    const equations=[...document.querySelectorAll('math')];
    check('all MathML equations render',equations.length>=17&&equations.every(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>10));
    check('MathML fractions stack numerator and denominator',[...document.querySelectorAll('mfrac')].every(f=>f.children.length===2&&f.children[0].getBoundingClientRect().bottom<=f.children[1].getBoundingClientRect().top+2));
    const overflow=[...document.querySelectorAll('.equation')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.trim().replace(/\s+/g,' ').slice(0,120));
    report.scrollable_equations=overflow;
    check('equations fit without horizontal scrolling',overflow.length===0,overflow);
    details.forEach(d=>d.open=false);
    check('disclosures close',details.every(d=>!d.open));
    check('all local navigation destinations exist',[...document.querySelectorAll('a[href^="#"]')].every(a=>document.getElementById(a.hash.slice(1))));
    check('sliders have labels, units and native keyboard focus',[...document.querySelectorAll('input[type=range]')].every(e=>document.querySelector('label[for="'+e.id+'"]')&&e.tabIndex>=0&&e.getAttribute('aria-valuetext')));
    reset();
    if(scenario==='skew')set('noise',4);
    else if(scenario==='spatial'){set('preset','spatial');set('roll',10);}
    else if(scenario==='parallel')set('preset','parallel');
    if(caseName.includes('details')) document.getElementById(anchor).querySelectorAll('details').forEach(d=>d.open=true);
    const clipped=[];
    for(const svg of document.querySelectorAll('svg[id]')) {
      const w=svg.viewBox.baseVal.width,h=svg.viewBox.baseVal.height;
      for(const e of svg.querySelectorAll('text')){const b=e.getBBox();if(b.x< -1||b.y< -1||b.x+b.width>w+1||b.y+b.height>h+1)clipped.push({svg:svg.id,text:e.textContent,bounds:[b.x,b.y,b.width,b.height],view:[w,h]});}
    }
    report.clipped_svg_labels=clipped;
    check('SVG text stays inside its drawing area',clipped.length===0,clipped);
    check('no whole-page horizontal overflow',document.documentElement.scrollWidth<=innerWidth+1,{scrollWidth:document.documentElement.scrollWidth});
    report.scenario=scenario;report.current_point=$('point-value').textContent;report.current_gap=$('gap-value').textContent;report.mathml_count=equations.length;
    report.current_geometry_labels=[...$('geometry').querySelectorAll('text')].map(e=>e.textContent);
  } catch(error){report.failures.push(String(error.stack||error));}
  report.passed=report.failures.length===0;
  const xhr=new XMLHttpRequest();xhr.open('POST','/__report__',false);xhr.setRequestHeader('Content-Type','application/json');xhr.send(JSON.stringify(report));
  if(anchor!=='start'){
    document.querySelector('.masthead').hidden=true;document.querySelector('.hero').hidden=true;document.querySelector('.contents').hidden=true;document.querySelector('.scope-note').hidden=true;
    for(const section of document.querySelectorAll('.lesson-section'))section.hidden=section.id!==anchor;
    document.querySelector('.evidence-section').hidden=true;document.querySelector('.footer').hidden=true;
    window.scrollTo(0,0);
  }
})();
