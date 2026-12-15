// Run the exact model and data embedded in the single-file offline page.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const html=readFileSync(new URL('./index.html',import.meta.url),'utf8');
const code=html.match(/<script id="physics">([\s\S]+?)<\/script>/)[1];
const S=Function(code+'\nreturn Storm;')();
const csv=html.match(/<script id="storm" type="text\/plain">([\s\S]+?)<\/script>/)[1];
const equal=(a,b,tol)=>assert.ok(Math.abs(a-b)<tol,[a,b]);
equal(S.AU/S.c,499.00478,.0001);
equal(S.travel(1500,400).t,139846.1674,.001);
equal(S.travel(1500,400).arrival,732.58132,.0001);
equal(S.travel(500,500).t,(S.AU-S.start)/500,1e-7);
for(const w of [300,400,500,650,700]){
 let last=Infinity;
 for(let v=500;v<=2500;v+=25){
  const {t,arrival}=S.travel(v,w);
  assert.ok(t<last);last=t;
  assert.ok(arrival>=Math.min(w,v)&&arrival<=Math.max(w,v));
  equal(S.front(t,v,w).r,S.AU,.00001);
  // Check dr/dt=v and dv/dt=-gamma*(v-w)*abs(v-w) independent of the closed-form implementation.
  for(let f of [.1,.38,.7,.95]){
   const a=S.front(t*f-1,v,w),b=S.front(t*f+1,v,w),mid=S.front(t*f,v,w);
   equal((b.r-a.r)/2,mid.v,.00001);
   equal((b.v-a.v)/2,-S.gamma*(mid.v-w)*Math.abs(mid.v-w),1e-9)
  }
 }
}
equal(S.boundary(2,3).r0,10.324619,1e-6);
equal(S.boundary(15,-14).r0,6.102105,1e-6);
for(let b=-25;b<=20;b++){
 let before=Infinity;
 for(let p=1;p<=40;p+=.5){
  const mp=S.boundary(p,b);
  assert.ok(mp.r0<before&&mp.r0>1);before=mp.r0;
  equal(mp.r(0),mp.r0,1e-10);
  assert.ok(mp.r(Math.PI/2)>mp.r0&&mp.r(2.6)>mp.r(Math.PI/2));
  equal(mp.r(-1.76),mp.r(1.76),1e-10)
 }
}
const table=S.parse(csv);
assert.equal(createHash('sha256').update(csv+'\n').digest('hex'),'dbcc726e769c8fe26cc94a03e1c79448000e525798f1531044912102363f2ab4');
assert.equal(table.length,1441);
assert.ok(table.every((row,i)=>row.t===i&&Object.values(row).every(x=>x===null||Number.isFinite(x))));
for(const [key,missing] of Object.entries({v:421,p:421,bz:130,sym:0,ae:0})){
 assert.equal(table.filter(r=>r[key]===null).length,missing)
}
assert.equal(table[305].p,49.46);
assert.equal(table[303].p,null);
assert.equal(table[304].v,null);
assert.equal(table[756].bz,-47.85);
assert.equal(table[756].v,null);
assert.equal(table[854].sym,Math.min(...table.map(r=>r.sym)));
assert.equal(table[854].sym,-518);
assert.equal(table[468].ae,Math.max(...table.map(r=>r.ae)));
assert.equal(table[468].ae,4098);
console.log('Verified 405 drag solutions, 3634 magnetopause conditions and 1441 NASA OMNI minute records.');
