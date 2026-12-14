// Run against the model embedded in the standalone HTML.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const source=readFileSync(new URL('index.html',import.meta.url),'utf8');
const a=source.indexOf('// Model.'), b=source.indexOf('// Catalogue and stellar colours.');
assert(a>0&&b>a);
const {model,clock,integrate,PC,YRS,MSUN,spin}=runInNewContext(
 source.slice(a,b)+';({model,clock,integrate,PC,YRS,MSUN,spin})');
const near=(x,y,err=1e-8)=>assert(Math.abs(x-y)<=err,`${x} vs ${y} (tolerance ${err})`);
near(clock(0),0);near(clock(1),972);
for(let i=1;i<=10000;i++)assert(clock(i/1e4)>clock((i-1)/1e4));
for(const [p,day,V] of [[0,0,-4.8],[.078,23,-4],[.15,135,-1.45],[.245,642,6]]){
 const m=model(clock(p));
 near(m.t*365.25,day);near(m.mv,V);
 near(m.MV,V-13.10514997832);
}
assert.equal(model(2).mv,null);
const now=model(972);
near(now.r,1.5);near(now.wind,1.18);near(now.angle,5.15662,1e-5);
near(spin(940).period,33.4033474094);// P, Pdot and I imply 4.459, while the paper tabulates 4.53.
near(spin(940).power/1e38,4.45892834226);
for(const t of [1,10,100,500,940,972]){
 const m=model(t),u=model(t-.001),v=model(t+.001);
 const E=m=>.5e45*(2*Math.PI*1000/m.period)**2;
 near((E(u)-E(v))/(.002*YRS)/m.power,1,1e-6);
 near((v.r-u.r)/.002*PC/YRS/1e5/m.v,1,1e-6);
 near((v.wind-u.wind)/.002*t/m.wind,1.264,1e-6);
 assert(m.r>m.wind&&m.wind>0&&v.period>u.period);
}
for(const [E51,Mej,n0] of [[.1,4.6,.1],[1,10,1],[10**-.1,2,100],[10**.48,1,.001],[10**-1.3,20,100]]){
 const input={E51,Mej,n0},s=integrate(input),fine=integrate(input,6400);
 near(s.v0,Math.sqrt(2*E51*1e51/(Mej*MSUN)),1e-6);
 let max=0,prev=0;
 for(let i=0;i<=180;i++){
  const t=10**(i/30),row=s.at(t),ref=fine.at(t);
  assert(row.R>prev&&row.v>0&&row.Eth>=0&&row.eta>=0&&row.eta<=1);
  prev=row.R;max=Math.max(max,Math.abs(row.R/ref.R-1),Math.abs(row.v/ref.v-1));
  assert((row.Eth+.5*(row.Msw+s.Mej)*row.v**2)/s.E0<1.0003);
 }
 assert(max<.0001,'thin-shell convergence '+max);
 console.log({E51,Mej,n0,radiusPcAt972:s.at(972).R/PC,maxRelativeChange:max});
}
console.log('Clock, photometry, geometry, derivatives and thin-shell convergence passed.');
