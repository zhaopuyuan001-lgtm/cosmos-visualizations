// Run with node starbirth/verify.mjs. Read the exact solver delivered in the single HTML file.
import fs from 'node:fs';
import vm from 'node:vm';
const html=fs.readFileSync(new URL('index.html',import.meta.url),'utf8');
const B=vm.runInNewContext(html.match(/<script id="physics">([\s\S]*?)<\/script>/)[1]+'\nBirth');
const {PI,abs,sqrt,hypot,exp,max}=Math;
let n=0,bad=0;
const check=(name,ok,value='')=>{console.log(++n,ok?'PASS':'FAIL',name,value);if(!ok)bad++};
const close=(v,w,tol)=>abs(v/w-1)<tol;
const cloud=B.cloud(10,1e4,6),hot=B.cloud(20,1e4,6),dense=B.cloud(10,4e4,6);
check('10 K sound speed in SI',close(cloud.c,188.17,.001),cloud.c);
check('Jeans mass and length temperature scaling',close(hot.jeans/cloud.jeans,sqrt(8),1e-12)&&close(hot.length/cloud.length,sqrt(2),1e-12));
check('Jeans mass and free-fall density scaling',close(dense.jeans/cloud.jeans,.5,1e-12)&&close(dense.ff/cloud.ff,.5,1e-12));
check('Uniform-sphere collapse reference in years',close(cloud.ff,337100,.001),cloud.ff);
// Independent Lane-Emden integration in log radius with explicit midpoint, starting far inside the first shell.
let psi=0,m=0,xi=.000001;
const dh=Math.log(6.451/xi)/50000;
for(let j=0;j<50000;j++){
 const X=xi*exp(dh/2),M=m+dh*.5*xi**3*exp(-psi),V=psi+dh*.5*m/xi;
 m+=dh*X**3*exp(-V);psi+=dh*M/X;xi*=exp(dh);
}
const eq=B.equilibrium(224);
check('Independent isothermal sphere vs RK4, edge density & mass',close(eq.rho[224],exp(-psi),2e-6)&&close(eq.m[224],m,2e-6),1/eq.rho[224]);
check('Bonnor–Ebert critical dimensionless mass',close(m*exp(-psi/2)/sqrt(4*PI),1.182,.001));
const c=B.collapse(),fine=B.collapse(10,1.5,448);
const weak=B.collapse(10,1.15),strong=B.collapse(10,2.2);
check('Resolution study at first sink crossing, years',close(c.t0,fine.t0,.002),[c.t0,fine.t0]);
check('Pressure delays collapse, stronger overdensity reduces delay',weak.t0/weak.ff>c.t0/c.ff&&c.t0/c.ff>strong.t0/strong.ff&&strong.t0>strong.ff);
let err=0,minv=Infinity;
for(const f of c.frames){
 let mass=c.profile[f.used];
 for(let i=f.used+1;i<=c.N;i++){
   const V=(f.rad[i]**3-f.rad[i-1]**3)*(c.len*B.AU)**3*4*PI/3;
   minv=Math.min(minv,V);
   mass+=f.den[i]*V*c.rhoUnit/B.MS;
 }
 err=max(err,abs(mass/c.mass-1));
}
check('Integrated density plus sink vs initial mass, all snapshots',minv>0 && err<1e-11,err);
check('Monotone sink history',c.events.every((x,i,a)=>!i||x.m>a[i-1].m&&x.t>a[i-1].t));
const t=(c.t0+c.end)/2,star=B.proto(c,t),big=B.proto(c,t,.70,6);
check('Accretion luminosity from escape energy',close(.5*(star.vesc*1000)**2*star.rate*B.MS/B.Y/B.LS,star.L,1e-12));
check('Radius dependence of luminosity and escape speed',close(star.L/big.L,2,1e-12)&&close(star.vesc/big.vesc,sqrt(2),1e-12));
check('Resolution study of accumulated mass',close(B.accreted(c,t),B.accreted(fine,t),.005));
const parcel=B.circular(c,star.infall,.1),fast=B.circular(c,star.infall,.2);
check('Specific angular momentum retained on the circular orbit',
  close(sqrt(B.G*star.infall*B.MS*parcel.rc*B.AU),parcel.j,1e-12));
check('Centrifugal radius vanishes at rest and scales as the square of rotation',
  B.circular(c,star.infall,0).rc===0 && close(fast.rc/parcel.rc,4,1e-12));
const gas=B.disk(0),disk=B.disk(),ref=B.disk(.31,.001),high=B.disk(.31,.001,4096,480),extreme=B.disk(.6,.0003);
let de=0,positive=true;
for(const d of [gas,disk,ref,high,extreme])for(const f of d.frames){
   de=max(de,abs((f.m+f.ac)/.05-1));positive&&=f.y.every(v=>v>=0&&Number.isFinite(v));
}
check('Conservation including inner-boundary flux',de<1e-9,de);
check('Nonnegative surface densities at all times, including strong torques',positive);
let analyticError=0,profileError=0;
for(const f of gas.frames){
 const s=1+3*gas.k*f.t/48;
 analyticError=max(analyticError,abs(f.m/(.05/sqrt(s))-1));
 for(const r of [1,8,13.2,32.3,64.2,100]){
   const expected=.05/(2*PI*48*r)*s**(-1.5)*exp(-r/(48*s));
   profileError=max(profileError,abs(B.density(gas,f,r)/expected-1));
 }
}
check('Zero torque vs similarity solution, mass',analyticError<1e-4,analyticError);
check('Zero torque vs similarity solution, radial profile through 100 au',profileError<2e-4,profileError);
check('Three deficits at nonzero mass only',B.gaps.every(r=>B.density(ref,ref.frames.at(-1),r)<.3*B.density(gas,gas.frames.at(-1),r)));
const kernel=B.beamKernel();
check('Beam preserves constant surface brightness',abs(B.beamCut(()=>1,25,kernel)-1)<1e-12);
function ratios(d,n){
 const k=B.beamKernel(n),I=r=>B.brightness(B.density(d,d.frames.at(-1),r),r),J=r=>B.beamCut(I,r,k);
 return [J(13.2)/J(20.4),J(64.2)/J(68.8)];
}
const refA=ratios(ref,12),refB=ratios(high,36);
check('Convolved intensity ratios vs doubled space/time resolution and finer beam',refA.every((r,i)=>abs(r-refB[i])<.01),[refA,refB]);
const cloudlets=B.rubble(.63),frames=cloudlets.frames;
function invariants(f){
 let m=0,p=[0,0,0],L=[0,0,0],vol=0;
 for(const a of f.b){
   m+=a.m;vol+=(a.r/.08)**3;
   p[0]+=a.m*a.u;p[1]+=a.m*a.v;p[2]+=a.m*a.w;
   L[0]+=a.m*(a.y*a.w-a.z*a.v)+a.lx;
   L[1]+=a.m*(a.z*a.u-a.x*a.w)+a.ly;
   L[2]+=a.m*(a.x*a.v-a.y*a.u)+a.lz;
 }
 return {m,p,L,vol};
}
const inv=frames.map(invariants),L0=inv[0].L;
check('Collisional mass and volume',inv.every(v=>abs(v.m-1)<1e-12&&abs(v.vol-1)<1e-12));
check('Linear momentum',inv.every(v=>hypot(...v.p)<1e-12));
check('Orbital plus internal angular momentum',inv.every(v=>hypot(...v.L.map((x,i)=>x-L0[i]))<1e-11));
check('Mergers and largest-body mass are irreversible',frames.at(-1).b.length<128&&frames.every((f,i)=>!i||(f.b.length<=frames[i-1].b.length&&f.big>=frames[i-1].big)));
// JPL Horizons, Sun-centred barycentres 3,5,8. JD 2451545.0 TDB, ecliptic J2000, au.
// https://ssd.jpl.nasa.gov/api/horizons.api?format=text&COMMAND=3&OBJ_DATA=NO&MAKE_EPHEM=YES&EPHEM_TYPE=VECTORS&CENTER=500%4010&TLIST=2451545.0&OUT_UNITS=AU-D&REF_PLANE=ECLIPTIC&VEC_TABLE=1
for(const [i,x,y,z,tol] of [[2,-.17715878418,.96721935246,-.00000113928,.00003],[4,4.001177161,2.938576107,-.101785277,.012],[7,16.812046968,-24.991762889,.127222880,.015]]){
 const a=B.planet(i,2000),delta=hypot(a.x-x,-a.z-y,a.y-z);
 check('vs Horizons, J2000 barycentre '+(i+1)+' (au)',delta<tol,delta);
}
let residual=0,dist=0;
for(let k=0;k<=200;k++)for(let j=0;j<8;j++){
 const a=B.planet(j,2000+k/4);
 residual=max(residual,abs(a.E-a.e*Math.sin(a.E)-a.M));
 dist=max(dist,abs(hypot(a.x,a.y,a.z)-a.a*(1-a.e*Math.cos(a.E))));
}
check('Kepler equation at 1,608 epochs and bodies',residual<1e-13,residual);
check('Distance after coordinate rotation',dist<1e-12,dist);
console.log((n-bad)+'/'+n);process.exitCode=bad?1:0;
