"""Exercise the standalone HTML, compiled shaders, chart and input controls in Chrome."""
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
url = (root / 'index.html').as_uri()
sizes = [(1440,900), (1366,768), (1280,720), (1024,768), (900,660),
         (768,1024), (600,800), (430,932), (390,844), (375,667),
         (320,568), (844,390), (667,375)]
errors = []
layout = """() => {
 const bad=[], shown=e=>e.offsetWidth>0&&e.offsetHeight>0;
 const nodes=[...document.querySelectorAll('header,#stats,#scale,#caption,#chart,footer,#observed')].filter(shown);
 for(const [i,a] of nodes.entries()){
  const r=a.getBoundingClientRect();
  if(r.left<-.5 || r.right>innerWidth+.5 || r.bottom>innerHeight+.5 || r.top<-.5 ||
     a.scrollWidth>a.clientWidth+3)bad.push(a.id||a.nodeName);
  for(const b of nodes.slice(0,i)){
   const t=b.getBoundingClientRect();
   if(Math.min(r.bottom,t.bottom)>Math.max(r.top,t.top)+1 &&
      Math.min(r.right,t.right)>Math.max(r.left,t.left)+1)bad.push('overlap '+a.id+' '+b.id);
  }
 }
 const ticks=[...document.querySelectorAll('#ticks button')].map(el=>el.getBoundingClientRect());
 if(ticks.some((r,i)=>i&&r.left<ticks[i-1].right))bad.push('tick overlap');
 if(shown(document.getElementById('observed'))){
  const c=document.getElementById('plot');
  if(c.clientWidth<180||c.clientHeight<120||c.height<120)bad.push('chart '+c.clientWidth+'x'+c.clientHeight);
  const px=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
  let bright=0;
  for(let j=0;j<px.length;j+=4)bright+=px[j]>110||px[j+2]>125;
  if(bright<500)bad.push('blank chart');
 }
 if(document.body.innerText.match(/undefined|NaN|Infinity/))bad.push('invalid readout');
 return bad;
}"""

def open_scene(browser,w,h,fallback=False):
    page=browser.new_page(viewport={'width':w,'height':h},has_touch=w<500)
    page.set_default_timeout(6000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text[:240]) if m.type=='error' else None)
    page.on('request',lambda r:errors.append('Remote request '+r.url[:90]) if r.url.startswith('http') else None)
    if fallback:
        page.add_init_script("""const original=HTMLCanvasElement.prototype.getContext;
         HTMLCanvasElement.prototype.getContext=function(type,...args){
          return type==='webgl2'?null:original.call(this,type,...args);
         };""")
    page.goto(url+'#infall')
    page.wait_for_function('!!window.__GAIA__')
    assert page.evaluate('!!__GAIA__.gl') != fallback
    return page

def set_time(page,p):
    page.evaluate('p=>__GAIA__.seek(p)',p)

def check_pixels(page):
    # A pixel near each 3D subject must be brighter than the surrounding sky.
    return page.evaluate("""()=>{
     const gl=__GAIA__.gl,d=field.width/innerWidth;
     function peak(x,y,k){
      const buf=new Uint8Array(32*32*4);
      gl.readPixels(Math.floor(x*d)-16,Math.floor(field.height-y*d)-16,32,32,gl.RGBA,gl.UNSIGNED_BYTE,buf);
      let n=0;for(let i=k;i<buf.length;i+=4)n+=(buf[i]>130);
      return n
     }
     return [peak(cam.cx,cam.cy,0),peak(...cam.project(core),2),gl.getError()];
    }""")

with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader'])
    p=open_scene(b,1440,900)
    for w,h in sizes:
        p.set_viewport_size({'width':w,'height':h})
        p.wait_for_function('W===innerWidth && H===innerHeight')
        for v in (0,.48,.825,.96):
            set_time(p,v)
            bad=p.evaluate(layout)
            if bad:errors.append((w,h,v,bad))
            if v==0:
                red,blue,glerr=check_pixels(p)
                if min(red,blue)<25 or glerr:errors.append((w,h,'projection',red,blue,glerr))
    print('Layout and rendered pixels',len(sizes),'viewports',errors,flush=True)
    p.set_viewport_size({'width':1440,'height':900})
    p.wait_for_function('W===1440')
    set_time(p,.32)
    original=p.evaluate('__GAIA__.project(25)')
    set_time(p,.70)
    set_time(p,.32)
    assert p.evaluate('__GAIA__.project(25)')==original
    p.mouse.click(*original)
    assert p.evaluate('__GAIA__.state.view.pick')>=0
    p.click('#unpick')
    p.mouse.move(600,310)
    p.mouse.down()
    p.mouse.move(697,387,steps=3)
    p.mouse.up()
    assert abs(p.evaluate('__GAIA__.state.view.yaw'))>.2
    p.mouse.wheel(0,-150)
    p.wait_for_function('__GAIA__.state.view.zoom>1.01')
    p.click('#settings')
    p.click('[data-pose="2"]')
    p.click('#color')
    p.click('#trace')
    assert p.evaluate('view.pose===2&&view.color&&view.pick===23')
    p.click('#data')
    assert p.evaluate('group===0 && visible[0].length===19997')
    for idx,amount,spread in [(1,7582,170.3),(2,9076,58.5),(0,20000,120.7)]:
        p.click(f'[data-sel="{idx}"]')
        assert p.evaluate('groups[group].length')==amount
        assert float(p.evaluate('sigmas[group].toFixed(1)'))==spread
    prev=p.inner_text('#sid')
    p.click('#plot',position={'x':180,'y':200})
    new=p.inner_text('#sid')
    assert prev!=new and new.split()[-1].isdecimal()
    p.click('#another')
    assert p.inner_text('#sid')!=new
    p.click('#method')
    assert p.is_visible('#sample')
    p.click('button[data-tab="model"]')
    assert p.is_visible('#model')
    p.keyboard.press('Escape')
    p.click('#data')
    assert p.evaluate('__GAIA__.state.progress')==.32
    p.click('#play')
    p.wait_for_function('__GAIA__.state.progress>.321')
    p.click('#play')
    assert p.evaluate('__GAIA__.state.paused')
    p.click('#clean')
    assert p.is_visible('#show') and not p.is_visible('footer')
    p.click('#show')
    for i,tag in reversed(list(enumerate(['infall','passage','tails','return','mix','gaia','halo']))):
        p.evaluate('t=>location.hash=t',tag)
        p.wait_for_function('i=>__GAIA__.state.current===i',arg=i)
    p.close()
    p=open_scene(b,390,844)
    p.tap('#ticks button:nth-child(3)')
    assert p.evaluate('__GAIA__.state.current')==2
    p.tap('#data')
    p.tap('[data-sel="2"]')
    assert p.evaluate('group===2')
    p.tap('#data')
    p.tap('#settings')
    p.tap('#trace')
    assert p.evaluate('view.pick')==23
    p.close()
    p=open_scene(b,1024,768,True)
    for v in (0,.39,.75,.825):
        set_time(p,v)
        assert not p.evaluate(layout)
    p.close()
    b.close()
assert not errors,errors
print('Playback, reproducible seeking, 3D picking, survey data, touch and CPU fallback passed')
