"""Browser checks for the offline SN 1054 page. Requires Playwright and Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url=(Path(__file__).parent/'index.html').resolve().as_uri()
layout="""() => {
  const rect=k=>k.getBoundingClientRect(),visible=k=>rect(k).width && rect(k).height;
  const faults=[];
  const nodes=[...document.querySelectorAll('.brand,.tools button,#ticks button,#story,h1,.meter>div,.controls button,#extras button,#mini,#kind')].filter(visible);
  for(const [i,k] of nodes.entries()){
    const a=rect(k);
    if(a.top<-.5||a.left<-1||a.bottom>innerHeight+1||a.right>innerWidth+1)faults.push('edge '+(k.id||k.innerText));
    for(const j of nodes.slice(0,i)){
      const b=rect(j);
      if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>1 && Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1)
        faults.push((k.id||k.innerText)+' / '+(j.id||j.innerText));
    }
  }
  return faults;
}"""
errors=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome',args=['--use-angle=metal'])
    def open_page(w,h,mobile=False):
        p=browser.new_page(viewport={'width':w,'height':h},is_mobile=mobile,has_touch=mobile)
        p.set_default_timeout(6000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:200]) if m.type=='error' else None)
        p.goto(url)
        p.wait_for_function('!!window.__SN__')
        return p

    p=open_page(1360,856)
    p.wait_for_function('__SN__.st.T>.001')
    p.locator('#play').click()
    assert not p.evaluate('__SN__.st.playing')
    # Compare frames after reverse seeks, including layer separation, from the GPU.
    frames=p.evaluate("""()=>{
      const a=__SN__,c=document.createElement('canvas');c.width=96;c.height=60;
      const g=c.getContext('2d',{willReadFrequently:true});
      function read(p,mode=0){
        a.st.layer=mode;a.setT(p);g.drawImage(a.canvas,0,0,c.width,c.height);
        return g.getImageData(0,0,c.width,c.height).data;
      }
      const diff=(a,b)=>a.reduce((s,x,i)=>s+Math.abs(x-b[i]),0)/a.length;
      const end=read(1),start=read(0),gas=read(1,1),wind=read(1,2);
      const stable=diff(end,read(1));
      const local=[.147,.169,.195,.23,.245,.33,.61,.8,.97].map(t=>diff(read(t),read(t+.00025)));
      return {stable,change:diff(start,end),layers:diff(gas,wind),step:Math.max(...local),gl:a.gl.getError()};
    }""")
    print('GPU checks',frames)
    assert frames['stable']<.03 and frames['layers']>1 and frames['change']>2 and frames['step']<2 and frames['gl']==0
    p.locator('#details').click()
    assert p.locator('#extent').is_visible()
    assert p.locator('#growth circle').count()==2
    p.locator('#photo').click()
    assert p.locator('#lightCurve path').count()>=5
    p.locator('#shellTab').click()
    before=p.locator('#shellData').inner_text()
    p.locator('#standard').click()
    assert p.locator('#shellData').inner_text()!=before
    p.locator('#sample').select_option('1000000')
    assert 'NaN' not in p.locator('#shellData').inner_text()
    p.locator('#close').click()
    p.locator('#pwn').click()
    p.locator('#core').click()
    p.wait_for_timeout(760)
    assert p.evaluate('__SN__.st.layer===2 && __SN__.st.core')
    p.locator('#home').click()
    p.locator('#fixed').click()
    assert p.evaluate('__SN__.st.fix&&!__SN__.st.core&&__SN__.st.layer===0')
    p.mouse.move(600,300)
    p.mouse.down()
    p.mouse.move(800,360,steps=4)
    p.mouse.up()
    assert abs(p.evaluate('__SN__.st.pan[0]'))>.01
    p.locator('#replay').click()
    assert p.evaluate('__SN__.st.playing && __SN__.st.T<.1')
    p.close()
    failures=[]
    sizes=[(320,568),(360,780),(375,667),(390,844),(430,932),(568,320),(667,375),(844,390),(768,1024),(1024,768),(1280,720),(1536,960)]
    for w,h in sizes:
        m=w<=900
        p=open_page(w,h,m)
        for v in [0,.063,.24,.245,.321,.5,.635,.763,.91,1]:
            p.evaluate('t=>__SN__.setT(t)',v)
            failed=p.evaluate(layout)
            if failed:failures.append((w,h,v,failed))
        if w in [320,390,768]:
            p.locator('#scrub').tap(position={'x':round(w*.52),'y':15})
            assert .42<p.evaluate('__SN__.st.T')<.66
            p.locator('#details').tap()
            for key in ['photo','sizeTab','shellTab']:
                p.locator('#'+key).tap()
                assert p.evaluate('info.scrollWidth<=info.clientWidth+1'),(w,key)
            p.locator('#close').tap()
        p.close()
    browser.close()
    print(len(sizes),'viewports. Layout failures',len(failures),failures[:3],'errors',errors[:3])
    assert not failures and not errors
