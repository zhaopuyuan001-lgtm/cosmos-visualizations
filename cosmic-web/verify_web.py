"""Chrome / Playwright offline rendering, PM versus ZA, scrubbing and layout."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).parent / 'index.html').resolve().as_uri()
errors, issues = [], []
layout = """()=>{
 const elements=[...document.querySelectorAll('.brand,.tools button,#date,article,#metric,#ticks button,.controls button,#counter,#hint,#ruler')].filter(e=>e.offsetWidth);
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
        p.goto(url+('#today' if touch else ''))
        p.wait_for_function('window.__WEB__?.ready && !!__WEB__.gl')
        return p

    p=page(1280,720)
    p.wait_for_function('__WEB__.st.T>.001')
    p.locator('#play').click()
    assert not p.evaluate('__WEB__.st.playing')
    stats=p.evaluate("""()=>{
        const f=__WEB__,c=document.createElement('canvas');c.width=152;c.height=95;
        const g=c.getContext('2d',{willReadFrequently:true});
        function snap(t){
            f.jump(t);g.drawImage(f.canvas,0,0,c.width,c.height);
            return g.getImageData(0,0,c.width,c.height).data;
        }
        const diff=(a,b)=>a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/a.length;
        const start=snap(0),present=snap(f.timeOf(1)),again=snap(0);
        f.st.za=true;const other=snap(f.timeOf(1));f.st.za=false;
        const delta=[.02,.21,.47,.629,.734,.9].map(t=>diff(snap(t),snap(t+.0001)));
        return {same:diff(start,again),growth:diff(start,present),za:diff(present,other),
                step:Math.max(...delta),error:f.gl.getError()}
    }""")
    print('GPU',stats,flush=True)
    assert stats['same']<.05 and stats['growth']>3 and stats['za']>1 and stats['error']==0 and stats['step']<3
    p.locator('#ticks button').nth(5).click()
    assert p.locator('#number').inner_text()=='3.894'
    p.locator('#compare').click()
    assert p.locator('#number').inner_text()=='1.598'
    p.mouse.click(608,289)
    assert p.locator('#probe').is_visible()
    p.mouse.move(450,220)
    p.mouse.down()
    p.mouse.move(790,360,steps=5)
    p.mouse.up()
    p.mouse.wheel(0,-340)
    p.wait_for_function('__WEB__.st.zoom>1.15 && __WEB__.st.angle>1')
    p.locator('#view').click()
    p.locator('#model').click()
    p.locator('#om').fill('1')
    p.locator('#sigma').fill('0.65')
    p.locator('#apply').click()
    p.wait_for_function('__WEB__.ready && __WEB__.st.omega===1')
    p.keyboard.press('End')
    assert abs(p.evaluate('__WEB__.current.D')-3)<1e-6
    p.locator('#metric').click()
    assert '3' in p.locator('#values').inner_text()
    p.keyboard.press('Escape')
    p.locator('#model').click()
    p.locator('#restore').click()
    p.wait_for_function('__WEB__.ready && __WEB__.st.omega===.315')
    assert p.evaluate('Math.abs(__WEB__.current.contrast-6.57045)<.001')
    sizes=[(320,568),(360,780),(375,667),(390,844),(430,932),(568,320),(667,375),(844,390),
           (768,1024),(1024,768),(1280,720),(1536,960)]
    for w,h in sizes:
        p.set_viewport_size(dict(width=w,height=h))
        for t in [0,.39,.605,.745,1]:
            p.evaluate('t=>__WEB__.jump(t)',t)
            faults=p.evaluate(layout)
            if faults:issues.append((w,h,t,faults))
        p.locator('#model').click()
        for mode in ['lab','methods','graphs']:
            p.locator('[data-tab='+mode+']').click()
            if not p.evaluate("document.getElementById('info').scrollWidth<=document.getElementById('info').clientWidth+1"):
                issues.append((w,h,mode,'overflow'))
        p.keyboard.press('Escape')
    p.close()
    p=page(390,844,True)
    assert p.locator('#number').inner_text()=='3.894'
    scrub=p.locator('#scrub')
    scrub.tap(position=dict(x=round(scrub.bounding_box()['width']/2),y=16))
    assert abs(p.evaluate('__WEB__.st.T')-.5)<.01
    p.locator('#slice').tap()
    assert p.evaluate('__WEB__.st.depth===10')
    p.locator('#universe').tap(position=dict(x=192,y=311))
    assert p.locator('#probe').is_visible()
    b.close()
    print('Layouts',len(sizes),'issues',len(issues),issues[:4],'errors',errors[:5])
    assert not issues and not errors
