ready.then(({data,base,pins,lots,box})=>{
function assert(v){if(!v)throw Error('assertion')}
function sample(){let a=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data,sum=0;for(let i=0;i<a.length;i+=400)sum+=a[i]*a[i+3];return sum}
assert(base.getElement().naturalWidth===2600&&M.hasLayer(base)&&base.getBounds().contains(M.getCenter()))
let center=M.getCenter(),trial=sample();el('orig').click();assert(sample()&&trial!==sample()&&M.getCenter().equals(center))
el('opacity').value=37;el('opacity').oninput();assert(cv.style.opacity==='0.37')
el('lots').click();el('houses').click();assert(!M.hasLayer(lots)&&M.hasLayer(pins))
for(let n of Object.keys(box)){el('sheet').value=n;el('sheet').onchange();assert(sample()>0);el('trial').click();assert(sample()>0);el('orig').click()}
el('all').click();for(let i=0;i<points.length;i++){el('jump').selectedIndex=i;el('jump').onchange();if(M.getCenter().distanceTo(points[i].slice(1))>1||!sample())throw Error([i,M.getCenter(),sample()])}
M.panBy([35,45],{animate:false});M.zoomOut(1,{animate:false});assert(sample()>0)
fetch('result?OK-6-sheets-9-stops-'+pins.getLayers().length+'-pins')
}).catch(e=>fetch('result?'+encodeURIComponent(String(e)+e.stack)))
