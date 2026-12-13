"""Run python3 starbirth/verify_web.py with Playwright and local Chrome installed."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
BASE = (HERE.parent / 'index.html').as_uri()
ALBUM = os.environ.get("STARBIRTH_SHOTS")
passed = 0


def check(condition, label):
    global passed
    if not condition:
        raise AssertionError(label)
    passed += 1
    print(f"PASS {passed} {label}", flush=True)


def run(browser):
    page = browser.new_page(viewport={"width": 1440, "height": 900}, has_touch=True,
                            reduced_motion="no-preference")
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on("requestfailed", lambda r: errors.append(r.url))
    ev = page.evaluate

    def settle():
        page.wait_for_function("frame>0 && !dirty")
        page.wait_for_timeout(60)

    def change(key, value):
        ev("""([id,val])=>{const el=document.getElementById(id);el.value=val;
           el.dispatchEvent(new Event('input',{bubbles:true}))}""", [key, value])
        settle()

    def seek(seconds):
        # Use the public control, including the same quantisation users encounter.
        change('scrub', round(ticks * seconds / duration))

    def seek_stage(i, fraction):
        seek(edges[i] + (edges[i+1] - edges[i]) * fraction)

    def layout_ok():
        return ev("""()=>{
          const controls=[$('scrub'),$('play'),...document.querySelectorAll('nav button')];
          return controls.every(el=>{
            const r=el.getBoundingClientRect();
            const hit=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
            return r.width>0 && r.height>0 && r.left>=-1 && r.right<=innerWidth+1 &&
              r.top>=-1 && r.bottom<=innerHeight+1 && el.contains(hit);
          });
        }""")

    def visible_scene():
        # Sample the actual composited frame before the browser clears the WebGL
        # drawing buffer. No dependence on palette or a particular rendering path.
        return ev("""async ()=>{
          dirty=true;
          await new Promise(requestAnimationFrame);
          const sample=document.createElement('canvas');sample.width=96;sample.height=64;
          const g=sample.getContext('2d');g.drawImage($('view'),0,0,96,64);
          const a=g.getImageData(0,0,96,64).data.filter((_,j)=>j%4!==3);
          return Math.max(...a)>Math.min(...a)+10 && gl.getError()===0;
        }""")

    def snap(name):
        if ALBUM:
            path = Path(ALBUM) / (name + ".png")
            path.parent.mkdir(exist_ok=True, parents=True)
            page.screenshot(path=str(path))

    page.goto(BASE)
    check(page.locator('.birth a').count() == 7, 'home cover and six deep links')
    page.click('.birth .cover')
    page.wait_for_function("frame>2")
    page.click('#play')
    settle()
    check(ev("!playing && scene===0 && gl.getError()===0 && !gl.isContextLost()"), 'hardware canvas, startup and pause')
    print(ev("gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL ?? gl.RENDERER)"))
    duration, edges, ticks = ev("[total,Array.from(bounds),+$('scrub').max]")
    check(len(edges)==7 and edges[0]==0 and edges[-1]==duration and
          all(a<b for a,b in zip(edges,edges[1:])) and
          page.locator('footer input[type=range]').count()==1 and
          page.locator('nav button').count()==6 and layout_ok(),
          'one global track and six reachable stage markers')
    seek_stage(0,.43)
    check(ev("Math.abs(time/jeans.end-progress)<1e-6 && progress>.3 && progress<.6"),
          'scrubbed physical clock')
    page.click('#openLab')
    change('set-wave', .10)
    check(ev("jeans.ratio>1 && jeans.amp(.25)<jeans.amp(0)"), 'short waves oscillate')
    change('set-wave', .46)
    check(ev("jeans.ratio<1 && jeans.amp(1)>jeans.amp(0)"), 'long waves grow')
    page.click('#reset')
    seek_stage(0,.2)
    before = ev('elapsed')
    page.click('#play')
    page.wait_for_function('t=>elapsed>t+.1', arg=before)
    page.click('#play')
    check(ev("!playing && elapsed>0 && scene===0"), 'play from current position, then pause')
    prev = ev('yaw')
    page.mouse.move(541, 360)
    page.mouse.down()
    page.mouse.move(602, 391, steps=5)
    page.mouse.up()
    page.mouse.wheel(0, -110)
    page.wait_for_function('zoom>1.01')
    check(ev('yaw') < prev-.1 and not ev('dragging'), 'drag, release, zoom')
    page.dblclick('#view', position={'x':540,'y':311})
    check(ev("zoom===1 && !dragging"), 'double-click camera reset')

    # Every internal boundary must show a genuine blend with no hard switch.
    for i, cut in enumerate(edges[1:-1],1):
        check(ev("""([i,t])=>{
          const a=[-.05,0,.05].map(dt=>mixAt(t+dt));
          return a.every(v=>v.from===i-1 && v.to===i && v.weight>0 && v.weight<1) &&
            Math.abs(a[1].weight-.5)<.01 && a[0].weight<a[1].weight &&
            a[1].weight<a[2].weight && a[2].weight-a[0].weight<.2;
        }""", [i,cut]), f'blend {i} spans the boundary and increases continuously')
        stamps = []
        for offset in [-.15,.15,-.15]:
            seek(cut+offset)
            stamps.append(ev("[elapsed,scene,+$('scrub').value,playing]"))
        check([s[1] for s in stamps]==[i-1,i,i-1] and stamps[0][2]<stamps[1][2] and
              stamps[0]==stamps[2] and all(not s[3] and
                abs(s[0]-duration*s[2]/ticks)<=duration/ticks for s in stamps),
              f'forward and reverse seek across cut {i}, no track reset')

    # Cross multiple chapter boundaries with a real pointer held down.
    track = page.locator('#scrub').bounding_box()
    y = track['y'] + track['height']/2
    first, last = track['x']+track['width']*.04, track['x']+track['width']*.95
    page.mouse.move(first,y)
    page.mouse.down()
    page.mouse.move(last,y,steps=9)
    settle()
    reached_end = ev("scene===5 && elapsed>.9*total")
    page.mouse.move(first,y,steps=9)
    page.mouse.up()
    settle()
    check(reached_end and ev("scene===0 && elapsed<.1*total && !playing"),
          'native dragging in both directions across multiple stages')

    for i, name in enumerate(['cloud','collapse','protostar','disk','solids','solar']):
        page.goto(BASE)
        page.locator('.birth .sub a').nth(i).click()
        page.wait_for_function("frame>0 && typeof scene !== 'undefined'")
        if ev("playing"):
            page.click('#play')
        settle()
        check(ev("""([i,name])=>location.hash==='#'+name && scene===i &&
            elapsed>=bounds[i] && elapsed<bounds[i+1] &&
            Math.abs(+$('scrub').value/$('scrub').max-elapsed/total)<.001""",[i,name]),
            name+' deep link enters the correct global interval')
        seek_stage(i,[.45,.815,.54,.5,.351,.39][i])
        page.click('#home')
        settle()
        snap(name)
        ok = ev("""i=>scene===i && !/NaN|undefined|Infinity/.test($('lab').innerText) &&
            document.querySelectorAll('nav button')[i].hasAttribute('aria-current')""", i)
        check(ok and visible_scene(), name+' active marker, rendered pixels, live numbers and GL')
        page.click('#openLab')
        page.click('#mode1')
        settle()
        check(ev("mode===1 && !$('oops').textContent && gl.getError()===0"), name+' alternate view')
        if i == 1:
            before = ev('core.t0')
            change('set-factor', 1.85)
            check(ev('core.t0') < before and ev('time/core.lastFree')>.8, 'infall time reacts to overdensity')
        elif i == 2:
            before = ev("B.proto(core,time,params.eff,params.radius).L")
            change("set-radius", 6)
            check(abs(ev("B.proto(core,time,params.eff,params.radius).L")/before-.5)<1e-6,'radius changes light at fixed time')
            read_radius = "parseFloat($('value4').textContent)"
            start = ev(read_radius)
            change("set-rotation", .2)
            check(abs(ev(read_radius)-4*start)<.3 and ev("mode===1"), 'angular momentum and displayed orbit')
        elif i == 3:
            check(ev("Math.abs(+$('value0').textContent-.70)<.05 && Math.abs(+$('value2').textContent-.32)<.05 && $('value1').textContent==='0.54' && $('value3').textContent==='0.85'"), 'HL Tau observed and model intensities separated')
            snap('millimetre')
            page.click('#mode0')
            change("set-q",0)
            check(ev("$('value2').textContent==='100.00%'"),'no planet control at D2')
        elif i == 4:
            seek_stage(4,.85)
            change('set-spin',0)
            slow=ev('particles.frames.at(-1).big')
            change('set-spin',1.1)
            check(ev('particles.frames.at(-1).big')<slow,'different N-body outcomes')
        elif i == 5:
            page.click('#explain')
            check(ev("$('info').open && $('info').querySelectorAll('details')[5].open"),'contextual explanation')
            page.locator('#info button').click()
            check(ev("!playing && !$('info').open"),'close preserves pause')

    page.locator('nav button').nth(2).click()
    page.wait_for_function("scene===2 && elapsed>=bounds[2] && elapsed<bounds[3]")
    check(ev("location.hash==='#protostar'"), 'stage marker seeks to an interval in the same film')
    seek(edges[3]-.35)
    left = ev("+$('scrub').value")
    page.click('#play')
    page.wait_for_function('scene===3 && elapsed>bounds[3]+.2')
    check(ev("v=>playing && +$('scrub').value>v",left), 'automatic transition advances the same thumb')
    page.click('#play')
    seek(duration-.3)
    page.click('#play')
    page.wait_for_function('!playing && scene===5 && elapsed>=total-.001')
    check(ev("+$('scrub').value===+$('scrub').max"),'film stops at the far end')
    page.click('#play')
    page.wait_for_function('playing && scene===0 && elapsed<1')
    page.click('#play')
    check(ev("elapsed<bounds[1]"), 'replay starts at the beginning of the whole film')
    page.click('#loop')
    seek(duration-.3)
    page.click('#play')
    page.wait_for_function('scene===0 && elapsed<bounds[1]')
    check(ev('playing && loop'), 'whole-film loop')
    page.click('#play')
    page.click('#eco')
    page.wait_for_timeout(300)
    check(ev('eco && canvas.width*canvas.height<650000'), 'eco resolution')
    page.click('#hide')
    check(ev("$('ui').hidden && $('labels').hidden"),'clean view')
    page.click('#expand')
    page.set_viewport_size({"width":390,"height":844})
    page.wait_for_function("$('lab').hidden")
    page.locator('nav button').first.tap()
    page.wait_for_function('scene===0')
    seek_stage(0,.45)
    check(layout_ok() and ev("scene===0 && !playing && $('openLab').getBoundingClientRect().right<=390"),
          'phone timeline, markers and pause')
    snap('phone')
    page.locator('#openLab').tap()
    check(ev("!$('lab').hidden && $('lab').getBoundingClientRect().top>85"),'phone lab')
    page.locator('#closeLab').tap()
    check(ev("$('lab').hidden"),'phone lab dismissed')
    page.set_viewport_size({"width":844,"height":390})
    page.wait_for_timeout(180)
    check(layout_ok(),'landscape timeline and touch targets')
    check(not errors and not ev("$('oops').textContent"),'console, errors and resources '+str(errors))
    page.close()


if __name__ == '__main__':
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", args=["--use-angle=metal"] if os.uname().sysname=='Darwin' else [])
        try:
            run(browser)
            print(f"{passed}/{passed} browser checks")
        finally:
            browser.close()
