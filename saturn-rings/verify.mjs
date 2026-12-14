// Tests run directly against the model embedded in index.html.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const page=readFileSync(new URL('index.html',import.meta.url),'utf8');
const src=page.slice(page.indexOf('// Orbital model.'),page.indexOf('// Orthographic planet'));
const {GM,TAU,R21,nM,PERIOD,frequencies,resonance,forcing,envelope,streamline,region,viewAt}=runInNewContext(src+
 '\n;({GM,TAU,R21,nM,PERIOD,frequencies,resonance,forcing,envelope,streamline,region,viewAt})');
function near(a,b,eps=1e-8){assert.ok(Math.abs(a-b)<eps, a+' versus '+b+' ± '+eps)}
near(resonance(false),Math.cbrt(GM/(2*nM)**2));
near(R21,117555.8,.6); // Spitale & Porco (2010), independent occultation fit
const {n,k}=frequencies(R21);
near(2*(n-nM),k,1e-16);
for(const r of [75000,92000,R21,136504]){
 const d=.15,N=frequencies(r);
 const derivative=(frequencies(r+d).n**2-frequencies(r-d).n**2)/(2*d);
 near((r*derivative+4*N.n**2)/N.k**2,1,1e-8);
 near(forcing(r).F/forcing(r,true,512).F,1,1e-12)
}
const force=forcing(R21);
near(envelope(force,120*PERIOD)/envelope(force,60*PERIOD),2);
near(envelope({...force,F:0},120*PERIOD),0);
// Off resonance the driven displacement must be bounded, even at long times.
for(const delta of [-900,900]){
 const off=forcing(R21+delta);
 const bound=2*Math.abs(off.F/(off.k*off.k-off.w*off.w));
 assert.ok(envelope(off,200*PERIOD)<=bound && bound<envelope(force,200*PERIOD));
}
console.log('2:1 ILR',R21,'km. Orbital period',PERIOD/3600,'h.');
for(const d of [17.5,21]){
 const a=streamline(d),b=streamline(d,.00625),zero=streamline(d,.0125,0);
 assert.ok(a.err<2e-10 && b.err<a.err/8);
 const dx=Math.max(...a.data.map((v,i)=>Math.abs(v-b.data[i])));
 assert.ok(dx<.0001);
 assert.ok(zero.data.every(v=>Math.abs(v-d)<1e-8));
 const peaks=[];
 for(let i=1;i<a.Y-55;i++)if(a.data[i]>a.data[i+1]&&a.data[i]>=a.data[i-1])peaks.push(i);
 assert.ok(peaks.length>=3);
 const step=(peaks.at(-1)-peaks[0])/(peaks.length-1);
 near(step/(3*Math.PI*d),1,.04);
 console.log('Gap',2*d,'km. Spacing',step,'km. Max |Δx|',dx,'km. Relative Jacobi drift',a.err)
}
assert.equal(region(133584),5);assert.equal(region(136504),6);
assert.equal(region(136523),4);assert.equal(region(136486),4);
for(let i=0;i<=1200;i++){
 const s=viewAt(i/1200);
 assert.ok(s.half>100 && s.pitch>.05 && s.roll<.4);
 assert.ok(Object.values(s).every(Number.isFinite));
}
