"""Verify standalone WebGL and offline fallback, using Chrome and Python Playwright."""
from pathlib import Path
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parent / 'index.html').as_uri()
sizes = [(1440,900),(1366,768),(1280,720),(1024,768),(900,660),(768,1024),
         (600,800),(430,932),(390,844),(375,667),(320,568),(844,390),(667,375)]
errors = []
layout = """()=>{
 const bad=[];
 const visible=e=>e.offsetWidth&&e.offsetHeight;
 const blocks=[...document.querySelectorAll('header,#stats,#caption,#meters,#spectrum,#observed,footer')].filter(visible);
 for(const [i,a] of blocks.entries()){
  const r=a.getBoundingClientRect();
  if(r.left<-.5||r.right>innerWidth+.5||r.top<-.5||r.bottom>innerHeight+.5||a.scrollWidth>a.clientWidth+3)bad.push('edge '+(a.id||a.nodeName));
  for(const b of blocks.slice(0,i)){
   const t=b.getBoundingClientRect();
   if(Math.min(r.bottom,t.bottom)>Math.max(r.top,t.top)+1&&Math.min(r.right,t.right)>Math.max(r.left,t.left)+1)bad.push('overlap '+a.id+' '+b.id)
  }
 }
 const ticks=[...document.querySelectorAll('#ticks button')].map(el=>el.getBoundingClientRect());
 if(ticks.some((r,i)=>i&&r.left<ticks[i-1].right))bad.push('ticks');
 if(document.body.innerText.match(/undefined|NaN|Infinity/))bad.push('readout');
 if(gl&&gl.getError())bad.push('GL');
 if(obs){
  const c=plot.getContext('2d'),values=c.getImageData(0,0,plot.width,plot.height).data;
  let n=0;for(let j=0;j<values.length;j+=4)n+=values[j+1]>120;
  if(n<450||plot.clientHeight<123||plot.clientWidth<230)bad.push('chart '+plot.clientWidth+'x'+plot.clientHeight+' '+n)
 }else{
  const preview=document.createElement('canvas');preview.width=100;preview.height=60;
  const ctx=preview.getContext('2d');
  ctx.drawImage(field,0,0,100,60);
  const values=ctx.getImageData(0,0,100,60).data;
  let n=0;for(let j=0;j<values.length;j+=4)n+=Math.max(values[j],values[j+1],values[j+2])>55;
  if(n<12)bad.push('blank '+n)
 }
 return bad
}"""

def scene(browser,w,h,fallback=False):
    page=browser.new_page(viewport={'width':w,'height':h},has_touch=w<500)
    page.set_default_timeout(7000)
    page.on('pageerror',lambda e:errors.append(str(e)[:250]))
    page.on('console',lambda m:errors.append(m.text[:240]) if m.type=='error' else None)
    page.on('request',lambda r:errors.append('network dependency '+r.url[:90]) if r.url.startswith('http') else None)
    if fallback:
        page.add_init_script("""const orig=HTMLCanvasElement.prototype.getContext;
         HTMLCanvasElement.prototype.getContext=function(k,...a){return k==='webgl2'?null:orig.call(this,k,...a)};""")
    page.goto(url+'#eruption')
    page.wait_for_function('!!window.__AURORA__')
    assert page.evaluate('!!gl')!=fallback
    return page

def seek(p,t):
    p.evaluate('t=>__AURORA__.seek(t)',t)

def slide(p,s,v):
    p.eval_on_selector(s,'(el,v)=>{el.value=v;el.dispatchEvent(new Event("input"))}',v)

def experiments(p):
    p.click('#settings')
    slide(p,'#v0',500)
    slide(p,'#wind',500)
    assert p.evaluate('world.trip.arrival')==500
    slide(p,'#wind',700)
    assert p.evaluate('world.trip.arrival')>500
    p.click('[data-lab="1"]')
    slide(p,'#pd',2)
    r=p.evaluate('world.mp.r0')
    slide(p,'#pd',20)
    assert p.evaluate('world.mp.r0')<r
    slide(p,'#bz',10)
    assert p.evaluate('world.link')==0
    slide(p,'#bz',-20)
    assert p.evaluate('world.link')>.3
    p.click('#closeView')
    p.click('#data')
    assert p.evaluate('world.timeIndex')==305
    p.click('[data-min="854"]')
    assert '02:14' in p.inner_text('#utc')
    p.focus('#plot')
    p.keyboard.press('ArrowRight')
    assert p.evaluate('world.timeIndex')==855
    p.evaluate('minute(756)')
    assert p.evaluate('table[world.timeIndex].p===null')
    p.click('#method')
    assert p.is_visible('#records')
    p.click('[data-tab="model"]')
    assert p.is_visible('#model')
    p.click('#close')
    p.click('#data')
    assert p.evaluate('current')==3

with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
    p=scene(b,1440,900)
    for w,h in sizes:
        p.set_viewport_size({'width':w,'height':h})
        p.wait_for_function('W===innerWidth&&H===innerHeight')
        for t in (0,.22,.47,.65,.775,.91):
            seek(p,t)
            bad=p.evaluate(layout)
            if bad:errors.append((w,h,t,bad))
    print('Layout and pixels',len(sizes),'viewports',errors,flush=True)
    p.set_viewport_size({'width':1440,'height':900})
    p.wait_for_function('W===1440')
    seek(p,0)
    experiments(p)
    p.click('#ticks button:nth-child(7)')
    pix='''()=>{
      const el=document.createElement('canvas');el.width=120;el.height=60;
      const c=el.getContext('2d');c.drawImage(field,0,0,120,60);
      return Array.from(c.getImageData(0,0,120,60).data).reduce((v,n,k)=>v+(k%4===1?n:0),0)
    }'''
    before=p.evaluate(pix)
    p.click('[data-band="1"]')
    assert p.evaluate(pix)<before
    p.click('#allColors')
    assert p.evaluate(pix)==before
    p.mouse.move(590,340)
    p.mouse.down()
    p.mouse.move(787,333,steps=3)
    p.mouse.up()
    assert abs(p.evaluate('state.yaw'))>.2
    p.click('#clean')
    assert not p.is_visible('header')
    p.click('#show')
    p.click('#play')
    p.wait_for_function('progress>.864')
    p.click('#play')
    assert p.evaluate('paused')
    for i,key in reversed(list(enumerate(['eruption','transit','pressure','reconnection','storm','oval','aurora']))):
        p.evaluate('k=>location.hash=k',key)
        p.wait_for_function('n=>current===n',arg=i)
    p.close()
    p=scene(b,390,844)
    experiments(p)
    p.tap('#ticks button:nth-child(6)')
    p.tap('[data-band="1"]')
    assert p.evaluate('state.channels[1]')==0
    p.close()
    p=scene(b,1024,768,True)
    for t in [0,.2,.45,.65,.78,.97]:
        seek(p,t)
        bad=p.evaluate(layout)
        if bad:errors.append(('fallback',t,bad))
    p.close()
    b.close()
assert not errors,errors
print('Rendering, individual inputs, channel isolation, jumping, record cursor and fallback passed.')
