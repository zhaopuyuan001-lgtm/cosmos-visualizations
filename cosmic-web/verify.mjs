// Evaluate the model embedded in the offline page.
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const src=readFileSync(new URL('index.html',import.meta.url),'utf8');
const kernel=runInNewContext(src.slice(src.indexOf('function simulation()'),src.indexOf('function display('))+'\nsimulation()', {Float32Array,Int32Array,Uint32Array,Math});
const {S,N,L,fft,cosmology,defaults,initial,mesh,forModes,window8,evolve}=kernel;
const close=(actual,expected,tolerance)=>assert.ok(Math.abs(actual-expected)<tolerance,actual+' vs '+expected);
const m=cosmology(defaults.omega),eds=cosmology(1);
close(m.age(1),13.796,.004);
close(m.D(1),1,1e-10);
close(m.D(3),1.3392,1e-4);
for(const a of [.02,.1,.5,1,2,3]){
 close(eds.D(a),a,1e-7);
 close(eds.p(a),a**1.5,1e-7);
 const h=a*1e-4;
 close((m.D(a+h)-m.D(a-h))/(2*h)*a**3*m.E(a),m.p(a),3e-6);
}
const psi=initial(defaults);
assert.deepEqual(psi,initial(defaults));
const R=new Float32Array(S),I=new Float32Array(S),re=R.slice(),im=R.slice();
// Recover the linear contrast from -div Ψ and measure the top-hat variance.
for(let axis=0;axis<3;axis++){
 for(let i=0;i<S;i++)R[i]=psi[i*3+axis];
 I.fill(0);fft(R,I,false);
 forModes((i,x,y,z)=>{
  const k=2*Math.PI/N*[x,y,z][axis];
  re[i]+=k*I[i];im[i]-=k*R[i];
 });
 fft(R,I,true);
 for(let i=0;i<S;i+=387)close(R[i],psi[i*3+axis],6e-6);
}
let var8=0;
forModes((i,x,y,z,k2)=>var8+=(re[i]**2+im[i]**2)*window8(2*Math.PI/L*Math.sqrt(k2))**2);
close(Math.sqrt(var8)/S,defaults.sigma,1e-6);
const pm=mesh(),u=new Float32Array(3*S);
pm.assign(u);pm.solve();pm.kick(u,1);assert.ok(!u.some(x=>x!==0));
for(let i=0;i<S;i++)u[3*i]=.015*Math.sin(2*Math.PI*(i%N+.5)/N);
pm.assign(u);
close(pm.rho.reduce((s,v)=>s+v,0)/S,0,3e-7);
pm.solve();const impulse=new Float32Array(3*S);pm.kick(impulse,1);
const net=[0,0,0];let d=0,r=0;
for(let i=0;i<3*S;i++){
 net[i%3]+=impulse[i];
 d+=(impulse[i]-u[i])**2;r+=u[i]**2;
}
for(const v of net)close(v/S,0,1e-7);
assert.ok(Math.sqrt(d/r)<.005);
function results(sub){
 const out=[];
 evolve(defaults,(f,init,j)=>{
  assert.ok(Number.isFinite(f.zaContrast)&&Number.isFinite(f.contrast));
  const sum=f.za.reduce((s,v)=>s+v,0);close(sum/S,0,1e-7);
  let mean=0;for(let k=3;k<f.field.length;k+=4)mean+=f.field[k];
  close(mean/S,0,1e-7);
  out.push([f.a,f.rms,f.contrast,f.zaContrast]);
  if(init)structuredClone(init,{transfer:[init.buffer]});
 },sub);
 return out
}
const coarse=results(3),fine=results(6);
assert.equal(coarse.length,17);close(coarse[0][2],coarse[0][3],1e-8);
for(const i of [8,12,16]){
 close(coarse[i][1]/fine[i][1],1,.03);
 close(coarse[i][2]/fine[i][2],1,.08);
 console.log('a, displacement RMS, PM contrast, ZA contrast (48 vs 96 steps)',coarse[i],fine[i]);
}
console.log('Box σ8',Math.sqrt(var8)/S,'D(3)',m.D(3),'age (Gyr)',m.age(1));
