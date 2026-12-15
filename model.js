/** Rectangular duct conductance from the odd Fourier series.
 * Water at 25 C, 0.5 L/min shared by six 80 mm x 2 mm channels.
 * Input is the height reduction of channel 4 in micrometres.
 */
function channelStudy(reduction) {
  const width=0.002, length=0.08, viscosity=0.00089, total=0.5/60000;
  if(!Number.isFinite(reduction) || reduction<0 || reduction>100) throw new RangeError('Use a reduction from 0 to 100 micrometres.');
  function conductance(h) {
    let sum=0;
    for(let n=1;n<400;n+=2) sum+=Math.tanh(n*Math.PI*width/(2*h))/n**5;
    const correction=1-192*h*sum/(Math.PI**5*width);
    return width*h**3*correction/(12*viscosity*length);
  }
  const normal=conductance(.001), fourth=conductance(.001-reduction*1e-6);
  const pressure=total/(5*normal+fourth);
  const flows=Array.from({length:6},(_,j)=>60000*pressure*(j===3?fourth:normal));
  return {flows,pressure,power:pressure*total*1000,change:100*(1-flows[3]*12),resistance:100*(normal/fourth-1)};
}
