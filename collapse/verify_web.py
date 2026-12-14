"""Offline rendering, quantitative readouts, seeking and responsive layout in Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).parent / 'index.html').resolve().as_uri()
errors = []
layout = """()=>{
 const nodes=[...document.querySelectorAll('.brand,.tools button,#date,article,#metric,#ticks button,.controls button,#counter,#hint')].filter(e=>e.offsetWidth);
 let faults=[];
 for(const [i,b] of nodes.entries()){
  const a=b.getBoundingClientRect(),name=b.id||b.innerText.slice(0,9)||b.className;
  if(a.top<-.5||a.left<-.5||a.right>innerWidth+.5||a.bottom>innerHeight+.5||b.scrollWidth>b.clientWidth+2)faults.push('edge '+name);
  for(const c of nodes.slice(0,i)){
    const r=c.getBoundingClientRect();
    if(Math.min(a.bottom,r.bottom)>Math.max(a.top,r.top)+1&&Math.min(a.right,r.right)>Math.max(a.left,r.left)+1)
      faults.push(name+' + '+(c.id||c.innerText.slice(0,8)));
  }
 }
 return faults
}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', args=['--use-angle=metal'])

    def page(w, h, touch=False, auto=False):
        p = b.new_page(viewport=dict(width=w, height=h), has_touch=touch, is_mobile=touch,
                       reduced_motion='no-preference' if auto else 'reduce')
        p.set_default_timeout(15000)
        p.on('pageerror', lambda e: errors.append(str(e)[:120]))
        p.on('console', lambda m: errors.append(m.text[:120]) if m.type=='error' else None)
        p.on('requestfailed', lambda r: errors.append(r.url[:90]))
        p.goto(url)
        p.wait_for_function('window.__WORK__?.ready')
        return p

    p = page(1440, 900, auto=True)
    p.wait_for_function('__WORK__.st.p>.001')
    p.locator('#play').click()
    assert not p.evaluate('__WORK__.st.playing')
    stats = p.evaluate("""()=>{
      const f=__WORK__,c=document.createElement('canvas');c.width=152;c.height=95;
      const g=c.getContext('2d',{willReadFrequently:true});
      function snap(t){
        f.jump(t);g.drawImage(f.canvas,0,0,c.width,c.height);
        return g.getImageData(0,0,c.width,c.height).data;
      }
      const diff=(a,b)=>a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/a.length;
      const first=snap(0),other=[.23,.41,.59,.735,.84,.975].map(t=>snap(t));
      const same=diff(first,snap(0)),changes=other.map((m,i)=>diff(m,i?other[i-1]:first));
      const jumps=[.1,.255,.304,.36,.43,.52,.72,.79,.90,.99].map(t=>diff(snap(t-.0001),snap(t+.0001)));
      return {same,changes,min:Math.min(...changes),step:Math.max(...jumps),error:f.gl.getError()}
    }""")
    print('GPU',stats,flush=True)
    assert stats['same']<.1 and stats['min']>2 and stats['step']<4 and stats['error']==0
    p.goto(url+'#horizon')
    p.wait_for_function('window.__WORK__?.ready && __WORK__.st.p===.54')
    assert not p.evaluate('__WORK__.st.playing')
    p.locator('#observer').click()
    assert '远方接收时差' in p.locator('#date').inner_text()
    assert p.evaluate('__WORK__.st.remote')
    p.locator('#observer').click()
    assert abs(p.evaluate('__WORK__.st.p')-.54)<1e-9
    p.locator('#compare').click()
    p.locator('#graph svg').click(position={'x':110,'y':175})
    assert p.locator('#emit').is_visible()
    p.locator('#emit').click()
    p.wait_for_function('__WORK__.st.playing && __WORK__.st.remote && __WORK__.st.custom>0')
    p.locator('#play').click()
    p.locator('#observer').click()
    p.evaluate('__WORK__.jump(.73)')
    p.locator('#observer').click()
    assert p.evaluate('__WORK__.st.p===1')
    p.locator('#observer').click()
    assert abs(p.evaluate('__WORK__.st.p')-.73)<1e-8
    p.locator('#compare').click()
    assert not p.locator('#emit').is_visible()
    p.locator('#goSurface').click()
    p.locator('#model').click()
    p.locator('#mass').fill('5')
    p.locator('#r0').fill('5.5')
    p.locator('#follow').uncheck()
    p.locator('#cut').uncheck()
    p.locator('#grid').uncheck()
    assert p.evaluate('!__WORK__.st.cut && !__WORK__.st.follow && __WORK__.st.r0===5.5 && __WORK__.st.mass===100000')
    p.locator('#restore').click()
    p.locator('#back').click()
    p.locator('#metric').click()
    assert p.locator('#methods').is_visible()
    p.keyboard.press('Escape')
    p.keyboard.press('End')
    assert p.evaluate('__WORK__.st.p===1')
    p.mouse.move(599,249)
    p.mouse.down()
    p.mouse.move(799,290,steps=4)
    p.mouse.up()
    p.mouse.wheel(0,-300)
    p.wait_for_function('__WORK__.st.zoom>1.1 && __WORK__.st.yaw>.3')
    p.locator('#view').click()
    p.locator('#replay').click()
    assert p.evaluate('__WORK__.st.zoom===1 && __WORK__.st.playing && __WORK__.st.p<.1')
    p.close()

    issues=[]
    sizes=[(320,568),(360,780),(375,667),(390,844),(430,932),(568,320),(667,375),(844,390),
           (768,1024),(1024,768),(1280,720),(1536,960)]
    for w,h in sizes:
        touch=w<900
        p=page(w,h,touch)
        for t in [0,.19,.304,.35,.428,.512,.61,.71,.779,.796,.911,1]:
            p.evaluate('t=>__WORK__.jump(t)',t)
            faults=p.evaluate(layout)
            if faults:issues.append((w,h,t,faults))
        if touch:
            p.locator('#observer').tap()
            for t in [0,.41,1]:
                p.evaluate('t=>__WORK__.jump(t)',t)
                faults=p.evaluate(layout)
                if faults:issues.append((w,h,t,faults))
            p.locator('#observer').tap()
            p.locator('#scrub').tap(position=dict(x=round(.5*p.locator('#scrub').bounding_box()['width']),y=16))
            assert p.evaluate('Math.abs(__WORK__.st.p-.5)<.015')
        p.locator('#model').click()
        for target in ['options','methods','times']:
            p.locator('[data-tab='+target+']').click()
            if not p.evaluate("document.getElementById('info').scrollWidth<=document.getElementById('info').clientWidth+1"):
                issues.append((w,h,target,'overflow'))
        p.close()
    b.close()
    print('Layouts',len(sizes),'issues',len(issues),issues[:4]+issues[4:][-4:],'errors',errors[:5])
    assert not issues and not errors
