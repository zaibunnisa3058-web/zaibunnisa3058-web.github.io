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
// Retain links shared before each study had its own page.
if($('#overview')){
  const legacy=['reactor', 'cells', 'fsi', 'decomposition', 'nanofluid', 'start', 'wake', 'plate', 'energy', 'bracket', 'skid', 'pod', 'rom', 'spod', 'sensors', 'thermal', 'heatpod', 'rack', 'ring', 'interface'];
  function restore(){
    if(!location.hash.startsWith('#study/'))return;
    const name=location.hash.slice(7);
    if(legacy.includes(name))location.replace('projects/'+name+'/');
  }
  window.addEventListener('hashchange',restore);
  restore();
}
const links=[...document.querySelectorAll($('.report')?'.study aside a':'#nav a')];
const sections=links.map(a=>document.getElementById(a.hash.slice(1)));
function mark(){
  let k=-1;
  for(let i=0;i<links.length;i++)if(sections[i]?.getBoundingClientRect().top<innerHeight*.33)k=i;
  links.forEach((a,i)=>{if(i===k)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')});
}
window.addEventListener('scroll',mark,{passive:true});mark();
const chooser=$('#modes');
if (chooser) {
  const updateRank=()=>{
    const data=chooser.selectedOptions[0].dataset;
    for(const [id,key] of [['energyShare','energy'],['projection','proj'],['sensing','sense'],['future','future']]){
      document.getElementById(id).textContent=data[key];
    }
  };
  chooser.addEventListener('change',updateRank);
  updateRank();
}
function startMovie(video){
  video.controls=true;
  const launch=video.nextElementSibling;
  if(launch?.classList.contains('launch'))launch.hidden=true;
  return video.play().catch(()=>{video.controls=true});
}
for(const video of document.querySelectorAll('.film video')){
  const frame=document.createElement('div');
  frame.className='frame-player';
  video.before(frame);
  frame.append(video);
  const launch=document.createElement('button');
  launch.className='launch';
  launch.type='button';
  launch.innerHTML='<svg aria-hidden="true"><use href="#play"/></svg>';
  frame.append(launch);
  const prepare=()=>{
    launch.setAttribute('aria-label','Play video. '+video.getAttribute('aria-label'));
    launch.hidden=false;
    video.controls=false;
  };
  prepare();
  launch.onclick=()=>{startMovie(video);video.focus({preventScroll:true})};
  video.addEventListener('emptied',()=>{if(video.paused) prepare()});
  video.addEventListener('play',()=>{launch.hidden=true;video.controls=true});
  video.addEventListener('ended',()=>{video.load();prepare()});
}
const player=$('#screen');
if($('.film-tabs')){
  const filters=[...document.querySelectorAll('[data-filter]')];
  const items=[...document.querySelectorAll('[data-category]')];
  const selectFilm=(item,play)=>{
    const {film,caption}=item.dataset;
    const title=item.querySelector('strong').textContent;
    const path='media/'+film;
    for(const li of items)li.setAttribute('aria-pressed',String(li===item));
    if(player.getAttribute('src')!==path+'.mp4'){
      player.pause();
      player.poster=path+'.webp';
      player.src=path+'.mp4';
      player.setAttribute('aria-label',title);
      player.nextElementSibling.setAttribute('aria-label','Play video. '+title);
      if(!play){player.controls=false;player.nextElementSibling.hidden=false}
      $('#film-note').textContent=caption;
      $('#film-report').href='projects/'+film+'/';
      $('#film-report span').textContent='Study and calculations · '+title;
      $('#film-file').href=path+'.mp4';
    }
    if(play) {
      if(player.getBoundingClientRect().top<76 || player.getBoundingClientRect().bottom>innerHeight){
        player.scrollIntoView({block:'center'});
      }
      startMovie(player);
    }
  };
  if(player)for(const item of items)item.addEventListener('click',()=>selectFilm(item,true));
  for(const button of filters)button.addEventListener('click',()=>{
    const group=button.dataset.filter;
    for(const el of filters)el.setAttribute('aria-pressed',String(el===button));
    for(const item of items)item.hidden=group!=='All'&&!item.dataset.category.split(' ').includes(group);
    if(player){
      const selected=$('.pick[aria-pressed="true"]');
      if(selected.hidden)selectFilm(items.find(i=>!i.hidden),false);
      $('.queue').scrollTop=0;
    }
  });
}

// Every slider step corresponds to a stored solver case.
const sweep=$('.sweep[data-job]');
if(sweep){
  const plate=sweep.dataset.job==='rack',test=$('#test'),cases=JSON.parse(sweep.dataset.values);
  const display=()=>{
    const [value,first,second,third]=cases[Number(test.value)];
    const input=value.toFixed(plate?3:2)+(plate?' Pa':' µm');
    $('#reading').textContent=input;
    test.setAttribute('aria-valuetext',input);
    $('#stat0').textContent=first.toFixed(2)+(plate?' mL/min':' MPa');
    $('#stat1').textContent=second.toFixed(2)+(plate?'%':' µm');
    $('#stat2').textContent=third.toFixed(plate?3:4)+(plate?' K':' L/min');
    $('#stat1').classList.toggle('off',second<(plate?95:30));
    $('#stat2').classList.toggle('off',!plate&&third>.35);
  };
  test.addEventListener('input',display);
  $('#restore').addEventListener('click',()=>{test.value=test.defaultValue;display()});
  display();sweep.hidden=false;
}
if($('#sample')){
  const measurements=[[1.0,12.0,5.0,12.012,4.981,5.01],[2.0,64.0,5.0,63.976,5.03,5.04],[3.0,116.0,5.0,116.05,5.042,5.03],[4.0,168.0,5.0,167.933,5.02,5.07],[5.0,12.0,95.0,12.023,95.01,5.08],[6.0,64.0,95.0,64.06,94.94,5.05],[7.0,116.0,95.0,115.977,94.965,5.02],[8.0,168.0,95.0,168.051,95.056,5.06]];
  const inspect=()=>{
    const [i,x,y,actualX,actualY,size]=measurements[Number($('#sample').value)-1];
    const dx=actualX-x,dy=actualY-y;
    const error=2*Math.hypot(dx,dy);
    const pass=error<=.16&&size>=5&&size<=5.10;
    const dot=$('#offset-dot'),X=120+1000*dx,Y=100-1000*dy;
    dot.setAttribute('cx',X);dot.setAttribute('cy',Y);
    dot.setAttribute('fill',pass?'#006c63':'#bd4524');
    $('#offset-line').setAttribute('d','M 120 100 L '+X+' '+Y);
    $('#size').textContent=size.toFixed(2)+' mm';
    $('#err').textContent=error.toFixed(4)+' mm';
    $('#status').textContent=pass?'Pass':'Reject';
    $('#status').classList.toggle('off',!pass);
    $('#sample-info').textContent='H'+i+' offsets from the basic location are '+(1000*dx).toFixed(0).replace('-','−')+' µm in X and '+(1000*dy).toFixed(0).replace('-','−')+' µm in Y.';
  };
  $('#sample').addEventListener('change',inspect);
  const text=document.createElement('p');
  text.id='sample-info';
  $('.inspect svg').before(text);
  inspect();$('.inspect').hidden=false;
}

const gapTool=$('#gap-tool');
if (gapTool) {
  const values=JSON.parse(gapTool.dataset.rows),control=$('#gap');
  const changeGap=()=>{
    const [g,lo,hi,hot]=values[Number(control.value)];
    const tag=g.toFixed(3)+' mm';
    control.setAttribute('aria-valuetext',tag);
    $('#current-gap').textContent=tag;
    $('#minimum').textContent=lo.toFixed(2)+'%';
    $('#maximum').textContent=hi.toFixed(2)+'%';
    $('#heater').textContent=hot.toFixed(2)+' °C';
    $('#minimum').classList.toggle('off',lo<10);
    $('#maximum').classList.toggle('off',hi>30);
    $('#assessment').textContent=lo<10?'The thinnest pad compresses less than 10%.':hi>30?'The thickest pad compresses more than 30%.':'Both pad thickness limits meet the compression target.';
  };
  control.addEventListener('input',changeGap);
  $('#reset-gap').addEventListener('click',()=>{control.value=control.defaultValue;changeGap()});
  changeGap();gapTool.hidden=false;
}
