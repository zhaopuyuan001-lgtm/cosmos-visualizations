"""Offline rendering and interactions, using Python Playwright and Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parent / 'index.html').as_uri()
sizes = [(1440,900),(1366,768),(1280,720),(1024,768),(900,660),(768,1024),
         (600,800),(430,932),(390,844),(375,667),(320,568),(844,390),(667,375)]
errors = []
layout = """()=>{
 const nodes=[...document.querySelectorAll('header,#stats,#story,#arrivals,#holder,#scale,footer')].filter(e=>e.offsetWidth && e.offsetHeight);
 const bad=[];
 for (const [i,node] of nodes.entries()) {
   const a=node.getBoundingClientRect();
   if(a.top<-.1 || a.left<-.1 || a.bottom>innerHeight+.1 || a.right>innerWidth+.1 ||
      node.scrollWidth>node.clientWidth+2)bad.push('edge '+(node.id||node.tagName));
   for(const other of nodes.slice(0,i)){
     const b=other.getBoundingClientRect();
     if(Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1 &&
        Math.min(a.right,b.right)-Math.max(a.left,b.left)>1)bad.push((node.id||node.tagName)+' / '+(other.id||other.tagName))
   }
 }
 const ticks=[...document.querySelectorAll('#ticks button')].map(e=>e.getBoundingClientRect());
 if(ticks.some((v,i)=>i&&v.left<ticks[i-1].right-1))bad.push('ticks');
 const m=window.__LENS__,s=m.view;
 for (const im of s.images) {
   const x=s.cx+im.x*s.scale,y=s.cy-im.y*s.scale;
   if(x<=0||x>=innerWidth||y<=0||y>=innerHeight)bad.push('image outside');
   for(const el of nodes){
      const b=el.getBoundingClientRect();
      if(x>b.left&&x<b.right&&y>b.top&&y<b.bottom)bad.push('image behind '+el.id)
   }
 }
 if([s.x,s.y,s.g,s.b,s.scale,...s.images.flatMap(q=>[q.x,q.y,q.days])].some(x=>!Number.isFinite(x)))
    bad.push('nonfinite readout');
 return [...new Set(bad)];
}"""
# Sample actual WebGL pixels at positions predicted independently by the point-source solver.
brightness = """()=>{
 const {gl,view:s}=window.__LENS__, data=new Uint8Array(4);
 const read=(x,y)=>{
   gl.readPixels(Math.floor((s.cx+x*s.scale)*gl.drawingBufferWidth/s.w),
      Math.floor((s.h-s.cy+y*s.scale)*gl.drawingBufferHeight/s.h),
      1,1,gl.RGBA,gl.UNSIGNED_BYTE,data);
   return data[2];
 };
 if(s.images.length)return s.images.map(q=>read(q.x,q.y));
 return Array.from({length:16},(_,i)=>read(s.b*Math.cos(i*Math.PI/8),s.b*Math.sin(i*Math.PI/8)));
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader'])
    def page(w,h,mobile=False,fragment=''):
        p = b.new_page(viewport=dict(width=w,height=h),is_mobile=mobile,has_touch=mobile,
                       reduced_motion='reduce',device_scale_factor=2 if mobile else 1)
        p.set_default_timeout(10000)
        p.on('pageerror',lambda e:errors.append(str(e)[:125]))
        p.on('console',lambda e:errors.append(e.text[:125]) if e.type=='error' else None)
        p.on('request',lambda r:errors.append(r.url[:80]) if r.url.startswith('http') else None)
        p.goto(url+fragment)
        p.wait_for_function('!!window.__LENS__?.gl')
        return p

    p=page(1440,900)
    seek='n=>{__LENS__.seek(n);__LENS__.draw()}'
    for w,h in sizes:
        p.set_viewport_size(dict(width=w,height=h))
        p.evaluate('dimensions()')
        for n in [0,.155,.315,.47,.62,.765,.94,1]:
            p.evaluate(seek,n)
            failed=p.evaluate(layout)
            if failed:errors.append([w,h,n,failed])
    print('Layout:',len(sizes),'viewports × 8 frames.',errors[:16],flush=True)
    p.set_viewport_size(dict(width=1366,height=840))
    p.evaluate('dimensions()')
    for n,count in [(.155,2),(.315,16),(.765,4),(.94,4)]:
        p.evaluate(seek,n)
        values=p.evaluate(brightness)
        assert len(values)==count and min(values)>145,(n,values)
        p.evaluate(seek,.045)
        p.evaluate(seek,n)
        assert p.evaluate(brightness)==values,'Nonrepeatable frame'
    print('Predicted image centres and 16 ring locations verified in WebGL.',flush=True)

    p.locator('[data-key=double]').click()
    p.wait_for_function('__LENS__.view.chapter===1')
    x,y=p.evaluate('''()=>{let v=__LENS__.view,a=v.images[0];return [v.cx+a.x*v.scale,v.cy-a.y*v.scale]}''')
    p.mouse.click(x,y)
    p.wait_for_function('!!__LENS__.st.probe')
    assert p.evaluate('Math.hypot(st.probe.x-v.x,st.probe.y-v.y)<.02')
    p.locator('#resume').click()
    p.locator('#compare').click()
    p.wait_for_function('__LENS__.view.b===0')
    p.locator('#compare').click()
    p.locator('[data-key=ring]').click()
    p.wait_for_function('__LENS__.view.images.length===0')
    p.locator('#settings').click()
    def set_value(elem,x):
        elem.evaluate('(e,x)=>{e.value=x;e.dispatchEvent(new Event("input"))}',x)
    set_value(p.locator('#shear'),.18)
    p.wait_for_function('__LENS__.view.images.length===4')
    set_value(p.locator('#sigma'),295)
    set_value(p.locator('#shear'),.24)
    p.locator('#critical').click()
    p.wait_for_function('v.sigma===295 && v.g===.24')
    assert p.evaluate('trace("source").every(([x,y])=>x>0&&x<mm.w&&y>0&&y<mm.h)')
    p.locator('#exit').click()
    p.locator('[data-key=delay]').click()
    p.wait_for_function('__LENS__.view.delay')
    assert p.evaluate('v.flash[2]>.99')
    assert p.evaluate('v.images.map(q=>Math.round(10*q.days))')==[0,201,278,341]
    p.locator('#play').click()
    p.wait_for_function('__LENS__.view.clock>0.2')
    p.locator('#play').click()
    p.locator('#read').click()
    set_value(p.locator('#ray'),0)
    assert '环' in p.locator('#result').inner_text()
    p.locator('[data-tab=weigh]').click()
    assert '5.36' in p.locator('#weighed').inner_text()
    set_value(p.locator('#diameter'),5)
    assert '1.34' in p.locator('#weighed').inner_text()
    p.locator('[data-tab=math]').click()
    p.keyboard.press('Escape')
    p.locator('#clean').click()
    assert not p.locator('header').is_visible()
    p.locator('#show').click()
    p.locator('#scrub').focus()
    p.keyboard.press('End')
    p.wait_for_function('st.p===1')
    p.close()

    p=page(390,844,True,'#quad')
    assert p.evaluate('__LENS__.view.images.length')==4
    p.locator('#settings').tap()
    p.locator('#align').tap()
    set_value(p.locator('#shear'),0)
    p.wait_for_function('__LENS__.view.images.length===0')
    assert p.locator('#field').bounding_box()['height']>300
    p.locator('#exit').tap()
    p.locator('#ink').tap(position=dict(x=243,y=345))
    p.mouse.move(196,350);p.mouse.down();p.mouse.move(260,390,steps=5);p.mouse.up()
    p.wait_for_function('__LENS__.view.images.length===2')
    p.locator('#read').tap()
    p.locator('[data-tab=weigh]').tap()
    assert p.locator('#weigh').is_visible()
    p.close()
    b.close()
assert not errors,errors
print('Playback, source tracking, comparison, shear, caustics, timing, mass and mobile controls passed.')
