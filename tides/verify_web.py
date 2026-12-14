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
        p.set_default_timeout(7000)
        p.on('pageerror', lambda e: errors.append(str(e)[:120]))
        p.on('console', lambda m: errors.append(m.text[:120]) if m.type=='error' else None)
        p.on('requestfailed', lambda r: errors.append(r.url[:90]))
        p.goto(url)
        p.wait_for_function('window.__WORK__?.ready && !!window.__WORK__?.gl')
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
      const first=snap(0),other=[.205,.375,.55,.71,.87,1].map(t=>snap(t));
      const same=diff(first,snap(0)),changes=other.map((m,i)=>diff(m,i?other[i-1]:first));
      const jumps=[0,.112,.205,.288,.375,.465,.55,.63,.71,.799,.87,.926,1].map(t=>diff(snap(t-.0001),snap(t+.0001)));
      return {same,min:Math.min(...changes),step:Math.max(...jumps),error:f.gl.getError()}
    }""")
    print('GPU',stats,flush=True)
    assert stats['same']<.1 and stats['min']>.35 and stats['step']<4 and stats['error']==0


    # The eclipse interval must render a dark disk with a luminous corona.
    assert p.evaluate("""()=>{
       const f=__WORK__;f.jump(.85);
       const g=f.canvas.getContext('2d'),w=f.canvas.width,h=f.canvas.height;
       function level(r){
         const [x,y,z]=g.getImageData(w*.524+h*.283*r,h*.409,1,1).data;
         return x+y+z;
       }
       return level(.3)<24 && level(1.04)>115
    }""")
    p.goto(url+'#today')
    p.wait_for_function('window.__WORK__?.ready && __WORK__.st.p===.71')
    assert p.locator('#number').inner_text()=='24.00 小时'
    p.mouse.click(470,345)
    assert '等比例' in p.locator('#tag').inner_text()
    p.locator('#model').click()
    assert '384,400 km' in p.locator('#distance').inner_text()
    p.locator('#metrics button').last.click()
    p.locator('#extra button').last.click()
    p.locator('#threshold').click()
    assert '日全食' in p.locator('h1').inner_text()
    assert '′' in p.locator('#number').inner_text()
    p.locator('#compare').click()
    p.locator('#events button').nth(1).click()
    assert '321,800' in p.locator('#tag').inner_text()
    p.locator('#model').click()
    assert '超出范围' in p.locator('#distance').inner_text()
    p.locator('#metrics button').first.click()
    p.keyboard.press('Escape')
    p.locator('#metric').click()
    assert '太阳日' in p.locator('#plotHead').inner_text()
    p.keyboard.press('Escape')
    assert '16.94' in p.locator('#number').inner_text()
    p.keyboard.press('End')
    assert p.evaluate('__WORK__.st.p===1 && !__WORK__.st.pin')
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
        for t in [0,.112,.205,.288,.375,.465,.55,.63,.71,.799,.87,.926,1]:
            p.evaluate('t=>__WORK__.jump(t)',t)
            faults=p.evaluate(layout)
            if faults:issues.append((w,h,t,faults))
        if touch:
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
