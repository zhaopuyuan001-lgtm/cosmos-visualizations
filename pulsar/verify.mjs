// Test the equations actually shipped to the browser.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('index.html',import.meta.url),'utf8');
const block=id=>html.split('<script id="'+id+'">')[1].split('</script>')[0];
const near=(x,y,d)=>assert.ok(Number.isFinite(x)&&Math.abs(x-y)<=d,x+' vs '+y+' ± '+d);
const {CAT,derived,makeProfile,dmDelayMs,sdAnalytic,YR}=Function(block('physics')+';return {CAT,derived,makeProfile,dmDelayMs,sdAnalytic,YR}')();
const {P,Pd,DM}=CAT[0],a=derived(P,Pd);
near(a.Rlc,1593.63,.01);near(a.tau,1257,.2);near(a.Edot/1e38,4.46,.005);
near(dmDelayMs(DM,1.2)-dmDelayMs(DM,1.6),71.558,.001);
for(const i of [0,1,2,4]){
 const {P,Pd}=CAT[i],K=P*Pd;
 let y=P;const dt=3000*YR/5000;
 for(let j=0;j<5000;j++)y+=dt*K/(y+dt*K/(2*y));
 near(y,sdAnalytic(P,K,3,3000*YR),1e-8);
 near((sdAnalytic(P,K,3,1e8)-sdAnalytic(P,K,3,-1e8))/2e8,Pd,2e-18)
}
const beam=(a,z)=>makeProfile(a,z,.15,1,2048);
const ortho=beam(Math.PI/2,Math.PI/2),axial=beam(0,.2);
for(let i=0;i<1024;i++){
 near(ortho[i],ortho[i+1024],1e-11);near(axial[i],axial[0],1e-14)
}
assert.ok(ortho[512]<1e-6&&ortho[0]>.9);
console.log('Spin, dispersion, pulse symmetry and aligned-rotator limits passed.');
