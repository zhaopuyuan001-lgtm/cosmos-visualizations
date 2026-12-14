from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).parent / 'index.html').resolve().as_uri()
errors, issues = [], []
layout = """()=>{
 const elements=[...document.querySelectorAll('.brand,.tools button,#date,article,#metric,#ticks button,.controls button,#counter,#hint')].filter(e=>e.offsetWidth);
 const problems=[];
 for(const [i,b] of elements.entries()){
  const a=b.getBoundingClientRect(),name=b.id||b.innerText.slice(0,10)||b.className;
  if(a.top<-.5||a.left<-.5||a.right>innerWidth+.5||a.bottom>innerHeight+.5||b.scrollWidth>b.clientWidth+2)problems.push('edge '+name);
  for(const c of elements.slice(0,i)){
    const r=c.getBoundingClientRect();
    if(Math.min(a.bottom,r.bottom)>Math.max(a.top,r.top)+1 && Math.min(a.right,r.right)>Math.max(a.left,r.left)+1)
      problems.push(name+' + '+(c.id||c.innerText.slice(0,7)));
  }
 }
 return problems
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--use-angle=metal'])

    def page(w, h, touch=False):
        p = b.new_page(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch,
                       reduced_motion='reduce' if touch else 'no-preference')
        p.set_default_timeout(15000)
        p.on('pageerror',lambda err:errors.append(str(err)[:180]))
        p.on('console',lambda m:errors.append(m.text[:130]) if m.type=='error' else None)
        p.on('requestfailed',lambda r:errors.append(r.url[:100]))
        p.goto(url+('#orbit' if touch else ''))
        p.wait_for_function('window.__WORK__?.ready')
        return p

    p=page(1280,720)

    p.wait_for_function('__WORK__.st.T>.001')
    p.locator('#play').click()
    assert not p.evaluate('__WORK__.st.playing')
    stats=p.evaluate("""()=>{
        const f=__WORK__,c=document.createElement('canvas');c.width=180;c.height=114;
        const g=c.getContext('2d',{willReadFrequently:true});
        function snap(t){
            f.jump(t);g.drawImage(f.canvas,0,0,c.width,c.height);
            return g.getImageData(0,0,c.width,c.height).data;
        }
        const diff=(a,b)=>a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/a.length;
        const a=snap(.28),b=snap(.67),c1=snap(.28);
        return [diff(a,b),diff(a,c1),diff(a,snap(.2801))]
    }""")
    assert stats[0]>1 and stats[1]<.2 and stats[2]<stats[0],stats
    p.mouse.move(565,320)
    p.mouse.down()
    p.mouse.move(650,280,steps=3)
    p.mouse.up()
    assert p.evaluate('__WORK__.st.angle')>.1
    p.locator('#view').click()
    p.locator('#scrub').fill("32200")
    assert abs(p.evaluate('__WORK__.st.T')-.322)<.00002
    p.locator('#compare').click()
    assert p.locator('#graphs').is_visible()
    p.locator('[data-tab=methods]').click()
    assert p.locator('#methods a').count()>=3
    p.locator('[data-tab=lab]').click()


    p.locator('#set8').click()
    p.evaluate('__WORK__.jump(.94)')
    assert '轨道分离' in p.locator('h1').inner_text()
    p.locator('#model').click()
    p.locator('#delta').fill('-6')
    p.locator('#set9').click()
    p.evaluate('__WORK__.jump(.48)')
    first=p.locator('#number').inner_text()
    p.locator('#model').click()
    p.locator('#albedo').fill('0.4')
    p.locator('#close').click()
    assert p.locator('#number').inner_text()!=first
    for i in range(8):
        p.locator('#model').click()
        p.locator('#set'+str(i)).click()
        p.evaluate('__WORK__.jump(.36)')
        assert p.evaluate('__WORK__.st.single')==i
    p.locator('#model').click()
    p.locator('#restore').click()
    assert p.evaluate('__WORK__.st.single')==-1


    p.keyboard.press('End')
    assert p.evaluate('__WORK__.st.T')==1
    p.locator('#replay').click()
    p.wait_for_function('__WORK__.st.playing && __WORK__.st.T>.001')
    p.evaluate('__WORK__.jump(.285)')
    sizes=[(320,568),(360,640),(390,844),(430,932),(568,320),(667,375),
           (844,390),(768,1024),(1024,768),(1280,720),(1536,960)]
    for w,h in sizes:
        p.set_viewport_size(dict(width=w,height=h))
        for time in (0,.29,.63,.91,1):
            p.evaluate('t=>__WORK__.jump(t)',time)
            for err in p.evaluate(layout):
                issues.append((w,h,time,err))
    p.close()
    p=page(390,844,True)
    p.locator('#model').tap()
    for tab in ['graphs','methods','lab']:
        p.locator('[data-tab='+tab+']').tap()
        assert p.locator('#info').evaluate('x=>x.scrollWidth<=x.clientWidth+1')
    p.locator('#close').tap()
    p.locator('#scrub').tap()
    assert abs(p.evaluate('__WORK__.st.T')-.5)<.03
    p.locator('#speed').tap()
    assert p.evaluate('__WORK__.st.speed')==1.5
    p.locator('#play').tap()
    p.wait_for_function('__WORK__.st.T>.5001')
    b.close()
print('Image differences',stats,'viewport sizes',len(sizes),'errors',errors)
assert not errors and not issues,(errors,issues[:12])
