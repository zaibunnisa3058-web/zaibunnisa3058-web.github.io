const $=sel=>document.querySelector(sel);
const menu=$('#menu'),nav=$('#nav'),showAll=$('#show-all'),dialog=$('#detail');
const projects=[
  {
    "id": "plate",
    "name": "Flow through six cooling channels",
    "category": "Fluid mechanics",
    "type": "Independent study · Python",
    "art": "duct.png",
    "alt": "Velocity across channel 4 at heights of 1.00 mm and 0.90 mm",
    "brief": "A small change in one passage shifts flow through the entire plate. Adjust the height of channel 4 and see how all six flow rates respond.",
    "intro": "A flow meter at the inlet reads 0.50 L/min in both cases. Inside the plate, the distribution changes. Lowering the height of a single channel by 0.10 mm cuts its flow by 20.7%.",
    "caption": "Numerical velocity profiles for the two end cases. Both use the same colour scale. Peak speed falls from 1.383 to 1.200 m/s.",
    "body": "<h3>Geometry and assumptions</h3><p>Six parallel channels are each 80 mm long, 2 mm wide and initially 1 mm high. Only channel 4 changes. The model assumes steady, fully developed laminar flow of water at 25 °C with a dynamic viscosity of 0.00089 Pa·s. All channels share a pressure drop. The calculation excludes entrance and manifold losses.</p><figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/section.svg\" aria-label=\"Open larger figure. Plan and cross section of the six parallel channels\"><img src=\"assets/section.svg\" alt=\"Plan and cross section of the six parallel channels\" loading=\"lazy\"></a><figcaption>Dimensions in millimetres. The slider changes only the height of channel 4.</figcaption></figure><section class=\"lab\" aria-label=\"Interactive flow calculation\">\n        <div class=\"lab-head\"><label for=\"reduction\">Height reduction</label><output for=\"reduction\" id=\"cut\"></output></div>\n        <input type=\"range\" id=\"reduction\" min=\"0\" max=\"100\" step=\"1\" value=\"100\" aria-describedby=\"height-note\">\n        <div class=\"ends\"><span>0 µm</span><span>100 µm</span></div>\n        <div class=\"lab-title\" id=\"height-note\"></div>\n        <div id=\"bars-plot\" aria-label=\"Flow rates by channel in litres per minute\"></div>\n        <div class=\"lab-results\" aria-live=\"polite\" aria-atomic=\"true\">\n          <div><span>Channel 4 flow loss</span><strong id=\"lost\"></strong></div>\n          <div><span>Pressure drop</span><strong id=\"pressure\"></strong></div>\n        </div>\n        <div class=\"lab-actions\"><button id=\"reset\">Reset to 0 µm</button><button id=\"data-export\">Download CSV</button></div>\n      </section><h3>Where does the missing flow go?</h3><p>At equal heights, each channel carries 0.08333 L/min. At 0.90 mm, channel 4 carries 0.06611 L/min. Each of the other five carries 0.08678 L/min. Maintaining the same total flow raises the pressure drop from 864.86 to 900.62 Pa.</p><figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/plate.svg\" aria-label=\"Open larger figure. Flow in each branch for nominal and reduced channel height\"><img src=\"assets/plate.svg\" alt=\"Flow in each branch for nominal and reduced channel height\" loading=\"lazy\"></a><figcaption>The two cases have the same total flow. The bars show individual channel flows.</figcaption></figure><h3>Two ways to calculate the flow</h3><p>The slider uses the rectangular duct solution with 200 odd terms. Each flow is the channel conductance times the common pressure drop. Dividing the inlet flow by the sum of all six conductances gives that pressure drop.</p><h3>Numerical check</h3><p>For each end case, a separate calculation solves the velocity equation on a grid with zero velocity at every wall. The finest grids use 5 µm spacing, with 400 × 200 intervals for the original section and 400 × 180 for the smaller one. Integrating velocity across the section gives a flow within 0.006% of the series result in both cases. This checks the calculation under the stated assumptions. A physical plate would also need an assessment of the inlet and outlet geometry.</p><div class=\"project-files\"><a href=\"code/section.csv\" download>Grid checks (CSV)</a><a href=\"code/cooling_results.csv\" download>All 101 cases (CSV)</a><a href=\"https://github.com/zaibunnisa3058-web/zaibunnisa3058-web.github.io/tree/main/code\" target=\"_blank\" rel=\"noopener noreferrer\">Code and results ↗</a></div>",
    "action": "Try the model"
  },
  {
    "id": "reactor",
    "name": "Flow in a water treatment reactor",
    "category": "Water treatment",
    "type": "Lakehead University · BioLargo Canada",
    "art": "reactor.svg",
    "alt": "Conceptual path of water through a porous region in a reactor",
    "brief": "I used ANSYS Fluent to study how nozzle geometry and porous materials affect pressure loss and the time water spends in an advanced oxidation reactor.",
    "intro": "A pump can deliver the required flow while some parts of a reactor receive very little water. My work with BioLargo Canada looked at how the internal design affects the path water takes.",
    "caption": "Conceptual flow path. The drawing omits the industrial dimensions and internal design details.",
    "body": "<h3>What I varied</h3><p>During my Mitacs Accelerate fellowship at Lakehead University, I modelled the inlet nozzles and flow through porous regions. I varied the nozzle geometry, porosity and permeability to study their effect on the flow field.</p><h3>How I compared designs</h3><p>I examined velocity, pressure loss and residence time together. A lower pressure loss can ease pumping requirements, but the velocity field can also show whether water takes a short path through the reactor. I discussed these comparisons and the model assumptions with the project team.</p><h3>What the model can tell us</h3><p>Flow calculations help compare designs. Measuring treatment performance would also require information about water chemistry and contaminant removal. The industrial case files and numerical results are outside the scope of this public summary.</p>",
    "action": "Read study"
  },
  {
    "id": "bracket",
    "name": "Deflection of a steel bracket arm",
    "category": "Structural mechanics",
    "type": "Independent study · Finite elements",
    "art": "bracket.png",
    "alt": "Cantilever arm displacement and tip displacement with mesh refinement",
    "brief": "Under a 400 N load, the predicted tip displacement more than doubles as the mesh becomes finer. A beam calculation gives a reference value.",
    "intro": "The coarsest mesh predicts 0.4233 mm of deflection. The finest predicts 0.8553 mm. The difference matters whenever a design decision depends on a fraction of a millimetre.",
    "caption": "The graph tracks mean displacement at the free end. The horizontal reference is the beam solution.",
    "body": "<figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/br_geometry.png\" aria-label=\"Open larger figure. Bracket with a mounting flange and a projecting arm\"><img src=\"assets/br_geometry.png\" alt=\"Bracket with a mounting flange and a projecting arm\" loading=\"lazy\"></a><figcaption>BR03. The arm projects 140 mm from the mounting face. The 60 × 50 × 8 mm flange has two holes, each 11 mm in diameter, spaced 24 mm apart centre to centre.</figcaption></figure><figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/mount.svg\" aria-label=\"Open larger figure. Side and front views of the bracket\"><img src=\"assets/mount.svg\" alt=\"Side and front views of the bracket\" loading=\"lazy\"></a><figcaption>Dimensions of the arm and mounting face, in millimetres.</figcaption></figure><h3>What the model includes</h3><p>The calculation isolates an arm 140 mm long, 8 mm deep and 50 mm wide. The left edge is fixed. A uniformly distributed downward load on the free end totals 400 N. The material has a Young’s modulus of 200 GPa and a Poisson ratio of 0.30. The two dimensional plane stress model uses linear triangular elements and an effective width of 50 mm. This is a stiffness comparison for the arm. A three dimensional model would be needed to assess stresses across its width.</p><h3>Beam check</h3><p>The second moment of area is 50 × 8³ / 12 = 2,133.33 mm⁴. The beam formula PL³ / (3EI) gives 0.85750 mm. With 40,960 triangles, the calculated mean tip displacement is 0.85529 mm, about 0.26% below the beam result. The support reaction is 400 N and the reaction moment is 56 N·m.</p><figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/stress.png\" aria-label=\"Open larger figure. Von Mises stress along the deformed cantilever arm\"><img src=\"assets/stress.png\" alt=\"Von Mises stress along the deformed cantilever arm\" loading=\"lazy\"></a><figcaption>Computed stress on the finest mesh. Deformation is magnified ten times and the colour scale stops at 110 MPa.</figcaption></figure><h3>How much confidence does the comparison give?</h3><p>The last two meshes differ by about 1.2% in displacement. The beam result is a useful check on stiffness. Local stress near an ideal fixed edge depends strongly on the boundary conditions. The flange, fasteners and contact are absent from the calculation, so it cannot establish the strength of the assembly.</p><div class=\"project-files\"><a href=\"code/arm.csv\" download>Mesh results (CSV)</a><a href=\"https://github.com/zaibunnisa3058-web/zaibunnisa3058-web.github.io/tree/main/code\" target=\"_blank\" rel=\"noopener noreferrer\">Code and results ↗</a></div>",
    "action": "Read study"
  },
  {
    "id": "cells",
    "name": "Temperature variation in a battery module",
    "category": "Heat transfer",
    "type": "Research manuscript · Thermal simulation",
    "art": "cells.svg",
    "alt": "Simulated temperature range along Line 7, with and without a diamond shaped aluminum distributor",
    "brief": "On one line across the top of a simulated battery module, the temperature range fell from about 19 °C to 6.1 °C with an aluminum heat distributor.",
    "intro": "When comparing heat distributors, the first question is where to measure the temperature difference. In this study, we compared temperatures along a specific line on the top plane of a 2 × 2 array of cylindrical cells.",
    "caption": "The two bars show the highest temperature minus the lowest along Line 7. The values come from a simulation.",
    "body": "<h3>What changed</h3><p>The simulation without a distributor gave a range of about 19 °C along that line. With a diamond shaped aluminum distributor, the range was about 6.1 °C. The difference is approximately 12.9 °C, or 68% of the original range.</p><h3>How to interpret the result</h3><p>A smaller range means that temperatures along the sampled line were more uniform. To determine the maximum temperature in the full module, we would need to examine the entire temperature field. This comparison comes from a research manuscript and does not establish a measured change in battery performance.</p>",
    "action": "Read study"
  },
  {
    "id": "fsi",
    "name": "A flexible plate in a flowing fluid",
    "category": "Fluid and structure interaction",
    "type": "Research article · Physics of Fluids",
    "art": "fsi.svg",
    "alt": "Conceptual sketch of a flexible plate interacting with a moving fluid",
    "brief": "How does the movement of a flexible plate change when the surrounding fluid becomes more or less viscous as it shears?",
    "intro": "A moving fluid exerts forces on a flexible plate. As the plate bends, its motion changes the surrounding flow. Both effects need to be considered when studying the resulting oscillations.",
    "caption": "Sketch of the interaction. The curves illustrate possible positions of the plate.",
    "body": "<h3>The research question</h3><p>Our study examined the three dimensional response of a flexible body in fluids described by a power law. The power law relates the fluid’s apparent viscosity to its rate of deformation. This lets us compare fluids that thin under shear with fluids that thicken.</p><h3>Related work at the University of Alberta</h3><p>My work in coupled simulation involved OpenFOAM for fluid flow, CalculiX for structural response and preCICE to exchange information between solvers. The paper describes the study setup and results in detail.</p><div class=\"project-files\"><a href=\"https://doi.org/10.1063/5.0356185\" target=\"_blank\" rel=\"noopener noreferrer\">Read the Physics of Fluids article ↗</a></div>",
    "action": "Read study"
  },
  {
    "id": "energy",
    "name": "Heat balance in a cold plate",
    "category": "Thermal design",
    "type": "Independent study · Energy balance",
    "art": "cp_geometry.png",
    "alt": "Cold plate with a raised cover showing six straight channels",
    "brief": "At 0.60 L/min, a 120 W load raises the average water temperature by 2.88 °C. The calculation also estimates the pressure needed to overcome channel friction.",
    "intro": "Increasing the water flow lowers the outlet temperature rise, but it takes more pressure to drive water through the passages. This example calculates both changes for a plate 180 mm long.",
    "caption": "CP01. The cover is raised to show the six passages. This plate has different dimensions from the interactive height study.",
    "body": "<figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/coldplate.svg\" aria-label=\"Open larger figure. Dimensioned plate with six straight channels and eight holes\"><img src=\"assets/coldplate.svg\" alt=\"Dimensioned plate with six straight channels and eight holes\" loading=\"lazy\"></a><figcaption>The assembled plate measures 180 × 100 × 12 mm. A 3 mm cover sits on a 9 mm base. Eight holes have a diameter of 5 mm.</figcaption></figure><h3>How the water moves</h3><p>Each passage is 180 mm long, 4 mm wide and 3 mm deep, with 14 mm between centres. At equal flow, each carries 0.10 L/min. The hydraulic diameter is 3.429 mm and the Reynolds number is about 533. The fully developed laminar solution gives 54.80 Pa of friction loss along each parallel path.</p><h3>How much the water warms</h3><p>Assume all 120 W enters the water. At 0.60 L/min, a density of 997 kg/m³ gives a mass flow of 0.00997 kg/s. Dividing 120 W by that flow and the heat capacity of 4,180 J/(kg·K) gives a bulk temperature rise of 2.88 K.</p><figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/energy.svg\" aria-label=\"Open larger figure. Pressure loss rises and bulk temperature rise falls with increasing flow\"><img src=\"assets/energy.svg\" alt=\"Pressure loss rises and bulk temperature rise falls with increasing flow\" loading=\"lazy\"></a><figcaption>Calculated changes in the flow range from 0.30 to 1.20 L/min at fixed heat input.</figcaption></figure><h3>Limits of the calculation</h3><p>The pressure estimate excludes manifolds, entrances and fittings. The heat balance gives the change in average water temperature. Estimating the hottest wall temperature would also require a model of heat conduction, convection and contact resistance.</p><div class=\"project-files\"><a href=\"code/energy.csv\" download>Flow sweep (CSV)</a><a href=\"https://github.com/zaibunnisa3058-web/zaibunnisa3058-web.github.io/tree/main/code\" target=\"_blank\" rel=\"noopener noreferrer\">Code and results ↗</a></div>",
    "action": "Read study"
  },
  {
    "id": "skid",
    "name": "Bending of a pump skid rail",
    "category": "Structural mechanics",
    "type": "Independent study · Beam elements",
    "art": "sk_geometry.png",
    "alt": "Concept model of a pump and motor supported by a steel frame",
    "brief": "A simple beam model shows how a pair of loads bends one rail of a 1,200 mm long pump skid. The predicted midspan deflection is 0.174 mm.",
    "intro": "The question here is how much one long rail deflects when equipment weight is shared equally between two rails. The calculation uses an assumed total load of 2,000 N.",
    "caption": "SK02. The frame measures 1,200 × 600 mm in plan. The equipment shapes represent the space needed for a pump and motor.",
    "body": "<figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/frame.svg\" aria-label=\"Open larger figure. Frame and rail section with dimensions\"><img src=\"assets/frame.svg\" alt=\"Frame and rail section with dimensions\" loading=\"lazy\"></a><figcaption>The beam calculation uses the long side rail. The cross members are shown for context.</figcaption></figure><h3>From frame to beam</h3><p>Each steel rail has a hollow rectangular section 80 mm deep and 40 mm wide with a 4 mm wall. The model treats a single rail as a simply supported beam with a 1,200 mm span. Two 500 N forces act at 300 and 900 mm from the left support.</p><figure><a target=\"_blank\" rel=\"noopener\" href=\"assets/skid.svg\" aria-label=\"Open larger figure. Supports, applied forces and calculated deflection along the rail\"><img src=\"assets/skid.svg\" alt=\"Supports, applied forces and calculated deflection along the rail\" loading=\"lazy\"></a><figcaption>The bending moment reaches 150 N·m between the loads. The largest deflection occurs halfway along the span.</figcaption></figure><h3>Independent check</h3><p>For the ideal rectangular section, I = (40 × 80³ − 32 × 72³) / 12 = 711,338.67 mm⁴. With E = 200 GPa, the analytical midspan deflection is 0.17397 mm. Cubic beam elements reproduce that value on all five meshes because the loads fall exactly on nodes and the beam solution is piecewise cubic.</p><h3>Scope</h3><p>This example leaves out the weight of the frame, joint flexibility, vibration and load redistribution through the cross members. Evaluating an operating skid would require the actual equipment loads, supports and mounting details.</p><div class=\"project-files\"><a href=\"code/rail.csv\" download>Beam check (CSV)</a><a href=\"https://github.com/zaibunnisa3058-web/zaibunnisa3058-web.github.io/tree/main/code\" target=\"_blank\" rel=\"noopener noreferrer\">Code and results ↗</a></div>",
    "action": "Read study"
  },
  {
    "id": "decomposition",
    "name": "Finding patterns in flow data",
    "category": "Scientific computing",
    "type": "University of Alberta · Research",
    "art": "decomposition.svg",
    "alt": "Illustration of a series of flow snapshots and a spatial pattern with its time history",
    "brief": "I used Python to study which patterns in a large set of simulated flow fields accounted for the main changes over time.",
    "intro": "A flow simulation can produce thousands of values at each time step. Looking at each frame separately makes it difficult to see which changes keep recurring.",
    "caption": "Illustration of the analysis. The shapes and time trace are schematic.",
    "body": "<h3>From snapshots to patterns</h3><p>As a research assistant at the University of Alberta, I worked with three dimensional simulation data. A useful starting point is to arrange values at the same locations in consecutive columns. Subtracting the time average separates fluctuations from the mean flow.</p><h3>Checking a simpler representation</h3><p>A spatial pattern describes where a change occurs. Its time coefficient describes how strongly that pattern appears in each snapshot. Reconstructing the snapshots with a few patterns and examining the residual can show which features the simpler model misses.</p>",
    "action": "Read study"
  },
  {
    "id": "nanofluid",
    "name": "Natural convection beside a vertical plate",
    "category": "Applied mathematics",
    "type": "Research article · Chinese Journal of Physics",
    "art": "nanofluid.svg",
    "alt": "Heated vertical plate and a nearby fluid with an imposed heat flux",
    "brief": "What happens to the flow beside a heated plate when the heat supplied at its surface gradually weakens?",
    "intro": "Heating a fluid beside a vertical plate changes its density. The resulting buoyancy sets the fluid in motion. In this paper, we studied how that motion evolves when the heat flux at the wall decays over time.",
    "caption": "Idealized vertical boundary and surrounding fluid. The plate extends indefinitely in the mathematical model.",
    "body": "<h3>Why use an infinite plate?</h3><p>Removing the ends of the plate lets us study how velocity and temperature change with time and distance from the surface without also modelling flow around the edges.</p><h3>Connection to teaching</h3><p>The problem offers a concrete example of a boundary condition. Prescribing a temperature fixes the value at the wall. Prescribing heat flux instead sets a condition on the temperature gradient there.</p><div class=\"project-files\"><a href=\"https://doi.org/10.1016/j.cjph.2019.02.029\" target=\"_blank\" rel=\"noopener noreferrer\">Read the Chinese Journal of Physics article ↗</a></div>",
    "action": "Read study"
  }
];
function makeCard(project) {
  const item=document.createElement('article');
  item.className='project';
  item.innerHTML=`
    <div class="art"><img width="1080" height="648" loading="${projects.indexOf(project)>2?'lazy':'eager'}" src="assets/${project.art}" alt="${project.alt}"></div>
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
  if (expand) more.scrollIntoView({block:'start'});
});
function openProject(p) {
  dialog.dataset.study=p.id;
  $('#detail-tag').textContent=p.type;
  $('.detail-body').innerHTML=`<h2 id="detail-title">${p.name}</h2><p>${p.intro}</p>
  ${p.caption?`<figure><a target="_blank" rel="noopener" href="assets/${p.art}" aria-label="Open larger figure. ${p.alt}"><img src="assets/${p.art}" alt="${p.alt}" width="1080" height="648" style="height:auto"></a><figcaption>${p.caption}</figcaption></figure>`:''}${p.body}`;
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
