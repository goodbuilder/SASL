/* Artifact self-check executed in an isolated headless browser, not user UI. */
window.addEventListener("load",()=>{
  const checks=[];
  function check(name,ok){checks.push({name,pass:Boolean(ok)});if(!ok)throw new Error(name);}
  const banner=document.createElement("pre");
  banner.id="browser-qa-result";
  banner.style.cssText="white-space:pre-wrap;background:#eff8f2;color:#183a2b;padding:16px;margin:0;font:14px/1.5 monospace;border:2px solid #23826a;";
  document.body.prepend(banner);
  try{
    check("six illustrations loaded",Array.from(document.querySelectorAll("figure img")).length===6&&Array.from(document.querySelectorAll("figure img")).every(i=>i.complete&&i.naturalWidth>0));
    const input=document.getElementById("north-input"),out=document.getElementById("stereo-output");
    check("default 400m visible",out.textContent.includes("400 m"));
    const oldX=Number(document.getElementById("left-pixel").getAttribute("cx"));
    input.value="600";input.dispatchEvent(new Event("input",{bubbles:true}));
    check("range change updates numbers",out.textContent.includes("600 m")&&out.textContent.includes("322.692"));
    check("range change moves mark toward center",Number(document.getElementById("left-pixel").getAttribute("cx"))<oldX);
    document.getElementById("reset-example").click();
    check("reset restores 400m",input.value==="400"&&out.textContent.includes("484.038"));
    const details=document.querySelector("#pixels details");details.open=true;
    check("disclosure can open",details.open&&details.textContent.includes("triangulate_stereo_pixels"));details.open=false;
    check("page fits viewport",document.documentElement.scrollWidth<=window.innerWidth+2);
    const svg=document.getElementById("pixel-diagram"),label=document.getElementById("image-size-label");
    const labelBox=label.getBBox(),w=svg.viewBox.baseVal.width;
    check("interactive SVG labels fit",labelBox.x>=0&&labelBox.x+labelBox.width<=w);
    check("math rendered with positive size",Array.from(document.querySelectorAll("math")).every(m=>m.getBoundingClientRect().height>15));
    banner.textContent="BROWSER QA PASS · "+window.innerWidth+"px\n"+checks.map(c=>"✓ "+c.name).join("\n");
    document.title="PASS — sweep lesson browser QA";
  }catch(e){banner.style.background="#ffe8e8";banner.textContent="BROWSER QA FAIL: "+e.message+"\n"+JSON.stringify(checks);document.title="FAIL — sweep lesson browser QA";}
});
