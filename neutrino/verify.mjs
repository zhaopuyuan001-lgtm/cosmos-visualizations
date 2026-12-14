// Test the equations actually shipped to the browser.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const html=readFileSync(new URL('index.html',import.meta.url),'utf8');
const block=id=>html.split('<script id="'+id+'">')[1].split('</script>')[0];
const near=(x,y,d)=>assert.ok(Number.isFinite(x)&&Math.abs(x-y)<=d,x+' vs '+y+' ± '+d);
const {NU,SSM}=Function(block('physics')+';return {NU,SSM}')();
NU.ssmInit(SSM);
const m=NU.massMatrix(NU.NUFIT.NO),U=NU.pmns(NU.NUFIT.NO);
for(let j=0;j<3;j++)near([0,1,2].reduce((s,k)=>s+U.r[j*3+k]**2+U.i[j*3+k]**2,0),1,1e-12);
near(NU.solarPee(m,10,.05),.324,.003);
assert.ok(NU.solarPee(m,.2,.05)>NU.solarPee(m,12,.05));
for(const E of [.5,1,3,5.5,12,15]){
 const path=h=>NU.earthPath(-.94,15,h),calc=h=>NU.probSegs(m,E,path(h).segs,1,false);
 const p=calc(65),q=calc(12);
 near(path(65).L,11993.43,.01);
 near(p.reduce((x,y)=>x+y),1,1e-10);
 for(let j=0;j<3;j++)near(p[j],q[j],.002)
}
const L=NU.skLayout();NU.skCalibrate(L);
const event=type=>NU.skSim(L,{type,T:800,v:[0,0,0],d:[1,0,0]},20261102,0);
for(const type of ['mu','e']){
 const r=event(type);
 assert.ok(Math.min(...r.th)>50&&Math.min(...r.th)<90);
 near(r.pe.reduce((x,y)=>x+y),r.st.pe,0)
}
const SN=NU.SN87;
assert.deepEqual([SN.KII.length,SN.IMB.length,SN.BAK.length],[16,8,5]);
near(SN.KII[11][0],12.439,1e-9);near(SN.BAK.at(-1)[0],9.099,1e-9);
console.log('Flavor conservation, path convergence, PMT counts and event tables passed.');
