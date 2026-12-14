// node verify.mjs • exercise the exact inline code shipped in the page.
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { performance } from 'node:perf_hooks';

const html = readFileSync(new URL('./index.html', import.meta.url), 'utf8');
const physics = html.match(/<script\b[^>]*\bid=["']physics["'][^>]*>([\s\S]*?)<\/script>/i);
assert.ok(physics, 'Missing inline physics script');
const T = Function(physics[1] + '\nreturn Tides;')();
const n = 12000, start = performance.now(), run = T.run(n);
const ms = Math.round(performance.now() - start);
const { frames, core, dt, duration } = run;
const norm = (v, i = 0) => Math.hypot(v[i], v[i+1], v[i+2]);
const distance = (x,y,i=0,j=i) => Math.hypot(x[i]-y[j],x[i+1]-y[j+1],x[i+2]-y[j+2]);
const energy = c => 0.5 * (norm(c,3)**2 + T.V**2 * Math.log(norm(c)**2+T.Rc**2));
const quantile = (s,q) => s[Math.floor(s.length*q)];
assert.equal((frames.length-1)*dt,duration);
assert.equal(core.length,frames.length);
assert.equal(core[0][6],T.M0);
assert.ok(Math.abs(norm(core[0])-T.R0)<1e-10);
const out = new Float32Array(6*n);
const init = T.initial(n,23);
assert.deepEqual(frames[0],new Float32Array(init));
assert.notDeepEqual(frames[0].slice(0,6),new Float32Array(T.initial(1,24)));
const radii = new Float64Array(n);
for(let i=0;i<init.length;i+=6) {
  const r=distance(init,core[0],i,0), v=distance(init,core[0],i+3,3);
  radii[i/6]=r;
  assert.ok(r<=6*T.A && v*v<2*T.G*T.M0/Math.hypot(r,T.A));
}
// Conditional Plummer CDF over 0..6a.
radii.sort();
for(const f of [.1,.5,.9]) {
  const r=quantile(radii,f);
  assert.ok(Math.abs((r/Math.hypot(r,T.A))**3/(36/37)**1.5-f)<.02);
}

let nodes=0, minima=[];
for(let j=0;j<frames.length;j++) {
  const c=core[j], frame=frames[j];
  assert.ok(c instanceof Float64Array && c.length===8 && c.every(Number.isFinite));
  assert.ok(frame instanceof Float32Array && frame.length===n*6 && frame.every(Number.isFinite));
  assert.ok(c[6]>0 && c[7]===T.A && c[0]*c[4]-c[1]*c[3]<0);
  if(j>0) {
    const prev=core[j-1];
    assert.ok(c[6]<=prev[6]);
    // The center loses energy to dynamical friction. Tracer energy is time dependent.
    assert.ok(energy(c)<=energy(prev)+.01);
    if(prev[2]*c[2]<0)nodes++;
    if(j+1<core.length && norm(c)<norm(prev) && norm(c)<norm(core[j+1])) minima.push(j*dt);
  }
  assert.deepEqual(T.at(run,j*dt,out),c);
  assert.deepEqual(out,frame);
}
assert.ok(nodes>=3 && minima.length>=3);
assert.ok(Math.abs(minima[0]-.226)<dt && Math.abs(minima[1]-.637)<dt);
assert.ok(core.at(-1)[6]/T.M0<1e-4);

// A seek can cross the full simulation in either direction without replay.
const seek=.6351, copy=T.at(run,seek,out), saved=out.slice();
for(const t of [3,.15,-2,1.14,2.0,.2]) {
  const c=T.at(run,t,out);
  assert.ok(c.every(Number.isFinite) && out.every(Number.isFinite));
  if(t<0 || t>duration) assert.deepEqual(out,t<0?frames[0]:frames.at(-1));
}
assert.deepEqual(T.at(run,seek,out),copy);
assert.deepEqual(out,saved);
const eps=1e-6, before=new Float64Array(out.length), after=before.slice();
T.at(run,seek-eps,before);T.at(run,seek+eps,after);
for(let i=0;i<out.length;i+=6) for(let k=i;k<i+3;k++) {
  assert.ok(Math.abs(out[k+3]-(after[k]-before[k])/(2*eps*T.U))<.001);
}

const count=1600, fine=T.run(count,23,48), coarse=T.run(count,23,12);
function differences(a,b){
  const d=new Float64Array(count);
  for(let k=0;k<d.length;k++) d[k]=distance(a.frames.at(-1),b.frames.at(-1),6*k);
  d.sort();
  return [.5,.9,.99].map(f=>+quantile(d,f).toFixed(5));
}
const half=differences(run,fine), full=differences(coarse,run);
assert.ok(full[0]/half[0]>3.5 && full[0]/half[0]<4.5 && half[0]<.025 && half[1]<.3);
assert.ok(Math.max(...core.map((c,j)=>distance(c,fine.core[j])))<.001);
const repeat=T.run(8,23);
assert.ok(repeat.frames.every((f,i)=>f.every((x,j)=>x===frames[i][j])));

const vR=[],vPhi=[];
const last=frames.at(-1);
for(let i=0;i<last.length;i+=6){
  const x=last[i],y=last[i+1],z=last[i+2],vx=last[i+3],vy=last[i+4],R=Math.hypot(x,y);
  if(R>6 && R<12 && Math.abs(z)<3) {
    vR.push((x*vx+y*vy)/R);
    vPhi.push((x*vy-y*vx)/R);
  }
}
function sd(a){
  const m=a.reduce((s,x)=>s+x,0)/a.length;
  return Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/a.length);
}
assert.ok(vR.length>n*.03 && sd(vR)>2*sd(vPhi));
console.log({n,frames:frames.length,durationGyr:duration,computeMs:ms,
  frameMiB:+(frames[0].byteLength*frames.length/2**20).toFixed(1),nodes,
  positionDifferencesKpc_P50_P90_P99:{'1 vs 0.5 Myr':full,'0.5 vs 0.25 Myr':half},
  finalAnnulus:{n:vR.length,sigmaR:+sd(vR).toFixed(1),sigmaPhi:+sd(vPhi).toFixed(1)}});

// Reproduce the sample counts and dispersions from the shipped decimal precision.
const csv=html.match(/<script id="catalog" type="text\/plain">([\s\S]*?)<\/script>/)[1];
const rows=csv.trim().split('\n').slice(1).map(line=>line.split(','));
assert.equal(rows.length,20000);
assert.equal(new Set(rows.map(r=>r[0])).size,rows.length);
assert.ok(rows.every(r=>/^\d+$/.test(r[0]) && r.length===8 && r.slice(1).every(x=>Number.isFinite(+x))));
assert.equal(rows.filter(r=>Math.abs(r[4])<=450&&Math.abs(r[5])<=450).length,19997);
for(const [keep,count,sigma] of [[v=>Math.abs(v)<100,7582,170.3],[v=>v>150&&v<270,9076,58.5]]){
  const velocities=rows.filter(s=>keep(+s[5])).map(s=>+s[4]);
  assert.equal(velocities.length,count);
  assert.equal(+sd(velocities).toFixed(1),sigma);
}
console.log('DR3 sample: 20,000 unique IDs, 19,997 in frame, both group dispersions verified');
