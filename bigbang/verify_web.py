"""Check the standalone animation with Python Playwright and local Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
errors=[]
with sync_playwright() as pw:
    b=pw.chromium.launch(channel="chrome",args=['--use-angle=metal'])
    def fresh(w,h,m=False):
        p=b.new_page(viewport={'width':w,'height':h},is_mobile=m,has_touch=m)
        p.set_default_timeout(8000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('console',lambda m:errors.append(m.text[:180]) if m.type=='error' else None)
        p.goto((root/'bigbang/index.html').as_uri())
        p.wait_for_function('!!window.__COSMO__')
        return p
    p=fresh(1440,900)
    p.wait_for_timeout(900)
    assert p.evaluate('__COSMO__.st.T')>.001
    p.locator('#play').click()
    assert not p.evaluate('__COSMO__.st.playing')
    p.locator('#details').click()
    assert p.locator('dialog').is_visible()
    p.keyboard.press('Escape')
    p.locator('#ticks button').nth(5).click()
    p.wait_for_timeout(1500)
    print('jump',p.evaluate('__COSMO__.st.T'),p.locator('h1').inner_text())
    assert p.locator('#change').is_visible()
    p.locator('#change').click()
    assert not p.evaluate('__COSMO__.st.enhanced')
    p.locator('#change').click()
    p.locator('#details').click()
    print(p.locator('#data').inner_text().replace('\n',' '))
    p.locator('#close').click()
    p.locator('#speed').click();p.locator('#quality').click()
    p.locator('#hide').click();p.locator('#restore').click()
    p.mouse.move(600,320);p.mouse.wheel(0,-245)
    assert p.evaluate('__COSMO__.st.zoom')>1.1
    p.locator('#home').click()
    assert p.evaluate('__COSMO__.st.zoom')==1
    box=p.locator('#scrub').bounding_box()
    def scrubTo(t):p.mouse.move(box['x']+7+t*(box['width']-14),box['y']+box['height']/2)
    scrubTo(.08);p.mouse.down();scrubTo(.865);scrubTo(.31);p.mouse.up();p.wait_for_timeout(100)
    print('scrub',p.evaluate('__COSMO__.st.T'))
    assert abs(p.evaluate('__COSMO__.st.T')-.31)<.004
    p.locator('#replay').click()
    assert p.evaluate('__COSMO__.st.playing && __COSMO__.st.T <.05')
    p.set_viewport_size({'width':600,'height':375})
    # Compare readbacks across every transition at one 45 fps interval.
    qa=p.evaluate("""()=>{
 const a=__COSMO__,gl=a.gl;a.st.quality=0;
 function read(t){
  a.setT(t); const px=new Uint8Array(gl.drawingBufferWidth*gl.drawingBufferHeight*4);
  gl.readPixels(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,gl.RGBA,gl.UNSIGNED_BYTE,px);
  return px;
 }
 const transitions=[.062,.125,.178,.211,.307,.359,.389,.413,.423,.455,.467,.47,.52,.571,.59,.613,.634,.65,.67,.708,.73,.745,.786,.844,.942,.944];
 let maxDiff=0,time,peak=0;
 for(const t of transitions){
  const x=read(t-.5/5400),y=read(t+.5/5400);let s=0;
  for(let j=0;j<x.length;j+=4)for(let c=0;c<3;c++)s+=Math.abs(x[j+c]-y[j+c]);
  const mad=s/(.75*x.length);if(mad>maxDiff){maxDiff=mad;time=t}
 }
 const x=read(.41);read(.92);const y=read(.41);
 return {maxDiff,time,stable:x.every((q,i)=>y[i]===q),err:gl.getError()};
 }""")
    print('Transition check',qa,flush=True)
    assert qa['stable'] and qa['err']==0 and qa['maxDiff']<8
    p.close()
    for w,h in [(320,568),(360,720),(390,844),(844,390),(768,1024),(1280,720)]:
        p=fresh(w,h,w<1000)
        for t in [.015,.186,.399,.521,.643,.684,.886,1]:
            result=p.evaluate("""t=>{__COSMO__.setT(t);const els=[...document.querySelectorAll('header button,.brand,#ticks button,.meter div,article,#legend,.controls button,#clock,#help')].filter(e=>e.offsetWidth);
   const hits=[];
   for(let i=0;i<els.length;i++){
    const a=els[i].getBoundingClientRect(),name=els[i].id||els[i].textContent.slice(0,6);
    if(a.left< -3 ||a.right>innerWidth+4||a.top<0||a.bottom>innerHeight+3)hits.push(name+' offscreen');
    for(let j=i+1;j<els.length;j++){
     const b=els[j].getBoundingClientRect();
     if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>3&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>3)hits.push(name+' vs '+(els[j].id||els[j].textContent.slice(0,6)));
    }
   }return hits}""",t)
            assert not result, (w,h,t,result)
        if w==390:
            p.locator('#replay').tap()
            p.locator('#scrub').tap(position={'x':190,'y':16})
            p.wait_for_timeout(100)
            print('mobile seek',p.evaluate('__COSMO__.st.T'))
            assert .475<p.evaluate('__COSMO__.st.T')<.6
        p.close()
    print('Errors',errors);assert not errors
    b.close()
