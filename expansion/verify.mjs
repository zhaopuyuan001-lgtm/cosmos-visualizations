
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('./index.html',import.meta.url),'utf8');
const P=Function(source.split('// PHYSICS')[1].split('// SCENE')[0]+';return physics')();
let tests=0;
function close(x,y,tol=1e-8){assert(Math.abs(x-y)<tol,[x,y,tol].join(' '));tests++}
close(P.now,13.79623,1e-5);close(P.turn,-6.10153,1e-5);
close(P.H(0),P.H0);close(P.scale(0),1);
close(P.scale(P.turn)**3,P.om/(2*P.ol));
close(P.horizon(0),16.67849,1e-5);
assert(P.arrival(0,20)===Infinity);
for(const m of [0,1,2]){
 for(let i=0;i<=20;i++){
  const t=P.time(i/20),a=P.scale(t,m),h=1e-4;
  close(P.pos(t),i/20);close((P.scale(t+h,m)-P.scale(t-h,m))/(2*h*a),P.H(t,m));
  if(m===2)close(P.age(a),P.now+t);
  const d=P.chi(-8.5,t,m);
  let exact=0;
  const dx=(t+8.5)/8000;
  for(let j=0;j<8000;j++)exact+=dx/P.scale(-8.5+(j+.5)*dx,m);
  close(d,exact,4e-7);
  close(P.arrival(-8.5,d,m),t);
  const s=P.light(t,m,24,-8.5,440);
  if(s.f<1)close(s.L/440,a/P.scale(-8.5,m))
 }
}
close(P.light(0,2,P.D,-8.5,440).f,1);
close(P.light(10,2,P.D,-8.5,440).L,440/P.scale(-8.5));
console.log({tests,age:P.now,chi:P.D,horizon:P.horizon(0),lambda:P.light(0,2,P.D,-8.5,440).L})
