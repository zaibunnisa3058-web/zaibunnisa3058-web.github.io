(() => {
  const get=id=>document.getElementById(id);
  const data=JSON.parse(document.querySelector('.zncompare').dataset.samples);
  const svg=get('history'), range=get('observation');
  const teal='#007878', gold='#c17112', axis='#476174';
  function node(tag,props,content){
    const el=document.createElementNS('http://www.w3.org/2000/svg',tag);
    for(const [k,v] of Object.entries(props))el.setAttribute(k,v);
    if(content!==undefined)el.textContent=content;
    svg.appendChild(el);
    return el;
  }
  const segment=(x1,y1,x2,y2,stroke,weight=1)=>node('line',{x1,y1,x2,y2,stroke,'stroke-width':weight});
  const label=(x,y,t,anchor='middle',fill=axis)=>node('text',{x,y,fill,'text-anchor':anchor,'font-size':13},t);
  function plot(){
    const w=Math.max(208,svg.clientWidth),h=svg.clientHeight;
    const left=30,right=w-12,top=37,bottom=h-50;
    const x=t=>left+(right-left)*t/12.2;
    const y=v=>bottom-(bottom-top)*v/2.22;
    const chosen=Number(range.value),[time,reading,pred,other]=data[chosen];
    svg.setAttribute('viewBox','0 0 '+w+' '+h);
    svg.replaceChildren();
    for(const v of [0,.5,1,1.5,2]){
      segment(left,y(v),right,y(v),'#d8e5e9');label(left-7,y(v)+4,v,'end');
    }
    for(const t of [0,3,6,9,12])label(x(t),bottom+19,t);
    label((left+right)/2,h-5,'Travel in diameters');
    const marker=segment(x(time),top,x(time),bottom,'#546e7e',1.15);
    marker.setAttribute('stroke-dasharray','4 4');
    node('polyline',{points:data.map(r=>x(r[0])+','+y(r[2])).join(' '),fill:'none',stroke:teal,'stroke-width':2.8,'stroke-linejoin':'round'});
    for(const [i,[t,measured,fitted]] of data.entries()){
      node('circle',{cx:x(t),cy:y(fitted),r:i===chosen?5.5:2.6,fill:teal});
      node('circle',{cx:x(t),cy:y(measured),r:i===chosen?5:4,fill:'#f2aa41',stroke:'#884811','stroke-width':1});
    }
    label(left,15,'●  Tank','start','#94500c');
    label(left+78,15,'━  Astra','start',teal);
    get('travel').textContent=time+' D';
    range.setAttribute('aria-valuetext',time+' diameters of travel');
    get('labL').textContent=reading.toFixed(2)+' D';
    get('meshL').textContent=pred.toFixed(3)+' D';
    get('otherL').textContent=other.toFixed(3)+' D';
    get('prevtime').disabled=chosen===0;
    get('nexttime').disabled=chosen===data.length-1;
    get('gapnote').textContent='The Astra mesh predicts a wake '+Math.abs(pred-reading).toFixed(3)+' D '+(pred>reading?'longer':'shorter')+' than measured.';
  }
  range.addEventListener('input',plot);
  get('prevtime').addEventListener('click',()=>{range.stepDown();plot()});
  get('nexttime').addEventListener('click',()=>{range.stepUp();plot()});
  new ResizeObserver(plot).observe(svg);
  window.addEventListener('beforeprint',plot);
  window.addEventListener('afterprint',plot);
  plot();
})();
