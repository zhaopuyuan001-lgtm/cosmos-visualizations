import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const html=readFileSync(new URL('index.html',import.meta.url),'utf8');
const src=html.split('<script>')[1].split('// END PHYSICS')[0];
const {state,voyages,norm,diff,alignMetric,swing}=runInNewContext(src+';({state,voyages,norm,diff,alignMetric,swing})');
const near=(a,b,tol)=>assert.ok(Math.abs(a-b)<tol,a+' vs '+b);
// Held-out JPL Horizons 5 min samples from COMMAND=-32/-31, 500@10, J2000 ecliptic, KM-S.
for(const [id,jd,x,y,z,vx,vy,vz] of [
 [-32,2444063.482638889,-586949582.1653439,537614094.8919944,10953490.58948183,-13.96160846,5.59466016,-.96116379],
 [-31,2443937.482638889,-480958517.889628,627215892.9073254,8185099.194014251,-16.73547696,11.14864205,-.00521709],
 [-32,2444842.482638889,-1404999993.698245,-291741229.9087943,60926469.94101553,-15.25071159,-19.08997263,.78630849],
 [-32,2446454.482638889,-549333157.7708402,-2806423316.361777,-3284577.011465311,7.19859255,-16.70963176,-.49512356]
]){
 const a=state(id,jd);
 assert.ok(norm(diff(a.r,[x,y,z]))<.2);
 assert.ok(norm(diff(a.v,[vx,vy,vz]))<.0002);
}
// NASA NSSDC closest-approach table, UTC rounded to minutes (TDB differs by <1 min here).
const ca=[['1979-07-09T22:30',10.11,71398],['1981-08-26T03:25',2.67,60330],['1986-01-24T18:00',4.19,25559],['1989-08-25T03:57',1.18,24760],['1979-03-05T12:05',4.89,71398],['1980-11-12T23:46',3.09,60330]];
for(const m of voyages){
 for(let i=1;i<=12000;i++)assert.ok(m.time(i/12000)>m.time((i-1)/12000));
 near(m.time(1),2447892.5,1e-5);
 for(const e of m.encounters){
  const [iso,radius,k]=ca.shift();
  near(e.jd,Date.parse(iso+'Z')/86400000+2440587.5,7/1440);
  near(e.jd,m.time(e.p),1e-7);
  assert.ok(e.distance(e.jd-.0005)>e.near && e.distance(e.jd+.0005)>e.near);
  const err=e.near/(radius*k)-1;
  assert.ok(Math.abs(err)<(e.i===4?.16:.05));
  assert.equal(e.after>e.before,e.i!==4);
  console.log(m.id,iso,'model vs mission center distance', (100*err).toFixed(2)+'%','speed',e.before.toFixed(2),e.after.toFixed(2));
 }
}
for(const sign of [-1,1])for(const u of [3,9.5,19])for(const rp of [8e4,1.5e6]){
 const {vin,vout,d,delta}=swing(u,rp,sign);
 near(norm(diff(vout,[0,13.06])),u,1e-9);
 near((norm(vout)**2-norm(vin)**2)/2,delta,1e-8);
 assert.ok(sign*delta>0 && d>0 && d<Math.PI);
}
near(alignMetric(1977),0,1e-9);
assert.ok(alignMetric(2000)>30);
