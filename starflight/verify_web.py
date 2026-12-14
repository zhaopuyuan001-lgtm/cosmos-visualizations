"""Offline WebGL and user interaction checks for the flight model (Playwright, Chrome)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
url=(Path(__file__).parent/'index.html').resolve().as_uri()
layout="""()=>{
 const visible=q=>{let a=q.getBoundingClientRect();return a.width&&a.height};
 const faults=[],nodes=[...document.querySelectorAll('.brand,.tools button,#ticks button,#story,h1,.meter>div,.controls button,#extras button,#kind,#clock,#help,.star,#angle,#observer,#recession')].filter(visible);
 for(const [i,q] of nodes.entries()){
   const a=q.getBoundingClientRect();
   if(a.top<-.5||a.left<-1||a.bottom>innerHeight+1||a.right>innerWidth+1)faults.push('edge '+(q.id||q.innerText));
   for(const r of nodes.slice(0,i)){
     const b=r.getBoundingClientRect();
     if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)
       faults.push((q.id||q.innerText)+' / '+(r.id||r.innerText));
   }
 }
 return faults;
}"""
errors=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',args=['--use-angle=metal'])
    def fresh(w,h,touch=False,reduced=True):
        p=b.new_page(viewport={'width':w,'height':h},is_mobile=touch,has_touch=touch,reduced_motion='reduce' if reduced else 'no-preference')
        p.set_default_timeout(8000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda msg:errors.append(msg.text[:200]) if msg.type=='error' else None)
        p.on('requestfailed',lambda r:errors.append(r.url[:90]))
        p.goto(url)
        p.wait_for_function('!!window.__FLIGHT__')
        return p
    p=fresh(1440,900,False,False)
    p.wait_for_function('__FLIGHT__.st.T>.001')
    p.locator('#play').click()
    assert not p.evaluate('__FLIGHT__.st.playing')
    result=p.evaluate("""()=>{
        const a=__FLIGHT__,c=document.createElement('canvas');c.width=144;c.height=90;
        const g=c.getContext('2d',{willReadFrequently:true});
        function read(t){
          a.setT(t);g.drawImage(a.canvas,0,0,c.width,c.height);
          return g.getImageData(0,0,c.width,c.height).data;
        }
        const diff=(a,b)=>a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/a.length;
        const peak=read(.5),start=read(0),end=read(1);
        const stable=diff(peak,read(.5));
        const early=read(a.p90);a.st.rest=true;const control=read(a.p90);a.st.rest=false;
        const changes=[.02,.17,.221,.3,.48,.5,.65,.9,.998].map(t=>diff(read(t),read(t+.0002)));
        return {stable,change:diff(start,peak),end:diff(start,end),boost:diff(early,control),step:Math.max(...changes),gl:a.gl.getError()};
    }""")
    print('GPU',result)
    assert result['gl']==0 and result['stable']<.04 and result['change']>3 and result['boost']>3 and result['step']<3
    p.evaluate('__FLIGHT__.setT(__FLIGHT__.p90)')
    p.get_by_role('button',name='牛郎星',exact=True).click()
    p.wait_for_function("document.querySelector('#pick').textContent.includes('Altair')")
    p.locator('#unpin').click()
    p.locator('#ring').click()
    p.wait_for_function("document.querySelector('#angle').innerText.includes('25.8°')")
    p.locator('#back').click()
    p.wait_for_function("document.querySelector('#back').getAttribute('aria-pressed')==='true'")
    assert '2,397' in p.locator('#shift').inner_text()
    p.locator('#rest').click()
    p.wait_for_function("document.querySelector('#shift').innerText==='550 nm'")
    p.locator('#home').click()
    p.locator('#details').click()
    assert p.locator('#timeGraph circle').count()==2
    p.locator('#settingsTab').click()
    p.locator('#lines').check()
    p.locator('#exposure').fill('1.5')
    p.locator('#opticsTab').click()
    p.locator('#target').select_option('Vega')
    p.locator('#experiment').click()
    p.locator('#scrub').fill('100000')
    p.wait_for_function("document.querySelector('#speedValue').innerText==='0.9999 c'")
    p.locator('#leave').click()
    assert p.evaluate('Math.abs(__FLIGHT__.st.T-__FLIGHT__.p90)<1e-6&&!__FLIGHT__.st.lab')
    p.locator('#home').click()
    p.mouse.move(355,290)
    p.mouse.down()
    p.mouse.move(520,340,steps=4)
    p.mouse.up()
    p.mouse.wheel(0,-280)
    p.wait_for_function('Math.abs(__FLIGHT__.st.pan[0])>.05 && __FLIGHT__.st.zoom>1.1')
    p.locator('#replay').click()
    assert p.evaluate('__FLIGHT__.st.playing&&__FLIGHT__.st.T<.1')
    p.close()
    failures=[]
    sizes=[(320,568),(360,780),(375,667),(390,844),(430,932),(568,320),(667,375),(844,390),(768,1024),(1024,768),(1280,720),(1536,960)]
    for w,h in sizes:
        p=fresh(w,h,w<=900)
        def check(tag):
            faults=p.evaluate(layout)
            if faults:failures.append((w,h,tag,faults))
        for t in [0,.12,.221,.29,.5,.75,.9,1]:
            p.evaluate("t=>__FLIGHT__.setT(t)",t)
            check(t)
        if w<=900:
            p.locator('#scrub').tap(position={'x':round(w*.47),'y':16})
            assert .42<p.evaluate('__FLIGHT__.st.T')<.66
        p.locator('#back').click()
        p.wait_for_timeout(100)
        check('rear')
        p.locator('#details').click()
        for key in ['clocksTab','settingsTab','opticsTab']:
            p.locator('#'+key).click()
            assert p.evaluate('info.scrollWidth<=info.clientWidth+1'),(w,key)
        p.locator('#experiment').click()
        p.wait_for_timeout(110)
        check('manual')
        p.locator('#rest').click()
        p.wait_for_timeout(110)
        check('rest')
        p.close()
    b.close()
    print('Layouts',len(sizes),'issues',len(failures),failures[:16],errors[:3])
    assert not failures and not errors
