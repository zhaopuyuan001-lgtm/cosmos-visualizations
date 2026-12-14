import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const js=readFileSync(new URL('index.html',import.meta.url),'utf8').split('// Model start')[1].split('// Model end')[0];
const {ray,orbit,critical,lookup,ell,pi,polar,distance}=runInNewContext(js+';({ray,orbit,critical,lookup,ell,pi,polar,distance})');
assert.ok(Math.abs(2*ell(1,.5)-3.371500709625192)<1e-12);
let worst=0,worstMap=0,worstNorm=0,n=0;
for(const L of [0,.25,1.5]){
 let last=Infinity;
 for(let j=0;j<=240;j++){let v=distance(j/240,L);assert.ok(v<last);last=v}
 for(const l of [6,2,.37,0,-.37,-2,-6]){
  const axis=polar(l,L),tab=lookup(l,L);
  assert.equal(ray(l,axis,L).side,0);
  assert.ok(Math.abs(critical(l,L)-critical(-l,L))<1e-12);
  for(const t of [.05,.20,.38,.7,1.05,1.36,1.77,2.2,2.88,3.11,axis-.012,axis+.012]){
   const a=ray(l,t,L),mirror=ray(-l,pi-t,L),o=orbit(l,t,L,.004);
   assert.equal(a.side,t<axis?-1:1);
   assert.equal(a.side,-mirror.side);
   assert.ok(Math.abs(a.phi-mirror.phi)<1e-8);
   assert.equal(a.side,o.side,"l="+l+" L="+L+" t="+t+" "+a.phi+" "+o.phi);
   worstNorm=Math.max(worstNorm,o.err);
   // orbit stops near 10a; add the exact tail from that radius using
   // an independent Simpson integral in u=atan(1/x).
   let sum=0;const x=o.l;
   const f=Math.atan(1/(Math.abs(x)-L));
   for(let i=0;i<=128;i++){
    const u=f*i/128;
    sum+=(i===0||i===128?1:i%2?4:2)*a.b/Math.sqrt(1-(a.b*Math.sin(u))**2)
   }
   const phi=o.phi+sum*f/384;
   worst=Math.max(worst,Math.abs(a.phi-phi));
   const q=2047*(1+Math.log(Math.abs(t-axis)/(t<axis?axis:pi-axis))/13);
   const k=Math.floor(q)+(t<axis?0:2048),u=q%1;
   worstMap=Math.max(worstMap,Math.abs(a.phi-tab[k]*(1-u)-tab[k+1]*u));n++
  }
 }
}
console.log({n,worst,worstNorm,worstMap});
assert.ok(worst<.003 && worstNorm<1e-5 && worstMap<.001);
