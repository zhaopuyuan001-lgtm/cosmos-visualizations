import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const js=readFileSync(new URL('index.html',import.meta.url),'utf8').split('// Model start')[1].split('// Model end')[0];
const {orbitals,radialTable,radial,prob,potential,charge,recoil,endpoint,Q,me,betaSamples,spectrum}=runInNewContext(js+';({orbitals,radialTable,radial,prob,potential,charge,recoil,endpoint,Q,me,betaSamples,spectrum})');
for(const [i,[name,n,l]] of orbitals.entries()){
 const {row,norm}=radialTable(i);
 assert.ok(Math.abs(norm-1)<1e-8);
 let mean=0,nodes=0;
 for(let j=0;j<row.length;j+=2){
  if(j){assert.ok(row[j]>row[j-2]);if(row[j+1]!==row[j-1])nodes++}
  mean+=row[j]/(row.length/2)
 }
 assert.equal(nodes,n-l-1);
 assert.ok(Math.abs(mean-(3*n*n-l*(l+1))/2)<.001);
}
assert.equal(radial(1,2),0);assert.equal(radial(4,6),0);
assert.equal(charge(['u','u','d']),1);assert.equal(charge(['u','d','d']),0);
assert.equal(charge(['u','-d']),1);assert.equal(charge(['s','-s']),0);
for(let i=20;i<160;i++)assert.ok(potential(i/100)<potential((i+1)/100));
assert.ok(Math.abs(endpoint-.78158)<.00002);
for(const c of [-1,-.34,0,.9,1])for(let j=0;j<=100;j++){
 const t=endpoint*j/100,rec=recoil(t,c);
 assert.ok(Math.abs(t+rec.nu+rec.proton-Q)<1e-10);
 assert.ok(Math.abs(Math.hypot(rec.electron+c*rec.nu,rec.nu*Math.sqrt(1-c*c))-rec.pp)<1e-10)
}
const hist=betaSamples(100000,42);
assert.equal(hist.reduce((s,x)=>s+x),100000);
const mean=hist.reduce((a,v,i)=>a+v*(i+.5)/38,0)/100000;
let sum=0,moment=0;
for(let j=0;j<4096;j++){const f=spectrum(endpoint*j/4096);sum+=f;moment+=f*j/4096}
console.log('7 radial norms, nodes, moments, charge, potential, beta kinematics and mean',mean,moment/sum);
assert.ok(Math.abs(mean-moment/sum)<.004);
