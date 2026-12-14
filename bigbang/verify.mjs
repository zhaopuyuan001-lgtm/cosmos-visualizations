// Run with node bigbang/verify.mjs. Test the exact inline code used by the page.
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import assert from 'node:assert/strict';
const html = readFileSync(new URL('./index.html',import.meta.url),'utf8');
const core = html.slice(html.indexOf('var CMB ='),html.indexOf('// Early structure:'));
const {universe,atK,T0,D,year,N,historyT} = runInNewContext(core+'\n;({universe,atK,T0,D,year,N,historyT})');
const near=(v,ref,tol)=>assert.ok(Math.abs(v-ref)<tol, v+' vs '+ref);
for (let i=1;i<=N;i++){
 const u=historyT[i-1], v=historyT[i];
 assert.ok(v.age>u.age && v.a>u.a && v.H>0 && v.rs>u.rs, 'physical clock '+i);
}
near(universe(0).stretch,1,1e-12);
assert.ok(!('age' in universe(.12)));
let prev;
for (let i=1250;i<=10000;i++){
 const m=universe(i/1e4);
 assert.ok(Object.values(m).every(Number.isFinite)&&m.xH>=0&&m.xH<=1&&m.trans>=0&&m.trans<=1);
 if(prev)assert.ok(m.T<prev.T && m.age>prev.age && m.a>prev.a && m.trans>=prev.trans-1e-8,'timeline '+i);
 prev=m;
}
near(prev.age/year,500e6,1);
near(atK(T0).age/year/1e9,D.age,.0001);
// Radiation era t ~ 0.74 s at kT = 1 MeV. At equality t ~ 51 kyr.
near(atK(1.16045e10).age,.74,.03);
near(universe(.52).age/year,51000,1000);
near(universe(.37).T/1e9,1,.02);
// Planck 2018 VI table 2 and independent quadrature of the sound horizon.
const ls=universe(.634);
near(ls.z,1089.92,.25);near(ls.T,2973,3);near(ls.age/year,372000,1500);
near(ls.rs,144.43,.26);near(ls.rs,D.rstar,.002);
assert.ok(universe(.606).trans<.05&&ls.trans>.3&&universe(.67).trans>.75);
const data=Buffer.from(html.match(/atob\('([a-zA-Z0-9+/=]{600000,})'\)/)[1],'base64');
assert.equal(data.length,1024*512);
let power=0,total=0;
for(let i=0;i<data.length;i++){
 const w=Math.sin(Math.PI*((i>>10)+.5)/512);
 power+=w*((data[i]-128)*3)**2;total+=w;
}
const rms=Math.sqrt(power/total);
assert.ok(rms>70&&rms<120);
console.log('Clock, recombination, sound horizon and sky passed.',{years:ls.age/year,z:ls.z,T:ls.T,rMpc:ls.rs,rmsMicroK:rms});
