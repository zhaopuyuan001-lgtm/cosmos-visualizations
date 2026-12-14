// Run with Node from any directory. Only the site's embedded numerical kernel is evaluated.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const page=readFileSync(new URL('index.html',import.meta.url),'utf8');
const code=page.match(/<script\b[^>]*\bid=["']physics["'][^>]*>([\s\S]*?)<\/script>/);
assert.ok(code,'No embedded physics kernel');
const L=runInNewContext(code[1]+'\n;Lens');
const near=(x,ref,tol)=>assert.ok(Math.abs(x-ref)<=tol,x+' ≠ '+ref+' ± '+tol);
const tau=2*Math.PI,rad=Math.PI/648000;

// Independent 16,384-interval quadrature reference, excluding radiation.
const {Dl,Ds,Dls,b,mass,kpc}=L.geometry(250);
near(Dl,1228.0013480145356,1e-8);
near(Ds,1787.2725642488303,1e-8);
near(Dls,1151.343294741303,1e-8);
near(b,1.1611482072910497,1e-11);
near(kpc,6.912917379079754,1e-10);
near(mass,315595038939.318,1);
for(const s of [120,220,300,400]){
  const p=L.geometry(s);
  near(p.b/b,(s/250)**2,1e-12);
  near(p.mass/mass,(s/250)**4,1e-11);
  // Independently integrate the projected SIS, M(<R) = π σ² R / G.
  near(p.mass,Math.PI*s*s*p.kpc*3.0856775814913673e16/1.3271244e11,0.01);
}
const horse=L.geometry(250,.444,2.379);
const observedMass=horse.mass*(5/horse.b)**2;
near(observedMass,5361104498554.611,100);
near(observedMass/5e12,1,.1); // Approximate 10″ diameter, Belokurov et al., arXiv:0706.2326.
near(horse.kpc*5/horse.b,29.54137458945225,1e-7);
console.log('SIS b [arcsec]',b,'R [kpc]',kpc,'projected mass [solar]',mass,'Horseshoe (5″)',observedMass);

assert.equal(L.images(0,0,b,0).length,0); // continuous ring
assert.equal(L.images(b,0,b,0).length,1); // no image at the singularity
assert.ok(Number.isNaN(L.map(0,0,b,.1).x));
for(const x of [-.3,0,.1]){
  const [ray]=L.images(x,.6,0,0);
  assert.equal(ray.x,x);assert.equal(ray.y,.6);assert.equal(ray.mu,1);assert.equal(ray.days,0);
}
const Dtime=77.39602066946273; // (1+zl) Dl Ds / (c Dls) in days per arcsec²
near(1.45*Dl*Ds/Dls*3.0856775814913673e19/299792.458/86400*rad**2,Dtime,1e-9);
for(const f of [1e-11,1e-6,.01,.37,.94,.99999999,1,1.5]){
  const q=L.images(.6*f*b,.8*f*b,b,0);
  assert.equal(q.length,f<1?2:1);
  for(const [i,p] of q.entries()){
    const sign=i===0?1:-1;
    near(p.x,.6*b*(f+sign),1e-12);
    near(p.y,.8*b*(f+sign),1e-12);
    near(p.mu*f,f+sign,1e-12);
    near(p.days,i===0?0:2*f*b*b*Dtime,1e-9);
  }
}
// The analytic caustic in Finch et al. (2002) Eq. 13. Check both sides,
// exact merging at the fold, triple merging at cusps, and image parity.
let worst=0,worstClock=0,rays=0;
function check(x,y,b,g,count){
  const images=L.images(x,y,b,g);
  assert.equal(images.length,count,JSON.stringify({x,y,b,g,images}));
  let first,previous=-1;
  for(const p of images){
    const v=L.map(p.x,p.y,b,g);
    worst=Math.max(worst,Math.hypot(v.x-x,v.y-y));rays++;
    const r=Math.hypot(p.x,p.y);
    assert.ok(r>0);
    const fermat=.5*((p.x-x)**2+(p.y-y)**2)-b*r-.5*g*(p.x*p.x-p.y*p.y);
    first??=fermat;
    worstClock=Math.max(worstClock,Math.abs((fermat-first)*Dtime-p.days));
    assert.ok(p.days>=previous);previous=p.days;
    // Direct determinant of the deflection Jacobian.
    const c=p.x/r,s=p.y/r,h=b/r;
    const det=(1-g-h*s*s)*(1+g-h*c*c)-(h*c*s)**2;
    near(1/p.mu,det,5e-12*Math.max(1,h,h*h));
  }
  if(count===4&&images.every(p=>Math.abs(p.mu)<200))
    near(images.reduce((sum,p)=>sum+p.mu,0),2/(1-g*g),2e-8);
  return images;
}
for(const g of [.01,.075,.15,.25,.32,-.18]){
  const cross=check(0,0,b,g,4);
  near(cross[1].days,0,1e-12);
  near(cross[2].days,Dtime*b*b*Math.abs(g)/(1-g*g),1e-9);
  for(let i=0;i<128;i++){
    const t=tau*i/128,c=Math.cos(t),s=Math.sin(t);
    const x=-2*b*g*c**3/(1+g),y=2*b*g*s**3/(1-g);
    const pt=L.critical(t,b,g),src=L.map(pt.x,pt.y,b,g);
    near(src.x,x,1e-14);near(src.y,y,1e-14);
    const merge=check(x,y,b,g,i%32===0?2:3);
    assert.equal(merge.filter(p=>p.mu===Infinity).length,1);
    assert.ok(merge.some(p=>Math.hypot(p.x-pt.x,p.y-pt.y)<1e-11));
    for(const f of [1-1e-9,1+1e-9])check(f*x,f*y,b,g,f<1?4:2);
  }
}
// Sweep through all quadrants and very small components, including axis crossings.
for(const g of [1e-7,.08,.18,.29,-.1]){
  for(const t of [0,1e-10,.6,Math.PI/2,Math.PI-1e-9,4.1,4.8]){
    for(const f of [.000003,.05,.1,.6,.999999,.9999999999,1,1.00001,1.5]){
      const x=b*f*Math.cos(t),y=b*f*Math.sin(t);
      const index=Math.abs((1+g)*x/(2*b*g))**(2/3)+Math.abs((1-g)*y/(2*b*g))**(2/3);
      check(x,y,b,g,f>=1?1:index<1?4:2);
    }
  }
}
assert.ok(worst<1e-11);
assert.ok(worstClock<1e-9);
console.log('Image rays',rays,'max residual [arcsec]',worst,'max delay difference [days]',worstClock);
