// Audit the physics in the shipped single-file page without a duplicate implementation.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('./index.html',import.meta.url),'utf8');
const model=source.split('// SI constants')[1].split('// Procedural WebGL2')[0];
const api=Function('// SI constants'+model+'\nreturn {T0,Om,Ol,H,logA,cmb,epochAt,life,hawking,hole,cases,gal,dwarf,dwarfBirth,stay,clock,atYears,deflect}')();
const {T0,Om,Ol,H,logA,cmb,epochAt,life,hawking,hole,cases,gal,dwarf,dwarfBirth,stay,clock,atYears,deflect}=api;
function close(x,y,tolerance=1e-9){
 assert.ok(Number.isFinite(x)&&Math.abs(x-y)<=tolerance*Math.max(1e-300,Math.abs(y)),x+' != '+y);
}
close(cmb(0),T0);
for(const t of [1e8,1e10,1e11,7e11]){
 const dt=1e4;
 close((logA(t+dt)-logA(t-dt))/(2*dt),H*Math.sqrt(Om*Math.exp(-3*logA(t))+Ol),1e-7);
 close(epochAt(cmb(t)),t);
}
close(cmb(epochAt(T0/2)),T0/2);
close(dwarf(dwarfBirth).temp,12000);
for(const t of [2.0001e13,2.5e13,1e15]){
 const wd=dwarf(t);close((wd.temp/12000)**4,wd.L);close(wd.wave*wd.temp,2897.772);
}
close(gal.escape/gal.relax,100);
close(stay(gal.escape,gal.escape),1/Math.E);
close(stay(1e101,Infinity),1);
close(stay(1e36*Math.LN2,1e36),.5);
close(life(1),2.096e67,.001);close(hawking(1),6.17e-8,.001);
for(const h of cases){
 close(cmb(h.start),h.T);close(hawking(10*h.m),h.T*.1);close(life(10*h.m),h.tau*1000);
 close(hole(.875*h.tau,h).left,.5);close(hole(.875*h.tau,h).T,2*h.T);
 assert.equal(hole(h.stop,h).T,null);
 assert.equal(clock(0,h),0);close(clock(1,h),1e101);
 let prev=-1;
 for(let i=0;i<=24000;i++){
   const p=i/24000,t=clock(p,h);
   assert.ok(t>prev&&Number.isFinite(t),'clock at '+p);prev=t;
   if(i%127===0)assert.ok(Math.abs(atYears(t,h)-p)<1e-7);
 }
 for(const t of [dwarfBirth,h.start,h.stop,h.tau*.875,1e36])close(clock(atYears(t,h),h),t);
 console.log(h.m+' solar masses, CMB match '+h.start.toExponential(4)+' yr, lifetime '+h.tau.toExponential(4)+' yr');
}
assert.equal(deflect(1),null);
for(const b of [1.00001,1.02,1.25,2,10,30]){
 assert.ok(deflect(b)>deflect(b*1.1));
 close(deflect(b),deflect(b,4096),.00025);
}
// Leading-order weak lensing deflection 4GM/(b c²).
close(deflect(10000,4096),4/(30000*Math.sqrt(3)),.0002);
console.log('Expansion, cooling, escape, decay, evaporation, ray bending and clock passed.');
