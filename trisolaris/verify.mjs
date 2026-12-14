import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('./index.html',import.meta.url),'utf8');
const p=Function(source.split('// PHYSICS')[1].split('// SCENE')[0]+';return physics')();
let checks=0;
function ok(test,message){assert(test,message);checks++}
const angular=(s,m)=>m.reduce((z,b,i)=>z+b*(s[4*i]*s[4*i+3]-s[4*i+1]*s[4*i+2]),0);
const err=(q,r)=>Math.max(...q.samples.map((s,i)=>p.dist(s,r.samples[i])));
const rows=[];
for(let id=0;id<10;id++){
 const q=p.experiment(id),r=p.experiment(id,.0009),s0=q.samples[0];
 const change=err(q,r),angular0=angular(s0,q.m);
 ok(q.drift<1e-8,'energy '+id);
 ok(change<(id===8?.00001:1e-7),'convergence '+id);
 for(let j=0;j<=q.n;j+=16){
  const s=q.samples[j];
  ok(Math.abs(angular(s,q.m)-angular0)<1e-9,'angular momentum '+id);
  for(let k=0;k<4;k++){
   const com=q.m.reduce((x,m,i)=>x+m*s[4*i+k],0);
   ok(Math.abs(com)<1e-9,'centre or momentum '+id)
  }
  if(id===0)ok(Math.abs(p.dminF(s,3)-1)<1e-9,'equilateral');
  if(id===1)ok(Math.hypot(s[0],s[1])<1e-9,'centre star');
  if(id===2){
   const next=p.at(q,(j/q.n+1/3)%1);
   const d=Math.min(Math.hypot(next[4]-s[0],next[5]-s[1]),Math.hypot(next[8]-s[0],next[9]-s[1]));
   ok(d<1e-8,'choreography')
  }
  if(id===9){
   const t=p.temp(s);
   ok(t>280&&t<750,'temperature');
   ok(Math.abs((p.temp(s,.3)/t)**4-.7)<1e-10,'albedo');
   ok(Math.hypot(s[12]-r.samples[j][12],s[13]-r.samples[j][13])<1e-6,'planet convergence')
  }
 }
 if(id<8)ok(q.closure<1e-8,'closure '+id);
 if(id===8){
  const dtwin=err(q.twin,r.twin);
  ok(dtwin<.0001,'twin convergence');
  const initial=p.dist(s0,q.twin.samples[0]),final=p.dist(q.samples.at(-1),q.twin.samples.at(-1));
  ok(Math.abs(initial-1e-5)<1e-12&&final>.5,'separation');
  console.log({initial,final,dtwin})
 }
 rows.push({id,drift:q.drift.toExponential(2),closure:id<8?q.closure.toExponential(2):'-',change:change.toExponential(2)})
}
console.table(rows);
console.log('Checks passed',checks)
