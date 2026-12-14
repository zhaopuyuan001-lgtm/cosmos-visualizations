// Compare the exact dust solution to the independent radial geodesic,
// null-expansion and received-frequency identities over the slider range.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const src=readFileSync(new URL('index.html',import.meta.url),'utf8').split('// Physics')[1].split('// GPU')[0];
const {makeKernel,GM}=Function(src+';return {makeKernel,GM}')();
const PI=Math.PI;
let radial=0,delay=0,shell=0,horizon=0,inverse=0;
for(let j=0;j<=30;j++){
 const R=6+j/5,k=makeKernel(R);
 assert(Math.abs(k.radius(k.h)-2)<1e-13);
 assert(k.event(k.start)===0 && k.event(k.h)===2);
 assert(Math.abs(k.inner(k.h)-2)<1e-13);
 assert(k.tau(0)===0 && k.arrival(0)===0);
 assert(Math.abs(k.tau(PI)-PI*Math.sqrt(R**3/8))<1e-12);
 assert(k.g(k.h)===0 && k.arrival(k.h)===Infinity && k.photon(k.h,PI)===null);
 assert(Math.abs(k.eta(.36)-k.start)<1e-13&&Math.abs(k.eta(.72)-k.h)<1e-13);
 const d=1e-6;
 let e0=0,u0=0;
 for(let i=1;i<200;i++){
   const p=i/200,e=k.eta(p),r=k.radius(e);
   assert(e>e0);e0=e;
   inverse=Math.max(inverse,Math.abs(k.position(e)-p),Math.abs(k.etaTau(k.tau(e))-e));
   const dtau=k.tau(e+d)-k.tau(e-d);
   const v=(k.radius(e+d)-k.radius(e-d))/dtau;
   if(e<3)radial=Math.max(radial,Math.abs(v**2/(2/r-2/R)-1));
   if(e<k.h-.003){
     const du=k.arrival(e+d)-k.arrival(e-d);
     delay=Math.max(delay,Math.abs(du*k.g(e)/dtau-1));
     assert(k.arrival(e)>u0);u0=k.arrival(e);
     const em=e*.7,rph=k.photon(em,e);
     shell=Math.max(shell,Math.abs(k.tort(rph)-k.tort(k.radius(em))-k.t(e)+k.t(em)));
     assert(Math.abs(k.etaU(k.arrival(e))-e)<1e-12);
   }
   if(e>k.h){
     const chi=Math.asin(k.inner(e)*Math.sin(k.chi)/r);
     const nullDerivative=Math.cos(chi)-Math.tan(e/2)*Math.sin(chi);
     horizon=Math.max(horizon,Math.abs(nullDerivative));
     assert(k.inner(e)<r);
   }else if(e>k.start&&e<k.h){
     const x=q=>Math.asin(k.event(q)*Math.sin(k.chi)/k.radius(q));
     horizon=Math.max(horizon,Math.abs((x(e+d)-x(e-d))/(2*d)-1));
     assert(k.event(e)<=r+1e-13);
   }
 }
}
const k=makeKernel(8);
console.log({radial,delay,shell,horizon,inverse,properSeconds:k.tau(PI)*GM*10});
assert(radial<2e-6&&delay<1e-6&&shell<5e-11&&horizon<5e-8&&inverse<1e-8);
