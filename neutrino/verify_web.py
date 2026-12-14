"""Offline rendering, quantitative readouts, seeking and responsive layout in Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).parent / 'index.html').resolve().as_uri()
errors = []
layout = """()=>{
 const nodes=[...document.querySelectorAll('.brand,.tools button,#date,article,#metric,#ticks button,.controls button,#counter,#hint,#extra button')].filter(e=>e.offsetWidth);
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
        p.set_default_timeout(14000)
        p.on('pageerror', lambda e: errors.append(str(e)[:120]))
        p.on('console', lambda m: errors.append(m.text[:120]) if m.type=='error' else None)
        p.on('requestfailed', lambda r: errors.append(r.url[:90]))
        p.goto(url)
        p.wait_for_function('!!window.__WORK__?.gl')
        return p

    p = page(1440, 900, auto=True)
    p.wait_for_function('__WORK__.st.p>.001')
    p.locator('#play').click()
    assert not p.evaluate('__WORK__.st.playing')
    stats = p.evaluate("""()=>{
      const f=__WORK__,c=document.createElement('canvas');c.width=152;c.height=95;
      const g=c.getContext('2d',{willReadFrequently:true});
      function snap(t){
        f.jump(t);g.drawImage(f.canvas,0,0,c.width,c.height);g.drawImage(document.getElementById("overlay"),0,0,c.width,c.height);
        return g.getImageData(0,0,c.width,c.height).data;
      }
      const diff=(a,b)=>a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/a.length;
      const first=snap(0),other=[.24,.415,.535,.71,.86].map(t=>snap(t));
      const same=diff(first,snap(0)),changes=other.map((m,i)=>diff(m,i?other[i-1]:first));
      const jumps=[.175,.201,.229,.315,.342,.423,.445,.47,.56,.645,.69,.713,.77,.83,.929,.95].map(t=>diff(snap(t-.0001),snap(t+.0001)));
      return {same,min:Math.min(...changes),step:Math.max(...jumps),error:f.gl.getError()}
    }""")
    print('GPU',stats,flush=True)
    assert stats['same']<.1 and stats['min']>.8 and stats['step']<5 and stats['error']==0
    p.locator('#compare').click()
    orig=p.locator('#probs').inner_text()
    p.locator('#sol').fill('1')
    assert p.locator('#probs').inner_text()!=orig
    p.locator('#particles button').last.click()
    p.locator('[data-target=".724"]').click()
    assert int(p.locator('#number').inner_text())>1500
    p.evaluate('__WORK__.jump(1)')
    assert p.locator('#number').inner_text()=='29 / 29'
    p.locator('#compare').click()

    p.locator('[data-tab=geometry]').click()
    count=p.locator('[data-ex]').count()
    for i in range(count):
        p.locator('[data-ex]').nth(i).click()
        p.frame_locator('iframe').locator('.tab.on').wait_for()
        assert p.frames[-1].locator('.tab').nth(i).evaluate("b=>b.classList.contains('on')")
        p.locator('#return').click()
        p.locator('#compare').click()
        p.locator('[data-tab=geometry]').click()
    p.locator('#close').click()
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
        for t in [0,.169,.25,.38,.455,.512,.65,.73,.841,.97,1]:
            p.evaluate('t=>__WORK__.jump(t)',t)
            faults=p.evaluate(layout)
            if faults:issues.append((w,h,t,faults))
        if touch:
            p.locator('#scrub').tap(position=dict(x=round(.5*p.locator('#scrub').bounding_box()['width']),y=16))
            assert p.evaluate('Math.abs(__WORK__.st.p-.5)<.015')
        p.locator('#model').click()
        for target in ['lab', 'geometry', 'sources']:
            p.locator('[data-tab='+target+']').click()
            if not p.evaluate("document.getElementById('info').scrollWidth<=document.getElementById('info').clientWidth+1"):
                issues.append((w,h,target,'overflow'))
        p.close()
    b.close()
    print('Layouts',len(sizes),'issues',len(issues),issues[:6]+issues[6:][-4:],'errors',errors[:5])
    assert not issues and not errors
