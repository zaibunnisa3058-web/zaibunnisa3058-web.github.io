const $=sel=>document.querySelector(sel);
const menu=$('#menu'),nav=$('#nav'),showAll=$('#show-all'),dialog=$('#detail');
const projects=[
  {
    id:'plate',caption:'Calculated channel flows at a 100 µm reduction. Use the controls below to explore other heights.',name:'Cold plate flow distribution',category:'Fluid mechanics',action:'Try the model',
    type:'Independent study · Python',alt:'Calculated coolant flow in nominal and reduced channels',
    brief:'Making one channel just 0.10 mm shallower reduced its calculated flow by 20.7%.',
    intro:'What happens if one of six cooling channels is slightly too shallow? I kept the total water flow at 0.5 L/min and changed the height of channel 4. The other five channels stayed at 1.00 mm.',
    body:`
      <section class="lab" aria-label="Interactive flow calculation">
        <div class="lab-head"><label for="reduction">Height reduction</label><output for="reduction" id="cut"></output></div>
        <input type="range" id="reduction" min="0" max="100" step="1" value="100" aria-describedby="height-note">
        <div class="ends"><span>0 µm</span><span>100 µm</span></div>
        <div class="lab-title" id="height-note"></div>
        <div id="bars-plot" aria-label="Flow rates by channel in litres per minute"></div>
        <div class="lab-results" aria-live="polite" aria-atomic="true">
          <div><span>Channel 4 flow loss</span><strong id="lost"></strong></div>
          <div><span>Pressure drop</span><strong id="pressure"></strong></div>
        </div>
        <div class="lab-actions"><button id="reset">Reset to 0 µm</button><button id="data-export">Download CSV</button></div>
      </section>
      <h3>Where does the water go?</h3>
      <p>A shallower channel has higher resistance. The other five channels take more water, so a flow meter at the inlet would miss the change in distribution. At a reduction of 100 µm, channel 4 carries <strong>0.06611 L/min</strong>, down from 0.08333 L/min.</p>
      <details><summary>Model assumptions and checks</summary>
        <p>Each rectangular channel is 80 mm long and 2 mm wide. The model assumes steady, fully developed laminar flow of water at 25 °C with dynamic viscosity 0.00089 Pa·s. Entrance and manifold losses are excluded.</p>
        <p>For each height, the model evaluates 200 odd terms of the rectangular duct series. All six branches share one pressure drop. Dividing total flow by the sum of their conductances gives that pressure drop.</p>
        <p>I checked conservation of flow and compared the conductance with an independent double sine series at both endpoint heights. The model predicts flow and pressure. Wall temperature would require a separate heat transfer calculation.</p>
      </details>`
  },
  {
    id:'cells',name:'Battery module cooling',category:'Thermal modelling',action:'Read study',
    type:'Research · Heat conduction',alt:'Comparison of simulated battery module temperature spreads',
    brief:'Using a diamond shape for the heat spreader cut the predicted temperature spread from 19.0 to 6.1 °C.',
    intro:'Could a change in the shape of a heat spreader make temperatures more uniform across a battery module? I compared aluminum designs with equal cross sectional areas in a 3D conduction model.',
    caption:'Reported temperature spread from the conduction study. These are simulated values.',
    body:`
      <h3>Temperature spread across the module</h3>
      <div class="lab temperature">
        <div class="bar-row"><b>Reference</b><div class="bar"><i style="width:100%;background:#ffaa59"></i></div><span>19.0 °C</span></div>
        <div class="bar-row"><b>Diamond</b><div class="bar"><i style="width:32.1053%"></i></div><span>6.1 °C</span></div>
        <div class="mini">Predicted difference between the hottest and coolest points.</div>
      </div>
      <p>The diamond configuration reduced the spread by <strong>12.9 °C, or about 68%</strong>. This comparison describes temperature uniformity. It does not tell us how much the maximum temperature changed.</p>
      <h3>Checking the mesh</h3>
      <p>The fine mesh Grid Convergence Index was below 0.5%. This estimates the effect of mesh spacing on the numerical result. A physical module test would be needed to check the prediction against measured temperatures.</p>`
  },
  {
    id:'reactor',name:'Water treatment reactor',category:'CFD simulation',action:'Read study',
    type:'Lakehead University · BioLargo Canada',alt:'Reactor modelling workflow',
    brief:'I used ANSYS Fluent to study how reactor geometry affected pressure loss and the time water spent inside.',
    intro:'At Lakehead University and BioLargo Canada, I used computational fluid dynamics (CFD) to study how water moved through an advanced oxidation reactor at flow rates from 5 to 20 L/min.',
    caption:'Study workflow. No partner geometry or proprietary simulation fields are shown.',
    body:`
      <h3>Why the flow pattern matters</h3>
      <p>Two designs can pass the same amount of water while giving it different paths through the reactor. I varied the nozzle geometry, porosity and permeability, then compared flow distribution, pressure loss and residence time.</p>
      <h3>Checking conservation of mass</h3>
      <p>I checked convergence and compared the simulated mass entering and leaving the reactor. The imbalance was <strong>below 0.1%</strong>. This is a numerical check. Treatment efficiency would need a separate assessment.</p>
      <h3>Design review</h3>
      <p>I discussed the assumptions behind the model, its limits and the design recommendations with the university and industry teams.</p>`
  },
  {
    id:'bracket',name:'Support bracket deflection',category:'Finite element analysis',action:'Read study',
    type:'Independent study · Python and SciPy',alt:'Tip displacement approaching a beam theory reference with mesh refinement',
    brief:'Refining the mesh brought the predicted tip deflection to within 1.46% of the beam calculation.',
    intro:'The question was how far a steel support arm would bend under a 400 N downward load. This study isolates the 140 mm arm and uses beam theory as an independent check on a plane stress finite element model.',
    caption:'Calculated tip displacement across four meshes, compared with the beam theory reference.',
    body:`
      <h3>Does a finer mesh change the answer?</h3>
      <table><thead><tr><th>Triangles</th><th>Tip deflection</th></tr></thead><tbody>
        <tr><td>160</td><td>0.42330 mm</td></tr><tr><td>640</td><td>0.68226 mm</td></tr>
        <tr><td>2,560</td><td>0.80629 mm</td></tr><tr><td>10,240</td><td>0.84495 mm</td></tr>
        <tr><td>Beam theory</td><td>0.85750 mm</td></tr>
      </tbody></table>
      <h3>What the comparison shows</h3>
      <p>The finest result differs from beam theory by 1.46%, but the final refinement still changed displacement by 4.79%. I would refine the mesh again or use higher order elements before calling the solution independent of the mesh.</p>
      <p class="mini">This conceptual benchmark was prepared with AI assistance. It excludes joint, fastener and weld strength.</p>`
  },
  {
    id:'skid',name:'Pump skid rail stiffness',category:'Structural mechanics',action:'Read study',
    type:'Independent study · Beam mechanics',alt:'Calculated bending moment along the skid rail',
    brief:'A beam calculation and a finite element model both predicted 0.174 mm of deflection at midspan.',
    intro:'A preliminary pump layout raised a practical question. How much would each supporting rail bend if two rails shared a 2,000 N equipment load equally?',
    caption:'Calculated bending moment along a single idealized rail under the assumed point loads.',
    body:`
      <h3>Loading the rail</h3>
      <p>The model uses a simply supported steel rail 1.2 m long. Each of the two 500 N point loads acts 300 mm from the nearest end. The rectangular hollow section measures 80 × 40 mm with 4 mm walls.</p>
      <h3>Comparing two methods</h3>
      <p>Beam theory gave a peak bending moment of <strong>150 N·m</strong> and a midspan deflection of <strong>0.174 mm</strong>. A beam finite element model reproduced the deflection with 4 to 64 elements. The point loads coincided with element nodes. Between loads, the idealized beam displacement is cubic, which the beam element interpolation can reproduce.</p>
      <h3>Scope</h3>
      <p>The result checks one idealized rail. A complete frame assessment would also need to address load transfer through the cross members, mounting plates, welds, anchors and vibration.</p>
      <p class="mini">This conceptual benchmark was prepared with AI assistance. It does not establish a rated capacity.</p>`
  }
];
projects.push(...[{"id": "fsi", "name": "Fluid and flexible body interaction", "category": "Published research", "action": "Read study", "type": "University of Alberta · Physics of Fluids", "alt": "Diagram of a flexible body in a flowing fluid", "brief": "Coupled modelling of non‐Newtonian flow and a flexible body, published in Physics of Fluids in 2026.", "intro": "This collaborative research examines how a non‐Newtonian fluid and a flexible structure affect one another in three dimensions.", "body": "<h3>Research contribution</h3><p>My University of Alberta research involved mathematical and computational models of pressure driven non‐Newtonian flows and flexible structures. The modelling tools included OpenFOAM, preCICE and CalculiX, supported by analytical comparisons and parameter studies.</p><h3>Published work</h3><p>Verma, Aitken, Un Nisa, Ghommem, Khalid and Hemmati, Physics of Fluids, 38, 123103 (2026).</p><p><a class=\"action-link\" href=\"https://doi.org/10.1063/5.0356185\" target=\"_blank\" rel=\"noopener noreferrer\">Read the journal article</a></p><p class=\"mini\">The diagram explains the coupling concept. The diagram represents the method rather than a numerical result.</p>"}, {"id": "decomposition", "name": "Analysis of CFD datasets", "category": "University research", "action": "Read study", "type": "University of Alberta · 2024 to 2025", "alt": "Workflow from simulation data to reduced representations", "brief": "Python analysis of three dimensional CFD datasets to identify dominant flow structures and reduced representations.", "intro": "During my research assistant appointment at the University of Alberta, I analysed high fidelity simulation datasets to understand their dominant spatial and temporal behaviour.", "body": "<h3>Analysis approach</h3><p>I used Python and data driven decomposition to identify dominant flow structures and build reduced order representations. The work connected the original simulation fields with a smaller set of variables that described important flow behaviour.</p><h3>Research context</h3><p>The appointment also involved geometry preparation and numerical verification for coupled fluid dynamics, structural response and acoustics. Working with the simulation fields helped connect a large amount of numerical data with the behaviour of the underlying system.</p><h3>Available evidence</h3><p>This entry describes the methods and scope of the appointment. Quantitative accuracy and runtime comparisons are not included in this public summary.</p>"}, {"id": "energy", "name": "Cold plate hydraulic and energy balance", "category": "Independent numerical study", "action": "Read study", "type": "Independent study · Python", "alt": "Calculated temperature rise against water flow rate", "brief": "An energy balance predicts a 2.88 K bulk coolant rise at 120 W and 0.6 L/min total flow.", "intro": "This preliminary cold plate study considers six parallel channels, each 180 mm long with a 4 × 3 mm cross section. It connects channel resistance with coolant heating.", "body": "<h3>Calculated operating point</h3><p>At a total flow of 0.6 L/min, the rectangular duct model predicts a channel friction loss of 54.80 Pa and a Reynolds number of 533.4. A bulk energy balance gives a coolant rise of 2.88 K under a 120 W heat load.</p><h3>Design implications</h3><p>Higher flow lowers the calculated bulk coolant rise while increasing channel friction loss. Entrance effects may matter because the estimated development length is a substantial fraction of the channel length.</p><p class=\"mini\">This is an AI assisted conceptual study. Manifolds, contact resistance, heat spreading and wall temperature are outside this calculation. The source below reproduces the hydraulic and energy balance results.</p><a class=\"action-link\" href=\"code/cooling_network.py\" download>Download Python source</a>"}, {"id": "nanofluid", "name": "Nanofluid convection with damped heating", "category": "Published research", "action": "Read study", "type": "Chinese Journal of Physics · 2019", "alt": "Conceptual diagram of convection beside a heated plate", "brief": "A published mathematical study of free convection beside a vertical plate with a damped thermal flux.", "intro": "This work studies free convection of a nanofluid near an infinite vertical plate under a damped thermal flux boundary condition.", "body": "<h3>Mathematical research</h3><p>The study connects the thermal boundary condition with the fluid response. It forms part of my research in fluid mechanics and transport phenomena.</p><h3>Published work</h3><p>Un Nisa, Hajizadeh and Nazar, Chinese Journal of Physics, 59, 175–188 (2019).</p><a class=\"action-link\" href=\"https://doi.org/10.1016/j.cjph.2019.02.029\" target=\"_blank\" rel=\"noopener noreferrer\">Read the journal article</a><p class=\"mini\">The illustration shows the problem geometry. It does not show a solved temperature or velocity field.</p>"}]);
projects.sort((a,b)=>["reactor","cells","fsi","decomposition","plate","energy","bracket","skid","nanofluid"].indexOf(a.id)-["reactor","cells","fsi","decomposition","plate","energy","bracket","skid","nanofluid"].indexOf(b.id));
projects.filter(p=>['fsi','decomposition','energy','nanofluid'].includes(p.id)).forEach(p=>{
  p.caption = ['energy'].includes(p.id) ? 'Calculated bulk coolant temperature rise. Model assumptions are given below.' : 'Diagram of the problem or method. No solver field is shown.';
});
function makeCard(project) {
  const item=document.createElement('article');
  item.className='project';
  item.innerHTML=`
    <div class="art"><img width="1080" height="648" loading="${projects.indexOf(project)>2?'lazy':'eager'}" src="assets/${project.id}.svg" alt="${project.alt}"></div>
    <div class="card-main"><p class="tag">${project.category}</p><p class="project-context">${project.type}</p><h3>${project.name}</h3><p>${project.brief}</p>
    <button type="button" class="project-link" aria-label="${project.action}, ${project.name}" aria-haspopup="dialog">${project.action}<svg aria-hidden="true"><use href="#more"/></svg></button></div>`;
  item.querySelector('button').addEventListener('click',()=>{
    history.pushState({study:project.id},'',studyHash(project));
    openProject(project);
  });
  return item;
}
projects.forEach((p,i)=>$(i<3?'#main-projects':'#other-projects').append(makeCard(p)));
showAll.addEventListener('click',()=>{
  const more=$('#other-projects'),expand=more.hidden;
  more.hidden=!expand;
  showAll.setAttribute('aria-expanded',expand);
  $('#project-title').textContent=expand?'All nine studies':'Research & engineering studies';
  showAll.querySelector('span').textContent=expand?'Show fewer':'View all 9 projects';
  showAll.querySelector('use').setAttribute('href',expand?'#less':'#more');
  if (expand) more.scrollIntoView({block:'nearest'});
});
function openProject(p) {
  dialog.dataset.study=p.id;
  $('#detail-tag').textContent=p.type;
  $('.detail-body').innerHTML=`<h2 id="detail-title">${p.name}</h2><p>${p.intro}</p>
  ${p.caption?`<figure><img src="assets/${p.id}.svg" alt="${p.alt}" width="1080" height="648" style="height:auto"><figcaption>${p.caption}</figcaption></figure>`:''}${p.body}`;
  if (p.id==='plate') setupLab();
  if(!dialog.open)dialog.showModal();
  dialog.scrollTop=0;
}
// Each study can be bookmarked or opened directly from a portfolio link.
const studyHash=p=>'#study/'+p.id;
function followStudyLink(){
  const study=projects.find(p=>studyHash(p)===location.hash);
  if (!study) {
    if (dialog.open) dialog.close();
    return;
  }
  if (projects.indexOf(study)>=3 && $('#other-projects').hidden){
    showAll.click();
  }
  if(!dialog.open || dialog.dataset.study!==study.id)openProject(study);
}
window.addEventListener('popstate',followStudyLink);
window.addEventListener('hashchange',followStudyLink);
dialog.addEventListener('close',()=>{
  if (!projects.some(p=>studyHash(p)===location.hash))return;
  if (history.state?.study)history.back();
  else {
    history.replaceState(null,'','#projects');
    $('#projects').scrollIntoView({behavior:'instant'});
    $('#show-all').focus({preventScroll:true});
  }
});
followStudyLink();
$('#dismiss').addEventListener('click',()=>dialog.close());
dialog.addEventListener('click',e=>{
  if(e.target!==dialog)return;
  const r=dialog.getBoundingClientRect();
  if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom)dialog.close();
});
function setupLab() {
  const slider=$('#reduction');
  const rows=Array.from({length:6},(_,i)=>`<div class="bar-row ${i===3?'four':''}"><b>Ch ${i+1}</b><div class="bar"><i></i></div><span></span></div>`);
  $('#bars-plot').innerHTML=rows.join('');
  function calculate(){
    const reduction=Number(slider.value);
    $('#cut').textContent=reduction+' µm';
    slider.setAttribute('aria-valuetext',reduction+' micrometres');
    const result=channelStudy(reduction);
    $('#height-note').textContent='Flow in L/min at a channel 4 height of '+(1-reduction/1000).toFixed(3)+' mm';
    document.querySelectorAll('#bars-plot .bar-row').forEach((row,i)=>{
      row.querySelector('i').style.width=(result.flows[i]*1000)+'%';
      row.querySelector('span').textContent=result.flows[i].toFixed(5);
    });
    $('#lost').textContent=Math.abs(result.change).toFixed(1)+'%';
    $('#pressure').textContent=result.pressure.toFixed(2)+' Pa';
  }
  slider.addEventListener('input',calculate);
  $('#reset').onclick=()=>{slider.value='0';calculate()};
  $('#data-export').onclick=()=>{
    const rows=['height_reduction_um,channel_4_height_mm,flow_1_L_min,flow_2_L_min,flow_3_L_min,flow_4_L_min,flow_5_L_min,flow_6_L_min,channel_4_flow_loss_percent,pressure_drop_Pa'];
    for (let d=0;d<=100;d++){
      const r=channelStudy(d);
      rows.push([d,(1-d/1000).toFixed(3),...r.flows.map(v=>v.toFixed(9)),Math.abs(r.change).toFixed(6),r.pressure.toFixed(6)].join(','));
    }
    const url=URL.createObjectURL(new Blob([rows.join('\r\n')],{type:'text/csv;charset=utf-8'}));
    const a=document.createElement('a');a.href=url;a.download='Cold_plate_flow_sweep.csv';
    dialog.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
  };
  calculate();
}
function showMenu(open){
  nav.classList.toggle('open',open);
  menu.setAttribute('aria-expanded',open);
  menu.setAttribute('aria-label',open?'Close menu':'Open menu');
  menu.querySelector('use').setAttribute('href',open?'#close':'#bars');
}
menu.addEventListener('click',()=>showMenu(!nav.classList.contains('open')));
document.addEventListener('click',e=>{if(!menu.contains(e.target)&&nav.classList.contains('open'))showMenu(false)});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){showMenu(false);menu.focus()}});
document.addEventListener('focusin',e=>{if(!$('#header').contains(e.target)&&nav.classList.contains('open'))showMenu(false)});
const navLinks=[...nav.querySelectorAll('a'),$('.contact-btn')];
function current(){
  let active=navLinks[0];
  for(const a of [...navLinks].sort((a,b)=>$(a.hash).offsetTop-$(b.hash).offsetTop)){
    if($(a.hash).getBoundingClientRect().top<=innerHeight*.29)active=a;
  }
  if(document.documentElement.scrollHeight-window.scrollY<=innerHeight+4)active=navLinks.at(-1);
  for(const a of navLinks){
    if(a===active)a.setAttribute('aria-current','location');
    else a.removeAttribute('aria-current');
  }
}
window.addEventListener('scroll',current,{passive:true});
window.addEventListener('resize',current);window.addEventListener('load',current);current();
let copiedTimer;
$('#copy').addEventListener('click',async()=>{
  clearTimeout(copiedTimer);
  try{
    await navigator.clipboard.writeText($('#email').textContent);
    $('#copied').textContent='Email copied';
    $('#copy-use').setAttribute('href','#tick');
  } catch {
    const range=document.createRange();range.selectNodeContents($('#email'));
    window.getSelection().removeAllRanges();window.getSelection().addRange(range);
    $('#copied').textContent='Email selected. Use Copy to save it.';
  }
  copiedTimer=setTimeout(()=>{$('#copied').textContent='';$('#copy-use').setAttribute('href','#copy-icon')},3000);
});
