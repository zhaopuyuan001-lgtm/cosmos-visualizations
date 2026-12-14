// Run node milkomeda/verify.mjs. Check the physics as embedded, independently of the GPU.
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const source=readFileSync(new URL('index.html',import.meta.url),'utf8');
const a=source.indexOf('// Dynamics.'),b=source.indexOf('const gl=canvas.getContext',a);
assert.ok(a>0&&b>a);
const model=runInNewContext(source.slice(a,b)+'\n;({N,DT,orbits,disks,KMS,clock,progress,nuclei,sunPath,particle,force,stellarIC,fraction,GM})');
const {N,DT,orbits,disks,KMS,clock,progress,nuclei,sunPath,particle,force,stellarIC,fraction,GM}=model;
const near=(x,ref,e)=>assert.ok(Math.abs(x-ref)<e,x+' vs '+ref);
near(clock(0),0,1e-9);near(clock(1),10,1e-9);
for(let i=1;i<=10000;i++)assert(clock(i/1e4)>clock((i-1)/1e4));
for(let i=0;i<=100;i++)near(progress(clock(i/100)),i/100,1e-9);
near(GM[0]*fraction[0]+GM[1]*fraction[1],0,1e-6);
for(let i=0;i<2;i++){
 const [p,v]=particle(i,8.2,1.22);
 near(Math.hypot(...p),8.2,1e-9);
 near(v.reduce((s,x,k)=>s+x*p[k],0),0,1e-8);
 near(Math.hypot(...v)**2,8.2**2*force(disks[i],8.2**2),1e-8);
}
// Conservative control: specific energy and angular momentum remain constant without drag.
const control=nuclei(26,0), energy=(o,i)=>{
 const r=o.dist[i],v=o.state(i*DT).v*KMS;
 return .5*v*v-disks.reduce((s,g)=>s+g.halo/Math.hypot(r,g.eh)+g.bulge/Math.hypot(r,g.eb),0);
};
const angular=(o,i)=>o.R[i*4]*o.R[i*4+3]-o.R[i*4+1]*o.R[i*4+2];
for(let i=0;i<=N;i+=20){
 near(energy(control,i)/energy(control,0),1,1e-6);
 near(angular(control,i)/angular(control,0),1,1e-7);
}
for(const o of orbits){
 near(o.state(0).r,780,1e-9);near(o.state(0).vr,-110,1e-9);
 const ref=nuclei(o.vt,.014,8);
 const maxError=Math.max(...ref.dist.map((d,i)=>Math.abs(o.dist[i]-d)));
 assert(maxError<.001&&ref.merged===o.merged);
 for(let i=1;i<=N;i++){
  assert(angular(o,i)<=angular(o,i-1)+1e-5);
  assert(energy(o,i)<=energy(o,i-1)+.01);
 }
 const sun=sunPath(o);
 let sunRadius=0;
 for(let t=0;t<=10;t+=.02){
  const s=o.state(t),p=sun(t);
  assert(p.every(Number.isFinite));
  sunRadius=Math.hypot(p[0]-s.x*fraction[0],p[1]-s.y*fraction[0],p[2]);
  if(t<1)near(sunRadius,8.2,.1);
 }
 console.log({vt:o.vt,firstGyr:o.near[0],pericentreKpc:o.state(o.near[0]).r,mergedGyr:o.merged,maxErrorKpc:maxError});
}
assert(orbits[0].merged>orbits[0].near[1]&&orbits[1].merged===null);
assert(orbits[0].state(orbits[0].near[0]).r<30&&orbits[1].state(orbits[1].near[0]).r>130);
const ic=orbits.map(o=>stellarIC(o,4096));
for(let i=0;i<ic[0].length;i++)if(i%6!==4)assert.equal(ic[0][i],ic[1][i]);
console.log('Physical clock, convergence, paired initial states, test particle and conservation checks passed.');
