// Validate the equations used by the standalone page.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const page=readFileSync(new URL('index.html',import.meta.url),'utf8');
const code=page.slice(page.indexOf('// GW physics'),page.indexOf('// End GW physics'));
const {C,Z,GM,SIGMA,DAY,TMAX,clock,position,components,diffuse,setup,binary,data}=runInNewContext(code+
 '\n;({C,Z,GM,SIGMA,DAY,TMAX,clock,position,components,diffuse,setup,binary,data})');
function close(a,b,tol=1e-9){
 assert(Number.isFinite(a)&&Math.abs(a-b)<=tol*Math.max(1e-30,Math.abs(b)),a+' vs '+b);
}
let prev=-Infinity;
for(let i=0;i<=24000;i++){
 const p=i/24000,t=clock(p);
 assert(t>prev);prev=t;
 assert(Math.abs(position(t)-p)<1e-10);
}
close(clock(0),-100);close(clock(1),TMAX);
for(const t of [-1,-.01,0,1.74,39240,DAY,30*DAY])close(clock(position(t)),t);
const defaults=setup();
close(defaults.inspiral.at(-100).f,24.01,1e-4);
close(defaults.inspiral.mc,1.184845,1e-6);
close(defaults.inspiral.at(-100).h,3.33484e-23,1e-6);
for(const [a,b] of [[1.46,1.27],[1.10,1.60],[1.60,1.60],[1.10,1.10]]){
 const orbit=binary(a,b);
 close(orbit.mc,binary(b,a).mc);close(orbit.at(0).separation,24);close(orbit.at(0).f,orbit.f0);
 for(const t of [-100,-45,-4,-.6,-.02,-.001]){
  const {separation,f,cycles,h}=orbit.at(t),dt=-1e-5*t;
  close(orbit.tau(f),orbit.cut-t);
  close((separation*1e5)**3*(Math.PI*f*Z)**2,GM*(a+b)*C**3);
  close((orbit.at(t-dt).cycles-orbit.at(t+dt).cycles)/(2*dt),f,1e-7);
  const df=(orbit.at(t+dt).f-orbit.at(t-dt).f)/(2*dt);
  close(df,96/5*Math.PI**(8/3)*(GM*orbit.mz)**(5/3)*f**(11/3),1e-7);
  assert(cycles>0&&h>0);
 }
}
for(const scale of [.5,1,2]){
 const sys=setup(1.46,1.27,scale);
 assert(sys.blue.peak<sys.red.peak);
 for(const comp of components){
  const regular=diffuse(comp,scale),fine=diffuse(comp,scale,5600);
  for(const day of [.1,.5,1,2,7,14.5,30]){
   const {L,R,T}=regular.at(day*DAY);
   close(R,day*DAY/Z*comp.v*C);close(L,4*Math.PI*R*R*SIGMA*T**4);
   close(L,fine.at(day*DAY).L,.00005);
  }
 }
}
assert(data.length===19&&data.every(([day,L,lo,hi],i)=>L>lo&&lo>0&&hi>0&&(!i||day>data[i-1][0])));
console.log('Default peaks [observer days]',defaults.blue.peak/DAY,defaults.red.peak/DAY);
console.log('At 0.5 d, model / observational estimate',defaults.kn(.5*DAY).L/1.2e42);
console.log('Clock, chirp, orbital dynamics, heating/diffusion convergence and table checks passed.');
