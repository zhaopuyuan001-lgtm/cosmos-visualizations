import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const src=readFileSync(new URL('index.html',import.meta.url),'utf8').split('<script>')[1].split('// END PHYSICS')[0];
runInNewContext(src+`
function near(x,y,eps){assert.ok(Math.abs(x-y)<eps,[x,y,eps].join(' / '))}
near(solarDayOf(A0),24,.00001);
near(monthOf(A0),27.32,.05);
near(A0/RE,60.34,.01);
// Geological reconstructions used for distance, with independent checks on the resulting solar days.
for(const [p,t,distance,day,err] of [[.205,-2.46,321800,16.9,.2],[.375,-1.48,333560,18.12,.19],[.55,-.62,370946,21.9,.4],[.71,0,384400,24,.00001]]){
 near(ageAt(p),t,1e-8);
 near(aCal(t),distance*1000,.1);
 near(solarDayOf(aCal(t)),day,err)
}
near((aCal(0)-aCal(-1e-6))/1000,.0382,1e-6);
near((aCal(1e-6)-aCal(0))/1000,.0382,1e-6);
near(T_CRASH,-1.548,.001);
assert.ok(aNaive(-2.46)===0);
const energy=a=>spinEnergy(a)+orbitalEnergy(a);
let prev=aCal(-4.5);
for(let k=1;k<=12000;k++){
 const a=aCal(ageAt(k/12000));
 assert.ok(a>prev && a>rocheF && a<AF);
 assert.ok(energy(a)<energy(prev));
 near((Lorb(a)+CE*omOf(a))/LTOT,1,2e-15);
 prev=a;
}
const watts=(energy(A0-10)-energy(A0+10))*ADOT0/(20*YR);
near(watts/dissipation(A0,ADOT0),1,1e-6);
near(watts,3.16e12,1e10);
near(omOf(AF)/nOf(AF),1,1e-12);
near(monthOf(AF),47.2,.05);
near(rocheF/RE,2.88,.01);
near(moonMax(aCal(ageAt(.87))),sunMin,1e-12);
assert.ok(moonMax(aCal(.73))>sunMin && moonMax(aCal(.8))<sunMin);
console.log('Conservation, monotonic recession, geology and eclipse checks passed.',{watts,AF:AF/RE,threshold:eclipseT,solarDiameter:angularMinutes(sunMin)});
`,{assert,console});
