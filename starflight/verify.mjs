// Exercise the embedded physical model directly; no downloaded data or browser required.
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
import assert from 'node:assert/strict';
const s=readFileSync(new URL('index.html',import.meta.url),'utf8');
const a=s.indexOf('// Stellar data and spectral response.'),b=s.indexOf('const gl=canvas.getContext',a);
assert(a>0 && b>a);
const {END,EARTH,G,HALF,journey,aberr,observe,boost,named,vega,PC,N,finite,input,lens}=runInNewContext(
 s.slice(a,b)+';({END,EARTH,G,HALF,journey,aberr,observe,boost,named,vega,PC,N,finite,input,lens})',{atob});
const near=(v,ref,tol=1e-8)=>assert(Math.abs(v-ref)<=tol,`${v} vs ${ref} (${tol})`);
assert.equal(N,86010);assert.equal(finite,80693);
assert(input.every(Number.isFinite));
near(END,6.440029,.000001);near(EARTH,26.867667,.000001);
near(journey(HALF).x,12.5);near(journey(HALF).beta,.99741016,1e-8);
near(journey(END).x,25);near(journey(END).beta,0);
// The acceleration changes sign at the midpoint. Use a smaller interval there.
for(let i=1;i<200;i++){
 const h=i===100?1e-6:1e-5,tau=i*END/200,u=journey(tau-h),p=journey(tau),v=journey(tau+h),q=journey(END-tau);
 near(p.x+q.x,25);near(p.t+q.t,EARTH);
 near((v.x-u.x)/(v.t-u.t),p.beta,2e-8);
 if(i!==100){
  near((v.t-u.t)/(2*h),p.gamma,2e-8);
  near((v.chi-u.chi)/(2*h),tau<HALF?G:-G);
 }
}
for(const beta of [0,.5,.9,journey(HALF).beta,.9999]){
 const m=boost(beta,0);
 const front=aberr([0,0,1],m),rear=aberr([0,0,-1],m);
 near(front[1]*rear[1],1);
 for(let i=0;i<=200;i++){
  const x=i*Math.PI/200,v=[Math.sin(x),0,Math.cos(x)];
  const [u,D]=aberr(v,m),[w,d]=aberr(u,boost(-beta,0));
  near(Math.hypot(...u),1);near(D*d,1);near(w[0],v[0]);near(w[2],v[2]);
  if(i>0&&i<200)near(Math.tan(Math.acos(u[2])/2),Math.tan(x/2)*Math.exp(-m.chi),1e-6);
 }
}
near(Math.acos(aberr([1,0,0],boost(.9,0))[0][2])*180/Math.PI,25.84193,1e-5);
const start=observe(vega,journey(0)),end=observe(vega,journey(END));
near(start.mag,.03,1e-5);
near(start.distance,7.6787*PC,2e-6);near(start.distance-end.distance,25);
near(end.mag-start.mag,5*Math.log10(end.distance/start.distance));
assert(end.distance>0 && end.distance<.05);
for(const [key,[i,,dist]] of Object.entries(named)){
 if(!i)continue;
 const at=observe(i,journey(0)),mid=observe(i,journey(HALF));
 assert(Number.isFinite(mid.mag)&&mid.flux>0);
 near(mid.temp/at.temp,mid.D);
 if(dist<1e5){
  const separation=Math.sqrt((dist*PC)**2+12.5**2-25*dist*PC*at.n[2]);
  near(mid.distance,separation,.0002);
 }
 const [x,y]=lens(1400,900,0,0,1).project(at.v);
 near(Math.hypot(x-700,y-345.6),at.theta*Math.PI/180*1400/2.67,1e-4);
}
const alt=named.Altair[0],peak=observe(alt,journey(HALF));
assert(peak.theta>70 && peak.apparent<6);
console.log({sources:N,finite,properYears:END,earthYears:EARTH,vegaFinalLY:end.distance,altairRest:peak.theta,altairShip:peak.apparent});
console.log('Catalogue, clock derivatives, inverse boosts, angular projection and distance law passed.');
