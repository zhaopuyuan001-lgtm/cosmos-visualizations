// Test the equations actually shipped to the browser.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('index.html',import.meta.url),'utf8');
const block=id=>html.split('<script id="'+id+'">')[1].split('</script>')[0];
const near=(x,y,d)=>assert.ok(Number.isFinite(x)&&Math.abs(x-y)<=d,x+' vs '+y+' ± '+d);
const {CMB,DATA,decodeSky}=Function(block('physics')+'\n'+block('data')+';return {CMB,DATA,decodeSky}')();
const TS=CMB.thermal(CMB.PLANCK18),r=TS.D;
const horizon=Function('TS',html.slice(html.indexOf('function horizon(z){'),html.indexOf('const rs=Array.from({length:201'))+';return horizon')(TS);
near(horizon(r.zstar),r.rstar,.002);
for(const k of ['age','zstar','zdrag','rstar','rdrag'])near(r[k],DATA.planckTab2[k][0],DATA.planckTab2[k][1]);
near(CMB.ageAt(TS.BG,r.zstar),372000,1300);
assert.equal(DATA.firas.length,43);assert.equal(DATA.bins.length,83);
near(CMB.firasFit(DATA.firas).T,2.725,.0001);
const A=decodeSky(),cl=CMB.clOfAlm(A);
assert.equal(cl.length,601);assert.ok(cl[2]>100&&cl[2]<400);
// Parseval identity on an equal-area grid for the large-scale map.
const ct=Float64Array.from({length:1200},(_,i)=>1-2*(i+.5)/1200);
const pix=CMB.synth(A,ct,128,[2,29]);
let variance=0;
for(let i=2;i<30;i++)variance+=(2*i+1)*cl[i]/(4*Math.PI);
near(pix.reduce((s,v)=>s+v*v,0)/pix.length/variance,1,.001);
console.log('Planck reference values, horizon, FIRAS fit and harmonic synthesis passed.');
