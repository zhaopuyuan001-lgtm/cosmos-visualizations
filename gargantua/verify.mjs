// Exercise the same RK4 integrator and texture sent to the GPU.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const src=readFileSync(new URL('index.html',import.meta.url),'utf8').split('// Physics')[1].split('// GPU')[0];
const {BC,N,ROWS,H,impact,step,rayTable,frequency,heat,trace}=Function(src+';return {BC,N,ROWS,H,impact,step,rayTable,frequency,heat,trace}')();
const tbl=rayTable();
assert.equal(tbl.length,N*ROWS);
let drift=0,angleErr=0,captured=0,escaped=0,interpolErr=0;
for(let i=1;i<N;i++){
 const b=impact(i),phi=tbl[i+N*(ROWS-1)];
 assert(b>impact(i-1));
 if(b<BC-.001){assert.equal(phi,0);captured++}
 if(b>BC+.001){assert(phi>Math.PI);escaped++}
 if(i%19||b<2)continue;
 let u=0,v=1/b;
 for(let j=1;j<ROWS-1;j++){
   const old=u;
   for(let k=0;k<8;k++)[u,v]=step(u,v,H/8);
   drift=Math.max(drift,Math.abs(v*v+u*u*(1-2*u)-1/(b*b)));
   if(u<=0){
     angleErr=Math.max(angleErr,Math.abs((j-1+old/(old-u))*H-phi));break
   }
   if(u>=.5)break;
   interpolErr=Math.max(interpolErr,Math.abs(u-tbl[i+N*j]))
 }
}
assert(drift<1e-10 && angleErr<5e-5 && interpolErr<5e-5);
const weak=tbl[N*ROWS-1]-Math.PI;
assert(Math.abs(weak/(4/512)-1)<.01);
assert(Math.abs(heat(49/6)-1)<1e-12 && heat(6)===0 && heat(8)<1 && heat(9)<1);
const a=trace(-9,0,1),b=trace(9,0,1);
assert(a.r===b.r&&a.g>b.g);
assert(Math.abs(trace(11,0,0,false).r-11)<1e-12);
assert.equal(frequency(9,-9,1,false),frequency(9,9,1,false));
assert.equal(trace(1,0,1).event,'落入黑洞');
// A foreground disk can obscure the central sphere in the no-bending control.
assert(Math.abs(trace(0,-1.2,Math.acos(.15),false).r-8)<1e-10);
assert.equal(trace(0,1.2,Math.acos(.15),false).event,'落入黑洞');
assert(trace(0,-7,1.4).event.includes('高阶'));
console.log({captured,escaped,drift,angleErr,interpolErr,weak});
