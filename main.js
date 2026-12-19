'use strict';
const $=s=>document.querySelector(s);
const menu=$('#menu'),nav=$('#nav');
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
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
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
if ($('#copy')) {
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
}
if($('#reduction')) setupLab();
if($('#print')) $('#print').addEventListener('click',()=>window.print());
if($('#flow')){
  const calc=()=>{
    const flow=Number($('#flow').value),load=Number($('#power').value);
    $('#pvalue').value=load+' W';
    $('#qvalue').value=flow.toFixed(4).replace(/(\.\d{2}\d*?)0{1,2}$/, '$1')+' L/min';
    $('#flow').setAttribute('aria-valuetext',$('#qvalue').value);
    $('#dp').textContent=(54.79905863557989*flow/.6).toFixed(2)+' Pa';
    $('#rise').textContent=(load/(997*4180*flow/60000)).toFixed(2)+' K';
  };
  for(const id of ['#flow','#power']) $(id).addEventListener('input',calc);
  $('#nominal').onclick=()=>{$('#flow').value=0.6;$('#power').value=120;calc()};
  calc();
}
if($('.flow-view')){
  const box=$('.flow-view'),screen=$('.snapshot'),play=$('.play'),scale=$('.legend');
  const choices=[...box.querySelectorAll('[data-fieldmode]')];
  let active='vorticity',running=false;
  function display(){
    const v=active==='vorticity';
    screen.src=box.dataset.field+active+(running?'-cycle':'')+'.webp';
    screen.alt=(v?'Vorticity':'Speed')+' around a cylinder '+(running?'during one shedding cycle in slow motion':'with streamlines at 12 seconds');
    play.setAttribute('aria-pressed',String(running));
    play.setAttribute('aria-label',running?'Stop and show the final snapshot':'Play one repeating cycle');
    play.querySelector('use').setAttribute('href',running?'#pause':'#play');
    play.querySelector('span').textContent=running?'Stop cycle':'Play cycle';
    scale.classList.toggle('speed',!v);
    scale.firstElementChild.textContent=v?'−32':'0';
    scale.lastElementChild.textContent=v?'+32 s⁻¹':'2.24 m/s';
    if($('#enlarge'))$('#enlarge').href=screen.src;
    for(const b of choices)b.setAttribute('aria-pressed',String(active===b.dataset.fieldmode));
  }
  choices.forEach(b=>b.onclick=()=>{active=b.dataset.fieldmode;display()});
  play.onclick=()=>{running=!running;display()};
}
if($('.gallery')){
  const cards=[...document.querySelectorAll('[data-groups]')],buttons=[...document.querySelectorAll('[data-category]')];
  function filter(id){
    if(!buttons.some(b=>b.dataset.category===id)) id='all';
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(id===b.dataset.category)));
    for(const c of cards)c.hidden=id!=='all'&&!c.dataset.groups.split(' ').includes(id);
    $('#match-count').textContent=cards.filter(c=>!c.hidden).length+' projects shown';
  }
  for(const b of buttons)b.onclick=()=>{filter(b.dataset.category);history.replaceState({category:b.dataset.category},'')};
  filter(history.state?.category||'all');
  function restore(){
    if(location.hash.startsWith('#study/')){
      const dest=cards.find(c=>c.id==='card-'+location.hash.slice(7));
      if(dest)location.replace(dest.querySelector('a').href);
    }
  }
  window.addEventListener('hashchange',restore);restore();
}
const links=[...document.querySelectorAll($('.report')?'.study aside a':'#nav a')];
const sections=links.map(a=>$(a.hash));
function mark(){
  let k=-1;
  for(let i=0;i<links.length;i++)if(sections[i]?.getBoundingClientRect().top<innerHeight*.33)k=i;
  links.forEach((a,i)=>{if(i===k)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
}
window.addEventListener('scroll',mark,{passive:true});mark();
